from typing import List
from aqt.qt import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QScrollArea, QWidget, Qt, QFont, QTimer,
)
from .content import QAPair, normalize_for_comparison
from .game_base import BaseGameWidget


class TypeRacerWidget(BaseGameWidget):
    def __init__(self, pairs: List[QAPair], target: int):
        super().__init__(pairs, target, mode="type_racer")
        self._build_game_ui()
        self._show_question()

    def _build_game_ui(self):
        # Question area
        self._question_label = QLabel()
        self._question_label.setWordWrap(True)
        self._question_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        q_font = QFont()
        q_font.setPointSize(16)
        self._question_label.setFont(q_font)

        q_scroll = QScrollArea()
        q_scroll.setWidgetResizable(True)
        q_scroll.setWidget(self._question_label)
        q_scroll.setMinimumHeight(120)
        q_scroll.setStyleSheet("QScrollArea { border: 1px solid #ccc; border-radius: 4px; }")
        self._content_area.addWidget(q_scroll, stretch=2)

        # Input area
        input_label = QLabel("Type your answer:")
        input_font = QFont()
        input_font.setPointSize(11)
        input_label.setFont(input_font)
        self._content_area.addWidget(input_label)

        self._line_edit = QLineEdit()
        self._line_edit.setPlaceholderText("Type here and press Enter…")
        le_font = QFont()
        le_font.setPointSize(13)
        self._line_edit.setFont(le_font)
        self._line_edit.returnPressed.connect(self._on_submitted)
        self._content_area.addWidget(self._line_edit)

        # Feedback label
        self._feedback_label = QLabel("")
        fb_font = QFont()
        fb_font.setPointSize(12)
        self._feedback_label.setFont(fb_font)
        self._feedback_label.setWordWrap(True)
        self._feedback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._feedback_label.setMinimumHeight(40)
        self._content_area.addWidget(self._feedback_label)

        # Next button (shown only after wrong answer)
        self._next_btn = QPushButton("Next →")
        self._next_btn.setStyleSheet(
            "QPushButton { background-color: #FF9800; color: white; font-size: 13px; "
            "padding: 6px 20px; border-radius: 4px; } "
            "QPushButton:hover { background-color: #E65100; }"
        )
        self._next_btn.clicked.connect(self._on_next)
        next_row = QHBoxLayout()
        next_row.addStretch()
        next_row.addWidget(self._next_btn)
        next_row.addStretch()
        self._content_area.addLayout(next_row)

    def _show_question(self):
        if self._finished:
            return
        pair = self.current_pair
        self._question_label.setText(pair.question)
        self._line_edit.clear()
        self._line_edit.setEnabled(True)
        self._feedback_label.setText("")
        self._feedback_label.setStyleSheet("")
        self._next_btn.hide()
        self._line_edit.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        self._line_edit.setFocus()

    def _on_submitted(self):
        if self._finished or self._next_btn.isVisible():
            return
        typed = self._line_edit.text()
        expected = self.current_pair.answer
        if normalize_for_comparison(typed) == normalize_for_comparison(expected):
            self._line_edit.setEnabled(False)
            self._feedback_label.setText("Correct!")
            self._feedback_label.setStyleSheet("color: #2E7D32; font-weight: bold;")
            self._record_correct()
            if not self._finished:
                QTimer.singleShot(800, self._advance_and_show)
        else:
            self._line_edit.setEnabled(False)
            self._feedback_label.setText(f"Incorrect!  Answer: {expected}")
            self._feedback_label.setStyleSheet("color: #C62828;")
            self._record_missed()
            if not self._finished:
                self._next_btn.show()
                self._next_btn.setFocus()

    def _advance_and_show(self):
        if not self._finished:
            self._advance()
            self._show_question()

    def _on_next(self):
        if not self._finished:
            self._advance()
            self._show_question()
