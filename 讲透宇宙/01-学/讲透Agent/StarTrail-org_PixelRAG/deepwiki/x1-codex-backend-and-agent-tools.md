<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · extra page Codex Backend and Agent Tools · fetched 2026-11-13 -->

# Codex Backend and Agent Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/CODEX.md](deploy/CODEX.md)
- [deploy/pixelrag-agent-codex.conf](deploy/pixelrag-agent-codex.conf)
- [web/lib/agent-tools.mjs](web/lib/agent-tools.mjs)
- [web/lib/codex-backend.mjs](web/lib/codex-backend.mjs)
- [web/lib/codex-backend.test.mjs](web/lib/codex-backend.test.mjs)
- [web/lib/codex-mcp.mjs](web/lib/codex-mcp.mjs)

</details>



## Purpose and Scope

The Codex backend path (`CHAT_BACKEND=codex`) provides an alternative to the default Claude Agent SDK within the PixelRAG chat system. Instead of querying the Claude SDK directly, this subsystem invokes the logged-in Codex CLI (`codex exec`) in non-interactive JSON mode, attaching a per-conversation stdio Model Context Protocol (MCP) bridge (`codex-mcp.mjs`) to expose PixelRAG search and tile retrieval capabilities (`agent-tools.mjs`). 

This page details the implementation of the HTTP bridge, the subprocess lifecycle management, Zod-validated tool schemas, the MCP JSON-RPC protocol translation layer, testing harnesses, and the systemd deployment configuration.

Sources: `web/lib/codex-backend.mjs:1-18`, `deploy/CODEX.md:1-10`

---

## Architecture and Data Flow

The following diagram maps the natural language chat request from the web frontend through the Codex backend subprocess, HTTP bridge, and MCP server back to the PixelRAG search API.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery[""User Chat Prompt & Optional Image""] --> AgentServer[""agent-server.mjs / Next.js API""]
    end

    subgraph "Code Entity Space"
        AgentServer -->|Calls| RunCodex[""runCodex() in codex-backend.mjs""]
        RunCodex -->|Spawns| CodexCLI[""codex exec --json""]
        CodexCLI -->|Stdio JSON-RPC| CodexMCP[""codex-mcp.mjs""]
        CodexMCP -->|HTTP POST + Bearer Token| Bridge[""http.createServer() bridge in codex-backend.mjs""]
        Bridge -->|Validates Schema| ToolCall[""codexTool() / createTools()""]
        ToolCall -->|HTTP /search & /tile| SearchAPI[""PixelRAG Search API (SEARCH_URL)""]
        CodexCLI -->|stdout streaming events| ParseStream[""readline.createInterface() stdout parser""]
        ParseStream -->|Emits SSE events| SendCallback[""send('text' | 'thinking', data)""]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `web/lib/codex-backend.mjs:16-118`, `web/lib/codex-mcp.mjs:1-29`, `deploy/CODEX.md:1-12`

---

## Codex Backend Execution Engine (`runCodex`)

The primary orchestration function `runCodex` manages ephemeral execution directories, secure random token generation, an internal HTTP bridge server for tool dispatch, process spawning, stream parsing, and timeout handling.

### Key Implementation Details
* **Ephemeral Sandboxing**: Creates a temporary directory via `mkdtemp` (`[web/lib/codex-backend.mjs:17]()`) and passes `--sandbox read-only`, `--disable shell_tool`, `--disable code_mode`, `--enable code_mode_host`, and restricts available tools (`[web/lib/codex-backend.mjs:54-55]()`).
* **HTTP Bridge**: Sets up an ephemeral `http.createServer` instance bound to `127.0.0.1` (`[web/lib/codex-backend.mjs:23-53]()`). All requests require a matching `Authorization: Bearer <token>` header (`[web/lib/codex-backend.mjs:25]()`).
* **Subprocess Spawning**: Invokes `spawn(process.env.CODEX_BIN || "codex", args)` with piped stdio (`[web/lib/codex-backend.mjs:73]()`). If an uploaded image is provided, it validates the data URL pattern (`[web/lib/codex-backend.mjs:64-66]()`), writes a restricted file (`[web/lib/codex-backend.mjs:67-68]()`), and passes `--image` (`[web/lib/codex-backend.mjs:69]()`).
* **Event Parsing**: Consumes `child.stdout` line-by-line using `readline.createInterface` (`[web/lib/codex-backend.mjs:96]()`). Recognizes `item.completed` events for `agent_message` (mapped to text SSE events) and `reasoning` (mapped to thinking SSE events), alongside `turn.failed` or `error` events (`[web/lib/codex-backend.mjs:99-105]()`).
* **Cancellation & Timeouts**: Enforces `CHAT_CODEX_TIMEOUT_MS` (defaulting to 180,000ms) and listens to AbortSignals, sending `SIGTERM` followed by a 2-second fallback `SIGKILL` (`[web/lib/codex-backend.mjs:45-50]`, `[web/lib/codex-backend.mjs:91]()`).

Sources: `web/lib/codex-backend.mjs:16-118`

```mermaid
graph TD
    Start[""runCodex()""] --> MkDir[""mkdtemp() sandbox""]
    MkDir --> StartBridge[""http.createServer() ephemeral port""]
    StartBridge --> SpawnCodex[""spawn('codex', args)""]
    SpawnCodex --> PipeStdin[""child.stdin.end(textPrompt)""]
    PipeStdin --> ReadStdout[""readline on child.stdout""]
    ReadStdout --> ParseEvent[""JSON.parse(line)""]
    ParseEvent -->|"item.completed (agent_message)"| SendText[""send('text', ...)""]
    ParseEvent -->|"item.completed (reasoning)"| SendThink[""send('thinking', ...)""]
    ParseEvent -->|"turn.failed / error"| CaptureErr[""Record failure message""]
    ReadStdout -->|"Process close"| Cleanup[""Clear timeout, close bridge, rm temp dir""]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `web/lib/codex-backend.mjs:16-118`

---

## MCP Bridge and Shared Tools (`codex-mcp.mjs` and `agent-tools.mjs`)

Model Context Protocol (MCP) communication between the Codex CLI process and the PixelRAG backend is mediated by `codex-mcp.mjs`, which translates stdio JSON-RPC messages to HTTP requests targeting the internal bridge server.

### Stdio MCP Protocol Translation (`codex-mcp.mjs`)
* Reads JSON-RPC lines from `process.stdin` (`[web/lib/codex-mcp.mjs:7]()`).
* Intercepts `initialize` and `ping` requests to respond directly (`[web/lib/codex-mcp.mjs:12-15]()`).
* Relays `tools/list` and `tools/call` via `fetch` to the ephemeral HTTP endpoint, attaching the conversation bearer token and a 65-second timeout (`[web/lib/codex-mcp.mjs:16-20]()`).

### Shared Tool Definitions (`agent-tools.mjs` and `codex-backend.mjs`)
* **`codexTool` Wrapper**: Wraps Zod object schemas (`[web/lib/codex-backend.mjs:11-14]()`) into standard tool declarations with read-only hints and invocation handlers.
* **`pixelrag_search`**: Handles natural language queries, image-plus-text joint queries, and returns ranked hit structures containing article URLs, scores, and valid page chunk ranges (`[web/lib/agent-tools.mjs:23-83]()`).
* **`pixelrag_tile`**: Fetches specific tile images by `article_id`, `tile_index`, and `chunk_index`, returning base64-encoded image payloads for visual context inspection (`[web/lib/agent-tools.mjs:85-116]()`).

Sources: `web/lib/codex-mcp.mjs:1-29`, `web/lib/codex-backend.mjs:11-14`, `web/lib/agent-tools.mjs:21-118`

---

## Testing and Reliability (`codex-backend.test.mjs`)

The test suite in `web/lib/codex-backend.test.mjs` validates the MCP protocol handler, tool validation logic, and SSE event translation without requiring live model calls or external API keys.

### Test Scenarios
* **Fake CLI Adapter**: Implements a mock CLI process in Node.js that simulates `initialize`, `tools/list`, and `tools/call` over stdio (`[web/lib/codex-backend.test.mjs:11-41]()`).
* **Event Conversion**: Asserts that simulated reasoning items and tool responses correctly trigger expected callback sequences (`[web/lib/codex-backend.test.mjs:60-62]()`).
* **Error Handling & Limits**: Exercises failure flags, abort signals, invalid uploaded image payloads, and `maxToolCalls` enforcement (`[web/lib/codex-backend.test.mjs:63-74]()`).
* **Schema Validation**: Ensures Zod input schemas reject invalid coordinate types (e.g., string instead of integer) prior to retrieval invocation (`[web/lib/codex-backend.test.mjs:95-101]()`).

Sources: `web/lib/codex-backend.test.mjs:1-102`

---

## Production Deployment (`deploy/CODEX.md` and `pixelrag-agent-codex.conf`)

Production operation of the Codex backend requires systemd configuration overrides and specific OS user accounts possessing valid Codex CLI authentication.

### Prerequisites and Environment Variables
* Requires Node.js 22+, existing web dependencies, Codex CLI `0.159.1` (tested version), and a completed `codex login` session under the designated service account (`[deploy/CODEX.md:11-13]()`).
* **Key Configuration Variables**:
  * `CHAT_BACKEND=codex`: Selects the Codex agent backend (`[deploy/CODEX.md:3]`, `[deploy/pixelrag-agent-codex.conf:10]()`).
  * `CODEX_BIN`: Path to the Codex CLI binary (`[deploy/pixelrag-agent-codex.conf:11]()`).
  * `CHAT_CODEX_TIMEOUT_MS`: Wall-time timeout bounds (default `180000`) (`[deploy/CODEX.md:22]`, `[deploy/pixelrag-agent-codex.conf:12]()`).

### Systemd Integration (`pixelrag-agent-codex.conf`)
The systemd drop-in configuration file `pixelrag-agent-codex.conf` executes the service under the dedicated user `zlab-ssd1` to inherit its authenticated Codex session state:

```ini
[Service]
User=zlab-ssd1
Group=zlab-ssd1
WorkingDirectory=/home/yichuan/visrag/web
Environment=HOME=/home/zlab-ssd1
Environment=CODEX_HOME=/home/zlab-ssd1/.codex
Environment=CHAT_BACKEND=codex
Environment=CODEX_BIN=/home/zlab-ssd1/.local/bin/codex
Environment=CHAT_CODEX_TIMEOUT_MS=180000
ExecStart=
ExecStart=/home/yichuan/.nix-profile/bin/node /home/yichuan/visrag/web/agent-server.mjs
```

Administrators install and activate the drop-in using systemctl commands (`[deploy/CODEX.md:39-48]`). Health endpoints verify operational status by returning `backend: "codex"` (`[deploy/CODEX.md:49-51]`).

Sources: `deploy/CODEX.md:1-62`, `deploy/pixelrag-agent-codex.conf:1-15`

---

