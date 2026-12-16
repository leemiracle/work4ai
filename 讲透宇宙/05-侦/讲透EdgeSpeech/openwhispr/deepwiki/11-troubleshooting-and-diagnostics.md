<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 11 Troubleshooting and Diagnostics · fetched 2026-11-25 -->

# Troubleshooting and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LOCAL_WHISPER_SETUP.md](LOCAL_WHISPER_SETUP.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/network-allowlist.md](docs/network-allowlist.md)
- [src/components/MeetingRecordingMount.tsx](src/components/MeetingRecordingMount.tsx)
- [src/stores/meetingRecordingStore.ts](src/stores/meetingRecordingStore.ts)

</details>



This page documents OpenWhispr's diagnostic systems, health monitoring mechanisms, and troubleshooting patterns for common issues. It covers dependency verification, audio recording diagnostics, transcription pipeline errors, server health checks, and platform-specific troubleshooting strategies.

## Overview

OpenWhispr implements multi-layered diagnostics that verify dependencies, monitor server health, and provide detailed error reporting throughout the transcription pipeline.

```mermaid
graph TB
    subgraph "Startup Diagnostics"
        Init["Application Initialization"]
        DepCheck["Dependency Verification"]
        ServerPrewarm["Server Pre-warming"]
    end
    
    subgraph "Dependency Checks"
        FFmpegCheck["getFFmpegPath()<br/>cached resolution"]
        WhisperBinary["getServerBinaryPath()<br/>whisper-server"]
        ParakeetBinary["getWsBinaryPath()<br/>sherpa-onnx-ws"]
        LlamaBinary["llama-server<br/>binary resolution"]
    end
    
    subgraph "Runtime Health Monitoring"
        AudioDiag["Audio Recording<br/>Device Detection<br/>Permission Checks"]
        ServerHealth["Server Health Checks<br/>HTTP/WebSocket polling<br/>5s intervals"]
        PasteDiag["Paste Operation<br/>Binary availability<br/>Error handling"]
        MeetingDiag["Meeting Recording<br/>System Audio Access<br/>Mic Capture Status"]
    end
    
    subgraph "Error Reporting"
        Logger["DebugLogger<br/>Structured logging"]
        ErrorCodes["Error Codes<br/>AUTH_REQUIRED<br/>OFFLINE<br/>etc."]
        UserFeedback["User Error Messages<br/>onError callbacks"]
    end
    
    Init --> DepCheck
    DepCheck --> FFmpegCheck
    DepCheck --> WhisperBinary
    DepCheck --> ParakeetBinary
    DepCheck --> LlamaBinary
    DepCheck --> ServerPrewarm
    
    ServerPrewarm --> ServerHealth
    
    AudioDiag --> Logger
    ServerHealth --> Logger
    PasteDiag --> Logger
    MeetingDiag --> Logger
    
    Logger --> ErrorCodes
    ErrorCodes --> UserFeedback
```
**Sources:** [src/helpers/debugLogger.js:34-47](), [src/services/LocalReasoningService.ts:96-108](), [src/stores/meetingRecordingStore.ts:99-102]()

---

## Common Issues and Fixes

The application handles various failure modes ranging from hardware permission denials to architecture mismatches. Most issues can be diagnosed via the "Quick Diagnostics" commands or by checking the status of bundled binaries like `FFmpeg` and `whisper.cpp`.

For detailed resolution steps for microphone permissions, empty transcriptions, and platform-specific clipboard issues (especially Linux Wayland), see [Common Issues and Fixes](#11.1).

### Quick Diagnostic Commands
| Check | Command |
|-------|---------|
| Host architecture | `uname -m` |
| Node architecture | `node -p "process.arch"` |
| FFmpeg availability | `ffmpeg -version` |
| whisper.cpp install | `which whisper` or `which whisper-cpp` |

**Sources:** [TROUBLESHOOTING.md:3-10](), [TROUBLESHOOTING.md:14-23]()

---

## Logging, Debug Mode, and Tests

OpenWhispr uses a custom `DebugLogger` class to manage structured logs across the main and renderer processes.

### DebugLogger System
The `DebugLogger` handles log levels (`trace`, `debug`, `info`, `warn`, `error`, `fatal`) and supports file logging to the user data directory. It serializes complex objects and Errors into readable JSON formats.

*   **Log Location (Windows):** `%APPDATA%\OpenWhisper\logs\`
*   **Enabling Debug Mode:** Pass `--log-level=debug` as a command-line argument or set the `OPENWHISPR_LOG_LEVEL` environment variable.

### Audio Diagnostics (Speech Gating)
The system uses diagnostic logic to filter out silence or insufficient audio energy before processing. This prevents empty transcription entries in the history. For meeting recordings, specific statuses like `micCaptureStatus` and `systemAudioSilentWarning` are tracked in the `meetingRecordingStore` to indicate audio input issues [src/stores/meetingRecordingStore.ts:102-105]().

```mermaid
graph LR
    subgraph "Audio Signal Processing"
        Input["Audio Window"]
        Gate["localSpeechGate.js"]
        Decision["Decision Result"]
    end

    subgraph "Code Entities"
        RMS["SILENCE_RMS_THRESHOLD"]
        Peak["SPEECH_WINDOW_PEAK_THRESHOLD"]
        Record["recordLocalSpeechWindow()"]
        GetDec["getLocalSpeechGateDecision()"]
        MicCaptureStatus["micCaptureStatus"]
        SystemAudioSilentWarning["systemAudioSilentWarning"]
    end

    Input --> Record
    Record --> RMS
    Record --> Peak
    RMS --> GetDec
    Peak --> GetDec
    GetDec --> Decision
    Decision --> MicCaptureStatus
    Decision --> SystemAudioSilentWarning
```

For details on enabling debug mode, log file rotation, and running helper tests, see [Logging, Debug Mode, and Tests](#11.2).

**Sources:** [src/helpers/debugLogger.js:5-12](), [src/helpers/debugLogger.js:105-108](), [src/helpers/debugLogger.js:177-210](), [TROUBLESHOOTING.md:166-166](), [src/stores/meetingRecordingStore.ts:102-105]()

---

## Local Transcription Troubleshooting

Local transcription relies on `whisper.cpp` and model files stored in `~/.cache/openwhispr/whisper-models/`. Common failure points include:
*   **Missing Binaries:** If running from source, users must run `npm run download:whisper-cpp` [LOCAL_WHISPER_SETUP.md:55-56]().
*   **Model Selection:** Performance varies significantly between `tiny` (75MB) and `large` (3GB) models [LOCAL_WHISPER_SETUP.md:17-24]().
*   **GPU Acceleration:** OpenWhispr automatically falls back to CPU if GPU acceleration fails or is unsupported, displaying a notice [TROUBLESHOOTING.md:104-105]().
*   **Local Reasoning:** Managed by `LocalReasoningService`, which interfaces with `llama-server` via `modelManager`.

| Model | Size | RAM | Best For |
|-------|------|-----|----------|
| tiny | 75MB | ~1GB | Quick notes |
| base | 142MB | ~1GB | Recommended |
| small | 466MB | ~2GB | Professional use |
| medium | 1.5GB | ~5GB | High accuracy |
| large | 3GB | ~10GB | Maximum quality |

**Sources:** [LOCAL_WHISPER_SETUP.md:17-24](), [LOCAL_WHISPER_SETUP.md:41-45](), [src/services/LocalReasoningService.ts:13-66](), [src/services/LocalReasoningService.ts:96-108](), [TROUBLESHOOTING.md:104-105](), [LOCAL_WHISPER_SETUP.md:55-56]()

---

## Diagnostic IPC and Health Checks

The application monitors the health of internal servers (Whisper, Llama, Parakeet) through automated checks. `LocalReasoningService` specifically checks for `llama-server` availability before attempting inference. Meeting recording errors are reported via `useMeetingRecordingStore` and displayed as toasts [src/components/MeetingRecordingMount.tsx:175-182](). Network connectivity for cloud services is also crucial, with a detailed allowlist provided for firewall configurations [docs/network-allowlist.md:1-73]().

```mermaid
graph TD
    subgraph "Health Check Loop"
        Service["LocalReasoningService"]
        Mgr["modelManager"]
        Check["isAvailable()"]
        Ens["ensureLlamaCpp()"]
        MeetingStore["useMeetingRecordingStore"]
        Toast["useToast()"]
    end

    subgraph "Status Monitoring"
        GetModels["getModelsWithStatus()"]
        LogReason["logReasoning()"]
        ErrorState["error / errorNonce"]
        SystemAudioSilent["systemAudioSilentWarning"]
    end

    Service -->|calls| Check
    Check -->|calls| Ens
    Ens -->|verifies| Binary["llama-server binary"]
    Service -->|calls| GetModels
    Service -->|logs via| LogReason
    MeetingStore --> ErrorState
    MeetingStore --> SystemAudioSilent
    ErrorState --> Toast
    SystemAudioSilent --> Toast
```

**Sources:** [src/services/LocalReasoningService.ts:96-108](), [src/services/LocalReasoningService.ts:111-115](), [src/helpers/debugLogger.js:232-234](), [src/components/MeetingRecordingMount.tsx:175-182](), [docs/network-allowlist.md:1-73](), [src/stores/meetingRecordingStore.ts:102-105]()

---

