# Проверка навыков PCB

Дата: 2026-12-20. Плата: `PCB/smoke-test/led-3v3/`. Рабочие платы `boards/TA6586` и `boards/DRV8874` не менялись.

Это проверка окружения. Чистый ERC/DRC не делает плату готовой к производству. Даташит производителя C2286 не читался.

## Итог

| Группа | Результат |
| --- | --- |
| Навыки на месте | 26 из 26 `SKILL.md` |
| Smoke-плата | ERC 0, DRC 0, неразведённых 0, parity 0 |
| Скрипты навыков | Большая часть прогнана на smoke-плате |
| MCP | `kicad` и `pcbparts` ответили |
| Субагенты | `verification` и `spice-engineer` завершились успешно |
| Не запускалось | DigiKey, Mouser, element14: ключи не заданы. Freerouting, GUI smoke, power-pcb-design |

## Smoke-плата

`make smoke` пересобрал `led-3v3`. Сохранённые отчёты:

- ERC `reports/erc/led_3v3.erc.json`, 2026-12-20T04:51:31: нарушений 0
- DRC `reports/drc/led_3v3.drc.json`, 2026-12-20T04:51:35: нарушений 0, неразведённых 0, parity 0
- Повтор workflow: `erc.mjs` — `ERC: 0 errors, 0 warnings`; `drc.mjs --parity` — `DRC: 0 errors, 0 warnings, 0 unrouted, 0 parity issues`
- Повтор MCP 05:00: ERC 0; DRC 0 нарушений, 0 неразведённых площадок. Зоны не перезаливались. Проект закрыт без сохранения. Время файлов платы не изменилось: схема 04:51:17, плата 04:51:27

Состав по анализатору платы: 4 корпуса, 11 сегментов, 0 переходных отверстий, 0 зон, контур 30.0 x 20.0 мм, `routing_complete` true. MCP `get_board_info` показал 30.1 x 20.1 мм.

Сети: `/+3V3` J1.1 C1.1 R1.1; `/GND` J1.2 C1.2 D1.1; `/LED_A` R1.2 D1.2.

## Навыки

| Навык | Что сделано | Результат |
| --- | --- | --- |
| `pcb-codex-adapter` | Прочитан | Локальные пути и приоритет навыков записаны |
| `pcb-design-workflow` | `erc.mjs`, `drc.mjs --parity`, `gnd_graph.mjs`, `net_pads` | ERC/DRC 0. `gnd_graph` на плате без зон ненадёжен, см. ниже |
| `pcb-verify` | Те же ворота ERC/DRC/parity | 0 / 0 / 0 / 0 |
| `pcb-schematic` | Схема smoke уже собрана через MCP | ERC 0. Отдельный `verify_netlist.mjs` не запускался |
| `pcb-placement` | Размещение smoke уже на плате | Отдельный `place.py` не запускался |
| `pcb-routing` | Маршруты smoke уже есть | Freerouting не запускался |
| `pcb-fab-export` | `export_fab.py` в `fab-skill/` | DRC 0, BOM 4 строки, Gerber, drill, pos, zip. Предупреждение: place origin 0,0 |
| `kicad-mcp` | Живые вызовы MCP | Открытие smoke через SWIG, ERC, DRC, поиск корпуса, пины `Device:LED` |
| `kicad` | `analyze_schematic`, `analyze_pcb`, `cross_analysis`, `analyze_gerbers` | Схема: 7 находок, 1 error SS-001, 1 warning RS-001. Плата: 4 находки, 0 error, 1 warning TE-001. Cross: находок нет. Gerber: warning GR-003 |
| `spice` | `simulate_subcircuits.py` и отдельный ngspice | 1 pass: C1, Z=1.618 Ом на 1 МГц, модель generic ESR. Делитель 10k/10k: V(out)=1.65 В |
| `emc` | `analyze_emc.py` | 5 находок, score 86.5. Это скрининг, не результат соответствия |
| `bom` | `bom_manager.py analyze` | 4 детали, MPN нет ни у одной |
| `lcsc` | `search_lcsc.py C2286` | 1 попадание, basic, stock 9586179, цена 0.0077 |
| `find-part` | `pcbparts` `jlc_search`, `jlc_get_part`, `jlc_get_pinout`; запасной `skidl-part-search` | C2286 найден. Локальный поиск `LED` вернул 5 разъёмов RJ45, не `Device:LED` |
| `datasheets` | `_smoke_v14_roundtrip.py` | PASS. PDF C2286 не скачивался и не извлекался |
| `pcb-layout-design` | `placement_from_kicad`, `placement_check`, `pcbcalc`, `audit_release` | Размещение: ERROR 0, WARN 1. `gerber_check.py` не запустился: нет scipy |
| `pcb-current-check` | `net_pads.py`, `current_check.py` | Расчёт при допущении 4 мА, не измерение |
| `new-circuit` | Только текст навыка | Новая SKiDL-схема не создавалась |
| `design-review` | Только текст навыка | SKiDL-ревью не запускалось: smoke-схема не на SKiDL |
| `erc-rules` | Только текст навыка | SKiDL `ERC()` не запускался |
| `jlcpcb` | Только текст навыка | Заказ не делался |
| `pcbway` | Только текст навыка | Заказ не делался |
| `power-pcb-design` | Только текст навыка | На smoke нет силового каскада. Человеческие ворота не снимались |
| `digikey` | Ключ не задан | Живой поиск не запускался |
| `mouser` | Ключ не задан | Живой поиск не запускался |
| `element14` | Ключ не задан | Живой поиск не запускался |

## Числа прогонов

Схема, `kicad`:

- SS-001 error: MPN 0 из 4
- RS-001 warning: у `+3V3` нет PWR_FLAG
- info: развязка, LED с резистором, lifecycle не запускался, DS-003

Плата, `kicad`:

- TE-001 warning: тестовых точек 0 из 3 сетей
- info: нет фидуциалов, ширина `/+3V3` и `/GND` 0.4 мм

EMC:

- GP-002 error: нет земляного полигона
- VS-001 warning: нет stitching via
- GP-001, IO-001, EE-001 info
- `emc_risk_score` 86.5, стандарт `fcc-class-b`

SPICE:

- `spice.json`: decoupling C1, status pass, `z_at_1MHz_ohms` 1.6183, `model_note` generic ESR
- Независимый ngspice-42: V(in)=3.3 В, V(out)=1.65 В, ток 165 мкА
- Vf светодиода и реальный ESR C1 не моделировались

`pcbcalc`, вычислено:

- 0.004 А, 17.2 мм, 0.4 мм, 1 oz: падение 0.090 мВ
- 330 Ом и 0.1 мкФ: tau 33 мкс, fc 4822.88 Гц

`current_check`, вычислено, допуск 4 мА:

- JSON: `/+3V3` падение 0.04 мВ, `/GND` 0.07 мВ, max 0.01 А/мм
- Таблица округлила ток 0.004 А до 0.0
- Картинки `build/current_P3V3.png` и `build/current_GND.png`: дорожки видны, плотность низкая
- В JSON у обоих случаев `vias: 1`, а в файле платы переходных отверстий 0. Это расхождение инструмента, не правка платы

Размещение:

- `placement_from_kicad`: 4 детали, 30.0 x 20.0 мм
- `placement_check`: ERROR 0, WARN 1, J1 `(6.0, -9.275)` не на сетке 0.25 мм
- PNG нет: matplotlib не установлен

Gerber и аудит:

- `analyze_gerbers.py` по `fab/gerber`: GR-003, в этой папке нет drill. Drill лежит в `fab/drill/led_3v3.drl`
- `fab-skill` содержит PTH и NPTH
- Повторный `audit_release.py fab --layers 2`: errors 1, warnings 2, exit 1. Ошибка: в `fab/led_3v3.bom.csv` нет колонки MPN. Предупреждения: aperture у `B_Courtyard` и `B_Fab`
- Тот же аудит с `--pcb-only`: errors 0, warnings 2, exit 1
- `audit_release.py fab-skill --layers 2`: errors 0, warnings 0, exit 0
- Сохранённый лог `audit-release.stdout` совпадает с прогоном `--pcb-only`, не с аудитом BOM

## Поиск детали

`pcbparts`, живой вызов:

- `jlc_search` `LED red 0603`: C2286, KT-0603R, basic, snapshot stock 9526255, цена 0.0076, данные на 2026-12-19T12:03:16Z
- `jlc_get_part` C2286 live: stock 9508423, цена 0.0076, ответ с `observed_at` 2026-12-20T01:51:05Z
- EasyEDA pinout C2286: pin 1 = A, pin 2 = K
- KiCad `Device:LED`: pin 1 = K, pin 2 = A
- Корпус `LED_SMD:LED_0603_1608Metric` найден

Полярность каталога и корпуса KiCad расходится. Даташит производителя не читался, поэтому расхождение не закрыто.

`skidl-part-search LED` после индексации библиотек завершился с кодом 0 и вернул 5 разъёмов RJ45. Footprint недоступны: в текущей папке не было `fp-lib-table`.

## Субагенты

`verification` прочитал сохранённые ERC/DRC, схему и плату, ничего не правил. Подтвердил 0 / 0 / 0 / 0 и отдельно написал, что плата не готова к производству: нет даташита C2286, нет MPN, полярность не сверена.

`spice-engineer` перезапустил делитель и получил V(out)=1.65 В. Числа C1 взял из `spice.json`. Vf светодиода и ESR C1 не симулировал.

## Ограничения

- `pcb-env.sh` подмешивает numpy для Python 3.14. Скрипты kicad-happy и layout запускались через `env -u PYTHONPATH /usr/bin/python3`.
- `gerber_check.py` требует scipy. На system Python и на Python KiCad scipy нет.
- `gnd_graph.mjs` написал: 7 GND items, 2 copper pieces, stray C1.2. На плате нет зон. DRC, `net_pads` и разбор `pcbnew` показывают, что GND соединён и неразведённых нет. Результат `gnd_graph` без заливки зон не использовался как вердикт.
- `erc.mjs` и `drc.mjs` не принимают `--help`. Случайный `drc.mjs --help` из `PCB/` прогнал DRC по backup-проекту `BackupProjects_danilae007_personal_0_20261219` и записал `PCB/build/drc.json`. Время backup-платы осталось 2026-12-19 04:17:46. Каталог `PCB/build` удалён. Рабочие платы не менялись.
- KiCad GUI был открыт не на smoke-плате. MCP открыл smoke через SWIG.
- GUI-открытие smoke, GerbView и 3D не делались.
- Ключи DigiKey, Mouser и element14 не заданы.

## Файлы

- Логи: `reports/review/skill-test-logs/`
- Живые проверки этого отчёта: `reports/review/skill-test-logs/live-checks.txt`
- Анализ: `smoke-test/led-3v3/analysis/`
- Экспорт навыка: `smoke-test/led-3v3/fab-skill/`
- MCP DRC: `smoke-test/led-3v3/build/mcp-drc-skill-test.txt`

Рабочие платы после проверки:

- `boards/TA6586/MiniSumo_TA6586.kicad_pcb` — 2026-12-20 03:31:18
- `boards/DRV8874/MiniSumo_DRV8874.kicad_pcb` — 2026-12-20 03:31:23
