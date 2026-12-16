<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 3 MCP Server & Tools · fetched 2026-11-19 -->

# MCP Server & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/ai-memory-cli/src/commands/mcp_bridge.rs](crates/ai-memory-cli/src/commands/mcp_bridge.rs)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-cli/tests/suite/mcp_bridge_stdio.rs](crates/ai-memory-cli/tests/suite/mcp_bridge_stdio.rs)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-mcp/Cargo.toml](crates/ai-memory-mcp/Cargo.toml)
- [crates/ai-memory-mcp/src/lib.rs](crates/ai-memory-mcp/src/lib.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-mcp/tests/suite/mod.rs](crates/ai-memory-mcp/tests/suite/mod.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/usage.md](docs/usage.md)

</details>



This page provides an overview of the Model Context Protocol (MCP) server, the exposed tool surface, transport modes (`stdio` and Streamable HTTP), the MCP bridge, and how agents interact with memory. 

For detailed technical specifications, refer to the child pages:
- [MCP Tool Reference](#3.1) — Detailed specifications for all MCP tools and agent messaging.
- [Admin HTTP API](#3.2) — Reference for `/admin/*` endpoints and the `AdminState` container.
- [Hybrid Search & Retrieval](#3.3) — The hybrid retrieval pipeline, RRF fusion, and scoring.
- [Authentication, Users & Admission Webhooks](#3.4) — Authentication, tokens, multi-user accounts, and admission chains.

Sources: [crates/ai-memory-mcp/src/lib.rs:1-10](), [docs/ARCHITECTURE.md:1-40]()

---

## MCP Server Architecture & Transports

The core MCP server is instantiated via `AiMemoryServer`, which maintains handles to storage readers (`ReaderPool`), writers (`WriterHandle`), and the markdown wiki filesystem `Wiki` [crates/ai-memory-mcp/src/server.rs:218-245](). Incoming JSON-RPC requests are routed using `ToolRouter` from the `rmcp` crate [crates/ai-memory-mcp/src/server.rs:24-33]().

Supported transport modes include:
- **stdio**: Used for local, single-agent integrations via `mcp_bridge.rs` (`SessionAwareBridge` and `PreInitializeGate`), forwarding session IDs (`X-Memory-Actor-Session-Id`) for session-aware harnesses [crates/ai-memory-cli/src/commands/mcp_bridge.rs:60-159]().
- **Streamable HTTP**: Used for shared server environments, containerized deployments, and remote agent connections over HTTP/SSE [crates/ai-memory-cli/src/commands/mcp_bridge.rs:42-51]().

### Diagram: Natural Language Space to Code Entity Space (MCP Server)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentClaudeOrCursor"] -- "ToolCallJSON" --> McpClient["McpClient"]
        McpClient -- "stdioOrHttp" --> Transport["StreamableHttpClientTransport"]
    end

    subgraph "CodeEntitySpace"
        Transport --> Server["AiMemoryServer"]
        Server --> Router["ToolRouter"]
        
        subgraph "InternalToolHandlers"
            Router --> QueryTool["memory_query"]
            Router --> ConsolidateTool["memory_consolidate"]
            Router --> HandoffTool["memory_handoff_begin"]
            Router --> ImproveTool["memory_auto_improve"]
        end

        QueryTool --> ReaderPool["ReaderPool"]
        ConsolidateTool --> Consolidator["Consolidator"]
        HandoffTool --> WriterHandle["WriterHandle"]
        ImproveTool --> AutoImprove["run_auto_improve_review"]
    end

    subgraph "StorageSpace"
        ReaderPool --> Sqlite["sqliteConnectionFts5"]
        WriterHandle --> Sqlite
        Consolidator --> Wiki["WikiMarkdownFiles"]
    end
```
Sources: [crates/ai-memory-mcp/src/server.rs:24-33](), [crates/ai-memory-mcp/src/lib.rs:1-10](), [crates/ai-memory-cli/src/commands/mcp_bridge.rs:42-159]()

---

## Exposed Tool Surface

The server exposes a narrow toolset designed to give agents high-utility access to historical context without context window bloat. 

| Tool Name | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| `memory_query` | Hybrid search (FTS5 + Vector + Graph) | `memory_query` [crates/ai-memory-mcp/src/server.rs:364-378]() |
| `memory_recent` | Lists recent wiki pages | `memory_recent` [crates/ai-memory-mcp/src/server.rs:382-393]() |
| `memory_briefing` | Structured JSON summary of activity | `memory_briefing` [crates/ai-memory-mcp/src/server.rs:400-410]() |
| `memory_consolidate` | Triggers LLM-based session distillation | `memory_consolidate` [crates/ai-memory-mcp/src/server.rs:468-479]() |
| `memory_handoff_begin` | Prepares context for the next agent | `memory_handoff_begin` [crates/ai-memory-mcp/src/server.rs:556-574]() |
| `memory_handoff_accept` | Consumes a pending handoff | `memory_handoff_accept` [crates/ai-memory-mcp/src/server.rs:596-608]() |
| `memory_status` | Returns DB health and page counts | `memory_status` [crates/ai-memory-mcp/src/server.rs:612-623]() |
| `memory_lint` | Audits wiki for contradictions | `memory_lint` [crates/ai-memory-mcp/src/server.rs:627-638]() |
| `memory_forget_sweep` | Prunes old or cold memory tiers | `memory_forget_sweep` [crates/ai-memory-mcp/src/server.rs:645-656]() |
| `memory_auto_improve` | Proposes wiki edits based on sessions | `memory_auto_improve` [crates/ai-memory-mcp/src/server.rs:687-700]() |

For complete argument schemas, error handling, and invocation patterns, see [MCP Tool Reference](#3.1).

Sources: [crates/ai-memory-mcp/src/server.rs:364-700]()

---

## Admin HTTP API & Thin-Client Integration

In addition to MCP protocol endpoints, the server hosts an **Admin HTTP API** used by the `ai-memory` CLI thin-client. This API handles administrative operations such as project bootstrapping, schema reindexing, database compaction, and backups.

The `AdminState` container manages lifecycle state and coordinates locking mechanisms (such as the bootstrap lock) to prevent concurrent initializations [crates/ai-memory-mcp/src/lib.rs:18-21]().

### Diagram: CLI Space to Code Entity Space (Admin API)

```mermaid
graph LR
    subgraph "CLISpace"
        CLI["CliBootstrapCommand"] -- "HttpPost" --> AdminRouter["admin_router"]
    end

    subgraph "CodeEntitySpace"
        AdminRouter --> State["AdminState"]
        State --> Lock["BootstrapLock"]
        Lock --> Provider["LlmProvider"]
        Provider --> WikiMigration["run_wiki_migrations"]
    end
```
Sources: [crates/ai-memory-mcp/src/lib.rs:18-21](), [crates/ai-memory-cli/src/commands/serve.rs:23-30]()

For endpoint specifications and security middleware details, see [Admin HTTP API](#3.2).

---

## Hybrid Search & Retrieval Pipeline

Search queries executed via `memory_query` rely on a multi-stage hybrid retrieval pipeline combining lexical search with semantic representations, graph-neighbor expansion, and reciprocal rank fusion (RRF). 

For details on ranking algorithms, authority scoring, and retrieval tuning, see [Hybrid Search & Retrieval](#3.3).

Sources: [crates/ai-memory-mcp/src/server.rs:364-378](), [docs/ARCHITECTURE.md:1-40]()

---

## Authentication, Users & Admission Webhooks

To secure multi-tenant or multi-user environments, the server implements robust authentication and authorization controls, including bearer tokens, multi-user accounts with per-user slots, and the admission-webhook chain authorizing sensitive writes, deletes, and handoffs.

For configuration instructions and API routes, see [Authentication, Users & Admission Webhooks](#3.4).

Sources: [crates/ai-memory-mcp/src/lib.rs:1-10](), [docs/ARCHITECTURE.md:1-40]()

---

