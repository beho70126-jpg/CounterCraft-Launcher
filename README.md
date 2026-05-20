# CounterCraft Launcher

Кастомный лаунчер для сервера **CounterCraft** — FPS / Counter-Strike сборка Minecraft 1.20.1 на базе Forge.

> **Открытый исходный код**. Любой может прочитать что лаунчер делает — никаких скрытых майнеров, кейлоггеров и прочей дряни. Программист может собрать `.exe` сам по инструкции ниже.

---

## Что делает лаунчер

1. При первом запуске автоматически скачивает:
   - Minecraft 1.20.1 (с серверов Mojang).
   - Forge 1.20.1-47.3.22 и все его библиотеки.
   - 23 мода сборки CounterCraft (с GitHub-релиза).
2. Запускает игру с уже подключёнными модами.
3. Сервер `bar-mating.gl.joinmc.link` сразу в Multiplayer-меню.

---

## Установка для игроков

Скачай установщик из [Releases](../../releases/latest):

**`CounterCraft-setup-1.0.0.exe`** (~222 МБ)

1. Запусти `.exe`. Windows SmartScreen может ругнуться «неизвестный издатель» — это нормально для несертифицированных приложений. Жми «Подробнее» → «Выполнить в любом случае».
2. UAC → «Да».
3. Путь установки `C:\CounterCraftLauncher` → «Установить».
4. Лаунчер запустится автоматически.
5. Войди через Microsoft или Offline (любой ник без лицензии).
6. Жми **PLAY** → лаунчер скачает всё нужное (~500 МБ при первом запуске) → стартует Minecraft.

---

## Сборка из исходников

Требования:
- Node.js 22+ (https://nodejs.org/)
- Java 17 (Minecraft требует именно её, не 21+)
- Windows (для сборки .exe)

```powershell
git clone https://github.com/beho70126-jpg/CounterCraft-Launcher.git
cd CounterCraft-Launcher
npm install
npm run dist:win
```

Готовый установщик: `dist\CounterCraft-setup-1.0.0.exe`.

Чтобы запустить из исходников без сборки `.exe`:
```powershell
npx electron .
```

---

## Структура проекта

```
.
├── app/                  UI и runtime-логика лаунчера
│   ├── assets/           иконки, языки, JS
│   ├── app.ejs           главный HTML
│   ├── landing.ejs       экран с PLAY
│   └── ...
├── build/
│   ├── icon.ico          иконка установщика
│   └── installer.nsh     NSIS-настройки
├── _addons/
│   ├── mods/             Forge-моды
│   ├── mods-admin/       admin-моды (restrictedTo)
│   └── extra/            прочие файлы
├── distribution_files/
│   └── distribution.json манифест модов (генерируется скриптом)
├── build_distribution.py генератор distribution.json
├── electron-builder.yml  настройки сборки
└── index.js              точка входа
```

---

## Как добавить мод (для админов сервера)

1. Положить `.jar` в `_addons/mods/`.
2. Запустить `python build_distribution.py`.
3. Залить мод и обновлённый `distribution.json` в GitHub Release.
4. У игроков лаунчер при следующем запуске подцепит новый мод автоматически.

---

## Технологии

- [Electron](https://electronjs.org/) — десктоп-обёртка.
- [Helios Core](https://github.com/dscalzi/HeliosLauncher) — за основу взят Helios Launcher (@dscalzi). 
- [electron-builder](https://www.electron.build/) — сборка установщика.

---

## Сервер

`bar-mating.gl.joinmc.link` — основной сервер CounterCraft.

Discord / связь: см. вкладку Settings внутри лаунчера.
