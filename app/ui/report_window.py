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


def format_duration(seconds: int):
    minutes = seconds // 60
    hours = minutes // 60
    minutes = minutes % 60

    if hours > 0:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


class ReportWindow(QWidget):
    def __init__(self, reporting_controller: ReportingController):
        super().__init__()

        self.controller = reporting_controller

        self.setWindowTitle("Reports")
        self.resize(460, 430)

        self.setStyleSheet("""
            QWidget {
                background-color: #f8f4eb;
                color: #3f2f22;
                font-family: 'Avenir Next';
                font-size: 12px;
            }

            QFrame#card {
                background-color: #fffdf8;
                border: 1px solid #decfb8;
                border-radius: 14px;
            }

            QLabel#title {
                color: #4a3625;
                font-size: 17px;
                font-weight: 700;
            }

            QLabel#hint {
                color: #6e5a49;
                font-size: 11px;
            }

            QLabel#sectionLabel {
                color: #6e5a49;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
            }

            QComboBox {
                background-color: #ffffff;
                border: 1px solid #d4c3ab;
                border-radius: 8px;
                padding: 6px 8px;
                color: #3f2f22;
            }

            QTextEdit {
                background-color: #fffefb;
                border: 1px solid #e2d5c2;
                border-radius: 10px;
                padding: 8px;
                color: #342619;
                font-family: 'Menlo';
                font-size: 12px;
            }

            QPushButton {
                background-color: #e5f0ff;
                border: 1px solid #b7cde8;
                border-radius: 8px;
                padding: 8px;
                color: #1f456e;
                font-weight: 700;
            }

            QPushButton:hover {
                background-color: #d7e8ff;
                border-color: #9fbedf;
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