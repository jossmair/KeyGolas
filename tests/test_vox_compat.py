from unittest.mock import Mock, patch
import ctypes
import pytest
from fortinatus.config import Mapping, Profile
from fortinatus.engine import Engine
from fortinatus.vox_compat import bypass_injected, hook_result, voxcalibur_running, ProcessEntry


@pytest.mark.parametrize("sticky", [False, True])
@pytest.mark.parametrize("mapping", [[], [Mapping(0xA0,"mouse_click")], [Mapping(0xA0,"disabled")]])
def test_vox_reservation_passes_two_physical_edges_and_does_not_latch(sticky,mapping):
    events = []
    engine = Engine(events.append)
    engine.configure(Profile(sticky_modifiers=sticky, mappings=mapping))
    engine.set_voxcalibur_active(True)
    assert not engine.event(0xA0,True)
    assert not engine.event(0xA0,True)
    assert not engine.event(0xA0,False)
    assert not events and not engine.latched
    assert not engine.vox_shift_passthrough


def test_profile_keeps_shift_mapping_after_vox_closes():
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(mappings=[Mapping(0xA0,"mouse_click")]))
    engine.set_voxcalibur_active(True)
    assert not engine.event(0xA0,True)
    engine.set_voxcalibur_active(False)
    assert not engine.event(0xA0,False)
    assert not events
    assert engine.event(0xA0,True)
    assert engine.event(0xA0,False)
    assert events==[("mouse","left",True),("mouse","left",False)]


def test_vox_starts_during_existing_mapped_press_no_split_edges():
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(mappings=[Mapping(0xA0,"mouse_hold")]))
    assert engine.event(0xA0,True)
    engine.set_voxcalibur_active(True)
    assert engine.event(0xA0,False)
    assert events==[("mouse","left",True),("mouse","left",False)]
    assert not engine.event(0xA0,True)
    assert not engine.event(0xA0,False)


def test_vox_reservation_preserves_shift_with_ctrl_and_other_keys():
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(sticky_modifiers=True,mappings=[Mapping(0xA2,"mouse_click")]))
    engine.set_voxcalibur_active(True)
    assert engine.event(0xA2,True)
    assert not engine.event(0xA0,True)
    assert engine.event(0x53,True)
    assert engine.event(0x53,False)
    assert not engine.event(0xA0,False)
    assert engine.event(0xA2,False)
    assert events==[("key",0xA2,True),("key",0x53,True),("key",0x53,False),("key",0xA2,False)]
    assert not engine.latched and not engine.owners


def test_forward_physical_observation_even_when_keygolas_suppresses_key():
    events = []
    engine = Engine(events.append)
    engine.configure(Profile(mappings=[Mapping(0x46,keys=[0x43])]))
    engine.set_voxcalibur_active(True)
    # Downstream Vox sees F, not a lone Shift. Foreground F stays consumed.
    seen=[]
    for vk,down in [(0xA0,True),(0x46,True),(0x46,False),(0xA0,False)]:
        result=hook_result(engine.event(vk,down),True,lambda:seen.append((vk,down)) or 0)
        assert result == (1 if vk==0x46 else 0)
    assert seen==[(0xA0,True),(0x46,True),(0x46,False),(0xA0,False)]
    assert events==[("key",0x43,True),("key",0x43,False)]


def test_normal_hook_chain_unchanged_when_vox_absent():
    downstream=Mock(return_value=4)
    assert hook_result(True,False,downstream)==1
    downstream.assert_not_called()
    assert hook_result(False,False,downstream)==4
    downstream.assert_called_once_with()


@pytest.mark.parametrize("flags,extra,active,expected",[
    (0,10,True,False),(0x10,10,True,True),(0x10,10,False,False),(0,99,False,True),
    (0x10,99,False,True),(0x10,99,True,True)
])
def test_vox_synthetic_paste_not_remapped(flags,extra,active,expected):
    assert bypass_injected(flags,extra,99,active) is expected


def test_process_detection_matches_only_exact_exe_and_closes_handle():
    kernel=Mock()
    kernel.CreateToolhelp32Snapshot.return_value=123
    def first(handle,ptr):
        ctypes.cast(ptr,ctypes.POINTER(ProcessEntry)).contents.szExeFile="other.exe"
        return True
    def nxt(handle,ptr):
        ctypes.cast(ptr,ctypes.POINTER(ProcessEntry)).contents.szExeFile="VOXCALIBUR.EXE"
        return True
    kernel.Process32FirstW.side_effect=first
    kernel.Process32NextW.side_effect=nxt
    assert voxcalibur_running(kernel) is True
    kernel.CloseHandle.assert_called_once_with(123)


def test_process_detection_failure_does_not_claim_absence():
    kernel=Mock()
    kernel.CreateToolhelp32Snapshot.return_value=ctypes.c_void_p(-1).value
    assert voxcalibur_running(kernel) is None
    kernel.CloseHandle.assert_not_called()
