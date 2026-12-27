import pytest
from fortinatus.config import Mapping, Profile, Settings
from fortinatus.controller import Controller
from fortinatus.engine import Engine


@pytest.mark.parametrize("vk", list(range(65,91))+list(range(48,58))+list(range(0x60,0x6A)))
def test_filter_blocks_only_alphanumeric_repeat(vk):
    engine=Engine(lambda event: None)
    engine.configure(Profile(suppress_repeat=True))
    assert not engine.event(vk,True)
    assert engine.event(vk,True)
    assert not engine.event(vk,False)
    assert not engine.event(vk,True)
    assert not engine.event(vk,False)


@pytest.mark.parametrize("vk",[0x08,0x09,0x0D,0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x2D,0x2E,0x70,0x71,0x6A,0x6B,0x6D])
def test_native_non_alphanumeric_keys_keep_ordinary_repeat(vk):
    engine=Engine(lambda event:None)
    engine.configure(Profile(suppress_repeat=True))
    assert not engine.event(vk,True)
    for _ in range(3): assert not engine.event(vk,True)
    assert not engine.event(vk,False)


@pytest.mark.parametrize("target",[0x41,0x5A,0x30,0x39,0x60,0x69])
def test_synthetic_letter_or_digit_does_not_repeat(target):
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(suppress_repeat=True,mappings=[Mapping(0x70,keys=[target])]))
    engine.event(0x70,True)
    engine.event(0x70,True)
    engine.event(0x70,False)
    assert events==[("key",target,True),("key",target,False)]


@pytest.mark.parametrize("target",[0x08,0x2E,0x25,0x26,0x20,0x09])
def test_remapped_navigation_and_deletion_repeat(target):
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(suppress_repeat=True,mappings=[Mapping(65,keys=[target])]))
    engine.event(65,True)
    engine.event(65,True)
    engine.event(65,False)
    assert events==[("key",target,True),("key",target,True),("key",target,False)]


def test_remapped_wheel_repeats_even_if_source_is_letter():
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(suppress_repeat=True,mappings=[Mapping(65,"wheel",amount=120)]))
    engine.event(65,True)
    engine.event(65,True)
    engine.event(65,False)
    assert events==[("wheel",120),("wheel",120)]


@pytest.mark.parametrize("vk",list(range(48,58)))
def test_inverted_number_row_stays_one_character(vk):
    events=[]
    engine=Engine(events.append)
    engine.configure(Profile(suppress_repeat=True,invert_numbers=True))
    engine.event(vk,True)
    engine.event(vk,True)
    engine.event(vk,False)
    assert events==[("text",chr(vk))]


def test_restore_original_not_needed_for_arrow_without_repeat_filter(tmp_path):
    settings=Settings(profiles=[Profile(suppress_repeat=True)])
    controller=Controller(settings,tmp_path/"settings.json",no_hooks=True)
    assert controller.restore_key(0x25)
    assert not settings.profile.mappings


def test_original_letter_exception_still_bypasses_filter(tmp_path):
    settings=Settings(profiles=[Profile(suppress_repeat=True)])
    controller=Controller(settings,tmp_path/"settings.json",no_hooks=True)
    assert controller.restore_key(65)
    assert settings.profile.mappings==[Mapping(65,"original")]
