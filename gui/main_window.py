"""Main desktop window for ASTHA."""

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QCloseEvent, QMouseEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from config.settings import SETTINGS
from core.assistant import AssistantController
from gui.chat_panel import ChatPanel
from gui.orb import AIOrbWidget, OrbState
from gui.settings_panel import HistoryView, SettingsView
from gui.styles import build_stylesheet


class AsthaMainWindow(QMainWindow):
    """Native PySide6 main window for ASTHA."""

    def __init__(self, assistant: AssistantController | None = None) -> None:
        super().__init__()
        self._drag_offset: QPoint | None = None
        self._is_listening = False
        self._assistant = assistant or AssistantController(parent=self)

        self.setWindowTitle(f"{SETTINGS.app_name} — {SETTINGS.app_subtitle}")
        self.resize(SETTINGS.window_width, SETTINGS.window_height)
        self.setMinimumSize(SETTINGS.min_window_width, SETTINGS.min_window_height)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet(build_stylesheet())

        self._build_ui()
        self._connect_signals()
        self._seed_welcome_message()
        self._assistant.check_health()

    def _build_ui(self) -> None:
        outer = QWidget()
        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(8, 8, 8, 8)

        self._root = QFrame()
        self._root.setObjectName("RootContainer")
        root_layout = QVBoxLayout(self._root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_title_bar())

        content_wrap = QWidget()
        content_layout = QVBoxLayout(content_wrap)
        content_layout.setContentsMargins(18, 16, 18, 18)
        content_layout.setSpacing(14)

        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_assistant_page())
        self._history_view = HistoryView()
        self._settings_view = SettingsView()
        self._stack.addWidget(self._history_view)
        self._stack.addWidget(self._settings_view)

        content_layout.addWidget(self._stack)
        root_layout.addWidget(content_wrap)

        outer_layout.addWidget(self._root)
        self.setCentralWidget(outer)

    def _build_title_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("TitleBar")
        bar.setFixedHeight(54)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(18, 0, 12, 0)
        layout.setSpacing(12)

        brand_col = QVBoxLayout()
        brand_col.setSpacing(0)
        brand_col.setContentsMargins(0, 8, 0, 8)

        title = QLabel(SETTINGS.app_name)
        title.setObjectName("BrandTitle")
        subtitle = QLabel("OFFLINE PERSONAL AI")
        subtitle.setObjectName("BrandSubtitle")
        brand_col.addWidget(title)
        brand_col.addWidget(subtitle)

        self._status_pill = QLabel("STANDBY")
        self._status_pill.setObjectName("StatusPill")

        self._model_pill = QLabel(f"{SETTINGS.default_model} • Checking...")
        self._model_pill.setObjectName("StatusPill")

        self._nav_assistant = self._make_nav_button("Assistant", active=True)
        self._nav_history = self._make_nav_button("History", active=False)
        self._nav_settings = self._make_nav_button("Settings", active=False)

        self._btn_min = QPushButton("—")
        self._btn_min.setProperty("class", "WindowControl")
        self._btn_min.setToolTip("Minimize")

        self._btn_max = QPushButton("□")
        self._btn_max.setProperty("class", "WindowControl")
        self._btn_max.setToolTip("Maximize / Restore")

        self._btn_close = QPushButton("✕")
        self._btn_close.setObjectName("CloseButton")
        self._btn_close.setProperty("class", "WindowControl")
        self._btn_close.setToolTip("Close")

        layout.addLayout(brand_col)
        layout.addWidget(self._status_pill)
        layout.addWidget(self._model_pill)
        layout.addStretch()
        layout.addWidget(self._nav_assistant)
        layout.addWidget(self._nav_history)
        layout.addWidget(self._nav_settings)
        layout.addSpacing(12)
        layout.addWidget(self._btn_min)
        layout.addWidget(self._btn_max)
        layout.addWidget(self._btn_close)

        return bar

    @staticmethod
    def _make_nav_button(label: str, active: bool) -> QPushButton:
        btn = QPushButton(label)
        btn.setProperty("class", "NavButton")
        btn.setProperty("active", "true" if active else "false")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    def _build_assistant_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        main_row = QHBoxLayout()
        main_row.setSpacing(16)

        # Left/Center: Orb + State preview bar
        orb_panel = QFrame()
        orb_panel.setObjectName("GlassPanel")
        orb_layout = QVBoxLayout(orb_panel)
        orb_layout.setContentsMargins(16, 16, 16, 14)
        orb_layout.setSpacing(10)

        self.orb = AIOrbWidget()
        orb_layout.addWidget(self.orb, stretch=1)

        state_row = QHBoxLayout()
        state_row.setSpacing(6)
        state_row.addStretch()
        self._state_buttons: dict[OrbState, QPushButton] = {}
        for state in OrbState:
            btn = QPushButton(state.value.capitalize())
            btn.setProperty("class", "NavButton")
            btn.setProperty("active", "true" if state == OrbState.STANDBY else "false")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked=False, s=state: self.set_orb_state(s))
            self._state_buttons[state] = btn
            state_row.addWidget(btn)
        state_row.addStretch()
        orb_layout.addLayout(state_row)

        # Right: Conversation panel
        self.chat_panel = ChatPanel()

        main_row.addWidget(orb_panel, stretch=5)
        main_row.addWidget(self.chat_panel, stretch=4)
        layout.addLayout(main_row, stretch=1)

        # Bottom input bar
        input_bar = QFrame()
        input_bar.setObjectName("GlassPanel")
        input_layout = QHBoxLayout(input_bar)
        input_layout.setContentsMargins(12, 10, 12, 10)
        input_layout.setSpacing(10)

        self.mic_button = QPushButton("Mic: Off")
        self.mic_button.setObjectName("MicButton")
        self.mic_button.setProperty("listening", "false")
        self.mic_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.message_input = QLineEdit()
        self.message_input.setObjectName("MessageInput")
        self.message_input.setPlaceholderText("Ask ASTHA anything...")

        self.send_button = QPushButton("Send")
        self.send_button.setObjectName("SendButton")
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)

        input_layout.addWidget(self.mic_button)
        input_layout.addWidget(self.message_input, stretch=1)
        input_layout.addWidget(self.send_button)

        layout.addWidget(input_bar)
        return page

    def _connect_signals(self) -> None:
        self._btn_min.clicked.connect(self.showMinimized)
        self._btn_max.clicked.connect(self._toggle_maximize)
        self._btn_close.clicked.connect(self.close)

        self._nav_assistant.clicked.connect(lambda: self.navigate_to(0))
        self._nav_history.clicked.connect(lambda: self.navigate_to(1))
        self._nav_settings.clicked.connect(lambda: self.navigate_to(2))

        self.mic_button.clicked.connect(self.toggle_listening)
        self.send_button.clicked.connect(self.submit_text_message)
        self.message_input.returnPressed.connect(self.submit_text_message)

        self._assistant.response_ready.connect(self._on_assistant_response)
        self._assistant.error_occurred.connect(self._on_assistant_error)
        self._assistant.state_changed.connect(self._on_assistant_state)
        self._assistant.model_status_changed.connect(self._model_pill.setText)

    def _seed_welcome_message(self) -> None:
        self.chat_panel.add_message(
            "ASTHA",
            f"ASTHA Local AI Brain is active (model: {SETTINGS.default_model}). "
            "Ask me a question, or ask for help with code.",
        )

    def navigate_to(self, index: int) -> None:
        """Switch between Assistant (0), History (1), and Settings (2) views."""
        self._stack.setCurrentIndex(index)
        nav_buttons = [self._nav_assistant, self._nav_history, self._nav_settings]
        for idx, btn in enumerate(nav_buttons):
            btn.setProperty("active", "true" if idx == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def set_orb_state(self, state: OrbState) -> None:
        """Update orb state, state preview buttons, and header status pill."""
        self.orb.set_state(state)
        self._status_pill.setText(state.value.upper())
        self._is_listening = state == OrbState.LISTENING
        self.mic_button.setText("Mic: Listening" if self._is_listening else "Mic: Off")
        self.mic_button.setProperty("listening", "true" if self._is_listening else "false")
        self.mic_button.style().unpolish(self.mic_button)
        self.mic_button.style().polish(self.mic_button)

        for btn_state, btn in self._state_buttons.items():
            btn.setProperty("active", "true" if btn_state == state else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def toggle_listening(self) -> None:
        """Toggle listening preview state (voice capture connects in Phase 3)."""
        next_state = OrbState.STANDBY if self._is_listening else OrbState.LISTENING
        self.set_orb_state(next_state)

    def submit_text_message(self) -> None:
        """Submit user input to the local AI assistant without blocking the GUI."""
        text = self.message_input.text().strip()
        if not text or self._assistant.is_busy:
            return

        self.message_input.clear()
        self.chat_panel.add_message("user", text)
        self._set_input_busy(True)
        if not self._assistant.send_message(text):
            self._set_input_busy(False)

    def _set_input_busy(self, busy: bool) -> None:
        self.send_button.setEnabled(not busy)
        self.message_input.setEnabled(not busy)
        self.message_input.setPlaceholderText(
            "ASTHA is thinking..." if busy else "Ask ASTHA anything..."
        )

    def _on_assistant_state(self, state_name: str) -> None:
        try:
            self.set_orb_state(OrbState(state_name))
        except ValueError:
            pass

    def _on_assistant_response(self, reply: str) -> None:
        self._set_input_busy(False)
        self.chat_panel.add_message("ASTHA", reply)
        self.message_input.setFocus()

    def _on_assistant_error(self, error_text: str) -> None:
        self._set_input_busy(False)
        self.chat_panel.add_message("ASTHA", f"[AI Error] {error_text}")
        self.message_input.setFocus()

    def _toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def closeEvent(self, event: QCloseEvent) -> None:  # type: ignore[override]
        """Cleanly shut down background AI worker threads on window close."""
        self._assistant.shutdown()
        super().closeEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # type: ignore[override]
        """Allow dragging the frameless window from the top title area."""
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() <= 62:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # type: ignore[override]
        if self._drag_offset is not None and not self.isMaximized():
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # type: ignore[override]
        self._drag_offset = None
        super().mouseReleaseEvent(event)
