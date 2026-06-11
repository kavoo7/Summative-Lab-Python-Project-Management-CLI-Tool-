from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class User:
    id: int
    name: str
    email: str = ""
    projects: list[int] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=data["id"],
            name=data["name"],
            email=data.get("email", ""),
            projects=data.get("projects", []),
        )
