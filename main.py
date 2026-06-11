#!/usr/bin/env python3
"""CLI entry point for the project management tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from models import Project, Task, User
from utils.display import print_table
from utils.storage import DEFAULT_DATA_FILE, load_store, next_id, save_store


VALID_TASK_STATUSES = {"todo", "in-progress", "done"}


def get_data_file(args: argparse.Namespace) -> Path:
    return Path(args.data_file) if args.data_file else DEFAULT_DATA_FILE


def find_by_id_or_field(
    records: list[dict[str, Any]],
    value: str,
    label: str,
    field: str,
) -> dict[str, Any]:
    if value.isdigit():
        for record in records:
            if record["id"] == int(value):
                return record

    matches = [
        record
        for record in records
        if record.get(field, "").lower() == value.lower()
    ]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        ids = ", ".join(str(record["id"]) for record in matches)
        raise SystemExit(f"Multiple {label}s match {value!r}. Use one of these ids: {ids}.")

    raise SystemExit(f"No {label} found for {value!r}.")


def find_user(store: dict[str, Any], value: str) -> dict[str, Any]:
    return find_by_id_or_field(store["users"], value, "user", "name")


def find_project(store: dict[str, Any], value: str) -> dict[str, Any]:
    return find_by_id_or_field(store["projects"], value, "project", "title")


def find_task(store: dict[str, Any], value: str) -> dict[str, Any]:
    return find_by_id_or_field(store["tasks"], value, "task", "title")


def user_name(store: dict[str, Any], user_id: int | None) -> str:
    if user_id is None:
        return "-"
    user = next((item for item in store["users"] if item["id"] == user_id), None)
    return user["name"] if user else f"unknown-user-{user_id}"


def project_title(store: dict[str, Any], project_id: int) -> str:
    project = next((item for item in store["projects"] if item["id"] == project_id), None)
    return project["title"] if project else f"unknown-project-{project_id}"


def add_user(args: argparse.Namespace) -> None:
    path = get_data_file(args)
    store = load_store(path)
    if any(user["name"].lower() == args.name.lower() for user in store["users"]):
        raise SystemExit(f"User {args.name!r} already exists.")

    user = User(
        id=next_id(store, "users"),
        name=args.name,
        email=args.email or "",
    )
    store["users"].append(user.to_dict())
    save_store(path, store)
    print(f"Added user #{user.id}: {user.name}")


def view_users(args: argparse.Namespace) -> None:
    store = load_store(get_data_file(args))
    rows = []
    for user_data in store["users"]:
        user = User.from_dict(user_data)
        project_names = [
            project["title"]
            for project in store["projects"]
            if project["id"] in user.projects
        ]
        rows.append(
            [
                user.id,
                user.name,
                user.email or "-",
                ", ".join(project_names) or "-",
            ]
        )
    print_table(["ID", "Name", "Email", "Projects"], rows)


def update_user(args: argparse.Namespace) -> None:
    path = get_data_file(args)
    store = load_store(path)
    user = find_user(store, args.user)
    if args.name:
        user["name"] = args.name
    if args.email is not None:
        user["email"] = args.email
    save_store(path, store)
    print(f"Updated user #{user['id']}: {user['name']}")


def add_project(args: argparse.Namespace) -> None:
    path = get_data_file(args)
    store = load_store(path)
    user = find_user(store, args.user)

    project = Project(
        id=next_id(store, "projects"),
        user_id=user["id"],
        title=args.title,
        description=args.description or "",
        due_date=args.due_date or "",
    )
    store["projects"].append(project.to_dict())
    user.setdefault("projects", []).append(project.id)
    save_store(path, store)
    print(f"Added project #{project.id}: {project.title} for {user['name']}")


def view_projects(args: argparse.Namespace) -> None:
    store = load_store(get_data_file(args))
    projects = store["projects"]
    if args.user:
        user = find_user(store, args.user)
        projects = [project for project in projects if project["user_id"] == user["id"]]

    rows = []
    for project_data in projects:
        project = Project.from_dict(project_data)
        rows.append(
            [
                project.id,
                project.title,
                user_name(store, project.user_id),
                project.due_date or "-",
                len(project.tasks),
                project.description or "-",
            ]
        )
    print_table(["ID", "Title", "Owner", "Due Date", "Tasks", "Description"], rows)


def update_project(args: argparse.Namespace) -> None:
    path = get_data_file(args)
    store = load_store(path)
    project = find_project(store, args.project)

    if args.title:
        project["title"] = args.title
    if args.description is not None:
        project["description"] = args.description
    if args.due_date is not None:
        project["due_date"] = args.due_date
    if args.user:
        old_user = next(
            (user for user in store["users"] if user["id"] == project["user_id"]),
            None,
        )
        new_user = find_user(store, args.user)
        if old_user:
            old_user["projects"] = [
                project_id
                for project_id in old_user.get("projects", [])
                if project_id != project["id"]
            ]
        if project["id"] not in new_user.setdefault("projects", []):
            new_user["projects"].append(project["id"])
        project["user_id"] = new_user["id"]

    save_store(path, store)
    print(f"Updated project #{project['id']}: {project['title']}")


def add_task(args: argparse.Namespace) -> None:
    path = get_data_file(args)
    store = load_store(path)
    project = find_project(store, args.project)
    assigned_to = find_user(store, args.assigned_to)["id"] if args.assigned_to else None

    task = Task(
        id=next_id(store, "tasks"),
        project_id=project["id"],
        title=args.title,
        status=args.status,
        assigned_to=assigned_to,
    )
    store["tasks"].append(task.to_dict())
    project.setdefault("tasks", []).append(task.id)
    save_store(path, store)
    print(f"Added task #{task.id}: {task.title} to {project['title']}")


def view_tasks(args: argparse.Namespace) -> None:
    store = load_store(get_data_file(args))
    tasks = store["tasks"]
    if args.project:
        project = find_project(store, args.project)
        tasks = [task for task in tasks if task["project_id"] == project["id"]]

    rows = []
    for task_data in tasks:
        task = Task.from_dict(task_data)
        rows.append(
            [
                task.id,
                task.title,
                project_title(store, task.project_id),
                task.status,
                user_name(store, task.assigned_to),
            ]
        )
    print_table(["ID", "Title", "Project", "Status", "Assigned To"], rows)


def update_task(args: argparse.Namespace) -> None:
    path = get_data_file(args)
    store = load_store(path)
    task = find_task(store, args.task)

    if args.title:
        task["title"] = args.title
    if args.status:
        task["status"] = args.status
    if args.assigned_to is not None:
        task["assigned_to"] = find_user(store, args.assigned_to)["id"]
    if args.project:
        old_project = next(
            (project for project in store["projects"] if project["id"] == task["project_id"]),
            None,
        )
        new_project = find_project(store, args.project)
        if old_project:
            old_project["tasks"] = [
                task_id
                for task_id in old_project.get("tasks", [])
                if task_id != task["id"]
            ]
        if task["id"] not in new_project.setdefault("tasks", []):
            new_project["tasks"].append(task["id"])
        task["project_id"] = new_project["id"]

    save_store(path, store)
    print(f"Updated task #{task['id']}: {task['title']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage users, projects, and tasks from the command line."
    )
    parser.add_argument(
        "--data-file",
        help=f"JSON data file path. Defaults to {DEFAULT_DATA_FILE}.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_user_parser = subparsers.add_parser("add-user", help="Create a user.")
    add_user_parser.add_argument("--name", required=True)
    add_user_parser.add_argument("--email", default="")
    add_user_parser.set_defaults(func=add_user)

    view_users_parser = subparsers.add_parser("view-users", help="View users.")
    view_users_parser.set_defaults(func=view_users)

    update_user_parser = subparsers.add_parser("update-user", help="Update a user.")
    update_user_parser.add_argument("user", help="User id or name.")
    update_user_parser.add_argument("--name")
    update_user_parser.add_argument("--email")
    update_user_parser.set_defaults(func=update_user)

    add_project_parser = subparsers.add_parser("add-project", help="Create a project.")
    add_project_parser.add_argument("--user", required=True, help="Owner user id or name.")
    add_project_parser.add_argument("--title", required=True)
    add_project_parser.add_argument("--description", default="")
    add_project_parser.add_argument("--due-date", default="")
    add_project_parser.set_defaults(func=add_project)

    view_projects_parser = subparsers.add_parser("view-projects", help="View projects.")
    view_projects_parser.add_argument("--user", help="Only show projects for this user.")
    view_projects_parser.set_defaults(func=view_projects)

    update_project_parser = subparsers.add_parser(
        "update-project",
        help="Update a project.",
    )
    update_project_parser.add_argument("project", help="Project id or title.")
    update_project_parser.add_argument("--user", help="Move project to another user.")
    update_project_parser.add_argument("--title")
    update_project_parser.add_argument("--description")
    update_project_parser.add_argument("--due-date")
    update_project_parser.set_defaults(func=update_project)

    add_task_parser = subparsers.add_parser("add-task", help="Create a task.")
    add_task_parser.add_argument("--project", required=True, help="Project id or title.")
    add_task_parser.add_argument("--title", required=True)
    add_task_parser.add_argument(
        "--status",
        choices=sorted(VALID_TASK_STATUSES),
        default="todo",
    )
    add_task_parser.add_argument("--assigned-to", help="Assigned user id or name.")
    add_task_parser.set_defaults(func=add_task)

    view_tasks_parser = subparsers.add_parser("view-tasks", help="View tasks.")
    view_tasks_parser.add_argument("--project", help="Only show tasks for this project.")
    view_tasks_parser.set_defaults(func=view_tasks)

    update_task_parser = subparsers.add_parser("update-task", help="Update a task.")
    update_task_parser.add_argument("task", help="Task id or title.")
    update_task_parser.add_argument("--project", help="Move task to another project.")
    update_task_parser.add_argument("--title")
    update_task_parser.add_argument("--status", choices=sorted(VALID_TASK_STATUSES))
    update_task_parser.add_argument("--assigned-to", help="Assigned user id or name.")
    update_task_parser.set_defaults(func=update_task)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
