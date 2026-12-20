# PCB Designer Agent — окружение

Документ фиксирует установленное окружение, версии, проверки и оставшиеся ручные действия.
Дата проверки: 2026-12-20.
Повторная установка на другой машине: [tools-deploy.md](tools-deploy.md).

## Запуск

```bash
cd /home/danila/Documents/joltik-v2-mini-sumo/PCB
source scripts/pcb-env.sh
make check-deps
make check-mcp
```

Новый проект:

```bash
scripts/new_pcb_project.sh my_board
```

Smoke-тест:

```bash
make smoke
```

Codex: открыть доверенный проект и читать `PCB/AGENTS.md`. Роли лежат в `.codex/agents/`.
Grok: `grok inspect` из `PCB/` показывает проектные скиллы, агентов и MCP `kicad`/`pcbparts`.

## Обновление

```bash
PCB/scripts/install_skills.sh
PCB/scripts/install_env.sh
python3 PCB/scripts/write_agents.py
```

`install_skills.sh` заново клонирует vendor-репозитории на зафиксированные SHA и обновляет ссылки скиллов.
Не обновлять SHA без отдельной проверки.

## Инструменты

| Инструмент | Версия | Где |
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
| KiCad MCP | 2.10.0 | `/home/danila/KiCAD-MCP-Server` |

## Скиллы

| Репозиторий | SHA | Лицензия |
| --- | --- | --- |
| aklofas/kicad-happy | `6b9767e19979cdef91631573753b1547efdbeab9` | MIT |
| hminhphi/kicad-pcb-workflow | `7d457ccd2f8246f9cb9e9ef71db79e9de0bae45d` | MIT |
| studio-edul/pcb-layout-skill | `62921624db3dffdb0afa097f6b270f68acde3c4d` | MIT |
| nickkraakman/skidl-skills | `1b33fb9151b69c5f9c3009f50b0ec3868f3da038` | MIT |
| ChengminLi/AI-PCB-layout | `e1b9a64ac9ac306647fa30094932fb792d17e373` | CC-BY-4.0 |

Установленные скиллы: `kicad`, `spice`, `emc`, `datasheets`, `bom`, `digikey`, `mouser`, `lcsc`, `element14`, `jlcpcb`, `pcbway`, `pcb-design-workflow`, `kicad-mcp`, `pcb-schematic`, `pcb-placement`, `pcb-routing`, `pcb-verify`, `pcb-current-check`, `pcb-fab-export`, `pcb-layout-design`, `power-pcb-design`, `find-part`, `erc-rules`, `new-circuit`, `design-review`, `pcb-codex-adapter`.

## MCP

| Сервер | Статус | Примечание |
| --- | --- | --- |
| kicad | Работает | Handshake, 260 tools. SHA `069e08bf48f44dc8ff648841eb76273d059b7e5d`, MIT |
| pcbparts | Работает | `https://pcbparts.dev/mcp`, version 0.11.2, 17 tools, без ключа |
| SheetsData | Не подключён | OAuth/API key, часть вызовов платная |
| tylerwagler/KiCad-MCP | Не установлен | Основной KiCad MCP совместим; второй writer запрещён |

## Проверки

| Проверка | Результат |
| --- | --- |
| `make check-deps` | Все пункты OK |
| MCP handshake KiCad | OK, server `kicad-mcp-server` 2.10.0 |
| MCP handshake pcbparts | OK, server `pcbparts` 0.11.2 |
| `grok mcp doctor` | kicad и pcbparts healthy |
| Поиск деталей | `jlc_search` вернул C2286 KT-0603R и другие LED 0603 |
| Pinout/аналоги | `jlc_get_pinout` и `jlc_find_alternatives` для C2286 выполнены |
| Поиск посадочных мест MCP | `search_footprints LED_0603` нашёл `LED_SMD:LED_0603_1608Metric` |
| `search_symbols` | Сервер вернул timeout 30 s. Для пинов использован `list_symbol_pins` |
| Схема smoke | `smoke-test/led-3v3/led_3v3.kicad_sch` создана MCP |
| Плата smoke | 4 footprint, контур 30×20 mm, 11 дорожек |
| ERC | 0 нарушений, `reports/erc/led_3v3.erc.json` |
| DRC | 0 нарушений, 0 unconnected, 0 parity, `reports/drc/led_3v3.drc.json` |
| BOM / Gerber / Drill / PnP | Экспортированы в `smoke-test/led-3v3/fab/` |
| Открытие файлов | `pcbnew.LoadBoard` загрузил плату; `kicad-cli sch export pdf` построил PDF схемы |
| ngspice | Делитель 3.3 V / 10k / 10k дал `V(out)=1.65 V` |
| SKiDL | `Part("Device","R")` загрузил пины 1 и 2 |
| Рабочие платы | `boards/` не изменялись |

Чистый ERC/DRC smoke-платы не делает её производственной. Даташит производителя C2286 не читался. EasyEDA pinout C2286: pin 1 = A, pin 2 = K. Библиотека KiCad `Device:LED` / `LED_0603_1608Metric`: pin/pad 1 = K, pad 2 = A. Это расхождение нужно закрыть даташитом до любой сборки.

Первая автотрассировка MCP `route_pad_to_pad` дала пересечения и КЗ. Плата переразведена скриптом `scripts/repair_smoke_route.py`. Критические цепи нельзя оставлять слепому pad-to-pad.

## Ограничения

- KiCad стоит как Flatpak. `apt` candidate 9.0.9 не ставился, чтобы не заменить 10.0.9.
- Host Python не импортирует `pcbnew`. KiBot и KiKit запускаются через Flatpak Python 3.14 и `tools/py314-site`.
- `sudo` на этой машине требует пароль. ngspice извлечён из `.deb` в `tools/ngspice`.
- Текущая сессия Grok, начатая до записи MCP-конфига, может не показать tools `kicad`/`pcbparts` до перезапуска. `grok mcp doctor` из `PCB/` уже видит оба сервера.
- `codex mcp list` показывает пользовательский `kicad`, но не `pcbparts`. Проектный `.codex/config.toml` подхватывается только у trusted project.
- Distributor skills требуют API-ключей и не проверялись живыми запросами.
- Freerouting на smoke-плате не запускался: плата разведена вручную скриптом.
- GUI KiCad в этой сессии не открывался. Проверены загрузка платы Python API и PDF схемы.
- После очистки кэша pip свободно около 1,1 ГиБ. Новые тяжёлые пакеты ставить только после освобождения места.

## Ручные действия

1. Перезапустить Codex/Grok в доверенном `PCB/`, чтобы сессия увидела MCP и агентов.
2. При необходимости системного ngspice: `sudo apt-get install ngspice`.
3. Для DigiKey/Mouser/LCSC skills задать ключи, если они понадобятся.
4. SheetsData подключать только после отдельного согласия: OAuth или API key и платёжный план.
5. Перед изготовлением любой платы прочитать даташиты и провести независимое ревью.
