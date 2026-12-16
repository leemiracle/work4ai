<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 6 MCP Integration · fetched 2026-11-16 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java](src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPTool.java](src/main/java/ghidrassist/mcp2/tools/MCPTool.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java](src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java](src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java)

</details>



GhidrAssist implements the **Model Context Protocol (MCP)**, allowing it to act as an MCP client that can consume tools, resources, and prompts from external MCP servers. This integration enables the LLM to interact with external systems—such as web search, file systems, or specialized analysis engines—seamlessly alongside Ghidra's native capabilities.

## Architecture Overview

GhidrAssist acts as a multi-client orchestrator. It manages connections to multiple MCP servers simultaneously, aggregates their tools, and exposes them to the central `ToolRegistry`. The integration is built on the official MCP Java SDK, providing robust support for various transport protocols.

### System Connectivity Bridge

The following diagram illustrates how the MCP subsystem bridges the Natural Language Space (LLM queries) to the Code Entity Space (External Tools/Data).

**MCP Tool Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Chat Query"]
        LLM["LLM (OpenAI/Anthropic)"]
    end

    subgraph "GhidrAssist Core"
        TR["ToolRegistry"]
        MTM["MCPToolManager"]
        MCA["MCPClientAdapter"]
    end

    subgraph "External Code/Tool Space"
        Server1["MCP Server (STDIO)"]
        Server2["MCP Server (SSE)"]
        Tools["External Tools (e.g., Brave Search, Filesystem)"]
    end

    UserQuery --> LLM
    LLM -- "Function Call" --> TR
    TR -- "Dispatch" --> MTM
    MTM -- "Route by Prefix" --> MCA
    MCA -- "JSON-RPC" --> Server1
    MCA -- "JSON-RPC" --> Server2
    Server1 --> Tools
    Server2 --> Tools
```
**Sources:** [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:32-38](), [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:41-50]()

---

## Key Components

### MCPToolManager
The `MCPToolManager` is a singleton that implements the `ToolProvider` interface [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:32](). It is responsible for:
*   **Initialization**: Connecting to all enabled servers defined in the registry [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:168-182]().
*   **Tool Aggregation**: Collecting `MCPTool` definitions from all active clients and wrapping them in `MCPToolAdapter` instances [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:81-86]().
*   **Execution Routing**: Receiving tool execution requests and dispatching them to the correct `MCPClientAdapter` based on the tool's server prefix [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:89-114]().

### MCPClientAdapter
This component wraps the official `McpAsyncClient` [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:44](). It handles the lifecycle of a connection to a specific server, including:
*   **Transport Creation**: Supporting `STDIO`, `SSE`, and `STREAMABLE_HTTP` [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:128-146]().
*   **Discovery**: Fetching tools, resources, and prompts immediately after a successful connection [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:100-103]().

### Data Models & Adapters
*   **MCPTool**: A server-agnostic representation of a tool following the MCP specification [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:12](). It can convert its schema into an OpenAI-compatible function calling format [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:73-94]().
*   **MCPToolAdapter**: Implements the unified `Tool` interface used by GhidrAssist's `ToolRegistry`. It prefixes tool names with the server name (e.g., `server.tool_name`) to prevent namespace collisions between different servers [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java:13-27]().

---

## Tool Registration & Discovery

When a program is loaded or the plugin is initialized, the `MCPToolManager` triggers the discovery process.

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `MCPServerRegistry` | Provides list of enabled server configurations. |
| 2 | `MCPToolManager` | Spawns `MCPClientAdapter` for each configuration. |
| 3 | `MCPClientAdapter` | Establishes transport and calls `listTools`. |
| 4 | `MCPToolManager` | Prefixes names and registers them into the global `ToolRegistry`. |

**Sources:** [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:168-185](), [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:77-106]()

---

## Detailed Subsystems

For deeper technical details on specific areas of the MCP integration, see the following child pages:

### [MCP Server Configuration & Registry](#6.1)
Covers how servers are defined, stored, and managed.
*   **Transport Types**: Details on `STDIO` (local processes), `SSE` (Server-Sent Events), and `STREAMABLE_HTTP`.
*   **Persistence**: How `MCPServerRegistry` saves configurations to JSON.
*   **UI**: The `MCPServersTab` and `MCPServerDialog` for adding/editing servers.

### [MCP Protocol & Tool Execution](#6.2)
Covers the runtime behavior of the protocol.
*   **Connection Lifecycle**: How `MCPClientAdapter` manages the async connection state.
*   **Execution Dispatch**: The path of a tool call from the LLM's JSON response to the external server's execution.
*   **Error Handling**: How transport failures or tool timeouts are reported back to the conversation loop.

---

