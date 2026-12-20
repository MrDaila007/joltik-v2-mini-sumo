---
date: 2026-12-20
type: change
area: repo
status: accepted
tags:
  - change
  - tasks
  - paseo
---

# Paseo board git snapshot

## Why

The second PC needs the current `JOLTIK` tasks and subtasks without sharing the local Paseo SQLite database.

## Files

- Added `tasks/README.md`, `tasks/board.csv`, `tasks/labels.csv`, `tasks/project.json`, `tasks/BOARD.md`, and `tasks/items/JOLTIK-*.md`.
- Added `tasks/scripts/export_board.py`, `tasks/scripts/import_board.py`, and `tasks/scripts/board_sync.py`.
- Pointed `AGENTS.md` at the snapshot workflow.
- Added the `paseo-board-sync` skill in `.grok/skills/paseo-board-sync/SKILL.md`.
- Recorded the decision in [[decisions/2026-12-20-paseo-board-git-sync]].

## Result

The repository now holds a portable snapshot of the local Paseo board. The second PC can pull the CSV and task documents, then import them into its own Tasks plugin.

## Verification

- Export wrote 61 tasks, `JOLTIK-1` through `JOLTIK-61`.
- Snapshot Markdown uses repository-relative source links.
- `python3 tasks/scripts/import_board.py --dry-run` reported no local changes on this PC after export.

## Links

- Daily: [[daily/2026-12-20]]
- Decision: [[decisions/2026-12-20-paseo-board-git-sync]]
- Snapshot: `../../tasks/README.md`
