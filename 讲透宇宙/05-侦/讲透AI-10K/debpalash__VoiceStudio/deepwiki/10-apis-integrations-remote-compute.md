<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · page 10 APIs, Integrations & Remote Compute · fetched 2026-11-19 -->

# APIs, Integrations & Remote Compute

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/dependencies.py](backend/api/dependencies.py)
- [backend/api/routers/media_tools.py](backend/api/routers/media_tools.py)
- [backend/core/path_authorization.py](backend/core/path_authorization.py)
- [backend/mcp_server.py](backend/mcp_server.py)
- [backend/services/media_tools.py](backend/services/media_tools.py)
- [docs/api-auth.md](docs/api-auth.md)
- [docs/electron-tools.md](docs/electron-tools.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/remote-gpu.md](docs/remote-gpu.md)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_ffmpeg_filter_file_2236.py](tests/test_ffmpeg_filter_file_2236.py)
- [tests/test_loopback_server_mode.py](tests/test_loopback_server_mode.py)
- [tests/test_mcp_mount.py](tests/test_mcp_mount.py)
- [tests/test_mcp_timeouts_2040.py](tests/test_mcp_timeouts_2040.py)
- [tests/test_media_tools.py](tests/test_media_tools.py)
- [tests/test_models_dir_setting.py](tests/test_models_dir_setting.py)
- [tests/test_network_middleware.py](tests/test_network_middleware.py)
- [tests/test_network_share_lifecycle.py](tests/test_network_share_lifecycle.py)
- [tests/test_port_in_use_exit.py](tests/test_port_in_use_exit.py)

</details>



This section provides a high-level overview of VoiceStudio's external-facing APIs, integration points, and support for distributed remote computation. VoiceStudio is built around a powerful local-first desktop application but also exposes its core voice synthesis, transcription, and agentic interaction capabilities through multiple protocols and networking layers. The backend supports both local and remote clients with flexible authentication and extensibility.

VoiceStudio offers a rich integration surface supporting legacy compatibility (OpenAI-compatible REST), modern AI agent protocols (MCP), telephony voice agents, remote GPU compute workers, and network sharing facilities for accessing remote LLM providers. This page links to detailed child pages for each sub-topic.

---

## External APIs & Protocols Overview

VoiceStudio's backend runs a FastAPI server that exposes:

- **OpenAI-compatible REST API:** Endpoints like `/v1/audio/speech`, `/v1/audio/transcriptions`, `/v1/audio/voices` allow clients written for OpenAI to operate unchanged against local or remote voice models.

- **Model Context Protocol (MCP) server:** Exposes a `/mcp` endpoint for AI agents (Claude Code, Cursor, etc) to request voice cloning, speech synthesis, and transcription using a JSON-RPC-over-HTTP or stdio model context protocol.

- **WebSocket streaming:** Ultra-low-latency TTS audio streaming via a `/ws/tts` WebSocket route enables interactive agent scenarios.

- **Batch queue and dubbing pipeline:** Sequential job orchestration endpoint `/batch/enqueue` supports scalable video dubbing workflows controlled via persisted SQLite state.

All of these interfaces atop the same voice synthesis, ASR, and model management core services in the backend.

```mermaid
graph TD
    subgraph "External Clients"
        A["OpenAI SDK / LangChain"]
        B["AI Agents (Claude, Cursor)"]
        C["Remote Web UI / Browser"]
    end

    subgraph "VoiceStudio Backend (FastAPI)"
        direction TB
        D["backend/api/routers/openai_compat.py"]
        E["backend/mcp_server.py"]
        F["backend/api/routers/tts_stream.py"]
        G["backend/api/routers/batch.py"]
        H["backend/main.py (middleware, auth)"]
    end

    subgraph "Core Service Layer"
        I["backend/services/model_manager.py"]
        J["backend/services/mcp_bindings.py"]
        K["backend/tts_backend.py"]
        L["backend/asr_backend.py"]
    end

    A -- "POST /v1/audio/*" --> D
    B -- "JSON-RPC /mcp (stdio/HTTP/SSE)" --> E
    C -- "Bearer/PIN Auth, HTTP & WebSocket" --> H
    D --> K
    D --> L
    E --> K
    E --> J
    F --> K
    G --> I
```

**Sources:** [backend/api/routers/openai_compat.py:1-20](), [backend/mcp_server.py:1-20](), [backend/api/routers/tts_stream.py:1-17](), [backend/api/routers/batch.py:7-17](), [backend/api/dependencies.py:1-161]().

---

## OpenAI-Compatible REST API

VoiceStudio provides a fully OpenAI-compatible audio synthesis and transcription REST API to allow seamless substitution in existing OpenAI-based tooling:

- **Speech synthesis (`POST /v1/audio/speech`):** Supports core OpenAI parameters (`model`, `voice`, `input`) plus extensions for fine voice design and prosody control.

- **Transcriptions (`POST /v1/audio/transcriptions`):** Uses WhisperX or other ASR backends to decode audio into text, supporting multiple languages with optional timestamps.

- **Voice & model querying (`GET /v1/audio/voices`, `/v1/models`):** Enumerate locally saved voice profiles or available TTS models.

- **Authentication & Authorization:** Loopback (localhost) access is open by default; remote calls require an API key or a session authenticated via a lightweight PIN. Two-tier credentialing ensures admin operations remain protected.

For full details on request parameters, routes, and security, see the child page [OpenAI-Compatible REST API & Auth](#10.1).

```mermaid
graph LR
    subgraph "OpenAI-Compatible API Endpoints"
        V1Speak["POST /v1/audio/speech"]
        V1Transcribe["POST /v1/audio/transcriptions"]
        V1Voices["GET /v1/audio/voices"]
        V1Models["GET /v1/models"]
    end

    subgraph "Implementation Files"
        OA["backend/api/routers/openai_compat.py"]
        Auth["backend/api/dependencies.py"]
        Models["backend/services/model_manager.py"]
        TTS["backend/tts_backend.py"]
        ASR["backend/asr_backend.py"]
    end

    V1Speak --> OA
    V1Speak --> TTS
    V1Transcribe --> OA
    V1Transcribe --> ASR
    V1Voices --> OA
    V1Models --> Models
    OA --> Auth
```

**Sources:** [backend/api/routers/openai_compat.py:1-150](), [backend/api/dependencies.py:1-161](), [docs/api-auth.md:1-155]().

---

## MCP Server & Agent Integrations

The Model Context Protocol (MCP) server enables external AI agents (such as Claude Code, Cursor) to integrate deeply with VoiceStudio via a standardized language-agnostic JSON-RPC interface:

- **MCP Mount:** The MCP server is **mounted within the main backend** at `/mcp`. It requires no additional processes—opening VoiceStudio exposes it automatically.

- **Agent Tools:** Key tools exposed include `generate_speech` (text-to-audio), `clone_voice` (audio-to-profile), `transcribe` (speech-to-text), plus listing tools for voices and languages.

- **Per-Agent Voice Bindings:** You can bind a unique voice profile for each agent `client_id`, allowing personalities or agents to speak in custom voices.

- **Transport Modes:** Supports HTTP/SSE for remote agents and a `mcp_shim` for stdio transport compatibility.

- **Security Boundary:** A base directory limits file access; output modes allow inline base64 WAV or filesystem URLs to avoid bloat in LLM context sizes.

For detailed usage, configuration, and the full tool list, see [MCP Server & Agent Integrations](#10.2).

```mermaid
graph LR
    subgraph "MCP Client (Agents)"
        Agent1["Claude Code"]
        Agent2["Cursor"]
    end

    subgraph "VoiceStudio Backend MCP Server"
        MCP["backend/mcp_server.py"]
        MBindings["backend/services/mcp_bindings.py"]
    end

    subgraph "Voice Profiles & Core"
        Profiles["backend/api/routers/profiles.py"]
        TTS["backend/tts_backend.py"]
        ASR["backend/asr_backend.py"]
    end

    Agent1 -->|JSON-RPC /mcp| MCP
    Agent2 -->|JSON-RPC /mcp| MCP
    MCP --> MBindings
    MCP --> TTS
    MCP --> ASR
    MBindings --> Profiles
```

**Sources:** [docs/mcp.md:1-102](), [backend/mcp_server.py:1-168](), [tests/test_mcp_mount.py:1-175]().

---

## Telephony & Voice Agents

VoiceStudio can integrate with telephony systems by managing inbound call answering and AI voice agents:

- The backend service in `backend/services/telephony` manages the call agent loop, personas, and conversation state.

- This integration enables agentic scenarios such as answering inbound calls with custom voice personalities and dynamic speech generation.

- See the dedicated child page [Telephony & Voice Agents](#10.3) for examples and documentation.

**Sources:** (not in provided docs for full details, see child page).

---

## Remote GPU Workers

For scenarios needing scaled compute beyond the local desktop, VoiceStudio supports distributed remote GPU workers:

- The remote workers connect over gRPC and use a custom worker_v1 protocol for voice synthesis, transcribing, and voice conversion.

- They manage TLS-secured transports, key management, job scheduling, capacity/deadline tracking, and artifact upload/download.

- The desktop/backend can route and migrate jobs to the remote pool, allowing the main UI to remain responsive while heavy inference runs elsewhere.

- See [Remote GPU Workers](#10.4) for full protocol and configuration details.

```mermaid
graph TD
    VS["VoiceStudio Backend"]
    RemoteWorker["backend/worker/worker_v1.py"]
    GRPCTransport["gRPC transport, security, TLS"]
    Scheduler["Job scheduler, pool, backend executor"]
    VoiceConvert["voice_convert module"]

    VS --> Scheduler
    Scheduler --> RemoteWorker
    RemoteWorker --> GRPCTransport
    Scheduler --> VoiceConvert
```

**Sources:** [docs/remote-gpu.md:1-145]().

---

## Network Sharing & LLM Providers

VoiceStudio enables sharing voices and access over networks securely:

- Supports **Network Share** lifecycle with PIN and API key controls for casual versus durable sharing.

- Integrates with Tailscale for secure MagicDNS and zero-config encrypted networking.

- Manages LLM provider registry with configurable transports and routing for OpenAI, Ollama, LM Studio, Cloudflare, etc.

- The system applies outbound HTTP guards to control traffic, skill-based routing, and translation API integration.

See the child page [Network Sharing & LLM Providers](#10.5) for full walkthroughs and security considerations.

---

# Summary

VoiceStudio exposes a multifaceted external API surface supporting open standard integrations and modern AI agent protocols. The system balances ease of out-of-the-box local use with scalable remote GPU inference and network sharing capabilities. Authentication options range from loopback openness to API keys and PINs, ensuring security in multi-user and public network deployments.

For detailed technical integration, authentication schemes, and protocol specifications, see the individual child pages:

- [OpenAI-Compatible REST API & Auth](#10.1)
- [MCP Server & Agent Integrations](#10.2)
- [Telephony & Voice Agents](#10.3)
- [Remote GPU Workers](#10.4)
- [Network Sharing & LLM Providers](#10.5)

---

**Sources:**
- backend/api/routers/openai_compat.py
- backend/mcp_server.py
- backend/api/dependencies.py
- backend/api/routers/tts_stream.py
- backend/api/routers/batch.py
- docs/api-auth.md
- docs/mcp.md
- docs/remote-gpu.md
- tests/test_mcp_mount.py

---

