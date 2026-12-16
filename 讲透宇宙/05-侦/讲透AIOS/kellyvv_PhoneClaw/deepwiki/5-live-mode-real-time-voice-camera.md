<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 5 Live Mode (Real-Time Voice & Camera) · fetched 2026-11-16 -->

# Live Mode (Real-Time Voice & Camera)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Live/Core/LiveModeEngine.swift](Live/Core/LiveModeEngine.swift)
- [Live/Core/VoiceTurnController.swift](Live/Core/VoiceTurnController.swift)
- [Live/Turn/LiveOutputParser.swift](Live/Turn/LiveOutputParser.swift)
- [Live/Turn/LiveTurnProcessor.swift](Live/Turn/LiveTurnProcessor.swift)

</details>



Live Mode is PhoneClaw's low-latency, real-time interaction subsystem. It orchestrates a continuous pipeline of Voice Activity Detection (VAD), Automatic Speech Recognition (ASR), Multimodal LLM inference (Text + Vision), and Text-to-Speech (TTS). Unlike the standard chat interface, Live Mode uses a specialized state machine to handle interruptions, visual grounding via the camera, and conversation markers for fluid turn-taking.

## System Architecture

The orchestration is centered around the `LiveModeEngine`, which manages the lifecycle of a "Live Turn." The engine coordinates several independent services through a shared `AVAudioEngine` (managed by `LiveAudioIO`) to ensure Acoustic Echo Cancellation (AEC) and low-latency audio routing.

### Live Mode Data Flow
The following diagram illustrates how raw sensor data is transformed into agent actions and speech:

**Live Mode Orchestration Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Mic["Microphone Input"]
        Cam["LiveCameraService"]
    end

    subgraph "Core Orchestration (LiveModeEngine)"
        VAD["VADService (Silero)"]
        VTC["VoiceTurnController"]
        ASR["ASRService (WhisperKit)"]
        LTP["LiveTurnProcessor"]
    end

    subgraph "Inference & Logic"
        INF["InferenceService (LiteRT/MLX)"]
        LOP["LiveOutputParser"]
    end

    subgraph "Output Space"
        TTS["TTSService (VITS/Piper)"]
        Orb["LiveOrb (UI)"]
    end

    Mic --> VAD
    VAD -- "speechStart/End" --> VTC
    VTC -- "Confirmed Samples" --> ASR
    ASR -- "Transcript" --> LTP
    Cam -- "CIImage" --> LTP
    LTP -- "Prompt + Image" --> INF
    INF -- "Token Stream" --> LOP
    LOP -- "Speech Tokens" --> TTS
    LOP -- "Skill Call" --> LTP
    TTS --> Orb
```
Sources: [Live/Core/LiveModeEngine.swift:97-112](), [Live/Turn/LiveTurnProcessor.swift:9-15]()

## Key Subsystems

### Audio Pipeline: VAD, ASR & TTS
The audio stack is designed for "Pipecat-style" interruption semantics. The `VADService` detects speech boundaries, while the `ASRService` provides streaming transcripts. To prevent the assistant from hearing itself, the system utilizes a shared `AVAudioEngine` with AEC enabled.
*   **VAD:** Powered by Silero VAD via FluidAudio.
*   **ASR:** Primary path uses WhisperKit; fallback to `sherpa-onnx`.
*   **TTS:** Uses VITS (for Chinese) and Piper (for English).

For details, see [Audio Pipeline: VAD, ASR & TTS](#5.1).

### Turn Processing & Output Parsing
Live Mode handles turns differently than text chat. It uses a specialized `VoiceTurnController` to manage the "grace window" between speech segments and a `LiveOutputParser` to handle streaming LLM markers.
*   **Markers:** The LLM uses markers like `✓` (Complete), `○` (Interrupted), and `◐` (Thinking) to signal its state [Live/Core/LiveModeEngine.swift:5-22]().
*   **Barge-in:** The system supports interruptions where user speech can cancel ongoing TTS playback [Live/Core/LiveModeEngine.swift:105-109]().

For details, see [Turn Processing & Output Parsing](#5.2).

### Live Mode UI & Camera
The visual experience is centered around the **LiveOrb**, a shader-based fluid visualizer that reacts to audio frequencies. The `LiveCameraService` provides real-time frames to the `LiveTurnProcessor`, allowing the model to "see" the user's environment during the conversation.

For details, see [Live Mode UI & Camera](#5.3).

### Live Model Management
Because Live Mode requires specific high-performance models for ASR and TTS (often distinct from the main LLM), it has a dedicated download and installation pipeline. This ensures that voice assets are optimized for the device's NPU/GPU.

For details, see [Live Model Download & Installation](#5.4).

## Implementation Details

### Turn Lifecycle State Machine
The `VoiceTurnController` manages the user's speaking state, decoupling raw VAD signals from actual turn confirmation to prevent jitter.

| State | Trigger | Action |
| :--- | :--- | :--- |
| `listening` | Default | Waiting for `speechStart` |
| `recording` | `handleSpeechStart()` | Accumulating PCM samples [VoiceTurnController.swift:81]() |
| `pendingStop` | `handleSpeechEnd()` | Starting `graceWindow` (100ms) [VoiceTurnController.swift:99]() |
| `confirmed` | Grace Expired | Triggering `onTurnConfirmed` [VoiceTurnController.swift:110]() |

Sources: [Live/Core/VoiceTurnController.swift:22-30](), [Live/Core/VoiceTurnController.swift:34-38]()

### Output Stream Parsing
The `LiveOutputParser` is a state machine that consumes raw LLM tokens and yields semantic events.

**Parser State Transitions**
```mermaid
stateDiagram-v2
    [*] --> awaitingMarker
    awaitingMarker --> streamingResponse : "Found ✓"
    awaitingMarker --> finished : "Found ○ or ◐"
    streamingResponse --> collectingToolCall : "Found <tool_call>"
    collectingToolCall --> finished : "Found </tool_call>"
    streamingResponse --> finished : "Stream End"
    finished --> [*]
```
Sources: [Live/Turn/LiveOutputParser.swift:10-30](), [Live/Turn/LiveOutputParser.swift:36-41]()

### Code Entity Map: Engine to Inference
This diagram bridges the high-level `LiveModeEngine` orchestration to the underlying `InferenceService` and `LiveOutputParser`.

| High-Level System | Code Entity (Class/Protocol) | File Path |
| :--- | :--- | :--- |
| **Orchestrator** | `LiveModeEngine` | [Live/Core/LiveModeEngine.swift:115]() |
| **Turn Logic** | `VoiceTurnController` | [Live/Core/VoiceTurnController.swift:32]() |
| **Turn Processor** | `LiveTurnProcessor` | [Live/Turn/LiveTurnProcessor.swift:28]() |
| **Token Parser** | `LiveOutputParser` | [Live/Turn/LiveOutputParser.swift:32]() |
| **Prompt Logic** | `PromptBuilder` | [PromptBuilder.swift]() |

Sources: [Live/Core/LiveModeEngine.swift](), [Live/Turn/LiveTurnProcessor.swift](), [Live/Turn/LiveOutputParser.swift]()

---

