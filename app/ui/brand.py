from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QWidget


class TrackerLogo(QWidget):
    """Small scalable metallic mark used in Tracker window headers."""

    def __init__(self, parent=None, size: int = 44):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        side = min(self.width(), self.height()) - 4
        bounds = QRectF(2, 2, side, side)

        path = QPainterPath()
        path.moveTo(bounds.center().x(), bounds.top())
        path.lineTo(bounds.right() - 5, bounds.top() + 7)
        path.lineTo(bounds.right(), bounds.center().y())
        path.lineTo(bounds.right() - 7, bounds.bottom() - 4)
        path.lineTo(bounds.center().x(), bounds.bottom())
        path.lineTo(bounds.left() + 7, bounds.bottom() - 4)
        path.lineTo(bounds.left(), bounds.center().y())
        path.lineTo(bounds.left() + 5, bounds.top() + 7)
        path.closeSubpath()

        metal = QLinearGradient(bounds.topLeft(), bounds.bottomRight())
        metal.setColorAt(0.0, QColor("#f7f9fb"))
        metal.setColorAt(0.28, QColor("#aeb6c1"))
        metal.setColorAt(0.52, QColor("#4f5966"))
        metal.setColorAt(0.74, QColor("#cbd1d8"))
        metal.setColorAt(1.0, QColor("#68727e"))
        painter.setBrush(metal)
        painter.setPen(QPen(QColor("#e5e9ed"), 1.2))
        painter.drawPath(path)

        inner = QRectF(bounds.left() + 6, bounds.top() + 6,
                       bounds.width() - 12, bounds.height() - 12)
        painter.setBrush(QColor("#11161c"))
        painter.setPen(QPen(QColor("#303a44"), 1))
        painter.drawEllipse(inner)

        accent = QLinearGradient(QPointF(inner.left(), inner.top()),
                                 QPointF(inner.right(), inner.bottom()))
        accent.setColorAt(0.0, QColor("#a8f0e6"))
        accent.setColorAt(1.0, QColor("#31a99a"))
        painter.setPen(QPen(QBrush(accent), 2.2, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(inner.adjusted(4, 4, -4, -4), 35 * 16, 250 * 16)

        font = QFont("Avenir Next", max(10, int(side * 0.30)))
        font.setWeight(QFont.Bold)
        painter.setFont(font)
        painter.setPen(QColor("#f4f7f9"))
        painter.drawText(inner, Qt.AlignCenter, "T")
