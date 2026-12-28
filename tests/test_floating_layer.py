"""Regression coverage for stable non-activating Windows toolbar z-order."""
import os
from unittest.mock import Mock, call

import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest

from fortinatus.config import Settings
from fortinatus.controller import Controller
from fortinatus import desktop_target as target, keyboard_orb


@pytest.fixture
def native():
    user = Mock()
    styles = {1: target.TOOL_STYLE | target.WS_EX_TOPMOST, 2: target.WS_EX_TOPMOST}
    processes = {1: os.getpid(), 2: os.getpid() + 1}
    rectangles = {1: (50, 50, 90, 90), 2: (0, 0, 300, 300)}
    names = {2: "OrdinaryApp"}
    above = {1: 2, 2: 0}
    visible = {1: True, 2: True}
    user.IsWindow.side_effect = lambda hwnd: hwnd in processes
    user.IsWindowVisible.side_effect = lambda hwnd: visible.get(hwnd, False)
    user.IsIconic.return_value = False
    user.GetWindowLongPtrW.side_effect = lambda hwnd, index: styles[hwnd]
    user.GetWindow.side_effect = lambda hwnd, command: above[hwnd]
    user.SetWindowPos.return_value = True

    def process(hwnd, pointer):
        pointer._obj.value = processes[hwnd]
        return 1

    def rect(hwnd, pointer):
        point = pointer._obj
        point.left, point.top, point.right, point.bottom = rectangles[hwnd]
        return True

    def classname(hwnd, output, length):
        output.value = names.get(hwnd, "")
        return len(output.value)

    user.GetWindowThreadProcessId.side_effect = process
    user.GetWindowRect.side_effect = rect
    user.GetClassNameW.side_effect = classname
    return target.FloatingLayer(user=user), user, styles, processes, rectangles, names, above, visible


def test_overlapping_foreign_application_repaired_without_focus_or_geometry(native):
    layer, user, *_ = native
    assert layer.restore(1)
    user.SetWindowPos.assert_called_once_with(1, target.HWND_TOPMOST, 0, 0, 0, 0,
                                             target.POSITION_FLAGS)
    assert target.POSITION_FLAGS & target.SWP_NOACTIVATE
    assert target.POSITION_FLAGS & target.SWP_NOSIZE
    assert target.POSITION_FLAGS & target.SWP_NOMOVE
    user.SetForegroundWindow.assert_not_called()
    user.SetFocus.assert_not_called()
    user.SetWindowLongPtrW.assert_not_called()


def test_restore_native_styles_when_qt_or_windows_recreates_or_demotes_window(native):
    layer, user, styles, *_ = native
    styles[1] = 0
    assert layer.restore(1)
    user.SetWindowLongPtrW.assert_called_once_with(1, target.GWL_EXSTYLE, target.TOOL_STYLE)
    user.SetWindowPos.assert_called_once_with(1, target.HWND_TOPMOST, 0, 0, 0, 0,
                                             target.POSITION_FLAGS)


@pytest.mark.parametrize("reason", ["nonoverlap", "hidden", "own", "companion", "menu", "shell", "none", "minimized"])
def test_clear_or_protected_topmost_windows_not_raised_repeatedly(native, reason):
    layer, user, styles, processes, rectangles, names, above, visible = native
    if reason == "nonoverlap":
        rectangles[2] = (90, 0, 400, 400)
    elif reason == "hidden":
        visible[2] = False
    elif reason == "own":
        processes[2] = os.getpid()
    elif reason == "companion":
        styles[2] |= target.WS_EX_NOACTIVATE  # Voxcalibur and sibling tools.
    elif reason == "menu":
        names[2] = "#32768"
    elif reason == "shell":
        names[2] = "Shell_TrayWnd"
    elif reason == "none":
        above[1] = 0
    else:
        user.IsIconic.return_value = True
    assert not layer.restore(1)
    user.SetWindowPos.assert_not_called()


def test_hidden_own_window_and_foreign_handles_never_raised(native):
    layer, user, *_, visible = native
    visible[1] = False
    assert not layer.restore(1)
    assert not layer.restore(2, force=True)
    user.SetWindowPos.assert_not_called()


def test_show_reapplies_native_noactivate_even_before_visible(native):
    layer, user, styles, *_, visible = native
    visible[1] = False
    styles[1] = 0
    assert layer.restore(1, force=True)
    user.SetWindowLongPtrW.assert_called_once()
    user.SetWindowPos.assert_called_once()


def test_widget_dispatch_ignores_hidden_controls_and_popup(monkeypatch):
    app = Mock()
    app.activePopupWidget.return_value = None
    monkeypatch.setattr(target, "QApplication", app)
    layer = Mock()
    monkeypatch.setattr(target, "floating_layer", lambda: layer)
    visible, hidden = Mock(), Mock()
    visible.isVisible.return_value = True
    visible.winId.return_value = 10
    hidden.isVisible.return_value = False
    target.maintain_tool_windows((visible, hidden))
    layer.restore.assert_called_once_with(10)
    hidden.winId.assert_not_called()
    layer.reset_mock()
    app.activePopupWidget.return_value = object()
    target.maintain_tool_windows((visible,))
    layer.restore.assert_not_called()


def test_manager_watchdog_independent_of_hover_and_stops_with_setting(monkeypatch, tmp_path):
    app = QApplication.instance() or QApplication([])
    controller = Controller(Settings(), tmp_path / "settings.json", no_hooks=True)
    calls = Mock()
    monkeypatch.setattr(keyboard_orb, "maintain_tool_windows", calls)
    manager = keyboard_orb.VirtualKeyboardManager(controller)
    try:
        assert manager.layer_timer.isActive()
        calls.reset_mock()
        manager.orb.down = True  # placement deliberately refuses to move during dragging
        manager.arrows[0].hovered = True
        manager.placement.stop()
        QTest.qWait(manager.layer_timer.interval() + 100)
        calls.assert_called_with((manager.orb, *manager.arrows, manager.panel))
        controller.settings.virtual_keyboard = False
        manager.refresh()
        assert not manager.layer_timer.isActive()
        assert not manager.orb.isVisible()
        assert not any(arrow.isVisible() for arrow in manager.arrows)
    finally:
        manager.stop()
        assert not manager.layer_timer.isActive()
        app.processEvents()
