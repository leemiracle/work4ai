<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 13 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [preload.js](preload.js)
- [src/components/SettingsPage.tsx](src/components/SettingsPage.tsx)
- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/helpers/ipcHandlers.js](src/helpers/ipcHandlers.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)
- [src/types/electron.ts](src/types/electron.ts)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within OpenWhispr. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of core systems.

## Core Concepts

### Manager System
The "Manager" pattern is the primary architectural unit in the Electron main process. Each manager is a singleton class responsible for a specific domain (e.g., `WhisperManager`, `DatabaseManager`, `AudioManager`). They handle process lifecycles, hardware interaction, and state persistence.
*   **Implementation:** Managers are initialized in the main process and exposed to the renderer via IPC handlers.
*   **Sources:** [src/helpers/ipcHandlers.js:1-17](), [package.json:5-5]()

### Reasoning Route
A decision logic used by the `AudioManager` to determine if a transcription should be post-processed by an LLM (Cleanup) or sent to a specialized agent (Voice Agent).
*   **Key Function:** `resolveDictationRouteKind` [src/helpers/audioManager.js:81-84]()
*   **Data Flow:**
    1.  Transcription text is received from the STT engine.
    2.  `detectAgentName` [src/helpers/audioManager.js:79-79]() checks for trigger keywords.
    3.  If triggered, the route is set to `kind: "agent"`, routing to `dictationAgentModel`.
    4.  Otherwise, if `useCleanupModel` is enabled, the route is `kind: "cleanup"`.
*   **Sources:** [src/helpers/audioManager.js:79-84](), [src/services/ReasoningService.ts:1-10]()

## Transcription Jargon

### VAD (Voice Activity Detection)
The system used to detect when a human is speaking versus silence or background noise. OpenWhispr uses **Silero VAD** to gate the local Whisper engine, preventing the model from processing "hallucinated" text during silence.
*   **Implementation:** The binary `ggml-silero-v5.1.2.bin` is downloaded and resolved through `WhisperManager`.
*   **Configuration:** `DEFAULT_WHISPER_VAD_CONFIG` [src/helpers/ipcHandlers.js:120-123]() and `sanitizeWhisperVadConfig`.
*   **Sources:** [src/helpers/ipcHandlers.js:120-123](), [package.json:71-71]()

### BYOK (Bring Your Own Key)
A mode where the user provides their own API keys for providers like OpenAI, Groq, or Mistral instead of using the managed OpenWhispr Cloud service.
*   **Implementation:** Handled via `ReasoningService` and `AudioManager`. The `BYOK_KEY_BRIDGES` in `preload.js` define the IPC channels for getting and saving these keys.
*   **Key Validation:** `isValidApiKey(key, provider)` (implicitly handled by the provider's API) prevents usage of placeholder strings.
*   **Sources:** [preload.js:7-34](), [src/services/ReasoningService.ts:170-179]()

### Streaming Finalization
The process of closing a real-time WebSocket connection to a provider (AssemblyAI, Deepgram, or OpenAI Realtime) and receiving the final corrected transcript.
*   **Functions:** `finalize()`, `stop()`, `onFinal()` are mapped per provider in `STREAMING_PROVIDERS` (not explicitly shown in provided snippets, but implied by `AssemblyAiStreaming`, `DeepgramStreaming`, `OpenAIRealtimeStreaming` in `ipcHandlers.js`).
*   **Sources:** [src/helpers/ipcHandlers.js:60-64]()

## Technical Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **PCM16** | Pulse Code Modulation, 16-bit. The standard raw audio format used for local inference and downsampling. | [src/utils/audioUtils.js:2-2]() |
| **GGUF** | The file format used for local LLM models (llama.cpp) and Whisper models. | [package.json:53-53]() |
| **Thinking Suppression** | Logic to hide `<think>` tags or internal reasoning tokens from the user UI during LLM streaming. | [src/services/ReasoningService.ts:35-35]() |
| **IPC Bridge** | The `electronAPI` object exposed to the frontend via `contextBridge` to call backend functions. | [preload.js:63-136]() |
| **Semantic Reindexing** | The process of generating vector embeddings for all notes and storing them in Qdrant for similarity search. | [package.json:68-68]() |
| **Diarization** | The process of partitioning an audio stream into homogeneous segments according to the speaker identity. | [src/types/electron.ts:217-217](), [src/helpers/ipcHandlers.js:93-93]() |
| **InferenceMode** | Defines the routing strategy for AI model inference, such as `openwhispr`, `providers`, `local`, `self-hosted`, or `enterprise`. | [src/types/electron.ts:12-12](), [src/services/ReasoningService.ts:83-92]() |
| **PolicyFailureMetadata** | An interface describing errors related to policy enforcement, including error messages, codes, and minimum app versions. | [src/types/electron.ts:18-24]() |
| **TranscriptionErrorCode** | A union type defining various error codes that can occur during transcription, such as `TIMEOUT`, `NETWORK`, `API_KEY_MISSING`, etc. | [src/types/electron.ts:61-73]() |

## System Architecture Diagrams

### Natural Language to Code: Transcription Pipeline
This diagram bridges the user's voice command to the specific code entities that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Hey Agent, take a note...'"]
    end

    subgraph "Code Entity Space (Renderer)"
        B["useAudioRecording.js"]
        C["AudioManager.js"]
    end

    subgraph "Code Entity Space (Main Process)"
        D["ipcHandlers.js: 'db-save-transcription'"]
        E["WhisperManager (local)"]
        F["Cloud Transcription Service"]
    end

    A --> B[src/hooks/useAudioRecording.js:38-41]()
    B -- "startRecording()" --> C[src/helpers/audioManager.js:111-111]()
    C -- "ipcRenderer.invoke('db-save-transcription')" --> D[preload.js:125-126]()
    C -- "transcribeWithTinfoil()" --> F[src/helpers/ipcHandlers.js:71-71]()
    C -- "transcribeWithGemini()" --> F[src/helpers/ipcHandlers.js:72-72]()
    C -- "whisper.transcribe()" --> E
```
**Sources:** [src/hooks/useAudioRecording.js:38-41](), [src/helpers/audioManager.js:111-111](), [preload.js:125-126](), [src/helpers/ipcHandlers.js:71-72]()

### Natural Language to Code: Reasoning & Actions
How a transcript is transformed into an "Action" or "Enhanced Note" via the Reasoning Service.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Raw Transcript Text"]
    end

    subgraph "Code Entity Space"
        RS["ReasoningService.ts"]
        AM["AudioManager.js: resolveDictationRouteKind"]
        SS["settingsStore.js: getEffectiveCleanupModel"]
        DB["preload.js: saveNote"]
    end

    Input --> AM[src/helpers/audioManager.js:81-84]()
    AM -- "Check Settings" --> SS[src/stores/settingsStore.js:45-46]()
    AM -- "Request AI" --> RS[src/services/ReasoningService.ts:104-104]()
    RS -- "Processed Content" --> DB[preload.js:137-138]()
```
**Sources:** [src/helpers/audioManager.js:81-84](), [src/services/ReasoningService.ts:104-104](), [src/stores/settingsStore.js:45-46](), [preload.js:137-138]()

## Security & Persistence

### Master Key
A 32-byte encryption key used to secure user API keys. It is stored in the OS-native keyring (Keychain, Credential Manager, or libsecret).
*   **Library:** `@napi-rs/keyring` [package.json:27-27]()
*   **Encryption:** AES-256-GCM.
*   **Sources:** [package.json:27-27]()

### Triple-Storage Pattern
The strategy for persisting sensitive data across the application:
1.  **OS Keyring:** Stores the Master Key via `@napi-rs/keyring`.
2.  **SQLite:** Stores transcriptions, notes, and folders via `DatabaseManager`.
3.  **Local Storage / .env:** Stores non-sensitive application settings and isolated environment variables.
*   **Sources:** [src/helpers/ipcHandlers.js:13-13](), [src/types/electron.ts:125-128]()

## Build & Environment Symbols

*   **`ASAR`**: Electron Archive format. Native binaries must be unpacked from ASAR to execute correctly. [package.json:31-31]()
*   **`OZONE_PLATFORM`**: Used on Linux to force X11/XWayland for transparent window support.
*   **`Vite`**: The build tool and dev server used for the React renderer process. [package.json:30-30]()
*   **`electron-builder`**: The tool used to package the application for distribution across macOS, Windows, and Linux. [package.json:32-32]()
*   **`concurrently`**: Used to run both the Electron main process and Vite dev server during development. [package.json:26-26]()

**Sources:** [package.json:26-32]()