"""Animated futuristic AI Orb widget for ASTHA."""

import math
from enum import Enum

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QConicalGradient, QFont, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QSizePolicy, QWidget

from config.settings import SETTINGS


class OrbState(str, Enum):
    """Visual states for the central AI orb."""

    STANDBY = "standby"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"
    ERROR = "error"


STATE_LABELS: dict[OrbState, str] = {
    OrbState.STANDBY: "STANDBY • READY",
    OrbState.LISTENING: "LISTENING...",
    OrbState.PROCESSING: "PROCESSING...",
    OrbState.SPEAKING: "SPEAKING",
    OrbState.ERROR: "SYSTEM ERROR",
}


class AIOrbWidget(QWidget):
    """Custom-painted, resource-efficient animated AI orb."""

    state_changed = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._state: OrbState = OrbState.STANDBY
        self._phase: float = 0.0
        self._voice_level: float = 0.35

        self.setMinimumSize(260, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self._timer = QTimer(self)
        interval_ms = max(16, int(1000 / SETTINGS.orb_fps))
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self._advance_animation)
        self._timer.start()

    @property
    def state(self) -> OrbState:
        """Return the current orb state."""
        return self._state

    def set_state(self, state: str | OrbState) -> None:
        """Update the orb animation state."""
        new_state = OrbState(state) if not isinstance(state, OrbState) else state
        if new_state == self._state:
            return
        self._state = new_state
        self.state_changed.emit(new_state.value)
        self.update()

    def set_voice_level(self, level: float) -> None:
        """Set normalized voice amplitude (0.0 to 1.0) for speaking/listening."""
        self._voice_level = max(0.0, min(1.0, float(level)))

    def showEvent(self, event) -> None:  # type: ignore[override]
        """Resume animation timer when visible."""
        if not self._timer.isActive():
            self._timer.start()
        super().showEvent(event)

    def hideEvent(self, event) -> None:  # type: ignore[override]
        """Pause animation timer when hidden to save CPU and battery."""
        if self._timer.isActive():
            self._timer.stop()
        super().hideEvent(event)

    def _advance_animation(self) -> None:
        """Increment animation phase according to the active state."""
        step_by_state = {
            OrbState.STANDBY: 0.035,
            OrbState.LISTENING: 0.075,
            OrbState.PROCESSING: 0.105,
            OrbState.SPEAKING: 0.125,
            OrbState.ERROR: 0.065,
        }
        self._phase = (self._phase + step_by_state[self._state]) % (math.tau * 100)
        self.update()

    def _palette_for_state(self) -> tuple[QColor, QColor, QColor]:
        """Return (core_color, mid_color, glow_color) for the current state."""
        if self._state == OrbState.ERROR:
            return (
                QColor(255, 110, 130),
                QColor(235, 55, 85),
                QColor(255, 77, 109, 130),
            )
        if self._state == OrbState.PROCESSING:
            return (
                QColor(140, 240, 255),
                QColor(30, 144, 255),
                QColor(56, 189, 248, 150),
            )
        if self._state == OrbState.SPEAKING:
            return (
                QColor(175, 250, 255),
                QColor(0, 212, 255),
                QColor(0, 212, 255, 170),
            )
        if self._state == OrbState.LISTENING:
            return (
                QColor(150, 248, 255),
                QColor(0, 195, 255),
                QColor(0, 212, 255, 165),
            )
        return (
            QColor(115, 225, 255),
            QColor(0, 128, 255),
            QColor(0, 180, 255, 115),
        )

    def paintEvent(self, event) -> None:  # type: ignore[override]
        """Render the orb, reactive rings, and state label."""
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        width = self.width()
        height = self.height()
        center = QPointF(width / 2.0, height / 2.0 - 12.0)
        base_radius = min(width, height) * 0.25

        core_color, mid_color, glow_color = self._palette_for_state()
        pulse = math.sin(self._phase)

        # 1. Outer ambient aura
        aura_radius = base_radius * (1.75 + 0.08 * pulse)
        aura = QRadialGradient(center, aura_radius)
        aura_center = QColor(glow_color)
        aura_center.setAlpha(75 if self._state == OrbState.STANDBY else 115)
        aura.setColorAt(0.0, aura_center)
        aura.setColorAt(0.55, QColor(glow_color.red(), glow_color.green(), glow_color.blue(), 28))
        aura.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(aura)
        painter.drawEllipse(center, aura_radius, aura_radius)

        # 2. State-specific outer rings
        if self._state == OrbState.LISTENING:
            for idx in range(3):
                wave_progress = ((self._phase * 0.35) + idx * 0.33) % 1.0
                ring_r = base_radius * (1.05 + wave_progress * 0.72)
                alpha = int((1.0 - wave_progress) * 165)
                pen = QPen(QColor(0, 212, 255, alpha), 2.0)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(center, ring_r, ring_r)

        elif self._state == OrbState.PROCESSING:
            arc_rect = QRectF(
                center.x() - base_radius * 1.28,
                center.y() - base_radius * 1.28,
                base_radius * 2.56,
                base_radius * 2.56,
            )
            angle_deg = (self._phase * 57.3) % 360.0
            conical = QConicalGradient(center, -angle_deg)
            conical.setColorAt(0.0, QColor(0, 212, 255, 230))
            conical.setColorAt(0.35, QColor(0, 123, 255, 110))
            conical.setColorAt(0.7, QColor(0, 212, 255, 0))
            conical.setColorAt(1.0, QColor(0, 212, 255, 230))
            painter.setPen(QPen(conical, 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(arc_rect, int(angle_deg * 16), 210 * 16)

        elif self._state == OrbState.SPEAKING:
            for idx in range(2):
                mod = math.sin(self._phase * (1.8 + idx * 0.7)) * 0.14 * (0.5 + self._voice_level)
                ring_r = base_radius * (1.16 + idx * 0.18 + mod)
                alpha = 175 - idx * 65
                painter.setPen(QPen(QColor(0, 230, 255, alpha), 2.2))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(center, ring_r, ring_r)

        elif self._state == OrbState.ERROR:
            ring_r = base_radius * (1.15 + 0.08 * pulse)
            painter.setPen(QPen(QColor(255, 77, 109, 190), 2.5))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, ring_r, ring_r)

        # 3. Main glowing sphere
        scale = 1.0 + (0.045 * pulse if self._state != OrbState.SPEAKING else 0.08 * pulse)
        orb_r = base_radius * scale

        sphere_grad = QRadialGradient(
            QPointF(center.x() - orb_r * 0.25, center.y() - orb_r * 0.28),
            orb_r * 1.25,
        )
        sphere_grad.setColorAt(0.0, QColor(235, 252, 255, 245))
        sphere_grad.setColorAt(0.28, core_color)
        sphere_grad.setColorAt(0.72, mid_color)
        sphere_grad.setColorAt(1.0, QColor(6, 16, 40, 235))

        painter.setPen(QPen(QColor(core_color.red(), core_color.green(), core_color.blue(), 170), 1.6))
        painter.setBrush(sphere_grad)
        painter.drawEllipse(center, orb_r, orb_r)

        # 4. Inner orbital ring
        inner_r = orb_r * 0.72
        painter.setPen(QPen(QColor(255, 255, 255, 45), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center, inner_r, inner_r)

        # 5. State caption below the orb
        label_rect = QRectF(0, center.y() + base_radius * 1.48, width, 28)
        painter.setPen(QColor(180, 226, 255, 220) if self._state != OrbState.ERROR else QColor(255, 130, 150))
        font = QFont("Segoe UI Variable", 10, QFont.Weight.DemiBold)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2.0)
        painter.setFont(font)
        painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, STATE_LABELS[self._state])
