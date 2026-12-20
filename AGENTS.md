# Joltik V2 repository agents

Firmware guidance stays in `CLAUDE.md`.

CAD agent work uses `CAD/AGENTS.md`. Start FreeCAD, SolidCraft, MCP, and CAD skills from that file.

PCB and electronics work uses `PCB/AGENTS.md`. Start KiCad, MCP, and hardware roles from that file. Do not edit `PCB/boards/` for environment smoke tests; use `PCB/smoke-test/`.

## Language

Project documentation, agent rules, role descriptions, skills, reports, journal notes, and Git commit messages are written in English.

Chat with the owner may stay in Russian. Vendored third-party files stay in their original language.

Write commit subjects and bodies in English. Do not add AI attribution to commits.

## Documentation

Write Markdown with a clear title, date when the note is a record, and links to source files.

Keep calculations, unverified values, and measured values labeled as such.

Do not invent measurements, simulation results, or datasheet numbers.

## Journal

The working log is the Obsidian vault in `journal/`. Open that folder in Obsidian.

After each work session, write or update `journal/daily/YYYY-MM-DD.md`.

Record these as separate notes with wiki links:

- decisions: `journal/decisions/YYYY-MM-DD-slug.md`
- plans: `journal/plans/YYYY-MM-DD-slug.md`
- large changes: `journal/changes/YYYY-MM-DD-slug.md`

Use the templates in `journal/templates/`. New engineering decisions belong in `journal/decisions/`. Domain folders keep a short pointer to the journal note.

See `journal/README.md` and `journal/00-Index.md`.
