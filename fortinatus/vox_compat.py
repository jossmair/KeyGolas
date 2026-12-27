"""Local, read-only interoperability with the official Voxcalibur executable."""
import ctypes
from ctypes import wintypes


class ProcessEntry(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD), ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG),
        ("dwFlags", wintypes.DWORD), ("szExeFile", wintypes.WCHAR * 260),
    ]


def voxcalibur_running(kernel=None):
    """Return bool, or None if Windows could not provide a process snapshot."""
    try:
        kernel = kernel or ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        for function in (kernel.Process32FirstW, kernel.Process32NextW):
            function.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessEntry)]
            function.restype = wintypes.BOOL
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel.CloseHandle.restype = wintypes.BOOL
        handle = kernel.CreateToolhelp32Snapshot(2, 0)
        if handle in (None, ctypes.c_void_p(-1).value):
            return None
        try:
            entry = ProcessEntry()
            entry.dwSize = ctypes.sizeof(entry)
            if not kernel.Process32FirstW(handle, ctypes.byref(entry)):
                return None
            while True:
                if entry.szExeFile.casefold() == "voxcalibur.exe":
                    return True
                entry.dwSize = ctypes.sizeof(entry)
                if not kernel.Process32NextW(handle, ctypes.byref(entry)):
                    # ERROR_NO_MORE_FILES is the normal end.
                    return False if ctypes.get_last_error() == 18 else None
        finally:
            kernel.CloseHandle(handle)
    except OSError:
        return None


def hook_result(swallowed, observe_physical, next_hook):
    """Notify subsequent LL observers even if KeyGolas consumes the input.

    Returning 1 after the observation still prevents delivery of the original
    physical key to the foreground app; only mapped synthetic events reach it.
    """
    if swallowed:
        if observe_physical:
            next_hook()
        return 1
    return next_hook()

def bypass_injected(flags, extra, own_tag, vox_active):
    return extra == own_tag or bool(vox_active and flags & 0x10)
