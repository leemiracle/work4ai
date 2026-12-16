<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · extra page Agent Backend Drivers · fetched 2026-11-13 -->

# Agent Backend Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [gateway/pytest.ini](gateway/pytest.ini)
- [gateway/tests/test_catalog_kimi_tool_paths.py](gateway/tests/test_catalog_kimi_tool_paths.py)
- [gateway/tests/test_dual_loop.py](gateway/tests/test_dual_loop.py)
- [gateway/tests/test_gemini_backend.py](gateway/tests/test_gemini_backend.py)
- [gateway/tests/test_google_provider.py](gateway/tests/test_google_provider.py)
- [gateway/tests/test_harnessrouter_provider.py](gateway/tests/test_harnessrouter_provider.py)
- [gateway/tests/test_incomplete_reason.py](gateway/tests/test_incomplete_reason.py)
- [gateway/tests/test_model_refusal.py](gateway/tests/test_model_refusal.py)
- [gateway/tests/test_plugins.py](gateway/tests/test_plugins.py)
- [gateway/tests/test_systemone_catalog.py](gateway/tests/test_systemone_catalog.py)
- [runner/aider_driver.py](runner/aider_driver.py)
- [runner/aider_mcp_bridge.py](runner/aider_mcp_bridge.py)
- [runner/cheetahclaws_driver.py](runner/cheetahclaws_driver.py)
- [runner/dsh_driver.py](runner/dsh_driver.py)
- [runner/hr_dsh_server.mjs](runner/hr_dsh_server.mjs)
- [runner/mcp_bridge.py](runner/mcp_bridge.py)
- [runner/openhands_driver.py](runner/openhands_driver.py)
- [runner/pytest.ini](runner/pytest.ini)
- [runner/systemone_driver.py](runner/systemone_driver.py)
- [runner/tests/fixtures/cheetahclaws/turn-timeout.ndjson](runner/tests/fixtures/cheetahclaws/turn-timeout.ndjson)
- [runner/tests/test_aider_driver.py](runner/tests/test_aider_driver.py)
- [runner/tests/test_cheetahclaws_backend.py](runner/tests/test_cheetahclaws_backend.py)
- [runner/tests/test_cline_backend.py](runner/tests/test_cline_backend.py)
- [runner/tests/test_codex_appserver_thread.py](runner/tests/test_codex_appserver_thread.py)
- [runner/tests/test_dsh_driver_gemini_schema.py](runner/tests/test_dsh_driver_gemini_schema.py)
- [runner/tests/test_dsh_normalize.py](runner/tests/test_dsh_normalize.py)
- [runner/tests/test_gemini_build.py](runner/tests/test_gemini_build.py)
- [runner/tests/test_kimi_backend.py](runner/tests/test_kimi_backend.py)
- [runner/tests/test_messages_route.py](runner/tests/test_messages_route.py)
- [runner/tests/test_opencode_base_url.py](runner/tests/test_opencode_base_url.py)
- [runner/tests/test_opencode_normalize.py](runner/tests/test_opencode_normalize.py)
- [runner/tests/test_openhands_backend.py](runner/tests/test_openhands_backend.py)
- [runner/tests/test_relay_gemini_schema.py](runner/tests/test_relay_gemini_schema.py)
- [runner/tests/test_relay_usage.py](runner/tests/test_relay_usage.py)
- [runner/tests/test_systemone_backend.py](runner/tests/test_systemone_backend.py)
- [runner/tests/test_uhp_plugins.py](runner/tests/test_uhp_plugins.py)
- [ui/public/brand/harnessrouter-logo-mark-dark.png](ui/public/brand/harnessrouter-logo-mark-dark.png)
- [ui/public/logos/kimi.png](ui/public/logos/kimi.png)
- [ui/src/components/TaskChat.tsx](ui/src/components/TaskChat.tsx)
- [ui/src/lib/conversation.ts](ui/src/lib/conversation.ts)

</details>



## Purpose and Scope
This document details the wiring, stream normalization, relay/base-URL handling, and per-backend quirks for each supported agent CLI backend in HarnessRouter: Claude Code, Codex, Hermes, Pi, DeepSeek Harness (`runner/dsh_driver.py`), Aider (`runner/aider_driver.py`), OpenHands (`runner/openhands_driver.py`), SystemOne (`runner/systemone_driver.py`), Goose, OpenCode, Qwen, Gemini, Kimi, Cline, and CheetahClaws (`runner/cheetahclaws_driver.py`). The Runner service spawns these backends per turn, consuming NDJSON or in-process events from stdout and translating them into canonical Unified Harness Protocol (UHP) event streams.

---

## 1. Backend Architecture and Driver Routing

The runner service routes turn execution requests to specific backend driver functions or modules. Backends either execute as a managed CLI subprocess communicating via NDJSON/stream-json stdout or, in specialized cases like Aider, run in-process to separate output streams and apply policy gates.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Claude Code"]
    B["DeepSeek Harness"]
    C["Aider Coder"]
    D["OpenCode CLI"]
    E["Gemini CLI"]
    F["OpenHands Agent"]
    end

    subgraph "Code Entity Space"
    G["server.py:_build_claude"]
    H["runner/dsh_driver.py"]
    I["runner/aider_driver.py"]
    J["server.py:_opencode_to_claude"]
    K["server.py:_build_gemini"]
    L["runner/openhands_driver.py"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```
*Diagram 1: Mapping Agent Backend Names to Python Driver Submodules and Entrypoints.*

Sources:
- `runner/tests/test_opencode_normalize.py:1-17`
- `runner/dsh_driver.py:1-18`
- `runner/aider_driver.py:1-32`
- `runner/tests/test_gemini_build.py:1-13`
- `runner/openhands_driver.py:1-22`

---

## 2. Relay and Base-URL Handling Subsystems

Several backends rely on local loopback relays (`_hermes_relay_route`, `runner/dsh_driver.py`) to inject credentials securely, strip unsupported parameter fields (`reasoning_effort`, `max_tokens`), normalize wire format differences across aggregators (TokenRouter, OpenRouter, Azure), and handle model-specific thought signatures (Google Gemini 3).

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL1["DeepSeek Upstream"]
    NL2["Hermes / OpenAI Relay"]
    NL3["Google Gemini Endpoint"]
    end

    subgraph "Code Entity Space"
    CE1["runner/dsh_driver.py:_rewrite_sse_line"]
    CE2["server.py:_normalize_openai_chat_body"]
    CE3["server.py:_rename_max_tokens"]
    CE4["gateway/app.py:_google_with_signatures"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL3 --> CE4
```
*Diagram 2: Relay Interception and Wire Normalization Pipelines.*

### DeepSeek Harness Relay (`runner/dsh_driver.py`)
The DeepSeek Harness driver spawns the bundled JSON-RPC runtime executable (`deepseek-harness-runtime-bin`) using `deepseek-harness-sdk` `[runner/dsh_driver.py:1-8]`. Because upstream OpenAI-compatible aggregators (e.g., TokenRouter) omit or send empty-string `id` or `name` fields on tool call continuation deltas, the local relay intercepts SSE lines and drops invalid tool call keys `[runner/dsh_driver.py:9-18]`:
- `_rewrite_sse_line(line: bytes) -> bytes`: Sanitizes `tool_calls` deltas where `id == ""` or `function.name == ""` `[runner/dsh_driver.py:34-50]`.
- `_strip_reasoning_effort`: Dynamically strips unsupported `reasoning_effort` parameters when rejected by strict upstreams `[runner/dsh_driver.py:52-59]`.
- Google thought signature preservation: Reads and replays `thought_signature` values from Gemini endpoints to satisfy strict validator requirements `[runner/dsh_driver.py:61-70]`.

### Hermes and OpenAI-Compatible Relays
Hermes emits OpenAI-legal messages that aggregator translators may reject if assistant tool call messages contain empty content fields `[runner/tests/test_hermes_relay.py:1-9]`.
- `_normalize_openai_chat_body`: Converts empty assistant text blocks alongside tool calls to `None` `[runner/tests/test_hermes_relay.py:21-37]`.
- `_rename_max_tokens`: Handles Azure/OpenAI deployments that reject `max_tokens` by translating them to `max_completion_tokens` on rejection `[runner/tests/test_hermes_relay.py:112-125]`.

Sources:
- `runner/dsh_driver.py:1-92`
- `runner/tests/test_hermes_relay.py:1-125`
- `gateway/tests/test_google_provider.py:34-70`

---

## 3. In-Process vs Subprocess Drivers

Most backends operate as external CLIs managed via process execution. However, Aider (`runner/aider_driver.py`) is driven strictly **in-process**.

### Aider In-Process Architecture (`runner/aider_driver.py`)
Aider is driven directly via `aider.main.main(..., return_coder=True)`, returning the constructed `Coder` object without launching an interactive REPL loop `[runner/aider_driver.py:1-12]`. 
- **Separation of Streams**: Aider's stdout mixes model prose and diagnostics (e.g., `litellm.AuthenticationError:` byte-identical to a 401 response with exit code 0) `[runner/tests/test_aider_driver.py:1-15]`. In-process execution prevents text-normalizer false-positives by separating error channels from standard output `[runner/aider_driver.py:13-21]`.
- **Shell Intercept Policy Gate (`_Gate`)**: Because upstream `--yes-always` auto-declines shell commands, wrapping `io.confirm_ask` permits per-harness tool enforcement policies to inspect and validate shell commands before execution `[runner/aider_driver.py:22-32, 134-140]`.

Sources:
- `runner/tests/test_aider_driver.py:1-35`
- `runner/aider_driver.py:1-32`

---

## 4. Per-Backend Quirks and Stream Normalization Catalog

### OpenCode (`_opencode_to_claude`)
- **Chunk-Level Emitters**: Emits JSON lines containing `{type, timestamp, sessionID, ...data}` `[runner/tests/test_opencode_normalize.py:1-12]`. Streams are chunk-level rather than token-level.
- **Usage Addition**: `_opencode_usage_add` accounts for usage tokens where `output` excludes reasoning tokens, adding reasoning counts back to output totals `[runner/tests/test_opencode_normalize.py:83-110]`.

### Gemini (`_build_gemini`, `_gemini_to_claude`)
- **CLI Flags**: Uses `gemini -p "prompt" -o stream-json -m model --approval-mode yolo --skip-trust` `[runner/tests/test_gemini_build.py:1-49]`.
- **Resume Handling**: Only accepts `--resume latest` or numeric indexes, preventing arbitrary session UUID passthrough `[runner/tests/test_gemini_build.py:38-44]`.
- **Tool Mapping**: Maps native field names (`tool_id`, `tool_name`, `parameters`) into canonical UHP tool use blocks `[runner/tests/test_gemini_build.py:132-142]`.

### OpenHands (`runner/openhands_driver.py`)
- **Per-Turn Server Lifecycle**: Starts an `openhands-agent-server` on a free loopback port per turn, driving conversation state over REST/WebSocket APIs `[runner/openhands_driver.py:1-22]`.
- **Conversation Identity**: Keyed by a UUID5 hash incorporating the workspace tool policy and MCP declarations, ensuring agent process creation correctly reflects updated tool constraints `[runner/openhands_driver.py:44-68]`.
- **Config Isolation**: Disables VSCode binding and Chromium preloading to avoid port collisions and resource overhead `[runner/openhands_driver.py:83-106]`.

### Codex (`_build_codex`, appserver)
- **Reasoning Strip & Rollout Sanitization**: Strips proprietary reasoning artifacts and manages thread-level appserver interactions `[runner/tests/test_codex_appserver_thread.py]`.

### Pi (`_pi_to_claude`)
- **Delta Streams**: Processes incremental token delta streams, self-healing against missing completion tokens via local stream buffering.

### Goose (`_build_goose`)
- **Execution Flags**: Launches with `goose run --output-format stream-json --model model -t prompt` `[runner/tests/test_goose_build.py:61-67]`.
- **Environment & Path Isolation**: Sets `GOOSE_MODE=auto` and consolidates path configuration under `GOOSE_PATH_ROOT` pointing inside `.harness/` `[runner/tests/test_goose_build.py:69-76, 123-132]`.
- **Split Base URL**: Splits base URLs into `OPENAI_HOST` (origin) and `OPENAI_BASE_PATH` to prevent malformed URL joining `[runner/tests/test_goose_build.py:111-120]`.

### SystemOne (`runner/systemone_driver.py`)
- **Catalog Integration**: Serves decision models like `jev-1.13` and `jev-latest` through TypeSafe AI and OpenRouter bindings `[gateway/tests/test_systemone_catalog.py:1-20]`.
- **Tool Enforcement**: Declares hard enforcement with no built-in tools (`tools: []`), delegating execution actions entirely to the environment `[gateway/tests/test_systemone_catalog.py:46-51]`.

### Kimi & Cline
- **Kimi (`_kimi_to_claude`)**: Normalizes Kimi CLI outputs and model-specific tool definitions.
- **Cline (`_cline_settings`)**: Translates UHP MCP server descriptors into Cline's JSON settings structure `[runner/tests/test_uhp_plugins.py:84-102]`.

### CheetahClaws (`runner/cheetahclaws_driver.py`)
- **Execution Binding**: Integrates CheetahClaws runtimes via dedicated subprocess adapters, handling timeouts and NDJSON stream normalization `[runner/tests/test_cheetahclaws_backend.py]`.

Sources:
- `runner/tests/test_opencode_normalize.py:1-110`
- `runner/tests/test_gemini_build.py:1-142`
- `runner/openhands_driver.py:1-106`
- `runner/tests/test_openhands_backend.py:1-100`
- `gateway/tests/test_systemone_catalog.py:1-51`
- `runner/tests/test_uhp_plugins.py:84-102`

---

