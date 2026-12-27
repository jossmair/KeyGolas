import pytest
from fortinatus.config import Mapping, Profile
from fortinatus.engine import Engine


def rig(control=0xA2, kind="mouse_hold", button="left", extra=None, **options):
    events = []
    engine = Engine(events.append)
    engine.configure(Profile(mappings=[Mapping(control, kind, button=button), *(extra or [])], **options))
    return engine, events


@pytest.mark.parametrize("control", [0xA2, 0xA3])
@pytest.mark.parametrize("kind", ["mouse_click", "mouse_hold", "mouse_toggle", "double_click"])
@pytest.mark.parametrize("key", [0x43, 0x56, 0x58, 0x5A, 0x53, 0x41, 0x46, 0x31, 0x25])
def test_mouse_mapped_ctrl_preserves_shortcuts_without_click(control, kind, key):
    engine, events = rig(control, kind)
    assert engine.event(control, True)
    assert events == []
    assert engine.event(key, True)
    assert events == [("key", control, True), ("key", key, True)]
    assert engine.event(key, False)
    assert engine.event(control, False)
    assert events == [("key", control, True), ("key", key, True), ("key", key, False), ("key", control, False)]
    assert not engine.owners and not engine.shortcut_controls


@pytest.mark.parametrize("control", [0xA2, 0xA3])
@pytest.mark.parametrize("button", ["left", "right", "middle"])
def test_ctrl_alone_clicks_exactly_once_on_release(control, button):
    engine, events = rig(control, "mouse_click", button)
    assert engine.event(control, True)
    assert engine.event(control, True)
    assert events == []
    assert engine.event(control, False)
    assert events == [("mouse", button, True), ("mouse", button, False)]
    assert not engine.owners


@pytest.mark.parametrize("rule", [Mapping(0x56,"disabled"), Mapping(0x56,"text",text="autre"),
                                  Mapping(0x56,keys=[65]), Mapping(0x56,"original")])
def test_shortcuts_take_priority_over_remapping_and_filters(rule):
    engine, events = rig(extra=[rule], debounce_ms=1000, suppress_repeat=True, sticky_modifiers=True)
    engine.event(0xA2, True)
    for _ in range(2):
        assert engine.event(0x56, True)
        assert engine.event(0x56, False)
    engine.event(0xA2, False)
    assert [event for event in events if event == ("key", 0x56, True)] == [("key", 0x56, True)] * 2
    assert not any(event[0] == "text" or event[:2] == ("key", 65) for event in events)
    assert not engine.owners and not engine.latched


def test_two_shortcuts_in_same_ctrl_press_and_release_order():
    engine, events = rig()
    engine.event(0xA2, True)
    engine.event(0x43, True)
    engine.event(0x43, False)
    engine.event(0x56, True)
    engine.event(0x56, True)
    assert events[-1] == ("key", 0x56, True)
    engine.event(0xA2, False)
    engine.event(0x56, False)
    assert events[-2:] == [("key", 0xA2, False), ("key", 0x56, False)]
    assert not engine.owners and not engine.shortcut_controls


@pytest.mark.parametrize("exit_action", ["pause", "configure", "emergency"])
@pytest.mark.parametrize("chord", [True, False])
def test_exit_paths_release_shortcut_or_cancel_pending_click(exit_action, chord):
    engine, events = rig(kind="mouse_click")
    engine.event(0xA2, True)
    if chord:
        engine.event(0x56, True)
    if exit_action == "pause":
        engine.pause()
    elif exit_action == "configure":
        engine.configure(Profile())
    else:
        engine.event(0x7B, True)
    if chord:
        assert events[-2:] == [("key", 0x56, False), ("key", 0xA2, False)]
        assert engine.event(0x56, False)
    else:
        assert not events
    assert engine.event(0xA2, False)
    assert not engine.owners and not engine.pending_ctrl and not engine.shortcut_controls


def test_both_control_keys_promote_independently():
    engine, events = rig(extra=[Mapping(0xA3,"mouse_hold")])
    engine.event(0xA2, True)
    engine.event(0xA3, True)
    engine.event(0x56, True)
    assert events == [("key",0xA2,True), ("key",0xA3,True), ("key",0x56,True)]
    engine.event(0x56, False)
    engine.event(0xA2, False)
    assert engine.owners[("key",0xA3)]
    engine.event(0xA3, False)
    assert not engine.owners


def test_mouse_toggle_taps_can_lock_and_unlock_without_shortcut_clicks():
    engine, events = rig(kind="mouse_toggle")
    engine.event(0xA2, True)
    engine.event(0xA2, False)
    assert engine.toggled
    engine.event(0xA2, True)
    engine.event(0xA2, False)
    assert not engine.toggled
    assert events == [("mouse","left",True), ("mouse","left",False)]


@pytest.mark.parametrize("kind", ["mouse_click", "mouse_hold"])
def test_explicit_hold_drags_after_grace_period_and_releases_before_shortcut(kind):
    engine, events = rig(kind=kind)
    now = [0.]
    engine.clock = lambda: now[0]
    engine.event(0xA2, True)
    now[0] = .24
    engine.tick()
    assert not events
    now[0] = .25
    engine.tick()
    assert events == [("mouse","left",True)]
    engine.event(0x43, True)
    assert events == [("mouse","left",True),("mouse","left",False),("key",0xA2,True),("key",0x43,True)]
    engine.event(0x43,False)
    engine.event(0xA2,False)
    assert not engine.owners


def test_other_mouse_owner_is_not_released_by_shortcut():
    engine, events = rig(extra=[Mapping(0x70,"mouse_hold")])
    engine.event(0x70, True)
    engine.event(0xA2, True)
    engine.event(0x56, True)
    assert ("mouse","left",False) not in events
    engine.event(0x56, False)
    engine.event(0xA2, False)
    engine.event(0x70, False)
    assert events[-1] == ("mouse","left",False)


def test_unmapped_ctrl_remains_native():
    engine, events = rig(control=0xA3)
    assert not engine.event(0xA2, True)
    assert not engine.event(0x56, True)
    assert not events
    engine.event(0x56, False)
    engine.event(0xA2, False)


def test_ctrl_shift_s_is_ordered_without_click():
    engine, events = rig(kind="mouse_click")
    for vk in [0xA2, 0xA0, 0x53]:
        assert engine.event(vk, True)
    for vk in [0x53, 0xA0, 0xA2]:
        assert engine.event(vk, False)
    assert events == [("key", k, True) for k in [0xA2,0xA0,0x53]] + [
                      ("key", k, False) for k in [0x53,0xA0,0xA2]]


def test_shift_before_ctrl_preserves_native_shift_and_no_click():
    engine, events = rig(kind="mouse_click")
    assert not engine.event(0xA0, True)
    assert engine.event(0xA2, True)
    assert engine.event(0x53, True)
    assert engine.event(0x53, False)
    assert engine.event(0xA2, False)
    assert not engine.event(0xA0, False)
    assert events == [("key",0xA2,True),("key",0x53,True),("key",0x53,False),("key",0xA2,False)]


def test_sticky_shift_before_ctrl_preserves_shift_and_shortcut():
    engine, events = rig(kind="mouse_click", sticky_modifiers=True)
    for vk in [0xA0, 0xA2, 0x53]:
        assert engine.event(vk, True)
    for vk in [0x53, 0xA2, 0xA0]:
        assert engine.event(vk, False)
    assert events == [("key", 0xA2, True),("key", 0xA0, True),("key",0x53,True),
                      ("key",0x53,False),("key",0xA2,False),("key",0xA0,False)]
    assert not engine.latched and not engine.owners


def test_native_other_ctrl_and_mouse_mapped_ctrl_do_not_click():
    engine, events = rig(control=0xA2,kind="mouse_click")
    engine.event(0xA2, True)
    engine.event(0xA3, True)
    engine.event(0x43, True)
    engine.event(0x43, False)
    engine.event(0xA3, False)
    engine.event(0xA2, False)
    assert not any(e[0]=="mouse" for e in events)
    assert not engine.owners


@pytest.mark.parametrize("control", [0xA2, 0xA3])
@pytest.mark.parametrize("kind", ["mouse_click", "mouse_hold"])
@pytest.mark.parametrize("button", ["left", "right", "middle"])
def test_ctrl_stays_mouse_down_until_release_for_both_click_choices(control, kind, button):
    engine, events = rig(control, kind, button)
    now = [0.]
    engine.clock = lambda: now[0]
    assert engine.event(control, True)
    now[0] = .24
    engine.tick()
    assert events == []
    now[0] = .25
    engine.tick()
    assert events == [("mouse", button, True)]
    for moment in (.50, 1., 5.):
        now[0] = moment
        engine.tick()
        assert engine.event(control, True)
        assert events == [("mouse", button, True)]
        assert engine.owners[("mouse", button)] == 1
    assert engine.event(control, False)
    assert events == [("mouse", button, True), ("mouse", button, False)]
    assert not engine.owners


@pytest.mark.parametrize("kind", ["mouse_click", "mouse_hold"])
@pytest.mark.parametrize("key", [0x43, 0x56, 0x58])
def test_native_shortcut_at_240_ms_never_starts_mouse_hold(kind,key):
    engine, events = rig(kind=kind)
    now=[0.]
    engine.clock=lambda: now[0]
    engine.event(0xA2,True)
    now[0]=.24
    engine.tick()
    engine.event(key,True)
    now[0]=.5
    engine.tick()
    engine.event(key,False)
    engine.event(0xA2,False)
    assert events==[("key",0xA2,True),("key",key,True),("key",key,False),("key",0xA2,False)]


@pytest.mark.parametrize("kind", ["mouse_click","mouse_hold"])
@pytest.mark.parametrize("action", ["pause","configure","emergency"])
def test_held_ctrl_click_releases_on_every_stop_path(kind,action):
    engine, events = rig(kind=kind)
    now=[0.]
    engine.clock=lambda: now[0]
    engine.event(0xA2,True)
    now[0]=.3
    engine.tick()
    if action=="pause": engine.pause()
    elif action=="configure": engine.configure(Profile())
    else: engine.event(0x7B,True)
    assert events==[("mouse","left",True),("mouse","left",False)]
    assert engine.event(0xA2,False)
    assert len(events)==2 and not engine.owners
