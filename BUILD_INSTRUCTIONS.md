# MyServer Launcher — инструкция по сборке

## Что уже сделано
- Склонирован шаблон Helios Launcher (https://github.com/dscalzi/HeliosLauncher).
- Изменено название/appId на `MyServer Launcher` в `package.json` и `electron-builder.yml`.
- Сгенерирован `distribution_files/distribution.json` со списком всех 23 модов из `Server/mods/` (с MD5 и размерами).
- Адрес сервера прошит: `bar-mating.gl.joinmc.link`, версия Minecraft 1.20.1, Forge 47.3.22.
- `REMOTE_DISTRO_URL` в `app/assets/js/distromanager.js` указывает на placeholder GitHub URL.

## Что осталось сделать (по шагам)

### 1. Создать GitHub-репозиторий для модов

1. Зарегистрируйся на github.com (если ещё нет).
2. Создай новый репозиторий, например `mc-launcher-files`.
3. Создай в нём релиз с тегом `v1.0.0`.

### 2. Загрузить моды в релиз

Залей в этот релиз **все JAR'ы** из `C:\Users\Starklar\Downloads\Server\mods\`, **кроме** `Knifes pack from cs2.jar` (это дубликат файла `Knifes_pack_from_cs2.jar` с пробелами в имени).

Также залей сам `distribution_files\distribution.json` — лаунчер будет его тянуть оттуда.

### 3. Заменить placeholder'ы

В двух местах замени `YOURGITHUB` на своё имя GitHub:

**A. `distribution_files\distribution.json`** — все строки с URL
```
https://github.com/YOURGITHUB/mc-launcher-files/releases/download/v1.0.0/...
```

Можно одной командой PowerShell:
```powershell
(Get-Content distribution_files\distribution.json) -replace 'YOURGITHUB','твоё_имя_github' | Set-Content distribution_files\distribution.json
```

**B. `app\assets\js\distromanager.js`** — строка с `REMOTE_DISTRO_URL`.

### 4. Получить MD5 и размер Forge installer

`distribution.json` содержит placeholder MD5 для самого Forge. Получи реальные значения:

```powershell
$f = "$env:TEMP\forge-installer.jar"
Invoke-WebRequest "https://maven.minecraftforge.net/net/minecraftforge/forge/1.20.1-47.3.22/forge-1.20.1-47.3.22-installer.jar" -OutFile $f
"size: $((Get-Item $f).Length)"
"md5:  $((Get-FileHash $f -Algorithm MD5).Hash.ToLower())"
```

Подставь полученные `size` и `MD5` в `distribution.json` в секцию `ForgeHosted`.

### 5. Установить Node.js

Скачай и поставь Node.js 22.x: https://nodejs.org/en/download
(во время установки можно отметить «Automatically install necessary tools» — это нужно один раз).

Проверь:
```powershell
node --version
npm --version
```

### 6. Собрать .exe лаунчера

В папке `MyLauncher`:

```powershell
npm install
npm run dist:win
```

Готовый установщик появится в `dist\MyServer Launcher-setup-1.0.0.exe`.

### 7. (Опционально) Сменить иконку и фон

- Иконка приложения: положи свою `.ico` (256x256) в `build\icon.ico`.
- Иконка лаунчера в UI: `app\assets\images\SealCircle.png`.
- Фон главного экрана: `app\assets\images\backgrounds\` — несколько jpg.

### 8. Раздать игрокам

Заливаешь `MyServer Launcher-setup-1.0.0.exe` куда-нибудь (Google Drive, тот же GitHub Releases, твой сайт) — игроки качают, ставят, жмут «Играть», лаунчер сам качает Forge + все моды и подключается к серверу.

---

## Краткая структура проекта

```
MyLauncher/
├── app/                          # код лаунчера (JS, EJS-шаблоны)
│   └── assets/js/distromanager.js   ← URL до distribution.json
├── distribution_files/
│   └── distribution.json         ← список модов + Forge — заливать на GitHub
├── build/                        # ресурсы установщика (иконка)
├── electron-builder.yml          ← настройки сборки .exe
├── package.json                  ← имя приложения, версия
└── BUILD_INSTRUCTIONS.md         ← этот файл
```

## Проблемы и решения

**«Лаунчер не подключается к серверу»** — проверь, что `address` в `distribution.json` совпадает с реальным IP/доменом, и что `minecraftVersion` совпадает с сервером (1.20.1).

**«Моды не скачиваются»** — открой ссылку из `distribution.json` в браузере: должна скачиваться JAR. Если 404 — ошибка в URL или файл не залит на GitHub.

**«MD5 mismatch»** — пересчитай MD5 файла, обнови в `distribution.json`.

**Авторизация:** Helios по умолчанию использует **Microsoft-аккаунты**. Если нужна оффлайн/пиратская — придётся допиливать (это уже другая работа).
