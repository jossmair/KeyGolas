from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPainterPath
from PySide6.QtWidgets import QWidget, QPushButton, QHBoxLayout, QVBoxLayout
from .theme import background
from .keys import KEYS, SYMBOLS
from .keyboard_layout import LETTER_ROWS


class DevicePicker(QWidget):
    def __init__(self, dialog):
        super().__init__(dialog)
        self.dialog = dialog
        self.setMinimumSize(660, 202)
        self.setMaximumHeight(224)
        self.setStyleSheet("""
            QWidget#Deck {background:#061f16}
            QPushButton {padding:0; min-height:0; border-radius:4px;
                border:1px solid #416755; background:#12382c; color:#fff9dc; font:500 15px 'Segoe UI'}
            QPushButton:checked {color:#162e1b; background:#ffe398; border-color:#ffdb7b}
            QPushButton:hover:!checked, QPushButton:focus:!checked {background:#357452; color:white; border-color:#ffde86}
            QPushButton#Mouse {background:transparent; border:none}
            QPushButton#Mouse:hover, QPushButton#Mouse:focus, QPushButton#Mouse:checked {
                background:rgba(255,215,112,85); border:1px solid #ffdc79;border-radius:9px}
        """)
        self.deck = QWidget(self)
        self.deck.setObjectName("Deck")
        rows = QVBoxLayout(self.deck)
        rows.setContentsMargins(2, 2, 2, 2)
        rows.setSpacing(3)
        self.keys = {}
        for codes in ([27, *range(112,123), 46],
                      [*map(ord, "1234567890"),189,187,8],
                      [9,*map(ord, LETTER_ROWS[0]),219,186],
                      [20,*map(ord, LETTER_ROWS[1]),192,13],
                      [160,226,*map(ord, LETTER_ROWS[2]),188,190,191,222,161],
                      [162,91,164,32,165,163,37,38,40,39]):
            row = QHBoxLayout()
            row.setSpacing(3)
            rows.addLayout(row)
            for vk in codes:
                caption = {27:"Éch",46:"Sup",8:"⌫",9:"Tab",20:"Verr",13:"↵",160:"Maj",161:"Maj",
                           162:"Ctrl",163:"Ctrl D",164:"Alt",165:"AltGr",91:"Win",
                           37:"←",38:"↑",39:"→",40:"↓"}.get(vk, KEYS[vk].split(" / ")[0])
                if vk in SYMBOLS:
                    caption = f"{SYMBOLS[vk]} {chr(vk)}".replace("&", "&&")
                key = QPushButton(caption)
                key.setAutoDefault(False)
                key.setCheckable(True)
                key.setToolTip(KEYS[vk])
                key.setAccessibleName(KEYS[vk])
                key.setCursor(Qt.PointingHandCursor)
                key.clicked.connect(lambda _, code=vk: self.pick(code))
                row.addWidget(key, 7 if vk == 32 else 3 if vk == 163 else 2)
                self.keys[vk] = key
        self.mouse = {}
        for action, title in [("mouse_click:left","Clic gauche"), ("wheel","Défiler"),
                              ("mouse_click:right","Clic droit"), ("move","Déplacer la souris")]:
            button = QPushButton(self)
            button.setObjectName("Mouse")
            button.setAutoDefault(False)
            button.setCheckable(True)
            button.setToolTip(title)
            button.setAccessibleName(title)
            button.setCursor(Qt.PointingHandCursor)
            button.clicked.connect(lambda _, value=action: self.choose_mouse(value))
            self.mouse[action] = button

    def choose_mouse(self, value):
        self.dialog.pick_target.setChecked(True)
        self.dialog.kind.setCurrentIndex(self.dialog.kind.findData(value))
        self.sync()

    def pick(self, code):
        d = self.dialog
        if d.pick_target.isChecked():
            d.kind.setCurrentIndex(d.kind.findData("key"))
            d.target.setCurrentIndex(d.target.findData(code))
            d.manual_keys()
        else:
            d.source.setCurrentIndex(d.source.findData(code))
        self.sync()

    def sync(self, *_):
        d = self.dialog
        selected = d.target.currentData() if d.pick_target.isChecked() else d.source.currentData()
        for code, button in self.keys.items():
            button.setChecked(code == selected)
        for action, button in self.mouse.items():
            button.setChecked(d.pick_target.isChecked() and action == d.kind.currentData())

    def resizeEvent(self, event):
        w, h = self.width(), self.height()
        self.deck.setGeometry(round(.044*w),round(.159*h),round(.739*w),round(.683*h))
        for button, (x,y,width,height) in zip(self.mouse.values(), [
                (.835,.091,.054,.28),(.889,.145,.022,.17),(.911,.091,.054,.28),(.835,.38,.13,.514)]):
            button.setGeometry(round(w*x),round(h*y),round(w*width),round(h*height))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 14, 14)
        painter.setClipPath(path)
        painter.drawPixmap(self.rect(), background("devices-tree"))

