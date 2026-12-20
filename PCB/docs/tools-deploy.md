# Инструменты PCB и повторная установка

Запись от 2026-12-20. Нужна, чтобы поднять то же окружение на другой машине.
Рабочие платы робота этим документом не описываются.

Проверка после установки:

```bash
cd PCB
source scripts/pcb-env.sh
make check-deps
make check-mcp
make smoke
```

`make smoke` пересобирает только `smoke-test/led-3v3/`. Платы в `boards/` не трогать.

## Что уже должно стоять на машине

Эти программы в репозиторий не входят. На машине проверки стояли такие версии:

| Что | Версия на этой машине | Зачем |
| --- | --- | --- |
| KiCad Flatpak `org.kicad.KiCad` | 10.0.9 | схема, плата, `kicad-cli`, Python с `pcbnew` |
| Flatpak | системный | запуск KiCad |
| Python | 3.12.3 | venv проекта |
| Node.js | 24.24.0 | KiCad MCP |
| npm | вместе с Node.js | сборка KiCad MCP |
| Java | 21.0.13.1 | Freerouting |
| git | системный | клоны скиллов и MCP |
| curl | системный | проверки MCP |

KiCad здесь стоит как Flatpak. Пакет `apt` с более старым KiCad не ставился.
Host Python не импортирует `pcbnew`. Поэтому KiBot, KiKit и MCP ходят в Python Flatpak.

Отдельно, по желанию:

- Codex CLI на этой машине был 0.177.4
- Grok читает `.grok/config.toml` и `.grok/agents/`

## Что лежит в git

- `PCB/scripts/`, `PCB/Makefile`, `PCB/requirements.txt`, `PCB/requirements.lock`
- обёртки `PCB/tools/bin/kicad-cli`, `kicad-python`, `kibot`, `kikit`
- `PCB/AGENTS.md`, роли в `PCB/.codex/agents/`, `PCB/.grok/agents/` и копии в корне репозитория
- MCP-конфиги `.codex/config.toml` и `.grok/config.toml` в `PCB/` и в корне
- ссылки скиллов `PCB/.agents/skills/` и корневой `.agents/skills`
- локальный адаптер `PCB/.agents/skills/pcb-codex-adapter/`
- smoke-проект `PCB/smoke-test/led-3v3/*.kicad_*` и таблицы библиотек
- эта заметка, `docs/environment.md` и сохранённые отчёты ERC/DRC

Ссылки скиллов относительные и указывают в `PCB/vendor/`. Сами клоны vendor в git не кладутся: внутри них свои `.git`. Их восстанавливает `scripts/install_skills.sh`.

## Что на новой машине собирается заново

Эти каталоги локальные и в git не входят:

| Путь | Что это |
| --- | --- |
| `PCB/.venv/` | SKiDL 3.0.0, KiBot 1.9.1, KiKit 1.8.1 и зависимости из `requirements.lock` |
| `PCB/tools/py314-site/` | numpy и shapely для Python 3.14 Flatpak |
| `PCB/tools/ngspice/` | ngspice-42, извлечённый без `sudo` |
| `PCB/tools/bin/ngspice` | ссылка на этот ngspice |
| `PCB/tools/freerouting/freerouting-2.0.1.jar` | Freerouting 2.0.1, revision `fd6615d779d208917567f539d283b700a6095140` |
| `PCB/vendor/` | клоны скиллов на зафиксированных SHA |
| каталог KiCad MCP вне репозитория | сервер 2.10.0 |

`sudo` на машине проверки требовал пароль, поэтому ngspice не ставился в систему.

## Скиллы

`scripts/install_skills.sh` клонирует репозитории и переключает их на эти коммиты:

| Репозиторий | SHA | Лицензия |
| --- | --- | --- |
| https://github.com/aklofas/kicad-happy | `6b9767e19979cdef91631573753b1547efdbeab9` | MIT |
| https://github.com/hminhphi/kicad-pcb-workflow | `7d457ccd2f8246f9cb9e9ef71db79e9de0bae45d` | MIT |
| https://github.com/studio-edul/pcb-layout-skill | `62921624db3dffdb0afa097f6b270f68acde3c4d` | MIT |
| https://github.com/nickkraakman/skidl-skills | `1b33fb9151b69c5f9c3009f50b0ec3868f3da038` | MIT |
| https://github.com/ChengminLi/AI-PCB-layout | `e1b9a64ac9ac306647fa30094932fb792d17e373` | CC-BY-4.0 |

Ветка `skidl-skills` — `master`. Остальные клонируются и затем переключаются на SHA.

## KiCad MCP

Сервер не лежит в этом репозитории. На машине проверки он собран здесь:

- каталог: `/home/danila/KiCAD-MCP-Server`
- версия: 2.10.0
- коммит: `069e08bf48f44dc8ff648841eb76273d059b7e5d`
- лицензия: MIT
- вход: `dist/index.js`
- `KICAD_PYTHON`: `/home/danila/KiCAD-MCP-Server/.venv/bin/python`

Этот `python` — shell-обёртка. Она запускает Flatpak KiCad и интерпретатор `.venv/flatpak/bin/python`. Внутри Flatpak это Python 3.14.10, `pcbnew` отвечает `10.0.9`. Пакеты сервера лежат в `.venv/flatpak/lib/python3.14/site-packages`. Список зависимостей сервера — его собственный `requirements.txt`.

Инструкция upstream предлагает поставить KiCad из `apt`. На машине с Flatpak 10.0.9 этот шаг не выполнять.

Сборка сервера по его README:

```bash
git clone https://github.com/mixelpixx/KiCAD-MCP-Server.git
cd KiCAD-MCP-Server
git checkout --detach 069e08bf48f44dc8ff648841eb76273d059b7e5d
npm install
npm run build
```

После сборки `KICAD_PYTHON` должен указывать на Python, который внутри Flatpak импортирует `pcbnew`. Обёртка этой машины:

```sh
#!/bin/sh
exec /usr/bin/flatpak run \
  --env=KICAD10_SYMBOL_DIR=/app/extensions/Library/symbols \
  --env=KICAD10_FOOTPRINT_DIR=/app/extensions/Library/footprints \
  --env=KICAD10_3DMODEL_DIR=/app/extensions/Library/3dmodels \
  --command=/path/to/KiCAD-MCP-Server/.venv/flatpak/bin/python \
  org.kicad.KiCad "$@"
```

Путь `/path/to/KiCAD-MCP-Server` заменить на каталог новой машины. Затем прописать тот же каталог в четырёх файлах:

- `PCB/.grok/config.toml`
- `PCB/.codex/config.toml`
- `.grok/config.toml`
- `.codex/config.toml`

Там сейчас абсолютные пути этой машины: `args` сервера и `KICAD_PYTHON`. Команда Node здесь `/usr/bin/node`.

`pcbparts` ключа не требует: `https://pcbparts.dev/mcp`. На проверке сервер отвечал версией 0.11.2.

Второй MCP, который пишет в KiCad, не подключать. SheetsData не подключён: нужен OAuth или API-ключ, часть вызовов платная.

## ngspice и Freerouting

Если системный ngspice ставить нельзя:

```bash
apt-get download ngspice
dpkg-deb -x ngspice_*.deb PCB/tools/ngspice
ln -sfn "$PWD/PCB/tools/ngspice/usr/bin/ngspice" PCB/tools/bin/ngspice
```

Команду выполнять из корня репозитория. На проверке бинарник отвечал `ngspice-42`.

Freerouting в git не кладётся, JAR около 66 МиБ. Файл должен лежать как `PCB/tools/freerouting/freerouting-2.0.1.jar`. Источник: релизы https://github.com/freerouting/freerouting/releases. На smoke-плате Freerouting не запускался.

## Порядок на новой машине

1. Поставить Flatpak KiCad 10, Node.js, Java, git, curl, Python 3.
2. Склонировать этот репозиторий.
3. Собрать KiCad MCP на зафиксированном коммите и сделать Python, который видит `pcbnew`.
4. Положить Freerouting JAR и ngspice.
5. Поправить четыре MCP-конфига и при необходимости задать `KICAD_MCP_SERVER` и `KICAD_PYTHON`.
6. Из `PCB/` выполнить `scripts/install_env.sh`. Скрипт создаёт `.venv`, ставит `requirements.txt`, кладёт numpy/shapely в `tools/py314-site`, запускает `install_skills.sh` и `write_agents.py`, затем `check_deps.sh`.
7. Открыть доверенный проект в Codex или перезапустить Grok, иначе проектные MCP и роли могут не появиться.
8. Выполнить `make check-mcp` и `make smoke`.

`scripts/pcb-env.sh` сначала берёт пути библиотек KiCad этой машины. Если каталога уже нет, он ищет библиотеки Flatpak в `/var/lib/flatpak/runtime` и `~/.local/share/flatpak/runtime`. Обёртка `tools/bin/kicad-cli` эти host-пути снимает, чтобы Flatpak брал свои таблицы.

Ключи DigiKey, Mouser, element14 и LCSC не задавались. Без них живой поиск этими скиллами не проверялся. Для каталога использовался `pcbparts`.

## Что сознательно не входит в установку

- `PCB/.venv/`, `tools/ngspice/`, `tools/py314-site/`, JAR Freerouting
- логи `reports/review/skill-test-logs/` и сгенерированные `smoke-test/**/analysis`, `build`, `fab`, `fab-skill`
- `PCB/HANDOFF.md` и платы в `boards/`: это работа по роботу, не установка инструментов
- CAD-файлы и CAD-агенты
