"""Placeholder Settings and History views for Phase 1 navigation."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget


def _make_info_card(title: str, subtitle: str, status: str) -> QFrame:
    """Create a glassmorphic info card for Phase 1 placeholder views."""
    card = QFrame()
    card.setStyleSheet(
        "QFrame { background: rgba(16, 28, 58, 0.70); "
        "border: 1px solid rgba(0, 212, 255, 0.20); border-radius: 12px; }"
    )
    layout = QVBoxLayout(card)
    layout.setContentsMargins(16, 14, 16, 14)
    layout.setSpacing(6)

    title_lbl = QLabel(title)
    title_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #EAF4FF; border: none;")

    sub_lbl = QLabel(subtitle)
    sub_lbl.setWordWrap(True)
    sub_lbl.setStyleSheet("font-size: 12px; color: #93B0D4; border: none;")

    status_lbl = QLabel(status)
    status_lbl.setStyleSheet(
        "font-size: 11px; font-weight: 600; color: #00D4FF; border: none; padding-top: 4px;"
    )

    layout.addWidget(title_lbl)
    layout.addWidget(sub_lbl)
    layout.addWidget(status_lbl)
    layout.addStretch()
    return card


class SettingsView(QFrame):
    """Phase 1 Settings view outlining upcoming configuration sections."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("GlassPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(16)

        title = QLabel("Settings")
        title.setObjectName("SectionTitle")
        subtitle = QLabel(
            "Phase 1 Foundation UI — configuration controls will be activated in Phases 2–8."
        )
        subtitle.setObjectName("MutedLabel")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        grid = QGridLayout()
        grid.setSpacing(14)
        grid.addWidget(
            _make_info_card(
                "General & Windows Integration",
                "Startup with Windows, system tray background mode, and single-instance lock.",
                "Scheduled: Phase 8",
            ),
            0,
            0,
        )
        grid.addWidget(
            _make_info_card(
                "Local AI Brain (Ollama)",
                "Quantized Qwen model selection, idle unload timeout, and memory lifecycle.",
                "Scheduled: Phase 2",
            ),
            0,
            1,
        )
        grid.addWidget(
            _make_info_card(
                "Voice & Wake-Word",
                "Offline 'Hey ASTHA' wake-word detection, microphone selection, and Piper TTS.",
                "Scheduled: Phases 3 & 4",
            ),
            1,
            0,
        )
        grid.addWidget(
            _make_info_card(
                "Privacy & Permissions",
                "Approved folders, action confirmation rules, and local SQLite memory controls.",
                "Scheduled: Phases 5 & 6",
            ),
            1,
            1,
        )

        layout.addLayout(grid)
        layout.addStretch()


class HistoryView(QFrame):
    """Phase 1 History view placeholder."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("GlassPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        title = QLabel("Conversation History & Memory")
        title.setObjectName("SectionTitle")

        desc = QLabel(
            "Local SQLite conversation history and personal memory inspection will be "
            "implemented in Phase 6 (Personal Memory)."
        )
        desc.setWordWrap(True)
        desc.setObjectName("MutedLabel")

        empty_card = _make_info_card(
            "No Persisted History Yet",
            "In Phase 1, conversations remain in-memory during the current session only. "
            "No data is sent to any external server.",
            "Offline-Only • Local Storage Ready",
        )

        layout.addWidget(title)
        layout.addWidget(desc)
        layout.addWidget(empty_card, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addStretch()
