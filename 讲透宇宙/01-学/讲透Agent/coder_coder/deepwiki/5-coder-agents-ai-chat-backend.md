<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 5 Coder Agents (AI Chat Backend) · fetched 2026-11-13 -->

# Coder Agents (AI Chat Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/queries/chats.sql](coderd/database/queries/chats.sql)
- [coderd/exp_chats.go](coderd/exp_chats.go)
- [coderd/exp_chats_test.go](coderd/exp_chats_test.go)
- [coderd/mcp.go](coderd/mcp.go)
- [coderd/mcp_internal_test.go](coderd/mcp_internal_test.go)
- [coderd/mcp_test.go](coderd/mcp_test.go)
- [coderd/x/chatd/chatd.go](coderd/x/chatd/chatd.go)
- [coderd/x/chatd/chatd_internal_test.go](coderd/x/chatd/chatd_internal_test.go)
- [coderd/x/chatd/chatd_test.go](coderd/x/chatd/chatd_test.go)
- [coderd/x/chatd/quickgen.go](coderd/x/chatd/quickgen.go)
- [coderd/x/chatd/quickgen_internal_test.go](coderd/x/chatd/quickgen_internal_test.go)
- [coderd/x/chatd/title_override_internal_test.go](coderd/x/chatd/title_override_internal_test.go)
- [codersdk/chats.go](codersdk/chats.go)
- [codersdk/mcp.go](codersdk/mcp.go)
- [docs/ai-coder/agents/architecture.md](docs/ai-coder/agents/architecture.md)
- [docs/ai-coder/agents/getting-started.md](docs/ai-coder/agents/getting-started.md)
- [docs/ai-coder/agents/index.md](docs/ai-coder/agents/index.md)
- [docs/ai-coder/agents/licensing-usage.md](docs/ai-coder/agents/licensing-usage.md)
- [docs/ai-coder/agents/models.md](docs/ai-coder/agents/models.md)
- [docs/ai-coder/agents/platform-controls/git-providers.md](docs/ai-coder/agents/platform-controls/git-providers.md)
- [docs/ai-coder/agents/platform-controls/index.md](docs/ai-coder/agents/platform-controls/index.md)
- [docs/ai-coder/agents/platform-controls/mcp-servers.md](docs/ai-coder/agents/platform-controls/mcp-servers.md)
- [docs/ai-coder/agents/platform-controls/template-optimization.md](docs/ai-coder/agents/platform-controls/template-optimization.md)
- [docs/ai-coder/agents/tasks-to-chats-migration.md](docs/ai-coder/agents/tasks-to-chats-migration.md)
- [docs/manifest.json](docs/manifest.json)
- [docs/reference/api/chats.md](docs/reference/api/chats.md)

</details>



## Purpose and scope

Coder Agents is the control-plane chat runtime for AI coding sessions. This page maps its main responsibilities and how they connect; implementation details are covered by the child pages. The runtime’s main pieces are the chat state machine, HTTP API, background worker, and stream loop. [coderd/x/chatd/ARCHITECTURE.md:1-8]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:1-8]()

---

## 1. Runtime at a glance

The `chatd.Server` handles background processing of pending chats. The broader runtime uses a core state machine to constrain changes to chat execution state, while HTTP handlers provide chat operations and a stream loop combines persisted messages with live message parts. The server imports the `chatloop`, `chatstate`, `chatprovider`, and `chattool` packages, which divide generation, state, provider, and tool responsibilities. [coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:155-166]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()

**Diagram: Chat runtime responsibilities mapped to code entities**

```mermaid
flowchart LR
  User["Natural language chat request"] --> API["coderd/exp_chats.go"]
  API --> Server["chatd.Server"]
  Server --> State["chatstate"]
  Server --> Loop["chatloop"]
  Loop --> Provider["chatprovider"]
  Loop --> Tools["chattool"]
  Server --> Stream["GET /api/v2/chats/{chat}/stream"]
  Stream --> Client["Chat client"]
```

Sources: [coderd/exp_chats.go:1-75]()[coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:155-166]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()

For details, see [chatd Runtime and State Machine](#5.1).

---

## 2. State, ownership, and persistence

The state machine distinguishes execution state—such as status, message history, queued messages, worker ownership, and retry information—from metadata such as title, labels, workspace binding, and model configuration. Chat statuses include `waiting`, `running`, `error`, `requires_action`, and `interrupting`; the SDK defines these values as `ChatStatus`. [coderd/x/chatd/ARCHITECTURE.md:20-50]()[codersdk/chats.go:119-128]()

Chat execution is persisted in the database, and runtime components use the state machine to make valid transitions. The chat schema also tracks version and retry fields that support coordination and stale-work rejection. [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/ARCHITECTURE.md:26-50]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/ARCHITECTURE.md:20-50]()[codersdk/chats.go:119-128]()

For details, see [chatd Runtime and State Machine](#5.1).

---

## 3. Generation, providers, and tools

The chat worker acquires chats, calls an LLM API, executes tools, handles interrupts and tool-result waits, and commits outcomes through the state machine. The main runtime wires together `chatloop`, `chatprompt`, `chatprovider`, and `chattool`; provider routing and tool behavior are separate concerns within that flow. [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/chatd.go:44-53]()

The runtime also contains `quickgen` support for smaller structured generation tasks, including title generation, with retry and provider-compatibility handling. [coderd/x/chatd/quickgen.go:64-90]()

**Diagram: User intent to execution components**

```mermaid
flowchart LR
  Intent["Natural language prompt"] --> Endpoint["coderd/exp_chats.go"]
  Endpoint --> Worker["chatd.Server"]
  Worker --> Prompt["chatprompt"]
  Prompt --> Generation["chatloop"]
  Generation --> Model["chatprovider"]
  Generation --> ToolCatalog["chattool"]
  ToolCatalog --> Workspace["Workspace or external tool action"]
  Model --> Result["Assistant response"]
  ToolCatalog --> Result
```

Sources: [coderd/exp_chats.go:59-68]()[coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()

For details, see [Generation Loop, Compaction and Error Handling](#5.2), [Model Providers and Routing](#5.3), and [Tools, MCP and Sub-agents](#5.4).

---

## 4. APIs and live updates

The chat API exposes operations for programmatic agent sessions, including listing chats through `GET /api/v2/chats`. The API documentation also describes a WebSocket endpoint for connecting to a chat workspace desktop. [docs/reference/api/chats.md:1-23]()[docs/reference/api/chats.md:40-52]()

For live chat streaming, the architecture describes a stream loop that combines database-committed messages with message parts emitted by the worker. It listens for pubsub updates, fetches persisted messages, and connects to the replica that owns the chat to relay streaming parts. [coderd/x/chatd/ARCHITECTURE.md:6-8]()

Sources: [docs/reference/api/chats.md:1-23]()[docs/reference/api/chats.md:40-52]()[coderd/x/chatd/ARCHITECTURE.md:6-8]()

For details, see [chatd Runtime and State Machine](#5.1).

---

## 5. Model routing and AI Gateway attribution

Chatd associates AI Gateway requests with a synthetic API key resolved from the chat owner. The architecture documentation describes the key’s deterministic token name, its use for attribution, and safeguards around its lifetime and scope. [coderd/x/chatd/ARCHITECTURE.md:10-18]()

Provider selection and model-call resolution are handled through the `chatprovider` package; the `chatd.Server` also receives a model configuration context function. [coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:164-168]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:10-18]()[coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:164-168]()

For details, see [Model Providers and Routing](#5.3).

---

## 6. Child pages

- [chatd Runtime and State Machine](#5.1) — Server lifecycle, execution and ownership states, queued messages, workers, streaming, and API behavior.
- [Generation Loop, Compaction and Error Handling](#5.2) — Generation, prompt construction, context compaction, retries, error classification, and metrics.
- [Model Providers and Routing](#5.3) — Provider abstraction, configuration and key resolution, gateway routing, and model-call options.
- [Tools, MCP and Sub-agents](#5.4) — Built-in tools, MCP integration, toolsdk, and delegated sub-agent chats.

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/chatd.go:44-53]()

---

## 7. Code entity map

| Responsibility | Code entity |
|---|---|
| Background processing | `chatd.Server` in `coderd/x/chatd/chatd.go` |
| State transitions | `chatstate` package, identified as the state-machine implementation in the architecture overview |
| Generation | `chatloop` package |
| Prompt construction | `chatprompt` package |
| Model integration | `chatprovider` package |
| Tool execution | `chattool` package |
| HTTP API | `coderd/exp_chats.go` |
| Client API types and methods | `codersdk/chats.go` |
| Runtime architecture | `coderd/x/chatd/ARCHITECTURE.md` |

Sources: [coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:155-168]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/exp_chats.go:59-68]()[codersdk/chats.go:119-128]()

---

