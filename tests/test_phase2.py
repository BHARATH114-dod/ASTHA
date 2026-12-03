"""Phase 2 Local AI Brain tests for ASTHA."""

import httpx

from config.settings import SETTINGS
from core.ai_engine import (
    LocalAIEngine,
    ModelNotFoundError,
    OllamaUnavailableError,
)
from core.assistant import AssistantController
from gui.main_window import AsthaMainWindow
from gui.orb import OrbState


def _mock_client(handler) -> httpx.Client:
    return httpx.Client(
        base_url="http://127.0.0.1:11434",
        transport=httpx.MockTransport(handler),
    )


def test_engine_lists_models_and_checks_availability() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/tags"
        return httpx.Response(
            200,
            json={"models": [{"name": "qwen2.5:3b"}, {"name": "llama3.2:3b"}]},
        )

    engine = LocalAIEngine(model="qwen2.5:3b", client=_mock_client(handler))
    assert engine.is_server_running() is True
    assert engine.list_models() == ["qwen2.5:3b", "llama3.2:3b"]
    assert engine.is_model_available("qwen2.5:3b") is True
    assert engine.is_model_available("missing:model") is False


def test_engine_chat_and_unload() -> None:
    seen_paths: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_paths.append(request.url.path)
        if request.url.path == "/api/chat":
            return httpx.Response(200, json={"message": {"content": "Hello from Qwen!"}})
        if request.url.path == "/api/generate":
            return httpx.Response(200, json={"done": True})
        return httpx.Response(404)

    engine = LocalAIEngine(model="qwen2.5:3b", client=_mock_client(handler))
    reply = engine.chat([{"role": "user", "content": "Hi"}])
    assert reply == "Hello from Qwen!"
    assert engine.unload_model() is True
    assert seen_paths == ["/api/chat", "/api/generate"]


def test_engine_missing_model_raises() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "model 'qwen2.5:3b' not found"})

    engine = LocalAIEngine(model="qwen2.5:3b", client=_mock_client(handler))
    try:
        engine.chat([{"role": "user", "content": "Hi"}])
        assert False, "Expected ModelNotFoundError"
    except ModelNotFoundError as exc:
        assert "qwen2.5:3b" in str(exc)


def test_engine_connection_error_raises() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused", request=request)

    engine = LocalAIEngine(client=_mock_client(handler))
    assert engine.is_server_running() is False
    try:
        engine.chat([{"role": "user", "content": "Hi"}])
        assert False, "Expected OllamaUnavailableError"
    except OllamaUnavailableError:
        pass


def test_assistant_controller_context_and_error_recovery(qtbot) -> None:
    class FakeEngine(LocalAIEngine):
        def __init__(self) -> None:
            super().__init__(model="qwen2.5:3b")
            self.fail_next = False

        def is_server_running(self) -> bool:
            return True

        def is_model_available(self, model: str | None = None) -> bool:
            return True

        def chat(self, messages: list[dict[str, str]], model: str | None = None) -> str:
            if self.fail_next:
                raise OllamaUnavailableError("Ollama offline")
            return f"Reply to: {messages[-1]['content']}"

    fake = FakeEngine()
    controller = AssistantController(engine=fake)
    window = AsthaMainWindow(assistant=controller)
    qtbot.addWidget(window)

    # Successful message updates chat & returns orb to standby
    with qtbot.waitSignal(controller.response_ready, timeout=3000):
        window.message_input.setText("What is Python?")
        window.submit_text_message()

    assert window.orb.state == OrbState.STANDBY
    assert len(controller.history) == 2

    # Failing message sets error state and keeps history balanced
    fake.fail_next = True
    with qtbot.waitSignal(controller.error_occurred, timeout=3000):
        window.message_input.setText("Will this fail?")
        window.submit_text_message()

    assert window.orb.state == OrbState.ERROR
    assert len(controller.history) == 2

    # Context trimming respects max_context_messages
    fake.fail_next = False
    for idx in range(SETTINGS.max_context_messages):
        with qtbot.waitSignal(controller.response_ready, timeout=3000):
            controller.send_message(f"msg {idx}")

    assert len(controller.history) <= SETTINGS.max_context_messages
