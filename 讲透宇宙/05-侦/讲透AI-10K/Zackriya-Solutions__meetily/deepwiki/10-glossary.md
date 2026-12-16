<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/custom.png](docs/custom.png)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/src/audio/audio_processing.rs](frontend/src-tauri/src/audio/audio_processing.rs)
- [frontend/src-tauri/src/audio/pipeline.rs](frontend/src-tauri/src/audio/pipeline.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs](frontend/src-tauri/src/audio/recording_commands.rs)
- [frontend/src-tauri/src/audio/recording_manager.rs](frontend/src-tauri/src/audio/recording_manager.rs)
- [frontend/src-tauri/src/audio/recording_saver.rs](frontend/src-tauri/src/audio/recording_saver.rs)
- [frontend/src-tauri/src/audio/transcription/worker.rs](frontend/src-tauri/src/audio/transcription/worker.rs)
- [frontend/src-tauri/src/summary/processor.rs](frontend/src-tauri/src/summary/processor.rs)
- [frontend/src-tauri/src/summary/service.rs](frontend/src-tauri/src/summary/service.rs)
- [frontend/src-tauri/src/summary/summary_engine/models.rs](frontend/src-tauri/src/summary/summary_engine/models.rs)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [frontend/src/components/About.tsx](frontend/src/components/About.tsx)
- [frontend/src/components/AnalyticsConsentSwitch.tsx](frontend/src/components/AnalyticsConsentSwitch.tsx)
- [frontend/src/components/AnalyticsDataModal.tsx](frontend/src/components/AnalyticsDataModal.tsx)
- [frontend/src/components/AnalyticsProvider.tsx](frontend/src/components/AnalyticsProvider.tsx)
- [frontend/src/components/ConfidenceIndicator.tsx](frontend/src/components/ConfidenceIndicator.tsx)
- [frontend/src/components/LanguagePickerPopover.tsx](frontend/src/components/LanguagePickerPopover.tsx)
- [frontend/src/components/MeetingDetails/SummaryPanel.tsx](frontend/src/components/MeetingDetails/SummaryPanel.tsx)
- [frontend/src/components/Sidebar/index.tsx](frontend/src/components/Sidebar/index.tsx)
- [frontend/src/components/SummaryLanguageSettings.tsx](frontend/src/components/SummaryLanguageSettings.tsx)
- [frontend/src/components/onboarding/steps/DownloadProgressStep.tsx](frontend/src/components/onboarding/steps/DownloadProgressStep.tsx)
- [frontend/src/components/shared/DownloadProgressToast.tsx](frontend/src/components/shared/DownloadProgressToast.tsx)
- [frontend/src/contexts/OnboardingContext.tsx](frontend/src/contexts/OnboardingContext.tsx)
- [frontend/src/hooks/meeting-details/useSummaryGeneration.ts](frontend/src/hooks/meeting-details/useSummaryGeneration.ts)
- [frontend/src/hooks/useRecentLanguages.ts](frontend/src/hooks/useRecentLanguages.ts)
- [frontend/src/lib/onboarding-summary-model.ts](frontend/src/lib/onboarding-summary-model.ts)
- [frontend/src/lib/summary-languages.ts](frontend/src/lib/summary-languages.ts)
- [frontend/tests/lib/onboarding-summary-model.test.mjs](frontend/tests/lib/onboarding-summary-model.test.mjs)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural patterns used within Meetily. It serves as a technical reference for onboarding engineers to navigate the intersection of audio digital signal processing (DSP), machine learning inference, and the Tauri/Rust application architecture.

## Audio & DSP Terminology

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **VAD** | Voice Activity Detection. The process of detecting human speech. Meetily uses `silero-rs` for segmentation. | [frontend/src-tauri/src/audio/pipeline.rs:14-14]() |
| **LUFS** | Loudness Units relative to Full Scale. Standard for perceived loudness. Targeted via `LoudnessNormalizer`. | [frontend/src-tauri/src/audio/pipeline.rs:13-13]() |
| **Ring Buffer** | A circular data structure (`AudioMixerRingBuffer`) used to synchronize audio streams from Mic and System. | [frontend/src-tauri/src/audio/pipeline.rs:18-23]() |
| **Soft Scaling** | Proportional scaling used in `ProfessionalAudioMixer` to combine audio streams without hard clipping. | [frontend/src-tauri/src/audio/pipeline.rs:159-164]() |
| **Resampling** | Changing sample rates. Meetily uses the `rubato` library for high-quality sinc interpolation. | [frontend/src-tauri/src/audio/pipeline.rs:9-9]() |
| **RNNoise** | Neural noise suppression. Implemented via the `nnnoiseless` crate to clean microphone input. | [frontend/src-tauri/Cargo.toml:96-97]() |

### Audio Pipeline Data Flow

The following diagram bridges high-level audio concepts to the specific Rust structs responsible for processing.

**Audio Processing Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Capture"]
        B["Mixing"]
        C["Noise Cleanup"]
        D["Speech Detection"]
        E["Persistence"]
    end

    subgraph "Code Entity Space"
        A1["AudioCapture (CPAL/ScreenCaptureKit)"]
        B1["AudioMixerRingBuffer"]
        C1["NoiseSuppressionProcessor"]
        D1["ContinuousVadProcessor"]
        E1["IncrementalAudioSaver"]
    end

    A -- "implemented by" --> A1
    B -- "implemented by" --> B1
    C -- "implemented by" --> C1
    D -- "implemented by" --> D1
    E -- "implemented by" --> E1

    A1 -- "pushes samples" --> B1
    B1 -- "extract_window()" --> C1
    C1 -- "process()" --> D1
    D1 -- "yields speech chunks" --> E1
```
**Sources:** [frontend/src-tauri/src/audio/pipeline.rs:18-141](), [frontend/src-tauri/src/audio/recording_commands.rs:113-113](), [frontend/src-tauri/Cargo.toml:72-73]()

---

## AI & ML Model Terminology

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **Whisper** | OpenAI's STT model. Meetily uses `whisper-rs` with hardware acceleration (Metal/CUDA). | [frontend/src-tauri/Cargo.toml:178-178]() |
| **Parakeet** | An ONNX-based fast transcription model (`parakeet-tdt-0.6b-v3-int8`) used as the default engine. | [frontend/src/contexts/OnboardingContext.tsx:9-9]() |
| **GGML / GGUF** | Quantized model formats. Used by the Whisper engine for local CPU/GPU inference. | [frontend/src-tauri/Cargo.toml:18-33]() |
| **Sidecar** | The `llama-helper` binary used for local LLM inference (Gemma models) for meeting summaries. | [frontend/src-tauri/tauri.conf.json:100-103]() |
| **Quantization** | Precision reduction (e.g., `int8`) to enable local execution on consumer hardware. | [frontend/src-tauri/Cargo.toml:105-107]() |

### Model Lifecycle Management

**Model State Transition Map**
```mermaid
stateDiagram-v2
    [*] --> Missing: Model files absent
    Missing --> Downloading: invoke("builtin_ai_download_model")
    Downloading --> Available: Hash/Size Verified
    Downloading --> Error: Network/Disk Failure
    Available --> Loaded: ort::Session::new()
    Available --> Corrupted: Validation check fails
    Corrupted --> Downloading: Re-download triggered
```
**Sources:** [frontend/src/contexts/OnboardingContext.tsx:138-147](), [frontend/src-tauri/Cargo.toml:106-106]()

---

## Tauri & Rust Architecture Concepts

### IPC (Inter-Process Communication)
Meetily uses Tauri's `invoke` pattern to bridge the Next.js frontend and Rust backend.

*   **Commands:** Rust functions in `api.rs` or `recording_commands.rs` (e.g., `api_process_transcript`).
*   **Events:** Asynchronous messages (e.g., `model-config-updated`) emitted to sync state across the app.

### State Management
*   **Global State:** Static `Mutex` or `Atomic` types in Rust (e.g., `IS_RECORDING`) to track cross-thread state.
*   **Repositories:** The pattern used to abstract SQLite database access (e.g., `MeetingsRepository`).

| Entity | Role | Code Pointer |
|:---|:---|:---|
| `IS_RECORDING` | AtomicBool tracking active recording status globally. | [frontend/src-tauri/src/audio/recording_commands.rs:39-39]() |
| `RECORDING_MANAGER` | Global Mutex holding the active `RecordingManager` instance. | [frontend/src-tauri/src/audio/recording_commands.rs:42-42]() |
| `CANCELLATION_REGISTRY` | Global registry of `CancellationToken` for stopping AI summaries. | [frontend/src-tauri/src/summary/service.rs:29-30]() |

---

## Meetily-Specific Vocabulary

### Summary Cache Fingerprint
A deterministic hash (FNV-1a) of transcript text and model settings used to avoid redundant AI generation.
*   **Logic:** `stable_text_fingerprint` generates the hash.
*   **Source:** [frontend/src-tauri/src/summary/service.rs:81-91]()

### English Normalization
A two-pass summary process where a non-English transcript is first summarized in English, then translated to the target language.
*   **Logic:** `resolve_final_language_action` determines if translation is needed.
*   **Source:** [frontend/src-tauri/src/summary/processor.rs:36-47]()

### Template ID
Identifiers for Markdown structures (e.g., "Action Items", "Detailed Report") used to guide the LLM's output.
*   **Logic:** `build_final_report_system_prompt` injects these into the AI context.
*   **Source:** [frontend/src-tauri/src/summary/processor.rs:149-172]()

### Beta Features
Features gated behind a configuration flag, such as "Import & Enhance" audio.
*   **Logic:** Managed via `useConfig` and `ConfigContext`.
*   **Source:** [frontend/src/components/Sidebar/index.tsx:62-63]()

**System Interaction Entity Map**
```mermaid
graph LR
    subgraph "UI Space (Next.js)"
        U1["Sidebar index.tsx"]
        U2["SummaryPanel.tsx"]
        U3["OnboardingContext.tsx"]
    end

    subgraph "Tauri Bridge (IPC)"
        T1["invoke('api_process_transcript')"]
        T2["listen('model-config-updated')"]
    end

    subgraph "System Space (Rust)"
        R1["SummaryService"]
        R2["MeetingsRepository"]
        R3["llama-helper (Sidecar)"]
    end

    U2 --> T1
    T1 --> R1
    R1 --> R3
    R1 --> R2
    U1 -- "Subscribes" --> T2
    R2 -- "Triggers" --> T2
```
**Sources:** [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:150-160](), [frontend/src-tauri/src/summary/service.rs:193-195](), [frontend/src/components/Sidebar/index.tsx:164-181]()