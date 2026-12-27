
import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")

from pathlib import Path
from unittest.mock import Mock
import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from fortinatus.config import Settings
from fortinatus.controller import Controller
from fortinatus.keyboard_orb import VirtualKeyboardManager
from fortinatus.mail_domains import DEFAULT_MAIL_SUFFIXES, load_custom_domains, mail_suffixes, save_custom_domains
from fortinatus.virtual_keyboard import VirtualKeyboard
from fortinatus.theme import configure_app

@pytest.fixture
def kb():
    app=QApplication.instance() or QApplication([])
    configure_app(app)
    panel=VirtualKeyboard()
    yield panel
    panel.hide()
    panel.deleteLater()
    app.processEvents()

def test_mail_grid_draft_and_direct_and_modifiers(kb):
    kb.tabs.button(3).click()
    assert kb.stack.currentIndex()==3
    assert len(kb.mail_buttons)==15
    assert {b.text() for b in kb.mail_buttons}==set(DEFAULT_MAIL_SUFFIXES)
    kb.append_text("contact")
    kb.toggle_modifier(0xA2, True)
    kb.mail_buttons[0].click()
    assert kb.text=="contact@gmail.com" and not kb.modifiers
    events=[]
    kb.type_requested.connect(events.append)
    kb.set_direct_input(True)
    kb.mail_buttons[1].click()
    assert events==["@outlook.fr"]
    assert kb.text=="contact@gmail.com"

def test_custom_domains_are_local_and_old_settings_remain_compatible(tmp_path):
    p=tmp_path/"settings.json"
    Settings().save(p)
    before=p.read_bytes()
    assert load_custom_domains(p)==[]
    assert save_custom_domains(p,["Example.FR","@example.fr","@gmail.com","@college.example"])==["@example.fr","@college.example"]
    assert p.read_bytes()==before
    assert Settings.load(p)==Settings()
    assert load_custom_domains(p)==["@example.fr","@college.example"]
    assert mail_suffixes(load_custom_domains(p))[:3]==("@gmail.com","@example.fr","@college.example")
    with pytest.raises(ValueError): save_custom_domains(p,["full@example.fr"])
    assert load_custom_domains(p)==["@example.fr","@college.example"]

def test_manager_refresh_loads_new_custom_domains(kb,tmp_path):
    controller=Controller(Settings(),tmp_path/"settings.json",no_hooks=True)
    manager=VirtualKeyboardManager(controller,desktop=Mock())
    try:
        save_custom_domains(controller.path,["@example.fr"])
        controller.changed.emit()
        assert manager.panel.mail_buttons[1].text()=="@example.fr"
        assert len(manager.panel.mail_buttons)==16
    finally:
        manager.stop()

@pytest.mark.parametrize("width,height",[(620,250),(710,280),(820,320),(900,320)])
def test_mail_grid_is_fully_visible(kb,width,height):
    kb.set_mail_domains(["@example.fr","@college.example","@demo.fr","@domain.example","@example.org"])
    kb.resize(width,height)
    kb.tabs.button(3).click()
    kb.show()
    QApplication.processEvents()
    assert kb.size().width()==width
    for button in kb.mail_buttons:
        assert button.isVisible() and button.width()>100 and button.height()>=16
        assert kb.rect().contains(button.mapTo(kb,button.rect().bottomRight()))
    for button in kb.tabs.buttons():
        assert kb.rect().contains(button.mapTo(kb,button.rect().bottomRight()))

def test_virtual_backspace_repeat(kb):
    kb.append_text("abcdefghijk")
    kb.show()
    QApplication.processEvents()
    button=kb.backspace_button
    assert button.autoRepeat()
    QTest.mousePress(button, Qt.LeftButton)
    QTest.qWait(550)
    QTest.mouseRelease(button, Qt.LeftButton)
    assert len(kb.text)<10
    assert kb.erase_button.autoRepeat()

