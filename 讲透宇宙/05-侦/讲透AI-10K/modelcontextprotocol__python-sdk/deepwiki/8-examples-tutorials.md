<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 8 Examples & Tutorials · fetched 2026-11-19 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clients/simple-auth-client/pyproject.toml](examples/clients/simple-auth-client/pyproject.toml)
- [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py](examples/clients/simple-chatbot/mcp_simple_chatbot/main.py)
- [examples/clients/simple-chatbot/pyproject.toml](examples/clients/simple-chatbot/pyproject.toml)
- [examples/servers/simple-prompt/mcp_simple_prompt/server.py](examples/servers/simple-prompt/mcp_simple_prompt/server.py)
- [examples/servers/simple-resource/mcp_simple_resource/server.py](examples/servers/simple-resource/mcp_simple_resource/server.py)
- [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py](examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py)
- [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py](examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py)
- [examples/servers/simple-tool/mcp_simple_tool/server.py](examples/servers/simple-tool/mcp_simple_tool/server.py)
- [tests/issues/test_88_random_error.py](tests/issues/test_88_random_error.py)

</details>



This page provides a high-level overview of practical, working examples for building MCP servers and clients using the Python SDK. Each example demonstrates core patterns and best practices for common use cases, ranging from simple local scripts to production-grade HTTP applications.

For in-depth walkthroughs of specific example categories, please refer to the following child pages:
- **[Simple Server Examples](#8.1)** — Basic usage of resources, tools, and prompts using both the low-level `Server` class and high-level `MCPServer`/`FastMCP` decorators.
- **[StreamableHTTP Server Examples](#8.2)** — Production-ready stateful and stateless HTTP servers with event stores and session management.
- **[Client Integration Examples](#8.3)** — Building clients, managing transports, and handling server capabilities via `ClientSession`.
- **[OAuth Authentication Flow Example](#8.4)** — End-to-end authentication implementation using `OAuthClientProvider` and identity assertion.

## Overview of Example Projects

The SDK includes several reference implementations located in the `examples/` directory. These projects serve as the primary documentation for implementing protocol features like tool calling, resource exposure, and notification streams.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level MCP concepts to the specific code entities used across the examples.

**Entity Association Diagram**:
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Resource (Data)"]
        T["Tool (Action)"]
        P["Prompt (Template)"]
        TR["Transport (Channel)"]
    end

    subgraph "Code Entity Space (SDK)"
        R_CODE["mcp.server.Server(on_read_resource=...)<br/>types.TextResourceContents"]
        T_CODE["mcp.server.Server(on_call_tool=...)<br/>types.CallToolResult"]
        P_CODE["mcp.server.Server(on_get_prompt=...)<br/>types.PromptMessage"]
        TR_CODE["stdio_server<br/>app.streamable_http_app()"]
    end

    R --- R_CODE
    T --- T_CODE
    P --- P_CODE
    TR --- TR_CODE
```
**Sources**: [examples/servers/simple-resource/mcp_simple_resource/server.py:72-76](), [examples/servers/simple-tool/mcp_simple_tool/server.py:61-65](), [examples/servers/simple-prompt/mcp_simple_prompt/server.py:79-83]()

## Server Example Categories

### Simple Server Examples
These examples demonstrate the fundamental building blocks of MCP using the low-level `Server` API. They are ideal for learning how the protocol handles individual capabilities like static data exposure and dynamic function calling.
- **simple-resource**: Demonstrates `handle_list_resources` and `handle_read_resource` patterns, returning `types.TextResourceContents` [examples/servers/simple-resource/mcp_simple_resource/server.py:24-60]().
- **simple-tool**: Shows how to define manual `input_schema` and handle `call_tool` requests for a website fetcher [examples/servers/simple-tool/mcp_simple_tool/server.py:18-50]().
- **simple-prompt**: Illustrates generating `PromptMessage` sequences with optional arguments [examples/servers/simple-prompt/mcp_simple_prompt/server.py:32-68]().

For details, see [Simple Server Examples](#8.1).

### StreamableHTTP Server Examples
These examples focus on the `StreamableHTTP` transport, which is recommended for production web deployments and supports advanced features like resumability.
- **Stateful**: Uses `InMemoryEventStore` to support session resumability, allowing clients to replay missed events via `Last-Event-ID` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:115-129]().
- **Stateless**: Configured with `stateless_http=True` for serverless environments where session state is not preserved on the server [examples/servers/simple-streamablehttp-stateless/mcp_simple_streamablehttp_stateless/server.py:101-105]().

For details, see [StreamableHTTP Server Examples](#8.2).

## Client & Integration Examples

### Client Implementation
The SDK provides a `ClientSession` for managing communication with servers.
- **simple-chatbot**: A terminal-based client demonstrating how to initialize a `stdio_client`, list tools, and execute them with a retry mechanism [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:76-161]().
- **Session Groups**: Examples showing how to aggregate multiple servers into a single interface for complex LLM workflows.

For details, see [Client Integration Examples](#8.3).

### Authentication
The `mcp-simple-auth` examples provide a complete implementation of protected MCP communication.
- **simple-auth-client**: Demonstrates using `OAuthClientProvider` to handle the authentication handshake [examples/clients/simple-auth-client/pyproject.toml:17-20]().

For details, see [OAuth Authentication Flow Example](#8.4).

## Architecture & Data Flow

The following diagram illustrates how the examples interact with the core SDK components to facilitate communication between "Natural Language" requests and "Code" execution.

**System Data Flow**:
```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Client as "ClientSession"
    participant Transport as "stdio_server / StreamableHTTP"
    participant Server as "Server Class"
    participant Code as "Handler (e.g. handle_call_tool)"

    User->>Client: "Fetch example.com"
    Client->>Transport: JSON-RPC: call_tool("fetch", {"url": "..."})
    Transport->>Server: Receive JSON-RPC Request
    Server->>Code: Invoke registered handler function
    Code-->>Server: Return types.CallToolResult
    Server-->>Transport: Serialize to JSON-RPC Result
    Transport-->>Client: Receive Response
    Client-->>User: Display types.TextContent
```
**Sources**: [examples/servers/simple-tool/mcp_simple_tool/server.py:42-49](), [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:141-150]()

## Example Feature Matrix

The following table maps protocol features to the example projects that implement them.

| Feature | Example Project | Key Code Entity |
| :--- | :--- | :--- |
| **Tool Calling** | `simple-tool` | `handle_call_tool` [examples/servers/simple-tool/mcp_simple_tool/server.py:42]() |
| **Resources** | `simple-resource` | `handle_read_resource` [examples/servers/simple-resource/mcp_simple_resource/server.py:41]() |
| **Prompts** | `simple-prompt` | `handle_get_prompt` [examples/servers/simple-prompt/mcp_simple_prompt/server.py:58]() |
| **Notifications** | `simple-streamablehttp` | `ctx.session.send_log_message` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:57]() |
| **Resumability** | `simple-streamablehttp` | `InMemoryEventStore` [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:123]() |
| **STDIO Client** | `simple-chatbot` | `stdio_client` [examples/clients/simple-chatbot/mcp_simple_chatbot/main.py:88]() |

**Sources**: [examples/servers/simple-resource/mcp_simple_resource/server.py:41-60](), [examples/servers/simple-tool/mcp_simple_tool/server.py:42-49](), [examples/servers/simple-streamablehttp/mcp_simple_streamablehttp/server.py:54-67]()

---

