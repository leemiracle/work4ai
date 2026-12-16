<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Grok Voice Plugin · fetched 2026-11-19 -->

# Grok Voice Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli-for-agent/.cursor-plugin/plugin.json](cli-for-agent/.cursor-plugin/plugin.json)
- [grok-voice/.cursor-plugin/plugin.json](grok-voice/.cursor-plugin/plugin.json)
- [grok-voice/LICENSE](grok-voice/LICENSE)
- [grok-voice/README.md](grok-voice/README.md)
- [grok-voice/assets/logo.png](grok-voice/assets/logo.png)
- [grok-voice/assets/logo.svg](grok-voice/assets/logo.svg)
- [grok-voice/skills/add-dictation/SKILL.md](grok-voice/skills/add-dictation/SKILL.md)
- [grok-voice/skills/add-read-aloud/SKILL.md](grok-voice/skills/add-read-aloud/SKILL.md)
- [grok-voice/skills/add-voice/SKILL.md](grok-voice/skills/add-voice/SKILL.md)

</details>



The `grok-voice` plugin (`[grok-voice/.cursor-plugin/plugin.json:1-34]`) extends applications with xAI voice capabilities. It provides four core skills: real-time bidirectional speech-to-speech (`add-voice`), batch and streaming speech-to-text dictation (`add-dictation`), batch and streaming text-to-speech read-aloud (`add-read-aloud`), and a log-driven debugging and fix loop (`debug-voice`) (`[grok-voice/README.md:1-12]`).

---

## 1. Skill Architecture Overview

The plugin organizes its automation assets under convention-based skill directories. Each skill targets specific audio modalities and interaction patterns:

- **`add-voice`**: Wires bidirectional WebSocket communication (`wss://api.x.ai/v1/realtime`), ephemeral token minting via `POST /v1/realtime/client_secrets`, and browser/app microphone streams (`[grok-voice/skills/add-voice/SKILL.md:1-44]`).
- **`add-dictation`**: Implements speech-to-text (STT) processing via `POST https://api.x.ai/v1/stt` (batch) and `wss://api.x.ai/v1/stt` (streaming) (`[grok-voice/skills/add-dictation/SKILL.md:25-31]`).
- **`add-read-aloud`**: Implements text-to-speech (TTS) generation via `POST https://api.x.ai/v1/tts` (batch) and `wss://api.x.ai/v1/tts` (streaming) (`[grok-voice/skills/add-read-aloud/SKILL.md:21-27]`).
- **`debug-voice`**: Installs a developer-only logging sink (`.voice-logs/<sessionId>.ndjson`) and a symptom-to-signature resolution map (`[grok-voice/README.md:10]`, `[grok-voice/skills/add-voice/SKILL.md:109-112]`).

Sources: `[grok-voice/.cursor-plugin/plugin.json:1-34]`, `[grok-voice/README.md:1-17]`, `[grok-voice/skills/add-voice/SKILL.md:1-10]`, `[grok-voice/skills/add-dictation/SKILL.md:1-10]`, `[grok-voice/skills/add-read-aloud/SKILL.md:1-9]`

---

## 2. Real-Time Speech-to-Speech (`add-voice`)

The `add-voice` skill establishes a full-duplex session using `wss://api.x.ai/v1/realtime?model=grok-voice-latest` (`[grok-voice/skills/add-voice/SKILL.md:17-43]`). Because browsers cannot securely attach long-lived API keys to WebSocket headers or handle direct server-side bearer tokens safely in client bundles, authentication relies on ephemeral client secrets minted via `POST /v1/realtime/client_secrets` (`[grok-voice/skills/add-voice/SKILL.md:36-39]`).

### Client Secret Minting & Connection Flow

1. **Server Secret Generation**: The application backend requests an ephemeral client secret via `POST https://api.x.ai/v1/realtime/client_secrets` using the server-side `XAI_API_KEY` (`[grok-voice/skills/add-voice/SKILL.md:37-38]`).
2. **Subprotocol Authentication**: The client establishes a WebSocket connection to `wss://api.x.ai/v1/realtime?model=grok-voice-latest`, passing the ephemeral secret via the browser `sec-websocket-protocol` header format: `xai-client-secret.<token>` (`[grok-voice/skills/add-voice/SKILL.md:38,64-65]`).
3. **Session Initialization**: Upon opening the socket, the client sends a `session.update` event configuring parameters such as `voice` (defaulting to `"eve"`), instructions, and `turn_detection: { type: "server_vad" }` (`[grok-voice/skills/add-voice/SKILL.md:43,68-75]`).

```mermaid
title "Speech-to-Speech Realtime Data Flow and Code Entities"
graph TD
    BrowserClient["BrowserClient"] -->|"POST /v1/realtime/client_secrets"| BackendRelay["BackendRelay"]
    BackendRelay -->|"Bearer XAI_API_KEY"| xAIAPI["xAIAPI"]
    xAIAPI -->|"Ephemeral Token"| BackendRelay
    BackendRelay -->|"xai-client-secret.<token>"| BrowserClient
    BrowserClient -->|"wss://api.x.ai/v1/realtime?model=grok-voice-latest"| xAIRealtimeWS["xAIRealtimeWS"]
    AudioContext["AudioContext"] -->|"input_audio_buffer.append / PCM 24kHz"| xAIRealtimeWS
    xAIRealtimeWS -->|"response.output_audio.delta"| AudioPlayer["AudioPlayer"]
```
Sources: `[grok-voice/skills/add-voice/SKILL.md:36-84]`

---

## 3. Speech-to-Text Dictation (`add-dictation`)

The `add-dictation` skill supports two execution modes:

- **Batch Mode (`POST https://api.x.ai/v1/stt`)**: Accepts multipart form uploads (`file` or `url`, up to 500 MB) and automatically detects audio containers (`WAV`, `MP3`, `OGG`, `Opus`, `FLAC`, `AAC`, `MP4`, `M4A`, `MKV`, `WebM`) (`[grok-voice/skills/add-dictation/SKILL.md:27-29,47-48]`). Model selection relies on the latest listed model (e.g., `grok-voice-transcribe-2.0`) (`[grok-voice/skills/add-dictation/SKILL.md:23]`).
- **Streaming Mode (`wss://api.x.ai/v1/stt`)**: Requires a backend relay to manage authentication (`Authorization: Bearer ${process.env.XAI_API_KEY}`) and forward binary PCM frames (`16 kHz`, `100 ms frames = 3,200 bytes`) (`[grok-voice/skills/add-dictation/SKILL.md:30,89-104]`).

### Audio Event Protocol

Clients handle incoming JSON events from `wss://api.x.ai/v1/stt`:
- `transcript.created`: Signals readiness to receive audio buffers (`[grok-voice/skills/add-dictation/SKILL.md:118]`).
- `transcript.partial`: Delivers interim (`is_final: false`), chunk-final (`is_final: true`), or speech-final (`speech_final: true`) text updates (`[grok-voice/skills/add-dictation/SKILL.md:119-122]`).
- `error`: Transmits exception payloads that typically trigger socket closure (`[grok-voice/skills/add-dictation/SKILL.md:97]`).

Sources: `[grok-voice/skills/add-dictation/SKILL.md:1-123]`

---

## 4. Text-to-Speech Read Aloud (`add-read-aloud`)

The `add-read-aloud` skill renders speech outputs from textual inputs:

- **Batch Mode (`POST https://api.x.ai/v1/tts`)**: The default path for assistant reply speaker buttons. It transmits JSON payloads containing `text`, `voice_id`, and `language` (`"auto"` or BCP-47 codes), returning an audio stream (defaulting to MP3 at 24 kHz / 128 kbps) (`[grok-voice/skills/add-read-aloud/SKILL.md:25,53-75]`). Function helper `speak()` handles request formation and error mapping (`[grok-voice/skills/add-read-aloud/SKILL.md:58-75]`).
- **Streaming Mode (`wss://api.x.ai/v1/tts`)**: Routed through a backend relay to support live synthesis before full text generation completes, handling inputs exceeding 15,000 characters (`[grok-voice/skills/add-read-aloud/SKILL.md:26,49]`).

```mermaid
title "Dictation and Read-Aloud Processing Pipeline"
graph TD
    ClientApp["ClientApp / MediaRecorder"] -->|"FormData / POST /api/dictation"| ServerRoute["transcribe() / POST /v1/stt"]
    ServerRoute -->|"Multipart Form"| xAISttAPI["xAI STT API"]
    ClientApp2["ClientApp / Audio"] -->|"JSON / POST /api/tts"| ServerTtsRoute["speak() / POST /v1/tts"]
    ServerTtsRoute -->|"JSON Payload"| xAITtsAPI["xAI TTS API"]
    xAITtsAPI -->|"Audio Stream"| ServerTtsRoute
    ServerTtsRoute -->|"Blob URL"| ClientApp2
```
Sources: `[grok-voice/skills/add-dictation/SKILL.md:41-71]`, `[grok-voice/skills/add-read-aloud/SKILL.md:21-76]`

---

## 5. Batch vs Streaming Decision Guide

| Modality | Batch Endpoint | Streaming Endpoint | Recommended Use Case |
| --- | --- | --- | --- |
| **Dictation (STT)** | `POST /v1/stt` (`[grok-voice/skills/add-dictation/SKILL.md:29]()`) | `wss://api.x.ai/v1/stt` (`[grok-voice/skills/add-dictation/SKILL.md:30]()`) | Use batch for composer mic buttons and file uploads; use streaming for live captions and push-to-talk. |
| **Read Aloud (TTS)** | `POST /v1/tts` (`[grok-voice/skills/add-read-aloud/SKILL.md:25]()`) | `wss://api.x.ai/v1/tts` (`[grok-voice/skills/add-read-aloud/SKILL.md:26]()`) | Use batch for assistant message speaker buttons; use streaming when audio must precede full text generation. |
| **Speech-to-Speech** | N/A | `wss://api.x.ai/v1/realtime` (`[grok-voice/skills/add-voice/SKILL.md:17]()`) | Use real-time sockets for bidirectional conversational voice agents. |

Sources: `[grok-voice/skills/add-dictation/SKILL.md:27-31]`, `[grok-voice/skills/add-read-aloud/SKILL.md:21-28]`, `[grok-voice/skills/add-voice/SKILL.md:17-43]`

---

## 6. Debugging Voice Sessions (`debug-voice`)

The `debug-voice` skill provides a structured diagnostic pipeline for troubleshooting audio integration errors. It establishes a local logging sink (`POST /api/voice/log` writing to gitignored `.voice-logs/<sessionId>.ndjson`) that reduces audio payloads to byte counts and captures state transitions (`[grok-voice/README.md:10]`, `[grok-voice/skills/add-voice/SKILL.md:109-110]`).

```mermaid
title "Voice Session Debugging and Fix Pipeline"
graph TD
    VoiceSessionClient["VoiceSessionClient"] -->|"POST /api/voice/log (Byte Counts)"| LogSinkEndpoint["LogSinkEndpoint"]
    LogSinkEndpoint -->|"Write NDJSON"| VoiceLogDirectory["VoiceLogDirectory[.voice-logs/]"]
    DeveloperReport["DeveloperReport"] -->|"Match Symptom to Signature"| DebugVoiceSkill["DebugVoiceSkill"]
    VoiceLogDirectory -->|"Inspect Traces"| DebugVoiceSkill
    DebugVoiceSkill -->|"Apply Targeted Fix"| AppImplementation["AppImplementation"]
```
Sources: `[grok-voice/README.md:1-16]`, `[grok-voice/skills/add-voice/SKILL.md:109-117]`

---

