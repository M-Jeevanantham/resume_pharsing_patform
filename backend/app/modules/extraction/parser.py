"""Conservative section parsing over an already-open PyMuPDF layout."""
import re
from itertools import groupby
from unicodedata import normalize

from .model import Evidence, ExtractionFailure, Field, Line, resolve

HEADINGS = {
    "personal": ("contact", "personal information", "contact details"),
    "experience": ("work experience", "experience", "employment history", "professional experience",
                   "career history", "employment", "work history", "internships"),
    "education": ("education", "academic background", "qualifications", "academic qualifications", "educational qualifications"),
    "skills": ("skills", "technical skills", "technology stack", "technical expertise", "technical proficiencies", "skill set"),
    "certifications": ("certifications", "certificates", "certification", "licenses and certifications"),
    "achievements": ("achievements", "awards", "achievements and awards", "awards and achievements", "accomplishments"),
    "projects": ("projects", "personal projects", "selected projects"),
    "summary": ("summary", "professional summary", "profile", "objective", "about me"),
}
SECTION = {alias: key for key, aliases in HEADINGS.items() for alias in aliases}
FIELDS = {
    "personal": ("name", "location", "email", "phone", "linkedin", "github", "portfolio"),
    "experience": ("company", "designation", "employment type", "start date", "end date",
                   "current status", "duration", "responsibilities", "technologies"),
    "education": ("degree", "specialization", "institution", "start date", "graduation date",
                  "cgpa", "percentage", "completion status"),
    "certifications": ("name", "issuer", "issue date", "expiration date", "credential id", "url"),
    "achievements": ("title", "award", "issuer", "date", "description"),
}
ALIASES = {"full name": "name", "employer": "company", "job title": "designation",
           "university": "institution", "certificate": "name", "mobile": "phone",
           "mobile number": "phone", "phone number": "phone", "role": "designation",
           "organization": "company", "position": "designation", "college": "institution",
           "major": "specialization", "branch": "specialization", "gpa": "cgpa",
           "issued by": "issuer", "credential url": "url", "tech stack": "technologies"}
EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]{1,64}@[\w.-]{1,190}\.[a-zA-Z]{2,63}\b")
PHONE = re.compile(r"(?<!\w)\+?\d[\d ().-]{7,22}\d(?!\w)")
LINK = re.compile(r"(?<![\w@./-])(?:https?://|www\.|github\.com/|linkedin\.com/in/)[^\s|<>]{1,512}", re.I)
NAME = re.compile(r"[^\W\d_][^\W\d_'-]{0,39}(?:['-][^\W\d_]{1,40})?", re.UNICODE)
SEPARATOR = re.compile(r"[,;|•]")
DATE = re.compile(r"(\d{4})(?:-(0[1-9]|1[012]))?")
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DEGREE = re.compile(r"(?:[BM]\.?\s?(?:Sc|Tech|Eng|CA|BA|Com|E)|Ph\.?D|Bachelor|Master|Diploma)\b", re.I)


CONTACT_SPLIT = re.compile(r"[|\u2022;]|\s(?=(?:email|phone|mobile|github|linkedin|location|portfolio)\s{0,4}:)", re.I)
JOB_WORD = re.compile(r"\b(?:engineer|developer|analyst|designer|intern|manager|consultant|administrator|"
                      r"scientist|architect|specialist|technician|lead|trainee|associate|programmer)\b", re.I)
NOT_NAME = re.compile(r"\b(?:resume|curriculum|vitae|student|fresher|profile|summary|contact|skills)\b", re.I)
INLINE_SKILL = re.compile(r"^(?:technical skills|skills|technology stack|technical expertise|skill set)\s*:\s*(\S.*)$", re.I)
SKILL_LABELS = {"languages", "programming languages", "frameworks", "databases", "tools", "cloud",
                "platforms", "devops", "libraries", "technologies", "skills", "cloud platforms"}


def layout_lines(page_number, page_data):
    for block in page_data["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            text = normalize("NFC", "".join(span["text"] for span in line["spans"])).strip()
            if text:
                yield Line(page_number, tuple(line["bbox"]), text)


def sections(lines):
    """Split at an empty vertical gutter only when both sides have headings."""
    for _, page in groupby(lines, key=lambda line: line.page):
        page = list(page)
        # A full-width contact header can bridge otherwise independent columns.
        first_heading = min((line.bounds[1] for line in page if heading(line)), default=None)
        if first_heading is not None and page[0].page == 1:
            header = [line for line in page if line.bounds[3] <= first_heading]
            if header:
                yield "personal", [Evidence("personal", line) for line in
                                   sorted(header, key=lambda line: (line.bounds[1], line.bounds[0]))]
                page = [line for line in page if line.bounds[3] > first_heading]
        ordered = sorted(page, key=lambda line: line.bounds[0])
        right = ordered[0].bounds[2]
        gap, cut = 0, 0
        for index, line in enumerate(ordered[1:], 1):
            if line.bounds[0] - right > gap:
                gap, cut = line.bounds[0] - right, index
            right = max(right, line.bounds[2])
        columns = [ordered[:cut], ordered[cut:]]
        if gap < 24 or not all(any(heading(row) for row in col) for col in columns):
            columns = [ordered]
        for column in columns:
            section = "personal" if column[0].page == 1 else "other"
            rows = []
            for line in sorted(column, key=lambda row: (row.bounds[1], row.bounds[0])):
                title = heading(line)
                if title:
                    if rows:
                        yield section, rows
                    section, rows = title, []
                    if title == "skills" and INLINE_SKILL.match(line.text):
                        rows.append(Evidence(section, line))
                else:
                    rows.append(Evidence(section, line))
            if rows:
                yield section, rows


def heading(line):
    if INLINE_SKILL.match(line.text):
        return "skills"
    return SECTION.get(" ".join(line.text.casefold().rstrip(":").split()))


def label_value(text):
    label, _, value = text.partition(":")
    key = label.strip().casefold()
    return ALIASES.get(key, key), value.strip()


def name_header(text):
    """Validate the name without changing its spelling or punctuation."""
    if not 2 <= len(text) <= 100 or JOB_WORD.search(text) or NOT_NAME.search(text):
        return False
    if DEGREE.match(text) or LINK.search(text):
        return False
    parts = []
    for word in text.split():
        # A dot may join initials to either side of a name, never two full words.
        group = word.removesuffix(".").split(".")
        if len(group) > 5 or not all(NAME.fullmatch(piece) for piece in group):
            return False
        if "." in word and (sum(len(piece) > 1 for piece in group) > 1
                            or (len(group) == 1 and len(group[0]) > 1)):
            return False
        parts.extend(group)
    return 2 <= len(parts) <= 5 and any(len(piece) > 1 for piece in parts)


def contacts(rows):
    matches = {key: [] for key in FIELDS["personal"]}
    first = 0
    if rows and rows[0].line.text.strip(" :").casefold() in {"resume", "curriculum vitae", "cv"}:
        first = 1
    for index, source in enumerate(rows):
        for part, fragment in enumerate(CONTACT_SPLIT.split(source.line.text)):
            text = fragment.strip()
            key, value = label_value(text)
            if key in ("name", "location") and value:
                matches[key].append((value, source))
            if index == first and part == 0 and name_header(text):
                matches["name"].append((text, source))
            for match in LINK.finditer(text):
                url = match.group().rstrip(".,;)]")
                host = url.lower().split("://")[-1].split("/")[0].removeprefix("www.")
                if host in ("github.com", "linkedin.com"):
                    matches[host.split(".")[0]].append((url, source))
                elif key == "portfolio":
                    matches[key].append((url, source))
            plain = LINK.sub(" ", text)
            for match in EMAIL.finditer(plain):
                matches["email"].append((match.group(), source))
            for match in PHONE.finditer(EMAIL.sub(" ", plain)):
                number = match.group()
                if 9 <= sum(c.isdigit() for c in number) <= 15 and not re.fullmatch(
                        r"(?:\d{1,2}[.-])?\d{4}\s*-\s*(?:\d{1,2}[.-])?\d{4}", number):
                    matches["phone"].append((number, source))
    return {key: resolve(items, direct=key != "name" or all(
        label_value(source.line.text)[0] == "name" for _, source in items
    )) for key, items in matches.items()}


MONTH = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
         r"jul(?:y)?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")
STAMP = rf"(?:(?:{MONTH}\.?[ ,]{{1,3}}|(?:0?[1-9]|1[012])/)?(?:19|20)\d{{2}}(?:-(?:0[1-9]|1[012]))?)"
PERIOD = re.compile(rf"({STAMP})\s{{0,4}}(?:[-\u2013\u2014]|to)\s{{0,4}}({STAMP}|present|current|now)$", re.I)
ORG_SUFFIX = re.compile(r"\b(?:inc|llc|ltd|limited|corp|corporation|technologies|solutions|systems|labs)\.?$", re.I)
SCHOOL = re.compile(r"\b(?:university|college|institute|polytechnic|school)\b", re.I)
BULLET = re.compile(r"^[-*\u2022\u25cf\u25aa]\s*")
SPLIT_ROLE = re.compile(r"\s+(?:at|@|[-\u2013\u2014])\s+|\s*\|\s*", re.I)
AWARD = re.compile(r"\b(?:award|prize|winner|medal|runner.up|place|rank|scholarship|finalist)\b", re.I)


def normal_date(value):
    month = re.fullmatch(rf"({MONTH})\.?[ ,]{{1,3}}(\d{{4}})", value, re.I)
    if month:
        return f"{month[2]}-{MONTHS.index(month[1][:3].lower()) + 1:02}"
    numeric = re.fullmatch(r"(0?[1-9]|1[012])/(\d{4})", value)
    return f"{numeric[2]}-{int(numeric[1]):02}" if numeric else value


def inferred_values(section, text):
    """Only interpret short, recognizable record lines. Keep the original Evidence."""
    if len(text) > 512:
        return {}
    original = text
    bullet = BULLET.match(text)
    text = BULLET.sub("", text).strip()
    result = {}
    if section in ("experience", "education"):
        candidate = text.rstrip(")") if "(" in text and text.endswith(")") else text
        period = PERIOD.search(candidate)
        if period and (not period.start() or text[period.start()-1] in " |,("):
            text = text[:period.start()].rstrip(" |,(")
            result["start date"] = normal_date(period[1])
            if section == "education":
                if period[2].casefold() not in {"present", "current", "now"}:
                    result["graduation date"] = normal_date(period[2])
            elif period[2].casefold() in {"present", "current", "now"}:
                result["current status"] = period[2]
            else:
                result["end date"] = normal_date(period[2])
    if section == "experience":
        parts = [part.strip() for part in SPLIT_ROLE.split(text)]
        if (len(parts) == 2 and all(0 < len(t) <= 100 and len(t.split()) <= 10 for t in parts)
                and bool(JOB_WORD.search(parts[0])) != bool(JOB_WORD.search(parts[1]))):
            role, company = parts if JOB_WORD.search(parts[0]) else parts[::-1]
            if not re.match(r"^(?:worked|built|managed|supported|led|developed|collaborated)\b", role, re.I):
                result.update(designation=role, company=company)
        elif re.match(r"^(?:built|managed|led|worked|improved|created|developed|maintained|supported|deployed)\b", text, re.I):
            return {"responsibilities": BULLET.sub("", original).strip()}
        elif (not bullet and len(parts) == 1 and len(text.split()) <= 8
              and not any(c in text for c in ".:;") and JOB_WORD.search(text)
              and re.search(r"\b(?:engineer|developer|analyst|intern|manager|scientist|architect|lead|trainee|consultant)$", text, re.I)):
            result["designation"] = text
        elif (not bullet and 2 <= len(text.split()) <= 8 and ORG_SUFFIX.search(text)
              and ":" not in text and text[0].isupper()):
            result["company"] = text
        elif bullet and text:
            # A responsibility mentioning a project timeline is not an employment period.
            return {"responsibilities": BULLET.sub("", original).strip()}
    elif section == "education":
        for item in re.split(r"[,|]", text):
            item = item.strip()
            if DEGREE.match(item):
                degree = re.split(r"\s+in\s+", item, maxsplit=1, flags=re.I)
                result["degree"] = degree[0]
                if len(degree) > 1 and degree[1]:
                    result["specialization"] = degree[1]
            elif grade := re.fullmatch(r"(?:CGPA|GPA)\s*[-:=]?\s*(\d{1,2}(?:\.\d{1,3})?(?:/\d{1,2})?)", item, re.I):
                result["cgpa"] = grade[1]
            elif SCHOOL.search(item) and len(item.split()) <= 16:
                result["institution"] = item
    elif section == "certifications" and text and ":" not in text and not LINK.search(text):
        if not DATE.fullmatch(normal_date(text)) and not PERIOD.fullmatch(text):
            result["name"] = text
    elif section == "achievements" and text and (bullet or AWARD.search(text)):
        result["title"] = text
    return result


def record(section, rows):
    matches = {key: [] for key in FIELDS[section]}
    inferred = set()
    for source, values, direct in rows:
        for key, value in values.items():
            if key.endswith("date"):
                value = normal_date(value)
            matches[key].append((value, source))
            if not direct:
                inferred.add(key)
    duties = matches.pop("responsibilities") if "responsibilities" in inferred else []
    fields = {key: resolve(items, direct=key not in inferred) for key, items in matches.items()}
    if duties:
        fields["responsibilities"] = Field("extracted", "medium", " ".join(v for v, _ in duties),
                                           tuple(source for _, source in duties))
    for start, end in (("start date", "end date"), ("start date", "graduation date"),
                       ("issue date", "expiration date")):
        if end not in fields:
            continue
        a, b = fields[start], fields[end]
        if a.value and b.value and DATE.fullmatch(a.value) and DATE.fullmatch(b.value):
            precision = min(len(a.value), len(b.value))
            if a.value[:precision] > b.value[:precision]:
                fields[start] = fields[end] = Field("uncertain", "uncertain", None, a.sources + b.sources)
    return fields


def parse(lines):
    if not lines or len(lines) > 20_000 or sum(len(line.text) for line in lines) > 1_000_000:
        raise ExtractionFailure("Unsupported layout size")
    output = {key: [] for key in FIELDS if key != "personal"}
    output["skills"] = []
    output["has_projects"] = False
    personal = []
    for section, rows in sections(lines):
        if section == "projects":
            output["has_projects"] = True
        if section == "personal":
            personal.extend(rows)
        elif section in FIELDS:
            anchor = FIELDS[section][0]
            group = []
            seen = set()
            for row in rows:
                key, value = label_value(row.line.text)
                direct = key in FIELDS[section] and bool(value)
                values = {key: value} if direct else inferred_values(section, row.line.text)
                if not values:
                    continue
                if ((anchor in seen and anchor in values) or
                        (section == "experience" and "designation" in seen and "designation" in values)):
                    output[section].append(record(section, group))
                    group, seen = [], set()
                seen.update(values)
                group.append((row, values, direct))
            if group:
                output[section].append(record(section, group))
        if section in ("skills", "experience", "projects"):
            for row in rows:
                key, value = label_value(row.line.text)
                if section == "skills":
                    inline = INLINE_SKILL.match(row.line.text)
                    value = inline[1] if inline else row.line.text
                    category, listed = label_value(value)
                    if category in SKILL_LABELS and listed:
                        value = listed
                elif key not in ("skills", "technologies"):
                    continue
                for item in SEPARATOR.split(value):
                    if item.strip():
                        output["skills"].append(resolve([(item, row)], direct=False))
                    if len(output["skills"]) > 2000:
                        raise ExtractionFailure("Too many mentions")
    output["personal"] = contacts(personal)
    return output
