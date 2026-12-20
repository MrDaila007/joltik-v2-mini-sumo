# Окружение CAD-агента

Сборка лежит в `CAD/`. Существующие `SolidWorks/`, `STEP/`, `STL/` и `CUT/` не трогались.
Повторная установка на другой машине: `docs/agent-deploy.md`.

## Что уже найдено на этой машине

- Ubuntu 24.04, `git`, `python3` 3.12, `node`, `npx`
- SolidCraft 0.67.1: `/usr/bin/solidcraft` и `/usr/bin/solidcraft-cli`
- MCP SolidCraft уже прописан глобально в Claude Code, Cursor и Codex как `solidcraft-cli mcp`

## Что нужно поставить вручную

Тяжёлые пакеты без подтверждения не ставились.

1. **FreeCAD** — в системе нет `freecad` / `freecadcmd`. Поставьте 1.0 или новее.
2. **uv / uvx** — нужны для `uvx freecad-mcp`.
3. **trimesh** — опционально, для `scripts/check_mesh.py`.
4. **cargo** — не нужен: SolidCraft уже установлен из пакета.

После установки FreeCAD выполните:

```bash
CAD/scripts/install_freecad_addon.sh
```

Скрипт копирует `CAD/vendor/FreeCADMCP` в пользовательскую папку `Mod`.

## Скиллы

Канонически лежат в `CAD/.agents/skills/`. Те же каталоги видны через ссылки:

- `CAD/.claude/skills`
- `CAD/.cursor/skills`
- `CAD/.codex/skills`

| Скилл | Откуда |
| --- | --- |
| `solidcraft-modeling`, `solidcraft-sheetmetal`, `solidcraft-editing`, `solidcraft-mechanisms`, `solidcraft-checking`, `solidcraft-reporting`, `solidcraft-plugins` | `tangency-labs/solidcraft` |
| `freecad-user`, `freecad-power-user`, `freecad-developer` | `glotoff/freecad-skills` |
| `cad-design-review` | `RamunasSab/cad-design-review` |
| `mechanical-ai-skill` | `almightyshui/Mechanical-AI-Skill` |

Индекс документации FreeCAD: `CAD/data/freecad_doc_index.json`. Поиск:

```bash
python3 CAD/scripts/freecad_doc_query.py Pad
```

## MCP

| Сервер | Состояние | Запуск |
| --- | --- | --- |
| `solidcraft` | включён | `solidcraft-cli mcp --allow-path .` |
| `freecad` | включён | `uvx freecad-mcp` |
| `freecad-cam` | выключен | `python3 vendor/blwfish-freecad-mcp/freecad_mcp_server.py` |

Конфиги:

- `CAD/.mcp.json` — Claude Code и общий формат
- `CAD/.cursor/mcp.json` — Cursor
- `CAD/.codex/config.toml` — Codex
- `CAD/.grok/config.toml` — Grok

Сессию CAD лучше открывать из каталога `CAD/`, иначе клиент может взять корневые PCB-серверы.

### Как запускать SolidCraft

Актуальная схема этой версии — stdio, не отдельный HTTP на 7878.

Обычный режим, его уже использует конфиг:

```bash
solidcraft-cli mcp --allow-path .
```

Клиент агента стартует эту команду сам. Если открыт SolidCraft и включено **Preferences → Assistant → Agents through MCP → Let AI agents connect**, сервер подключается к окну. Иначе поднимает headless-сессию.

Живое окно на порту 7878, как просили в задании:

```bash
solidcraft --control 7878
solidcraft-cli mcp --connect 127.0.0.1:7878 --allow-path .
```

Без флага `--control` текущее приложение слушает агентов на `127.0.0.1:27878`.

### Как запускать FreeCAD

1. Установите FreeCAD и `uv`.
2. Выполните `CAD/scripts/install_freecad_addon.sh`.
3. Откройте FreeCAD.
4. Выберите верстак **MCP Addon**.
5. Нажмите **Start RPC Server**. По умолчанию RPC слушает `127.0.0.1:9875`.
6. Перезапустите агентную сессию, чтобы подхватился `uvx freecad-mcp`.

Профиль `blwfish/freecad-mcp` оставлен выключенным. Его AICopilot нельзя ставить рядом с FreeCADMCP, пока включён основной сервер `freecad`. Для запуска CAM сначала поставьте зависимости из `CAD/vendor/blwfish-freecad-mcp/requirements.txt`, скопируйте `AICopilot` в `Mod` и только потом включайте `freecad-cam`.

## Ручной чек-лист

- [ ] Открыть агента из каталога `CAD/`
- [ ] Убедиться, что в списке MCP есть `solidcraft`
- [ ] Для живого окна запустить `solidcraft --control 7878` или включить доступ агентов в настройках SolidCraft
- [ ] Поставить FreeCAD и `uv`
- [ ] Выполнить `scripts/install_freecad_addon.sh`
- [ ] В FreeCAD: **MCP Addon** → **Start RPC Server**
- [ ] Перезапустить сессию агента и проверить, что появился сервер `freecad`
- [ ] Не включать `freecad-cam`, пока работает основной FreeCAD MCP

Проверка окружения:

```bash
CAD/scripts/check_cad_env.sh
```

## Smoke Test

Промпт для проверки связки:

```text
Построй параметрический Г-образный кронштейн в SolidCraft.
Габарит полок 60×40×40 мм, толщина 4 мм, два ребра жёсткости,
два крепёжных отверстия М6 с проходным диаметром 6.6 мм.
Сначала зафиксируй origin, технологию 3D-печати и ожидаемый Bounding Box.
После построения проверь валидность тела, Bounding Box и объём,
сделай скриншот изометрии и вида спереди, сохрани .sc в cad/solidcraft/,
экспортируй STEP в exports/step/ и положи скриншот с кратким отчётом в reports/.
```

Ожидаемый минимум: тело одно, отверстия сквозные, рёбра стоят во внутреннем угле, STEP открывается, в отчёте есть измеренные числа, а не только картинка.
