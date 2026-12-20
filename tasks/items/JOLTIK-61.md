---
key: JOLTIK-61
title: Sync the Paseo board across PCs with git CSV and task documents
status: done
priority: high
due_date: 
parent_key: 
labels: 
updated_at: 2026-12-20T16:39:08.600Z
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

(none)
