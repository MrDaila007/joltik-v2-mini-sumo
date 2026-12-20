# Joltik journal

This folder is an Obsidian vault. Open `journal/` in Obsidian, not the repository root.

Project documentation, agent rules, role descriptions, skills, reports, notes in this vault, and Git commit messages are written in English.

## Layout

| Path | Purpose |
| --- | --- |
| `00-Index.md` | Map of content |
| `daily/YYYY-MM-DD.md` | Session log for that day |
| `decisions/` | Accepted engineering and process decisions |
| `plans/` | Work plans |
| `changes/` | Large edits and translations |
| `templates/` | Note templates |

## How to write

After each work session, update or create `daily/YYYY-MM-DD.md`.

Write a separate note when the session produces:

- a decision: `decisions/YYYY-MM-DD-slug.md`
- a plan: `plans/YYYY-MM-DD-slug.md`
- a large change: `changes/YYYY-MM-DD-slug.md`

Use YAML front matter with `date`, `type`, `area`, and `status`. Link related notes with `[[wiki links]]`.

New decisions belong here. Domain folders such as `PCB/docs/` keep a short pointer to the journal note.

Templates live in `templates/`. Daily notes use `templates/daily.md`.
