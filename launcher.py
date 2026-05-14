import random
from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QRadioButton, QButtonGroup, QPushButton, QGroupBox,
    QWidget, Qt,
)
from aqt.utils import showWarning, showInfo
from .content import load_deck_cards, load_custom_content, QAPair


class GameWindow(QDialog):
    def __init__(self, game_widget, parent):
        super().__init__(parent)
        self.setWindowTitle("Learningame")
        self.setMinimumSize(640, 480)
        self.game_widget = game_widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(game_widget)
        game_widget.game_over.connect(self._on_game_over)

    def _on_game_over(self, results: dict):
        self.game_widget._timer.stop()
        from .results import ResultsDialog
        dlg = ResultsDialog(results, self)
        dlg.play_again.connect(self._on_play_again)
        dlg.exec()

    def _on_play_again(self):
        self.accept()


class LauncherDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Learningame")
        self.setMinimumWidth(420)
        self._deck_names = []
        self._game_window = None
        self._build_ui()
        self._populate_decks()
        self._restore_prefs()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)

        title = QLabel("🎮 Learningame")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = title.font()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        root.addWidget(title)

        # --- Content source ---
        source_box = QGroupBox("Content Source")
        source_layout = QVBoxLayout(source_box)
        self._source_group = QButtonGroup(self)

        deck_row = QHBoxLayout()
        self._radio_deck = QRadioButton("Anki Deck:")
        self._radio_deck.setChecked(True)
        self._source_group.addButton(self._radio_deck, 0)
        self._deck_combo = QComboBox()
        self._deck_combo.setMinimumWidth(180)
        deck_row.addWidget(self._radio_deck)
        deck_row.addWidget(self._deck_combo)
        deck_row.addStretch()
        source_layout.addLayout(deck_row)

        custom_row = QHBoxLayout()
        self._radio_custom = QRadioButton("Custom Content")
        self._source_group.addButton(self._radio_custom, 1)
        self._btn_edit_custom = QPushButton("Edit Custom Content")
        self._btn_edit_custom.clicked.connect(self._on_edit_custom)
        custom_row.addWidget(self._radio_custom)
        custom_row.addWidget(self._btn_edit_custom)
        custom_row.addStretch()
        source_layout.addLayout(custom_row)

        root.addWidget(source_box)

        # --- Game mode ---
        mode_box = QGroupBox("Game Mode")
        mode_layout = QVBoxLayout(mode_box)
        self._mode_group = QButtonGroup(self)
        self._radio_flashcard = QRadioButton("Flashcard Race  —  reveal the answer and mark correct / missed")
        self._radio_flashcard.setChecked(True)
        self._mode_group.addButton(self._radio_flashcard, 0)
        self._radio_typeracer = QRadioButton("Type Racer  —  type the answer as fast as possible")
        self._mode_group.addButton(self._radio_typeracer, 1)
        mode_layout.addWidget(self._radio_flashcard)
        mode_layout.addWidget(self._radio_typeracer)
        root.addWidget(mode_box)

        # --- Target ---
        target_row = QHBoxLayout()
        target_row.addWidget(QLabel("Correct answers to win:"))
        self._target_combo = QComboBox()
        for n in [10, 20, 30]:
            self._target_combo.addItem(str(n), n)
        target_row.addWidget(self._target_combo)
        target_row.addStretch()
        root.addLayout(target_row)

        # --- Buttons ---
        btn_row = QHBoxLayout()
        self._btn_start = QPushButton("Start Game")
        self._btn_start.setDefault(True)
        self._btn_start.clicked.connect(self._on_start)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(self._btn_start)
        btn_row.addWidget(btn_cancel)
        root.addLayout(btn_row)

    def _populate_decks(self):
        from aqt import mw
        self._deck_names = []
        self._deck_combo.clear()
        names_ids = mw.col.decks.all_names_and_ids()
        sorted_names = sorted([d.name for d in names_ids])
        for name in sorted_names:
            self._deck_names.append(name)
            self._deck_combo.addItem(name)

    def _restore_prefs(self):
        from aqt import mw
        cfg = mw.addonManager.getConfig(__name__) or {}
        last_deck = cfg.get('last_deck', '')
        if last_deck and last_deck in self._deck_names:
            self._deck_combo.setCurrentText(last_deck)

    def _save_prefs(self):
        from aqt import mw
        cfg = mw.addonManager.getConfig(__name__) or {}
        cfg['last_deck'] = self._deck_combo.currentText()
        mw.addonManager.writeConfig(__name__, cfg)

    def _on_edit_custom(self):
        from .custom_editor import CustomContentEditorDialog
        dlg = CustomContentEditorDialog(self)
        dlg.exec()

    def _on_start(self):
        pairs = self._load_pairs()
        if pairs is None:
            return
        if len(pairs) < 2:
            showWarning("Need at least 2 cards to play. Add more cards or choose a different source.")
            return

        random.shuffle(pairs)
        target = self._target_combo.currentData()
        mode_id = self._mode_group.checkedId()

        if mode_id == 0:
            from .flashcard_race import FlashcardRaceWidget
            widget = FlashcardRaceWidget(pairs, target)
        else:
            from .type_racer import TypeRacerWidget
            widget = TypeRacerWidget(pairs, target)

        self._save_prefs()
        self._game_window = GameWindow(widget, self)
        self._game_window.finished.connect(self._on_game_window_closed)
        self.hide()
        self._game_window.show()

    def _on_game_window_closed(self):
        self._game_window = None
        self.show()

    def _load_pairs(self):
        if self._radio_deck.isChecked():
            deck_name = self._deck_combo.currentText()
            if not deck_name:
                showWarning("No deck selected.")
                return None
            pairs = load_deck_cards(deck_name)
            if not pairs:
                showWarning(f'No cards with a front and back found in "{deck_name}".')
                return None
            return pairs
        else:
            pairs = load_custom_content()
            if not pairs:
                showInfo("No custom content yet. Click \"Edit Custom Content\" to add some Q&A pairs.")
                return None
            return pairs
