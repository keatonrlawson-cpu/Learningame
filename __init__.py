from aqt import mw, gui_hooks
from aqt.qt import QAction
from aqt.utils import showWarning


def open_launcher():
    if mw.col is None:
        showWarning("Please open a profile before launching Learningame.")
        return
    from .launcher import LauncherDialog
    dlg = LauncherDialog(mw)
    dlg.exec()


def setup_menu():
    action = QAction("Learningame", mw)
    action.triggered.connect(open_launcher)
    mw.form.menuTools.addAction(action)


gui_hooks.main_window_did_init.append(setup_menu)
