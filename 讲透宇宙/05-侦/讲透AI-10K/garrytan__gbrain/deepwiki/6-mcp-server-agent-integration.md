<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 6 MCP Server & Agent Integration · fetched 2026-11-19 -->

# MCP Server & Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/ambient-capture.md](docs/architecture/key-files/ambient-capture.md)
- [docs/architecture/key-files/mcp.md](docs/architecture/key-files/mcp.md)
- [docs/guides/ambient-writeback.md](docs/guides/ambient-writeback.md)
- [scripts/check-core-guard-coverage.mjs](scripts/check-core-guard-coverage.mjs)
- [src/commands/serve-http-mcp.ts](src/commands/serve-http-mcp.ts)
- [src/commands/serve.ts](src/commands/serve.ts)
- [src/core/console-prefix.ts](src/core/console-prefix.ts)
- [src/core/context/session-speaker.ts](src/core/context/session-speaker.ts)
- [src/core/facts/drain-scheduler.ts](src/core/facts/drain-scheduler.ts)
- [src/core/repair/agent-session-facts.ts](src/core/repair/agent-session-facts.ts)
- [src/mcp/dispatch.ts](src/mcp/dispatch.ts)
- [src/mcp/http-transport.ts](src/mcp/http-transport.ts)
- [src/mcp/instructions.ts](src/mcp/instructions.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [test/e2e/consolidate-divergence-postgres.test.ts](test/e2e/consolidate-divergence-postgres.test.ts)
- [test/e2e/op-checkpoint-jsonb-parity.test.ts](test/e2e/op-checkpoint-jsonb-parity.test.ts)
- [test/e2e/write-single-dedup-postgres.test.ts](test/e2e/write-single-dedup-postgres.test.ts)
- [test/facts-backstop.test.ts](test/facts-backstop.test.ts)
- [test/facts-drain-scheduler.test.ts](test/facts-drain-scheduler.test.ts)
- [test/facts-fallback-stub-guard.test.ts](test/facts-fallback-stub-guard.test.ts)
- [test/legacy-fact-extraction-dedup.test.ts](test/legacy-fact-extraction-dedup.test.ts)
- [test/mcp-initialize-instructions.test.ts](test/mcp-initialize-instructions.test.ts)
- [test/mcp-instructions-references.test.ts](test/mcp-instructions-references.test.ts)
- [test/memory-verbs-conformance.test.ts](test/memory-verbs-conformance.test.ts)
- [test/repair-agent-session-facts.test.ts](test/repair-agent-session-facts.test.ts)
- [test/search/query-op-adaptive-return.test.ts](test/search/query-op-adaptive-return.test.ts)
- [test/search/query-op-autocut.test.ts](test/search/query-op-autocut.test.ts)
- [test/serve-http-mcp-dispatch-context.serial.test.ts](test/serve-http-mcp-dispatch-context.serial.test.ts)
- [test/serve-stdio-lifecycle.test.ts](test/serve-stdio-lifecycle.test.ts)
- [test/stdio-stderr-redirect.serial.test.ts](test/stdio-stderr-redirect.serial.test.ts)

</details>



The Model Context Protocol (MCP) server, invoked via `gbrain serve`, forms the core bridge between GBrain's internal operations and AI agent clients [src/commands/serve.ts:9](). It exposes the operations catalog as a set of MCP tools over stdio or HTTP transports, enabling agents like Claude Code, Codex, OpenClaw, and others to interact fluently with persistent knowledge stores and cognitive workflows.

This page provides a high-level overview of the MCP server and agent integration layers, covering:

- The MCP server architecture, surface modes, and tool exposure
- MEMORY_VERBS v1 and auto-exposed tools
- Plugin manifests and agent skill workflows
- Remote MCP deployments with OAuth 2.1 and HTTP transport
- The Brain-Agent Loop supported by durable agent runtimes and session relays

For detailed implementation and integration guidance, see the linked child pages.

---

## MCP Server Architecture & Surface Modes

The MCP server instantiates from `startMcpServer` in `src/mcp/server.ts` and binds to either stdio pipes for local agents or an HTTP server for remote clients [src/mcp/server.ts:1-128](). It leverages the `@modelcontextprotocol/sdk` to implement protocol-compliant MCP servers.

Tools exposed via MCP maps directly from GBrain's core `operations` registry (`src/core/operations.ts`). The `buildToolDefs` function transforms these operations into MCP tool definitions with schemas, descriptions, and validation rules [src/mcp/server.ts:11]().

Surface modes control which operations are exposed to clients, determined by `McpSurface` [src/mcp/surface.ts:14]():
- `full` — the complete set of operations (default)
- `starter` — a subset optimized for daily-driver workflows
- `verbs` — the minimal MEMORY_VERBS v1 set for memory-centric agent protocols [src/mcp/dispatch.ts:19]()

### Agent to Operation Dispatch Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (MCP Client)"
    participant Server as "startMcpServer (src/mcp/server.ts)"
    participant Dispatcher as "dispatchToolCall (src/mcp/dispatch.ts)"
    participant Operations as "operations (src/core/operations.ts)"
    participant Engine as "BrainEngine (src/core/engine.ts)"

    Agent->>Server: "tools/call" (name: e.g. "search", params)
    Server->>Dispatcher: dispatchToolCall(engine, opName, params, options)
    Dispatcher->>Operations: find operation by name
    Dispatcher->>Dispatcher: validate parameters (src/mcp/validate-params.ts)
    Dispatcher->>Operations: invoke op.handler(ctx, params)
    Operations->>Engine: execute database or logic queries
    Engine-->>Operations: return results
    Operations-->>Dispatcher: return op result
    Dispatcher-->>Server: ToolResult { content, _meta }
    Server-->>Agent: JSON-RPC response with tool output
```

Sources: [src/mcp/server.ts:1-128](), [src/mcp/dispatch.ts:1-136](), [src/mcp/validate-params.ts]()

For low-level server internals, tool-list generation, error serialization, the MEMORY_VERBS v1 protocol, and client environment setup, see [MCP Server Implementation & Surface Modes](#6.1).

---

## MEMORY_VERBS v1 & Auto-Exposed Tools

GBrain provides a special minimal set of verbs forming the MEMORY_VERBS v1 protocol, defined by `VERB_NAMES` [src/mcp/dispatch.ts:19](). These verbs represent the foundational read/write primitives for agent memory interaction, optimized for fast-access scenarios and low-overhead token budgeting.

Tools are automatically built from operation metadata ensuring stable LLM-facing descriptions, param schemas, and routing [src/mcp/tool-defs.ts]().

Sources: [src/mcp/dispatch.ts:19](), [src/mcp/tool-defs.ts]()

---

## Plugin Manifests & Agent Skills

Agents leverage curated plugin manifests declaring the capabilities they support, typically supplying language-specific skill sets encoded in "Fat Markdown" skill files under the `skills/` directory. The `createSkillResources` function manages access to these skills [src/mcp/server.ts:22]().

### Natural Language to Code Entity Bridging

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_QUERY["User Utterance: 'Search notes about AI safety'"]
        NL_INTENT["Intent: Query / Search"]
    end

    subgraph ManifestLogic["Agent Plugin Logic"]
        MANIFEST["Plugin Manifest (e.g., openclaw.plugin.json)"]
        SKILL_LIB["skills/ (Fat Markdown skills library)"]
        SKILL_RESOURCES["createSkillResources (src/mcp/skill-resources.ts)"]
    end

    subgraph CodeEntities["Code Entity Space"]
        MCP_SERVER["startMcpServer (src/mcp/server.ts)"]
        DISPATCH["dispatchToolCall (src/mcp/dispatch.ts)"]
        OP_SEARCH["search op (src/core/operations.ts)"]
        SCOPE_RESOLVER["resolveMcpStdioSourceScope (src/mcp/server.ts)"]
    end

    NL_QUERY --> NL_INTENT
    NL_INTENT --> MANIFEST
    MANIFEST --> SKILL_LIB
    SKILL_LIB --> SKILL_RESOURCES
    SKILL_RESOURCES --> MCP_SERVER
    MCP_SERVER --> DISPATCH
    DISPATCH --> SCOPE_RESOLVER
    DISPATCH --> OP_SEARCH
```

Sources: [src/mcp/server.ts:22](), [src/mcp/skill-resources.ts]()

For details on skill manifests, Brain-Agent Loop conventions, migrations, and the two-repo architecture, see [Agent Skills & Workflows](#6.2).

---

## Remote MCP Server with OAuth 2.1 & Admin Dashboard

For multi-user or externally accessible GBrain deployments, the MCP server supports an HTTP transport mode with end-to-end OAuth 2.1 authentication flows, including PKCE, Dynamic Client Registration (DCR), client credentials, and refresh token rotation [src/commands/serve-http-mcp.ts:1-6](). This is distinct from the legacy bearer-token HTTP transport [src/mcp/http-transport.ts:1-26]().

This transport layer is backed by an Express server providing per-client scoped access tokens, rate limiting, write fences, an SSE activity feed, and a React-based admin SPA at `/admin`.

Sources: [src/commands/serve-http-mcp.ts:1-6](), [src/mcp/http-transport.ts:1-135]()

For comprehensive HTTP transport internals, OAuth details, and admin dashboard usage, see [HTTP Transport, OAuth 2.1 & Admin Dashboard](#6.1.1).

---

## Durable Agent Runtime & Brain-Agent Loop

GBrain includes a durable agent runtime (`gbrain agent run`) designed as a crash-resumable subagent LLM loop. It orchestrates message and tool-execution ledgers, two-phase tool execution, brain tool allowlists, rate leases, and aggregator fan-out. The `dispatchToolCall` function handles the core logic for tool execution within this loop [src/mcp/dispatch.ts:43]().

The agent's interaction with the brain is guided by a canonical operating contract delivered during every MCP initialize handshake [src/mcp/instructions.ts:1-17](). This contract is dynamically generated based on the caller's effective callable tool set, ensuring that clauses naming a tool only appear if that tool is available to the agent [src/mcp/instructions.ts:9-12](). It includes the memory loop, error protocol, notice prefix, and optional readiness tail [src/mcp/instructions.ts:13-16]().

Ambient memory writeback, if opted in by the operator, allows agents to save salient facts from user conversations without explicit commands [docs/guides/ambient-writeback.md:1-14](). This feature is off by default and is only offered on personal brains, with a conservative heuristic for classifying brains as personal or shared [docs/guides/ambient-writeback.md:17-33](). The `captureGateDecision` in `src/core/facts/writeback-config.ts` applies the configured writeback mode to every capture lane [docs/guides/ambient-writeback.md:77-78]().

Sources: [src/mcp/dispatch.ts:43](), [src/mcp/instructions.ts:1-17](), [src/mcp/instructions.ts:9-12](), [src/mcp/instructions.ts:13-16](), [docs/guides/ambient-writeback.md:1-14](), [docs/guides/ambient-writeback.md:17-33](), [docs/guides/ambient-writeback.md:77-78]()

See [Durable Agent Runtime (gbrain agent)](#6.3) for runtime loop details and [Hooks, Session Capture & Memorable Integration](#6.4) for session-end relay and hook mechanisms.

---

## Child Pages

* **[MCP Server Implementation & Surface Modes](#6.1)** — stdio MCP server internals, tool list generation & dispatch, error serialization, surface modes (`full`, `starter`, `verbs`), MEMORY_VERBS v1, client setup guides, and HTTP/OAuth 2.1 transport.
* **[Agent Skills & Workflows](#6.2)** — The Fat Markdown skills library (`skills/`, 70+ skills), manifest and lock files, Brain-Agent Loop design, signal detection, conventions, migrations, and the two-repo architecture.
* **[Durable Agent Runtime (gbrain agent)](#6.3)** — Crash-resumable subagent loops, message/tool-execution ledger, two-phase tool execution, brain tool allowlist, rate leases, aggregator fan-out, and model routing.
* **[Hooks, Session Capture & Memorable Integration](#6.4)** — Per-turn hooks, session-end relay (`gbrain hook`), checkpoint harvesting, transcript parsers, consent model, redaction/secret scan, doctor health checks, and kill switch.

---

# Appendix: Key Code Entities & Concepts

| Concept                              | Code Entity / File                                 | Notes                                               |
|------------------------------------|--------------------------------------------------|-----------------------------------------------------|
| MCP Server                        | `startMcpServer` — `src/mcp/server.ts`           | MCP stdio and HTTP server startup                   |
| Tool Dispatch & Validation         | `dispatchToolCall` — `src/mcp/dispatch.ts`        | Unified MCP call dispatch with param validation     |
| Operations & Tool Definitions      | `operations` + `buildToolDefs` — `src/core/operations.ts`, `src/mcp/tool-defs.ts` | Full catalog of GBrain operations exposed as tools |
| Surface Modes                      | `filterOpsForSurface` and `clampSurface` — `src/mcp/surface.ts` | Restrict operation exposure per mode                |
| MEMORY_VERBS v1                   | `VERB_NAMES` — `src/mcp/dispatch.ts`             | Core memory protocol verbs supporting agents        |
| Skill Bundles / Plugin Manifests   | `createSkillResources` — `src/mcp/skill-resources.ts` | Agent plugin manifests bundling Fat Markdown skills |
| Source Scope Resolution            | `resolveMcpStdioSourceScope` — `src/mcp/server.ts` | Resolves source binding and federated read context  |
| Remote HTTP MCP with OAuth 2.1     | `mountMcp` — `src/commands/serve-http-mcp.ts`    | Fully featured server with admin dashboard           |
| Durable Agent Runtime             | `gbrain agent run` + ledgers — see `src/commands/agent.ts` | Two-phase tool execution, message tracking          |
| Session Speaker Detection          | `resolveSessionSpeaker` — `src/core/context/session-speaker.ts` | Determines who authored captured user turns         |
| Ambient Writeback                  | `memory.auto_writeback` config — `docs/guides/ambient-writeback.md` | Agent saves salient facts without explicit commands |
| Session Relay & Hooks             | `gbrain hook` and Memorable integration           | Consent-driven session data export                    |

Sources: [src/commands/serve.ts:9](), [src/mcp/server.ts:1-128](), [src/mcp/dispatch.ts:1-136](), [src/mcp/surface.ts:1-15](), [src/mcp/tool-defs.ts](), [src/mcp/skill-resources.ts](), [src/commands/serve-http-mcp.ts:1-6](), [src/commands/agent.ts](), [src/core/context/session-speaker.ts:1-146](), [docs/guides/ambient-writeback.md:1-111]()

---

