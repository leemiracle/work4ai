<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · page 3 MCP Extension System · fetched 2026-11-13 -->

# MCP Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose/src/agents/extension_manager/mod.rs](crates/goose/src/agents/extension_manager/mod.rs)
- [crates/goose/src/agents/extension_manager/streamable_http.rs](crates/goose/src/agents/extension_manager/streamable_http.rs)
- [crates/goose/src/agents/mcp_client.rs](crates/goose/src/agents/mcp_client.rs)
- [crates/goose/src/providers/command_auth.rs](crates/goose/src/providers/command_auth.rs)
- [crates/goose/tests/mcp_integration_test.rs](crates/goose/tests/mcp_integration_test.rs)
- [crates/goose/tests/mcp_replays/github-mcp-serverstdio](crates/goose/tests/mcp_replays/github-mcp-serverstdio)
- [crates/goose/tests/mcp_replays/github-mcp-serverstdio.results.json](crates/goose/tests/mcp_replays/github-mcp-serverstdio.results.json)
- [crates/goose/tests/mcp_replays/npx-y@modelcontextprotocol_server-everything@2026.1.14](crates/goose/tests/mcp_replays/npx-y@modelcontextprotocol_server-everything@2026.1.14)
- [crates/goose/tests/mcp_replays/npx-y@modelcontextprotocol_server-everything@2026.1.14.results.json](crates/goose/tests/mcp_replays/npx-y@modelcontextprotocol_server-everything@2026.1.14.results.json)
- [crates/goose/tests/mcp_replays/uvrun--withfastmcp==2.14.4fastmcpruntests_fastmcp_test_server.py](crates/goose/tests/mcp_replays/uvrun--withfastmcp==2.14.4fastmcpruntests_fastmcp_test_server.py)
- [documentation/blog/2025-11-30-announcing-advent-of-ai/index.md](documentation/blog/2025-11-30-announcing-advent-of-ai/index.md)
- [documentation/docs/guides/interactive-chat/_category_.json](documentation/docs/guides/interactive-chat/_category_.json)
- [documentation/docs/guides/interactive-chat/index.mdx](documentation/docs/guides/interactive-chat/index.mdx)
- [documentation/docs/mcp/apps-mcp.md](documentation/docs/mcp/apps-mcp.md)
- [documentation/docs/mcp/chatrecall-mcp.md](documentation/docs/mcp/chatrecall-mcp.md)
- [documentation/docs/mcp/extension-manager-mcp.md](documentation/docs/mcp/extension-manager-mcp.md)
- [documentation/docs/mcp/todo-mcp.md](documentation/docs/mcp/todo-mcp.md)
- [documentation/docs/tutorials/building-mcp-apps.md](documentation/docs/tutorials/building-mcp-apps.md)
- [documentation/docs/tutorials/custom-extensions.md](documentation/docs/tutorials/custom-extensions.md)
- [documentation/src/components/PlatformExtensionNote.js](documentation/src/components/PlatformExtensionNote.js)
- [documentation/static/img/apps-extension-results.png](documentation/static/img/apps-extension-results.png)
- [documentation/static/videos/plan-trip-demo.mp4](documentation/static/videos/plan-trip-demo.mp4)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



The Model Context Protocol (MCP) is the core mechanism for Goose's extensibility [documentation/docs/tutorials/custom-extensions.md:12-16](). It standardizes how Goose interacts with external tools, resources, and prompts through a consistent client-server architecture [documentation/docs/tutorials/custom-extensions.md:12-16](). Goose embeds an MCP client capable of communicating with built-in modules, subprocess-managed runtimes via Stdio, and remote SSE/HTTP endpoints [crates/goose/src/agents/mcp_client.rs:76-142](), [crates/goose/src/agents/extension_manager/mod.rs:131-144]().

For detailed coverage of specific sub-topics, see the child pages:
- [Built-in MCP Extensions (goose-mcp)](#3.1) — Native `goose-mcp` servers including developer, computercontroller, memory, tutorial, and autovisualiser.
- [MCP Client & Transport Layer](#3.2) — `GooseClient`, `McpClientTrait`, transport adapters (`Stdio`, `SSE`, `StreamableHttpClientTransport`), subprocess supervision, and replay testing [crates/goose/src/agents/mcp_client.rs:76-142](), [crates/goose/src/agents/extension_manager/streamable_http.rs:13-20]().
- [External MCP Servers & Extension Catalog](#3.3) — The `servers.json` catalog, installation link generator, and `goose://` deep links.

---

## Extension Architecture & Lifecycle

Goose manages extensions through `ExtensionManager` and wraps client communication via `GooseClient` implementing `McpClientTrait` [crates/goose/src/agents/mcp_client.rs:76-142](), [crates/goose/src/agents/extension_manager/mod.rs:131-144](). The lifecycle spans discovery, environment provisioning, tool aggregation, dispatch, and cleanup.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent and Prompt"]
        B["Tool Selection"]
        C["Extension Configuration"]
    end

    subgraph "Code Entity Space"
        A --> AgentCore["goose::AgentCore"]
        AgentCore --> ExtensionManager["goose::agents::extension_manager::ExtensionManager"]
        ExtensionManager --> McpClient["goose::agents::mcp_client::GooseClient"]
        
        C --> ExtensionConfig["goose::agents::extension::ExtensionConfig"]
        ExtensionConfig --> ExtensionManager
        
        BuiltinSpawn["SpawnServerFn"] -- "Built-in" --> GooseMcpCrate["goose-mcp Crate"]
        SubprocessExt["SubprocessExt"] -- "Stdio" --> ExternalProcess["External MCP Server Process"]
    end
```
Sources: [crates/goose/src/agents/mcp_client.rs:76-142](), [crates/goose/src/agents/extension_manager/mod.rs:131-144]()

### Lifecycle Steps
1. **Discovery & Loading**: Extension configurations are loaded on startup via `ExtensionConfig` [crates/goose/tests/mcp_integration_test.rs:17-20](). Built-in servers are registered natively [documentation/docs/getting-started/using-extensions.md:21-29]().
2. **Initialization**: Subprocess-based extensions are spawned with required environment parameters and context variables like the working directory [documentation/docs/tutorials/custom-extensions.md:12-16]().
3. **Tool Aggregation**: Goose queries each active server implementation using `list_tools` across `McpClientTrait` to build the available capability set [crates/goose/src/agents/mcp_client.rs:77-82]().
4. **Dispatch**: When the model requests execution, the `ExtensionManager` maps the tool call to the corresponding `McpClient::call_tool` handler [crates/goose/src/agents/mcp_client.rs:84-90]().

```mermaid
sequenceDiagram
    participant Agent as "goose::AgentCore"
    participant EM as "goose::agents::extension_manager::ExtensionManager"
    participant Client as "goose::agents::mcp_client::GooseClient"
    participant Transport as "Transport (Stdio/SSE/HTTP)"

    Agent->>EM: "list_tools()"
    EM->>Client: "list_tools(session_id)"
    Client->>Transport: "JSON-RPC tools/list"
    Transport-->>Client: "ListToolsResult"
    Client-->>EM: "Aggregated Tools"

    Note over Agent, Transport: "LLM selects tool based on schema"

    Agent->>EM: "call_tool(name, arguments)"
    EM->>Client: "call_tool(ctx, name, args)"
    Client->>Transport: "JSON-RPC tools/call"
    Transport-->>Client: "CallToolResult"
    Client-->>EM: "Tool Result Content"
    EM-->>Agent: "Final Result"
```
Sources: [crates/goose/src/agents/mcp_client.rs:76-90](), [crates/goose/src/agents/extension_manager/mod.rs:131-144]()

---

## Extension Categories

Goose classifies extensions into four main groups based on packaging and execution mode:

| Type | Execution & Packaging | Details |
| :--- | :--- | :--- |
| **Built-in** | Compiled directly into the Goose binary | Maintained in `goose-mcp`, requiring zero external runtimes [documentation/docs/getting-started/using-extensions.md:21-29](). |
| **Platform** | Core internal capabilities | Includes utilities like `todo` [documentation/docs/mcp/todo-mcp.md:11-13](), `summon`, `chatrecall`, and development tools exposed via the MCP interface. |
| **External Stdio** | External processes via standard I/O | Launched using package runners like `npx`, `uv`, or raw binaries [documentation/docs/tutorials/custom-extensions.md:12-16](). |
| **Remote SSE/HTTP** | HTTP endpoints with Server-Sent Events or streamable HTTP | Connected remotely over network transports [crates/goose/src/agents/extension_manager/streamable_http.rs:13-20](). |

For configuration guides, see [External MCP Servers & Extension Catalog](#3.3).

Sources: [documentation/docs/getting-started/using-extensions.md:21-29](), [documentation/docs/mcp/todo-mcp.md:11-13](), [documentation/docs/tutorials/custom-extensions.md:12-16](), [crates/goose/src/agents/extension_manager/streamable_http.rs:13-20]()

---

## Protocol Capabilities

Beyond basic tool execution, Goose's MCP client implementation supports advanced protocol features:
- **Resources & Prompts**: Exposes static or dynamic resources and prompt templates via `McpClientTrait::list_resources` and `list_prompts` [crates/goose/src/agents/mcp_client.rs:98-134]().
- **MCP Apps**: Enables extensions to return interactive HTML UIs rendered directly inside Goose Desktop using custom MIME types and UI extension negotiation (`io.modelcontextprotocol/ui`) [crates/goose/src/agents/mcp_client.rs:47-59](), [documentation/docs/tutorials/building-mcp-apps.md:10-17]().

For deeper implementation details regarding transports and conformance testing, consult [MCP Client & Transport Layer](#3.2).

Sources: [crates/goose/src/agents/mcp_client.rs:47-134](), [documentation/docs/tutorials/building-mcp-apps.md:10-17]()

---

