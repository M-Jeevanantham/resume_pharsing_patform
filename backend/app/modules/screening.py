"""Local claim classification and checks for the approved sample configurations."""
import re
from app.core.diagnostics import log
from functools import lru_cache
from rapidfuzz import process, fuzz

DICTIONARY_VERSION = "2026.12.25"
PROFILE_VERSION = "D041.1"
ALGORITHM_VERSION = "GWSC.2"


@lru_cache(maxsize=2)
def recognizer(entries):
    aliases = dict(entries)
    names = "|".join(map(re.escape, sorted(aliases, key=len, reverse=True)))
    exact = re.compile(r"(?<![\w+#])(?:" + names + r")(?![\w+#])")
    try:
        import spacy
        from spacy.matcher import PhraseMatcher
        try:
            nlp = spacy.load("en_core_web_sm", exclude=["tok2vec", "tagger", "parser",
                                                    "attribute_ruler", "lemmatizer", "ner"])
        except OSError:
            nlp = spacy.blank("en")
        matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        matcher.add("SKILL", list(nlp.tokenizer.pipe(aliases.keys())))
        return exact, nlp, matcher
    except (ImportError, OSError):
        log.warning("PHRASE_MATCHER_UNAVAILABLE")
        return exact, None, None


def profile_report(profile, confirmed, possible):
    groups = {}
    for name, weights in profile.items():
        total = sum(weights.values())
        earned = sum(weight for skill, weight in weights.items() if skill in confirmed)
        extra = sum(weight for skill, weight in weights.items() if skill in possible)
        groups[name] = {"weight":total, "earned":earned, "possible":earned + extra,
                        "coverage":earned / total if total else 0,
                        "matched":sorted(set(weights) & set(confirmed)),
                        "uncertain":sorted(set(weights) & set(possible)),
                        "missing":sorted(set(weights) - set(confirmed) - set(possible))}
    return {"groups":groups, "lower":sum(g["earned"] for g in groups.values()),
            "upper":sum(g["possible"] for g in groups.values())}


CLAUSE = re.compile(r"[;\n!?]|\.(?=\s|$)|\b(?:but|however|whereas)\b", re.I)
CONTEXT = re.compile(
    r"(?P<excluded>\b(?:no|not|never|without|lack(?:ing)?|interested in|interest in|"
    r"(?<!machine )(?<!deep )learning|want to learn|planning to learn|aspiring to|studying)\b)"
    r"|(?P<possible>\b(?:possibly|maybe|basic exposure to|unsure|uncertain|familiarity with)\b)"
    r"|(?P<positive>\b(?:built|developed|implemented|proficient in|skilled in)\b)", re.I)
CONTACT = re.compile(r"https?://\S+|www\.\S+|(?<!\S)\S+@\S+", re.I)


def claims(text, dictionary, evidence=None):
    aliases = {alias.casefold(): skill for skill, names in dictionary.items() for alias in names}
    terms, nlp, matcher = recognizer(tuple(aliases.items()))
    fuzzy_names = [name for name in aliases if len(name) >= 7 and name.isalpha()]
    fuzzy_budget = 500
    confirmed, possible = set(), set()
    for clause in CLAUSE.split(CONTACT.sub(" ", text.casefold())):
        if not clause.strip():
            continue
        hits = {(m.start(), m.group()) for m in terms.finditer(clause)}
        if matcher is not None and len(clause) <= 4096:
            doc = nlp.make_doc(clause)
            for _, start, end in matcher(doc):
                span = doc[start:end]
                if span.text in aliases:
                    hits.add((span.start_char, span.text))
        if fuzzy_budget and len(clause) <= 512 and not CONTEXT.search(clause):
            for token in re.findall(r"\b[a-z]{7,28}\b", clause):
                if token in aliases:
                    continue
                suggestion = process.extractOne(token, fuzzy_names, scorer=fuzz.ratio, score_cutoff=86)
                if suggestion:
                    possible.add(aliases[suggestion[0]])
                fuzzy_budget -= 1
                if not fuzzy_budget:
                    break
        contexts = iter(CONTEXT.finditer(clause))
        marker = next(contexts, None)
        state = "positive"
        for position, alias in sorted(hits):
            while marker and marker.start() < position:
                state = marker.lastgroup
                marker = next(contexts, None)
            skill = aliases[alias]
            if state == "excluded":
                continue
            if state == "possible" or (alias in {"js", "ts", "ml"} and not clause.strip().startswith("skills:")):
                possible.add(skill)
            else:
                confirmed.add(skill)
                if evidence is not None:
                    evidence.setdefault(skill, alias)
    return sorted(confirmed), sorted(possible - confirmed)


def valid_profile(profile):
    weights = [weight for group in profile.values() for weight in group.values()]
    return all(type(w) in (float, int) and w >= 0 for w in weights) and sum(weights) == 100


def valid_bank(bank):
    return (len(bank) == 20 and all(
        len(q) == 6 and all(isinstance(v, str) and v.strip() for v in q)
        and len({v.strip().casefold() for v in q[1:5]}) == 4 and q[5] in ("A", "B", "C", "D")
        for q in bank) and len({q[0].strip().casefold() for q in bank}) == 20)
