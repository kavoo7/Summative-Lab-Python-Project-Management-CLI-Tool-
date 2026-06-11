# CLI Project Management Tool

A Python command-line tool for administrators to manage users, projects, and tasks with JSON persistence.

## File Structure

```text
main.py                 CLI entry point
project_manager.py      Compatibility wrapper for main.py
models/
  user.py               User class
  project.py            Project class
  task.py               Task class
utils/
  storage.py            JSON save/load helpers
  display.py            CLI table output helper
data/
  project_data.json     Local JSON storage, created when commands are run
requirements.txt        External dependency list
```

## Data Relationships

- One user can have many projects.
- One project can have many tasks.
- A task belongs to one project and can be assigned to one user.

## Attributes

- Users: `name`, `email`
- Projects: `title`, `description`, `due_date`
- Tasks: `title`, `status`, `assigned_to`

## Run

```bash
python3 main.py --help
```

Or use the shorter launcher from this project folder:

```bash
./pm --help
```

Data is saved to `data/project_data.json` by default. To use a different file:

```bash
python3 main.py --data-file /tmp/team.json view-users
```

## Example CLI Actions

Create a user:

```bash
python3 main.py add-user --name "Alex" --email "alex@example.com"
```

Short version:

```bash
./pm add-user --name "Alex" --email "alex@example.com"
```

Add a project for a user:

```bash
python3 main.py add-project --user "Alex" --title "CLI Tool" --description "Build a project management CLI" --due-date "2026-07-01"
```

Add a task to a project:

```bash
python3 main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to "Alex"
```

View records:

```bash
python3 main.py view-users
python3 main.py view-projects
python3 main.py view-tasks
```

Update records:

```bash
python3 main.py update-user "Alex" --email "alex.dev@example.com"
python3 main.py update-project "CLI Tool" --due-date "2026-07-15"
python3 main.py update-task "Implement add-task" --status "done"
```
