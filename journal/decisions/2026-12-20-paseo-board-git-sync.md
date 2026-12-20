---
date: 2026-12-20
type: decision
area: repo
status: accepted
tags:
  - decision
  - tasks
  - paseo
---

# Sync the Paseo Tasks board through a git snapshot

## Context

Work on Joltik V2 now happens on two PCs. The Paseo Tasks plugin keeps the `JOLTIK` board in a local SQLite database on each daemon. The plugin has no export or import command, and copying `tasks.db` between machines is unsafe.

## Decision

1. The shared board snapshot lives in `tasks/` and is transported by git.
2. `tasks/board.csv` is the machine index. `tasks/items/JOLTIK-N.md` holds each task or subtask description, child list, and comment history.
3. `python3 tasks/scripts/export_board.py` writes the snapshot from the local board.
4. `python3 tasks/scripts/import_board.py` applies the snapshot to the local board by matching `JOLTIK` keys.
5. A fresh project creates missing cards in key order so the keys stay stable.
6. Snapshot source links are repository-relative. Import rewrites them to the local checkout.
7. Comments stay in the Markdown history. Import does not replay them unless `--with-comments` is set.
8. Do not copy `~/.paseo/plugin-data/tasks/tasks.db` between PCs.

## Consequences

- Before starting on the second PC, pull git, read `tasks/BOARD.md`, and import the snapshot.
- After finishing board changes, export the snapshot and include `tasks/` in the next requested commit.
- Two PCs should not edit the same keys before a pull. If they do, merge the `tasks/` files in git, then import.
- Import does not delete local cards that are absent from the snapshot.

## Alternatives considered

- Copy the local Tasks SQLite database between PCs.
- Keep the board only in Paseo and retype tasks on the second machine.
- Use a hosted tracker instead of the local Paseo plugin.

## Links

- Daily: [[daily/2026-12-20]]
- Change: [[changes/2026-12-20-paseo-board-git-sync]]
- Snapshot: `../../tasks/README.md`
