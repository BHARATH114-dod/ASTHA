"""Local AI engine connecting ASTHA to Ollama."""

from __future__ import annotations

from typing import Any

import httpx

from config.settings import SETTINGS


class AIEngineError(Exception):
    """Base error raised by the local AI engine."""


class OllamaUnavailableError(AIEngineError):
    """Raised when the local Ollama service cannot be reached."""


class ModelNotFoundError(AIEngineError):
    """Raised when the requested local AI model is not installed in Ollama."""


class LocalAIEngine:
    """Client for local Ollama inference and model lifecycle management."""

    def __init__(
        self,
        base_url: str = SETTINGS.ollama_base_url,
        model: str = SETTINGS.default_model,
        idle_unload_seconds: int = SETTINGS.idle_unload_seconds,
        timeout_seconds: float = SETTINGS.request_timeout_seconds,
        client: httpx.Client | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.idle_unload_seconds = max(0, idle_unload_seconds)
        self.timeout_seconds = timeout_seconds
        self._external_client = client

    def _build_client(self, timeout: float | None = None) -> httpx.Client:
        if self._external_client is not None:
            return self._external_client
        return httpx.Client(
            base_url=self.base_url,
            timeout=timeout or self.timeout_seconds,
        )

    def _request(
        self,
        method: str,
        path: str,
        json_payload: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        close_after = self._external_client is None
        client = self._build_client(timeout=timeout)
        try:
            response = client.request(method, path, json=json_payload)
        except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
            raise OllamaUnavailableError(
                "Ollama is not reachable at "
                f"{self.base_url}. Make sure Ollama is installed and running."
            ) from exc
        except httpx.HTTPError as exc:
            raise AIEngineError(f"HTTP error communicating with Ollama: {exc}") from exc
        finally:
            if close_after:
                client.close()

        if response.status_code == 404:
            raise ModelNotFoundError(
                f"Model '{self.model}' was not found in Ollama. "
                f"Run 'ollama pull {self.model}' in PowerShell first."
            )

        if response.status_code >= 400:
            detail = response.text.strip() or f"HTTP {response.status_code}"
            if "not found" in detail.lower():
                raise ModelNotFoundError(
                    f"Model '{self.model}' is not installed. Run 'ollama pull {self.model}'."
                )
            raise AIEngineError(f"Ollama returned an error: {detail}")

        try:
            data = response.json()
        except ValueError as exc:
            raise AIEngineError("Ollama returned invalid JSON.") from exc

        if not isinstance(data, dict):
            raise AIEngineError("Unexpected response format from Ollama.")
        return data

    def is_server_running(self) -> bool:
        """Return True if the local Ollama server responds."""
        try:
            self._request("GET", "/api/tags", timeout=1.0)
            return True
        except AIEngineError:
            return False

    def list_models(self) -> list[str]:
        """Return installed model names from Ollama."""
        data = self._request("GET", "/api/tags", timeout=5.0)
        models = data.get("models", [])
        names: list[str] = []
        for item in models:
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                names.append(item["name"])
        return names

    def is_model_available(self, model: str | None = None) -> bool:
        """Check whether the target model is installed locally."""
        target = model or self.model
        installed = self.list_models()
        if target in installed:
            return True
        # Match tagless names like 'qwen2.5:3b' against 'qwen2.5:3b' or 'model:latest'
        if ":" not in target:
            return any(name == f"{target}:latest" for name in installed)
        return False

    def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
    ) -> str:
        """Send a chat conversation to Ollama and return the assistant reply."""
        target = model or self.model
        payload: dict[str, Any] = {
            "model": target,
            "messages": messages,
            "stream": False,
            "keep_alive": f"{self.idle_unload_seconds}s",
        }
        data = self._request("POST", "/api/chat", json_payload=payload)
        message = data.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise AIEngineError("Ollama response did not include assistant message content.")
        return message["content"].strip()

    def unload_model(self, model: str | None = None) -> bool:
        """Instruct Ollama to unload the model from RAM without stopping Ollama."""
        target = model or self.model
        payload: dict[str, Any] = {
            "model": target,
            "prompt": "",
            "stream": False,
            "keep_alive": 0,
        }
        try:
            self._request("POST", "/api/generate", json_payload=payload, timeout=5.0)
            return True
        except AIEngineError:
            return False
