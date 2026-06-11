from __future__ import annotations

import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any


DEFAULT_DATA_FILE = Path("data/project_data.json")


def empty_store() -> dict[str, Any]:
    return {
        "next_ids": {"users": 1, "projects": 1, "tasks": 1},
        "users": [],
        "projects": [],
        "tasks": [],
    }


def load_store(path: Path) -> dict[str, Any]:
    if not path.exists():
        return empty_store()

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Could not read {path}: invalid JSON ({exc}).")

    defaults = empty_store()
    for key, value in defaults.items():
        data.setdefault(key, value)
    for key, value in defaults["next_ids"].items():
        data["next_ids"].setdefault(key, value)
    return data


def save_store(path: Path, store: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
    ) as temp_file:
        json.dump(store, temp_file, indent=2)
        temp_file.write("\n")
        temp_name = temp_file.name

    Path(temp_name).replace(path)


def next_id(store: dict[str, Any], collection: str) -> int:
    value = store["next_ids"][collection]
    store["next_ids"][collection] += 1
    return value
