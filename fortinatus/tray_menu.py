"""KeyGolas tray commands."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QMenu
from .theme import background, utility_icon as tray_icon


class TrayMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TrayMenu")
        self.setWindowFlag(Qt.FramelessWindowHint, True)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumWidth(250)
        self.setStyleSheet("""
            QMenu#TrayMenu {
                background: transparent; border: none; padding: 8px;
                color: #e7f5f1; font: 10pt 'Segoe UI';
            }
            QMenu#TrayMenu::item {
                padding: 11px 16px 11px 12px; margin: 2px 0;
                border: none; border-radius: 7px;
                background: transparent; color: #e7f5f1;
            }
            QMenu#TrayMenu::item:selected { background: rgba(23,99,73,225); color: #d8fff1; }
            QMenu#TrayMenu::item:disabled { color: #78918b; }
            QMenu#TrayMenu::separator {
                height: 1px; background: #2d4845; margin: 6px 12px;
            }
            QMenu#TrayMenu::icon { padding-left: 10px; }
        """)

    def add_command(self, text, icon_name, callback):
        action = self.addAction(tray_icon(icon_name), text)
        action.setIconVisibleInMenu(True)
        action.triggered.connect(callback)
        return action

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), 12, 12)
        painter.setClipPath(path)
        art = background("sanctuary").scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        painter.drawPixmap(self.width()-art.width(), 0, art)
        veil = QLinearGradient(0, 0, self.width(), 0)
        veil.setColorAt(0, QColor(3, 24, 19, 242))
        veil.setColorAt(.74, QColor(3, 24, 19, 205))
        veil.setColorAt(1, QColor(3, 24, 19, 83))
        painter.fillPath(path, veil)
        painter.setClipping(False)
        painter.setPen(QPen(QColor("#ad925e"), 1))
        painter.drawPath(path)
        painter.end()
        super().paintEvent(event)
