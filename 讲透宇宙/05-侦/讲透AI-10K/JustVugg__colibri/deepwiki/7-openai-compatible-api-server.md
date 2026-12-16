<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 7 OpenAI-Compatible API Server · fetched 2026-11-19 -->

# OpenAI-Compatible API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/openai_server.py](c/openai_server.py)
- [c/tests/test_anthropic_messages.py](c/tests/test_anthropic_messages.py)
- [c/tests/test_cli_output.py](c/tests/test_cli_output.py)
- [c/tests/test_openai_server.py](c/tests/test_openai_server.py)
- [docs/api.md](docs/api.md)
- [docs/serve_protocol.md](docs/serve_protocol.md)

</details>



The `openai_server.py` middleware provides a dependency-free, production-grade HTTP gateway for the Colibri inference engine. It translates standard OpenAI and Anthropic API requests into the engine's internal **Mux Protocol**, managing concurrent client connections through a sophisticated admission controller and streaming response multiplexer.

This layer allows Colibri to serve as a drop-in replacement for proprietary LLM backends in coding tools (e.g., Aider, Claude Code), web interfaces, and custom integrations while maintaining the engine's "zero-dependency" philosophy by using only the Python standard library [c/openai_server.py:2-6]().

### System Architecture

The server operates as a multi-threaded gateway that manages the lifecycle of a single `colibri` engine subprocess. It handles HTTP parsing, chat templating, and protocol translation, while the C engine performs the heavy-lift inference.

**Request Flow: HTTP to Engine Mux**
```mermaid
graph TD
    subgraph "External Clients"
        A["OpenAI SDK / curl"] -- "POST /v1/chat/completions" --> C
        B["Anthropic SDK / Claude Code"] -- "POST /v1/messages" --> C
    end

    subgraph "Middleware (openai_server.py)"
        C["APIServer (ThreadingHTTPServer)"] -- "admit()" --> D["GenerationScheduler"]
        D -- "Rendered Prompt" --> E["Engine.generate()"]
        E -- "SUBMIT <id> <slot>" --> F["Dispatcher Thread"]
    end

    subgraph "Code Entity Space (colibri.c)"
        F -- "stdin (Mux Protocol)" --> G["run_serve_mux()"]
        G -- "KV Cache Management" --> H["glm_moe_dsa forward"]
        H -- "DATA / DONE / ERROR" --> I["stdout"]
    end

    I -- "Line Parsing" --> E
    E -- "SSE / JSON Stream" --> C
    C -- "HTTP Response" --> A
```
Sources: [c/openai_server.py:22-23](), [c/openai_server.py:93-116](), [c/openai_server.py:1260-1280](), [docs/serve_protocol.md:11-12]()

---

### Middleware Internals

The server implements several critical features to bridge the gap between a stateless HTTP API and a stateful, resource-constrained MoE engine:

*   **GenerationScheduler**: A bounded FIFO admission controller that manages independent KV contexts (slots). It prevents head-of-line blocking by routing requests to specific slots based on conversation history hashing [c/openai_server.py:93-116](), [c/openai_server.py:138-155]().
*   **Protocol Translation**: The server includes a full translation layer for the Anthropic Messages API, including `tool_use` / `tool_result` blocks and the specific SSE event sequence required by Anthropic clients [c/openai_server.py:1008-1015](), [c/tests/test_anthropic_messages.py:1-12]().
*   **Stream Processing**: Specialized splitters like `ThinkingStreamSplit` and `InklingStreamSplit` handle the extraction of reasoning tokens and tool calls from the raw token stream in real-time [c/openai_server.py:530-545](), [c/openai_server.py:588-602]().
*   **Stop Filters**: Implements `StopFilter` to buffer tokens and detect client-provided stop sequences, ensuring they are not leaked into the final response [c/openai_server.py:488-505]().

For a deep dive into the scheduler, subprocess management, and stream parsing, see [API Server Internals (openai_server.py)](#7.1).

Sources: [c/openai_server.py:93-172](), [c/openai_server.py:488-528](), [c/openai_server.py:734-750]()

---

### API Surface and Mux Protocol

The server exposes a variety of endpoints for inference, health monitoring, and telemetry visualization.

**API Mapping and Code Entities**
```mermaid
graph LR
    subgraph "HTTP Endpoints"
        V1C["POST /v1/chat/completions"]
        V1M["POST /v1/messages"]
        EXP["GET /experts"]
        PRO["GET /profile"]
    end

    subgraph "Internal Logic"
        V1C --> RENDER["render_chat()"]
        V1M --> ANTHRO["anthropic_to_openai()"]
        EXP --> ATLAS["EMAP/HITS frames"]
        PRO --> PROF["PROF snapshots"]
    end

    subgraph "Engine Protocol"
        RENDER -- "SUBMIT" --> MUX["run_serve_mux()"]
        ANTHRO -- "SUBMIT" --> MUX
        ATLAS -- "Telemetry" --> MUX
        PROF -- "PERF" --> MUX
    end
```
Sources: [c/openai_server.py:734-750](), [c/openai_server.py:844-860](), [docs/serve_protocol.md:79-92](), [docs/api.md:95-105]()

**Key Protocol Features:**
*   **Continuous Batching**: The engine supports up to 16 KV slots via `KV_SLOTS`, allowing the server to multiplex several active generations simultaneously [docs/serve_protocol.md:41-44]().
*   **KV Slot Pinning**: Requests can be pinned to specific KV slots using `conversation_cache_slot` hashing to maximize prefix reuse and speed up multi-turn chat [c/openai_server.py:465-486](), [docs/serve_protocol.md:40-44]().
*   **Telemetry Frames**: The engine emits detailed `HWINFO`, `TIERS`, `EMAP`, and `PERF` frames that the server exposes via the `/experts` and `/profile` endpoints for the web dashboard [docs/serve_protocol.md:79-92](), [c/openai_server.py:43-50]().

For a complete reference of supported HTTP parameters, environment variables, and the low-level Mux wire format, see [API Reference and Serve Protocol](#7.2).

Sources: [docs/api.md:24-40](), [docs/serve_protocol.md:32-38](), [docs/serve_protocol.md:57-68]()

---

