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
    QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt, QPoint, QTimer
from PySide6.QtGui import QColor

from app.application.tracking_controller import TrackingController
from app.domain.tracking_state import TrackingStatus
from app.application.reporting_controller import ReportingController
from app.ui.report_window import ReportWindow
from app.ui.formatters import format_duration
from app.services.idle_monitor import IdleMonitor
from app.services.sleep_monitor import SleepMonitor
from app.ui.brand import TrackerLogo


TASKS = [
    "Catholic International University",
    "IA para educar",
    "Hispanic Welth",
    "Future Mind Institute",
    "PhD",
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
                color: #e6eaee;
                font-family: 'Avenir Next';
                font-size: 12px;
            }

            QFrame#card {
                background-color: #171c22;
                border: 1px solid #4b555f;
                border-radius: 18px;
            }

            QLabel#titleLabel {
                color: #f4f6f8;
                font-size: 18px;
                font-weight: 700;
            }

            QLabel#subtitleLabel {
                color: #929ca6;
                font-size: 11px;
            }

            QLabel#statusLabel {
                background-color: #20272e;
                border: 1px solid #58636e;
                border-radius: 10px;
                color: #a8f0e6;
                font-size: 12px;
                font-weight: 600;
                padding: 8px;
            }

            QPushButton {
                border: 1px solid #46505a;
                border-radius: 10px;
                padding: 8px 10px;
                text-align: left;
                background-color: #242b32;
                color: #dce1e5;
                font-weight: 500;
            }

            QPushButton:hover {
                background-color: #303840;
                border-color: #7d8994;
            }

            QPushButton#reportButton,
            QPushButton#addMinutesButton,
            QPushButton#clearButton,
            QPushButton#exitButton {
                text-align: center;
                font-weight: 600;
            }

            QPushButton#reportButton {
                background-color: #2c343c;
                border-color: #697580;
                color: #eef1f3;
            }

            QPushButton#addMinutesButton {
                background-color: #173b38;
                border-color: #31877d;
                color: #a8f0e6;
            }

            QPushButton#clearButton {
                background-color: #30353a;
                border-color: #646e77;
                color: #cbd1d6;
            }

            QPushButton#exitButton {
                background-color: #342528;
                border-color: #75474d;
                color: #e9b7bc;
            }
        """)

        root_layout = QVBoxLayout()
        root_layout.setSpacing(0)
        root_layout.setContentsMargins(10, 10, 10, 10)

        card = QFrame()
        card.setObjectName("card")
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(28)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(0, 0, 0, 145))
        card.setGraphicsEffect(shadow)
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)

        heading_layout = QVBoxLayout()
        heading_layout.setSpacing(1)
        title_label = QLabel("TIME TRACKER")
        title_label.setObjectName("titleLabel")
        heading_layout.addWidget(title_label)

        subtitle_label = QLabel("FOCUS • MEASURE • IMPROVE")
        subtitle_label.setObjectName("subtitleLabel")
        heading_layout.addWidget(subtitle_label)
        header_layout.addLayout(heading_layout, 1)
        header_layout.addWidget(TrackerLogo(size=46), 0, Qt.AlignTop | Qt.AlignRight)
        layout.addLayout(header_layout)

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
        self.resize(340, 490)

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
                background-color: #242b32;
                color: #dce1e5;
                border: 1px solid #46505a;
                border-radius: 10px;
                padding: 8px 10px;
                text-align: left;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #303840;
                border-color: #7d8994;
            }
        """

    def active_button_style(self):
        return """
            QPushButton {
                background-color: #17443f;
                border: 1px solid #43b8aa;
                color: #c3fff6;
                border-radius: 10px;
                padding: 8px 10px;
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
