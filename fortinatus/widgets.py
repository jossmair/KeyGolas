"""Turquoise switches retaining native checkbox keyboard/accessibility behavior."""
from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QCheckBox, QComboBox, QPushButton, QSizePolicy


class ChoiceBox(QComboBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor("#efcf83"), 1.65, Qt.SolidLine, Qt.RoundCap))
        x, y = self.width() - 15, self.height() // 2
        painter.drawLine(x - 4, y - 2, x, y + 2)
        painter.drawLine(x, y + 2, x + 4, y - 2)


class PauseButton(QPushButton):
    """A readable action and its shortcut in a single compact control."""
    def __init__(self, callback):
        super().__init__()
        self.setIconSize(QSize(24, 24))
        self.clicked.connect(callback)
        self.set_active(True)

    def set_active(self, active):
        from .theme import utility_icon
        self.active = active
        self.setIcon(utility_icon("pause" if active else "play"))
        self.setText("Pause   ·   F12" if active else "Reprendre")
        self.setToolTip("Suspendre les modifications (F12)" if active else "Réactiver les modifications")


class Switch(QCheckBox):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFixedHeight(32)
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self._position = 0.
        self._keyboard_focus = False
        self.animation = QPropertyAnimation(self, b"position", self)
        self.animation.setDuration(150)
        self.animation.setEasingCurve(QEasingCurve.InOutCubic)
        self.toggled.connect(self.animate)

    def sizeHint(self):
        width = 48 + (10 + self.fontMetrics().horizontalAdvance(self.text()) if self.text() else 0)
        return QSize(width + 1, 32)

    def minimumSizeHint(self):
        return self.sizeHint()

    def get_position(self):
        return self._position

    def set_position(self, value):
        self._position = value
        self.update()

    position = Property(float, get_position, set_position)

    def animate(self, checked):
        self.animation.stop()
        self.animation.setStartValue(self._position)
        self.animation.setEndValue(1. if checked else 0.)
        self.animation.start()

    def setChecked(self, checked):
        super().setChecked(checked)
        if self.signalsBlocked() or not self.isVisible():
            self.animation.stop()
            self.set_position(float(checked))

    def showEvent(self, event):
        self.animation.stop()
        self.set_position(float(self.isChecked()))
        super().showEvent(event)

    def hitButton(self, point):
        return self.rect().contains(point)

    def focusInEvent(self, event):
        self._keyboard_focus = event.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason, Qt.ShortcutFocusReason)
        super().focusInEvent(event)

    def keyPressEvent(self, event):
        self._keyboard_focus = True
        self.update()
        super().keyPressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(.4)
        value = self._position
        painter.setBrush(QColor("#128256" if self.isChecked() else "#172320"))
        painter.setPen(QPen(QColor("#7ce2ab" if self.isChecked() else "#88918c"), 1))
        painter.drawRoundedRect(QRectF(2, 5, 44, 22), 11, 11)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#fff0c8" if self.isChecked() else "#9cb4ab"))
        painter.drawEllipse(QRectF(5 + 22 * value, 8, 16, 16))
        if self.text():
            painter.setPen(QColor("white" if self.objectName()=="Active" else "#faf5e8"))
            painter.setFont(self.font())
            painter.drawText(QRectF(58, 0, self.width() - 58, self.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text())
        if self.hasFocus() and self._keyboard_focus:
            painter.setPen(QPen(QColor("#a4f4e4"), 1, Qt.DotLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(QRectF(.5, 2.5, 47, 27), 13, 13)
