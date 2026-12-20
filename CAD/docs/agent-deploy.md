# Настройки CAD-агента и повторная установка

Запись от 2026-12-20. Нужна, чтобы поднять то же окружение FreeCAD + SolidCraft на другой машине.
Модели робота этим документом не описываются.

Проверка после установки, из каталога `CAD/`:

```bash
scripts/redeploy_cad_agent.sh
scripts/check_cad_env.sh
```

Сессию агента открывать из `CAD/`. Иначе клиент может взять корневые PCB MCP.

## Что уже должно стоять на машине

Эти программы в репозиторий не входят.

| Что | Зачем | На машине сборки 2026-12-20 |
| --- | --- | --- |
| git | клон репозитория | 2.43.0 |
| Python 3.12+ | скрипты проверки и CAM-профиль | 3.12.3 |
| SolidCraft | параметрика, лист, MCP | 0.67.1, `solidcraft` и `solidcraft-cli` в `PATH` |
| FreeCAD 1.0+ | B-Rep, STEP, FEM, CAM | не был установлен |
| uv / uvx | запуск `freecad-mcp` | не был установлен |
| Node.js | не обязателен для CAD MCP | был 24.24.0 |

`cargo` для этой установки не нужен: SolidCraft ставится готовым пакетом.
`trimesh` нужен только для `scripts/check_mesh.py`.

SolidCraft: https://solidcraft.io/download  
FreeCAD: https://www.freecad.org/downloads.php  
uv: https://docs.astral.sh/uv/guides/tools/

На Windows команды `solidcraft-cli` и `python3` должны быть в `PATH`. Если бинарник называется иначе, поправьте четыре MCP-конфига.

## Что лежит в git

- правила `CAD/AGENTS.md` и `CAD/CLAUDE.md`
- локальный чек-лист `CAD/SETUP_CAD_AGENT.md`
- эта заметка
- скиллы `CAD/.agents/skills/`
- ссылки `CAD/.claude/skills`, `CAD/.cursor/skills`, `CAD/.codex/skills`
- MCP-конфиги:
  - `CAD/.mcp.json`
  - `CAD/.cursor/mcp.json`
  - `CAD/.codex/config.toml`
  - `CAD/.grok/config.toml`
- скрипты `CAD/scripts/`
- индекс документации FreeCAD `CAD/data/freecad_doc_index.json`
- аддон `CAD/vendor/FreeCADMCP/`
- выключенный CAM-профиль `CAD/vendor/blwfish-freecad-mcp/`
- пустые рабочие каталоги `cad/`, `exports/`, `reports/`

Конфиги без абсолютных путей этой машины. `solidcraft-cli` берётся из `PATH`. `--allow-path .` разрешает запись в текущий каталог сессии, поэтому сессию нужно открывать из `CAD/`.

## Скиллы

Скиллы уже скопированы в `CAD/.agents/skills/`. На новой машине их не нужно клонировать заново, если репозиторий взят из git.

Источники на момент сборки:

| Репозиторий | SHA | Что взято |
| --- | --- | --- |
| https://github.com/tangency-labs/solidcraft | `082553b7556632401fd17b48cb8f18ef4f54cace` | `solidcraft-modeling`, `solidcraft-sheetmetal`, `solidcraft-editing`, `solidcraft-mechanisms`, `solidcraft-checking`, `solidcraft-reporting`, `solidcraft-plugins` |
| https://github.com/glotoff/freecad-skills | `9fe36d37dfb1a0684b277a9d143876d45d1f6b15` | `freecad-user`, `freecad-power-user`, `freecad-developer` |
| https://github.com/RamunasSab/cad-design-review | `78f650ddf84f05672dbba5e05e1c42e05365f7bd` | `cad-design-review` |
| https://github.com/almightyshui/Mechanical-AI-Skill | `f15480dc5a50f3c583cb43965dc99ad944ee6f2c` | `mechanical-ai-skill` |

Если скилл нужно обновить, клонируйте репозиторий и снова скопируйте папку скилла в `CAD/.agents/skills/`. Ссылки `.claude/skills`, `.cursor/skills` и `.codex/skills` подхватят обновление сами.

## MCP

| Сервер | Состояние | Команда |
| --- | --- | --- |
| `solidcraft` | включён | `solidcraft-cli mcp --allow-path .` |
| `freecad` | включён | `uvx freecad-mcp` |
| `freecad-cam` | выключен | `python3 vendor/blwfish-freecad-mcp/freecad_mcp_server.py` |

Основной FreeCAD MCP: https://github.com/neka-nat/freecad-mcp  
SHA на момент сборки: `987dfb4b929535db18e69bd5b714b905e94e9af4`  
Аддон лежит в `CAD/vendor/FreeCADMCP/`. Сервер ставится через `uvx`, в git его Python-пакет не кладётся.

CAM / Report View MCP: https://github.com/blwfish/freecad-mcp  
SHA на момент сборки: `756214fbabdb4a733ba4868f96b2c9dd9f90566c`  
Профиль выключен, чтобы не конфликтовать с `freecad`. Не включайте оба FreeCAD MCP сразу.

SolidCraft MCP в этой версии работает по stdio, не как отдельный HTTP на 7878.

Обычный запуск, его уже делает конфиг:

```bash
solidcraft-cli mcp --allow-path .
```

Живое окно на порту 7878:

```bash
solidcraft --control 7878
solidcraft-cli mcp --connect 127.0.0.1:7878 --allow-path .
```

Без `--control` текущее приложение слушает агентов на `127.0.0.1:27878`, если включено **Preferences → Assistant → Agents through MCP → Let AI agents connect**.

FreeCAD RPC после старта аддона: `127.0.0.1:9875`.

## Порядок на новой машине

1. Поставить git, Python 3.12+, SolidCraft. FreeCAD и uv поставить до работы с FreeCAD MCP.
2. Склонировать этот репозиторий.
3. Проверить, что `solidcraft-cli` есть в `PATH`. На Linux после пакета это обычно уже так.
4. Из `CAD/` выполнить `scripts/redeploy_cad_agent.sh`. Скрипт восстановит ссылки скиллов, скопирует `FreeCADMCP` в пользовательскую папку `Mod` и напечатает статус.
5. Если FreeCAD уже стоит: открыть его, выбрать верстак **MCP Addon**, нажать **Start RPC Server**.
6. Открыть доверенный проект агента из каталога `CAD/` и перезапустить сессию, чтобы подхватились MCP.
7. Проверить SolidCraft smoke-тестом из `SETUP_CAD_AGENT.md`. FreeCAD проверять только после установки FreeCAD и uv.

Аддон FreeCAD на Linux обычно попадает в `~/.FreeCAD/Mod/FreeCADMCP` или `~/.local/share/FreeCAD/Mod/FreeCADMCP`. Скрипт спрашивает путь у самого FreeCAD, если бинарник есть в `PATH`.

## Что сознательно не входит в установку

- `CAD/Joltik2.0 Assembly.sc`: локальная сборка SolidCraft, не часть агентного окружения
- `CAD/.tmp_setup/`: временные клоны
- `__pycache__/`, `*.FCBak`, `*.FCStd1`, промежуточные FEM-сетки
- установленный в домашнюю папку аддон FreeCAD: его ставит скрипт на каждой машине
- PCB-окружение: оно описано в `PCB/docs/tools-deploy.md`
