from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Project:
    id: int
    user_id: int
    title: str
    description: str = ""
    due_date: str = ""
    tasks: list[int] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            tasks=data.get("tasks", []),
        )
