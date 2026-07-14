from PySide6.QtWidgets import (
    QWidget,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QApplication,
    QInputDialog,
    QMessageBox,
)
from PySide6.QtCore import Qt, QPoint, QTimer

from app.application.tracking_controller import TrackingController
from app.domain.tracking_state import TrackingStatus
from app.application.reporting_controller import ReportingController
from app.ui.report_window import ReportWindow
from app.ui.formatters import format_duration
from app.services.idle_monitor import IdleMonitor
from app.services.sleep_monitor import SleepMonitor


TASKS = [
    "Catholic International University",
    "IA para educar",
    "Manuel Carvallo",
    "Future Mind Institute",
    "Job Search",
    "AI Study",
    "Wasted Time",
]

MONITOR_TICK_MS = 10000
IDLE_PAUSE_THRESHOLD_SECONDS = 180

class OverlayWindow(QWidget):
    def __init__(self, tracking_controller: TrackingController):
        super().__init__()

        self.tracking_controller = tracking_controller

        self.setWindowTitle("Time Tracker")
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.drag_position = QPoint()
        self.buttons = {}
        self.report_window = None
        self.idle_monitor = IdleMonitor(
            idle_threshold_seconds=IDLE_PAUSE_THRESHOLD_SECONDS
        )
        self.sleep_monitor = SleepMonitor(
            expected_tick_seconds=MONITOR_TICK_MS / 1000
        )

        self.init_ui()
        self.render_state()

        QTimer.singleShot(0, self.force_on_top)
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.handle_monitor_tick)
        self.refresh_timer.start(MONITOR_TICK_MS)

    def force_on_top(self):
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        self.show()
        self.raise_()
        self.activateWindow()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget {
                color: #2f2419;
                font-family: 'Avenir Next';
                font-size: 12px;
            }

            QFrame#card {
                background-color: #f8f4eb;
                border: 1px solid #decfb8;
                border-radius: 14px;
            }

            QLabel#titleLabel {
                color: #4a3625;
                font-size: 16px;
                font-weight: 700;
            }

            QLabel#subtitleLabel {
                color: #6e5a49;
                font-size: 11px;
            }

            QLabel#statusLabel {
                background-color: #ede3d4;
                border: 1px solid #d8c7ae;
                border-radius: 8px;
                color: #4a3625;
                font-size: 12px;
                font-weight: 600;
                padding: 6px;
            }

            QPushButton {
                border: 1px solid #d4c3ab;
                border-radius: 9px;
                padding: 7px 10px;
                text-align: left;
                background-color: #fffdf8;
                color: #3f2f22;
                font-weight: 500;
            }

            QPushButton:hover {
                background-color: #f1e7d7;
                border-color: #bda889;
            }

            QPushButton#reportButton,
            QPushButton#addMinutesButton,
            QPushButton#clearButton,
            QPushButton#exitButton {
                text-align: center;
                font-weight: 600;
            }

            QPushButton#reportButton {
                background-color: #e5f0ff;
                border-color: #b7cde8;
                color: #1f456e;
            }

            QPushButton#addMinutesButton {
                background-color: #e6f5ea;
                border-color: #a9cfb4;
                color: #245334;
            }

            QPushButton#clearButton {
                background-color: #f4efe6;
                border-color: #d4c3ab;
                color: #5f4a37;
            }

            QPushButton#exitButton {
                background-color: #ffe8e1;
                border-color: #e6b8aa;
                color: #7d3020;
            }
        """)

        root_layout = QVBoxLayout()
        root_layout.setSpacing(0)
        root_layout.setContentsMargins(10, 10, 10, 10)

        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        title_label = QLabel("Time Tracker")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        subtitle_label = QLabel("Drag this window to move it")
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle_label)

        self.status_label = QLabel("No task selected")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(8)

        self.report_button = QPushButton("Open Reports")
        self.report_button.setObjectName("reportButton")
        self.report_button.setCursor(Qt.PointingHandCursor)
        self.report_button.clicked.connect(self.open_reports)
        actions_layout.addWidget(self.report_button)

        self.add_minutes_button = QPushButton("Add Minutes")
        self.add_minutes_button.setObjectName("addMinutesButton")
        self.add_minutes_button.setCursor(Qt.PointingHandCursor)
        self.add_minutes_button.clicked.connect(self.handle_add_minutes)
        actions_layout.addWidget(self.add_minutes_button)

        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("clearButton")
        self.clear_button.setCursor(Qt.PointingHandCursor)
        self.clear_button.clicked.connect(self.handle_clear_selection)
        actions_layout.addWidget(self.clear_button)

        layout.addLayout(actions_layout)

        for task in TASKS:
            btn = QPushButton(task)
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, t=task: self.handle_task_click(t))
            btn.setStyleSheet(self.default_button_style())
            layout.addWidget(btn)
            self.buttons[task] = btn

        self.exit_button = QPushButton("Exit")
        self.exit_button.setObjectName("exitButton")
        self.exit_button.setCursor(Qt.PointingHandCursor)
        self.exit_button.clicked.connect(self.close_app)
        layout.addWidget(self.exit_button)

        card.setLayout(layout)
        root_layout.addWidget(card)
        self.setLayout(root_layout)
        self.resize(320, 460)

    def handle_task_click(self, task_name: str):
        print("CLICK:", task_name)

        self.tracking_controller.start_task(task_name)
        self.sleep_monitor.mark_alive()
        self.render_state()

        sessions = self.tracking_controller.get_sessions()

        print("---- SESSIONS ----")
        for s in sessions:
            print(
                s.task_name,
                s.start_time,
                s.end_time,
                s.duration_seconds
            )

    def handle_clear_selection(self):
        self.tracking_controller.clear_selection()
        self.sleep_monitor.mark_alive()
        self.render_state()

    def handle_add_minutes(self):
        task_name, accepted_task = QInputDialog.getItem(
            self,
            "Add Minutes",
            "Task:",
            TASKS,
            0,
            False,
        )

        if not accepted_task:
            return

        minutes, accepted_minutes = QInputDialog.getInt(
            self,
            "Add Minutes",
            "Minutes:",
            15,
            1,
            720,
            1,
        )

        if not accepted_minutes:
            return

        try:
            self.tracking_controller.add_manual_minutes(task_name, minutes)
            self.render_state()
        except ValueError as error:
            QMessageBox.warning(self, "Cannot add minutes", str(error))

    def handle_monitor_tick(self):
        state = self.tracking_controller.get_state()
        did_sleep = self.sleep_monitor.did_system_sleep()

        if state.status == TrackingStatus.TRACKING_ACTIVE:
            if did_sleep:
                self.tracking_controller.pause_for_sleep()
            elif self.idle_monitor.should_pause_for_idle():
                self.tracking_controller.pause_for_idle()

        self.render_state()

    def render_state(self):
        state = self.tracking_controller.get_state()

        totals = self.tracking_controller.get_today_totals()

        for task_name, button in self.buttons.items():
            button.setChecked(False)
            button.setStyleSheet(self.default_button_style())

            seconds = totals.get(task_name, 0)
            label = f"{task_name}    {format_duration(seconds)}"
            button.setText(label)

        if state.status == TrackingStatus.NO_TASK_SELECTED:
            self.status_label.setText("No task selected")

        elif state.status == TrackingStatus.TRACKING_ACTIVE:
            self.status_label.setText(f"Active: {state.active_task}")

            if state.active_task in self.buttons:
                active_button = self.buttons[state.active_task]
                active_button.setChecked(True)
                active_button.setStyleSheet(self.active_button_style())

        elif state.status == TrackingStatus.PAUSED_IDLE:
            self.status_label.setText("Paused: idle")

        elif state.status == TrackingStatus.PAUSED_SLEEP:
            self.status_label.setText("Paused: system sleep")

    def default_button_style(self):
        return """
            QPushButton {
                background-color: #fffdf8;
                color: #3f2f22;
                border: 1px solid #d4c3ab;
                border-radius: 9px;
                padding: 7px 10px;
                text-align: left;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #f1e7d7;
                border-color: #bda889;
            }
        """

    def active_button_style(self):
        return """
            QPushButton {
                background-color: #d8f0de;
                border: 1px solid #89bb96;
                color: #245334;
                border-radius: 9px;
                padding: 7px 10px;
                text-align: left;
                font-weight: 700;
            }
        """

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )
            event.accept()

    def open_reports(self):
        if self.report_window is not None:
            self.report_window.show()
            self.report_window.raise_()
            self.report_window.activateWindow()
            return

        reporting_controller = ReportingController(
            self.tracking_controller.session_repository
        )

        self.report_window = ReportWindow(reporting_controller)
        self.report_window.destroyed.connect(self._on_report_window_destroyed)
        self.report_window.show()

    def _on_report_window_destroyed(self):
        self.report_window = None

    def close_app(self):
        print("EXIT CLICKED")
        self.tracking_controller.clear_selection()
        print("AFTER CLEAR")
        QApplication.quit()