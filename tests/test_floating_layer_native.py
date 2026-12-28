"""Windows hosted CI: real HWND demotion, recovery and no focus theft.

Opt in only on the dedicated Windows runner, never on a user's desktop.
The windows are nonactivating and their lifetime is limited to this test.
"""
import ctypes
from ctypes import wintypes
import os
import sys

import pytest
from fortinatus.desktop_target import FloatingLayer, GWL_EXSTYLE, TOOL_STYLE, WS_EX_TOPMOST, POSITION_FLAGS


@pytest.mark.skipif(sys.platform != "win32" or os.getenv("KEYGOLAS_NATIVE_LAYER_TEST") != "1",
                    reason="native HWND check runs only on the isolated Windows CI runner")
def test_real_hwnd_demote_and_repair_without_changing_foreground_or_geometry():
    user = ctypes.WinDLL("user32", use_last_error=True)
    user.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
        wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
    user.CreateWindowExW.restype = wintypes.HWND
    user.DestroyWindow.argtypes = [wintypes.HWND]
    user.DestroyWindow.restype = wintypes.BOOL
    user.GetForegroundWindow.restype = wintypes.HWND
    user.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user.ShowWindow.restype = wintypes.BOOL
    layer = FloatingLayer(user=user)
    hwnd = user.CreateWindowExW(TOOL_STYLE, "STATIC", "KeyGolas CI Floating Layer",
                              0x80000000, 50, 50, 42, 22, None, None, None, None)
    assert hwnd
    try:
        foreground = user.GetForegroundWindow()
        user.ShowWindow(hwnd, 4)  # SW_SHOWNOACTIVATE
        before = layer.rect(hwnd)
        assert before is not None
        assert layer.restore(hwnd, force=True)
        assert user.GetWindowLongPtrW(hwnd, GWL_EXSTYLE) & WS_EX_TOPMOST
        assert user.SetWindowPos(hwnd, -2, 0, 0, 0, 0, POSITION_FLAGS)  # HWND_NOTOPMOST
        assert not user.GetWindowLongPtrW(hwnd, GWL_EXSTYLE) & WS_EX_TOPMOST
        assert layer.restore(hwnd)
        assert user.GetWindowLongPtrW(hwnd, GWL_EXSTYLE) & WS_EX_TOPMOST
        assert user.GetWindowLongPtrW(hwnd, GWL_EXSTYLE) & TOOL_STYLE == TOOL_STYLE
        after = layer.rect(hwnd)
        assert (after.left, after.top, after.right, after.bottom) == (before.left, before.top, before.right, before.bottom)
        assert user.GetForegroundWindow() == foreground
        user.ShowWindow(hwnd, 0)  # SW_HIDE
        assert not layer.restore(hwnd)
    finally:
        user.DestroyWindow(hwnd)
