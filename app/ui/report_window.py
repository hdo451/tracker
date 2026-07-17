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
from app.ui.brand import TrackerLogo


class ReportWindow(QWidget):
    def __init__(self, reporting_controller: ReportingController):
        super().__init__()

        self.controller = reporting_controller

        self.setWindowTitle("Reports")
        self.resize(460, 430)

        self.setStyleSheet("""
            QWidget {
                background-color: #11161b;
                color: #e6eaee;
                font-family: 'Avenir Next';
                font-size: 12px;
            }

            QFrame#card {
                background-color: #171c22;
                border: 1px solid #4b555f;
                border-radius: 18px;
            }

            QLabel#title {
                color: #f4f6f8;
                font-size: 17px;
                font-weight: 700;
            }

            QLabel#hint {
                color: #929ca6;
                font-size: 11px;
            }

            QLabel#sectionLabel {
                color: #a8b0b8;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
            }

            QComboBox {
                background-color: #242b32;
                border: 1px solid #58636e;
                border-radius: 8px;
                padding: 6px 8px;
                color: #e6eaee;
            }

            QTextEdit {
                background-color: #20262c;
                border: 1px solid #46505a;
                border-radius: 10px;
                padding: 8px;
                color: #dce1e5;
                font-family: 'Menlo';
                font-size: 12px;
            }

            QPushButton {
                background-color: #173b38;
                border: 1px solid #31877d;
                border-radius: 8px;
                padding: 8px;
                color: #a8f0e6;
                font-weight: 700;
            }

            QPushButton:hover {
                background-color: #20504b;
                border-color: #43b8aa;
            }
        """)

        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 12)

        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(14, 14, 14, 14)

        header = QHBoxLayout()
        heading = QVBoxLayout()
        heading.setSpacing(2)
        title = QLabel("ACTIVITY REPORTS")
        title.setObjectName("title")
        heading.addWidget(title)

        hint = QLabel("View your tracked time grouped by period")
        hint.setObjectName("hint")
        heading.addWidget(hint)
        header.addLayout(heading, 1)
        header.addWidget(TrackerLogo(size=42))
        layout.addLayout(header)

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
