import argparse
import os
from pathlib import Path
import sys
import subprocess
import logging
import time

from PySide6.QtCore import QCoreApplication, QLibraryInfo, QTimer, QTranslator
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from .config import Settings
from .controller import Controller
from .keyboard_orb import VirtualKeyboardManager
from .theme import app_icon, configure_app
from .tray_menu import TrayMenu, tray_icon
from .ui import MainWindow
from .update_ui import Updates
from .windows import SERVER_NAME, SingleInstance, migrate_startup_name


def main(argv=None):
    parser = argparse.ArgumentParser(description="KeyGolas · clavier adapté pour Windows")
    parser.add_argument("--config-dir", type=Path)
    parser.add_argument("--minimized", action="store_true")
    parser.add_argument("--no-hooks", action="store_true", help="Aperçu sans interception du clavier")
    parser.add_argument("--smoke-test", action="store_true", help="Vérification de lancement, puis fermeture sans adaptations")
    args = parser.parse_args(argv)
    guard = SingleInstance()
    try:
        if not guard.acquire():
            application = QCoreApplication([sys.argv[0]])
            if not args.smoke_test and not args.minimized:
                # The first process may still be creating its window/server.
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline:
                    socket = QLocalSocket()
                    socket.connectToServer(SERVER_NAME)
                    if socket.waitForConnected(150):
                        socket.write(b"show")
                        socket.waitForBytesWritten(500)
                        socket.disconnectFromServer()
                        break
                    time.sleep(.05)
            return 0
        result = run_application(args)
    finally:
        guard.close()
    if hasattr(args, "update_command"):
        env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
        try:
            subprocess.Popen(args.update_command, cwd=Path(args.update_command[0]).parent, env=env)
        except OSError:
            logging.exception("Impossible de lancer la mise à jour %s", args.update_command[0])
            os.startfile(str(Path(args.update_command[0]).parent))
            return 1
    return result


def run_application(args):
    application = QApplication([sys.argv[0]])
    application.setApplicationName("KeyGolas")
    application.setOrganizationName("KeyGolas")
    configure_app(application)
    application.setWindowIcon(app_icon())
    application.setQuitOnLastWindowClosed(False)
    translator = QTranslator(application)
    translator.load("qtbase_fr", QLibraryInfo.path(QLibraryInfo.TranslationsPath))
    application.installTranslator(translator)
    folder = (args.config_dir or Path(os.environ.get("APPDATA", str(Path.home()))) / "Fortinatus").resolve()
    config_path = folder / "settings.json"

    # The Windows mutex above protects every version and config directory.
    QLocalServer.removeServer(SERVER_NAME)
    server = QLocalServer(application)
    if not server.listen(SERVER_NAME):
        QMessageBox.critical(None, "KeyGolas", "Impossible d’ouvrir le service local de l’application.")
        return 1
    try:
        settings = Settings.load(config_path)
        # Pausing applies to this session. Every ordinary launch resumes the
        # saved adaptations, including files written by older paused versions.
        settings.start_active = not args.smoke_test
        controller = Controller(settings, config_path, args.no_hooks)
    except Exception as exc:
        QMessageBox.critical(None, "KeyGolas · lancement impossible", str(exc))
        server.close()
        return 1
    window = MainWindow(controller, folder if args.config_dir else None)
    if not args.config_dir and not args.smoke_test:
        migrate_startup_name()
    keyboard = VirtualKeyboardManager(controller, enabled=not args.smoke_test)

    def show_window():
        window.showNormal()
        window.raise_()
        window.activateWindow()

    def accept_connection():
        connection = server.nextPendingConnection()
        if connection:
            connection.disconnectFromServer()
            connection.deleteLater()
            show_window()

    server.newConnection.connect(accept_connection)
    tray = QSystemTrayIcon(app_icon(), application)
    tray.setToolTip("KeyGolas")
    menu = TrayMenu()
    menu.add_command("Ouvrir KeyGolas", "open", show_window)
    open_keyboard = menu.add_command("Ouvrir le clavier virtuel", "keyboard", keyboard.toggle)
    window.keyboard_requested.connect(keyboard.toggle)
    toggle = menu.add_command("Mettre en pause" if controller.active else "Activer",
                              "pause" if controller.active else "play", controller.toggle)
    menu.addSeparator()

    def shutdown():
        window.allow_close = True
        keyboard.stop()
        controller.stop()
        tray.hide()
        server.close()
        window.close()
        application.quit()

    def restart_for_update(executable, installed):
        args.update_command = [str(executable)]
        if installed:
            args.update_command.extend([f"/DIR={Path(sys.executable).parent}", "/NORESTART"])
        elif args.config_dir:
            args.update_command.extend(["--config-dir", str(args.config_dir.resolve())])
        shutdown()

    window.updates = Updates(window, restart_for_update)
    menu.add_command("Vérifier les mises à jour…", "reset", lambda: window.updates.check())
    if not args.smoke_test and not args.no_hooks:
        QTimer.singleShot(10000, window.updates.automatic)
    window.quit_requested.connect(shutdown)
    menu.add_command("Quitter KeyGolas", "quit", shutdown)
    tray.setContextMenu(menu)
    keyboard.orb.customContextMenuRequested.connect(lambda point: menu.popup(keyboard.orb.mapToGlobal(point)))
    tray.activated.connect(lambda reason: show_window() if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) else None)

    def update_tray(active):
        toggle.setText("Mettre en pause" if active else "Activer")
        toggle.setIcon(tray_icon("pause" if active else "play"))
        tray.setToolTip("KeyGolas · " + ("Actif" if active else "En pause"))

    controller.state.connect(update_tray)
    window.tray_available = QSystemTrayIcon.isSystemTrayAvailable()
    def update_keyboard_access():
        open_keyboard.setEnabled(controller.settings.virtual_keyboard)
        tray.setVisible(window.tray_available and not args.smoke_test
                        and (controller.settings.hide_keyboard_orb or not controller.settings.virtual_keyboard))

    controller.changed.connect(update_keyboard_access)
    update_keyboard_access()
    if not args.smoke_test and (not (args.minimized or settings.start_minimized) or not window.tray_available):
        window.show()
    if args.smoke_test:
        QTimer.singleShot(900, shutdown)
    application.aboutToQuit.connect(controller.stop)
    application.aboutToQuit.connect(keyboard.stop)
    result = application.exec()
    controller.stop()
    return result

