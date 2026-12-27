"""Native MSIX startup task, never the virtualized Run registry."""
import ctypes
from enum import IntEnum
from pathlib import Path
import subprocess
import sys


class StartupState(IntEnum):
    DISABLED = 0
    DISABLED_BY_USER = 1
    ENABLED = 2
    DISABLED_BY_POLICY = 3
    ENABLED_BY_POLICY = 4

    @property
    def enabled(self):
        return self in (self.ENABLED, self.ENABLED_BY_POLICY)


def is_packaged():
    if sys.platform != "win32":
        return False
    length = ctypes.c_uint32(0)
    # Only an explicit no-package result may use the classic registry.
    return ctypes.windll.kernel32.GetCurrentPackageFullName(ctypes.byref(length), None) != 15700


def native_state(action="status"):
    if action not in ("status", "enable", "disable"):
        raise ValueError(action)
    launcher = Path(sys.executable).with_name("KeyGolasStartup.exe")
    try:
        process = subprocess.run([str(launcher), "--" + action], check=False,
                                 timeout=5, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return StartupState(process.returncode)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        raise OSError("La tâche de démarrage Windows de KeyGolas est indisponible.") from exc


def native_set(enabled):
    state = native_state("enable" if enabled else "disable")
    if state.enabled != bool(enabled):
        if state in (StartupState.DISABLED_BY_POLICY, StartupState.ENABLED_BY_POLICY):
            raise OSError("Le démarrage est géré par une stratégie Windows.")
        if state == StartupState.DISABLED_BY_USER:
            raise OSError("Activez KeyGolas dans Paramètres Windows > Applications > Démarrage.")
        raise OSError("Windows n'a pas appliqué le réglage de démarrage de KeyGolas.")
