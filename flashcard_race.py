from typing import List
from aqt.qt import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QWidget, QSizePolicy, Qt, QFont,
)
from .content import QAPair
from .game_base import BaseGameWidget


class FlashcardRaceWidget(BaseGameWidget):
    def __init__(self, pairs: List[QAPair], target: int):
        super().__init__(pairs, target, mode="flashcard_race")
        self._build_game_ui()
        self._show_question()

    def _build_game_ui(self):
        # Question area (scrollable)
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

        # Reveal button
        self._reveal_btn = QPushButton("Reveal Answer")
        self._reveal_btn.setStyleSheet(
            "QPushButton { background-color: #2196F3; color: white; font-size: 14px; "
            "padding: 8px 24px; border-radius: 4px; } "
            "QPushButton:hover { background-color: #1976D2; }"
        )
        self._reveal_btn.clicked.connect(self._on_reveal)
        reveal_row = QHBoxLayout()
        reveal_row.addStretch()
        reveal_row.addWidget(self._reveal_btn)
        reveal_row.addStretch()
        self._content_area.addLayout(reveal_row)

        # Answer area (scrollable, hidden until revealed)
        self._answer_label = QLabel()
        self._answer_label.setWordWrap(True)
        self._answer_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        a_font = QFont()
        a_font.setPointSize(14)
        self._answer_label.setFont(a_font)

        a_scroll = QScrollArea()
        a_scroll.setWidgetResizable(True)
        a_scroll.setWidget(self._answer_label)
        a_scroll.setMinimumHeight(80)
        a_scroll.setStyleSheet(
            "QScrollArea { border: 1px solid #a5d6a7; border-radius: 4px; background: #f1f8e9; }"
        )
        self._answer_scroll = a_scroll
        self._content_area.addWidget(a_scroll, stretch=1)

        # Feedback buttons
        self._got_it_btn = QPushButton("Got it!")
        self._got_it_btn.setStyleSheet(
            "QPushButton { background-color: #4CAF50; color: white; font-size: 14px; "
            "padding: 8px 24px; border-radius: 4px; } "
            "QPushButton:hover { background-color: #388E3C; }"
        )
        self._got_it_btn.clicked.connect(self._on_got_it)

        self._missed_btn = QPushButton("Missed it")
        self._missed_btn.setStyleSheet(
            "QPushButton { background-color: #F44336; color: white; font-size: 14px; "
            "padding: 8px 24px; border-radius: 4px; } "
            "QPushButton:hover { background-color: #C62828; }"
        )
        self._missed_btn.clicked.connect(self._on_missed_it)

        feedback_row = QHBoxLayout()
        feedback_row.addStretch()
        feedback_row.addWidget(self._got_it_btn)
        feedback_row.addWidget(self._missed_btn)
        feedback_row.addStretch()
        self._content_area.addLayout(feedback_row)

    def _show_question(self):
        if self._finished:
            return
        pair = self.current_pair
        self._question_label.setText(pair.question)
        self._answer_label.setText("")
        self._reveal_btn.show()
        self._answer_scroll.hide()
        self._got_it_btn.hide()
        self._missed_btn.hide()

    def _on_reveal(self):
        pair = self.current_pair
        self._answer_label.setText(pair.answer)
        self._reveal_btn.hide()
        self._answer_scroll.show()
        self._got_it_btn.show()
        self._missed_btn.show()
        self._got_it_btn.setFocus()

    def _on_got_it(self):
        self._record_correct()
        if not self._finished:
            self._advance()
            self._show_question()

    def _on_missed_it(self):
        self._record_missed()
        if not self._finished:
            self._advance()
            self._show_question()
