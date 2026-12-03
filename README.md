# ASTHA – Personal Offline AI Desktop Assistant

ASTHA is a native Windows 11 desktop AI assistant built in Python with **PySide6**, **Ollama** (local quantized Qwen), **SQLite**, offline speech recognition, offline text-to-speech (**Piper**), and controlled Windows automation.

## Hardware Target
- **Laptop:** Samsung Galaxy Book4
- **CPU:** Intel Core i5-1335U (13th Gen)
- **RAM:** 16 GB
- **Storage:** 512 GB SSD
- **OS:** Windows 11

## Current Milestone: Phase 2 – Local AI Brain
- **Phase 1 (Complete):** Frameless dark futuristic PySide6 window, central animated AI orb, conversation panel, and navigation.
- **Phase 2 (Implemented):** Local Ollama integration (`core/ai_engine.py`), non-blocking `QThread` inference & context window (`core/assistant.py`), and automatic idle model unloading (`keep_alive` + `idle_unload_seconds`).

## Setup Instructions (Windows PowerShell)

1. **Activate your virtual environment & update dependencies**:
   ```powershell
   cd C:\Users\bhara\OneDrive\Desktop\ASTHA
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Install Ollama & download the quantized Qwen model**:
   ```powershell
   winget install Ollama.Ollama --accept-package-agreements --accept-source-agreements
   ollama pull qwen2.5:3b
   ```

3. **Run verification tests**:
   ```powershell
   pytest -v
   ```

4. **Launch ASTHA**:
   ```powershell
   python main.py
   ```
