# PCB tools and redeploy

Recorded 2026-12-20. Use this note to bring up the same environment on another machine.
This document does not describe the robot working boards.

After install:

```bash
cd PCB
source scripts/pcb-env.sh
make check-deps
make check-mcp
make smoke
```

`make smoke` rebuilds only `smoke-test/led-3v3/`. Do not touch boards in `boards/`.

## What must already be on the machine

These programs are not part of the repository. The check machine had these versions:

| Item | Version on this machine | Why |
| --- | --- | --- |
| KiCad Flatpak `org.kicad.KiCad` | 10.0.9 | schematic, board, `kicad-cli`, Python with `pcbnew` |
| Flatpak | system | run KiCad |
| Python | 3.12.3 | project venv |
| Node.js | 24.24.0 | KiCad MCP |
| npm | with Node.js | build KiCad MCP |
| Java | 21.0.13.1 | Freerouting |
| git | system | skill and MCP clones |
| curl | system | MCP checks |

KiCad here is installed as Flatpak. An older `apt` KiCad package was not installed.
Host Python does not import `pcbnew`. Therefore KiBot, KiKit, and MCP use Flatpak Python.

Optional:

- Codex CLI on this machine was 0.177.4
- Grok reads `.grok/config.toml` and `.grok/agents/`

## What is in git

- `PCB/scripts/`, `PCB/Makefile`, `PCB/requirements.txt`, `PCB/requirements.lock`
- wrappers `PCB/tools/bin/kicad-cli`, `kicad-python`, `kibot`, `kikit`
- `PCB/AGENTS.md`, roles in `PCB/.codex/agents/`, `PCB/.grok/agents/`, and copies at the repository root
- MCP configs `.codex/config.toml` and `.grok/config.toml` in `PCB/` and at the root
- skill links `PCB/.agents/skills/` and root `.agents/skills`
- local adapter `PCB/.agents/skills/pcb-codex-adapter/`
- smoke project `PCB/smoke-test/led-3v3/*.kicad_*` and library tables
- this note, `docs/environment.md`, and saved ERC/DRC reports

Skill links are relative and point into `PCB/vendor/`. The vendor clones themselves are not stored in git: they contain their own `.git`. `scripts/install_skills.sh` restores them.

## What is rebuilt on a new machine

These directories are local and not in git:

| Path | What it is |
| --- | --- |
| `PCB/.venv/` | SKiDL 3.0.0, KiBot 1.9.1, KiKit 1.8.1 and dependencies from `requirements.lock` |
| `PCB/tools/py314-site/` | numpy and shapely for Flatpak Python 3.14 |
| `PCB/tools/ngspice/` | ngspice-42 extracted without `sudo` |
| `PCB/tools/bin/ngspice` | link to that ngspice |
| `PCB/tools/freerouting/freerouting-2.0.1.jar` | Freerouting 2.0.1, revision `fd6615d779d208917567f539d283b700a6095140` |
| `PCB/vendor/` | skill clones at pinned SHAs |
| KiCad MCP directory outside the repository | server 2.10.0 |

`sudo` on the check machine required a password, so ngspice was not installed system-wide.

## Skills

`scripts/install_skills.sh` clones the repositories and checks them out at these commits:

| Repository | SHA | License |
| --- | --- | --- |
| https://github.com/aklofas/kicad-happy | `6b9767e19979cdef91631573753b1547efdbeab9` | MIT |
| https://github.com/hminhphi/kicad-pcb-workflow | `7d457ccd2f8246f9cb9e9ef71db79e9de0bae45d` | MIT |
| https://github.com/studio-edul/pcb-layout-skill | `62921624db3dffdb0afa097f6b270f68acde3c4d` | MIT |
| https://github.com/nickkraakman/skidl-skills | `1b33fb9151b69c5f9c3009f50b0ec3868f3da038` | MIT |
| https://github.com/ChengminLi/AI-PCB-layout | `e1b9a64ac9ac306647fa30094932fb792d17e373` | CC-BY-4.0 |

The `skidl-skills` branch is `master`. The others are cloned and then switched to the SHA.

## KiCad MCP

The server is not in this repository. On the check machine it was built here:

- directory: `/home/danila/KiCAD-MCP-Server`
- version: 2.10.0
- commit: `069e08bf48f44dc8ff648841eb76273d059b7e5d`
- license: MIT
- entry: `dist/index.js`
- `KICAD_PYTHON`: `/home/danila/KiCAD-MCP-Server/.venv/bin/python`

This `python` is a shell wrapper. It starts Flatpak KiCad and the interpreter `.venv/flatpak/bin/python`. Inside Flatpak that is Python 3.14.10, and `pcbnew` reports `10.0.9`. Server packages live in `.venv/flatpak/lib/python3.14/site-packages`. The server dependency list is its own `requirements.txt`.

The upstream instructions suggest installing KiCad from `apt`. On a machine with Flatpak 10.0.9, skip that step.

Build the server from its README:

```bash
git clone https://github.com/mixelpixx/KiCAD-MCP-Server.git
cd KiCAD-MCP-Server
git checkout --detach 069e08bf48f44dc8ff648841eb76273d059b7e5d
npm install
npm run build
```

After the build, `KICAD_PYTHON` must point at a Python that imports `pcbnew` inside Flatpak. Wrapper used on this machine:

```sh
#!/bin/sh
exec /usr/bin/flatpak run \
  --env=KICAD10_SYMBOL_DIR=/app/extensions/Library/symbols \
  --env=KICAD10_FOOTPRINT_DIR=/app/extensions/Library/footprints \
  --env=KICAD10_3DMODEL_DIR=/app/extensions/Library/3dmodels \
  --command=/path/to/KiCAD-MCP-Server/.venv/flatpak/bin/python \
  org.kicad.KiCad "$@"
```

Replace `/path/to/KiCAD-MCP-Server` with the directory on the new machine. Then write the same directory into four files:

- `PCB/.grok/config.toml`
- `PCB/.codex/config.toml`
- `.grok/config.toml`
- `.codex/config.toml`

Those files currently contain absolute paths from this machine: server `args` and `KICAD_PYTHON`. The Node command here is `/usr/bin/node`.

`pcbparts` needs no key: `https://pcbparts.dev/mcp`. During the check the server answered as version 0.11.2.

Do not connect a second MCP that writes to KiCad. SheetsData is not connected: it needs OAuth or an API key, and some calls are paid.

## ngspice and Freerouting

If system ngspice cannot be installed:

```bash
apt-get download ngspice
dpkg-deb -x ngspice_*.deb PCB/tools/ngspice
ln -sfn "$PWD/PCB/tools/ngspice/usr/bin/ngspice" PCB/tools/bin/ngspice
```

Run the command from the repository root. During the check the binary reported `ngspice-42`.

Freerouting is not stored in git; the JAR is about 66 MiB. The file must live at `PCB/tools/freerouting/freerouting-2.0.1.jar`. Source: releases at https://github.com/freerouting/freerouting/releases. Freerouting was not run on the smoke board.

## Order on a new machine

1. Install Flatpak KiCad 10, Node.js, Java, git, curl, and Python 3.
2. Clone this repository.
3. Build KiCad MCP at the pinned commit and make a Python that can see `pcbnew`.
4. Place the Freerouting JAR and ngspice.
5. Edit the four MCP configs and set `KICAD_MCP_SERVER` and `KICAD_PYTHON` if needed.
6. From `PCB/`, run `scripts/install_env.sh`. The script creates `.venv`, installs `requirements.txt`, puts numpy/shapely into `tools/py314-site`, runs `install_skills.sh` and `write_agents.py`, then `check_deps.sh`.
7. Open a trusted project in Codex or restart Grok, otherwise project MCP and roles may not appear.
8. Run `make check-mcp` and `make smoke`.

`scripts/pcb-env.sh` first takes this machine's KiCad library paths. If a directory is already gone, it looks for Flatpak libraries in `/var/lib/flatpak/runtime` and `~/.local/share/flatpak/runtime`. The `tools/bin/kicad-cli` wrapper strips those host paths so Flatpak uses its own tables.

DigiKey, Mouser, element14, and LCSC keys were not set. Without them, live search with those skills was not checked. Catalog search used `pcbparts`.

## Intentionally left out of the install

- `PCB/.venv/`, `tools/ngspice/`, `tools/py314-site/`, Freerouting JAR
- logs `reports/review/skill-test-logs/` and generated `smoke-test/**/analysis`, `build`, `fab`, `fab-skill`
- `PCB/HANDOFF.md` and boards in `boards/`: that is robot work, not tool install
- CAD files and CAD agents
