<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Features Overview · fetched 2026-11-19 -->

# Features Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web/RunAnywhereAI/index.html](examples/web/RunAnywhereAI/index.html)
- [examples/web/RunAnywhereAI/public/runanywhere-logo.svg](examples/web/RunAnywhereAI/public/runanywhere-logo.svg)
- [examples/web/RunAnywhereAI/src/app.ts](examples/web/RunAnywhereAI/src/app.ts)
- [examples/web/RunAnywhereAI/src/components/model-selection.ts](examples/web/RunAnywhereAI/src/components/model-selection.ts)
- [examples/web/RunAnywhereAI/src/main.ts](examples/web/RunAnywhereAI/src/main.ts)
- [examples/web/RunAnywhereAI/src/services/escape-html.ts](examples/web/RunAnywhereAI/src/services/escape-html.ts)
- [examples/web/RunAnywhereAI/src/services/model-catalog.ts](examples/web/RunAnywhereAI/src/services/model-catalog.ts)
- [examples/web/RunAnywhereAI/src/styles/components.css](examples/web/RunAnywhereAI/src/styles/components.css)
- [examples/web/RunAnywhereAI/src/styles/design-system.css](examples/web/RunAnywhereAI/src/styles/design-system.css)
- [examples/web/RunAnywhereAI/src/views/chat.ts](examples/web/RunAnywhereAI/src/views/chat.ts)
- [examples/web/RunAnywhereAI/src/views/documents.ts](examples/web/RunAnywhereAI/src/views/documents.ts)
- [examples/web/RunAnywhereAI/src/views/settings.ts](examples/web/RunAnywhereAI/src/views/settings.ts)
- [examples/web/RunAnywhereAI/src/views/speak.ts](examples/web/RunAnywhereAI/src/views/speak.ts)
- [examples/web/RunAnywhereAI/src/views/storage.ts](examples/web/RunAnywhereAI/src/views/storage.ts)
- [examples/web/RunAnywhereAI/src/views/transcribe.ts](examples/web/RunAnywhereAI/src/views/transcribe.ts)
- [examples/web/RunAnywhereAI/src/views/vision.ts](examples/web/RunAnywhereAI/src/views/vision.ts)
- [examples/web/RunAnywhereAI/src/views/voice.ts](examples/web/RunAnywhereAI/src/views/voice.ts)
- [sdk/runanywhere-commons/include/rac/infrastructure/telemetry/rac_telemetry_types.h](sdk/runanywhere-commons/include/rac/infrastructure/telemetry/rac_telemetry_types.h)
- [sdk/runanywhere-commons/src/features/rag/rac_rag_proto_abi.cpp](sdk/runanywhere-commons/src/features/rag/rac_rag_proto_abi.cpp)
- [sdk/runanywhere-commons/src/infrastructure/device/rac_device_manager.cpp](sdk/runanywhere-commons/src/infrastructure/device/rac_device_manager.cpp)
- [sdk/runanywhere-commons/src/infrastructure/network/auth_manager.cpp](sdk/runanywhere-commons/src/infrastructure/network/auth_manager.cpp)
- [sdk/runanywhere-commons/src/infrastructure/telemetry/telemetry_json.cpp](sdk/runanywhere-commons/src/infrastructure/telemetry/telemetry_json.cpp)
- [sdk/runanywhere-commons/src/infrastructure/telemetry/telemetry_manager.cpp](sdk/runanywhere-commons/src/infrastructure/telemetry/telemetry_manager.cpp)
- [sdk/runanywhere-commons/src/infrastructure/telemetry/telemetry_types.cpp](sdk/runanywhere-commons/src/infrastructure/telemetry/telemetry_types.cpp)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+TextGeneration.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+TextGeneration.ts)
- [sdk/runanywhere-web/packages/core/src/runtime/PlatformAdapter.ts](sdk/runanywhere-web/packages/core/src/runtime/PlatformAdapter.ts)
- [sdk/runanywhere-web/tests/browser/release-app.e2e.spec.ts](sdk/runanywhere-web/tests/browser/release-app.e2e.spec.ts)
- [sdk/runanywhere-web/tests/browser/support/release-harness.ts](sdk/runanywhere-web/tests/browser/support/release-harness.ts)

</details>





## Purpose and Scope

This page documents the seven feature tabs implemented in the Web Example Application (`examples/web/RunAnywhereAI/`). Each tab demonstrates specific SDK capabilities and serves as a reference implementation for browser-based AI applications. The app showcases chat, vision, voice, transcription, speech synthesis, storage management, and configuration features.

For the overall application structure and initialization flow, see [Application Structure](#8.3.1). For native platform implementations, see iOS Example App (#8.1) and Android Example App (#10.2).

---

## Tab Navigation Architecture

The application uses a 7-tab navigation model implemented in `src/app.ts`. Each tab has its own view module with lifecycle hooks for resource management.

**Tab Navigation Structure**

```mermaid
graph TB
    AppShell["buildAppShell()<br/>src/app.ts"]
    
    subgraph "Tab Definitions"
        Chat["chat<br/>'Assistant'"]
        Vision["vision<br/>'Image & Live'"]
        Voice["voice<br/>'Talk Mode'"]
        Transcribe["transcribe<br/>'Transcribe'"]
        Speak["speak<br/>'Read Aloud'"]
        Storage["storage<br/>'Downloads'"]
        Documents["documents<br/>'Documents'"]
        Settings["settings<br/>'Settings'"]
    end
    
    subgraph "View Modules"
        ChatView["initChatTab()<br/>src/views/chat.ts"]
        VisionView["initVisionTab()<br/>src/views/vision.ts"]
        VoiceView["initVoiceTab()<br/>src/views/voice.ts"]
        TranscribeView["initTranscribeTab()<br/>src/views/transcribe.ts"]
        SpeakView["initSpeakTab()<br/>src/views/speak.ts"]
        StorageView["initStorageTab()<br/>src/views/storage.ts"]
        DocumentsView["initDocumentsTab()<br/>src/views/documents.ts"]
        SettingsView["initSettingsTab()<br/>src/views/settings.ts"]
    end
    
    subgraph "Lifecycle"
        Activate["onActivate()"]
        Deactivate["onDeactivate()"]
    end
    
    AppShell --> Chat
    AppShell --> Vision
    AppShell --> Voice
    AppShell --> Transcribe
    AppShell --> Speak
    AppShell --> Storage
    AppShell --> Documents
    AppShell --> Settings
    
    Chat --> ChatView
    Vision --> VisionView
    Voice --> VoiceView
    Transcribe --> TranscribeView
    Speak --> SpeakView
    Storage --> StorageView
    Documents --> DocumentsView
    Settings --> SettingsView
    
    ChatView -.implements.-> Deactivate
    VisionView -.implements.-> Activate
    VisionView -.implements.-> Deactivate
    VoiceView -.implements.-> Deactivate
    TranscribeView -.implements.-> Activate
    TranscribeView -.implements.-> Deactivate
```

Sources: [examples/web/RunAnywhereAI/src/app.ts:1-206]()

The `TabLifecycle` interface allows views to request resource cleanup. For example:

- The Vision tab stops the webcam camera and cancels ongoing analyses on deactivation.
- The Voice tab cancels voice assistant streaming and stops audio capture.
- The Transcribe tab stops microphone capture and live transcription.
- The Chat tab cancels generation to release WASM CPU resources.

---

## Chat Feature

The Chat tab (`src/views/chat.ts`) provides a rich LLM conversational interface:

- Uses the SDK's text generation API with streaming token responses.
- Supports optional tool calling with registered demo tools (weather, time, calculator).
- Maintains conversation history with IndexedDB-backed `ConversationsStore`.
- Displays markdown-rendered messages with collapsible "thinking" sections for tool calls or reasoning content.
- Offers a model selection pill integrated with the shared model selector component.
- Provides suggestion chips that adapt based on tool-calling enabled state.

**Chat Feature Architecture**

```mermaid
graph TB
    ChatUI["Chat UI<br/>src/views/chat.ts"]
    
    subgraph "Core State"
        MessagesArray["messages: ChatMessage[]"]
        ToolsEnabled["Boolean toggle: toolsEnabled"]
        PendingAttachment["Pending file attachment state"]
    end
    
    subgraph "User Interface"
        MessageList["Render message bubbles"]
        InputArea["Text input area with send button"]
        ToolsToggle["Toggle tools on/off"]
        SuggestionChips["Prompt suggestion pills"]
        ModelSelectionPill["Model select pill"]
    end
    
    subgraph "Model Selection"
        ModelSelectionSheet["Open sheet filtered to Language models"]
        ModelManager["RunAnywhere model lifecycle management"]
    end
    
    subgraph "Generation"
        StreamingGeneration["sendStreaming() using TextGeneration.generateStream()"]
        ToolCallingGeneration["sendWithToolCalling() using ToolCalling.generateWithTools()"]
        ToolsRegistration["registerDemoTools(): registers get_weather, get_current_time, calculate"]
    end
    
    ChatUI --> MessagesArray
    ChatUI --> ToolsEnabled
    ChatUI --> PendingAttachment
    
    ChatUI --> MessageList
    ChatUI --> InputArea
    ChatUI --> ToolsToggle
    ChatUI --> SuggestionChips
    ChatUI --> ModelSelectionPill
    
    ModelSelectionPill --> ModelSelectionSheet
    ModelSelectionSheet --> ModelManager
    
    InputArea --> StreamingGeneration
    InputArea --> ToolCallingGeneration
    
    ToolsToggle --> ToolsRegistration
    ToolsRegistration --> ToolCallingGeneration
```

### Implementation Details

- `messages` holds the chat conversation, each message conforming to the `ChatMessage` interface with role, content, optional thinking content, tool calls, and sources.
- Messages and conversation metadata persist in IndexedDB via `ConversationsStore` using JSON serialization.
- The `sendStreaming()` method handles basic text generation by invoking `RunAnywhere.TextGeneration.generateStream()`, appending tokens progressively for typing animation.
- When `toolsEnabled` is true, the tab uses `RunAnywhere.ToolCalling.generateWithTools()` with three demo tools that execute JavaScript API calls (weather calls the Open-Meteo API, time uses Intl.DateTimeFormat, calculate evaluates math expressions).
- Model selection uses the shared `model-selection.ts` component with `ModelCategory.MODEL_CATEGORY_LANGUAGE` filter.
- Error messages and generation cancellation are managed with appropriate UI feedback and exception handling.

Sources: [examples/web/RunAnywhereAI/src/views/chat.ts:1-707](), [examples/web/RunAnywhereAI/src/components/model-selection.ts:1-317]()

---

## Vision Feature

The Vision tab (`src/views/vision.ts`) showcases vision-language model (VLM) capabilities with live camera interaction:

- Allows users to load multimodal models supporting VLM inference.
- Integrates live webcam preview using the SDK's `VideoCapture` class.
- Supports single-shot or live-capture modes to stream images to the SDK for captioning or description.
- Runs VLM inference off-main-thread inside a Web Worker with an independent WASM instance for responsiveness and crash recovery.
- Displays streaming token text output with decoding metrics and elapsed time.
- Automatically recovers from WASM memory errors or unreachable instruction traps.

**Vision Feature Data Flow**

```mermaid
graph TB
    VisionUI["Vision UI<br/>src/views/vision.ts"]
    
    subgraph "Camera System"
        VideoCapture["VideoCapture class<br/>SDK abstraction for capture"]
        VideoElement["<video id='vision-video'>"]
    end
    
    subgraph "Frame Capture & Processing"
        CaptureFrame["captureFrame(maxDimension=256)"]
        FrameRGBData["RGB pixel array + dimensions"]
    end
    
    subgraph "Worker Inference"
        VLMWorkerBridge["VLMWorkerBridge.shared<br/>Web Worker interface"]
        WorkerProcess["worker.process()<br/>Off main thread WASM call"]
        WASMInference["rac_vlm_component_process()<br/>Native VLM WASM"]
    end
    
    subgraph "UI Output"
        DescriptionText["Streaming text area"]
        MetricsDisplay["Inference metrics (tokens, tok/s)"]
        CaptureButton["User controls capture/analyze"]
    end
    
    VisionUI --> VideoCapture
    VideoCapture --> VideoElement
    
    CaptureButton --> CaptureFrame
    CaptureFrame --> FrameRGBData
    
    FrameRGBData --> VLMWorkerBridge
    VLMWorkerBridge --> WorkerProcess
    WorkerProcess --> WASMInference
    
    WASMInference --> DescriptionText
    WASMInference --> MetricsDisplay
```

### Implementation Details

- The SDK's `VideoCapture` class handles permission requests, starting/stopping MediaStream from the webcam, and extracting frames as RGB arrays.
- The captured frames are scaled to a fixed maximum dimension (256 px) for a balance of quality and speed.
- `VLMWorkerBridge` manages communication with a dedicated worker thread that loads the VLM WASM module and processes the images to produce streamed token output.
- The UI displays the description progressively, includes a status indicator, and allows canceling ongoing processing.
- The tab subscribes to model state changes to enable/disable controls depending on model load state.
- Auto-recovery from WASM memory errors involves hiding corrupted UI output briefly and restarting inference automatically.

Sources: [examples/web/RunAnywhereAI/src/views/vision.ts:1-489]()

---

## Voice Feature

The Voice tab (`src/views/voice.ts`) implements a comprehensive voice assistant pipeline integrating speech recognition, language model chat, and text-to-speech synthesis:

- Requires the user to load three models: STT (speech-to-text), LLM (chat), and TTS (text-to-speech).
- Uses the SDK's voice pipeline API that manages microphone audio capture, voice activity detection, streaming inference, and audio playback.
- The UI presents discrete cards for loading each pipeline model and a start button enabled once all are loaded.
- Speech activity is monitored with the Silero VAD model (auto-downloaded if missing).
- Transcription, LLM responses, and synthesized audio are streamed progressively with appropriate feedback.
- Upon speaking completion, the system automatically resumes listening for continuous conversations.
- Displays a particle animation reactive to microphone audio level during active listening.

**Voice Pipeline Setup and Execution**

```mermaid
graph TB
    VoiceUI["Voice UI<br/>src/views/voice.ts"]
    
    subgraph "Setup"
        STTCard["STT Model Card<br/>select STT model"]
        LLMCard["LLM Model Card<br/>select chat model"]
        TTSCard["TTS Model Card<br/>select speech model"]
        StartBtn["Start Assistant Button"]
    end
    
    subgraph "Session Lifecycle"
        StartSession["startSession()"]
        StopSession["stopSession()"]
    end
    
    subgraph "Audio Capture"
        MicCapture["VoiceAgentMicDriver"]
        VADModule["Silero VAD<br/>auto-loaded ONNX model"]
        VADCallbacks["Speech activity detection"]
    end
    
    subgraph "Voice Pipeline"
        PipelineProcess["VoicePipeline.processTurn()"]
        StreamingCallbacks["onTranscription, onResponseToken, onError"]
        AudioPlayback["AudioPlayback system"]
    end
    
    subgraph "UI Feedback"
        Particles["Animated particles<br/>audio reactive"]
        StatusIndicator["Status text area"]
        ResponseArea["Transcription + LLM Response"]
    end
    
    VoiceUI --> STTCard
    VoiceUI --> LLMCard
    VoiceUI --> TTSCard
    VoiceUI --> StartBtn
    
    StartBtn --> StartSession
    StartSession --> MicCapture
    MicCapture --> VADModule
    VADModule --> VADCallbacks
    
    VADCallbacks --> PipelineProcess
    PipelineProcess --> StreamingCallbacks
    StreamingCallbacks --> AudioPlayback
    
    MicCapture --> Particles
    StreamingCallbacks --> StatusIndicator
    StreamingCallbacks --> ResponseArea
```

### Implementation Details

- The pipeline requires `coexist: true` model loading so STT, LLM, TTS remain simultaneously loaded.
- The VAD is a small ONNX model (Silero) used for speech turn detection, loaded automatically and cached.
- Voice events are consumed as an async iterable from `RunAnywhere.streamVoiceAgent()`.
- The UI handles streaming translation of STT transcripts, LLM incremental token emission, and synthesized waveform audio playback with volume gating.
- Error events are presented inline, with retry logic or user restart option.
- The particle animation uses a physics simulation with velocity, damping, and center attraction, scaling particle alpha with current microphone volume.

Sources: [examples/web/RunAnywhereAI/src/views/voice.ts:1-577](), [examples/web/RunAnywhereAI/src/components/model-selection.ts:1-317]()

---

## Transcribe Feature

The Transcribe tab (`src/views/transcribe.ts`) provides speech-to-text transcription in two modes:

- **Batch Mode**: Records microphone audio to a buffer and transcribes after recording ends.
- **Live Mode**: Streams microphone audio to the SDK with VAD-split live segments transcribed progressively.

**Transcribe Feature Modes**

```mermaid
graph TB
    TranscribeUI["Transcribe UI<br/>src/views/transcribe.ts"]
    
    subgraph "Mode Selection"
        BatchMode["Batch recording mode"]
        LiveMode["Live VAD mode"]
    end
    
    subgraph "Batch Mode Flow"
        StartRec["startBatchRecording()"]
        StopRec["stopBatchRecording()"]
        TranscribeBatch["runBatchTranscription()"]
    end
    
    subgraph "Live Mode Flow"
        StartLive["startLiveTranscription()"]
        VADProcess["VAD processes audio chunks"]
        Segment retrieval["popSpeechSegment()"]
        TranscribeLive["transcribeLiveSegment()"]
    end
    
    subgraph "SDK Interfaces"
        STTBatch["STT.transcribe()"]
        STTStream["STT.startStreamingSession()"]
    end
    
    TranscribeUI --> BatchMode
    BatchMode --> StartRec
    StartRec --> StopRec
    StopRec --> TranscribeBatch
    TranscribeBatch --> STTBatch
    
    TranscribeUI --> LiveMode
    LiveMode --> StartLive
    StartLive --> VADProcess
    VADProcess --> Segment retrieval
    Segment retrieval --> TranscribeLive
    TranscribeLive --> STTStream
```

### Implementation Details

- Audio capture is done through the SDK's `AudioCapture` with `onChunk` callbacks feeding the Silero VAD.
- The batch buffer is unlimited and accumulated until user stops recording.
- Live mode uses VAD to segment speech utterances; only segments longer than 0.5 seconds are transcribed.
- Results update the transcript display area progressively.
- The model selection sheet filters to `ModelCategory.MODEL_CATEGORY_SPEECH_RECOGNITION`.
- `coexist: false` option is used for model loading since only STT is required for transcription.

Sources: [examples/web/RunAnywhereAI/src/views/transcribe.ts:1-523]()

---

## Speak Feature

The Speak tab (`src/views/speak.ts`) provides text-to-speech (TTS) synthesis with voice selection:

- Loads a speech synthesis model (Piper/VITS) from the catalog.
- Pulls the available speaker list from the loaded TTS model via `TTS.getNumSpeakers()` and metadata.
- User enters text into a textarea and hits "Speak" to synthesize audio.
- Uses `TTS.synthesize()` to generate audio samples.
- Plays back audio using `AudioPlayback` powered by Web Audio API AudioContext.
- Metrics display includes audio duration, generation time, and real-time factor.

**Speak Feature Architecture**

```mermaid
graph TB
    SpeakUI["Speak UI<br/>src/views/speak.ts"]
    
    subgraph "Input Controls"
        TextInput["Textarea for text input"]
        VoiceSelector["Dropdown of voices"]
        SpeakButton["Speak button"]
    end
    
    subgraph "SDK TTS"
        TTSEngine["TTS extension<br/>RunAnywhere+TTS"]
        SynthesizeCall["TTS.synthesize()"]
        AudioResult["TTSResult audio buffer and sample rate"]
    end
    
    subgraph "Playback"
        AudioPlayback["AudioPlayback"]
        WebAudioAPI["Web Audio API AudioContext"]
    end
    
    subgraph "Metrics"
        DurationDisplay["Audio duration"]
        GenerationTime["Generation time"]
        RealTimeFactor["Real-time factor"]
    end
    
    SpeakUI --> TextInput
    SpeakUI --> VoiceSelector
    SpeakUI --> SpeakButton
    
    SpeakButton --> SynthesizeCall
    SynthesizeCall --> AudioResult
    AudioResult --> AudioPlayback
    AudioPlayback --> WebAudioAPI
    
    AudioResult --> DurationDisplay
    AudioResult --> GenerationTime
    AudioResult --> RealTimeFactor
```

Sources: [examples/web/RunAnywhereAI/src/views/speak.ts:1-110]()

---

## Storage Feature

The Storage tab (`src/views/storage.ts`) manages downloaded models and OPFS storage:

- Displays total and used persistent storage quota (`navigator.storage.estimate()`).
- Lists downloaded models with metadata: name, last used timestamp, size.
- Allows manual deletion of downloaded models.
- Shows progress bars for download progress and space usage.
- Persists usage metadata in IndexedDB to drive LRU eviction ordering.
- Eviction candidates are automatically suggested during model downloads exceeding quota.
- Integrates with `ModelManager.deleteModel()` for model removal and cleanup.

**Storage Management UI**

```mermaid
graph TB
    StorageUI["Storage UI<br/>src/views/storage.ts"]
    
    subgraph "Quota Display"
        QuotaBadge["Used / Total GB"]
        UsageBar["Visual progress bar"]
    end
    
    subgraph "Model List"
        ModelCards["Downloaded model cards"]
        ModelInfo["Name, size, last used timestamp"]
        DeleteButton["Delete model button"]
    end
    
    subgraph "SDK Storage Layer"
        OPFSStorage["OPFS persistent storage"]
        ModelListFetcher["storage.listModels()"]
        ModelDelete["ModelManager.deleteModel()"]
        MetadataMap["Metadata map for LRU tracking"]
        AutoEviction["Automatic eviction on download if needed"]
    end
    
    StorageUI --> QuotaBadge
    StorageUI --> UsageBar
    StorageUI --> ModelCards
    
    ModelCards --> ModelInfo
    ModelCards --> DeleteButton
    
    DeleteButton --> ModelDelete
    ModelDelete --> OPFSStorage
    
    OPFSStorage --> ModelListFetcher
    ModelListFetcher --> MetadataMap
```

### Implementation Details

- The tab refreshes storage info periodically and after download/delete events.
- Model deletion clears OPFS files, in-memory caches, and updates the download registry status.
- Displays eviction toasts during automatic space freeing.
- The LRU eviction policy uses last-used timestamps stored persistently.

Sources: [examples/web/RunAnywhereAI/src/views/storage.ts:1-120](), [examples/web/RunAnywhereAI/src/services/model-manager.ts:237-242]()

---

## Documents Feature

The Documents tab (`src/views/documents.ts`) integrates RAG (retrieval-augmented generation) document attachments:

- Supports adding document or image files as chat message attachments.
- Validates files before processing via `validateChatAttachmentFile()`.
- Answers questions about documents or extracts information by invoking the RAG backend.
- Shows citations and sources for retrieved content.
- Supports cancelling active document or image attachment answers.
- Persists attachment metadata within conversations.

**Documents Feature Architecture**

```mermaid
graph TB
    DocumentsUI["Documents UI<br/>src/views/documents.ts"]
    
    subgraph "Attachment Handling"
        FileValidation["validateChatAttachmentFile()"]
        AttachmentQueue["Pending document/image attachments"]
        AnswerDocument["answerDocumentAttachment()"]
        AnswerImage["answerImageAttachment()"]
        CancelAnswer["cancelActiveDocumentAttachmentAnswer(), cancelActiveImageAttachmentAnswer()"]
    end
    
    subgraph "RAG Backend"
        RAGSession["RAG session proto-byte ABI"]
        SDKRAGAPI["RunAnywhere RAG APIs"]
    end
    
    subgraph "Chat Integration"
        AttachmentsInChat["attachments embedded in Chat messages"]
        CitationsDisplay["Sources/citations UI"]
    end
    
    DocumentsUI --> FileValidation
    FileValidation --> AttachmentQueue
    
    AttachmentQueue --> AnswerDocument
    AttachmentQueue --> AnswerImage
    AnswerDocument --> RAGSession
    AnswerImage --> RAGSession
    
    RAGSession --> SDKRAGAPI
    SDKRAGAPI --> ChatIntegration
    
    ChatIntegration --> AttachmentsInChat
    ChatIntegration --> CitationsDisplay
```

Sources: [examples/web/RunAnywhereAI/src/views/documents.ts:1-130]()

---

## Settings Feature

The Settings tab (`src/views/settings.ts`) provides user configuration and diagnostics:

- Allows modification of generation parameters (temperature, max tokens).
- Enables API configuration inputs (API key, base URL).
- Provides toggles for usage analytics and telemetry opt-in.
- Displays device and SDK information including version, platform, and storage.
- Indicates cross-origin isolation status for Web WASM pthread support.
- Includes links to GitHub, privacy policy, and about information.

**Settings UI Sections**

| Section | Description |
|---------|-------------|
| Generation | Temperature slider, max tokens slider |
| API Config | API key, Base URL (for cloud fallback) |
| Analytics | Opt-in toggle |
| Device Info | SDK version, browser/platform details |
| Storage Info | Used/total quota displayed |
| Cross-Origin | Cross-origin isolation status and explanation |

Sources: [examples/web/RunAnywhereAI/src/views/settings.ts:1-223]()

---

## Model Selection Sheet

The model selection sheet (`src/components/model-selection.ts`) is a key shared UI component used by tabs to pick, download, and load models:

- Supports filtering models by `ModelCategory` (Language, Vision, STT, TTS).
- Displays model statuses: `registered`, `downloading`, `downloaded`, `loading`, and `loaded`.
- Supports download progress with progress bars and cancellation.
- Implements quota checking with eviction dialog if model exceeds current OPFS capacity.
- Accepts a `coexist` option to selectively unload only models of the chosen category (used by Voice pipeline).
- Listens to SDK `models.hydrated` event to refresh statuses on model registry updates.

**Model Selection Flow**

```mermaid
graph TB
    ShowSheet["showModelSelectionSheet()<br/>src/components/model-selection.ts"]
    
    subgraph "Filtering and List"
        CategoryFilter["Filter models by ModelCategory"]
        RegistryQuery["ModelRegistry.listModels()"]
        FilteredModels["Filtered model list UI"]
    end
    
    subgraph "Model Statuses"
        RegisteredState["Registered (not downloaded)"]
        DownloadingState["Downloading with progress"]
        DownloadedState["Downloaded"]
        LoadingState["Loading model"]
        LoadedState["Loaded"]
        ErrorState["Error state with message"]
    end
    
    subgraph "Actions"
        DownloadButton["Trigger ModelManager.downloadModel()"]
        LoadButton["Trigger ModelManager.loadModel()"]
        QuotaCheck["ModelManager.checkDownloadFit()"]
        EvictionDialog["Eviction candidates UI"]
    end
    
    ShowSheet --> CategoryFilter
    CategoryFilter --> RegistryQuery
    RegistryQuery --> FilteredModels
    
    FilteredModels --> RegisteredState
    FilteredModels --> DownloadingState
    FilteredModels --> DownloadedState
    FilteredModels --> LoadingState
    FilteredModels --> LoadedState
    FilteredModels --> ErrorState
    
    RegisteredState --> DownloadButton
    DownloadingState --> DownloadButton
    DownloadedState --> LoadButton
    
    DownloadButton --> QuotaCheck
    QuotaCheck --> EvictionDialog
```

Sources: [examples/web/RunAnywhereAI/src/components/model-selection.ts:1-317]()

---

## Model Catalog

The Web Example Application seeds its model catalog using `src/services/model-catalog.ts`:

- Entries mirror iOS/Android catalogs for parity but omit very large models (>4GB) unsuitable for WASM constraints.
- Catalog entries include metadata: id, name, description, category, framework, format, download URL, size estimates, capabilities (thinking, LoRA support).
- Language models use llama.cpp backend with GGUF format.
- Multimodal and Vision models require multiple files (projector + main model).
- STT and TTS models are distributed as tar.gz archives extracted during download.
- The catalog is registered at application startup for the SDK to recognize.

**Model Catalog Sample**

| ID                     | Category   | Framework        | Download Size | Notes                                      |
|------------------------|------------|------------------|---------------|--------------------------------------------|
| `smollm2-360m-q8_0`    | Language   | LLamaCPP GGUF    | ~386 MB       | Small instruction-tuned LLM                |
| `qwen2.5-0.5b-instruct-q6_k` | Language | LLamaCPP GGUF    | ~650 MB       | Compact LLM; base for LoRA adapter         |
| `bonsai-1.7b-q1_0`     | Language   | LLamaCPP PrismML | ~248 MB       | 1-bit Bonsai model with thinking mode      |
| `smolvl-500m`          | Multimodal | LLamaCPP GGUF    | ~500 MB       | VLM requires projector and main model     |
| `whisper-tiny-english` | STT        | ONNX Sherpa      | ~30 MB        | Whisper ASR archive with onnx and tokens  |
| `piper-us-english-lessac` | TTS       | ONNX VITS        | ~60 MB        | Multi-speaker TTS with voice selector      |

Sources: [examples/web/RunAnywhereAI/src/services/model-catalog.ts:30-181]()

---

## Error Handling and Recovery

### WASM Crash Recovery

- The Vision tab detects WASM runtime errors (bounds check, unreachable instruction) emitted asynchronously.
- On error, it hides streaming output briefly, shows a recovery message, and lets the VLMWorkerBridge internally reload and recover.
- The live capture mode auto-restarts inference on the next frame to resume seamlessly.

### Tab Lifecycle Cleanup

- Each tab uses `onDeactivate()` lifecycle to release expensive resources:
  - Stops the webcam camera (Vision).
  - Cancels voice session and mic (Voice).
  - Cancels in-flight LLM generation (Chat).
  - Stops audio capture and transcription (Transcribe).
- This frees CPU and memory resources and prevents background CPU use.

### Model Loading Errors

- Loading errors (model missing or corrupted, WASM memory issues) are surfaced in model selection UI with error messages.
- The app anticipates large WASM heap constraints in the browser; models exceeding 4GB addressable limit are hidden.
- Downloads and loads are gated with quota check and eviction dialog.

Sources: [examples/web/RunAnywhereAI/src/views/vision.ts:440-460](), [examples/web/RunAnywhereAI/src/components/model-selection.ts:169-217](), [examples/web/RunAnywhereAI/src/app.ts:115-142]()

---

# Natural Language to Code Entities Mapping

The following diagrams illustrate key mappings from natural language UI concepts to concrete code entities in the Web Example Application.

## Feature Tabs to View Modules and Lifecycle

```mermaid
graph TD
    Chat["Chat Tab"] -->|initChatTab()| ChatView["src/views/chat.ts:176-184"]
    Vision["Vision Tab"] -->|initVisionTab()| VisionView["src/views/vision.ts:57-89"]
    Voice["Voice Tab"] -->|initVoiceTab()| VoiceView["src/views/voice.ts:152-176"]
    Transcribe["Transcribe Tab"] -->|initTranscribeTab()| TranscribeView["src/views/transcribe.ts"]
    Speak["Speak Tab"] -->|initSpeakTab()| SpeakView["src/views/speak.ts"]
    Storage["Storage Tab"] -->|initStorageTab()| StorageView["src/views/storage.ts"]
    Documents["Documents Tab"] -->|initDocumentsTab()| DocumentsView["src/views/documents.ts"]
    Settings["Settings Tab"] -->|initSettingsTab()| SettingsView["src/views/settings.ts"]
```

## Chat Feature Architecture to Code Entities

```mermaid
graph TD
    ChatUI["Chat UI"] --> MessagesArray["messages: ChatMessage[] (chat.ts:169)"]
    ChatUI --> ToolsEnabled["toolsEnabled boolean (chat.ts:172)"]
    ChatUI --> ModelSelectionPill["Model selection pill (model-selection.ts)"]
    ModelSelectionPill --> ShowSheet["showModelSelectionSheet() (model-selection.ts:13-52)"]
    ShowSheet --> ModelManager["RunAnywhere ModelManager APIs"]
    
    InputArea["Chat input area"] --> StreamingGen["sendStreaming() (chat.ts:520-567)"]
    InputArea --> ToolCallingGen["sendWithToolCalling() (chat.ts:572-683)"]
    
    ToolToggle["Tools toggle button"] --> RegisterTools["registerDemoTools() (chat.ts:249-371)"]
    RegisterTools --> WeatherTool["get_weather tool implementation"]
    RegisterTools --> TimeTool["get_current_time tool implementation"]
    RegisterTools --> CalcTool["calculate tool implementation"]
    
    StreamingGen --> TextGenAPI["RunAnywhere.TextGeneration.generateStream()"]
    ToolCallingGen --> ToolCallAPI["RunAnywhere.ToolCalling.generateWithTools()"]
```

Sources: [examples/web/RunAnywhereAI/src/views/chat.ts:1-707](), [examples/web/RunAnywhereAI/src/components/model-selection.ts:1-317](), [examples/web/RunAnywhereAI/src/app.ts:1-206]()

---

# Summary

The Web Example Application provides a comprehensive demonstration of the RunAnywhere SDK features:

- Chat: Streaming LLM with tool calling and conversation persistence.
- Vision: Live camera feed to VLM streaming inference off-main-thread.
- Voice: Integrated voice assistant pipeline using local STT/LLM/TTS and VAD.
- Transcribe: Batch and live speech recognition with recording and segmentation.
- Speak: Text-to-speech with multi-speaker support and playback.
- Storage: OPFS usage display and model management with eviction.
- Documents: RAG documents integration for conversational attachments.
- Settings: Configuration of SDK parameters, API keys, device info, and diagnostics.
- Shared Model Selection sheet for consistent UX across features.

This modular design separates concerns per feature tab and reuses core SDK facades like model registry and generation APIs. Deep integration with IndexedDB and browser storage ensures persistent state and resource management.

Sources: Aggregated from all above files.

---

