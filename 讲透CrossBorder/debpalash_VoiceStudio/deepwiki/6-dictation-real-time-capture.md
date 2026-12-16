<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · page 6 Dictation & Real-Time Capture · fetched 2026-11-17 -->

# Dictation & Real-Time Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/capture.py](backend/api/routers/capture.py)
- [backend/api/routers/capture_ws.py](backend/api/routers/capture_ws.py)
- [backend/services/refinement.py](backend/services/refinement.py)
- [tests/test_capture_null_segment_end.py](tests/test_capture_null_segment_end.py)
- [tests/test_capture_refine.py](tests/test_capture_refine.py)
- [tests/test_capture_ws.py](tests/test_capture_ws.py)

</details>



This section provides a high-level overview of VoiceStudio’s dictation and real-time capture system. It integrates live streaming ASR (Automatic Speech Recognition) via a WebSocket interface, post-processing text refinement using local LLMs, and native paste/typing injection through a desktop bridge helper. These features combine to enable system-wide dictation via global hotkeys with low latency and seamless integration into any target application.

Dictation and capture workflows span multiple layers of the architecture:
- The **native desktop shell (Rust)**, which handles global hotkeys and simulates pasting/typing.
- The **frontend React widget**, which captures user audio and manages the user interface for live dictation.
- The **backend FastAPI service**, which runs streaming ASR models and orchestrates text refinement.

Detailed technical information on core subcomponents resides in child pages linked below.

---

## 1. Real-Time ASR Streaming via WebSocket

VoiceStudio provides a live streaming ASR endpoint through a WebSocket server implemented in `backend/api/routers/capture_ws.py`. Clients send microphone audio chunks in near real-time and receive partial and final transcription results as JSON events.

### Key points of the WebSocket capture server:
- Supports raw 16-bit PCM or WebM/Opus audio frames streamed from the client.
- Optional Acoustic Echo Cancellation (AEC) mode allows dictation over system audio playback by sending tagged mic and playback reference frames.
- Sends intermediate partial transcriptions (`"type": "partial"`) for low-latency user feedback.
- Sends committed final transcriptions (`"type": "final"`) with normalized polish formatting—capitalized sentences and terminal punctuation for natural reading.
- Model cold-start and status messages inform clients when models are downloading or warming up.
- Supports Sherpa-ONNX dictation models for efficient CPU-based streaming ASR and falls back to WhisperX or MLX Whisper for accuracy or hardware-accelerated paths.
- The WebSocket manages silence timeouts and buffer thresholds to trigger transcription runs.
- Handles a special EOF control frame to finalize transcription without requiring socket disconnect.

This streaming ASR pipeline underpins the **CaptureButton** widget’s low-latency live dictation experience.

**For detailed WebSocket streaming internals and protocol nuances, see the child page [Capture WebSocket & ASR Streaming](#6.1).**

---

## 2. Standalone Transcription Endpoint & LLM Refinement

Alongside the WebSocket stream, a standard REST POST route `/transcribe` in `backend/api/routers/capture.py` allows clients to submit audio blobs and receive final transcriptions. This route:
- Is job-free / stateless—clients send audio files and get immediate text.
- Supports multiple operation modes: fast (MLX Turbo), accurate (WhisperX with word timestamps), and reference.
- Optionally integrates local LLM-based refinement of final transcripts to clean disfluencies and improve readability.
- Honours user-configured dictation refinement settings and vocabulary hints.
- Returns polished text results compatible with the live dictation expectations.
- Provides both raw and refined text (when refinement changes the output).

The LLM refinement functionality is implemented in `backend/services/refinement.py`, which defines:
- A fast sanitization pass to collapse utterance repetition artifacts.
- An optional asynchronous LLM invocation (via Ollama, LM Studio, OpenAI-compatible providers) that removes filler words, corrects self-corrections, and improves punctuation while preserving technical language.
- A bounded timeout ensures transcription latency is not unbounded by slow LLM responses.
- A status mechanism tracks recent refinement successes or failures for diagnostics.

This REST route and refinement service support MCP/CLI workflows and fallback in live dictation to ensure consistent textual quality.

**For a deep dive into the REST /transcribe endpoint and text refinement details, see the child page [Refinement & Native Paste Integration](#6.2).**

---

## 3. Native Paste & Typing Integration

To integrate transcribed text seamlessly into any focused target app, VoiceStudio deploys a native desktop bridge helper written in Rust, embedded in the Electron shell.

### Workflow Highlights:
- The frontend React capture widget calculates text diffs (backspaces and typed characters) between interim partial results (`computeTypeDelta()`) to inject minimal real-time typing edits.
- For final text commits, the system uses a fast clipboard paste approach (`simulate_paste`).
- The native layer simulates keyboard input or clipboard pastes via OS-specific APIs and the `enigo` input simulator crate.
- Global hotkeys, system tray events, and widget visibility state are also handled natively for smooth dictation control without disturbing user focus.
- Native integration prevents focus escape from the active typing target by carefully managing window activation flags (`WS_EX_NOACTIVATE` on Windows) and transparent window styles.

This architecture enables the familiar user experience of speaking continuously and having text appear naturally in any desktop application without explicit copy-paste steps.

---

## System Integration Overview

The following diagram maps major dictation system components to their primary code entities and shows their interaction flow:

Title: Dictation Capture System Components and Code Mapping
```mermaid
graph TD
    subgraph Rust_Native ["Native Desktop Shell (Rust)"]
        RustShortcut["shortcut_manager.rs:GlobalHotkeyHandler"] 
        RustPaste["desktop_bridge.rs:simulate_paste / simulate_type"]
        RustFlags["lib.rs:AppFlags.dictating"]
        RustShortcut --> RustFlags
        RustPaste --> "Target OS Application"
    end

    subgraph React_Frontend ["Capture Widget & UI (React)"]
        CaptureWidget["CaptureWidget.jsx:CaptureWidget"]
        DictationNotice["dictationNotice.jsx"]
        CaptureWidget --> WebSocketClient["WebSocket Client"]
        CaptureWidget --> RustPaste
        DictationNotice --> CaptureWidget
    end

    subgraph FastAPI_Backend ["Backend ASR & Refinement (Python)"]
        WSRouter["capture_ws.py:router /ws/transcribe"]
        RESTRouter["capture.py:router /transcribe"]
        ASREngine["services.asr_backend.*"]
        Refinement["services.refinement:maybe_refine"]
        WSRouter --> ASREngine
        WSRouter --> Refinement
        RESTRouter --> ASREngine
        RESTRouter --> Refinement
    end

    WebSocketClient -- "Audio Stream" --> WSRouter
    WSRouter -- "Partial + Final JSON" --> WebSocketClient
    RESTRouter <-- "Audio File" <-- User
    WSRouter <-- "AEC Mode Frames / Control" -- WebSocketClient
```
Sources: `[backend/api/routers/capture_ws.py:1-162]()`, `[backend/api/routers/capture.py:1-154]()`, `[backend/services/refinement.py:1-167]()`, `[frontend/src/components/CaptureWidget.jsx:1-100]()`, `[frontend/src-tauri/src/lib.rs:53-88]()`, `[frontend/src-tauri/src/commands.rs:1-20]()`.

---

## Links to Child Pages

This is a parent overview page. Technical readers requiring implementation details should consult the following child pages:

- **[Capture WebSocket & ASR Streaming](#6.1)**  
  Deep dive into `capture_ws.py` router, streaming segment handling, Sherpa-ONNX live dictation models, silence and null-segment edge cases, memory and model warm-up guarding.

- **[Refinement & Native Paste Integration](#6.2)**  
  Explanation of `services/refinement.py` LLM-based transcript cleanup, dictation refinement controls in settings, and the native desktop bridge Rust helper for keystroke injection and global hotkeys.

---

By combining a responsive WebSocket ASR streaming pipeline, optional advanced LLM-based text refinement, and native OS integration, VoiceStudio delivers a robust system-wide dictation experience from audio capture to text injection with minimal latency and high quality.

---

### Sources:

- `backend/api/routers/capture_ws.py:1-162`  
- `backend/api/routers/capture.py:1-154`  
- `backend/services/refinement.py:1-167`  
- `tests/test_capture_ws.py:1-183`  
- `tests/test_capture_refine.py:1-159`  
- `tests/test_capture_null_segment_end.py:1-132`  
- `frontend/src/components/CaptureWidget.jsx:1-100`  
- `frontend/src-tauri/src/lib.rs:53-88`  
- `frontend/src-tauri/src/commands.rs:1-20`

---

