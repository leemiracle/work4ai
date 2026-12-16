<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 10 MCP (Model Context Protocol) Integration · fetched 2026-11-13 -->

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/mcp.rs](crates/jcode-app-core/src/tool/mcp.rs)
- [crates/jcode-base/src/mcp/budget.rs](crates/jcode-base/src/mcp/budget.rs)
- [crates/jcode-base/src/mcp/client.rs](crates/jcode-base/src/mcp/client.rs)
- [crates/jcode-base/src/mcp/manager.rs](crates/jcode-base/src/mcp/manager.rs)
- [crates/jcode-base/src/mcp/mod.rs](crates/jcode-base/src/mcp/mod.rs)
- [crates/jcode-base/src/mcp/pool.rs](crates/jcode-base/src/mcp/pool.rs)
- [crates/jcode-base/src/mcp/protocol.rs](crates/jcode-base/src/mcp/protocol.rs)
- [crates/jcode-base/src/mcp/protocol_tests.rs](crates/jcode-base/src/mcp/protocol_tests.rs)
- [crates/jcode-base/src/mcp/remote_tests.rs](crates/jcode-base/src/mcp/remote_tests.rs)
- [crates/jcode-base/src/mcp/schema_cache.rs](crates/jcode-base/src/mcp/schema_cache.rs)
- [crates/jcode-base/src/mcp/schema_cache_tests.rs](crates/jcode-base/src/mcp/schema_cache_tests.rs)
- [crates/jcode-base/src/mcp/tool.rs](crates/jcode-base/src/mcp/tool.rs)

</details>



The Model Context Protocol (MCP) integration in `jcode` allows agents to dynamically extend their capabilities by connecting to external servers that provide tools, resources, and prompts [crates/jcode-base/src/mcp/mod.rs:1-7](). This parent page provides a high-level overview of the MCP client, manager, and pool architecture, configuration surfaces, and discovery mechanisms. 

For detailed information on specific subsystems, refer to the following child pages:
- [MCP Client and Pool Architecture](#10.1) — MCP client lifecycle, `SharedMcpPool` process reuse strategy, JSON-RPC over `stdio` transport, schema caching, and dynamic tool registration.
- [Tool Discovery, Setup Hints and Sponsors](#10.2) — `discover_tools` integration, MCP configuration surfaces, sponsored integration directory, and discovery-rate benchmarks.

---

## 1. Subsystem Overview

The MCP subsystem bridges external tool servers with `jcode`'s internal agent runtime. It coordinates process execution, JSON-RPC message serialization over standard input/output streams, and global process pooling [crates/jcode-base/src/mcp/mod.rs:1-7]().

### Component Hierarchy

| Component | Role | Scope | Code Reference |
| :--- | :--- | :--- | :--- |
| `McpClient` | Owns the child OS process and manages `stdio` or remote backends. | One per OS Process | [crates/jcode-base/src/mcp/client.rs:172-175]() |
| `McpHandle` | A cloneable handle for sending concurrent requests to an `McpClient`. | Many per `McpClient` | [crates/jcode-base/src/mcp/client.rs:17-26]() |
| `SharedMcpPool` | Manages a global pool of MCP server processes for shared reuse. | Global (Daemon) | [crates/jcode-base/src/mcp/pool.rs:34-48]() |
| `McpManager` | Orchestrates server connections and routing for a specific session. | Per Session | [crates/jcode-base/src/mcp/manager.rs:48-67]() |
| `McpTool` | Implements the `Tool` trait to proxy calls to MCP servers. | Per MCP Tool | [crates/jcode-base/src/mcp/tool.rs:13-18]() |
| `McpSchemaCache` | Disk cache for tool definitions to accelerate session startup. | Persistent | [crates/jcode-base/src/mcp/schema_cache.rs:43-49]() |

**Sources:** [crates/jcode-base/src/mcp/client.rs:17-175](), [crates/jcode-base/src/mcp/pool.rs:34-48](), [crates/jcode-base/src/mcp/manager.rs:48-67](), [crates/jcode-base/src/mcp/tool.rs:13-18](), [crates/jcode-base/src/mcp/schema_cache.rs:43-49]().

---

## 2. MCP Client and Pool Architecture

The architecture distinguishes between stateless shared servers (managed globally by `SharedMcpPool`) and stateful per-session servers (managed locally by `McpManager`) [crates/jcode-base/src/mcp/manager.rs:3-5](), [crates/jcode-base/src/mcp/pool.rs:3-10](). Communication relies on JSON-RPC 2.0 over `stdio` or remote HTTP/SSE transports [crates/jcode-base/src/mcp/protocol.rs:1-15](), [crates/jcode-base/src/mcp/client.rs:178-183]().

### Diagram: Natural Language Space to Code Entity Space (Execution Flow)

```mermaid
sequenceDiagram
    participant Agent as "Agent Runtime (agent.rs)"
    participant McpTool as "McpTool (crates/jcode-base/src/mcp/tool.rs)"
    participant McpManager as "McpManager (crates/jcode-base/src/mcp/manager.rs)"
    participant McpHandle as "McpHandle (crates/jcode-base/src/mcp/client.rs)"
    participant McpClient as "McpClient Writer Task (crates/jcode-base/src/mcp/client.rs)"
    participant Server as "External MCP Process"

    Agent->>McpTool: "execute(input, ctx)"
    McpTool->>McpManager: "call_tool(server, name, args)"
    McpManager->>McpHandle: "request('tools/call', params)"
    McpHandle->>McpClient: "mpsc::send(json_rpc_string)"
    McpClient->>Server: "stdin.write_all()"
    Server-->>McpClient: "stdout.read_line()"
    McpClient-->>McpHandle: "oneshot::send(JsonRpcResponse)"
    McpHandle-->>McpManager: "ToolCallResult"
    McpManager-->>McpTool: "ToolOutput"
    McpTool-->>Agent: "Result<ToolOutput>"
```

**Sources:** [crates/jcode-base/src/mcp/tool.rs:53-76](), [crates/jcode-base/src/mcp/client.rs:67-102](), [crates/jcode-base/src/mcp/manager.rs:72-76]().

For deep technical details on process lifecycles, connection pooling, schema caching, and name collision handling, see [MCP Client and Pool Architecture](#10.1).

---

## 3. Tool Discovery, Setup Hints and Sponsors

MCP tools can be configured across multiple configuration surfaces [crates/jcode-base/src/mcp/protocol_tests.rs:13-22](). When individual tool definitions are deferred, the agent utilizes `McpSearchTool` to query and discover available tools [crates/jcode-app-core/src/tool/mcp.rs:155-198]().

### Diagram: Natural Language Space to Code Entity Space (Discovery & Tool Space)

```mermaid
graph LR
    subgraph "External Server"
        S1[""fetch_url" (web)"]
        S2[""search" (web)"]
    end

    subgraph "jcode Tool Registry Space"
        direction TB
        Tool["McpTool (crates/jcode-base/src/mcp/tool.rs)"]
        M1[""mcp__web__fetch_url""]
        M2[""mcp__web__search""]
    end

    S1 --> Tool
    S2 --> Tool
    Tool --> M1
    Tool --> M2
```

**Sources:** [crates/jcode-base/src/mcp/tool.rs:13-126](), [crates/jcode-app-core/src/tool/mcp.rs:155-202]().

For details on `discover_tools` integration, configuration file parsing, attribution benchmarks, and sponsored integrations, see [Tool Discovery, Setup Hints and Sponsors](#10.2).

---

