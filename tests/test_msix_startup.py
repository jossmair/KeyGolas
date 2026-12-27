from unittest.mock import patch, Mock
import pytest
import winreg
from fortinatus import msix_startup as m
from fortinatus import windows


@pytest.mark.parametrize("state,expected", [(0,False),(1,False),(2,True),(3,False),(4,True)])
def test_packaged_read_never_touches_run_key(state,expected):
    with patch.object(windows,"is_packaged",return_value=True), patch.object(m.subprocess,"run",return_value=Mock(returncode=state)) as run, patch.object(winreg,"OpenKey") as registry:
        assert windows.startup_enabled() is expected
        assert run.call_args.args[0][-1]=="--status"
        registry.assert_not_called()


@pytest.mark.parametrize("enable,state", [(True,2),(False,0)])
def test_packaged_change_uses_only_native_task(enable,state):
    with patch.object(windows,"is_packaged",return_value=True),patch.object(m.subprocess,"run",return_value=Mock(returncode=state)) as run,patch.object(winreg,"CreateKey") as registry:
        windows.set_startup(enable)
        assert run.call_args.args[0][-1]==("--enable" if enable else "--disable")
        registry.assert_not_called()


@pytest.mark.parametrize("state",[0,1,3,101])
def test_packaged_cannot_claim_enabled_when_refused(state):
    with patch.object(windows,"is_packaged",return_value=True),patch.object(m.subprocess,"run",return_value=Mock(returncode=state)),patch.object(winreg,"CreateKey") as registry:
        with pytest.raises(OSError):
            windows.set_startup(True)
        registry.assert_not_called()


def test_package_never_migrates_classic_registry():
    with patch.object(windows,"is_packaged",return_value=True),patch.object(winreg,"OpenKey") as reg:
        windows.migrate_startup_name()
        reg.assert_not_called()


@pytest.mark.parametrize("code,expected",[(15700,False),(122,True),(5,True)])
def test_detect_packaging_fail_closed(code,expected):
    with patch.object(m.ctypes.windll.kernel32,"GetCurrentPackageFullName",return_value=code):
        assert m.is_packaged() is expected
