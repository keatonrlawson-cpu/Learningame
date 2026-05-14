from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem,
    QAbstractItemView, QHeaderView, QMessageBox, Qt,
)
from .content import load_custom_content, save_custom_content, QAPair


class CustomContentEditorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Custom Content")
        self.setMinimumSize(560, 420)
        self._original_pairs = load_custom_content()
        self._build_ui()
        self._populate_table(self._original_pairs)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        layout.addWidget(QLabel("<b>Custom Q&A Pairs</b>"))

        self._table = QTableWidget(0, 2)
        self._table.setHorizontalHeaderLabels(["Question", "Answer"])
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.itemSelectionChanged.connect(self._on_selection_changed)
        layout.addWidget(self._table, stretch=1)

        # Edit fields
        form_layout = QVBoxLayout()
        q_row = QHBoxLayout()
        q_row.addWidget(QLabel("Question:"))
        self._q_edit = QLineEdit()
        q_row.addWidget(self._q_edit)
        form_layout.addLayout(q_row)

        a_row = QHBoxLayout()
        a_row.addWidget(QLabel("Answer:  "))
        self._a_edit = QLineEdit()
        a_row.addWidget(self._a_edit)
        form_layout.addLayout(a_row)
        layout.addLayout(form_layout)

        # Action buttons
        action_row = QHBoxLayout()
        add_btn = QPushButton("Add")
        add_btn.setStyleSheet(
            "QPushButton { background-color: #2196F3; color: white; padding: 4px 16px; "
            "border-radius: 3px; } QPushButton:hover { background-color: #1565C0; }"
        )
        add_btn.clicked.connect(self._on_add)

        update_btn = QPushButton("Update Selected")
        update_btn.clicked.connect(self._on_update)

        delete_btn = QPushButton("Delete Selected")
        delete_btn.setStyleSheet(
            "QPushButton { background-color: #F44336; color: white; padding: 4px 16px; "
            "border-radius: 3px; } QPushButton:hover { background-color: #B71C1C; }"
        )
        delete_btn.clicked.connect(self._on_delete)

        action_row.addWidget(add_btn)
        action_row.addWidget(update_btn)
        action_row.addWidget(delete_btn)
        action_row.addStretch()
        layout.addLayout(action_row)

        # Save / Cancel
        bottom_row = QHBoxLayout()
        save_btn = QPushButton("Save && Close")
        save_btn.setDefault(True)
        save_btn.setStyleSheet(
            "QPushButton { background-color: #4CAF50; color: white; padding: 6px 20px; "
            "border-radius: 4px; } QPushButton:hover { background-color: #2E7D32; }"
        )
        save_btn.clicked.connect(self._on_save)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self._on_cancel)
        bottom_row.addStretch()
        bottom_row.addWidget(save_btn)
        bottom_row.addWidget(cancel_btn)
        layout.addLayout(bottom_row)

    def _populate_table(self, pairs):
        self._table.setRowCount(0)
        for pair in pairs:
            self._add_table_row(pair.question, pair.answer)

    def _add_table_row(self, question: str, answer: str):
        row = self._table.rowCount()
        self._table.insertRow(row)
        self._table.setItem(row, 0, QTableWidgetItem(question))
        self._table.setItem(row, 1, QTableWidgetItem(answer))

    def _on_selection_changed(self):
        rows = self._table.selectionModel().selectedRows()
        if rows:
            row = rows[0].row()
            self._q_edit.setText(self._table.item(row, 0).text())
            self._a_edit.setText(self._table.item(row, 1).text())

    def _on_add(self):
        q = self._q_edit.text().strip()
        a = self._a_edit.text().strip()
        if not q or not a:
            QMessageBox.warning(self, "Incomplete", "Both Question and Answer must be filled in.")
            return
        self._add_table_row(q, a)
        self._q_edit.clear()
        self._a_edit.clear()
        self._table.scrollToBottom()

    def _on_update(self):
        rows = self._table.selectionModel().selectedRows()
        if not rows:
            QMessageBox.warning(self, "No Selection", "Select a row to update.")
            return
        q = self._q_edit.text().strip()
        a = self._a_edit.text().strip()
        if not q or not a:
            QMessageBox.warning(self, "Incomplete", "Both Question and Answer must be filled in.")
            return
        row = rows[0].row()
        self._table.item(row, 0).setText(q)
        self._table.item(row, 1).setText(a)

    def _on_delete(self):
        rows = self._table.selectionModel().selectedRows()
        if not rows:
            return
        row = rows[0].row()
        self._table.removeRow(row)

    def _current_pairs(self):
        pairs = []
        for row in range(self._table.rowCount()):
            q = self._table.item(row, 0).text()
            a = self._table.item(row, 1).text()
            pairs.append(QAPair(question=q, answer=a, source='custom'))
        return pairs

    def _has_changes(self) -> bool:
        current = self._current_pairs()
        if len(current) != len(self._original_pairs):
            return True
        return any(
            c.question != o.question or c.answer != o.answer
            for c, o in zip(current, self._original_pairs)
        )

    def _on_save(self):
        save_custom_content(self._current_pairs())
        self.accept()

    def _on_cancel(self):
        if self._has_changes():
            reply = QMessageBox.question(
                self, "Discard Changes?",
                "You have unsaved changes. Discard them?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        self.reject()
