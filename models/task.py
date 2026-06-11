from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class Task:
    id: int
    project_id: int
    title: str
    status: str = "todo"
    assigned_to: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=data["id"],
            project_id=data["project_id"],
            title=data["title"],
            status=data.get("status", "todo"),
            assigned_to=data.get("assigned_to"),
        )
