from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    pyqtSignal, Qt, QFont,
)


class ResultsDialog(QDialog):
    play_again = pyqtSignal()

    def __init__(self, results: dict, parent=None):
        super().__init__(parent)
        self.results = results
        self.setWindowTitle("Game Over")
        self.setMinimumWidth(340)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        completed = self.results.get("completed", False)
        header_text = "You Won! 🎉" if completed else "Game Stopped"
        header = QLabel(header_text)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hfont = QFont()
        hfont.setPointSize(20)
        hfont.setBold(True)
        header.setFont(hfont)
        layout.addWidget(header)

        mode_name = "Flashcard Race" if self.results.get("mode") == "flashcard_race" else "Type Racer"
        correct = self.results.get("correct", 0)
        missed = self.results.get("missed", 0)
        target = self.results.get("target", 0)
        elapsed = self.results.get("elapsed_seconds", 0.0)
        total = correct + missed
        accuracy = (correct / total * 100) if total > 0 else 0.0

        mins = int(elapsed) // 60
        secs = int(elapsed) % 60
        time_str = f"{mins}:{secs:02d}"

        stats = [
            ("Mode", mode_name),
            ("Target", str(target)),
            ("Correct", str(correct)),
            ("Missed", str(missed)),
            ("Time", time_str),
            ("Accuracy", f"{accuracy:.1f}%"),
        ]

        for label, value in stats:
            row = QHBoxLayout()
            lbl = QLabel(f"<b>{label}:</b>")
            val = QLabel(value)
            val.setAlignment(Qt.AlignmentFlag.AlignRight)
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(val)
            layout.addLayout(row)

        layout.addSpacing(8)

        btn_row = QHBoxLayout()
        play_again_btn = QPushButton("Play Again")
        play_again_btn.setStyleSheet(
            "QPushButton { background-color: #4CAF50; color: white; padding: 6px 20px; "
            "border-radius: 4px; font-size: 13px; } "
            "QPushButton:hover { background-color: #388E3C; }"
        )
        play_again_btn.clicked.connect(self._on_play_again)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.reject)

        btn_row.addStretch()
        btn_row.addWidget(play_again_btn)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

    def _on_play_again(self):
        self.play_again.emit()
        self.accept()
