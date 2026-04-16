import sys
import json
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
    QToolBar, QPushButton, QComboBox, QLineEdit, QMessageBox,
    QDialog, QFormLayout, QDialogButtonBox, QLabel, QStatusBar, QDateEdit
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor


# ===================== DIALOG =====================
class TaskDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Task")

        layout = QFormLayout(self)

        self.title_input = QLineEdit()

        self.priority_input = QComboBox()
        self.priority_input.addItems(["High", "Medium", "Low"])

        self.status_input = QComboBox()
        self.status_input.addItems(["Todo", "In Progress", "Done"])

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())

        layout.addRow("Judul:", self.title_input)
        layout.addRow("Prioritas:", self.priority_input)
        layout.addRow("Status:", self.status_input)
        layout.addRow("Due Date:", self.date_input)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        layout.addWidget(buttons)

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

    def get_data(self):
        return {
            "title": self.title_input.text(),
            "priority": self.priority_input.currentText(),
            "status": self.status_input.currentText(),
            "date": self.date_input.date().toString("yyyy-MM-dd")
        }


# ===================== MAIN APP =====================
class TaskManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(850, 500)

        self.tasks = []
        self.load_tasks()

        self.create_table()
        self.create_toolbar()
        self.create_statusbar()
        self.apply_style()
        self.refresh_table()

    # ================= JSON =================
    def load_tasks(self):
        try:
            with open("tasks.json", "r") as f:
                self.tasks = json.load(f)
        except:
            self.tasks = []

    def save_tasks(self):
        with open("tasks.json", "w") as f:
            json.dump(self.tasks, f, indent=4)

    # ================= TABLE =================
    def create_table(self):
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["No", "Judul", "Prioritas", "Status", "Due Date"])
        self.setCentralWidget(self.table)

    # ================= TOOLBAR =================
    def create_toolbar(self):
        toolbar = QToolBar()

        btn_add = QPushButton("Add Task")
        btn_edit = QPushButton("Edit")
        btn_delete = QPushButton("Delete")

        self.filter_box = QComboBox()
        self.filter_box.addItems(["Semua", "High", "Medium", "Low", "Done", "Todo", "In Progress"])

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Cari task...")

        toolbar.addWidget(btn_add)
        toolbar.addWidget(btn_edit)
        toolbar.addWidget(btn_delete)
        toolbar.addSeparator()
        toolbar.addWidget(QLabel("Filter:"))
        toolbar.addWidget(self.filter_box)
        toolbar.addWidget(self.search_input)

        self.addToolBar(toolbar)

        btn_add.clicked.connect(self.add_task)
        btn_edit.clicked.connect(self.edit_task)
        btn_delete.clicked.connect(self.delete_task)
        self.filter_box.currentTextChanged.connect(self.apply_filter)
        self.search_input.textChanged.connect(self.apply_filter)

    # ================= STATUS =================
    def create_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)

    def update_status(self):
        total = len(self.tasks)
        done = len([t for t in self.tasks if t["status"] == "Done"])
        progress = len([t for t in self.tasks if t["status"] == "In Progress"])
        todo = len([t for t in self.tasks if t["status"] == "Todo"])

        self.status.showMessage(f"Total: {total} | Done: {done} | In Progress: {progress} | Todo: {todo}")

    # ================= ADD =================
    def add_task(self):
        dialog = TaskDialog(self)
        if dialog.exec():
            self.tasks.append(dialog.get_data())
            self.save_tasks()
            self.refresh_table()

    # ================= EDIT =================
    def edit_task(self):
        row = self.table.currentRow()
        if row < 0:
            return

        dialog = TaskDialog(self)
        task = self.tasks[row]

        dialog.title_input.setText(task["title"])
        dialog.priority_input.setCurrentText(task["priority"])
        dialog.status_input.setCurrentText(task["status"])
        dialog.date_input.setDate(QDate.fromString(task["date"], "yyyy-MM-dd"))

        if dialog.exec():
            self.tasks[row] = dialog.get_data()
            self.save_tasks()
            self.refresh_table()

    # ================= DELETE =================
    def delete_task(self):
        row = self.table.currentRow()
        if row < 0:
            return

        confirm = QMessageBox.question(self, "Konfirmasi", "Hapus task ini?")
        if confirm == QMessageBox.Yes:
            self.tasks.pop(row)
            self.save_tasks()
            self.refresh_table()

    # ================= TABLE =================
    def refresh_table(self):
        self.table.setRowCount(0)

        for i, task in enumerate(self.tasks):
            self.table.insertRow(i)

            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.table.setItem(i, 1, QTableWidgetItem(task["title"]))
            self.table.setItem(i, 2, QTableWidgetItem(task["priority"]))
            self.table.setItem(i, 3, QTableWidgetItem(task["status"]))
            self.table.setItem(i, 4, QTableWidgetItem(task["date"]))

            self.set_row_color(i, task["priority"])

        self.update_status()

    # ================= COLOR =================
    def set_row_color(self, row, priority):
        if priority == "High":
            color = QColor("#ffcccc")
        elif priority == "Medium":
            color = QColor("#fff3cd")
        else:
            color = QColor("#d4edda")

        for col in range(self.table.columnCount()):
            self.table.item(row, col).setBackground(color)

    # ================= FILTER =================
    def apply_filter(self):
        keyword = self.search_input.text().lower()
        filter_val = self.filter_box.currentText()

        for row in range(self.table.rowCount()):
            title = self.table.item(row, 1).text().lower()
            priority = self.table.item(row, 2).text()
            status = self.table.item(row, 3).text()

            match_search = keyword in title
            match_filter = (
                filter_val == "Semua" or
                filter_val == priority or
                filter_val == status
            )

            self.table.setRowHidden(row, not (match_search and match_filter))

    # ================= QSS =================
    def apply_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background: #f5f6fa;
            }

            QTableWidget {
                background: white;
                border: 1px solid #ccc;
                gridline-color: #ddd;
            }

            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 5px;
            }

            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 6px;
                border-radius: 5px;
            }

            QPushButton:hover {
                background-color: #2980b9;
            }

            QLineEdit, QComboBox {
                padding: 5px;
            }
        """)


# ===================== RUN =====================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TaskManager()
    window.show()
    sys.exit(app.exec())