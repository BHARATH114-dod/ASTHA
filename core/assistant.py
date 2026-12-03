"""Assistant controller managing conversation context and non-blocking AI inference."""

from __future__ import annotations

from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot

from config.settings import SETTINGS
from core.ai_engine import AIEngineError, LocalAIEngine


class _InferenceWorker(QObject):
    """Background worker executing Ollama requests off the GUI thread."""

    chat_finished = Signal(str)
    chat_failed = Signal(str)
    health_checked = Signal(bool, str)
    unload_finished = Signal(bool)

    def __init__(self, engine: LocalAIEngine) -> None:
        super().__init__()
        self._engine = engine

    @Slot(list)
    def run_chat(self, messages: list[dict[str, str]]) -> None:
        """Execute a blocking chat request on the worker thread."""
        try:
            reply = self._engine.chat(messages)
            self.chat_finished.emit(reply)
        except AIEngineError as exc:
            self.chat_failed.emit(str(exc))
        except Exception as exc:  # pragma: no cover - defensive guard
            self.chat_failed.emit(f"Unexpected AI error: {exc}")

    @Slot()
    def run_health_check(self) -> None:
        """Verify Ollama availability and whether the configured model is installed."""
        if not self._engine.is_server_running():
            self.health_checked.emit(False, "Ollama Offline")
            return
        try:
            if self._engine.is_model_available():
                self.health_checked.emit(True, f"{self._engine.model} Ready")
            else:
                self.health_checked.emit(False, f"Missing {self._engine.model}")
        except AIEngineError:
            self.health_checked.emit(False, "Ollama Error")

    @Slot()
    def run_unload(self) -> None:
        """Unload the active model from memory."""
        ok = self._engine.unload_model()
        self.unload_finished.emit(ok)


class AssistantController(QObject):
    """Coordinates conversation context, model lifecycle, and GUI signals."""

    response_ready = Signal(str)
    error_occurred = Signal(str)
    state_changed = Signal(str)
    model_status_changed = Signal(str)

    _request_chat = Signal(list)
    _request_health = Signal()
    _request_unload = Signal()

    def __init__(
        self,
        engine: LocalAIEngine | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.engine = engine or LocalAIEngine()
        self._history: list[dict[str, str]] = []
        self._is_busy = False
        self._model_loaded = False

        self._idle_timer = QTimer(self)
        self._idle_timer.setSingleShot(True)
        self._idle_timer.setInterval(max(10, SETTINGS.idle_unload_seconds) * 1000)
        self._idle_timer.timeout.connect(self.unload_now)

        self._thread = QThread(self)
        self._worker = _InferenceWorker(self.engine)
        self._worker.moveToThread(self._thread)

        self._request_chat.connect(self._worker.run_chat)
        self._request_health.connect(self._worker.run_health_check)
        self._request_unload.connect(self._worker.run_unload)

        self._worker.chat_finished.connect(self._on_chat_finished)
        self._worker.chat_failed.connect(self._on_chat_failed)
        self._worker.health_checked.connect(self._on_health_checked)
        self._worker.unload_finished.connect(self._on_unload_finished)

        self._thread.start()

    @property
    def is_busy(self) -> bool:
        """Return True while waiting for an AI response."""
        return self._is_busy

    @property
    def history(self) -> list[dict[str, str]]:
        """Return a shallow copy of the active conversation context."""
        return list(self._history)

    def check_health(self) -> None:
        """Asynchronously check Ollama and model availability."""
        self._request_health.emit()

    def send_message(self, user_text: str) -> bool:
        """Submit a user message for local AI inference."""
        cleaned = user_text.strip()
        if not cleaned or self._is_busy:
            return False

        self._is_busy = True
        self._idle_timer.stop()
        self._append_history("user", cleaned)

        payload = [{"role": "system", "content": SETTINGS.system_prompt}] + self._history
        self.state_changed.emit("processing")
        self.model_status_changed.emit(f"Thinking ({self.engine.model})...")
        self._request_chat.emit(payload)
        return True

    def unload_now(self) -> None:
        """Trigger immediate model unloading if a model was loaded."""
        if self._is_busy or not self._model_loaded:
            return
        self._request_unload.emit()

    def clear_context(self) -> None:
        """Clear in-memory conversation context."""
        self._history.clear()

    def _append_history(self, role: str, content: str) -> None:
        self._history.append({"role": role, "content": content})
        max_items = max(2, SETTINGS.max_context_messages)
        if len(self._history) > max_items:
            self._history = self._history[-max_items:]

    @Slot(str)
    def _on_chat_finished(self, reply: str) -> None:
        self._is_busy = False
        self._model_loaded = True
        self._append_history("assistant", reply)
        self._idle_timer.start()
        self.model_status_changed.emit(f"{self.engine.model} Loaded")
        self.state_changed.emit("standby")
        self.response_ready.emit(reply)

    @Slot(str)
    def _on_chat_failed(self, error_message: str) -> None:
        self._is_busy = False
        # Drop the unanswered user message so context stays balanced
        if self._history and self._history[-1].get("role") == "user":
            self._history.pop()
        self.model_status_changed.emit("AI Unavailable")
        self.state_changed.emit("error")
        self.error_occurred.emit(error_message)

    @Slot(bool, str)
    def _on_health_checked(self, _ok: bool, status_text: str) -> None:
        self.model_status_changed.emit(status_text)

    @Slot(bool)
    def _on_unload_finished(self, unloaded: bool) -> None:
        if unloaded:
            self._model_loaded = False
            self.model_status_changed.emit(f"{self.engine.model} Unloaded (Idle)")

    def shutdown(self) -> None:
        """Stop timers and shut down the background worker thread cleanly."""
        self._idle_timer.stop()
        if self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(3000)
