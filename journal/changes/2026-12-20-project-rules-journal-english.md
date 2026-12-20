---
date: 2026-12-20
type: change
area: repo
status: accepted
tags:
  - change
  - documentation
---

# Project rules, journal, and English documentation

## Why

The owner asked to update working rules, log actions in an Obsidian journal, and keep project documentation, skills, and role descriptions in English.

## Files

- Added `journal/` vault, templates, and first notes.
- Updated root `AGENTS.md`, `CLAUDE.md`, and `README.md`.
- Translated `CAD/AGENTS.md`, `CAD/CLAUDE.md`, `CAD/SETUP_CAD_AGENT.md`, and `CAD/docs/agent-deploy.md`.
- Translated `PCB/AGENTS.md`, `PCB/README.md`, `PCB/HANDOFF.md`, and current PCB docs and reports.
- Added pointers in `PCB/docs/design-decisions/`.
- Ignored Obsidian workspace state in `.gitignore`.

## Result

Project working notes and agent instructions are in English. Session history lives in `journal/`.

## Verification

Search project Markdown for Cyrillic after the translation pass. Vendored `FIRMWARE/Lib/GyverMotor/README.md` may still contain Russian.

## Links

- Daily: [[daily/2026-12-20]]
- Decision: [[decisions/2026-12-20-project-docs-and-journal]]
- Plan: [[plans/2026-12-20-docs-english-and-journal]]
