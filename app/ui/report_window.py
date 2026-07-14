from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QComboBox,
    QHBoxLayout,
    QFrame,
    QTextEdit,
)

from app.application.reporting_controller import ReportingController
from app.ui.formatters import format_duration


class ReportWindow(QWidget):
    def __init__(self, reporting_controller: ReportingController):
        super().__init__()

        self.controller = reporting_controller

        self.setWindowTitle("Reports")
        self.resize(460, 430)

        self.setStyleSheet("""
            QWidget {
                background-color: #eef3fb;
                color: #25324a;
                font-family: 'Avenir Next';
                font-size: 12px;
            }

            QFrame#card {
                background-color: #f8faff;
                border: 1px solid #d9e2f2;
                border-radius: 14px;
            }

            QLabel#title {
                color: #243b6b;
                font-size: 17px;
                font-weight: 700;
            }

            QLabel#hint {
                color: #71809d;
                font-size: 11px;
            }

            QLabel#sectionLabel {
                color: #667593;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
            }

            QComboBox {
                background-color: #ffffff;
                border: 1px solid #cdd8ea;
                border-radius: 8px;
                padding: 6px 8px;
                color: #31415f;
            }

            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #d8e0ee;
                border-radius: 10px;
                padding: 8px;
                color: #2e3b55;
                font-family: 'Menlo';
                font-size: 12px;
            }

            QPushButton {
                background-color: #e8f1ff;
                border: 1px solid #b8d1f5;
                border-radius: 8px;
                padding: 8px;
                color: #285a96;
                font-weight: 700;
            }

            QPushButton:hover {
                background-color: #dce9ff;
                border-color: #93b6e8;
            }
        """)

        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 12)

        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(14, 14, 14, 14)

        title = QLabel("Activity Reports")
        title.setObjectName("title")
        layout.addWidget(title)

        hint = QLabel("View your tracked time grouped by period")
        hint.setObjectName("hint")
        layout.addWidget(hint)

        section = QLabel("Period")
        section.setObjectName("sectionLabel")
        layout.addWidget(section)

        controls = QHBoxLayout()
        controls.setSpacing(8)

        self.selector = QComboBox()
        self.selector.addItems(["today", "week", "month"])
        controls.addWidget(self.selector)

        btn = QPushButton("Generate")
        btn.clicked.connect(self.generate)
        controls.addWidget(btn)
        layout.addLayout(controls)

        self.result_label = QTextEdit()
        self.result_label.setReadOnly(True)
        self.result_label.setPlaceholderText("Press Generate to load report data")
        layout.addWidget(self.result_label)

        card.setLayout(layout)
        root.addWidget(card)
        self.setLayout(root)

    def generate(self):
        range_type = self.selector.currentText()

        totals = self.controller.get_totals(range_type)

        lines = []
        for task, seconds in sorted(totals.items(), key=lambda x: -x[1]):
            lines.append(f"{task}: {format_duration(seconds)}")

        if not lines:
            lines.append("No tracked activity in this range.")

        self.result_label.setPlainText("\n".join(lines))
