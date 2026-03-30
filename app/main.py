import sys
from PySide6.QtWidgets import QApplication

from app.application.tracking_controller import TrackingController
from app.ui.overlay_window import OverlayWindow


def main():
    app = QApplication(sys.argv)

    tracking_controller = TrackingController()
    window = OverlayWindow(tracking_controller=tracking_controller)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()