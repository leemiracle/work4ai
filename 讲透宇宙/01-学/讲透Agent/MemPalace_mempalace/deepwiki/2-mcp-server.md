<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 2 MCP Server · fetched 2026-11-13 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/shared/coordination-protocol.md](integrations/shared/coordination-protocol.md)
- [mempalace/instructions/shared_brain_rules.md](mempalace/instructions/shared_brain_rules.md)
- [mempalace/mcp_server/__init__.py](mempalace/mcp_server/__init__.py)
- [mempalace/mcp_server/schemas.py](mempalace/mcp_server/schemas.py)
- [mempalace/mcp_server/tools_read.py](mempalace/mcp_server/tools_read.py)
- [mempalace/mcp_server/tools_write.py](mempalace/mcp_server/tools_write.py)
- [tests/mcp/test_read_tools.py](tests/mcp/test_read_tools.py)
- [tests/mcp/test_write_tools.py](tests/mcp/test_write_tools.py)
- [tests/test_mcp_logstream.py](tests/test_mcp_logstream.py)
- [website/concepts/agent-logstream.md](website/concepts/agent-logstream.md)
- [website/guide/shared-brain.md](website/guide/shared-brain.md)
- [website/reference/cli.md](website/reference/cli.md)
- [website/reference/mcp-tools.md](website/reference/mcp-tools.md)

</details>



The MemPalace MCP (Model Context Protocol) server provides a standardized interface for AI agents to interact with the Palace memory system. By exposing specialized tools, it allows agents to perform semantic searches, manage a temporal knowledge graph, and persist session summaries directly into the long-term storage backend.

### Purpose and Integration
The server acts as a bridge between the AI client (e.g., Claude Code, Codex CLI) and the underlying data stores (ChromaDB and SQLite). It enforces the `PALACE_PROTOCOL`, a set of behavioral guidelines that instruct the AI on how to use memory effectively—such as verifying facts before speaking and recording a "diary" entry after each session [mempalace/mcp_server/__init__.py:3-22](), [website/guide/shared-brain.md:117-148]().

### MCP Architecture Overview
The server implements the JSON-RPC 2.0 based Model Context Protocol. It handles lifecycle methods while dispatching tool calls to specific Python handlers. A critical feature is the **Stdio Protection** layer, which redirects `stdout` to `stderr` at the file-descriptor level using `os.dup2(2, 1)` to prevent transitive dependencies (like `onnxruntime` or `posthog`) from corrupting the JSON-RPC stream [mempalace/mcp_server/__init__.py:37-64]().

**System Component Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent (Claude/Codex)"]
        B[".claude-plugin/plugin.json"]
    end

    subgraph "Code Entity Space"
        C["mempalace.mcp_server"]
        D["handle_request()"]
        E["Logstream (_wal_log)"]
        H["_collection_cache"]
    end

    subgraph "Storage Backend Space"
        F["ChromaCollection (Vector Store)"]
        G["KnowledgeGraph (SQLite)"]
    end

    A -->|"JSON-RPC"| C
    C --> D
    D -->|"Coordination"| E
    D -->|"search_memories()"| F
    D -->|"query_entity()"| G
    D -->|"Connection Management"| H
    B -.->|"Configures"| C
```
Sources: [mempalace/mcp_server/__init__.py:37-64](), [mempalace/mcp_server/__init__.py:167-176](), [mempalace/searcher.py:150-156]()

---

## Tool Categories
The tools provided by the MCP server are organized into functional categories to help the agent navigate the Palace hierarchy.

| Category | Key Tools | Description |
| :--- | :--- | :--- |
| **System & Metadata** | `mempalace_status`, `mempalace_get_taxonomy` | Provides the total drawer count and the wing/room structure [website/reference/mcp-tools.md:7-59](). |
| **Search & Retrieval** | `mempalace_search`, `mempalace_check_duplicate` | Semantic search across all wings or filtered by specific rooms [website/reference/mcp-tools.md:61-107](). |
| **Write Operations** | `mempalace_add_drawer`, `mempalace_checkpoint` | Allows agents to file verbatim content or batch session check-ins [website/reference/mcp-tools.md:124-148](). |
| **Knowledge Graph** | `mempalace_kg_add`, `mempalace_kg_query` | Manages temporal triples (Subject-Predicate-Object) in SQLite [mempalace/knowledge_graph.py:1-134](). |
| **Palace Graph** | `mempalace_traverse_graph` | Explores connections between rooms via "tunnels" and "halls" [mempalace/palace_graph.py:136-146](). |
| **Coordination** | `mempalace_event_append`, `mempalace_event_wait` | Agent-to-agent coordination via the Logstream [tests/test_mcp_logstream.py:17-38](). |

For details, parameters, return values, and examples of all tools, see **[MCP Tool Reference](#2.1)**.

Sources: [website/reference/mcp-tools.md:1-148](), [mempalace/knowledge_graph.py:1-134](), [mempalace/palace_graph.py:136-146](), [tests/test_mcp_logstream.py:17-38]()

---

## The PALACE_PROTOCOL
The `PALACE_PROTOCOL` is delivered to the agent during initialization or status calls. It mandates a "Verify-then-Speak" workflow, requiring agents to search the palace before answering about past work or decisions [website/guide/shared-brain.md:117-150]().

**Memory Protocol Workflow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant MCP as "mempalace.mcp_server"
    participant KG as "KnowledgeGraph"
    
    Note over Agent: "Wake-up"
    Agent->>MCP: tool_status()
    MCP-->>Agent: Returns PALACE_PROTOCOL & AAAK_SPEC
    
    Note over Agent: "User asks about Project X"
    Agent->>MCP: tool_kg_query(entity="Project X")
    MCP->>KG: query_entity()
    KG-->>MCP: Entity Triples (valid_from/to)
    MCP-->>Agent: Facts
    
    Agent->>User: "Project X is currently..."
```
Sources: [website/guide/shared-brain.md:117-150](), [mempalace/knowledge_graph.py:1-134]()

---

## Operational Safety
The MCP server includes several features to ensure data integrity and prevent "memory poisoning":

*   **Idempotency:** Drawer IDs are generated using `make_drawer_id_from_content`, providing natural idempotency by hashing content and metadata [mempalace/ids.py:106]().
*   **Query Sanitization:** Incoming search queries are processed by `sanitize_query` to prevent prompt injection or system-prompt leakage [mempalace/query_sanitizer.py:83]().
*   **Write-Ahead Log (WAL):** Every write operation is logged to a JSONL file via `_wal_log` before execution, providing an audit trail and enabling review or replay [mempalace/mcp_server/__init__.py:167-176]().
*   **Read-Only Mode:** Supports operating against immutable or shared palaces safely without acquiring write leases [tests/mcp/test_read_tools.py:89-145]().

For deep dives into JSON-RPC dispatch, guards, safety gates, WAL, idempotency, session state, and connection caching, see **[MCP Server Internals](#2.2)**.

Sources: [mempalace/mcp_server/__init__.py:167-176](), [mempalace/ids.py:106](), [mempalace/query_sanitizer.py:83](), [tests/mcp/test_read_tools.py:89-145]()

---

## Transports & Lightweight Server
The MCP server supports multiple transport mechanisms and deployment topologies:
*   **Stdio Transport:** Standard input/output for local process invocation by AI harnesses like Claude Code [mempalace/mcp_server/__init__.py:3-14]().
*   **HTTP/SSE Transport:** Exposes the MCP server over HTTP using `mempalace_server/http.py` and `mempalace serve` [website/guide/shared-brain.md:34-45]().
*   **Proxy / Hub Architecture:** The `mempalace_proxy` auto-forwards requests to a central hub, enabling a shared brain across multiple agent environments [website/guide/shared-brain.md:10-18]().
*   **Lightweight Server:** A resource-constrained server variant with a streamlined query parser for minimal footprint [website/guide/shared-brain.md:121-124]().

For full details on the HTTP transport, server command, proxy forwarding, and lightweight server implementation, see **[HTTP Transport, Proxy & Lightweight Server](#2.4)**.

Sources: [mempalace/mcp_server/__init__.py:3-14](), [website/guide/shared-brain.md:10-45]()

---

## Client Integration & Plugin Manifests
MemPalace integrates out of the box with popular AI clients through manifest files and plugins:
*   **Client Manifests:** Configurations for Claude Code, Codex CLI, Cursor, Antigravity, and DSH plugin systems [website/guide/shared-brain.md:48-70]().
*   **Skills & Commands:** Pre-packaged prompt directories and skill files (such as `openclaw SKILL.md`) that instruct agents on protocol discipline [website/guide/shared-brain.md:114-124]().
*   **Launch Configurations:** Per-client MCP launch settings and update-awareness protocols [website/reference/cli.md:7-20]().

For detailed instructions on configuring each client and deploying plugin manifests, see **[Plugin Manifests & AI Client Integration](#2.3)**.

Sources: [website/guide/shared-brain.md:48-124](), [website/reference/cli.md:7-20]()

---

