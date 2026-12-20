# PCB Designer Agent — environment

This document records the installed environment, versions, checks, and remaining manual actions.
Check date: 2026-12-20.
Redeploy on another machine: [tools-deploy.md](tools-deploy.md).

## Start

```bash
cd <repo-root>/PCB
source scripts/pcb-env.sh
make check-deps
make check-mcp
```

New project:

```bash
scripts/new_pcb_project.sh my_board
```

Smoke test:

```bash
make smoke
```

Codex: open a trusted project and read `PCB/AGENTS.md`. Roles live in `.codex/agents/`.
Grok: `grok inspect` from `PCB/` shows project skills, agents, and MCP `kicad`/`pcbparts`.

## Update

```bash
PCB/scripts/install_skills.sh
PCB/scripts/install_env.sh
python3 PCB/scripts/write_agents.py
```

`install_skills.sh` reclones vendor repositories at the pinned SHAs and refreshes skill links.
Do not update SHAs without a separate check.

## Tools

| Tool | Version | Where |
| --- | --- | --- |
| KiCad Flatpak | 10.0.9 | `org.kicad.KiCad` |
| kicad-cli | 10.0.9 | `PCB/tools/bin/kicad-cli` |
| Python host | 3.12.3 | system |
| Python KiCad | 3.14.10 | Flatpak |
| Node.js | 24.24.0 | system |
| Java | 21.0.13.1 | system |
| SKiDL | 3.0.0 | `PCB/.venv` |
| KiBot | 1.9.1 | `PCB/tools/bin/kibot` |
| KiKit | 1.8.1 | `PCB/tools/bin/kikit` |
| ngspice | 42 | `PCB/tools/bin/ngspice` |
| Freerouting | 2.0.1 | `PCB/tools/freerouting/freerouting-2.0.1.jar` |
| Codex CLI | 0.177.4 | system |
| KiCad MCP | 2.10.0 | `$KICAD_MCP_DIR` |

## Skills

| Repository | SHA | License |
| --- | --- | --- |
| aklofas/kicad-happy | `6b9767e19979cdef91631573753b1547efdbeab9` | MIT |
| hminhphi/kicad-pcb-workflow | `7d457ccd2f8246f9cb9e9ef71db79e9de0bae45d` | MIT |
| studio-edul/pcb-layout-skill | `62921624db3dffdb0afa097f6b270f68acde3c4d` | MIT |
| nickkraakman/skidl-skills | `1b33fb9151b69c5f9c3009f50b0ec3868f3da038` | MIT |
| ChengminLi/AI-PCB-layout | `e1b9a64ac9ac306647fa30094932fb792d17e373` | CC-BY-4.0 |

Installed skills: `kicad`, `spice`, `emc`, `datasheets`, `bom`, `digikey`, `mouser`, `lcsc`, `element14`, `jlcpcb`, `pcbway`, `pcb-design-workflow`, `kicad-mcp`, `pcb-schematic`, `pcb-placement`, `pcb-routing`, `pcb-verify`, `pcb-current-check`, `pcb-fab-export`, `pcb-layout-design`, `power-pcb-design`, `find-part`, `erc-rules`, `new-circuit`, `design-review`, `pcb-codex-adapter`.

## MCP

| Server | Status | Note |
| --- | --- | --- |
| kicad | Working | Handshake, 260 tools. SHA `069e08bf48f44dc8ff648841eb76273d059b7e5d`, MIT |
| pcbparts | Working | `https://pcbparts.dev/mcp`, version 0.11.2, 17 tools, no key |
| SheetsData | Not connected | OAuth/API key, some calls are paid |
| tylerwagler/KiCad-MCP | Not installed | Primary KiCad MCP is compatible; a second writer is forbidden |

## Checks

| Check | Result |
| --- | --- |
| `make check-deps` | All items OK |
| MCP handshake KiCad | OK, server `kicad-mcp-server` 2.10.0 |
| MCP handshake pcbparts | OK, server `pcbparts` 0.11.2 |
| `grok mcp doctor` | kicad and pcbparts healthy |
| Part search | `jlc_search` returned C2286 KT-0603R and other 0603 LEDs |
| Pinout/alternatives | `jlc_get_pinout` and `jlc_find_alternatives` for C2286 completed |
| MCP footprint search | `search_footprints LED_0603` found `LED_SMD:LED_0603_1608Metric` |
| `search_symbols` | Server returned a 30 s timeout. Pins were read with `list_symbol_pins` |
| Smoke schematic | `smoke-test/led-3v3/led_3v3.kicad_sch` created by MCP |
| Smoke board | 4 footprints, 30×20 mm outline, 11 tracks |
| ERC | 0 violations, `reports/erc/led_3v3.erc.json` |
| DRC | 0 violations, 0 unconnected, 0 parity, `reports/drc/led_3v3.drc.json` |
| BOM / Gerber / Drill / PnP | Exported to `smoke-test/led-3v3/fab/` |
| File open | `pcbnew.LoadBoard` loaded the board; `kicad-cli sch export pdf` built the schematic PDF |
| ngspice | Divider 3.3 V / 10k / 10k gave `V(out)=1.65 V` |
| SKiDL | `Part("Device","R")` loaded pins 1 and 2 |
| Working boards | `boards/` were not changed |

Clean ERC/DRC on the smoke board does not make it production-ready. The C2286 manufacturer datasheet was not read. EasyEDA pinout C2286: pin 1 = A, pin 2 = K. KiCad library `Device:LED` / `LED_0603_1608Metric`: pin/pad 1 = K, pad 2 = A. This mismatch must be closed with the datasheet before any assembly.

The first MCP autoroute `route_pad_to_pad` produced crossings and shorts. The board was rerouted with `scripts/repair_smoke_route.py`. Critical nets must not be left to blind pad-to-pad routing.

## Limits

- KiCad is installed as Flatpak. The `apt` candidate 9.0.9 was not installed, so it would not replace 10.0.9.
- Host Python does not import `pcbnew`. KiBot and KiKit run through Flatpak Python 3.14 and `tools/py314-site`.
- `sudo` on this machine requires a password. ngspice was extracted from a `.deb` into `tools/ngspice`.
- A Grok session started before the MCP config was written may not show `kicad`/`pcbparts` tools until restart. `grok mcp doctor` from `PCB/` already sees both servers.
- `codex mcp list` shows the user `kicad` server but not `pcbparts`. The project `.codex/config.toml` is loaded only for a trusted project.
- Distributor skills need API keys and were not checked with live requests.
- Freerouting was not run on the smoke board: the board was routed by script.
- KiCad GUI was not opened in this session. Board load through the Python API and schematic PDF were checked.
- After pip cache cleanup about 1.1 GiB is free. Install new heavy packages only after freeing space.

## Manual actions

1. Restart Codex/Grok in trusted `PCB/` so the session sees MCP and agents.
2. If system ngspice is needed: `sudo apt-get install ngspice`.
3. Set DigiKey/Mouser/LCSC keys if those skills are needed.
4. Connect SheetsData only after separate consent: OAuth or API key and a payment plan.
5. Before fabricating any board, read datasheets and run an independent review.

## Per-machine paths

No file in the repository holds an absolute machine path. Each machine keeps its own settings in `PCB/scripts/local.env`, which Git ignores.

```bash
cp PCB/scripts/local.env.example PCB/scripts/local.env   # then edit
```

`pcb-env.sh` reads it. The MCP configs in `.codex/`, `.grok/`, and `PCB/` start `scripts/kicad-mcp.sh`, which uses the same file. Defaults: `KICAD_MCP_DIR=$HOME/KiCAD-MCP-Server`. Run Codex or Grok from the repository root or from `PCB/`, because the configs use paths relative to the working directory.

## Brand font

Silkscreen labels use `a_Simpler Bold` (family `a_Simpler`). The file is a dependency, not stored in git because its licence is unknown. Get `a_Simpler Bold.ttf` from the owner, keep it in the repository root (git ignores it) and install it once per machine so KiCad can render it: `mkdir -p ~/.local/share/fonts && cp "a_Simpler Bold.ttf" ~/.local/share/fonts/ && fc-cache -f`. Without it KiCad falls back to another font and the labels change size.

## Java 21 for Freerouting

Freerouting 2.0.1 does not start on Java 17. `pcb-env.sh` sets `FREEROUTING_JAVA` to `tools/jre21/bin/java`. Install per machine without sudo: download a Temurin 21 JRE (`https://api.adoptium.net/v3/binary/latest/21/ga/linux/x64/jre/hotspot/normal/eclipse`) and extract it into `PCB/tools/jre21` with `--strip-components=1`. Git ignores the folder. Run Freerouting with `timeout`, because its pass limit option is ignored.
