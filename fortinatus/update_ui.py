"""Non-blocking update checks and user-confirmed installation."""
from pathlib import Path
from queue import Empty, Queue
import sys
from threading import Event, Thread
from time import time

from PySide6.QtCore import QObject, QSettings, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QMessageBox, QProgressDialog

from . import __version__, update_release
from .msix_startup import is_packaged


class Updates(QObject):
    def __init__(self, window, restart):
        super().__init__(window)
        self.window = window
        self.restart = restart
        self.settings = QSettings()
        self.current_dir = Path(sys.executable).resolve().parent
        self.installed = any(self.current_dir.glob("unins*.exe"))
        self.events = Queue()
        self.cancelled = Event()
        self.timer = QTimer(self, interval=100)
        self.timer.timeout.connect(self.poll)
        self.busy = False
        self.dialog = None
        self.release = None
        self.manual = False

    def automatic(self):
        if (getattr(sys, "frozen", False) and not is_packaged()
                and self.settings.value("updates/automatic", True, type=bool)
                and time() - self.settings.value("updates/lastCheck", 0, type=int) >= 86400):
            self.check(manual=False)

    def check(self, manual=True):
        if is_packaged():
            QDesktopServices.openUrl(QUrl("ms-windows-store://downloadsandupdates"))
            return
        if self.busy:
            if manual and self.dialog is None:
                self.manual = True
                self.show_progress("Recherche d’une nouvelle version…")
            return
        self.manual = manual
        self.release = None
        if manual:
            self.show_progress("Recherche d’une nouvelle version…")
        self.start(lambda: update_release.check(self.installed))

    def show_progress(self, text):
        self.dialog = QProgressDialog(text, "Annuler", 0, 0, self.window)
        self.dialog.setWindowTitle("Mises à jour de KeyGolas")
        self.dialog.setAutoReset(False)
        self.dialog.setAutoClose(False)
        self.dialog.setMinimumDuration(0)
        self.dialog.canceled.connect(self.cancelled.set)
        self.dialog.show()

    def start(self, job):
        self.busy = True
        self.cancelled.clear()

        def run():
            try:
                result = job()
            except Exception as error:
                self.events.put(("error", error))
            else:
                self.events.put(("result", result))

        Thread(target=run, daemon=True).start()
        self.timer.start()

    def poll(self):
        while True:
            try:
                kind, value = self.events.get_nowait()
            except Empty:
                return
            if kind == "progress":
                if self.dialog is not None:
                    self.dialog.setRange(0, 100)
                    self.dialog.setValue(value)
                    if value == 100:
                        self.dialog.setLabelText("Vérification et préparation…")
                continue
            self.timer.stop()
            self.busy = False
            if self.dialog is not None:
                self.dialog.hide()
                self.dialog.deleteLater()
                self.dialog = None
            if self.cancelled.is_set():
                return
            if kind == "error":
                if self.manual or self.release is not None:
                    QMessageBox.warning(self.window, "Mise à jour indisponible", str(value))
                return
            if self.release is not None:
                self.offer_restart(value)
            else:
                self.settings.setValue("updates/lastCheck", int(time()))
                if value is not None:
                    self.offer_download(value)
                elif self.manual:
                    QMessageBox.information(self.window, "KeyGolas", f"La version {__version__} est à jour.")
            return

    def offer_download(self, release):
        if not getattr(sys, "frozen", False):
            QDesktopServices.openUrl(QUrl(update_release.RELEASES + "/tag/v" + release.version))
            return
        prompt = QMessageBox(self.window)
        prompt.setWindowTitle("Nouvelle version de KeyGolas")
        prompt.setText(f"KeyGolas {release.version} est disponible.")
        prompt.setInformativeText(
            f"Version actuelle {__version__} · Téléchargement de {release.size / 1024**2:.0f} Mo"
        )
        download = prompt.addButton("Télécharger", QMessageBox.AcceptRole)
        notes = prompt.addButton("Voir les nouveautés", QMessageBox.ActionRole)
        prompt.addButton("Plus tard", QMessageBox.RejectRole)
        prompt.exec()
        if prompt.clickedButton() is notes:
            QDesktopServices.openUrl(QUrl(update_release.RELEASES + "/tag/v" + release.version))
        elif prompt.clickedButton() is download:
            self.release = release
            self.show_progress("Téléchargement de KeyGolas…")
            self.start(lambda: update_release.prepare(
                release, self.installed, self.current_dir,
                lambda percent: self.events.put(("progress", percent)), self.cancelled
            ))

    def offer_restart(self, executable):
        if self.installed:
            message = "KeyGolas va se fermer pour lancer l’installateur Windows."
        else:
            message = f"La nouvelle version est prête dans {executable.parent}."
        message += "\nInsérez le texte éventuellement préparé dans le clavier virtuel avant de continuer."
        prompt = QMessageBox(self.window)
        prompt.setWindowTitle("Mise à jour vérifiée")
        prompt.setText(message)
        proceed = prompt.addButton("Installer" if self.installed else "Ouvrir la nouvelle version", QMessageBox.AcceptRole)
        folder = prompt.addButton("Ouvrir le dossier", QMessageBox.ActionRole)
        prompt.addButton("Plus tard", QMessageBox.RejectRole)
        prompt.exec()
        if prompt.clickedButton() is proceed:
            self.restart(executable, self.installed)
        elif prompt.clickedButton() is folder:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(executable.parent)))

