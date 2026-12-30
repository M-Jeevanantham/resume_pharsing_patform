"""Strict Phase 06 probe. Never use the fallback to pass a model check."""
from importlib.metadata import version

from app.modules.fullstack import SKILLS
from app.modules.screening import claims, recognizer


def verify():
    aliases = {alias.casefold(): skill for skill, names in SKILLS.items() for alias in names}
    _, nlp, matcher = recognizer(tuple(aliases.items()))
    if matcher is None or nlp is None:
        raise RuntimeError("Phase 06 requires the spaCy runtime for this check.")
    if nlp.meta.get("name") != "core_web_sm" or nlp.meta.get("version") != version("en_core_web_sm"):
        raise RuntimeError("The installed English model did not load.")
    example = nlp.make_doc("Amazon Web Services, K8s and Kubernetes")
    matched = {example[start:end].text.casefold() for _, start, end in matcher(example)}
    if not {"amazon web services", "k8s", "kubernetes"} <= matched:
        raise RuntimeError("PhraseMatcher failed the direct alias probe.")
    confirmed, possible = claims(
        "Amazon Web Services, K8s and Kubernetes. No experience with Docker. Currently learning SQL.",
        SKILLS,
    )
    if confirmed != ["aws", "kubernetes"] or possible:
        raise RuntimeError("Context or duplicate handling failed.")
    if claims("Kubernets", SKILLS) != ([], ["kubernetes"]):
        raise RuntimeError("Fuzzy-only evidence received credit.")
    print("PASS: spaCy", version("spacy"), "en_core_web_sm", nlp.meta["version"],
          "PhraseMatcher, claim context, deduplication and RapidFuzz", version("rapidfuzz"))


if __name__ == "__main__":
    verify()
