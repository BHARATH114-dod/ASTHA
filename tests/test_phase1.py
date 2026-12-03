"""Phase 1 Foundation UI tests for ASTHA."""

from core.ai_engine import LocalAIEngine
from core.assistant import AssistantController
from gui.main_window import AsthaMainWindow
from gui.orb import OrbState


class _StubEngine(LocalAIEngine):
    """Offline stub engine so Phase 1 UI tests never hit the network."""

    def is_server_running(self) -> bool:
        return True

    def is_model_available(self, model: str | None = None) -> bool:
        return True

    def chat(self, messages: list[dict[str, str]], model: str | None = None) -> str:
        return "Stub reply"

    def unload_model(self, model: str | None = None) -> bool:
        return True


def _make_window(qtbot) -> AsthaMainWindow:
    controller = AssistantController(engine=_StubEngine())
    window = AsthaMainWindow(assistant=controller)
    qtbot.addWidget(window)
    return window


def test_main_window_initializes(qtbot) -> None:
    """Verify the main window launches with expected defaults."""
    window = _make_window(qtbot)

    assert "ASTHA" in window.windowTitle()
    assert window.orb.state == OrbState.STANDBY
    assert window.chat_panel.message_count == 1  # Welcome message


def test_navigation_switches_views(qtbot) -> None:
    """Verify Assistant, History, and Settings navigation works."""
    window = _make_window(qtbot)

    window.navigate_to(1)
    assert window._stack.currentIndex() == 1

    window.navigate_to(2)
    assert window._stack.currentIndex() == 2

    window.navigate_to(0)
    assert window._stack.currentIndex() == 0


def test_orb_states_and_mic_toggle(qtbot) -> None:
    """Verify orb state transitions and mic button toggle."""
    window = _make_window(qtbot)

    for state in OrbState:
        window.set_orb_state(state)
        assert window.orb.state == state

    window.set_orb_state(OrbState.STANDBY)
    window.toggle_listening()
    assert window.orb.state == OrbState.LISTENING

    window.toggle_listening()
    assert window.orb.state == OrbState.STANDBY


def test_submit_text_message(qtbot) -> None:
    """Verify sending text adds messages and ignores blank input."""
    window = _make_window(qtbot)
    initial_count = window.chat_panel.message_count

    window.message_input.setText("   ")
    window.submit_text_message()
    assert window.chat_panel.message_count == initial_count

    with qtbot.waitSignal(window._assistant.response_ready, timeout=3000):
        window.message_input.setText("Hello ASTHA")
        window.submit_text_message()

    assert window.chat_panel.message_count == initial_count + 2
    assert window.message_input.text() == ""
