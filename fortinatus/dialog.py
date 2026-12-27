from copy import deepcopy
from PySide6.QtCore import QEvent, Qt, QSize
from PySide6.QtWidgets import QHBoxLayout, QPlainTextEdit, QPushButton, QStackedWidget, QVBoxLayout, QWidget

from .config import Mapping
from .keys import CTRL, EMERGENCY, KEYS, MODIFIERS, combo_name, normalize_key
from .theme import GoldButton, BackdropDialog, label, utility_icon
from .widgets import ChoiceBox, Switch
from .device_picker import DevicePicker
from .sequence_editor import SequenceEditor


ACTION_CHOICES = [
    ("key", "Autre touche ou raccourci"), ("sequence", "Suite de touches"), ("text", "Écrire un texte"),
    ("mouse_click:left", "Clic gauche"), ("mouse_click:right", "Clic droit"),
    ("mouse_hold:left", "Clic gauche maintenu"), ("mouse_hold:right", "Clic droit maintenu"),
    ("double_click", "Double-clic gauche"), ("mouse_toggle", "Clic verrouillé : appui / appui"),
    ("wheel", "Défiler"), ("move", "Déplacer la souris"),
    ("mouse_click:middle", "Clic du milieu"), ("mouse_hold:middle", "Clic du milieu maintenu"),
    ("disabled", "Ne rien faire"), ("original", "Fonction normale"),
]


def key_combo(exclude_emergency=True):
    combo = ChoiceBox()
    combo.setMaxVisibleItems(15)
    for vk, name in sorted(KEYS.items(), key=lambda item: item[1].casefold()):
        if not exclude_emergency or vk != EMERGENCY:
            combo.addItem(name, vk)
    return combo


class CaptureButton(QPushButton):
    def __init__(self, callback, single=False):
        super().__init__("Choisir au clavier")
        self.callback, self.single, self.recording = callback, single, False
        self.keys = []
        self.clicked.connect(self.begin)
        self.setToolTip("Cliquer, puis appuyer sur la touche ou la combinaison souhaitée. F12 reste réservé.")

    def begin(self):
        self.keys = []
        self.recording = True
        self.setText("Appuyez sur votre touche…" if self.single else "Appuyez sur votre combinaison…")
        self.setFocus(Qt.OtherFocusReason)

    def event(self, event):
        if self.recording and event.type() == QEvent.ShortcutOverride:
            event.accept()
            return True
        if self.recording and event.type() in (QEvent.KeyPress, QEvent.KeyRelease):
            if event.isAutoRepeat():
                return True
            scan = event.nativeScanCode()
            vk = normalize_key(event.nativeVirtualKey(), scan, 1 if scan & 0x100 else 0)
            if vk not in KEYS or vk == EMERGENCY:
                self.setText("Touche indisponible · réessayez")
                return True
            if event.type() == QEvent.KeyPress:
                if vk not in self.keys:
                    self.keys.append(vk)
            elif self.keys and (self.single or vk not in MODIFIERS or all(k in MODIFIERS for k in self.keys)):
                keys = [self.keys[0]] if self.single else self.keys[:8]
                self.recording = False
                self.setText("Choisir au clavier")
                self.callback(keys)
            return True
        return super().event(event)

    def focusOutEvent(self, event):
        self.recording = False
        self.setText("Choisir au clavier")
        super().focusOutEvent(event)


class MappingDialog(BackdropDialog):
    def __init__(self, parent, mapping=None, source=None, kind=None):
        super().__init__(parent)
        title = "Modifier une touche" if mapping else "Ajouter une touche"
        self.reset_requested = False
        self.setMinimumWidth(700)
        self.resize(790, 515)
        self.mapping = deepcopy(mapping) if mapping else Mapping(source or 0x70, kind or "key", keys=[0x41])
        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 6, 20, 20)
        outer.setSpacing(8)
        outer.addWidget(self.header(title))
        modes = QHBoxLayout()
        self.pick_source = QPushButton("1   Choisir la touche")
        self.pick_target = QPushButton("2   Choisir l’action")
        from PySide6.QtWidgets import QButtonGroup
        self.mode = QButtonGroup(self)
        for button in (self.pick_source, self.pick_target):
            button.setCheckable(True)
            button.setAutoDefault(False)
            self.mode.addButton(button)
            modes.addWidget(button)
        self.pick_source.setChecked(True)
        self.pick_source.setIcon(utility_icon("keyboard"))
        self.pick_target.setIcon(utility_icon("mouse"))
        for step in (self.pick_source, self.pick_target):
            step.setIconSize(QSize(24, 24))
        outer.addLayout(modes)
        self.devices = DevicePicker(self)
        self.hint = label("", "Muted")
        outer.addWidget(self.hint)
        outer.addWidget(self.devices)
        self.source_panel = QWidget()
        outer.addWidget(self.source_panel)
        row = QHBoxLayout(self.source_panel)
        row.setContentsMargins(0,0,0,0)
        self.source = key_combo()
        self.source.setCurrentIndex(self.source.findData(self.mapping.source))
        row.addWidget(label("Touche sélectionnée"))
        row.addWidget(self.source, 1)
        row.addWidget(CaptureButton(lambda keys: self.source.setCurrentIndex(self.source.findData(keys[0])), True))
        self.action_panel = QWidget()
        outer.addWidget(self.action_panel)
        row = QHBoxLayout(self.action_panel)
        row.setContentsMargins(0,0,0,0)
        row.addWidget(label("Action"))
        self.kind = ChoiceBox()
        self.kind.setObjectName("ActionChoice")
        self.kind.setIconSize(QSize(24,24))
        self.kind.setMaxVisibleItems(9)
        for value, title in ACTION_CHOICES:
            icon = "keyboard" if value in ("key", "sequence") else "edit" if value == "text" else "mouse"
            if value in ("original", "disabled"):
                icon = "reset" if value == "original" else "quit"
            self.kind.addItem(utility_icon(icon), title, value)
        row.addWidget(self.kind, 2)
        self.stack = QStackedWidget()
        self.pages = {}
        outer.addWidget(self.stack)

        key_page = QWidget()
        key_layout = QVBoxLayout(key_page)
        key_layout.setContentsMargins(0, 0, 0, 0)
        summary = QHBoxLayout()
        summary.addWidget(label("Touche à obtenir", "Muted"))
        key_layout.addLayout(summary)
        self.modifier_checks = []
        modifiers = QHBoxLayout()
        for name, vk, group in [("Ctrl", 0xA2, {0xA2, 0xA3}), ("Alt", 0xA4, {0xA4, 0xA5}),
                                 ("Maj", 0xA0, {0xA0, 0xA1}), ("Win", 0x5B, {0x5B, 0x5C})]:
            check = Switch(name)
            check.setChecked(bool(set(self.mapping.keys) & group) and len(self.mapping.keys) > 1)
            self.modifier_checks.append((check, vk))
            check.toggled.connect(self.manual_keys)
            modifiers.addWidget(check)
        self.advanced = QPushButton("Raccourcis et combinaisons")
        self.advanced.setObjectName("Advanced")
        self.advanced.setIcon(utility_icon("keyboard"))
        self.advanced.setIconSize(QSize(22,22))
        self.advanced.setCheckable(True)
        self.advanced.setChecked(len(self.mapping.keys) > 1)
        self.details = QWidget()
        details = QVBoxLayout(self.details)
        details.setContentsMargins(0,0,0,0)
        details.addLayout(modifiers)
        self.target = key_combo()
        self.target.setCurrentIndex(self.target.findData(self.mapping.keys[-1] if self.mapping.keys else 0x41))
        self.target.currentIndexChanged.connect(self.manual_keys)
        targets = QHBoxLayout()
        targets.addWidget(self.target, 1)
        targets.addWidget(CaptureButton(self.set_keys))
        details.addLayout(targets)
        self.presets = ChoiceBox()
        self.presets.addItem("Raccourcis courants…", None)
        for title, keys in [("Copier · Ctrl + C", [0xA2, 67]), ("Coller · Ctrl + V", [0xA2, 86]),
                            ("Couper · Ctrl + X", [0xA2, 88]), ("Annuler · Ctrl + Z", [0xA2, 90]),
                            ("Rétablir · Ctrl + Y", [0xA2, 89]), ("Tout sélectionner · Ctrl + A", [0xA2, 65]),
                            ("Enregistrer · Ctrl + S", [0xA2, 83]), ("Changer de fenêtre · Alt + Tab", [0xA4, 9]),
                            ("Bureau · Win + D", [0x5B, 68]), ("Explorateur · Win + E", [0x5B, 69]),
                            ("Enregistrer sous · Ctrl + Maj + S", [0xA2, 0xA0, 83])]:
            self.presets.addItem(title, keys)
        self.presets.currentIndexChanged.connect(lambda: self.set_keys(self.presets.currentData()) if self.presets.currentData() else None)
        targets.addWidget(self.presets, 2)
        self.target_keys = self.mapping.keys[:] or [0x41]
        self.key_summary = label(combo_name(self.target_keys), "Key")
        summary.addWidget(self.key_summary, 1)
        summary.addWidget(self.advanced)
        key_layout.addWidget(self.details)
        self.details.setVisible(self.advanced.isChecked())
        self.advanced.toggled.connect(self.details.setVisible)
        self.advanced.toggled.connect(self.show_action)
        key_layout.setSpacing(5)
        self.add_page("key", key_page)
        self.sequence_editor = SequenceEditor(self.mapping, key_combo)
        self.add_page("sequence", self.sequence_editor)

        text_page = QWidget()
        text_layout = QVBoxLayout(text_page)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.addWidget(label("Texte à écrire · 500 caractères maximum", "Muted"))
        self.text = QPlainTextEdit(self.mapping.text)
        self.text.setPlaceholderText("Bonjour, merci pour votre message…")
        text_layout.addWidget(self.text)
        self.add_page("text", text_page)
        self.add_page("mouse_click", label("Gardez la touche appuyée pour glisser. Relâchez pour déposer.", "Subtitle"))
        self.add_page("mouse_hold", label("Gardez la touche appuyée pour glisser. Relâchez pour déposer.", "Subtitle"))
        toggle_page = QWidget()
        toggle_layout = QVBoxLayout(toggle_page)
        toggle_layout.setContentsMargins(0, 0, 0, 0)
        toggle_layout.addWidget(label("Un appui maintient le clic, un autre le relâche.", "Subtitle"))
        self.mouse_button = ChoiceBox()
        for name, value in [("Bouton gauche", "left"), ("Bouton droit", "right"), ("Bouton du milieu", "middle")]:
            self.mouse_button.addItem(name, value)
        self.mouse_button.setCurrentIndex(self.mouse_button.findData(self.mapping.button))
        toggle_layout.addWidget(self.mouse_button)
        toggle_layout.addStretch()
        self.add_page("mouse_toggle", toggle_page)
        self.add_page("double_click", label("Un appui = double-clic gauche.", "Subtitle"))
        self.wheel = ChoiceBox()
        for amount in (120, 240, 360, -120, -240, -360):
            self.wheel.addItem(f"{'Vers le haut' if amount > 0 else 'Vers le bas'} · {abs(amount) // 120} cran(s)", amount)
        self.wheel.setCurrentIndex(self.wheel.findData(self.mapping.amount))
        self.add_page("wheel", self.wheel)
        self.direction = ChoiceBox()
        for title, value in [("Vers la gauche", "left"), ("Vers la droite", "right"), ("Vers le haut", "up"), ("Vers le bas", "down")]:
            self.direction.addItem(title, value)
        self.direction.setCurrentIndex(self.direction.findData(self.mapping.direction))
        self.add_page("move", self.direction)
        self.add_page("disabled", label("Cette touche ne fait rien.", "Subtitle"))
        self.add_page("original", label("Cette touche garde son fonctionnement normal.", "Subtitle"))
        self.kind.currentIndexChanged.connect(self.show_action)
        selection = self.mapping.kind
        if selection in ("mouse_click", "mouse_hold"):
            selection += ":" + self.mapping.button
        self.kind.setCurrentIndex(self.kind.findData(selection))
        self.show_action()
        self.error = label("", "Notice")
        self.error.hide()
        outer.addWidget(self.error)
        buttons = QHBoxLayout()
        cancel = QPushButton("Annuler")
        cancel.clicked.connect(self.reject)
        cancel.setObjectName("CancelMapping")
        buttons.addStretch()
        buttons.addWidget(cancel)
        self.next_step = GoldButton("Continuer   →", self.pick_target.click)
        save = GoldButton("✓   Enregistrer", self.save)
        self.confirm = save
        buttons.addWidget(self.next_step)
        buttons.addWidget(save)
        outer.addLayout(buttons)
        for combo in (self.target, self.source, self.kind):
            combo.currentIndexChanged.connect(self.devices.sync)
        self.pick_target.toggled.connect(self.devices.sync)
        self.pick_target.toggled.connect(self.show_action)
        self.source.currentIndexChanged.connect(self.show_action)
        for control in self.findChildren(QPushButton):
            control.setAutoDefault(False)
        self.show_action()
        self.devices.sync()
        self.resize(self.width(), self.layout().sizeHint().height())

    def add_page(self, kind, widget):
        self.pages[kind] = widget
        self.stack.addWidget(widget)

    def show_action(self, *_):
        kind = self.kind.currentData().partition(":")[0]
        target = self.pick_target.isChecked()
        self.source_panel.setVisible(not target)
        self.action_panel.setVisible(target)
        self.stack.setVisible(target)
        self.devices.setVisible(not target or kind in ("key", "mouse_click", "wheel", "move"))
        self.hint.setText(f"Quand j’appuie sur {self.source.currentText()}, je veux…" if target
                          else "Cliquez sur une touche du clavier ci-dessous ou utilisez votre clavier physique.")
        if hasattr(self, "confirm"):
            self.next_step.setVisible(not target)
            self.confirm.setVisible(target)
            self.error.hide()
        from PySide6.QtWidgets import QSizePolicy
        for name, page in self.pages.items():
            policy = QSizePolicy.Preferred if name == kind else QSizePolicy.Ignored
            page.setSizePolicy(QSizePolicy.Preferred, policy)
        self.stack.setCurrentWidget(self.pages[kind])
        page = self.pages[kind]
        if kind in ("mouse_click", "mouse_hold"):
            if self.source.currentData() in CTRL:
                page.setText("Ctrl seul : clic au relâchement. Ctrl + une touche : raccourci normal." if kind == "mouse_click" else "Ctrl seul maintenu 250 ms : glisser-déposer. Ctrl + une touche : raccourci normal.")
            else:
                page.setText("Gardez la touche appuyée pour glisser. Relâchez pour déposer.")
        if page.layout():
            page.layout().activate()
        self.stack.setFixedHeight(max(42, page.minimumSizeHint().height()))
        if self.isVisible():
            self.layout().activate()
            self.resize(self.width(), self.layout().sizeHint().height())
        self.stack.updateGeometry()

    def set_keys(self, keys):
        if keys:
            self.target_keys = keys[:]
            self.key_summary.setText(combo_name(keys))
            self.target.blockSignals(True)
            self.target.setCurrentIndex(self.target.findData(keys[-1]))
            self.target.blockSignals(False)
            for check, code in self.modifier_checks:
                check.blockSignals(True)
                check.setChecked(code in keys[:-1])
                check.blockSignals(False)
            self.devices.sync()

    def manual_keys(self):
        keys = [vk for checkbox, vk in self.modifier_checks if checkbox.isChecked()]
        target = self.target.currentData()
        if target not in keys:
            keys.append(target)
        self.set_keys(keys)

    def save(self):
        kind, _, button = self.kind.currentData().partition(":")
        self.mapping = Mapping(self.source.currentData(), kind, keys=self.target_keys[:],
                               text=self.text.toPlainText(),
                               button=button or self.mouse_button.currentData(),
                               amount=self.wheel.currentData(), direction=self.direction.currentData(),
                               enabled=self.mapping.enabled)
        self.mapping.sequence = [step[:] for step in self.sequence_editor.steps]
        self.mapping.interval_ms = self.sequence_editor.interval.value()
        try:
            self.mapping.validate()
        except ValueError as exc:
            self.error.setText(str(exc))
            self.error.show()
            return
        self.accept()

    def restore(self):
        self.reset_requested = True
        self.accept()


