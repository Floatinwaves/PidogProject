import importlib.util
import os
import sys

from . import fakes

_installed = False


def _register(name, module):
    """Fake-Modul eintragen; __spec__ noetig, damit importlib.util.find_spec() es akzeptiert."""
    import importlib.machinery
    module.__spec__ = importlib.machinery.ModuleSpec(name, None)
    sys.modules[name] = module


def _missing(name):
    return importlib.util.find_spec(name) is None


def install():
    """Haengt die Hardware-Attrappen ein. Mehrfaches Aufrufen ist harmlos."""
    global _installed
    if _installed:
        return
    _installed = True

    # 1) robot_hat.device liest /proc/device-tree (gibt es nur auf dem Pi)
    if not os.path.isdir("/proc/device-tree/"):
        _real_listdir = os.listdir

        def listdir(path="."):
            if str(path).rstrip("/\\").replace("\\", "/") in ("/proc/device-tree", "C:/proc/device-tree"):
                return []
            return _real_listdir(path)

        os.listdir = listdir

    # 2) Linux-Benutzerfunktionen (geteuid, getent, $SUDO_USER, pwd)
    _patch_user_functions()

    # 3) Linux-only Hardwaremodule
    if _missing("lgpio"):
        _register("lgpio", fakes.make_fake_lgpio())
    if _missing("spidev"):
        _register("spidev", fakes.make_fake_spidev())
    if _missing("smbus"):
        _register("smbus", fakes.make_fake_smbus())

    # 4) I2C-Bus: smbus2.SMBus durch Fake ersetzen (vor 'import robot_hat')
    if _missing("fcntl"):  # smbus2 importiert fcntl (nur Linux)
        import types
        fcntl = types.ModuleType("fcntl")
        fcntl.ioctl = lambda *a, **k: 0
        _register("fcntl", fcntl)
    import smbus2
    smbus2.SMBus = fakes.FakeSMBus
    if "smbus" in sys.modules:
        sys.modules["smbus"].SMBus = fakes.FakeSMBus

    # 5) Shell-Befehle des Pi (pinctrl, i2cdetect, play, killall ...) nicht ausfuehren
    _patch_shell_commands()


#: "Home-Verzeichnis" des simulierten Pi-Benutzers (Konfigdateien landen hier statt in C:\\.config)
SIM_HOME = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".sim_home")).replace("\\", "/")
SIM_USER = "pi"


def _patch_user_functions():
    import io
    import types

    if not hasattr(os, "geteuid"):
        os.geteuid = lambda: 1000
    if not hasattr(os, "getuid"):
        os.getuid = lambda: 1000

    os.makedirs(SIM_HOME, exist_ok=True)

    if _missing("pwd") or sys.platform == "win32":
        pwd = types.ModuleType("pwd")
        entry = types.SimpleNamespace(pw_name=SIM_USER, pw_uid=1000, pw_gid=1000, pw_dir=SIM_HOME, pw_shell="/bin/sh")
        pwd.getpwnam = lambda name: entry
        pwd.getpwuid = lambda uid: entry
        _register("pwd", pwd)

    _real_popen = os.popen

    def popen(cmd, mode="r", buffering=-1):
        # Die Pi-Bibliotheken fragen Benutzer und Home per Shell-Befehl ab.
        if "SUDO_USER" in cmd:
            return io.StringIO(SIM_USER + "\n")
        if "getent passwd" in cmd:
            return io.StringIO(SIM_HOME + "\n")
        return _real_popen(cmd, mode, buffering)

    os.popen = popen

    # sudo/amixer/chmod/chown gibt es auf dem Entwicklungsrechner nicht -> nur mitschreiben
    _real_system = os.system

    def system(cmd):
        fakes.COMMAND_LOG.append(cmd)
        return 0

    os.system = system

    def popen_sudo_safe(cmd, mode="r", buffering=-1):
        if cmd.lstrip().startswith("sudo "):
            fakes.COMMAND_LOG.append(cmd)
            return io.StringIO("")
        return popen(cmd, mode, buffering)

    os.popen = popen_sudo_safe

    # Pidog.close() nutzt SIGALRM als 5-Sekunden-Timeout (gibt es unter Windows nicht)
    import signal
    if not hasattr(signal, "SIGALRM"):
        signal.SIGALRM = 14
        signal.alarm = lambda seconds: 0
        _real_signal = signal.signal

        def _signal(signum, handler):
            if signum == 14:
                return None
            return _real_signal(signum, handler)

        signal.signal = _signal


def _patch_shell_commands():
    """robot_hat.utils.run_command/command_exists ersetzen: Befehle werden nur mitgeschrieben."""
    try:
        import robot_hat.utils as rh_utils
        import robot_hat.i2c as rh_i2c
    except ImportError:  # robot_hat nicht installiert -> nichts zu patchen
        return

    def run_command(cmd, user=None, group=None):
        fakes.COMMAND_LOG.append(cmd)
        if "i2cdetect" in cmd:
            return 0, fakes.i2cdetect_output()
        return 0, ""

    def command_exists(cmd):
        return True

    rh_utils.run_command = run_command
    rh_utils.command_exists = command_exists
    rh_i2c.run_command = run_command
