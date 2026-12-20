# PCB Designer Agent

Главные инструкции для разработки электроники и печатных плат в `PCB/`.
Существующие платы `boards/TA6586` и `boards/DRV8874`, `HANDOFF.md` и `CLAUDE.md` сохраняются.
Smoke-тесты выполняются только в `smoke-test/`.

Перед работой с инструментами:

```bash
source PCB/scripts/pcb-env.sh
```

## Роли

| Роль | Файл Codex | Файл Grok | Ответственность |
| --- | --- | --- | --- |
| PCB Lead Engineer | `.codex/agents/pcb-lead.toml` | `.grok/agents/pcb-lead.md` | ТЗ, архитектура, декомпозиция, финальное решение |
| Circuit Design Engineer | `.codex/agents/circuit-design.toml` | `.grok/agents/circuit-design.md` | Схема, номиналы, защита, ERC |
| Component Engineer | `.codex/agents/component-engineer.toml` | `.grok/agents/component-engineer.md` | Поиск, даташит, pinout, footprint, BOM |
| SPICE Simulation Engineer | `.codex/agents/spice-engineer.toml` | `.grok/agents/spice-engineer.md` | Модели и расчёты ngspice |
| PCB Layout Engineer | `.codex/agents/pcb-layout.toml` | `.grok/agents/pcb-layout.md` | Stackup, размещение, трассировка |
| Power Electronics Engineer | `.codex/agents/power-electronics.toml` | `.grok/agents/power-electronics.md` | Питание, ключи, потери, тепло |
| SI & EMC Engineer | `.codex/agents/si-emc.toml` | `.grok/agents/si-emc.md` | SI, PI, EMC, развязка, земля |
| Verification Engineer | `.codex/agents/verification.toml` | `.grok/agents/verification.md` | Независимое ревью ERC/DRC/DFM |
| Manufacturing Engineer | `.codex/agents/manufacturing.toml` | `.grok/agents/manufacturing.md` | Gerber, drill, BOM, PnP, архив |
| Hardware Bring-up Engineer | `.codex/agents/bringup.toml` | `.grok/agents/bringup.md` | План первого включения и измерений |

Копии тех же ролей лежат в корне репозитория, чтобы Codex и Grok видели их при старте из корня.

## Делегирование

- Lead ставит задачу и принимает этап.
- Схему пишет только Circuit Design или Lead.
- Компоненты и BOM готовит Component Engineer.
- Плату пишет только PCB Layout.
- Power и SI/EMC ревью не правят плату сами: они возвращают список правок Layout.
- Verification не редактирует проверяемые файлы.
- Manufacturing экспортирует файлы после ревью, если пользователь не просил черновик.
- Один агент пишет один `.kicad_sch` или `.kicad_pcb` в момент времени. Перед записью закрыть редактор KiCad.

## Скиллы и приоритет

Скиллы лежат в `PCB/.agents/skills/`. Оригиналы — в `PCB/vendor/`. Адаптер: `pcb-codex-adapter`.

1. `pcb-design-workflow` — сквозная процедура платы.
2. `pcb-schematic`, `pcb-placement`, `pcb-routing`, `pcb-verify`, `pcb-fab-export`, `kicad-mcp` — исполнение в KiCad.
3. `pcb-layout-design` — проверка расстановки, калькуляторы меди, Gerber.
4. `power-pcb-design` — силовые каскады. Человеческие ворота этого скилла сохраняются, пока пользователь их не снимет.
5. `kicad`, `spice`, `emc`, `datasheets`, `bom` — независимое ревью.
6. `new-circuit`, `find-part`, `erc-rules`, `design-review` — если схема пишется на SKiDL.
7. `digikey`, `mouser`, `lcsc`, `element14`, `jlcpcb`, `pcbway` — только при наличии ключей API. Иначе `pcbparts` и локальные даташиты.

Если скиллы расходятся, побеждают даташит производителя, актуальные правила выбранного завода и требование пользователя. Конфликт записывается в `docs/design-decisions/`.

## MCP

- `kicad`: локальный `mixelpixx/KiCAD-MCP-Server` 2.10.0. Схема, плата, библиотеки, размещение, трассировка, зоны, ERC, DRC, экспорт.
- `pcbparts`: `https://pcbparts.dev/mcp`. Поиск, склад, даташит-ссылки, аналоги, pinout и посадочные места EasyEDA.

Не подключать второй MCP, который пишет в KiCad. `tylerwagler/KiCad-MCP` не установлен: основной сервер работает.
`SheetsData` не подключён: нужен OAuth или API-ключ, часть вызовов платная.

После правки файла на диске заново открыть проект в MCP до следующего сохранения MCP.

## Порядок разработки

1. Requirements Engineering
2. System Architecture
3. Component Selection
4. Datasheet Verification
5. Schematic Design
6. Electrical Calculations
7. SPICE Simulation, где применимо
8. Schematic Review
9. ERC
10. PCB Stackup & Constraints
11. Component Placement
12. Placement Review
13. PCB Routing
14. Power & Return Path Review
15. Signal Integrity & EMC Review
16. DRC
17. DFM & DFA
18. Independent Design Review
19. Manufacturing Export
20. Fabrication File Verification
21. Hardware Bring-up Plan

На каждом этапе сохранять проверяемый результат в `docs/` или `reports/`.
Критическая ошибка возвращает проект на предыдущий этап. Нельзя переходить к производству с открытой критической ошибкой.

## Инженерные правила

- Не выдумывать характеристики компонентов.
- Pinout сверять с даташитом производителя.
- Сверять символ, корпус и footprint.
- Проверять рабочие условия, абсолютные максимумы и запас.
- Учитывать допуски и температуру.
- Брать правила выбранного производителя PCB.
- Ширину силовых дорожек считать.
- Проверять возвратные токи и развязку.
- Не менять netlist без записанного решения.
- Не скрывать ошибки и не отключать ERC/DRC ради прохождения.
- Чистый DRC не доказывает работоспособность.
- Не называть плату готовой к производству без независимого ревью.
- Не придумывать результаты симуляции и измерений.
- Непроверенные параметры помечать явно.
- Критические цепи не отдавать агрессивной автотрассировке без инженерного разбора.
- Изменения вести через Git.

## Файлы

- Рабочие платы робота: `boards/`
- Новые проекты окружения: `hardware/` и `smoke-test/`
- Даташиты робота: `docs/datasheets/`
- Расчёты: `docs/calculations/`
- Решения: `docs/design-decisions/`
- Отчёты: `reports/erc`, `reports/drc`, `reports/dfm`, `reports/emc`, `reports/review`
- Не коммитить `.venv/`, `tools/ngspice/`, `tools/py314-site/`, JAR Freerouting, `.history/`, `.work/`

## Проверки

```bash
PCB/scripts/run_erc.sh path/to/file.kicad_sch
PCB/scripts/run_drc.sh path/to/file.kicad_pcb
PCB/scripts/export_bom.sh path/to/file.kicad_sch
PCB/scripts/export_fab.sh path/to/file.kicad_pcb
PCB/scripts/export_pos.sh path/to/file.kicad_pcb
```

`kicad-cli` запускается через Flatpak. Не подставлять хостовые `KICAD*_SYMBOL_DIR` в CLI: обёртка `tools/bin/kicad-cli` их снимает.

## Definition of Done

Плата не считается готовой, пока одновременно не выполнено следующее:

- Есть ТЗ, архитектура и записанные решения.
- Компоненты сверены с даташитом или явно помечены как непроверенные.
- ERC и DRC сохранены, критические ошибки закрыты.
- Есть независимое ревью.
- Производственные файлы экспортированы и просмотрены.
- Есть план bring-up.
- Пользователь отдельно разрешил считать ревизию производственной.

## Конфликты инструкций

1. Требование пользователя в текущем запросе.
2. Даташит производителя и правила завода.
3. Этот `AGENTS.md`.
4. `pcb-codex-adapter`.
5. Остальные скиллы в порядке приоритета выше.
6. `CLAUDE.md` остаётся инструкцией по firmware и не отменяет правила PCB.
