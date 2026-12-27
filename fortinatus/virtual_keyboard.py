"""A non-activating, mouse-operated keyboard with a Unicode composition buffer."""
import unicodedata

from PySide6.QtCore import QEvent, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QApplication, QButtonGroup, QGridLayout, QHBoxLayout, QPlainTextEdit,
                              QLayout, QPushButton, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget)

from .desktop_target import protect_tool_window, reject_mouse_activation
from .keyboard_layout import CHARACTERS, LETTER_ROWS, NUMBER_KEYS, SPECIAL_KEYS, erase_character, unicode_character
from .mail_domains import mail_suffixes
from .theme import background, app_icon, label, paint_shell, trash_icon, utility_icon


class KeyboardHandle(QWidget):
    """Move the tool window directly, without starting an activating native move."""
    moved = Signal()

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("KeyboardHandle")
        self.setFocusPolicy(Qt.NoFocus)
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip("Faites glisser cette barre pour déplacer le clavier")
        self.setAccessibleName("Déplacer le clavier")
        self.origin = None
        self.dragged = False

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.origin = event.globalPosition().toPoint()
            self.start_position = self.window().pos()
            self.dragged = False
            self.setCursor(Qt.ClosedHandCursor)
            event.accept()

    def mouseMoveEvent(self, event):
        if self.origin is not None and event.buttons() & Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self.origin
            if self.dragged or delta.manhattanLength() >= QApplication.startDragDistance():
                self.dragged = True
                self.window().move(self.start_position + delta)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.origin is not None:
            moved = self.dragged
            self.origin = None
            self.dragged = False
            self.setCursor(Qt.OpenHandCursor)
            if moved:
                self.moved.emit()
            event.accept()


class ResizeCorner(QWidget):
    """Resize the floating keyboard without activating it."""
    finished = Signal()

    def __init__(self, parent, left, top):
        super().__init__(parent)
        self.left = left
        self.top = top
        self.setFixedSize(16, 16)
        self.setCursor(Qt.SizeFDiagCursor if left == top else Qt.SizeBDiagCursor)
        self.setToolTip("Faites glisser ce coin pour redimensionner le clavier")
        self.setAccessibleName("Redimensionner le clavier virtuel")
        self.origin = None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.origin = event.globalPosition().toPoint()
            self.initial_geometry = self.parentWidget().geometry()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.origin is None:
            return
        delta = event.globalPosition().toPoint() - self.origin
        panel = self.parentWidget()
        initial = self.initial_geometry
        area = panel.screen().availableGeometry()
        width = initial.width() + (-delta.x() if self.left else delta.x())
        height = initial.height() + (-delta.y() if self.top else delta.y())
        max_width = initial.right() - area.left() + 1 if self.left else area.right() - initial.x() + 1
        max_height = initial.bottom() - area.top() + 1 if self.top else area.bottom() - initial.y() + 1
        bounds = QSize(max_width, max_height).boundedTo(panel.maximumSize())
        size = QSize(width, height).boundedTo(bounds).expandedTo(panel.minimumSize())
        position = initial.topLeft()
        if self.left:
            position.setX(initial.right() - size.width() + 1)
        if self.top:
            position.setY(initial.bottom() - size.height() + 1)
        panel.resize(size)
        panel.move(position)
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.origin is not None:
            self.origin = None
            self.finished.emit()
            event.accept()

    def enterEvent(self, event):
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        if not self.underMouse() and self.origin is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(16 if self.left else 0, 16 if self.top else 0)
        painter.scale(-1 if self.left else 1, -1 if self.top else 1)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#123a29"))
        painter.drawRoundedRect(0, 0, 15, 15, 5, 5)
        painter.setPen(QPen(QColor("#ffe6a1"), 1.4, Qt.SolidLine, Qt.RoundCap))
        for offset in (5, 9):
            painter.drawLine(offset, 13, 13, offset)


class KeyCap(QPushButton):
    def __init__(self, text, callback, parent=None, secondary="", checkable=False, height=40, minimum_width=32, fit_text=False):
        super().__init__(text, parent)
        self.setObjectName("VirtualKey")
        self.setStyleSheet("QPushButton#VirtualKey {padding:0; border:none; min-height:0; background:transparent;"
                          "}")
        self.secondary = secondary
        self.fit_text = fit_text
        self.setFocusPolicy(Qt.NoFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(checkable)
        self.setMinimumWidth(minimum_width)
        self.setMinimumHeight(16)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.setAccessibleName(text)
        self.clicked.connect(callback)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        if not self.isEnabled():
            painter.setOpacity(.35)
        rect = QRectF(self.rect()).adjusted(0, 0, 0, -1)
        if self.isDown():
            rect.translate(0, 1.5)
        active = self.isChecked() or self.isDown()
        hover = self.underMouse()
        painter.setBrush(QColor("#ead6a1" if active else "#286049" if hover else "#11352b"))
        painter.setPen(QPen(QColor("#c1ab72" if hover or active else "#476457"), 1))
        painter.drawRoundedRect(rect.adjusted(1,1,-1,-1), 7, 7)
        painter.setPen(QColor("#132d1b" if active else "#fffbe9"))
        font = QFont("Calibri")
        font.setPixelSize(min(27 if len(self.text()) <= 2 else 18, max(13, int(self.height()*.68))))
        font.setWeight(QFont.DemiBold)
        painter.setFont(font)
        text_rect = rect.adjusted(5, 1, -5, -4)
        if self.secondary:
            text_rect.adjust(0, 4, 0, 0)
        display = self.text()
        if self.fit_text:
            while font.pixelSize() > 11 and painter.fontMetrics().horizontalAdvance(display) > text_rect.width():
                font.setPixelSize(font.pixelSize() - 1)
                painter.setFont(font)
            display = painter.fontMetrics().elidedText(display, Qt.ElideRight, max(0, int(text_rect.width())))
        painter.drawText(text_rect, Qt.AlignCenter, display)
        if self.secondary:
            painter.setFont(QFont("Segoe UI", 6 if self.height() < 31 else 7))
            painter.setPen(QColor("#454426" if active else "#f2db99"))
            painter.drawText(rect.adjusted(6, 2, -5, -4), Qt.AlignTop | Qt.AlignRight, self.secondary)


class InsertButton(QPushButton):
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        area = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        if self.isDown():
            area.translate(0, 1)
        if self.isEnabled():
            border = QPainterPath()
            border.addRoundedRect(area, 8, 8)
            p.setClipPath(border)
            p.drawPixmap(area, background("gold"), QRectF(260, 168, 1652, 376))
            ink = QColor("#143829")
            if self.underMouse():
                p.fillRect(area, QColor(255,255,255,50))
        else:
            p.setBrush(QColor("#16382e"))
            p.setPen(QColor("#567164"))
            p.drawRoundedRect(area, 7, 7)
            ink = QColor("#adbfaf")
        p.setPen(ink)
        p.setFont(QFont("Georgia", 12, QFont.Bold))
        p.drawText(area.adjusted(0,0,-22,0), Qt.AlignCenter, "Insérer")
        p.translate(area.right()-20, area.center().y())
        p.setPen(QPen(ink, 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawLine(-8,0,6,0)
        p.drawLine(1,-5,6,0)
        p.drawLine(1,5,6,0)


def tool_button(text, callback, name="KeyboardTab"):
    item = QPushButton(text)
    item.setObjectName(name)
    item.setFocusPolicy(Qt.NoFocus)
    item.setCursor(Qt.PointingHandCursor)
    item.clicked.connect(callback)
    return item


class VirtualKeyboard(QWidget):
    insert_requested = Signal(str)
    type_requested = Signal(str)
    key_requested = Signal(list)
    hidden = Signal()
    emergency_requested = Signal()
    moved = Signal()
    fit_requested = Signal()
    target_pick_requested = Signal()

    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus)
        self.setWindowTitle("KeyGolas · Clavier virtuel")
        self.setWindowIcon(app_icon())
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFocusPolicy(Qt.NoFocus)
        self.setMinimumSize(620, 250)
        self.setMaximumSize(900, 320)
        self.text = ""
        self.direct_input = False
        self.shift = self.caps = self.altgr = False
        self.unicode_code = "20AC"
        self.character_buttons = []
        self.modifier_buttons = {0xA2: [], 0xA4: [], 0x5B: []}
        self.modifiers = set()
        self.setStyleSheet("""
            QPushButton {padding:3px 8px; min-height:21px}
            QLabel#KeyboardDestination {color:white;font-size:14px}
            QLabel#KeyboardError {color:#ffda91}
            QPushButton#KeyboardTab {padding:1px 5px;min-height:23px;color:#f5efdd;
                font:12pt "Georgia";border:1px solid #496953;border-radius:6px;background:#102e24}
            QPushButton#KeyboardTab:hover {color:white;background:#23543f;border-color:#debd7a}
            QPushButton#KeyboardTab:checked {color:#143829;border-color:#f6dfa3;
                background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ffedba,stop:1 #dfbd78)}
            QPushButton#KeyboardClear,QPushButton#KeyboardErase,QPushButton#KeyboardPick {
                padding:2px 6px;background:rgba(8,36,29,220);border:1px solid #476554;color:#f3ecd9}
            QPushButton#KeyboardClear:hover,QPushButton#KeyboardErase:hover,QPushButton#KeyboardPick:hover {
                background:#215b44;border-color:#e4c078}
            QPushButton#KeyboardInsert {color:#142d21;font-weight:600;background:#f4d28a;border:1px solid #ffe4a8}
            QPushButton#KeyboardInsert:hover {background:#ffe5a7}
            QPushButton#KeyboardInsert:disabled,QPushButton#KeyboardClear:disabled,QPushButton#KeyboardErase:disabled {
                color:#aabbb3;background:#132d26;border:1px solid #394d44}
        """)
        root = QVBoxLayout(self)
        root.setSizeConstraint(QLayout.SetNoConstraint)
        root.setContentsMargins(18, 3, 18, 10)
        root.setSpacing(4)
        self.handle = KeyboardHandle(self)
        self.handle.moved.connect(self.moved)
        header = QHBoxLayout(self.handle)
        header.setContentsMargins(0, 0, 0, 0)
        grip = label("⠿")
        grip.setStyleSheet("color:#ffda52; font:18pt 'Segoe UI';")
        grip.setAttribute(Qt.WA_TransparentForMouseEvents)
        header.addWidget(grip)
        title = label("Clavier virtuel", "CardTitle")
        title.setStyleSheet("font:bold 14pt 'Georgia'; color:#ffe6ad;")
        title.setAttribute(Qt.WA_TransparentForMouseEvents)
        header.addWidget(title)
        self.destination = label("Cliquez dans le champ où écrire.", "KeyboardDestination")
        self.destination.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.destination.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.destination.setAttribute(Qt.WA_TransparentForMouseEvents)
        header.addWidget(self.destination, 1)
        hide = tool_button("×", self.hide_keyboard)
        hide.setObjectName("Caption")
        hide.setFixedSize(32, 32)
        hide.setAccessibleName("Masquer le clavier virtuel")
        hide.setToolTip("Masquer le clavier")
        header.addWidget(hide)
        root.addWidget(self.handle)
        self.preview = QPlainTextEdit()
        self.preview.setObjectName("Composition")
        self.preview.setReadOnly(True)
        self.preview.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.preview.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.preview.setFocusPolicy(Qt.NoFocus)
        self.preview.setFixedHeight(44)
        self.preview.setPlaceholderText("Votre texte… puis Insérer")
        self.preview.setAccessibleName("Texte à insérer")
        footer = QHBoxLayout()
        footer.addWidget(self.preview, 1)
        root.addLayout(footer)
        tabs = QHBoxLayout()
        tabs.setSpacing(3)
        header.insertLayout(2, tabs)
        self.tabs = QButtonGroup(self)
        self.stack = QStackedWidget()
        self.stack.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        for index, caption in enumerate(("Clavier", "Caractères", "Touches", "Mail")):
            item = tool_button(caption, lambda checked=False, i=index: self.stack.setCurrentIndex(i))
            item.setCheckable(True)
            self.tabs.addButton(item, index)
            item.setFixedWidth((84, 105, 82, 64)[index])
            tabs.addWidget(item)
        self.tabs.button(0).setChecked(True)
        self.stack.currentChanged.connect(lambda index: self.tabs.button(index).setChecked(True))
        self.clear_button = tool_button("Vider", self.clear_text, "KeyboardClear")
        self.clear_button.setIcon(trash_icon())
        self.clear_button.setFixedWidth(84)
        self.clear_button.setToolTip("Effacer le texte préparé")
        footer.addWidget(self.clear_button)
        self.stack.addWidget(self.letters_page())
        self.stack.addWidget(self.characters_page())
        self.stack.addWidget(self.special_page())
        self.stack.addWidget(self.mail_page())
        root.addWidget(self.stack, 1)
        self.erase_button = tool_button("Effacer", lambda: self.send_shortcut([0x08]), "KeyboardErase")
        self.erase_button.setText("⌫  Effacer")
        self.erase_button.setToolTip("Effacer le caractère avant le curseur dans le champ sélectionné")
        self.erase_button.setEnabled(False)
        self.erase_button.setAutoRepeat(True)
        self.erase_button.setAutoRepeatDelay(350)
        self.erase_button.setAutoRepeatInterval(75)
        footer.addWidget(self.erase_button)
        self.error = label("", "KeyboardError")
        self.error.setWordWrap(True)
        self.error.setMaximumWidth(124)
        self.error.hide()
        header.insertWidget(3, self.error)
        self.pick_button = tool_button("Choisir où écrire", lambda: self.target_pick_requested.emit(), "KeyboardPick")
        self.pick_button.setIcon(utility_icon("mouse"))
        self.pick_button.setToolTip("Masquer le clavier, cliquer dans le champ souhaité, puis retrouver le clavier et votre texte")
        self.pick_button.setAccessibleName("Choisir où écrire")
        footer.addWidget(self.pick_button)
        self.insert_button = InsertButton("Insérer")
        self.insert_button.setObjectName("KeyboardInsert")
        self.insert_button.setFocusPolicy(Qt.NoFocus)
        self.insert_button.setFixedWidth(116)
        self.insert_button.setCursor(Qt.PointingHandCursor)
        self.insert_button.clicked.connect(lambda: self.insert_requested.emit(self.text))
        self.insert_button.setAccessibleName("Insérer dans la zone de saisie précédente")
        self.insert_button.setEnabled(False)
        self.insert_button.setFixedHeight(40)
        footer.addWidget(self.insert_button)
        self.resize_corners = [ResizeCorner(self, left, top)
                               for top in (False, True) for left in (False, True)]
        for corner in self.resize_corners:
            corner.raise_()
        self.resize(900, 320)
        self.update_density()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "resize_corners"):
            self.update_density()

    def update_density(self):
        for corner in self.resize_corners:
            corner.move(0 if corner.left else self.width() - corner.width(),
                        0 if corner.top else self.height() - corner.height())
        self.preview.setFixedHeight(36 if self.height() < 290 else 44)
        for control in (self.clear_button, self.erase_button, self.pick_button, self.insert_button):
            control.setFixedHeight(32 if self.height() < 290 else 40)
        self.destination.setVisible(self.width() >= 770)

    def nativeEvent(self, event_type, message):
        handled, result = reject_mouse_activation(message)
        return (handled, result) if handled else super().nativeEvent(event_type, message)

    def event(self, event):
        result = super().event(event)
        if event.type() == QEvent.DevicePixelRatioChange:
            self.fit_requested.emit()
        return result

    def reveal(self):
        protect_tool_window(self)
        self.show()
        self.raise_()

    def hide_keyboard(self):
        self.hide()
        self.clear_modifiers()
        self.hidden.emit()

    def set_target(self, target):
        name = target.title if target else "Cliquez dans le champ où écrire."
        self.destination.setText(("Vers : " if target else "") + (name if len(name) <= 52 else name[:49] + "…"))
        self.destination.setToolTip(name)
        self.erase_button.setEnabled(target is not None)
        self.error.setText("")
        self.error.hide()

    def show_error(self, message):
        self.error.setText(message)
        self.error.setVisible(bool(message))

    def refresh_text(self):
        self.preview.setPlainText(self.text)
        self.preview.moveCursor(self.preview.textCursor().MoveOperation.End)
        self.insert_button.setEnabled(bool(self.text))
        self.clear_button.setEnabled(bool(self.text))
        self.error.setText("")
        self.error.hide()

    def set_direct_input(self, enabled):
        if enabled == self.direct_input:
            return
        self.direct_input = enabled
        self.preview.setPlaceholderText("Saisie directe dans le champ sélectionné" if enabled
                                        else "Votre texte… puis Insérer")

    def append_text(self, value):
        if self.direct_input:
            self.type_requested.emit(value)
            return
        if len(self.text) + len(value) > 10000:
            self.show_error("Insérez ce texte avant de continuer.")
            return
        self.text += value
        self.refresh_text()

    def clear_text(self):
        self.text = ""
        self.refresh_text()

    def backspace(self):
        if self.direct_input:
            self.send_shortcut([0x08])
            return
        self.text = erase_character(self.text)
        self.refresh_text()

    def new_row(self, layout):
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        layout.addLayout(row, 1)
        return row

    def add_character_key(self, row, base, shifted=None, alt="", vk=None, stretch=1):
        data = (base, shifted if shifted is not None else base.upper(), alt, vk or ord(base.upper()))
        item = KeyCap(base, lambda checked=False, value=data: self.type_character(value), secondary=shifted or "")
        row.addWidget(item, stretch)
        self.character_buttons.append((item, data))
        return item

    def letters_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        row = self.new_row(layout)
        for data in NUMBER_KEYS:
            self.add_character_key(row, *data)
        row = self.new_row(layout)
        for char in LETTER_ROWS[0]:
            self.add_character_key(row, char.lower())
        self.add_character_key(row, "^", "¨", "", 0xDD)
        self.add_character_key(row, "$", "£", "€", 0xBA)
        row = self.new_row(layout)
        self.caps_button = KeyCap("Verr. Maj", self.toggle_caps, checkable=True)
        row.addWidget(self.caps_button, 2)
        for char in LETTER_ROWS[1]:
            self.add_character_key(row, char.lower())
        self.add_character_key(row, "ù", "%", "", 0xC0)
        row = self.new_row(layout)
        self.shift_button = KeyCap("Maj", self.toggle_shift, checkable=True)
        row.addWidget(self.shift_button, 2)
        for char in LETTER_ROWS[2]:
            self.add_character_key(row, char.lower())
        for data in [("é", "É", "", 0x32), ("è", "È", "", 0x37), (",", "?", "", 0xBC), (".", ";", "", 0xBE)]:
            self.add_character_key(row, *data)
        self.backspace_button = KeyCap("⌫", self.backspace)
        self.backspace_button.setAccessibleName("Retour arrière")
        self.backspace_button.setAutoRepeat(True)
        self.backspace_button.setAutoRepeatDelay(350)
        self.backspace_button.setAutoRepeatInterval(75)
        row.addWidget(self.backspace_button, 2)
        row = self.new_row(layout)
        self.add_modifiers(row)
        self.altgr_button = KeyCap("AltGr", self.toggle_altgr, checkable=True)
        row.addWidget(self.altgr_button, 1)
        row.addWidget(KeyCap("Espace", lambda: self.compose_or_send(" ", 0x20)), 4)
        row.addWidget(KeyCap("Tab", lambda: self.compose_or_send("\t", 9)), 1)
        row.addWidget(KeyCap("Entrée", lambda: self.compose_or_send("\n", 13)), 2)
        return page

    def add_modifiers(self, row):
        for caption, key in [("Ctrl", 0xA2), ("Alt", 0xA4), ("Win", 0x5B)]:
            item = KeyCap(caption, lambda checked, k=key: self.toggle_modifier(k, checked), checkable=True)
            self.modifier_buttons[key].append(item)
            row.addWidget(item, 1)

    def mail_page(self):
        page = QWidget()
        self.mail_grid = QGridLayout(page)
        self.mail_grid.setContentsMargins(0, 0, 0, 0)
        self.mail_grid.setSpacing(4)
        self.mail_buttons = []
        self._mail_suffixes = ()
        self.set_mail_domains(())
        return page

    def set_mail_domains(self, custom):
        suffixes = mail_suffixes(custom)
        if suffixes == self._mail_suffixes:
            return
        self._mail_suffixes = suffixes
        for button in self.mail_buttons:
            self.mail_grid.removeWidget(button)
            button.hide()
            button.deleteLater()
        self.mail_buttons = []
        for index, suffix in enumerate(suffixes):
            item = KeyCap(suffix, lambda checked=False, value=suffix: self.type_mail_suffix(value), fit_text=True)
            item.setToolTip("Insérer " + suffix)
            self.mail_grid.addWidget(item, index // 4, index % 4)
            self.mail_buttons.append(item)
        for col in range(4):
            self.mail_grid.setColumnStretch(col, 1)
        for row in range(5):
            self.mail_grid.setRowStretch(row, 1 if row < (len(suffixes) + 3) // 4 else 0)

    def type_mail_suffix(self, suffix):
        self.clear_modifiers()
        self.append_text(suffix)

    def characters_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        categories = QHBoxLayout()
        group = QButtonGroup(page)
        self.characters_stack = QStackedWidget()
        for index, caption in enumerate([*CHARACTERS, "Unicode"]):
            item = tool_button(caption, lambda checked=False, i=index: self.characters_stack.setCurrentIndex(i))
            item.setCheckable(True)
            group.addButton(item, index)
            categories.addWidget(item)
        group.button(0).setChecked(True)
        self.characters_stack.currentChanged.connect(lambda index: group.button(index).setChecked(True))
        categories.setSpacing(6)
        layout.addLayout(categories)
        for values in CHARACTERS.values():
            grid_page = QWidget()
            grid = QGridLayout(grid_page)
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setSpacing(2)
            for index, value in enumerate(values):
                item = KeyCap(value, lambda checked=False, char=value: self.append_text(char))
                item.setToolTip(unicodedata.name(value[0], value))
                grid.addWidget(item, index // 12, index % 12)
            for col in range(12):
                grid.setColumnStretch(col, 1)
            for row in range(grid.rowCount()):
                grid.setRowStretch(row, 1)
            self.characters_stack.addWidget(grid_page)
        self.characters_stack.addWidget(self.unicode_page())
        layout.addWidget(self.characters_stack, 1)
        return page

    def unicode_page(self):
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        grid = QGridLayout()
        grid.setSpacing(1)
        for index, value in enumerate("0123456789ABCDEF"):
            grid.addWidget(KeyCap(value, lambda checked=False, char=value: self.enter_hex(char)), index // 4, index % 4)
        layout.addLayout(grid, 1)
        details = QVBoxLayout()
        details.setContentsMargins(12, 0, 0, 0)
        details.setSpacing(2)
        details.addWidget(label("Tous les caractères Unicode", "CardTitle"))
        self.code_label = label("U+20AC", "Subtitle")
        result = QHBoxLayout()
        result.addWidget(self.code_label)
        self.code_preview = label("€")
        self.code_preview.setStyleSheet("font:19pt 'Segoe UI'; color:#f2dfae;")
        result.addWidget(self.code_preview, 1)
        details.addLayout(result, 1)
        controls = QHBoxLayout()
        controls.addWidget(tool_button("Effacer le code", self.clear_hex))
        controls.addWidget(tool_button("⌫", self.erase_hex))
        self.add_unicode = tool_button("Ajouter ce caractère", self.commit_unicode)
        controls.addWidget(self.add_unicode)
        details.addLayout(controls)
        layout.addLayout(details, 2)
        return page

    def enter_hex(self, value):
        if len(self.unicode_code) >= 6:
            return
        self.unicode_code += value
        self.refresh_hex()

    def clear_hex(self):
        self.unicode_code = ""
        self.refresh_hex()

    def erase_hex(self):
        self.unicode_code = self.unicode_code[:-1]
        self.refresh_hex()

    def refresh_hex(self):
        self.code_label.setText("U+" + (self.unicode_code or "…"))
        try:
            char = unicode_character(self.unicode_code)
        except ValueError:
            char = ""
        self.code_preview.setText(char or "—")
        self.add_unicode.setEnabled(bool(char))

    def commit_unicode(self):
        try:
            self.append_text(unicode_character(self.unicode_code))
        except ValueError as exc:
            self.show_error(str(exc))

    def special_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        category_row = QHBoxLayout()
        categories = QButtonGroup(page)
        pages = QStackedWidget()
        sections = {
            "Navigation": SPECIAL_KEYS[1:],
            "F1–F24": [[(f"F{i}", 0x6F + i) for i in range(start, start + 12)] for start in (1, 13)],
            "Pavé numérique": [[("Verr. Num", 0x90), ("/", 0x6F), ("×", 0x6A), ("−", 0x6D)],
                               [("7", 0x67), ("8", 0x68), ("9", 0x69), ("+", 0x6B)],
                               [("4", 0x64), ("5", 0x65), ("6", 0x66)],
                               [("1", 0x61), ("2", 0x62), ("3", 0x63), ("0", 0x60), ("Décimale", 0x6E)]],
            "Média": [[("Muet", 0xAD), ("Volume −", 0xAE), ("Volume +", 0xAF)],
                      [("Précédent", 0xB1), ("Lecture / pause", 0xB3), ("Suivant", 0xB0), ("Arrêter", 0xB2)],
                      [("Menu", 0x5D), ("Verr. défil.", 0x91), ("Pause", 0x13)]],
        }
        for index, (caption, rows) in enumerate(sections.items()):
            category = tool_button(caption, lambda checked=False, i=index: pages.setCurrentIndex(i))
            category.setCheckable(True)
            categories.addButton(category, index)
            category_row.addWidget(category)
            section = QWidget()
            section_layout = QVBoxLayout(section)
            section_layout.setContentsMargins(0, 0, 0, 0)
            section_layout.setSpacing(2)
            for values in rows:
                row = self.new_row(section_layout)
                for caption, key in values:
                    item = KeyCap(caption, lambda checked=False, vk=key: self.send_special(vk))
                    if key == 0x7B:
                        item.setToolTip("F12 met les adaptations en pause.")
                    row.addWidget(item, 1)
            pages.addWidget(section)
        categories.button(0).setChecked(True)
        pages.currentChanged.connect(lambda index: categories.button(index).setChecked(True))
        layout.addLayout(category_row)
        layout.addWidget(pages, 4)
        row = self.new_row(layout)
        self.add_modifiers(row)
        row.addWidget(KeyCap("Copier", lambda: self.send_shortcut([0xA2, 67])), 2)
        row.addWidget(KeyCap("Coller", lambda: self.send_shortcut([0xA2, 86])), 2)
        row.addWidget(KeyCap("Annuler", lambda: self.send_shortcut([0xA2, 90])), 2)
        layout.addWidget(label("Ces touches agissent directement dans votre document.", "KeyboardDestination"))
        return page

    def toggle_caps(self, checked):
        self.caps = checked
        self.refresh_characters()

    def toggle_shift(self, checked):
        self.shift = checked
        self.refresh_characters()

    def toggle_altgr(self, checked):
        self.altgr = checked
        self.refresh_characters()

    def toggle_modifier(self, key, checked):
        self.modifiers.add(key) if checked else self.modifiers.discard(key)
        for item in self.modifier_buttons[key]:
            item.setChecked(checked)
        self.preview.setPlaceholderText("Raccourci : choisissez la prochaine touche." if self.modifiers else "Votre texte… puis Insérer")

    def character_value(self, data):
        base, shifted, alt, _ = data
        if self.altgr and alt:
            return alt
        if base.isalpha():
            return base.upper() if self.caps != self.shift else base.lower()
        return shifted if self.shift else base

    def refresh_characters(self):
        for item, data in self.character_buttons:
            item.setText(self.character_value(data))
            item.setAccessibleName(item.text())
            item.update()

    def consume_shift(self):
        if self.shift:
            self.shift = False
            self.shift_button.setChecked(False)
        self.refresh_characters()

    def clear_modifiers(self):
        for key in list(self.modifiers):
            self.toggle_modifier(key, False)
        self.shift = self.altgr = False
        self.shift_button.setChecked(False)
        self.altgr_button.setChecked(False)
        self.refresh_characters()

    def type_character(self, data):
        if self.modifiers:
            self.send_shortcut([*sorted(self.modifiers), *([0xA0] if self.shift else []), data[3]])
        else:
            self.append_text(self.character_value(data))
            self.consume_shift()

    def compose_or_send(self, text, key):
        if self.modifiers or (self.direct_input and key in (9, 13)):
            self.send_shortcut([*sorted(self.modifiers), *([0xA0] if self.shift else []), key])
        else:
            self.append_text(text)
            self.consume_shift()

    def send_shortcut(self, keys):
        self.key_requested.emit(keys)
        self.clear_modifiers()

    def send_special(self, key):
        if key == 0x7B:
            self.clear_modifiers()
            self.emergency_requested.emit()
        else:
            self.send_shortcut([*sorted(self.modifiers), *([0xA0] if self.shift else []), key])

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.end()
        paint_shell(self, self.handle.geometry().bottom()+2, translucent=True, header_art="keyboard-header")

    def closeEvent(self, event):
        self.hide_keyboard()
        event.ignore()

