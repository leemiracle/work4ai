<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 7 MCP Integration · fetched 2026-11-19 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/mcp/__init__.py](aisuite/mcp/__init__.py)
- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [aisuite/mcp/tool_wrapper.py](aisuite/mcp/tool_wrapper.py)
- [aisuite/utils/tools.py](aisuite/utils/tools.py)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)
- [tests/utils/test_mcp_memory_integration.py](tests/utils/test_mcp_memory_integration.py)
- [tests/utils/test_tools_mcp_schema.py](tests/utils/test_tools_mcp_schema.py)

</details>



## Purpose and Scope

This page documents aisuite's integration with the Model Context Protocol (MCP), which enables AI models to access external tools and data sources through standardized MCP servers. It covers the `MCPClient` class, transport mechanisms (stdio and HTTP), configuration patterns, and integration with aisuite's tool system.

For general tool calling concepts and automatic execution, see [Tool Calling](#6). For provider-specific details, see [Providers](#9).

---

## What is MCP

The Model Context Protocol (MCP) is a standardized protocol that allows AI applications to connect to external tools, data sources, and services. MCP servers expose tools with JSON Schema definitions that can be called by AI models during conversations.

**Key Benefits:**
- **Standardized Interface**: All MCP servers follow the same protocol, regardless of implementation.
- **Language Agnostic**: MCP servers can be written in any language (Node.js, Python, Go, etc.).
- **Multiple Transports**: Supports both stdio (subprocess) and HTTP transports.
- **Rich Ecosystem**: Community-maintained servers for filesystems, databases, APIs, and more.

Sources: [aisuite/mcp/client.py:4-6](), [tests/mcp/README.md:3-4]()

---

## Architecture Overview

The following diagram shows how MCP integration bridges the gap between high-level user requests and low-level protocol communication.

### System Flow: Natural Language to Code Execution

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Read test.txt using filesystem'"]
    end

    subgraph "aisuite Code Entity Space"
        Client["aisuite.Client"]
        ToolsClass["aisuite.utils.tools.Tools"]
        MCPClientClass["aisuite.mcp.client.MCPClient"]
        Wrapper["aisuite.mcp.tool_wrapper.MCPToolWrapper"]
    end

    subgraph "Transport & External Space"
        Stdio["mcp.client.stdio.stdio_client"]
        HTTP["httpx.AsyncClient"]
        Server["MCP Server (e.g. server-filesystem)"]
    end

    UserQuery --> Client
    Client --> ToolsClass
    ToolsClass --> Wrapper
    Wrapper -- "call_tool()" --> MCPClientClass
    MCPClientClass -- "stdio" --> Stdio
    MCPClientClass -- "http" --> HTTP
    Stdio --> Server
    HTTP --> Server
```

**Key Components:**
- **`MCPClient`**: Main class for connecting to MCP servers and managing tools [aisuite/mcp/client.py:34]().
- **`MCPToolWrapper`**: Wraps MCP tools as Python callables with preserved JSON Schema [aisuite/mcp/tool_wrapper.py:19]().
- **Transport Layer**: Handles stdio (subprocess) or HTTP (JSON-RPC + SSE) communication [aisuite/mcp/client.py:97-104]().

Sources: [aisuite/mcp/client.py:34-65](), [aisuite/mcp/tool_wrapper.py:19-36](), [aisuite/utils/tools.py:39-46]()

---

## MCPClient Class

The `MCPClient` class is the primary interface for MCP integration. It manages connections, discovers tools, and executes tool calls.

### Basic Usage

```python
from aisuite.mcp import MCPClient
import aisuite as ai

# Connect to MCP server via stdio
mcp = MCPClient(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-filesystem", "/path"]
)

# Use with aisuite
client = ai.Client()
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "List files"}],
    tools=mcp.get_callable_tools(),
    max_turns=2
)
mcp.close()
```

### Key Methods

| Method | Description | File Reference |
|--------|-------------|----------------|
| `__init__` | Connect to stdio or HTTP MCP server | [aisuite/mcp/client.py:67-96]() |
| `from_config` | Create client from configuration dictionary | [aisuite/mcp/client.py:137-190]() |
| `get_callable_tools` | Get tools as Python callables | [aisuite/mcp/client.py:545-593]() |
| `call_tool` | Execute tool call via the protocol | [aisuite/mcp/client.py:616-649]() |
| `close` | Close connection and cleanup resources | [aisuite/mcp/client.py:715-737]() |

Sources: [aisuite/mcp/client.py:34-789]()

---

## Transport Types

### stdio Transport (Subprocess)

The stdio transport launches an MCP server as a subprocess and communicates via standard input/output.

```mermaid
graph LR
    subgraph "aisuite Process"
        MCPClient["MCPClient"]
        Params["StdioServerParameters"]
    end
    subgraph "OS Level"
        PipeIn["stdin"]
        PipeOut["stdout"]
    end
    subgraph "Server Process"
        Server["MCP Server Subprocess"]
    end

    MCPClient --> Params
    Params -- "spawn" --> Server
    MCPClient -- "JSON-RPC" --> PipeIn
    PipeIn --> Server
    Server --> PipeOut
    PipeOut -- "JSON-RPC" --> MCPClient
```

**Configuration:**
The `command` and `args` parameters are used for stdio transport [aisuite/mcp/client.py:108-113]().

### HTTP Transport (JSON-RPC + SSE)

The HTTP transport connects to remote MCP servers via HTTP, supporting JSON-RPC 2.0 for requests and Server-Sent Events (SSE) for streaming responses.

**Key Features:**
- **`server_url`**: The base URL of the MCP server [aisuite/mcp/client.py:120]().
- **`headers`**: Optional headers for authentication (e.g., Bearer tokens) [aisuite/mcp/client.py:121]().
- **SSE Support**: Handles `text/event-stream` for protocol responses [aisuite/mcp/client.py:426-445]().

Sources: [aisuite/mcp/client.py:119-128](), [aisuite/mcp/client.py:374-456](), [tests/mcp/test_http_transport.py:16-132]()

---

## Configuration Methods

### Config Dictionary Format

Users can pass raw dictionaries to the `tools` parameter. aisuite validates these using `validate_mcp_config` [aisuite/mcp/config.py:49]().

| Field | Type | Description |
|-------|------|-------------|
| `type` | `"mcp"` | Identifies the tool as MCP [aisuite/mcp/config.py:15]() |
| `name` | `str` | Name for the server/prefix [aisuite/mcp/config.py:16]() |
| `command` | `str` | stdio command [aisuite/mcp/config.py:19]() |
| `server_url`| `str` | HTTP endpoint [aisuite/mcp/config.py:25]() |

Sources: [aisuite/mcp/config.py:11-40](), [aisuite/mcp/client.py:137-170]()

---

## Tool Discovery and Execution

### MCP Schema Preservation

A critical feature of the integration is preserving the original JSON Schema from the MCP server. The `MCPToolWrapper` stores this in `__mcp_input_schema__` [aisuite/mcp/tool_wrapper.py:75]().

The `Tools` class in `aisuite/utils/tools.py` checks for this attribute to avoid lossy conversion when sending schemas to LLM providers like OpenAI [aisuite/utils/tools.py:89-93]().

### Complex Schema Support
The system correctly handles nested objects and arrays (e.g., `List[dict]`) which are common in MCP servers like the Knowledge Graph memory server [tests/mcp/test_mcp_memory_integration.py:20-48]().

Sources: [aisuite/mcp/tool_wrapper.py:38-76](), [aisuite/utils/tools.py:84-108](), [tests/utils/test_tools_mcp_schema.py:26-49]()

---

## Error Handling and Lifecycle

- **Automatic Cleanup**: Using the `MCPClient` as a context manager ensures the server process is terminated [aisuite/mcp/client.py:764-778]().
- **Import Errors**: The client provides helpful messages if the `mcp` or `httpx` packages are missing [aisuite/mcp/client.py:18-28]().
- **Validation**: The `validate_mcp_config` function ensures that either `command` or `server_url` is provided, but not both [aisuite/mcp/config.py:99-103]().

Sources: [aisuite/mcp/client.py:715-778](), [aisuite/mcp/config.py:49-150]()

---

## Child Pages

- [MCP Overview](#7.1) — Detailed introduction to MCP concepts and aisuite's role.
- [MCP Configuration](#7.2) — Deep dive into the `MCPConfig` TypedDict and client instantiation.
- [stdio Transport](#7.3) — Subprocess management, `StdioServerParameters`, and local server examples.
- [HTTP Transport](#7.4) — SSE streaming, JSON-RPC implementation, and `httpx` integration.
- [Using MCP Tools](#7.5) — Tool prefixing, filtering, and mixing with Python functions.

---

