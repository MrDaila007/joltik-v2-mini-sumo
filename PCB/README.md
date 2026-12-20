# PCB Joltik v2 Mini Sumo

Рабочая директория — `PCB/` в репозитории Joltik v2 Mini Sumo. Открывайте файл проекта `.kicad_pro` в KiCad 10. Схемы открываются отдельно в EasyEDA Standard.

| Вариант | Проект KiCad | Плата | Схема |
| --- | --- | --- | --- |
| TA6586 | [Проект](boards/TA6586/MiniSumo_TA6586.kicad_pro) | [Плата](boards/TA6586/MiniSumo_TA6586.kicad_pcb) | [EasyEDA](boards/TA6586/MiniSumo_TA6586.json) |
| DRV8874 | [Проект](boards/DRV8874/MiniSumo_DRV8874.kicad_pro) | [Плата](boards/DRV8874/MiniSumo_DRV8874.kicad_pcb) | [EasyEDA](boards/DRV8874/MiniSumo_DRV8874.json) |

Оба варианта имеют четыре слоя, контур около 80 × 38 мм и сохранённые монтажные отверстия. Расстановка сохранена, трассировка и итоговый DRC предстоят. После правок схемы EasyEDA сверяйте её цепи с платой KiCad. Списки цепей, использованные при подготовке плат, лежат рядом с проектами в `nets.json`.

- [Исходная плата](BackupProjects_danilae007_personal_0_20261219.kicad_pcb) и [её проект KiCad](BackupProjects_danilae007_personal_0_20261219.kicad_pro).
- [Документация, даташиты, BOM и отчёты](docs/README.md). В документах по выбору драйверов приведены ссылки на ранние схемы вариантов.
- [Локальная библиотека моторного узла](MiniSumo_Motor.pretty) и [импортированные посадочные места](BackupProjects_danilae007_personal_0_20261219-import-fps.pretty). Таблицы проектов находят их по относительным путям.

## Экспорт для трассировки

Команды для KiCad Flatpak. Выполните их из корня репозитория. Для DRV8874 подставьте `DRV8874` вместо `TA6586`.

```bash
cd PCB
flatpak run --command=python3 org.kicad.KiCad "$PWD/tools/export_dsn.py" TA6586
```

Команда сохраняет DSN в `.work/TA6586/`. Перед запуском Freerouting проверьте ширины силовых цепей и назначение внутренних слоёв. Настройки предыдущей попытки, журналы и локальная копия Freerouting 2.0.1 сохранены в `.history/motor-routing`. Git игнорирует `.history/` и `.work/`.

## PCB Designer Agent

Окружение агентов, скиллов, MCP и скриптов описано в [AGENTS.md](AGENTS.md) и [docs/environment.md](docs/environment.md).
Повторная установка на другой машине: [docs/tools-deploy.md](docs/tools-deploy.md).
Проверка инструментов выполняется в [smoke-test](smoke-test/README.md) и не меняет платы в `boards/`.

## DRC

Выполните из папки `PCB/`.

```bash
mkdir -p .work
flatpak run --command=kicad-cli org.kicad.KiCad pcb drc --format json \
  -o .work/TA6586.drc.json boards/TA6586/MiniSumo_TA6586.kicad_pcb
```
