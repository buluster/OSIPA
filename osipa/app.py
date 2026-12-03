import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox,
    QComboBox, QDialog, QFormLayout, QSpinBox, QTextEdit, QDialogButtonBox,
    QHeaderView
)
from .github_client import GitHubClient
from .database import save_repository, list_repositories, update_assessment, weighted_score

CATEGORIES = [
    "AI & Agents", "Data Engineering", "OSINT", "Business Software",
    "Cybersecurity", "Document Intelligence", "Media Production",
    "Automation", "Uncategorized"
]
STATUSES = ["Discovered", "Assessing", "Shortlisted", "Adopt", "Watchlist", "Rejected"]
SCORE_LABELS = [
    ("relevance", "VCAI relevance", 20),
    ("technical_quality", "Technical quality", 20),
    ("license_commercial", "License / commercial", 15),
    ("security_posture", "Security posture", 15),
    ("maintenance", "Maintenance", 10),
    ("integration_ease", "Integration ease", 10),
    ("operating_cost", "Operating cost", 10),
]

class AssessmentDialog(QDialog):
    def __init__(self, repo, parent=None):
        super().__init__(parent)
        self.repo = repo
        self.setWindowTitle(f"Assess — {repo['full_name']}")
        self.setMinimumWidth(480)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.category = QComboBox()
        self.category.addItems(CATEGORIES)
        self.category.setCurrentText(repo.get("category", "Uncategorized"))
        form.addRow("Category", self.category)
        self.status = QComboBox()
        self.status.addItems(STATUSES)
        self.status.setCurrentText(repo.get("status", "Discovered"))
        form.addRow("Decision status", self.status)
        self.spins = {}
        for key, label, weight in SCORE_LABELS:
            spin = QSpinBox()
            spin.setRange(0, 5)
            spin.setToolTip(f"Weight: {weight} points. Score 0–5; use 0 if not assessed.")
            spin.setValue(int(repo.get(key, 0)))
            self.spins[key] = spin
            form.addRow(f"{label} (0–5)", spin)
        self.notes = QTextEdit()
        self.notes.setPlaceholderText("Technical findings, license caveats, security review, commercial hypothesis...")
        self.notes.setPlainText(repo.get("notes", ""))
        form.addRow("Assessment notes", self.notes)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def values(self):
        result = {
            "category": self.category.currentText(),
            "status": self.status.currentText(),
            "notes": self.notes.toPlainText()
        }
        result.update({key: spin.value() for key, spin in self.spins.items()})
        return result

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OSIPA — Open Source Intelligence & Product Acceleration")
        self.resize(1180, 720)
        self.client = GitHubClient()
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)

        heading = QLabel("OSIPA")
        heading.setStyleSheet("font-size: 25px; font-weight: 700;")
        subtitle = QLabel("Discover, evaluate and track open-source technology for VCAI.")
        subtitle.setStyleSheet("color: #777;")
        layout.addWidget(heading)
        layout.addWidget(subtitle)

        search_row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText('GitHub search, e.g. "web crawler language:Python"')
        self.sort = QComboBox()
        self.sort.addItems(["stars", "updated", "forks", "help-wanted-issues"])
        self.search_button = QPushButton("Search GitHub")
        self.search_button.clicked.connect(self.search)
        search_row.addWidget(self.query, 1)
        search_row.addWidget(self.sort)
        search_row.addWidget(self.search_button)
        layout.addLayout(search_row)

        action_row = QHBoxLayout()
        self.save_button = QPushButton("Save selected result")
        self.save_button.clicked.connect(self.save_selected)
        self.assess_button = QPushButton("Assess selected portfolio item")
        self.assess_button.clicked.connect(self.assess_selected)
        self.refresh_button = QPushButton("Refresh portfolio")
        self.refresh_button.clicked.connect(self.refresh_portfolio)
        action_row.addWidget(self.save_button)
        action_row.addWidget(self.assess_button)
        action_row.addWidget(self.refresh_button)
        action_row.addStretch(1)
        layout.addLayout(action_row)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "Repository", "Stars", "Forks", "Language", "License",
            "Last push", "Category", "Score"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, 8):
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table, 1)

        self.mode_label = QLabel("Showing GitHub search results. Refresh portfolio to view saved items.")
        self.mode_label.setStyleSheet("color: #777;")
        layout.addWidget(self.mode_label)
        self.rows = []
        self.current_mode = "search"
        self.refresh_portfolio()

    def show_rows(self, rows, mode):
        self.rows = rows
        self.current_mode = mode
        self.table.setRowCount(len(rows))
        for r, item in enumerate(rows):
            values = [
                item.get("full_name", ""),
                str(item.get("stars", 0)),
                str(item.get("forks", 0)),
                item.get("language", ""),
                item.get("license_name", "Not detected"),
                (item.get("pushed_at", "") or "")[:10],
                item.get("category", ""),
                (str(weighted_score(item)) if mode == "portfolio" else "—")
            ]
            for c, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if c == 0:
                    cell.setData(Qt.UserRole, item.get("html_url", ""))
                self.table.setItem(r, c, cell)
        self.mode_label.setText(f"{len(rows)} {'saved portfolio entries' if mode == 'portfolio' else 'GitHub search results'}")

    def search(self):
        query = self.query.text().strip()
        if not query:
            QMessageBox.information(self, "Search", "Enter a GitHub search query first.")
            return
        self.search_button.setEnabled(False)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            rows = self.client.search_repositories(query, self.sort.currentText())
            self.show_rows(rows, "search")
        except Exception as exc:
            QMessageBox.critical(self, "GitHub search failed", str(exc))
        finally:
            QApplication.restoreOverrideCursor()
            self.search_button.setEnabled(True)

    def selected_row(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Select a row", "Select a repository row first.")
            return None
        return self.rows[selected[0].row()]

    def save_selected(self):
        item = self.selected_row()
        if item is None:
            return
        try:
            save_repository(item)
            QMessageBox.information(self, "Saved", f"{item['full_name']} saved to the local OSIPA portfolio.")
            self.refresh_portfolio()
        except Exception as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def assess_selected(self):
        item = self.selected_row()
        if item is None:
            return
        if self.current_mode != "portfolio" or "id" not in item:
            QMessageBox.information(self, "Save first", "Save this repository to the portfolio before assessing it.")
            return
        dialog = AssessmentDialog(item, self)
        if dialog.exec() == QDialog.Accepted:
            update_assessment(item["id"], dialog.values())
            self.refresh_portfolio()

    def refresh_portfolio(self):
        self.show_rows(list_repositories(), "portfolio")

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
