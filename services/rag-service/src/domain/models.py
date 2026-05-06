from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Vector:
    values: tuple[float, ...]

    @classmethod
    def from_iterable(cls, it) -> "Vector":
        return cls(values=tuple(float(x) for x in it))

    @property
    def dim(self) -> int:
        return len(self.values)


Role = Literal["user", "assistant"]


@dataclass(frozen=True)
class Message:
    role: Role
    content: str


@dataclass(frozen=True)
class Citation:
    page_number: int
    snippet: str
    score: float
    source: str


@dataclass(frozen=True)
class Answer:
    text: str
    citations: list[Citation] = field(default_factory=list)
