# Paseo Tasks board snapshot

The Paseo Tasks plugin stores the Joltik board in a local SQLite database on each PC. That database is not a shared server, and copying `tasks.db` between machines is unsafe. This folder is the git snapshot that the second PC uses to refresh its local board.

## Files

| Path | Purpose |
| --- | --- |
| `board.csv` | One row per task or subtask: key, status, priority, labels, parent, document path |
| `labels.csv` | Project labels and colors |
| `project.json` | Project name, prefix, and next task number |
| `BOARD.md` | Human-readable board index |
| `items/JOLTIK-N.md` | Task or subtask description, child list, and comment history |
| `scripts/export_board.py` | Write the snapshot from the local Paseo board |
| `scripts/import_board.py` | Apply the snapshot to the local Paseo board |

`board.csv` is the machine index. The Markdown files hold the long descriptions and subtask lists. Import checks that titles and statuses in those documents match the CSV.

## Two-PC loop

Work on one PC at a time for the same task keys.

1. On the PC that finished work: `python3 tasks/scripts/export_board.py`
2. Commit and push the `tasks/` snapshot with the rest of the work, when the owner asks for a commit.
3. On the other PC: `git pull`
4. Read `tasks/BOARD.md` and the open `tasks/items/JOLTIK-N.md` files.
5. Refresh the local Paseo board: `python3 tasks/scripts/import_board.py`
6. Continue from the imported statuses.

A fresh PC needs the Tasks plugin, then:

```bash
git pull
python3 tasks/scripts/import_board.py --dry-run
python3 tasks/scripts/import_board.py
```

Import creates the `JOLTIK` project and labels if they are missing. New cards are created in key order so `JOLTIK-1` stays `JOLTIK-1`. If the local board already has later keys and is missing an earlier key, import stops instead of shifting numbers.

## What is synced

- Task and subtask keys, titles, descriptions, status, priority, due date, labels, and parent links
- Project name, prefix, and labels

Comments are exported into the Markdown history. Import does not replay them unless `--with-comments` is set, because a second import would otherwise duplicate the thread. Agent sessions, attachments, and local Paseo IDs stay on the machine that created them.

Source links in the snapshot are repository-relative. Import rewrites those links to the local checkout path.

## Commands

```bash
python3 tasks/scripts/export_board.py
python3 tasks/scripts/import_board.py --dry-run
python3 tasks/scripts/import_board.py
```

Set `PASEO_TASKS_CLI` if `paseo-tasks` is not on `PATH` and not at `~/.paseo/plugin-data/tasks/bin/paseo-tasks`.

## Limits

- Git is the transport. There is no live merge of two local boards.
- If both PCs edit the board before a pull, merge the `tasks/` files in git, then import.
- Import does not delete local cards that are absent from the snapshot.
- Do not copy `~/.paseo/plugin-data/tasks/tasks.db`.

Agent skill: `.grok/skills/paseo-board-sync/SKILL.md`.

Decision record: [journal/decisions/2026-12-20-paseo-board-git-sync.md](../journal/decisions/2026-12-20-paseo-board-git-sync.md).
