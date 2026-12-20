"""KeyGolas window frames and controls."""
import math
from functools import lru_cache
from pathlib import Path
import os
import sys
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QFontDatabase, QIcon, QLinearGradient, QPainter, QPainterPath, QPalette, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QWidget

STYLE = """
QWidget {font:normal 18px "Calibri"; color:#f9f4e4; background:transparent}
QDialog, QMenu, QToolTip, QAbstractItemView {background:#102b24; color:#f9f4e4}
BackdropDialog, QMainWindow {background:transparent}
QFrame#Card,QFrame#QuickOption,QScrollArea {border:1px solid rgba(224,195,131,75); border-radius:10px; background:rgba(6,26,22,233)}
QScrollArea {background:rgba(3,21,17,68)}
QFrame#MappingRow {background:rgba(4,24,20,238);border-radius:8px}
QLabel#MappingArrow,QLabel#Muted {color:#ebc983}
QLabel#Key {color:#ffe0a0}
QFrame#MappingRow QLabel#Key {color:#ffe6ad; background:#1b4236; border:1px solid #857950;
    border-bottom:2px solid #ae955b; border-radius:7px; padding:3px 12px}
QLabel#MappingArrow {color:#e1c485;font:20pt "Segoe UI"}
QPushButton#Caption {margin:2px}
QLabel#CardTitle {font:600 19pt "Palatino Linotype";color:#ffe1a3}
QLabel#DialogTitle {color:#ffe3a2;font:600 18pt "Palatino Linotype"}
QLabel#Key,QLabel#ActionText,QLabel#MappingArrow {font:bold 16pt "Calibri"}
QPushButton,QComboBox,QLineEdit,QSpinBox,QPlainTextEdit,QTextEdit {
 background:#12332b;
 border:1px solid #526455;border-radius:7px;padding:5px 13px;min-height:24px}
QPlainTextEdit,QLineEdit {background:#071d19}
QPushButton:hover,QComboBox:hover,QPushButton:focus {border-color:#e4bb73;background:#23513f}
QPushButton:pressed,QPushButton:checked,QMenu::item:selected,QAbstractItemView::item:selected {background:#25684e;color:white}
QPushButton#Primary,QPushButton#AddMapping,QPushButton#KeyboardInsert {color:white;border-color:#b89b61;background:#126047}
QPushButton#Primary:hover,QPushButton#AddMapping:hover,QPushButton#KeyboardInsert:hover {background:#20795b}
QPushButton#Caption,QPushButton#DialogClose {background:transparent;border:none;color:white;padding:0;font:15pt "Segoe UI"}
QPushButton#Caption:hover,QPushButton#DialogClose:hover {background:#2f5b41}
QComboBox {combobox-popup:0; selection-background-color:#175637;selection-color:white}
QAbstractItemView, QComboBox QAbstractItemView {background:#102b24;color:#f9f4e4;selection-color:white;selection-background-color:#175637;border:1px solid #657662;outline:none}
QAbstractItemView::item {padding:4px 7px}
QAbstractItemView::item:hover, QAbstractItemView::item:selected {color:white;background:#175637}
QComboBox::drop-down {border:none;width:24px}
QComboBox::down-arrow {image:none;width:0;height:0}
QPushButton#CancelMapping {background:transparent; color:#e4e6d9;border:none;padding:6px 21px}
QPushButton#CancelMapping:hover,QPushButton#CancelMapping:focus {background:#234e40;color:white}
QPushButton#Advanced {background:rgba(7,31,26,195);border:1px solid #827549;color:#ffdfa4}
QPushButton#Advanced:checked,QPushButton#Advanced:hover,QPushButton#Advanced:focus {background:#246048;border-color:#e2c482}
QComboBox#ActionChoice {background:#0b241e; border-color:#847850; font-weight:600}
QComboBox#ActionChoice:hover,QComboBox#ActionChoice:focus {border-color:#ffda8b}
QPushButton#Delete {padding:0}
QPushButton#Danger {color:#ffaf92}
QPushButton:disabled {color:#9daba2}
QMenu::item {padding:8px 18px}
QScrollBar:vertical {width:9px}
QScrollBar::handle:vertical {background:#58754b;border-radius:4px;min-height:22px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
"""


def configure_app(application):
    # The offscreen Qt platform (used for QA) cannot enumerate Windows fonts.
    if "Segoe UI" not in QFontDatabase.families():
        fonts = Path(os.environ.get("SystemRoot", "C:/Windows")) / "Fonts"
        for filename in ("calibri.ttf", "calibrib.ttf", "georgia.ttf", "georgiab.ttf", "pala.ttf", "palab.ttf", "segoeui.ttf", "segoeuib.ttf", "seguisb.ttf", "seguisym.ttf"):
            QFontDatabase.addApplicationFont(str(fonts / filename))
    application.setStyle("Fusion")
    palette = QPalette()
    for role, color in [(QPalette.Window, "#0b211c"), (QPalette.WindowText, "#f9f4e4"),
                        (QPalette.Base, "#0b211c"), (QPalette.AlternateBase, "#0b211c"),
                        (QPalette.Text, "#f9f4e4"), (QPalette.Button, "#0b211c"),
                        (QPalette.ButtonText, "#f9f4e4"), (QPalette.Highlight, "#285b54"),
                        (QPalette.HighlightedText, "#ffffff"), (QPalette.PlaceholderText, "#89aaa9")]:
        palette.setColor(role, QColor(color))
    application.setPalette(palette)
    application.setStyleSheet(STYLE)


def label(text, name=None):
    item = QLabel(text)
    item.setWordWrap(True)
    item.setTextFormat(Qt.PlainText)
    if name:
        item.setObjectName(name)
    return item


def card():
    result = QFrame()
    result.setObjectName("Card")
    return result


def asset_path(name):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return root / "assets" / name


def icon_pixmap(size=256):
    return QPixmap(str(asset_path("backgrounds/orb.png"))).scaled(
        size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)


def app_icon():
    return QIcon(str(asset_path("backgrounds/orb.png")))


@lru_cache(maxsize=12)
def utility_icon(name):
    if name == "open":
        return app_icon()
    names = ("options", "keyboard", "pause", "play", "quit", "reset", "edit", "mouse", "save")
    row, col = divmod(names.index(name), 3)
    sheet = background("glyphs")
    side = sheet.width() // 3
    return QIcon(sheet.copy(col * side, row * side, side, side).scaled(
        96, 96, Qt.KeepAspectRatio, Qt.SmoothTransformation))


def trash_icon():
    icon = QIcon()
    for mode, color in ((QIcon.Normal, "#f2ce86"), (QIcon.Active, "#f9f4e4"), (QIcon.Disabled, "#58716e")):
        pixmap = QPixmap(40, 40)
        pixmap.setDevicePixelRatio(2)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(color), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawLine(3, 5, 17, 5)
        painter.drawRoundedRect(QRectF(7, 2, 6, 3), 1, 1)
        painter.drawLine(5, 5, 6, 17)
        painter.drawLine(6, 17, 14, 17)
        painter.drawLine(14, 17, 15, 5)
        painter.drawLine(8, 8, 8, 14)
        painter.drawLine(12, 8, 12, 14)
        painter.end()
        icon.addPixmap(pixmap, mode)
    return icon


@lru_cache(maxsize=8)
def background(name):
    return QPixmap(str(asset_path("backgrounds/" + name + ".png")))


def paint_shell(widget, top, banner=False, translucent=False, header_art=None):
    p = QPainter(widget)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    rect = QRectF(widget.rect()).adjusted(2, 2, -2, -2)
    path = QPainterPath()
    path.addRoundedRect(rect, 16, 16)
    p.setClipPath(path)
    art = background("sanctuary")
    scale = max(rect.width()/art.width(), rect.height()/art.height())
    crop = QRectF(0, 0, rect.width()/scale, rect.height()/scale)
    crop.moveCenter(QRectF(art.rect()).center())
    if translucent:
        p.setOpacity(.64)
    p.drawPixmap(rect, art, crop)
    shade = QLinearGradient(0, 0, 0, rect.height())
    for at, alpha in ((0, 145), (.24, 184), (.58, 70), (.76, 185), (1, 243)):
        shade.setColorAt(at, QColor(2, 20, 17, alpha if banner else 222))
    p.fillPath(path, shade)
    p.setOpacity(1)
    if banner:
        chrome = QLinearGradient(rect.right()-216, 0, rect.right(), 0)
        chrome.setColorAt(0, QColor(2, 20, 15, 0))
        chrome.setColorAt(.55, QColor(2, 20, 15, 182))
        p.fillRect(QRectF(0, 0, rect.width(), top), chrome)
        p.drawPixmap(24, 17, 56, 56, icon_pixmap(112))
        p.setFont(QFont("Palatino Linotype", 26))
        p.setPen(QColor("#ffe3a2"))
        p.drawText(QRectF(94, 8, 355, 70), Qt.AlignVCenter, "KeyGolas")
    elif header_art:
        header = QRectF(rect.left(), rect.top(), rect.width(), top)
        strip = background(header_art)
        p.drawPixmap(header, strip, QRectF(strip.rect()))
        p.fillRect(header, QColor(2, 24, 17, 145))
    rule = QLinearGradient(0, 0, rect.width(), 0)
    for at, alpha in ((0,0), (.17,190), (.52,45), (.84,160), (1,0)):
        rule.setColorAt(at, QColor(245, 204, 124, int(alpha*.75)))
    p.fillRect(QRectF(0, top, rect.width(), 1), rule)
    if banner:
        p.save()
        p.translate(rect.center().x(), top)
        p.rotate(45)
        p.setPen(QPen(QColor("#e9c780"), 1))
        p.setBrush(QColor("#103328"))
        p.drawRect(QRectF(-4, -4, 8, 8))
        p.fillRect(QRectF(-1.5, -1.5, 3, 3), QColor("#f1d398"))
        p.restore()
    p.setBrush(Qt.NoBrush)
    p.setClipping(False)
    p.setPen(QPen(QColor("#958050"), .7))
    p.drawPath(path)
    p.end()


class GoldButton(QPushButton):
    """Keep the engraved ends proportional when the label changes."""
    def __init__(self, caption, callback, symbol=None):
        super().__init__(caption)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(42)
        self.symbol = symbol
        self.lettering = QFont("Georgia", 12, QFont.Bold)
        self.setMinimumWidth(max(194, QFontMetrics(self.lettering).horizontalAdvance(caption)+68))
        self.clicked.connect(callback)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        img = background("gold")
        w, h = self.width(), self.height()
        if self.isDown():
            p.translate(0, 1)
        if self.underMouse() or self.hasFocus():
            p.setOpacity(.84)
        p.setRenderHint(QPainter.Antialiasing)
        face = QRectF(1, 2, w-2, h-4)
        outline = QPainterPath()
        outline.addRoundedRect(face, 8, 8)
        p.save()
        p.setClipPath(outline)
        p.drawPixmap(face, img, QRectF(270, 199, 1632, 314))
        p.restore()
        p.setPen(QPen(QColor("#f8dea0"), .75))
        p.drawPath(outline)
        p.setOpacity(1)
        p.setPen(QColor("#102c20"))
        p.setFont(self.lettering)
        area = QRectF(self.rect())
        if self.symbol == "add":
            area.adjust(25, 0, 0, 0)
            x = area.center().x() - p.fontMetrics().horizontalAdvance(self.text()) / 2 - 16
            p.save()
            p.translate(x, h/2)
            p.setRenderHint(QPainter.Antialiasing)
            p.setBrush(QColor("#124331"))
            p.setPen(QPen(QColor("#877039"), 1))
            p.drawEllipse(QPointF(0,0), 10, 10)
            p.setPen(QPen(QColor("#ffe6a3"), 2, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(-5, 0, 5, 0)
            p.drawLine(0, -5, 0, 5)
            p.restore()
        p.drawText(area, Qt.AlignCenter, self.text())
        if self.hasFocus():
            p.setPen(QPen(QColor("#245432"), 1, Qt.DotLine))
            p.drawRect(self.rect().adjusted(27, 6, -27, -6))


class BackdropDialog(QDialog):
    Accepted = QDialog.DialogCode.Accepted
    Rejected = QDialog.DialogCode.Rejected

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowIcon(app_icon())

    def header(self, title):
        self.setWindowTitle(title)
        chrome = Chrome()
        row = QHBoxLayout(chrome)
        row.setContentsMargins(0, 0, 0, 8)
        row.addWidget(label(("⚙  " if title == "Options" else "") + title, "DialogTitle"))
        row.addStretch()
        close = QPushButton("×")
        close.setObjectName("DialogClose")
        close.setFixedSize(38, 38)
        close.setAccessibleName("Fermer")
        close.setToolTip("Fermer · Échap")
        close.setAutoDefault(False)
        close.clicked.connect(self.reject)
        row.addWidget(close)
        return chrome

    def paintEvent(self, event):
        paint_shell(self, chrome.geometry().bottom()+3 if (chrome := self.findChild(Chrome)) else 50, header_art="keyboard-header")


class Chrome(QWidget):
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.window().windowHandle():
            self.window().windowHandle().startSystemMove()

    def mouseDoubleClickEvent(self, event):
        window = self.window()
        window.showNormal() if window.isMaximized() else window.showMaximized()


class Shell(QWidget):
    def paintEvent(self, event):
        paint_shell(self, 92, True)


