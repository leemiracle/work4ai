<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 13 Bidirectional Streaming (Bidi) · fetched 2026-11-13 -->

# Bidirectional Streaming (Bidi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/experimental/bidi/agent/_reconnect_timer.py](strands-py/src/strands/experimental/bidi/agent/_reconnect_timer.py)
- [strands-py/src/strands/experimental/bidi/agent/agent.py](strands-py/src/strands/experimental/bidi/agent/agent.py)
- [strands-py/src/strands/experimental/bidi/agent/loop.py](strands-py/src/strands/experimental/bidi/agent/loop.py)
- [strands-py/src/strands/experimental/bidi/models/bedrock.py](strands-py/src/strands/experimental/bidi/models/bedrock.py)
- [strands-py/src/strands/experimental/bidi/models/google.py](strands-py/src/strands/experimental/bidi/models/google.py)
- [strands-py/src/strands/experimental/bidi/models/model.py](strands-py/src/strands/experimental/bidi/models/model.py)
- [strands-py/src/strands/experimental/bidi/models/openai.py](strands-py/src/strands/experimental/bidi/models/openai.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_agent.py](strands-py/tests/strands/experimental/bidi/agent/test_agent.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_loop.py](strands-py/tests/strands/experimental/bidi/agent/test_loop.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_reconnect_timer.py](strands-py/tests/strands/experimental/bidi/agent/test_reconnect_timer.py)
- [strands-py/tests/strands/experimental/bidi/models/test_bedrock.py](strands-py/tests/strands/experimental/bidi/models/test_bedrock.py)
- [strands-py/tests/strands/experimental/bidi/models/test_google.py](strands-py/tests/strands/experimental/bidi/models/test_google.py)
- [strands-py/tests/strands/experimental/bidi/models/test_model.py](strands-py/tests/strands/experimental/bidi/models/test_model.py)
- [strands-py/tests/strands/experimental/bidi/models/test_openai.py](strands-py/tests/strands/experimental/bidi/models/test_openai.py)

</details>



The Bidirectional Streaming (Bidi) system is an experimental framework within the Strands SDK designed for real-time, low-latency interactions, particularly optimized for audio-to-audio and multi-modal conversations. Unlike standard request-response or unidirectional streaming loops, the Bidi architecture supports simultaneous input and output processing through persistent connections.

## Overview & Scope

This page serves as a high-level parent guide to the experimental Bidi architecture. For detailed implementation mechanics, refer to the child pages:
- **BidiAgent & Agent Loop**: See [BidiAgent & Agent Loop](#13.1) for API details, `_AgentLoop` generation tracking, turn boundaries, and reconnect management [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().
- **Bidi Models & I/O**: See [Bidi Models & I/O](#13.2) for provider implementations (`BedrockNovaSonicModel`, `GoogleGeminiLiveModel`, `OpenAIRealtimeModel`) and audio/text I/O structures [strands-py/src/strands/experimental/bidi/models/model.py:53-68]().

### Bidi Code Entity Mapping

**Diagram: Bidi Component Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Audio/Text Stream"]
        AI["AI Voice/Text Response"]
    end

    subgraph "Code Entity Space (Python)"
        BidiAgent["BidiAgent [strands.experimental.bidi.agent.agent]"]
        AgentLoop["_AgentLoop [strands.experimental.bidi.agent.loop]"]
        ModelBase["BidiModel [strands.experimental.bidi.models.model]"]
        BedrockModel["BedrockNovaSonicModel [strands.experimental.bidi.models.bedrock]"]
        GeminiModel["GoogleGeminiLiveModel [strands.experimental.bidi.models.google]"]
        OpenAIModel["OpenAIRealtimeModel [strands.experimental.bidi.models.openai]"]
    end

    User -->|"Input events"| BidiAgent
    BidiAgent -->|"Managed by"| AgentLoop
    AgentLoop <-->|"Duplex stream / Protocol"| ModelBase
    ModelBase -.-> BedrockModel
    ModelBase -.-> GeminiModel
    ModelBase -.-> OpenAIModel
    ModelBase -->|"BidiOutputEvent"| BidiAgent
    BidiAgent -->|"Output stream"| AI
```
**Sources:** [strands-py/src/strands/experimental/bidi/agent/agent.py:62-67](), [strands-py/src/strands/experimental/bidi/agent/loop.py:77-90](), [strands-py/src/strands/experimental/bidi/models/model.py:53-68]().

---

## 13.1. BidiAgent & Agent Loop

The `BidiAgent` acts as the primary entry point for bidirectional sessions, inheriting from `LocalAgent` while providing specialized real-time capabilities [strands-py/src/strands/experimental/bidi/agent/agent.py:34-67](). It delegates core orchestration to `_AgentLoop`, which manages a generation-tracked connection cycle, send gates for pausing transmission during reconnects, turn boundaries to prevent cutting off responses, and concurrent tool execution [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().

For deep technical details on lifecycle methods (`start`/`send`/`receive`/`stop`/`run`), generation tracking, reconnection timers, and bidi telemetry, see [BidiAgent & Agent Loop](#13.1).

**Sources:** [strands-py/src/strands/experimental/bidi/agent/agent.py:62-67](), [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().

---

## 13.2. Bidi Models & I/O

The SDK defines an abstract `BidiModel` base class that extends `Model`, establishing a unified contract for persistent, full-duplex communication [strands-py/src/strands/experimental/bidi/models/model.py:53-68](). Concrete implementations handle provider-specific websocket or event-stream protocols:
- **Amazon Nova Sonic**: Implemented in `BedrockNovaSonicModel`, utilizing `AsyncBedrockRuntimeClient` and bidirectional event streams [strands-py/src/strands/experimental/bidi/models/bedrock.py:1-50]().
- **Google Gemini Live**: Implemented in `GoogleGeminiLiveModel`, wrapping the official `google-genai` SDK and its native Live API [strands-py/src/strands/experimental/bidi/models/google.py:1-86]().
- **OpenAI Realtime**: Implemented in `OpenAIRealtimeModel`, managing WebSocket connections, server-side VAD, and audio formats [strands-py/src/strands/experimental/bidi/models/openai.py:1-110]().

For details on configuration objects, audio/text stream parameters, VAD interruptions, and standardized event types, see [Bidi Models & I/O](#13.2).

**Sources:** [strands-py/src/strands/experimental/bidi/models/model.py:53-68](), [strands-py/src/strands/experimental/bidi/models/bedrock.py:1-50](), [strands-py/src/strands/experimental/bidi/models/google.py:1-86](), [strands-py/src/strands/experimental/bidi/models/openai.py:1-110]().

---

