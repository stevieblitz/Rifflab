"""Compact Qt guitar-fretboard panel for RiffLab (standard tuning)."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QBrush
from PySide6.QtWidgets import QWidget
from guitar_chords import voicing


class GuitarChordDiagram(QWidget):
    """Shows an actual playable voicing, without a network dependency."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._chord = "—"
        self.setMinimumHeight(218)
        self.setMaximumHeight(285)
        self.setToolTip("Standard tuning (E A D G B E). X = mute, O = open.")

    def set_chord(self, label):
        label = str(label or "—")
        if label == self._chord:
            return
        self._chord = label
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        width, height = self.width(), self.height()
        painter.fillRect(self.rect(), QColor("#111c29"))
        painter.setPen(QColor("#eaf5fe"))
        f = QFont("Segoe UI", 19, QFont.DemiBold)
        painter.setFont(f)
        painter.drawText(0, 6, width, 34, Qt.AlignCenter, self._chord)
        pattern = voicing(self._chord)
        if pattern is None:
            painter.setFont(QFont("Segoe UI", 10))
            painter.setPen(QColor("#9cb8c9"))
            painter.drawText(12, 72, width-24, 80, Qt.TextWordWrap | Qt.AlignCenter,
                             "Geen standaard akkoorddiagram voor deze noot.\n"
                             "Kies Chords AI of een ander akkoord.")
            painter.end()
            return

        spacing = min(36., max(21., (width-68.) / 5.))
        x0 = (width - spacing*5.) / 2.
        y0, fret_height = 81., min(29., (height-104.) / 5.)
        positive = [n for n in pattern if n > 0]
        first_fret = max(1, min(positive)) if positive and max(positive) > 5 else 1

        # Nut is thick only when the chart begins at the first fret.
        for fret in range(6):
            painter.setPen(QPen(QColor("#8da8b9"), 3 if fret == 0 and first_fret == 1 else 1))
            yy = y0 + fret*fret_height
            painter.drawLine(int(x0), int(yy), int(x0+5*spacing), int(yy))
        for string in range(6):
            painter.setPen(QPen(QColor("#537084"), 1.2))
            xx = x0+string*spacing
            painter.drawLine(int(xx), int(y0), int(xx), int(y0+5*fret_height))

        f = QFont("Segoe UI", 10, QFont.Medium)
        painter.setFont(f)
        painter.setPen(QColor("#8cb3cd"))
        if first_fret > 1:
            painter.drawText(int(x0-32), int(y0+fret_height*.9), 28, 20,
                             Qt.AlignRight, str(first_fret))
        for string, fret in enumerate(pattern):
            x = x0+string*spacing
            if fret <= 0:
                painter.setPen(QColor("#9bb5c7") if fret == 0 else QColor("#73899c"))
                painter.drawText(int(x-11), int(y0-27), 22, 23, Qt.AlignCenter,
                                 "O" if fret == 0 else "×")
                continue
            row = fret-first_fret
            if row < 0 or row >= 5:
                continue
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor("#7bd6ff")))
            painter.drawEllipse(int(x-8), int(y0+row*fret_height+fret_height/2-8), 16, 16)
        painter.setFont(QFont("Segoe UI", 9))
        painter.setPen(QColor("#8eaec2"))
        painter.drawText(0, int(y0+5*fret_height+7), width, 22, Qt.AlignCenter,
                         "E   A   D   G   B   E  ·  Standard")
        painter.end()
