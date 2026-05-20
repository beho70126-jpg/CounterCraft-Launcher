#!/usr/bin/env python3
"""
Build distribution.json from _addons/ folder.

Drop files here, then run `python build_distribution.py`:

  _addons/mods/          -> Forge mods (auto-loaded by Forge)
  _addons/resourcepacks/ -> .zip files copied to <instance>/resourcepacks/
  _addons/shaderpacks/   -> .zip files copied to <instance>/shaderpacks/
  _addons/config/        -> any config files copied to <instance>/config/
  _addons/extra/<path>   -> arbitrary files (preserve nested path inside instance)

After running, re-upload _addons/* AND distribution.json to your GitHub release.
"""
import os, hashlib, json, sys, re

GH_USER  = "beho70126-jpg"
GH_REPO  = "mc-launcher-files"
GH_TAG   = "v1.0.0"
MC_VER   = "1.20.1"
FORGE_V  = "47.3.22"
SERVER   = "bar-mating.gl.joinmc.link"

BASE = f"https://github.com/{GH_USER}/{GH_REPO}/releases/download/{GH_TAG}"
ROOT = os.path.dirname(os.path.abspath(__file__))
ADDONS = os.path.join(ROOT, "_addons")

def fhash(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

def forge_library_modules():
    """
    Library модули для всех Forge-зависимостей, требуемых для запуска
    (bootstraplauncher, securejarhandler, asm-*, fmlloader, etc.).
    MD5 + URL подсчитаны заранее в forge_libs_md5.json.
    Файлы скачиваются Helios'ом напрямую с maven.minecraftforge.net,
    их не нужно заливать на GitHub.
    """
    libs_path = os.path.join(ROOT, "forge_libs_md5.json")
    if not os.path.exists(libs_path):
        return []
    libs = json.load(open(libs_path, encoding='utf-8'))
    out = []
    for lib in libs:
        out.append({
            "id": lib['name'],
            "name": lib['name'],
            "type": "Library",
            "artifact": {
                "size": lib['size'],
                "MD5": lib['md5'],
                "path": lib['path'],
                "url": lib['url']
            }
        })
    return out

def forge_version_manifest_module():
    """
    Helios для Forge 1.13+ требует пред-извлечённый version.json как отдельный модуль
    с типом VersionManifest. Файл лежит в _addons/extra/ и заливается на GitHub.
    """
    fname = f"forge-{MC_VER}-{FORGE_V}-version.json"
    p = os.path.join(ADDONS, "extra", fname)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Forge version manifest not found: {p}")
    # ID должен быть именем-валидным в файловой системе Windows —
    # Helios сохраняет файл как common/versions/<id>/<id>.json.
    # Использую реальный version id Forge.
    return {
        "id": f"{MC_VER}-forge-{FORGE_V}",
        "name": f"Forge {MC_VER}-{FORGE_V} Version Manifest",
        "type": "VersionManifest",
        "artifact": {
            "size": os.path.getsize(p),
            "MD5": fhash(p),
            "url": f"{BASE}/{url_safe(fname)}"
        }
    }

def url_safe(name):
    # GitHub replaces any sequence of disallowed chars (spaces, parens, etc.) with a single dot.
    # Allowed: letters, digits, . _ - +
    return re.sub(r'[^A-Za-z0-9._+\-]+', '.', name)

def make_module(kind, fname, abspath, dest_path):
    """kind is descriptive; dest_path is relative path inside the instance directory."""
    size = os.path.getsize(abspath)
    md5  = fhash(abspath)
    stem = os.path.splitext(fname)[0]
    return {
        "id": f"{kind}:{stem}:1.0",
        "name": stem,
        "type": "File",
        "required": {"value": True, "def": True},
        "artifact": {
            "size": size,
            "MD5": md5,
            "path": dest_path,
            "url": f"{BASE}/{url_safe(fname)}"
        }
    }

def make_mod(fname, abspath, group="myserver.mods", restricted_to=None):
    size = os.path.getsize(abspath)
    md5  = fhash(abspath)
    stem = os.path.splitext(fname)[0]
    safe_artifact = re.sub(r'[^A-Za-z0-9_\-]', '_', stem)
    mod = {
        "id": f"{group}:{safe_artifact}:1.0",
        "name": stem,
        "type": "ForgeMod",
        "required": {"value": True, "def": True},
        "artifact": {
            "size": size,
            "MD5": md5,
            "url": f"{BASE}/{url_safe(fname)}"
        }
    }
    if restricted_to:
        mod["restrictedTo"] = restricted_to
    return mod

submodules = []

# 1) Mods (обычные — для всех)
mods_dir = os.path.join(ADDONS, "mods")
if os.path.isdir(mods_dir):
    for f in sorted(os.listdir(mods_dir)):
        if f.endswith(".jar"):
            submodules.append(make_mod(f, os.path.join(mods_dir, f)))

# 1b) Admin mods — грузятся ТОЛЬКО для Be1ho при входе через Microsoft.
admin_mods_dir = os.path.join(ADDONS, "mods-admin")
if os.path.isdir(admin_mods_dir):
    for f in sorted(os.listdir(admin_mods_dir)):
        if f.endswith(".jar"):
            submodules.append(make_mod(
                f, os.path.join(admin_mods_dir, f),
                group="myserver.modsadmin",
                restricted_to={
                    "username": "Be1ho",
                    "authType": "microsoft"
                }
            ))

# 2) Resource packs
rp_dir = os.path.join(ADDONS, "resourcepacks")
if os.path.isdir(rp_dir):
    for f in sorted(os.listdir(rp_dir)):
        if f.lower().endswith((".zip", ".mcpack")):
            submodules.append(make_module("resourcepack", f,
                os.path.join(rp_dir, f),
                f"resourcepacks/{f}"))

# 3) Shaders
sh_dir = os.path.join(ADDONS, "shaderpacks")
if os.path.isdir(sh_dir):
    for f in sorted(os.listdir(sh_dir)):
        if f.lower().endswith(".zip"):
            submodules.append(make_module("shaderpack", f,
                os.path.join(sh_dir, f),
                f"shaderpacks/{f}"))

# 4) Configs (single-level)
cfg_dir = os.path.join(ADDONS, "config")
if os.path.isdir(cfg_dir):
    for f in sorted(os.listdir(cfg_dir)):
        full = os.path.join(cfg_dir, f)
        if os.path.isfile(full):
            submodules.append(make_module("config", f, full, f"config/{f}"))

# 5) Extras — preserves directory layout under instance/
#    Exclude forge version manifest (used as a special module above).
forge_manifest_filename = f"forge-{MC_VER}-{FORGE_V}-version.json"
ex_dir = os.path.join(ADDONS, "extra")
if os.path.isdir(ex_dir):
    for root, _, files in os.walk(ex_dir):
        for f in files:
            if f == forge_manifest_filename:
                continue
            full = os.path.join(root, f)
            rel  = os.path.relpath(full, ex_dir).replace("\\", "/")
            submodules.append(make_module("extra", f, full, rel))

distro = {
    "version": "1.0.0",
    "discord": {"clientId": "0", "smallImageText": "MyServer", "smallImageKey": "seal-circle"},
    "rss": "",
    "servers": [{
        "id": f"MyServer-{MC_VER}",
        "name": f"CounterCraft (Forge {MC_VER})",
        "description": "CounterCraft — FPS / CS modpack.",
        "icon": f"{BASE}/server-icon.png",
        "version": "1.0.0",
        "address": SERVER,
        "minecraftVersion": MC_VER,
        "mainServer": True,
        "autoconnect": False,  # игрок сам выбирает когда подключиться к серверу
        "javaOptions": {
            "supported": ">=17 <22",
            "suggestedMajor": 17,
            "ram": {"recommended": 4096, "minimum": 2048}
        },
        "modules": [{
            "id": f"net.minecraftforge:forge:{MC_VER}-{FORGE_V}",
            "name": f"Minecraft Forge {MC_VER}-{FORGE_V}",
            "type": "ForgeHosted",
            "artifact": {
                "size": 6023232,
                "MD5": "c3394d43bcdf92de0395bd498c2ee2cb",
                "url": f"https://maven.minecraftforge.net/net/minecraftforge/forge/{MC_VER}-{FORGE_V}/forge-{MC_VER}-{FORGE_V}-installer.jar"
            },
            "subModules": [forge_version_manifest_module()] + forge_library_modules()
        }] + submodules  # ForgeMod-модули должны быть на верхнем уровне, а не subModules
    }]
}

out_dir = os.path.join(ROOT, "distribution_files")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "distribution.json")

# Write WITHOUT BOM (utf-8)
with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(distro, f, indent=2, ensure_ascii=False)

# DEV MODE: копируем файл во ВСЕ возможные AppData-папки (имя могло меняться)
appdata = os.environ.get("APPDATA")
if appdata:
    for candidate in ("CounterCraft", "MineStrike", "MyServer Launcher"):
        dev_dir = os.path.join(appdata, candidate)
        os.makedirs(dev_dir, exist_ok=True)
        dev_path = os.path.join(dev_dir, "distribution_dev.json")
        with open(dev_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(distro, f, indent=2, ensure_ascii=False)
        print(f"Copied to {dev_path}")

mods_n   = sum(1 for m in submodules if m["id"].startswith("myserver.mods:"))
admin_n  = sum(1 for m in submodules if m["id"].startswith("myserver.modsadmin:"))
rps_n    = sum(1 for m in submodules if m["id"].startswith("resourcepack:"))
shs_n    = sum(1 for m in submodules if m["id"].startswith("shaderpack:"))
cfgs_n   = sum(1 for m in submodules if m["id"].startswith("config:"))
extras_n = sum(1 for m in submodules if m["id"].startswith("extra:"))

print(f"Wrote {out_path}")
print(f"  mods:           {mods_n}")
print(f"  admin mods:     {admin_n} (only loaded for Be1ho via Microsoft)")
print(f"  resourcepacks:  {rps_n}")
print(f"  shaderpacks:    {shs_n}")
print(f"  configs:        {cfgs_n}")
print(f"  extras:         {extras_n}")
total_bytes = sum(m["artifact"]["size"] for m in submodules)
print(f"  total size:     {total_bytes/1024/1024:.1f} MB")
print()
print("Next step: upload all files from _addons/ AND distribution.json to:")
print(f"  https://github.com/{GH_USER}/{GH_REPO}/releases/tag/{GH_TAG}")
