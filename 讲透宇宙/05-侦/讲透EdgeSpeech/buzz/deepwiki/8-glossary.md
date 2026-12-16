<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 8 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [buzz/__version__.py](buzz/__version__.py)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/db/db.py](buzz/db/db.py)
- [buzz/locale/ca_ES/LC_MESSAGES/buzz.po](buzz/locale/ca_ES/LC_MESSAGES/buzz.po)
- [buzz/locale/es_ES/LC_MESSAGES/buzz.po](buzz/locale/es_ES/LC_MESSAGES/buzz.po)
- [buzz/model_loader.py](buzz/model_loader.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/transcriber/recording_transcriber.py](buzz/transcriber/recording_transcriber.py)
- [buzz/transcriber/whisper_cpp.py](buzz/transcriber/whisper_cpp.py)
- [buzz/transcriber/whisper_file_transcriber.py](buzz/transcriber/whisper_file_transcriber.py)
- [buzz/transformers_whisper.py](buzz/transformers_whisper.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [buzz/widgets/transcriber/languages_combo_box.py](buzz/widgets/transcriber/languages_combo_box.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/preferences.md](docs/docs/preferences.md)
- [pyproject.toml](pyproject.toml)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [tests/gui_test.py](tests/gui_test.py)
- [tests/transcriber/whisper_cpp_test.py](tests/transcriber/whisper_cpp_test.py)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



This glossary defines technical terms, domain concepts, and implementation details specific to the Buzz codebase. It serves as a reference for engineers to understand the interaction between high-level transcription concepts and the underlying Python and C++ logic.

## Core Concepts & Backends

### ASR (Automatic Speech Recognition)
The core functionality of Buzz. The system supports multiple backends for converting speech to text, encapsulated within the `ModelType` enum and various transcriber classes.

*   **Whisper**: The original OpenAI Python implementation. Uses `openai-whisper` and requires `torch`.
    *   *Implementation*: `ModelType.WHISPER` [buzz/model_loader.py:177]().
*   **Faster Whisper**: A reimplementation of Whisper using `CTranslate2`, a fast inference engine for Transformer models. It is significantly more memory-efficient than the original.
    *   *Implementation*: `ModelType.FASTER_WHISPER` [buzz/model_loader.py:180]().
*   **Whisper.cpp**: A high-performance C++ port of Whisper. Buzz interacts with it by building a shared library and using C bindings or CLI wrappers. It supports hardware acceleration via Vulkan and CoreML.
    *   *Implementation*: `ModelType.WHISPER_CPP` [buzz/model_loader.py:178](), `WhisperCpp` class [buzz/transcriber/whisper_cpp.py]().
*   **Hugging Face**: Allows loading arbitrary Whisper-compatible models from the Hugging Face Hub, supporting `transformers` and `PEFT` (Parameter-Efficient Fine-Tuning).
    *   *Implementation*: `ModelType.HUGGING_FACE` [buzz/model_loader.py:179](), `TransformersTranscriber` [buzz/transformers_whisper.py:26]().

### Model Size
Refers to the parameter count of the Whisper model. Buzz supports sizes from `tiny` to `large-v3-turbo`.
*   *Code Pointer*: `WhisperModelSize` enum [buzz/model_loader.py:127-142]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VAD** | Voice Activity Detection. Used to filter out silence before processing audio. Buzz uses Silero VAD. | [Makefile:74](), [buzz/transcriber/recording_transcriber.py:172]() |
| **MMS** | Multilingual Model Speech. Meta's model family supporting 1000+ languages. | [buzz/model_loader.py:27](), [buzz/transcriber/whisper_file_transcriber.py:25]() |
| **STT** | Speech-to-Text. Synonymous with ASR in this context. | General Domain |
| **SRT/VTT** | Subtitle formats exported by Buzz. | [buzz/transcriber/transcriber.py:28]() |
| **PEFT** | Parameter-Efficient Fine-Tuning. Used to load "adapter" models on top of base Whisper. | [pyproject.toml:29](), [docs/docs/faq.md:42]() |
| **Quantization** | Reducing model weights (e.g., to 8-bit) to save VRAM. | [buzz/transcriber/recording_transcriber.py:126]() |

---

## UI & Qt Patterns

### Signals and Slots
The primary mechanism for inter-thread communication in Buzz. Since transcription happens on worker threads, updates (progress, segments) are sent to the UI via `pyqtSignal`.

*   **Example**: `RecordingTranscriber` emits `transcription` and `amplitude_changed` signals to update the live view.
    *   *Code Pointer*: [buzz/transcriber/recording_transcriber.py:38-43]()

### Task Lifecycle
Transcription jobs are managed as `Task` objects.
*   **FileTranscriptionTask**: Represents a background job for a specific file. [buzz/transcriber/transcriber.py:28]()
*   **RecordingTranscriber**: Manages a continuous stream of audio segments. [buzz/transcriber/recording_transcriber.py:37]()

### Natural Language to Code Entity Mapping

The following diagram maps user-facing concepts to their specific implementation classes and file paths.

**System Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Transcribe a File'"]
        B["'Record Microphone'"]
        C["'Change Model'"]
    end

    subgraph "Code Entity Space"
        A --> A1["WhisperFileTranscriber"]
        A1 --- AP["buzz/transcriber/whisper_file_transcriber.py"]
        
        B --> B1["RecordingTranscriber"]
        B1 --- BP["buzz/transcriber/recording_transcriber.py"]
        
        C --> C1["ModelLoader"]
        C1 --- CP["buzz/model_loader.py"]
    end
```
Sources: [buzz/transcriber/whisper_file_transcriber.py:56](), [buzz/transcriber/recording_transcriber.py:37](), [buzz/model_loader.py:118]()

---

## Build & Audio Processing

### Audio Normalization
Buzz uses a standard sample rate of 16,000 Hz (16kHz) for all Whisper models.
*   *Code Pointer*: `SAMPLE_RATE` in `whisper_audio` [buzz/transcriber/recording_transcriber.py:45]()

### Build Artifacts
*   **`whisper_cpp`**: A directory created during the build process containing `whisper-cli` and `libwhisper` binaries.
    *   *Code Pointer*: [Makefile:60-113]()
*   **`.buzz_complete`**: A marker file used to verify that a model has been fully downloaded to the local cache.
    *   *Code Pointer*: [buzz/model_loader.py:125]()

### Data Flow: Recording to Text
This diagram tracks the flow of audio data from the hardware device through the Qt threading system to the final text output.

**Audio Processing Data Flow**
```mermaid
sequenceDiagram
    participant HW as "SoundDevice (Hardware)"
    participant RT as "RecordingTranscriber (Thread)"
    participant ML as "Model (Whisper/Faster-Whisper)"
    participant UI as "MainWindow (UI Thread)"

    HW->>RT: stream_callback(indata) [recording_transcriber.py:167]
    RT->>RT: append to self.queue [recording_transcriber.py:170]
    Note over RT: If queue size > n_batch_samples
    RT->>ML: transcribe(samples) [recording_transcriber.py:129]
    ML-->>RT: returns text string
    RT->>UI: transcription.emit(text) [recording_transcriber.py:38]
    UI->>UI: Update PresentationWindow
```
Sources: [buzz/transcriber/recording_transcriber.py:38-175](), [buzz/widgets/main_window.py]()

---

## Environment Variables

| Variable | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `BUZZ_MODEL_ROOT` | Overrides the default directory where models are stored. | [buzz/model_loader.py:120]() |
| `BUZZ_FORCE_CPU` | Forces the application to ignore CUDA/GPU even if available. | [buzz/transcriber/recording_transcriber.py:88]() |
| `BUZZ_DISABLE_TELEMETRY` | Prevents PostHog/Sentry events from being sent. | [.github/workflows/ci.yml:18]() |
| `BUZZ_REDUCE_GPU_MEMORY` | Enables 8-bit quantization for Faster Whisper. | [buzz/transcriber/recording_transcriber.py:123]() |

Sources: [buzz/model_loader.py:118-121](), [buzz/transcriber/recording_transcriber.py:88-128](), [.github/workflows/ci.yml:18-101]()