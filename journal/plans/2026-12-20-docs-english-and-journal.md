---
date: 2026-12-20
type: plan
area: repo
status: accepted
tags:
  - plan
  - documentation
---

# English documentation and Obsidian journal

## Objective

Put project rules, documentation, and the work journal on one English Obsidian workflow.

## Scope

- Create `journal/` as an Obsidian vault.
- Update root, CAD, and PCB agent rules.
- Translate current Russian project documentation.
- Leave vendored libraries and existing firmware comments unchanged.

## Steps

1. Add vault folders, templates, and the first notes.
2. Update `AGENTS.md`, `CLAUDE.md`, `CAD/AGENTS.md`, and `PCB/AGENTS.md`.
3. Translate CAD and PCB Russian Markdown.
4. Point domain decision folders at `journal/decisions/`.
5. Check that project Markdown no longer contains Russian, except vendored files.

## Acceptance

- `journal/` opens as a vault and contains daily, decision, plan, and change notes for this work.
- Agent rules describe English documentation and journal logging.
- Current project docs listed in the change note are in English.

## Links

- Daily: [[daily/2026-12-20]]
- Decision: [[decisions/2026-12-20-project-docs-and-journal]]
