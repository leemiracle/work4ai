<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/llmwiki · page 3 MCP Server · fetched 2026-11-22 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp-tools.md](docs/mcp-tools.md)
- [packages/core/src/mcp/bin.ts](packages/core/src/mcp/bin.ts)
- [packages/core/src/mcp/index.ts](packages/core/src/mcp/index.ts)
- [packages/core/src/mcp/server.ts](packages/core/src/mcp/server.ts)

</details>



This page provides an overview of the Model Context Protocol (MCP) server implemented in `@llmwiki/core` [packages/core/src/mcp/bin.ts:1-3](). It acts as a bridge between LLM agents and the wiki filesystem, exposing read and write tools, prompt templates, and resources over a stdio transport layer.

For detailed references, see the child pages:
- [MCP Read Tools Reference](#3.1) — Reference for the 7 read tools (`wiki_status`, `wiki_query`, `wiki_lint`, `wiki_list_pages`, `wiki_list_sources`, `wiki_read_page`, `wiki_read_index`).
- [MCP Write Tools Reference](#3.2) — Reference for the 7 write tools (`wiki_write_page`, `wiki_create_entity/concept`, `wiki_update_page`, `wiki_add_crosslinks`, `wiki_update_index`, `wiki_ingest_with_context`).
- [Smart Ingest Workflow](#3.3) — Guide to the smart ingest pattern, MCP prompts, and resources.

---

## Architecture Overview

The server is built using the `@modelcontextprotocol/sdk` and connects the **Natural Language Space** (LLM agent requests) to the **Code Entity Space** (under `packages/core/src/mcp/`) [packages/core/src/mcp/server.ts:1-10](). 

### Process Lifecycle
1. **Launcher**: The `llmwiki-mcp` binary [packages/core/src/mcp/bin.ts:1-23]() resolves the wiki root directory and starts the server.
2. **Creation**: `createMcpServer()` [packages/core/src/mcp/server.ts:25-65]() initializes the MCP `Server` instance with tool, resource, and prompt capabilities.
3. **Transport**: Connection is established via `StdioServerTransport` [packages/core/src/mcp/bin.ts:44-45]() for standard input/output communication.
4. **Dispatch**: Requests are parsed through `CallToolRequestSchema` and routed via `handleReadToolCall` or `handleWriteToolCall` [packages/core/src/mcp/server.ts:37-56]().

### Natural Language to Code Entity Mapping

This diagram maps protocol-level JSON requests from LLM agents to specific handler functions and core logic modules within `@llmwiki/core`.

**MCP Tool Dispatch Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ToolCallRequest (JSON)"]
    end

    subgraph "MCP Server Layer (packages/core/src/mcp/)"
        B["CallToolRequestSchema Handler in server.ts"]
        C["handleReadToolCall() in read-tools.ts"]
        D["handleWriteToolCall() in write-tools.ts"]
    end

    subgraph "Code Entity Space (packages/core/src/)"
        E["queryWiki() in query.ts"]
        F["lintWiki() in lint.ts"]
        G["writePage() in wiki.ts"]
        H["ingestSource() in ingest.ts"]
    end

    A --> B
    B -- "name in READ_TOOL_NAMES" --> C
    B -- "name in WRITE_TOOL_NAMES" --> D
    C --> E
    C --> F
    D --> G
    D --> H
```
Sources: [packages/core/src/mcp/server.ts:37-56](), [packages/core/src/mcp/read-tools.ts:1-20](), [packages/core/src/mcp/write-tools.ts:1-20]()

---

## Tool Categories and Summary

The MCP server exposes **14 tools** divided evenly between read-only inspection and state-modifying maintenance.

| Category | Tool Count | Description & Child Reference |
| :--- | :--- | :--- |
| **Read Tools** | 7 | Inspection, search, listing, and health checks. For schemas and outputs, see [MCP Read Tools Reference](#3.1). |
| **Write Tools** | 7 | Creation, cross-linking, and context ingestion. For schemas and outputs, see [MCP Write Tools Reference](#3.2). |

---

## Data Flow: Smart Ingest Workflow

Rather than simple file duplication, the MCP server supports a structured **Smart Ingest** pattern where agents evaluate raw sources, create correctly typed entities or concepts, cross-link them, and verify index integrity.

**Smart Ingest Sequence**
```mermaid
sequenceDiagram
    participant Agent as "LLM Agent"
    participant MCP as "createMcpServer in server.ts"
    participant Core as "@llmwiki/core"

    Agent->>MCP: "wiki_ingest_with_context(source, context)"
    MCP->>Core: "ingestSource() in ingest.ts"
    Core-->>MCP: "IngestResult"
    MCP-->>Agent: "JSON Result (Slug, Path)"
    
    Note over Agent, Core: "Agent analyzes and builds relations"
    
    Agent->>MCP: "wiki_create_entity(metadata)"
    Agent->>MCP: "wiki_add_crosslinks(targets)"
    Agent->>MCP: "wiki_lint(category='broken-links')"
    
    MCP-->>Agent: "LintFindings (Status OK)"
```
Sources: [docs/mcp-tools.md:253-280](), [packages/core/src/ingest.ts:1-50]()

For a comprehensive walkthrough of this pattern, see [Smart Ingest Workflow](#3.3).

---

## Security and Constraints

The server enforces strict boundaries to protect host filesystems:
- **Path Confinement**: Tool handlers use validation checks such as `assertWithinDir` to ensure file operations remain inside the designated `wikiRoot` [packages/core/src/mcp/read-tools.ts:1-10]().
- **Stdio Isolation**: Operating over stdio ensures the process inherits permissions safely from the host extension or editor instance [packages/core/src/mcp/bin.ts:12-45]().
- **Structured JSON Responses**: All responses adhere to standard JSON content shapes, returning `{ isError: true }` blocks upon exception handling [packages/core/src/mcp/server.ts:49-56]().

Sources: [docs/mcp-tools.md:30-43](), [packages/core/src/mcp/server.ts:49-56]()

---

