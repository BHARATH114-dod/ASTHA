"""Conversation panel widget for ASTHA."""

from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class MessageBubble(QFrame):
    """Single chat message bubble styled by sender role."""

    def __init__(self, sender: str, text: str, timestamp: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        is_user = sender.lower() == "user"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 9, 12, 9)
        layout.setSpacing(4)

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        role_label = QLabel("YOU" if is_user else "ASTHA")
        role_label.setStyleSheet(
            "font-size: 10px; font-weight: 700; letter-spacing: 1px; "
            f"color: {'#7DD3FC' if is_user else '#00D4FF'};"
        )
        time_label = QLabel(timestamp)
        time_label.setStyleSheet("font-size: 10px; color: #5B7499;")
        header_row.addWidget(role_label)
        header_row.addStretch()
        header_row.addWidget(time_label)

        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setStyleSheet("font-size: 13px; color: #EAF4FF; line-height: 1.4;")

        layout.addLayout(header_row)
        layout.addWidget(body)

        bg = "rgba(0, 123, 255, 0.16)" if is_user else "rgba(16, 28, 58, 0.85)"
        border = "rgba(56, 189, 248, 0.35)" if is_user else "rgba(0, 212, 255, 0.22)"
        self.setStyleSheet(
            f"QFrame {{ background: {bg}; border: 1px solid {border}; border-radius: 12px; }}"
        )


class ChatPanel(QFrame):
    """Scrollable conversation panel displaying user and ASTHA messages."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("GlassPanel")
        self._messages: list[tuple[str, str, str]] = []

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(14, 14, 14, 14)
        root_layout.setSpacing(10)

        header = QLabel("CONVERSATION")
        header.setStyleSheet(
            "font-size: 11px; font-weight: 700; letter-spacing: 1.8px; color: #93B0D4;"
        )
        root_layout.addWidget(header)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._container = QWidget()
        self._messages_layout = QVBoxLayout(self._container)
        self._messages_layout.setContentsMargins(2, 2, 6, 2)
        self._messages_layout.setSpacing(10)
        self._messages_layout.addStretch()

        self._scroll.setWidget(self._container)
        root_layout.addWidget(self._scroll)

    @property
    def message_count(self) -> int:
        """Return number of messages currently in the panel."""
        return len(self._messages)

    def add_message(self, sender: str, text: str) -> None:
        """Append a message bubble and scroll to the bottom."""
        cleaned = text.strip()
        if not cleaned:
            return

        timestamp = datetime.now().strftime("%H:%M")
        self._messages.append((sender, cleaned, timestamp))

        bubble = MessageBubble(sender, cleaned, timestamp, self._container)
        insert_index = max(0, self._messages_layout.count() - 1)
        self._messages_layout.insertWidget(insert_index, bubble)

        QTimer.singleShot(20, self._scroll_to_bottom)

    def clear_messages(self) -> None:
        """Remove all message bubbles from the conversation panel."""
        self._messages.clear()
        while self._messages_layout.count() > 1:
            item = self._messages_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _scroll_to_bottom(self) -> None:
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())
