"""KeyGolas window frames and controls."""
import math
from functools import lru_cache
from pathlib import Path
import os
import sys
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QIcon, QLinearGradient, QPainter, QPainterPath, QPalette, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QWidget

STYLE = """
QWidget {font:600 11pt "Segoe UI"; color:#102419; background:transparent}
QDialog, QMenu, QToolTip, QAbstractItemView {background:#faf5e8; color:#102419}
BackdropDialog, QMainWindow {background:transparent}
QFrame#Card,QFrame#QuickOption,QScrollArea {border:1px solid #b7ad94; border-bottom:2px solid #b7ad94; border-radius:14px; background:rgba(255,255,255,36)}
QFrame#MappingRow {border-bottom:1px solid #c8bda6}
QLabel#CardTitle {font:600 15pt "Segoe UI";color:#052f16}
QLabel#DialogTitle {color:white;font:600 16pt "Segoe UI"}
QLabel#Key,QLabel#ActionText,QLabel#MappingArrow {font:600 14pt "Segoe UI"}
QPushButton,QComboBox,QLineEdit,QSpinBox,QPlainTextEdit,QTextEdit {
 background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #fffefb,stop:1 #eee5c9);
 border:1px solid #a3997c;border-bottom:2px solid #867c62;border-radius:10px;padding:5px 13px;min-height:24px}
QPlainTextEdit,QLineEdit {background:white}
QPushButton:hover,QComboBox:hover,QPushButton:focus {border-color:#966706;background:#ffefbd}
QPushButton:pressed,QPushButton:checked,QMenu::item:selected,QAbstractItemView::item:selected {background:#216331;color:white}
QPushButton#Primary,QPushButton#AddMapping,QPushButton#KeyboardInsert {color:white;border-color:#bc922f;background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #216322,stop:1 #042911)}
QPushButton#Primary:hover,QPushButton#AddMapping:hover,QPushButton#KeyboardInsert:hover {background:#267a31}
QPushButton#Caption,QPushButton#DialogClose {background:transparent;border:none;color:white;padding:0;font:15pt "Segoe UI"}
QPushButton#Caption:hover,QPushButton#DialogClose:hover {background:#906c24}
QComboBox {combobox-popup:0; selection-background-color:#175637;selection-color:white}
QAbstractItemView, QComboBox QAbstractItemView {background:#fffaf0;color:#102419;selection-color:white;selection-background-color:#175637;border:1px solid #af9561;outline:none}
QAbstractItemView::item {padding:4px 7px}
QAbstractItemView::item:hover, QAbstractItemView::item:selected {color:white;background:#175637}
QComboBox::drop-down {border:none;width:24px}
QPushButton#Delete {padding:0}
QPushButton#Danger {color:#952713}
QPushButton:disabled {color:#827d70}
QMenu::item {padding:8px 18px}
QScrollBar:vertical {width:9px}
QScrollBar::handle:vertical {background:#58754b;border-radius:4px;min-height:22px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
"""


def configure_app(application):
    # The offscreen Qt platform (used for QA) cannot enumerate Windows fonts.
    if "Segoe UI" not in QFontDatabase.families():
        fonts = Path(os.environ.get("SystemRoot", "C:/Windows")) / "Fonts"
        for filename in ("segoeui.ttf", "segoeuib.ttf", "seguisb.ttf", "seguisym.ttf"):
            QFontDatabase.addApplicationFont(str(fonts / filename))
    application.setStyle("Fusion")
    palette = QPalette()
    for role, color in [(QPalette.Window, "#faf6ec"), (QPalette.WindowText, "#102419"),
                        (QPalette.Base, "#faf6ec"), (QPalette.AlternateBase, "#faf6ec"),
                        (QPalette.Text, "#102419"), (QPalette.Button, "#faf6ec"),
                        (QPalette.ButtonText, "#102419"), (QPalette.Highlight, "#285b54"),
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


@lru_cache(maxsize=2)
def utility_icon(name):
    pixmap = QPixmap(40, 40)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(QColor("#102419"), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    if name == "options":
        for y, knob in [(5, 7), (10, 13), (15, 8)]:
            painter.drawLine(3, y, knob - 2, y)
            painter.drawLine(knob + 2, y, 17, y)
            painter.drawEllipse(QPointF(knob, y), 2, 2)
    else:
        painter.drawArc(QRectF(4, 4, 12, 12), 25 * 16, 285 * 16)
        painter.drawLine(16, 3, 16, 7)
        painter.drawLine(12, 7, 16, 7)
    painter.end()
    return QIcon(pixmap)


@lru_cache(maxsize=1)
def trash_icon():
    icon = QIcon()
    for mode, color in ((QIcon.Normal, "#102419"), (QIcon.Active, "#102419"), (QIcon.Disabled, "#58716e")):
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
    path.addRoundedRect(rect, 22, 22)
    p.setClipPath(path)
    p.fillPath(path, QColor("#052b15"))
    if banner:
        art = background("banner")
        header = QRectF(rect.left(), rect.top(), rect.width(), top)
        source_width = min(art.width(), art.height() * header.width() / header.height())
        artwork_height = header.width() * art.height() / source_width
        target = QRectF(header.left(), header.top(), header.width(), artwork_height)
        p.save()
        p.setClipRect(header, Qt.IntersectClip)
        p.drawPixmap(target, art, QRectF(0, 0, source_width, art.height()))
        p.restore()
        shade = QLinearGradient(header.right() - 172, 0, header.right(), 0)
        shade.setColorAt(0, QColor(5, 43, 21, 0))
        shade.setColorAt(.55, QColor(4, 25, 13, 165))
        shade.setColorAt(1, QColor(4, 25, 13, 220))
        p.fillRect(header, shade)
    if header_art:
        art = background(header_art)
        header = QRectF(rect.left(), rect.top(), rect.width(), top)
        p.drawPixmap(header, art, QRectF(art.rect()))
        p.fillRect(header, QColor(4, 33, 22, 32))
    body = rect.adjusted(0, top-2, 0, 0)
    paper = QLinearGradient(0, top, 0, widget.height())
    paper.setColorAt(0, QColor("#fffcf4"))
    paper.setColorAt(.5, QColor("#f4eddf"))
    paper.setColorAt(1, QColor("#fbf6e8"))
    if translucent:
        p.setCompositionMode(QPainter.CompositionMode_Source)
        p.setOpacity(.80)
    p.setBrush(paper)
    p.setPen(QPen(QColor("#c39229"), 2))
    p.drawRoundedRect(body, 21, 21)
    p.setOpacity(1)
    p.setCompositionMode(QPainter.CompositionMode_SourceOver)
    for x, scale in [(6, 1), (widget.width()-6, -1)]:
        p.save()
        p.translate(x, widget.height()-6)
        p.scale(scale, 1)
        p.drawPixmap(0,-32,32,32,background("leaf"))
        p.restore()
    p.setClipping(False)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor("#805109"), 4))
    p.drawPath(path)
    p.setPen(QPen(QColor("#ffe071"), 2))
    p.drawPath(path)
    p.end()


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
        paint_shell(self, chrome.geometry().bottom()+3 if (chrome := self.findChild(Chrome)) else 50)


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


