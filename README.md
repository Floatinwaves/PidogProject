# PidogProject

Eigene Software fuer den SunFounder PiDog (Raspberry Pi). Entwickelt und getestet wird am PC
mit einer simulierten Hardware, ausgefuehrt wird sie auf dem Pi.

## Entwicklung am PC (Windows)

```powershell
# venv, SunFounder-Repos (external/), Pakete, Tests
powershell -ExecutionPolicy Bypass -File .\setup_dev.ps1

# Tests und eigene Skripte ohne Aktivierung des venv starten
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe mein_skript.py
```

Wer `.\.venv\Scripts\Activate.ps1` nutzen will, muss einmalig
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` ausfuehren.

`pidog_sim/` ersetzt die Pi-Hardware (I2C-Bus, GPIO, SPI, Shell-Befehle wie `pinctrl`/`i2cdetect`).
Vor dem Import von `pidog` aufrufen:

```python
import pidog_sim
pidog_sim.install()
from pidog import Pidog
```

Alles, was an die Hardware geschrieben wird, steht danach in `pidog_sim.BUS_LOG` (I2C) und
`pidog_sim.COMMAND_LOG` (Shell-Befehle). Sensorwerte lassen sich ueber
`pidog_sim.FakeSMBus.registers[adresse][register]` vorgeben.

## Auf dem Pi

Installation der SunFounder-Module siehe
[Doku](https://docs.sunfounder.com/projects/pidog/de/latest/python/python_start/install_all_modules.html),
danach `git pull` in diesem Repo.
