<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 3 Python SDK · fetched 2026-11-13 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/agent/streaming.mdx](docs/python/agent/streaming.mdx)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/examples/stream_example.py](libraries/python/examples/stream_example.py)
- [libraries/python/mcp_use/__init__.py](libraries/python/mcp_use/__init__.py)
- [libraries/python/mcp_use/agents/prompts/system_prompt_builder.py](libraries/python/mcp_use/agents/prompts/system_prompt_builder.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)
- [libraries/python/mcp_use/logging.py](libraries/python/mcp_use/logging.py)
- [libraries/python/mcp_use/telemetry/utils.py](libraries/python/mcp_use/telemetry/utils.py)
- [libraries/python/tests/integration/agent/test_agent_run.py](libraries/python/tests/integration/agent/test_agent_run.py)

</details>





The Python SDK provides a complete implementation of the Model Context Protocol for building AI agents, clients, and servers in Python 3.11+. This SDK enables Python applications to connect to MCP servers, execute tools, and build multi-step reasoning agents that leverage LLMs with tool access.

**Scope**: This page covers the Python SDK architecture, core components, and usage patterns. For detailed documentation on specific components, see the child pages:
- [MCPAgent (Python)](#3.1) — Detailed documentation of the Python `MCPAgent` class.
- [MCPClient (Python)](#3.2) — Documentation of the Python `MCPClient` class for managing connections.
- [Connectors and Sessions (Python)](#3.3) — Explain the connector architecture and transport protocols.
- [Server Manager (Python)](#3.4) — Document dynamic multi-server orchestration.
- [Python Server (MCPServer)](#3.5) — Document the Python `MCPServer` class for building servers.
- [Python Examples](#3.6) — Annotated examples demonstrating common patterns.

## Architecture Overview

The Python SDK is organized into three primary capabilities: Agents, Clients, and Servers.

```mermaid
graph TB
    subgraph "mcp_use Package"
        Agent["MCPAgent<br/>(mcp_use.agents.mcpagent)"]
        Client["MCPClient<br/>(mcp_use.client)"]
        Server["MCPServer<br/>(mcp_use.server)"]
        
        subgraph "mcp_use.client.*"
            Session["MCPSession<br/>(mcp_use.session)"]
            subgraph "Connectors"
                StdioConn["StdioConnector<br/>(mcp_use.connectors)"]
                HttpConn["HttpConnector<br/>(mcp_use.connectors)"]
                WSConn["WebSocketConnector<br/>(mcp_use.connectors)"]
            end
        end
        
        subgraph "mcp_use.agents.*"
            subgraph "Adapters"
                LCAdapter["LangChainAdapter"]
                OpenAIAdapter["OpenAIAdapter"]
                AnthropicAdapter["AnthropicAdapter"]
            end
            ServerMgr["ServerManager"]
        end
        
        subgraph "mcp_use.server.*"
            Router["MCPRouter"]
            Middleware["MiddlewareManager"]
        end
    end
    
    App["Application Code"] --> Agent
    App --> Client
    App --> Server
    
    Agent --> Client
    Agent --> LCAdapter
    Agent --> ServerMgr
    
    Client --> Session
    Session --> StdioConn
    Session --> HttpConn
    Session --> WSConn
    
    Server --> Router
    Server --> Middleware
```

Sources: [libraries/python/README.md:33-40](), [libraries/python/mcp_use/__init__.py:1-42]()

## Core Components

### MCPAgent
The `MCPAgent` class ([libraries/python/mcp_use/__init__.py:16]()) is the high-level interface for building AI agents. It leverages LangChain for orchestration and supports multi-step reasoning, streaming output, and structured data return via Pydantic.

**Key Features**:
- **Streaming**: `agent.stream(query)` yields incremental reasoning steps and tool actions [docs/python/agent/streaming.mdx:38-61]().
- **Pretty Display**: Rich terminal output with color-coded tool calls.
- **Observability**: Built-in support for Langfuse and Laminar [libraries/python/mcp_use/__init__.py:15-16]().

For details, see [MCPAgent (Python)](#3.1).

### MCPClient
The `MCPClient` ([libraries/python/mcp_use/__init__.py:17]()) manages connections to one or more MCP servers. It handles configuration parsing, session lifecycle, and transport routing.

**Key Responsibilities**:
- **Multi-Server Orchestration**: Connect to multiple servers simultaneously [libraries/python/examples/multi_server_example.py:18-62]().
- **Transport Support**: Supports `stdio`, `sse`, `streamable-http`, and `websocket` [libraries/python/README.md:53-54]().
- **Full Conformance**: Achieved 100% client conformance (20/20).

For details, see [MCPClient (Python)](#3.2).

### MCPServer
The `MCPServer` class ([libraries/python/mcp_use/__init__.py:21]()) allows developers to create their own MCP servers in Python. It provides a FastAPI-like experience with decorators for tools, resources, and prompts.

**Key Features**:
- **MCPRouter**: Modularize server logic into separate routers.
- **CLI Scaffolding**: Use `create-mcp-use` to quickly generate new projects.
- **Auto-Retry Port**: Automatically finds the next available port if the default is in use.

For details, see [Python Server (MCPServer)](#3.5).

### Connector Architecture
Connectors implement the `BaseConnector` interface ([libraries/python/mcp_use/__init__.py:20]()) to abstract the underlying transport protocol.

| Connector | Transport | Usage |
| :--- | :--- | :--- |
| `StdioConnector` | stdin/stdout | Local subprocess servers [libraries/python/mcp_use/__init__.py:20-20]() |
| `HttpConnector` | SSE / HTTP | Remote servers over HTTP [libraries/python/mcp_use/__init__.py:20-20]() |
| `WebSocketConnector` | WebSocket | Real-time bidirectional streams [libraries/python/mcp_use/__init__.py:20-20]() |

For details, see [Connectors and Sessions (Python)](#3.3).

## System Entity Mapping

The following diagram bridges natural language concepts to specific code entities within the Python SDK.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["The Agent"]
        B["The Client Connection Manager"]
        C["The Transport Protocol"]
        D["The Tool Server"]
    end

    subgraph "Code Entity Space"
        A1["MCPAgent<br/>(mcp_use.agents.mcpagent)"]
        B1["MCPClient<br/>(mcp_use.client)"]
        C1["BaseConnector<br/>(mcp_use.connectors.base)"]
        D1["MCPServer<br/>(mcp_use.server)"]
    end

    A -- "uses" --> A1
    B -- "manages" --> B1
    C -- "implemented by" --> C1
    D -- "built with" --> D1

    A1 -- "connects via" --> B1
    B1 -- "utilizes" --> C1
    C1 -- "communicates with" --> D1
```

Sources: [libraries/python/mcp_use/__init__.py:16-22](), [libraries/python/README.md:33-40]()

## Configuration and Setup

The SDK is installed via `pip` and requires Python 3.11+.

```bash
pip install mcp-use
```

### Dependency Groups
- `mcp-use[anthropic]`: Installs `langchain_anthropic`.
- `mcp-use[openai]`: Installs `langchain_openai`.
- `mcp-use[e2b]`: Installs `e2b-code-interpreter` for sandboxed execution.

### Logging and Debugging
The SDK includes a centralized `Logger` [libraries/python/mcp_use/logging.py:18-23](). Debugging can be enabled globally:

```python
from mcp_use import set_debug
set_debug(2) # 0=off, 1=info, 2=debug
```

Sources: [libraries/python/mcp_use/__init__.py:46-52](), [libraries/python/mcp_use/logging.py:113-146]()

## Advanced Capabilities

- **Server Manager**: Dynamically search and connect to servers based on tool requirements [libraries/python/examples/airbnb_use.py:33-33](). For details, see [Server Manager (Python)](#3.4).
- **Code Mode**: Execute LLM-generated code in isolated sandboxes using the `CodeExecutor`.
- **Middleware**: Intercept and modify MCP requests/responses, including handshake initialization (`on_initialize`) [libraries/python/examples/example_middleware.py:28-73]().
- **Protocol Handlers**: Specialized handlers for logging, completions, and subscriptions.

Sources: [libraries/python/examples/example_middleware.py:28-73](), [libraries/python/examples/airbnb_use.py:33-33]()

---

