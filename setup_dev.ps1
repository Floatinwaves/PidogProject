# Richtet die Entwicklungsumgebung auf Windows ein: venv, SunFounder-Repos, Pakete.
# Voraussetzung: Python 3.11+ (pidog nutzt StrEnum) und git.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path .venv)) { python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install -r requirements-dev.txt

New-Item -ItemType Directory -Force external | Out-Null
if (-not (Test-Path external/robot-hat)) { git clone -b 2.5.x --depth 1 https://github.com/sunfounder/robot-hat.git external/robot-hat }
if (-not (Test-Path external/pidog))     { git clone --depth 1 https://github.com/sunfounder/pidog.git external/pidog }

# --no-deps: die Linux-only Abhaengigkeiten (lgpio, spidev ...) ersetzt pidog_sim
& $py -m pip install -e external/robot-hat --no-deps
& $py -m pip install -e external/pidog --no-deps

& $py -m pytest -q
