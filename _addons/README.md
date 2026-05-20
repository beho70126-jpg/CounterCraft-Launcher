# _addons/ — контент для лаунчера

Положи файлы сюда, потом запусти из родительской папки:

```powershell
python build_distribution.py
```

Скрипт перегенерирует `distribution_files/distribution.json` со всеми файлами.

## Папки

| Папка | Что класть | Куда поедет на клиенте |
|---|---|---|
| `mods/` | `.jar` файлы Forge-модов | `mods/` (автозагрузка Forge'ом) |
| `resourcepacks/` | `.zip` ресурс-паков | `resourcepacks/` (видны в настройках Minecraft) |
| `shaderpacks/` | `.zip` шейдер-паков (для Optifine/Iris) | `shaderpacks/` |
| `config/` | конфиг-файлы модов | `config/` |
| `extra/` | произвольные файлы с сохранением структуры | как есть, относительно корня инстанса |

## После добавления файлов

1. `python build_distribution.py`
2. Залить **все файлы** из `_addons/*` (рекурсивно) **и** `distribution_files/distribution.json` в твой GitHub Release (`v1.0.0`).
3. У игроков лаунчер при следующем запуске сам подкачает новые файлы.

## Примеры

- **Optifine** — положи `OptiFine_1.20.1_HD_U_I8.jar` в `mods/` (если запускаешь Optifine как мод, не как джар-патч).
- **Шейдер Complementary** — `complementary-shaders.zip` в `shaderpacks/`. Игрок сам выберет его в настройках видео.
- **Свой ресурспак с текстурами оружия** — `my-textures.zip` в `resourcepacks/`.
- **Конфиг TaCZ с настройками стволов** — `tacz-server.toml` в `config/`.
