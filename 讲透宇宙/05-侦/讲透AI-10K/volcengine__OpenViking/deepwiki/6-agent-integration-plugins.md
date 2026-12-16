<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 6 Agent Integration Plugins · fetched 2026-11-19 -->

# Agent Integration Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/agent-integrations/13-trae.md](docs/en/agent-integrations/13-trae.md)
- [docs/en/agent-integrations/16-capability-reference.md](docs/en/agent-integrations/16-capability-reference.md)
- [docs/en/agent-integrations/17-dsh.md](docs/en/agent-integrations/17-dsh.md)
- [docs/images/agents/en/cursor.md](docs/images/agents/en/cursor.md)
- [docs/images/agents/en/hermes.md](docs/images/agents/en/hermes.md)
- [docs/images/agents/en/openclaw.md](docs/images/agents/en/openclaw.md)
- [docs/images/agents/en/opencode.md](docs/images/agents/en/opencode.md)
- [docs/images/agents/en/trae.md](docs/images/agents/en/trae.md)
- [docs/images/agents/zh/cli.md](docs/images/agents/zh/cli.md)
- [docs/images/agents/zh/cursor.md](docs/images/agents/zh/cursor.md)
- [docs/images/agents/zh/hermes.md](docs/images/agents/zh/hermes.md)
- [docs/images/agents/zh/openclaw.md](docs/images/agents/zh/openclaw.md)
- [docs/images/agents/zh/opencode.md](docs/images/agents/zh/opencode.md)
- [docs/images/agents/zh/trae.md](docs/images/agents/zh/trae.md)
- [docs/zh/agent-integrations/13-trae.md](docs/zh/agent-integrations/13-trae.md)
- [docs/zh/agent-integrations/16-capability-reference.md](docs/zh/agent-integrations/16-capability-reference.md)
- [docs/zh/agent-integrations/17-dsh.md](docs/zh/agent-integrations/17-dsh.md)
- [examples/memory-plugin-shared/README.md](examples/memory-plugin-shared/README.md)
- [examples/memory-plugin-shared/bootstrap.sh](examples/memory-plugin-shared/bootstrap.sh)
- [examples/memory-plugin-shared/bootstrap.test.mjs](examples/memory-plugin-shared/bootstrap.test.mjs)
- [examples/memory-plugin-shared/install-sources.test.mjs](examples/memory-plugin-shared/install-sources.test.mjs)
- [examples/memory-plugin-shared/install-tui.test.mjs](examples/memory-plugin-shared/install-tui.test.mjs)
- [examples/memory-plugin-shared/install.sh](examples/memory-plugin-shared/install.sh)
- [examples/memory-plugin-shared/release-marketplace.test.mjs](examples/memory-plugin-shared/release-marketplace.test.mjs)

</details>



OpenViking serves as a long-term memory backend for AI agents and coding assistants. This page provides a high-level overview of integration strategies for connecting OpenViking to various agent frameworks, focusing on how these plugins and adapters enable intelligent memory capture, recall, and management in long-running AI interactions.

OpenViking’s design leverages its Three-Level Context Model (L0/L1/L2) to progressively retrieve relevant context, enabling agents to effectively transcend the inherent limits of model context windows.

---

## OpenClaw Plugin

The **OpenClaw** plugin integrates OpenViking as a memory slot provider for OpenClaw, a modern coding assistant framework. It enables automatic capture of conversation memory and intelligent recall before generating agent responses.

- **Installation and Setup:**  
  The plugin supports cross-platform installation using the `openclaw plugins install` command and validates environment readiness. Users can configure remote OpenViking server `baseUrl` and `apiKey` via a guided setup command.  
  *See details in* [OpenClaw Plugin — Installation and Setup](#6.1).

- **Configuration and Modes:**  
  OpenClaw operates primarily in **remote mode**, acting as an HTTP client to a separate OpenViking server instance. Configuration options include enabling/disabling auto-capture and auto-recall, setting recall score thresholds, and tuning commit token budgets. It supports multi-tenancy and user identity isolation via headers such as `X-OpenViking-Account` and `X-OpenViking-User`.  
  *See details in* [OpenClaw Plugin — Configuration and Modes](#6.2).

- **Memory Operations:**  
  The plugin lifecycle is managed by a `ContextEngine` implementation interfacing with conversation lifecycle hooks:
  - **Auto-Recall:** Injects relevant long-term memories into prompts before model inference.
  - **Auto-Capture:** Collects conversation messages after each turn and commits them to OpenViking sessions once configured token thresholds are reached.
  - **Manual Tools:** Exposes OpenViking memory operations (`memory_store`, `memory_recall`, `memory_forget`, `ov_search`) for explicit agent invocation.  
  *See details in* [OpenClaw Plugin — Memory Operations](#6.3).

```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        UserMsg["User Message"]
        AgentResp["Agent Response"]
        Hooks["Plugin Hooks<br/>(afterTurn / assemble)"]
    end

    subgraph "Integration Plugin (Code Entity Space)"
        CE["createMemoryOpenVikingContextEngine<br/>examples/openclaw-plugin/context-engine.ts"]
        AR["auto-recall.ts<br/>buildMemoryLinesWithBudget()"]
        Client["OpenVikingClient<br/>examples/openclaw-plugin/client.ts"]
    end

    subgraph "OpenViking Backend"
        SessSvc["SessionService<br/>commit_session"]
        SearchSvc["SearchService<br/>find"]
    end

    UserMsg --> CE
    CE -- "assemble()" --> AR
    AR -- "client.find()" --> Client
    Client -- "HTTP POST /api/v1/search/find" --> SearchSvc
    CE -- "afterTurn()" --> Client
    Client -- "HTTP POST /api/v1/sessions/commit" --> SessSvc
    SessSvc -- "Memory Extraction" --> AgentResp
    SearchSvc -- "FindResult" --> Client
    Client --> AR
    AR --> CE
    CE --> Hooks
    Hooks --> AgentResp
```
This flow shows how user messages pass through the plugin’s `ContextEngine`, which handles recall via search queries, captures conversation turns, and commits them for memory extraction in OpenViking services.

```mermaid
graph LR
    subgraph "Agent Session Space"
        OC_SID["sessionId<br/>(UUID)"]
        OC_KEY["sessionKey<br/>(agent:task:id)"]
    end

    subgraph "Mapping Logic"
        MapFunc["openClawSessionToOvStorageId()<br/>routing/identity-routing.ts"]
        Identity["MemoryOpenVikingConfig<br/>config.ts"]
    end

    subgraph "OpenViking Storage Space"
        OV_SID["OV Storage ID<br/>(Path-safe Segment)"]
        OV_URI["viking://user/sessions/{id}<br/>(Viking URI)"]
        OV_HDR["X-OpenViking-Account<br/>(Tenant Header)"]
    end

    OC_SID --> MapFunc
    OC_KEY --> MapFunc
    MapFunc --> OV_SID
    OV_SID --> OV_URI
    
    Identity -- "accountId" --> OV_HDR
```
This diagram illustrates how OpenClaw session and identity parameters map to OpenViking storage URIs and tenant headers for data isolation.

**Sources:**  
[examples/openclaw-plugin/index.ts:152-177](), [examples/openclaw-plugin/openclaw.plugin.json:1-32](), [examples/openclaw-plugin/config.ts:5-99](), [examples/openclaw-plugin/context-engine.ts:57-104](), [examples/openclaw-plugin/routing/identity-routing.ts:1-20]()

---

## Claude Code and Codex Memory Plugins

OpenViking offers specialized **Model Context Protocol (MCP)**-based memory plugins for Claude Code and Codex agents.

- **Architecture:**  
  The integration exposes an MCP server interface at `/mcp` on the OpenViking server, providing tools for search, read, write, forget, and more. Local proxies forward MCP requests with credentials resolved from `ovcli.conf`.  
- **Lifecycle Hooks:**  
  Using agent hooks such as `UserPromptSubmit` for auto-recall and `Stop` for incremental capture, conversations are associated with deterministic session IDs. Committing is handled on `PreCompact` events, enabling timely memory extraction before agent summarizations.  
- **Migration and Marketplace:**  
  Provides upgrade paths from older plugin versions and staged deployment via curated plugin marketplaces.

For detailed integration guides, see [Claude Code and Codex Memory Plugins](#6.4) and [OpenCode, Hermes, DSH, Pi and Other Integrations](#6.5).

**Sources:**  
[examples/memory-plugin-shared/lib/mcp-proxy-core.mjs](), [docs/en/agent-integrations/01-overview.md:10]()

---

## OpenCode, Hermes, DSH, Pi, and Other Integrations

This category includes integrations for various AI coding assistants and related agent frameworks:

- **OpenCode:** An npm plugin automatically registering MCP entries with prefixed tool names.
- **Hermes:** Native integration as a memory provider with OpenViking-backed storage.
- **DSH:** In-process Cordis plugin plus MCP proxy.
- **pi:** Native extension with built-in MCP client registering OpenViking tools after handshake.
- **Agent Hook Plugin Hosts:** Support for Cursor, Trae, Kimi, and others.
- **OpenWebUI Tool Server:** Bridge between web tools and OpenViking.

See [OpenCode, Hermes, DSH, Pi and Other Integrations](#6.5) for detailed setup and usage instructions.

---

## LangChain and LangGraph Integrations

OpenViking provides official adapters and middleware facilitating its use as a memory backend within the LangChain ecosystem:

- **OpenVikingRetriever:** Enables semantic search over OpenViking vector indices.
- **with_openviking_context():** Middleware to transparently inject OpenViking context during chat interactions.
- **create_openviking_tools():** Factory functions for LangChain tools powered by OpenViking.
- **OpenVikingStore:** A vector store interface compatible with LangChain and LangGraph frameworks, for managing chat history and session state across asynchronous calls.
- **Peer Identity Routing:** Supports multi-tenant routing of context and memory based on agent or user peers.
- Packaged as a standalone library (`langchain-openviking`) for easy consumption.

For more, see [LangChain and LangGraph Integration](#6.6).

**Sources:**  
[examples/openclaw-plugin/client.ts:1-61](), [examples/openclaw-plugin/client.ts:174-205]()

---

## Summary Plugin Capability Matrix

| Feature | OpenClaw Plugin | Claude Code / Codex (MCP) | LangChain Adapter |
|---------|-----------------|---------------------------|-------------------|
| **Auto-Capture** | Yes (`afterTurn`) | Yes (`Stop` / `PreCompact`) | Middleware |
| **Auto-Recall** | Yes (`assemble`) | Yes (`UserPromptSubmit`) | `OpenVikingRetriever` |
| **Manual Tools** | `memory_store`, `ov_search`, `memory_recall` | `memory_store`, `memory_recall`, `ov_search` | `create_openviking_tools` |
| **Identity Routing** | `peer_role`, `peer_prefix` | `actor_peer_id` mapping | Peer identity routing |
| **Threshold Commit** | `commitTokenThresholdRatio` | `OPENVIKING_COMMIT_TOKEN_THRESHOLD` | Manual/Async |
| **Bypass Support** | `bypassSessionPatterns` | None | Filter Logic |

---

This page serves as an entry point to OpenViking's ecosystem of agent integration plugins. For detailed installation, configuration, and operation instructions, refer to the specific child pages linked throughout this document.

**Sources:**  
[examples/openclaw-plugin/index.ts:152-177](), [examples/openclaw-plugin/openclaw.plugin.json:1-32](), [examples/openclaw-plugin/config.ts:5-99](), [examples/openclaw-plugin/context-engine.ts:57-104](), [examples/openclaw-plugin/routing/identity-routing.ts:1-20](), [examples/memory-plugin-shared/lib/mcp-proxy-core.mjs](), [docs/en/agent-integrations/01-overview.md:10]()

---

