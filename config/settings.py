"""Configuration settings for ASTHA."""

from dataclasses import dataclass, field
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"

DEFAULT_SYSTEM_PROMPT = (
    "You are ASTHA, a private, helpful, offline personal AI assistant running locally on "
    "the user's Windows 11 laptop. Be concise, clear, accurate, and natural. "
    "When helping with code or technical questions, give practical, well-structured answers."
)


@dataclass(frozen=True)
class AppSettings:
    """Application-wide configuration for ASTHA."""

    app_name: str = "ASTHA"
    app_subtitle: str = "Personal Offline AI Assistant"
    version: str = "0.2.0-phase2"
    window_width: int = 1120
    window_height: int = 760
    min_window_width: int = 860
    min_window_height: int = 600
    orb_fps: int = 45
    default_state: str = "standby"
    approved_states: tuple[str, ...] = field(
        default=("standby", "listening", "processing", "speaking", "error")
    )

    # Phase 2: Local AI Brain (Ollama)
    ollama_base_url: str = "http://127.0.0.1:11434"
    default_model: str = "qwen2.5:3b"
    idle_unload_seconds: int = 300
    max_context_messages: int = 16
    request_timeout_seconds: float = 90.0
    system_prompt: str = DEFAULT_SYSTEM_PROMPT


SETTINGS = AppSettings()
