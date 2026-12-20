---
name: paseo-board-sync
description: >
  Sync the local Paseo Tasks JOLTIK board with the git snapshot in tasks/.
  Use when the user asks to sync the board, export or import tasks, refresh
  JOLTIK cards on a second PC, pull fresh tasks or subtasks, or when starting
  work that depends on current Paseo task status. Also use after creating or
  updating board cards so tasks/board.csv and tasks/items stay current.
  Slash command: /paseo-board-sync
---

# Paseo board sync

Paseo Tasks is local to each PC. The shared board is the git snapshot in `tasks/`. Read `tasks/README.md` for the file layout, limits, and command list. Use the scripts there; do not copy `tasks.db`.

## Start of work or second PC

1. Read `tasks/BOARD.md` and the open `tasks/items/JOLTIK-N.md` files, including subtasks.
2. If the owner asked to take the latest git snapshot, or this checkout was just pulled, refresh the local board:

```bash
python3 tasks/scripts/import_board.py --dry-run
python3 tasks/scripts/import_board.py
```

3. Pull git only when the owner asked to pull or to take the other PC's snapshot.
4. If the tasks MCP namespace fails, use `~/.paseo/plugin-data/tasks/bin/paseo-tasks`. Set `PASEO_TASKS_CLI` if that path differs.

Import matches `JOLTIK` keys, creates a missing project and labels, and creates missing cards in key order. It does not replay comments unless `--with-comments` is set. It does not delete local cards that are absent from the snapshot.

## After board changes

Export before ending the session or handing work to the other PC:

```bash
python3 tasks/scripts/export_board.py
```

Then confirm `tasks/board.csv`, `tasks/BOARD.md`, and `tasks/items/` match the local board. Commit only when the owner asks.

## Conflicts

If both PCs edited the board before a pull, merge the `tasks/` files in git, then import. Do not overwrite one local `tasks.db` with the other.
