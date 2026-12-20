---
key: JOLTIK-61
title: Sync the Paseo board across PCs with git CSV and task documents
status: done
priority: high
due_date: 
parent_key: 
labels: 
updated_at: 2026-12-20T16:34:55.105Z
---

# JOLTIK-61: Sync the Paseo board across PCs with git CSV and task documents

- Status: `done`
- Priority: `high`
- Labels: (none)
- Parent: (none)
- Due: (none)

## Description

Keep the local Paseo Tasks board in sync across PCs through the git snapshot in `tasks/`.

## Requirements
- Export the local `JOLTIK` board to `tasks/board.csv`, `tasks/labels.csv`, `tasks/BOARD.md`, and `tasks/items/JOLTIK-N.md`.
- Import that snapshot on another PC by matching `JOLTIK` keys. Create missing cards in key order on a fresh project.
- Do not copy `~/.paseo/plugin-data/tasks/tasks.db` between machines.
- Store repo-relative source links in the snapshot. Rewrite them to the local checkout on import.
- Treat comments as history in the Markdown files. Do not replay comments on import unless `--with-comments` is set.

## Sources
- `tasks/README.md`
- `journal/decisions/2026-12-20-paseo-board-git-sync.md`

## Subtasks

(none)

## Comments

### 2026-12-20T16:33:17.630Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to In Progress by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

### 2026-12-20T16:33:17.631Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Priority changed to High by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

### 2026-12-20T16:34:55.010Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Exported the local JOLTIK board to the git snapshot in `tasks/`.

- `tasks/board.csv`, `tasks/labels.csv`, `tasks/project.json`, `tasks/BOARD.md`
- `tasks/items/JOLTIK-1.md` through `JOLTIK-61.md`
- `python3 tasks/scripts/export_board.py` and `python3 tasks/scripts/import_board.py`
- Dry-run import on this PC reported no local card changes after export

The second PC pulls git, reads the CSV and task documents, then imports into its local Tasks plugin. Do not copy `tasks.db`.

### 2026-12-20T16:34:55.106Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Done by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
