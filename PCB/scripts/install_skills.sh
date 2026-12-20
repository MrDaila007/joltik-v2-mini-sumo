#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENDOR="$PCB_ROOT/vendor"
SKILLS="$PCB_ROOT/.agents/skills"
mkdir -p "$VENDOR" "$SKILLS"

clone_pin() {
  local name="$1" url="$2" sha="$3" branch="${4:-}"
  local dest="$VENDOR/$name"
  if [[ -d "$dest/.git" ]]; then
    git -C "$dest" fetch --depth 1 origin "$sha" || git -C "$dest" fetch origin "$sha"
    git -C "$dest" checkout --detach "$sha"
  else
    if [[ -n "$branch" ]]; then
      git clone --branch "$branch" --single-branch "$url" "$dest"
    else
      git clone "$url" "$dest"
    fi
    git -C "$dest" checkout --detach "$sha"
  fi
  local got
  got="$(git -C "$dest" rev-parse HEAD)"
  if [[ "$got" != "$sha" ]]; then
    echo "SHA mismatch for $name: $got != $sha" >&2
    exit 1
  fi
}

clone_pin kicad-happy https://github.com/aklofas/kicad-happy.git 6b9767e19979cdef91631573753b1547efdbeab9
clone_pin kicad-pcb-workflow https://github.com/hminhphi/kicad-pcb-workflow.git 7d457ccd2f8246f9cb9e9ef71db79e9de0bae45d
clone_pin pcb-layout-skill https://github.com/studio-edul/pcb-layout-skill.git 62921624db3dffdb0afa097f6b270f68acde3c4d
clone_pin skidl-skills https://github.com/nickkraakman/skidl-skills.git 1b33fb9151b69c5f9c3009f50b0ec3868f3da038 master
clone_pin AI-PCB-layout https://github.com/ChengminLi/AI-PCB-layout.git e1b9a64ac9ac306647fa30094932fb792d17e373

link_skill() {
  local name="$1" target="$2"
  ln -sfn "$target" "$SKILLS/$name"
}

link_skill kicad ../../vendor/kicad-happy/skills/kicad
link_skill spice ../../vendor/kicad-happy/skills/spice
link_skill emc ../../vendor/kicad-happy/skills/emc
link_skill datasheets ../../vendor/kicad-happy/skills/datasheets
link_skill bom ../../vendor/kicad-happy/skills/bom
link_skill digikey ../../vendor/kicad-happy/skills/digikey
link_skill mouser ../../vendor/kicad-happy/skills/mouser
link_skill lcsc ../../vendor/kicad-happy/skills/lcsc
link_skill element14 ../../vendor/kicad-happy/skills/element14
link_skill jlcpcb ../../vendor/kicad-happy/skills/jlcpcb
link_skill pcbway ../../vendor/kicad-happy/skills/pcbway
link_skill pcb-design-workflow ../../vendor/kicad-pcb-workflow/skills/pcb-design-workflow
link_skill kicad-mcp ../../vendor/kicad-pcb-workflow/skills/kicad-mcp
link_skill pcb-schematic ../../vendor/kicad-pcb-workflow/skills/pcb-schematic
link_skill pcb-placement ../../vendor/kicad-pcb-workflow/skills/pcb-placement
link_skill pcb-routing ../../vendor/kicad-pcb-workflow/skills/pcb-routing
link_skill pcb-verify ../../vendor/kicad-pcb-workflow/skills/pcb-verify
link_skill pcb-current-check ../../vendor/kicad-pcb-workflow/skills/pcb-current-check
link_skill pcb-fab-export ../../vendor/kicad-pcb-workflow/skills/pcb-fab-export
link_skill pcb-layout-design ../../vendor/pcb-layout-skill/skills/pcb-layout-design
link_skill power-pcb-design ../../vendor/AI-PCB-layout/power-pcb-design
link_skill find-part ../../vendor/skidl-skills/skills/find-part
link_skill erc-rules ../../vendor/skidl-skills/skills/erc-rules
link_skill new-circuit ../../vendor/skidl-skills/skills/new-circuit
link_skill design-review ../../vendor/skidl-skills/skills/design-review

REPO_ROOT="$(cd "$PCB_ROOT/.." && pwd)"
mkdir -p "$REPO_ROOT/.agents"
ln -sfn ../PCB/.agents/skills "$REPO_ROOT/.agents/skills"

echo "skills installed at $SKILLS"
