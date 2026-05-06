from dataclasses import dataclass


@dataclass(frozen=True)
class Vector:
    values: tuple[float, ...]

    @classmethod
    def from_iterable(cls, it) -> "Vector":
        return cls(values=tuple(float(x) for x in it))

    @property
    def dim(self) -> int:
        return len(self.values)
