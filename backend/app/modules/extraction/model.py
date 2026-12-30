"""Private Phase 05 values. Never use these objects as response models."""
from dataclasses import dataclass, field
from math import isfinite
from typing import Literal

Bounds = tuple[float, float, float, float]
Confidence = Literal["high", "medium", "uncertain"]
State = Literal["extracted", "not_present", "uncertain"]


class ExtractionFailure(Exception):
    """Abort the whole operation. A failed parse is never an empty resume."""


@dataclass(frozen=True, slots=True)
class Line:
    page: int
    bounds: Bounds
    text: str = field(repr=False)

    def __post_init__(self):
        x, y, right, bottom = self.bounds
        if (self.page < 1 or not all(map(isfinite, self.bounds))
                or x >= right or y >= bottom):
            raise ExtractionFailure("Invalid layout")


@dataclass(frozen=True, slots=True)
class Evidence:
    section: str
    line: Line = field(repr=False)


@dataclass(frozen=True, slots=True)
class Field:
    state: State = "not_present"
    confidence: Confidence | None = None
    value: str | None = field(default=None, repr=False)
    sources: tuple[Evidence, ...] = field(default=(), repr=False)

    def __post_init__(self):
        if self.state == "not_present":
            valid = self.confidence is None and self.value is None and not self.sources
        elif self.state == "uncertain":
            valid = self.confidence == "uncertain" and self.value is None and self.sources
        else:
            valid = (self.state == "extracted" and self.confidence in ("medium", "high")
                     and self.value and self.value.strip() and self.sources)
        if not valid:
            raise ExtractionFailure("Inconsistent field evidence")


def resolve(matches: list[tuple[str, Evidence]], *, direct=True) -> Field:
    if not matches:
        return Field()
    sources = tuple(source for _, source in matches)
    values = {value.strip() for value, _ in matches}
    if len(values) != 1:
        return Field("uncertain", "uncertain", None, sources)
    return Field("extracted", "high" if direct else "medium", values.pop(), sources)
