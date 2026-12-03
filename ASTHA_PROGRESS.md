# ASTHA Development Progress

## Current Milestone
**Phase 2 – Local AI Brain** (Code and unit/integration tests implemented; awaiting Ollama + `qwen2.5:3b` installation and live verification on Windows 11)

## Completed Features
- **Phase 1 – Foundation:**
  - Modular project directory structure (`config/`, `core/`, `voice/`, `automation/`, `database/`, `gui/`, `assets/`, `logs/`, `tests/`)
  - Dark futuristic glassmorphic PySide6 UI (`gui/styles.py`, `gui/main_window.py`, `gui/chat_panel.py`, `gui/settings_panel.py`)
  - Custom `QPainter` animated AI orb (`gui/orb.py`) with 5 states and automatic timer pause when hidden
- **Phase 2 – Local AI Brain:**
  - `core/ai_engine.py` (`LocalAIEngine`) connecting to local Ollama REST API (`http://127.0.0.1:11434`)
  - `core/assistant.py` (`AssistantController` + `_InferenceWorker` on `QThread`) for non-blocking AI chat, sliding conversation context, health checks, and automatic idle model unloading (`keep_alive: 0`)
  - `gui/main_window.py` updated with model status pill, busy input locking, orb `processing`/`error` state feedback, and clean thread shutdown
  - `tests/test_phase2.py` covering engine API handling, error recovery, context trimming, and GUI integration

## Incomplete Features
- Phase 3: Voice System (SoundDevice + offline Whisper + Piper TTS)
- Phase 4: Wake-Word System ("Hey ASTHA")
- Phase 5: Laptop Automation & Permission System
- Phase 6: Personal Memory (SQLite)
- Phase 7: Advanced UI polish
- Phase 8: Windows Integration (Startup, Tray, Sleep recovery, Single-instance)
- Phase 9: Optimization & Benchmarking
- Phase 10: PyInstaller Packaging

## Known Bugs / Environment Notes
- Phase 2 requires `httpx` in `.venv`, Ollama installed, and `qwen2.5:3b` pulled locally before live AI chat will respond.

## Files Created / Modified
- Modified: `requirements.txt`, `config/settings.py`, `gui/main_window.py`, `tests/test_phase1.py`, `README.md`, `ASTHA_PROGRESS.md`
- Created: `core/ai_engine.py`, `core/assistant.py`, `tests/test_phase2.py`

## Dependencies Installed
- Phase 1: `PySide6`, `pytest`, `pytest-qt` (installed in `.venv`)
- Phase 2: `httpx` (installed in `.venv`)

## Tests Performed
- Phase 1 UI verified via `python main.py` screenshot on Windows 11.
- Ran `.\.venv\Scripts\python.exe -m pytest -v`: **9 passed in 3.79s** (`tests/test_phase1.py` + `tests/test_phase2.py`).

## Next Development Steps
1. Install `httpx` (`pip install -r requirements.txt`).
2. Install Ollama and pull `qwen2.5:3b`.
3. Run `pytest -v` and `python main.py`, then test a live conversation with ASTHA.
4. Once Phase 2 is verified, proceed to **Phase 3 – Voice System**.
