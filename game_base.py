import time
import random
from typing import List
from aqt.qt import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QTimer, pyqtSignal, Qt,
)
from .content import QAPair


class BaseGameWidget(QWidget):
    game_over = pyqtSignal(dict)

    def __init__(self, pairs: List[QAPair], target: int, mode: str):
        super().__init__()
        self.pairs = list(pairs)
        self.target = target
        self.mode = mode
        self.current_index = 0
        self.correct_count = 0
        self.missed_count = 0
        self._start_time = 0.0
        self._finished = False

        self._timer = QTimer(self)
        self._timer.setInterval(100)
        self._timer.timeout.connect(self._tick)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 8, 12, 12)
        main_layout.setSpacing(8)
        main_layout.addWidget(self._build_status_bar())

        self._content_area = QVBoxLayout()
        main_layout.addLayout(self._content_area, stretch=1)

    def _build_status_bar(self) -> QWidget:
        bar = QWidget()
        bar.setStyleSheet("background: #f0f0f0; border-radius: 4px;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(8, 4, 8, 4)

        self._score_label = QLabel(f"Correct: 0 / {self.target}")
        self._missed_label = QLabel("Missed: 0")
        self._time_label = QLabel("Time: 0:00")

        for lbl in (self._score_label, self._missed_label, self._time_label):
            font = lbl.font()
            font.setPointSize(11)
            lbl.setFont(font)

        stop_btn = QPushButton("Stop")
        stop_btn.setMaximumWidth(60)
        stop_btn.clicked.connect(self._stop)

        layout.addWidget(self._score_label)
        layout.addStretch()
        layout.addWidget(self._missed_label)
        layout.addStretch()
        layout.addWidget(self._time_label)
        layout.addWidget(stop_btn)
        return bar

    def showEvent(self, event):
        super().showEvent(event)
        if self._start_time == 0.0:
            self._start_time = time.monotonic()
            self._timer.start()

    def _tick(self):
        self._time_label.setText(f"Time: {self._elapsed_str()}")

    def _elapsed_str(self) -> str:
        elapsed = time.monotonic() - self._start_time if self._start_time else 0
        mins = int(elapsed) // 60
        secs = int(elapsed) % 60
        return f"{mins}:{secs:02d}"

    def _elapsed_seconds(self) -> float:
        return time.monotonic() - self._start_time if self._start_time else 0.0

    def _update_score_display(self):
        self._score_label.setText(f"Correct: {self.correct_count} / {self.target}")
        self._missed_label.setText(f"Missed: {self.missed_count}")

    def _record_correct(self):
        self.correct_count += 1
        self._update_score_display()
        self._check_win()

    def _record_missed(self):
        self.missed_count += 1
        self._update_score_display()

    def _check_win(self):
        if self.correct_count >= self.target and not self._finished:
            self._finished = True
            self._timer.stop()
            self.game_over.emit(self._build_results_dict(completed=True))

    def _stop(self):
        if not self._finished:
            self._finished = True
            self._timer.stop()
            self.game_over.emit(self._build_results_dict(completed=False))

    def _build_results_dict(self, completed: bool) -> dict:
        return {
            "mode": self.mode,
            "correct": self.correct_count,
            "missed": self.missed_count,
            "target": self.target,
            "elapsed_seconds": self._elapsed_seconds(),
            "completed": completed,
        }

    def _advance(self):
        self.current_index += 1
        if self.current_index >= len(self.pairs):
            self.current_index = 0
            random.shuffle(self.pairs)

    @property
    def current_pair(self) -> QAPair:
        return self.pairs[self.current_index]
