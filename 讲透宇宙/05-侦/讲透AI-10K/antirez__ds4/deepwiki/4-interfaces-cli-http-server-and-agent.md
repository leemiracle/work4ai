<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 4 Interfaces: CLI, HTTP Server, and Agent · fetched 2026-11-19 -->

# Interfaces: CLI, HTTP Server, and Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_agent.c](ds4_agent.c)
- [ds4_bench.c](ds4_bench.c)
- [ds4_cli.c](ds4_cli.c)
- [ds4_distributed.c](ds4_distributed.c)
- [ds4_help.c](ds4_help.c)
- [tests/test_gpu_args_cli.sh](tests/test_gpu_args_cli.sh)

</details>



This section provides a high-level overview of the three primary user-facing frontends built above the core execution engine of `ds4`: the Command-Line Interface (`ds4_cli.c`), the HTTP API Server (`ds4_server.c`), and the Native Coding Agent (`ds4_agent.c`), alongside the shared help infrastructure (`ds4_help.c`). While the core inference mechanics, tensor operations, and session handling reside in `ds4_engine` and `ds4_session`, these frontends implement specific interaction policies, terminal layouts, network protocols, and agentic tool loops [ds4_help.c:103-144]().

All three interfaces share the underlying Metal, CUDA, or ROCm acceleration and KV cache state management abstractions defined in `ds4.h`, ensuring consistent performance and memory efficiency across invocation modes [ds4.h:19-24]().

### Interface Relationship to Core Engine

The following diagram bridges the natural-language description of frontend frontends to their concrete code entities defined in `ds4.h` and the corresponding source files.

**Diagram: Frontend to Core Engine Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space: Frontends"
        CLI["ds4 binary"]
        SRV["ds4-server binary"]
        AGT["ds4-agent binary"]
    end

    subgraph "Code Entity Space: Engine API"
        ENG["ds4_engine"]
        SESS["ds4_session"]
        SYNC["ds4_session_sync()"]
        GEN["ds4_session_generate()"]
    end

    CLI -->|"manages"| ENG
    CLI -->|"owns"| SESS
    SRV -->|"worker manages"| ENG
    SRV -->|"worker owns"| SESS
    AGT -->|"worker manages"| ENG
    AGT -->|"worker owns"| SESS
    CLI -->|"invokes"| SYNC
    CLI -->|"invokes"| GEN
    SRV -->|"invokes"| SYNC
    SRV -->|"invokes"| GEN
    AGT -->|"invokes"| SYNC
    AGT -->|"invokes"| GEN
```
Sources: [ds4_cli.c:9-15](), [ds4_server.c:12-16](), [ds4_agent.c:61-65](), [ds4.h:13-17]()

---

## 4.1 Command-Line Interface (`ds4_cli.c`)

The `ds4` binary implements a terminal-native frontend supporting both one-shot prompt execution and an interactive Read-Eval-Print Loop (REPL) [ds4_help.c:132-133](). It handles command-line option parsing, prompt formatting via family-specific chat templates, terminal line editing through `linenoise`, and token sampling loops [ds4_cli.c:1-15]().

The CLI also provides diagnostic routines including logit and logprob dumping, speculative decoding verification flags, and perplexity evaluations [ds4_cli.c:62-93](). It also supports distributed inference coordination [ds4_cli.c:135-137]().

For technical details on option parsing, slash commands (`/think`, `/nothink`, `/ctx`, `/power`, `/steer`, `/read`), and prompt construction, see [Command-Line Interface (ds4_cli.c)](#4.1).

Sources: [ds4_cli.c:1-105](), [ds4_help.c:132-133]()

---

## 4.2 HTTP API Server (`ds4_server.c`)

The `ds4-server` binary exposes loaded models over standard HTTP endpoints compatible with OpenAI chat completions, Anthropic messages, and specialized responses APIs [ds4_help.c:134-135](). Its architecture relies on a non-blocking network listener paired with a resident session worker thread that serializes prefill and decode execution quanta [ds4_server.c:10-16]().

```mermaid
graph LR
    subgraph "Network & IO Layer"
        SOCKET["socket accept"]
        HTTP_THR["ds4_server.c thread"]
    end

    subgraph "Worker & Engine Layer"
        QUEUE["job queue"]
        WORKER["session worker thread"]
        SYNC_API["ds4_session_sync()"]
        GEN_API["ds4_session_generate()"]
    end

    subgraph "Storage Layer"
        KVSTORE["ds4_kvstore disk cache"]
    end

    SOCKET -->|"raw connection"| HTTP_THR
    HTTP_THR -->|"parse request"| QUEUE
    QUEUE -->|"dispatch job"| WORKER
    WORKER -->|"sync state"| SYNC_API
    SYNC_API -->|"checkpoint"| KVSTORE
    WORKER -->|"generate tokens"| GEN_API
    GEN_API -->|"SSE stream"| HTTP_THR
```
Sources: [ds4_server.c:10-16](), [ds4_help.c:134-135]()

The server supports Server-Sent Events (SSE) streaming, concurrent request queuing, automatic tool-call parsing, thinking-mode block extraction, and disk-backed KV cache persistence via `ds4_kvstore.h` [ds4_server.c:1-16]().

For deep technical details on server endpoints, streaming protocols, and the disk cache policy, see [HTTP API Server (ds4_server.c)](#4.2).

Sources: [ds4_server.c:1-43](), [ds4_help.c:134-135]()

---

## 4.3 Native Coding Agent (`ds4_agent.c`)

The `ds4-agent` binary combines the core engine with an autonomous coding agent loop, featuring a split thread architecture where the main thread manages terminal rendering and input via `linenoise`, while a background worker thread executes the live `ds4_session` [ds4_agent.c:61-65]().

```mermaid
graph TD
    subgraph "Terminal UI Layer"
        UI_THR["linenoise UI thread"]
    end

    subgraph "Worker & Parsing Layer"
        AGENT_WRK["agent_worker struct"]
        DSML_PARSE["dsml/glm/qwen tool parser"]
    end

    subgraph "Tool Execution Layer"
        BASH_JOB["agent_bash_job"]
        FS_TOOL["agent_replace_file() / read"]
    end

    UI_THR -->|"enqueue prompt"| AGENT_WRK
    AGENT_WRK -->|"ds4_session_generate()"| DSML_PARSE
    DSML_PARSE -->|"dispatch command"| BASH_JOB
    DSML_PARSE -->|"dispatch io"| FS_TOOL
    BASH_JOB -->|"tool output"| AGENT_WRK
    FS_TOOL -->|"tool output"| AGENT_WRK
    AGENT_WRK -->|"update display"| UI_THR
```
Sources: [ds4_agent.c:61-65](), [ds4_agent.c:122-196]()

The agent supports multi-model tool syntaxes (DSML, DSML41, GLM, Qwen), built-in file and shell operations (`bash`, `read`, `write`, `edit`, `search`, `list`), web search integration (`ds4_web.h`), streaming tool visualization, context compaction, and session checkpoint persistence [ds4_agent.c:1-196](). The `agent_worker` struct manages the state for the worker thread, including generation options, session details, and communication channels with the UI thread [ds4_agent.c:137-196]().

For implementation details on the editor state machine, tool dispatchers, and compaction heuristics, see [Native Coding Agent (ds4_agent.c)](#4.3).

Sources: [ds4_agent.c:1-196](), [ds4_help.c:136-137]()

---

