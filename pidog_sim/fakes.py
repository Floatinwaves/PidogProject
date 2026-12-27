"""Attrappen fuer die Pi-Hardware (I2C-Bus, GPIO)."""
import types
from collections import defaultdict

#: Protokoll aller Schreibzugriffe: [(operation, adresse, register, daten), ...]
BUS_LOG = []

#: Protokoll der (nicht ausgefuehrten) Shell-Befehle, z.B. 'pinctrl set 5 op dl'
COMMAND_LOG = []


#: Simulierte I2C-Geraete (Adresse -> Name): Robot-HAT-MCU und der IMU SH3001 des Pidog
I2C_DEVICES = {0x14: "robot-hat mcu", 0x15: "robot-hat mcu", 0x17: "robot-hat mcu", 0x36: "sh3001 imu"}


def i2cdetect_output():
    """Erzeugt eine Ausgabe wie `i2cdetect -y 1`, damit I2C.scan() die simulierten Geraete findet."""
    lines = ["     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f"]
    for row in range(0, 0x80, 0x10):
        cells = []
        for col in range(16):
            addr = row + col
            cells.append("%02x" % addr if addr in I2C_DEVICES else "--")
        lines.append("%02x: %s" % (row, " ".join(cells)))
    return "\n".join(lines) + "\n"


class FakeSMBus:
    """Ersatz fuer smbus2.SMBus / smbus.SMBus. Schreibt ins BUS_LOG, liest gespeicherte Werte (sonst 0)."""

    #: registers[adresse][register] -> wert; zum Vorgeben von Sensorwerten in Tests
    registers = defaultdict(dict, {0x36: {0x0F: 0x61}})  # 0x0F = Chip-ID-Register des SH3001 (0x61)

    def __init__(self, bus=None, *args, **kwargs):
        self.bus = bus

    def close(self):
        pass

    def _read(self, addr, reg, default=0):
        return self.registers[addr].get(reg, default)

    def write_byte(self, addr, value, *a, **k):
        BUS_LOG.append(("write_byte", addr, None, value))

    def write_byte_data(self, addr, reg, value, *a, **k):
        BUS_LOG.append(("write_byte_data", addr, reg, value))
        self.registers[addr][reg] = value

    def write_word_data(self, addr, reg, value, *a, **k):
        BUS_LOG.append(("write_word_data", addr, reg, value))
        self.registers[addr][reg] = value

    def write_i2c_block_data(self, addr, reg, data, *a, **k):
        BUS_LOG.append(("write_i2c_block_data", addr, reg, list(data)))

    def write_block_data(self, addr, reg, data, *a, **k):
        BUS_LOG.append(("write_block_data", addr, reg, list(data)))

    def read_byte(self, addr, *a, **k):
        return 0

    def read_byte_data(self, addr, reg, *a, **k):
        return self._read(addr, reg)

    def read_word_data(self, addr, reg, *a, **k):
        return self._read(addr, reg)

    def read_i2c_block_data(self, addr, reg, length, *a, **k):
        return [self._read(addr, reg + i) for i in range(length)]

    def read_block_data(self, addr, reg, *a, **k):
        return []


def make_fake_lgpio():
    """Fake-Modul fuer lgpio: Konstanten sind Zahlen, alle Funktionen tun nichts und liefern 0."""
    mod = types.ModuleType("lgpio")
    mod.__fake__ = True
    consts = {
        "SET_PULL_NONE": 0, "SET_PULL_UP": 32, "SET_PULL_DOWN": 64,
        "RISING_EDGE": 1, "FALLING_EDGE": 2, "BOTH_EDGES": 3,
    }
    for k, v in consts.items():
        setattr(mod, k, v)

    class _Callback:
        def cancel(self):
            pass

    def _noop(*a, **k):
        return 0

    def __getattr__(name):
        if name.startswith("__"):
            raise AttributeError(name)
        if name == "callback":
            return lambda *a, **k: _Callback()
        return _noop

    mod.__getattr__ = __getattr__
    return mod


def make_fake_spidev():
    mod = types.ModuleType("spidev")
    mod.__fake__ = True

    class SpiDev:
        max_speed_hz = 0
        mode = 0

        def open(self, *a, **k):
            pass

        def close(self):
            pass

        def xfer(self, data, *a, **k):
            return [0] * len(data)

        xfer2 = xfer

        def writebytes(self, *a, **k):
            pass

        def readbytes(self, n):
            return [0] * n

    mod.SpiDev = SpiDev
    return mod


def make_fake_smbus():
    mod = types.ModuleType("smbus")
    mod.__fake__ = True
    mod.SMBus = FakeSMBus
    return mod
