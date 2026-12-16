<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 3 MCP Server and Application Layer · fetched 2026-11-16 -->

# MCP Server and Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.well-known/mcp/server.json](.well-known/mcp/server.json)
- [server.json](server.json)
- [skills/wireshark-traffic-analysis/references/evidence-rubric.md](skills/wireshark-traffic-analysis/references/evidence-rubric.md)
- [skills/wireshark-traffic-analysis/references/playbooks.md](skills/wireshark-traffic-analysis/references/playbooks.md)
- [src/wireshark_mcp/mcp_app.py](src/wireshark_mcp/mcp_app.py)
- [src/wireshark_mcp/server.py](src/wireshark_mcp/server.py)
- [tests/test_server.py](tests/test_server.py)

</details>



The **MCP Server and Application Layer** serves as the orchestration point for the Wireshark-MCP system. It is responsible for initializing the Model Context Protocol (MCP) server, managing the tool registration pipeline, and enforcing operational constraints like tool profiles and result size ceilings. By subclassing `FastMCP` into `WiresharkMCP`, the application ensures a stable and compact tool surface optimized for LLM context windows.

## WiresharkMCP Application Class

The `WiresharkMCP` class [src/wireshark_mcp/mcp_app.py:127-136]() extends the base `FastMCP` implementation to address specific needs of packet analysis workflows. It acts as a "choke point" for two critical optimizations:

1.  **Schema Compaction**: It overrides `add_tool` [src/wireshark_mcp/mcp_app.py:153-175]() to strip auto-generated `title` fields from JSON schemas using `strip_schema_titles` [src/wireshark_mcp/mcp_app.py:65-76](). This reduces the prompt prefix size sent to the LLM.
2.  **Result Ceiling**: It enforces a hard character limit on tool outputs via `cap_result_text` [src/wireshark_mcp/mcp_app.py:78-124](). This prevents massive packet captures from exhausting the LLM's context window. The limit is configurable via the `WIRESHARK_MCP_MAX_RESULT_CHARS` environment variable [src/wireshark_mcp/mcp_app.py:43-46]().

### Application Flow
The server lifecycle is managed in `server.py`, which configures the event loop for subprocess-heavy workloads (particularly on Windows) [src/wireshark_mcp/server.py:36-47]() and builds the server instance.

**WiresharkMCP Initialization & Tool Registry**
```mermaid
graph TD
    subgraph "Application Bootstrap"
        A["server.main()"] --> B["_build_server()"]
        B --> C["WiresharkMCP Instance"]
        B --> D["WiresharkSuiteClient"]
    end

    subgraph "Registration Pipeline"
        C --> E["ToolRegistry(mcp, client)"]
        E --> F["registry.register()"]
        F --> G["Register Tool Categories"]
        G --> G1["register_capture_tools"]
        G --> G2["register_stats_tools"]
        G --> G3["register_extract_tools"]
    end

    subgraph "MCP Interface"
        C --> H["register_resources()"]
        C --> I["register_prompts()"]
    end
```
Sources: [src/wireshark_mcp/server.py:49-91](), [src/wireshark_mcp/mcp_app.py:127-141](), [src/wireshark_mcp/server.py:36-47]()

## Transport and Execution

The server supports multiple MCP transport modes to accommodate different client environments [src/wireshark_mcp/server.py:29-29]():
*   **stdio**: The default transport for local CLI-based clients like Claude Desktop.
*   **sse**: Server-Sent Events for web-based or remote integrations.
*   **streamable-http**: An optimized HTTP transport.

The execution environment can be restricted using `WIRESHARK_MCP_ALLOWED_DIRS` [src/wireshark_mcp/server.py:52-53](), which provides a filesystem sandbox for the `WiresharkSuiteClient`.

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `WiresharkMCP` | Subclass of `FastMCP`; manages tool surface and output limits. | [src/wireshark_mcp/mcp_app.py:127-136]() |
| `_build_server` | Factory function that wires together the client, app, and registry. | [src/wireshark_mcp/server.py:49-91]() |
| `ToolRegistry` | Orchestrates the fixed-order registration of all analysis tools. | [src/wireshark_mcp/server.py:78-79]() |
| `cap_result_text` | Logic to truncate JSON envelopes without breaking syntax. | [src/wireshark_mcp/mcp_app.py:78-124]() |

Sources: [src/wireshark_mcp/server.py:29-30](), [src/wireshark_mcp/server.py:49-63](), [src/wireshark_mcp/mcp_app.py:127-141]()

## Subsystem Overview

The server layer is divided into three functional areas, detailed in the following child pages:

### Tool Profiles and Annotations
Profiles (`full`, `analysis`, `core`) control which tools are advertised to the LLM [src/wireshark_mcp/server.py:125-134](). This system uses `excluded_tools` to physically prevent the registration of dangerous or irrelevant tools (like live capture) in restricted environments.
For details, see [Tool Profiles and Annotations](#3.1).

### Resources and Prompts
Resources provide static reference material (e.g., `wireshark://capabilities`), while Prompts offer pre-defined analysis workflows (e.g., `security_audit`, `incident_response`) [src/wireshark_mcp/server.py:85-86](). These guide the LLM in using the tool catalog effectively.
For details, see [Resources and Prompts](#3.2).

### Tool Registry and Protocol Recommendations
The `ToolRegistry` ensures that tool registration order is deterministic to maintain client cache stability [src/wireshark_mcp/mcp_app.py:14-17](). It also manages the `wireshark_open_file` entry-point, which uses a recommendation engine to suggest specific tools based on the protocols detected in a file [src/wireshark_mcp/server.py:81-82]().
For details, see [Tool Registry and Protocol Recommendations](#3.3).

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["'Analysis Profile'"]
        NL2["'Result Truncation'"]
        NL3["'Tool List'"]
        NL4["'Protocol Guide'"]
    end

    subgraph "Code Entities"
        CE1["excluded_tools(profile)"]
        CE2["cap_result_text()"]
        CE3["ToolRegistry.register()"]
        CE4["register_resources()"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4
```
Sources: [src/wireshark_mcp/server.py:61-61](), [src/wireshark_mcp/mcp_app.py:78-78](), [src/wireshark_mcp/server.py:79-79](), [src/wireshark_mcp/server.py:85-85]()

---

