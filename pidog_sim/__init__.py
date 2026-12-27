"""Hardware-Simulation, damit PiDog-Code auf einem normalen PC (Windows/Linux/Mac) laeuft.

Nutzung - VOR dem Import von robot_hat / pidog aufrufen:

    import pidog_sim
    pidog_sim.install()
    from pidog import Pidog

Ersetzt: /proc/device-tree (Hat-Erkennung), lgpio, spidev, smbus und smbus2.SMBus.
Alle Hardware-Zugriffe werden in pidog_sim.fakes.BUS_LOG mitgeschrieben.
"""
from .install import install  # noqa: F401
from .fakes import BUS_LOG, COMMAND_LOG, FakeSMBus  # noqa: F401
