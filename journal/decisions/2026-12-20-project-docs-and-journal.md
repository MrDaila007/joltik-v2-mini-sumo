---
date: 2026-12-20
type: decision
area: repo
status: accepted
tags:
  - decision
  - documentation
  - journal
---

# Project documentation language and Obsidian journal

## Context

CAD and PCB agent rules, several READMEs, and review notes were in Russian. Skills and role files were already in English. The repository had no shared log of edits, decisions, and plans.

## Decision

1. Project documentation, agent rules, role descriptions, skills, reports, journal notes, and Git commit messages are written in English.
2. Chat with the owner may stay in Russian.
3. The working journal is an Obsidian vault in `journal/`.
4. After each work session, agents write `journal/daily/YYYY-MM-DD.md`.
5. Decisions, plans, and large changes get separate notes with wiki links.
6. New decisions are stored in `journal/decisions/`. Domain folders keep a short pointer.
7. Vendored third-party files stay unchanged.

## Consequences

- Agents read `AGENTS.md` and write the journal as part of finishing work.
- `PCB/docs/design-decisions/` remains as a pointer folder for older notes.
- Obsidian local UI state is not committed.

## Alternatives considered

- Keep domain decision folders as the canonical store.
- Use the whole repository as the Obsidian vault.
- Translate only agent rules and leave older Russian reports in place.

## Links

- Daily: [[daily/2026-12-20]]
- Plan: [[plans/2026-12-20-docs-english-and-journal]]
- Change: [[changes/2026-12-20-project-rules-journal-english]]
