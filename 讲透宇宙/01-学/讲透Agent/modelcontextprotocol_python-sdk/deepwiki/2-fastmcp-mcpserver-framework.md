<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 2 FastMCP / MCPServer Framework · fetched 2026-11-13 -->

# FastMCP / MCPServer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [examples/servers/everything-server/mcp_everything_server/server.py](examples/servers/everything-server/mcp_everything_server/server.py)
- [src/mcp/server/context.py](src/mcp/server/context.py)
- [src/mcp/server/mcpserver/context.py](src/mcp/server/mcpserver/context.py)
- [src/mcp/server/mcpserver/server.py](src/mcp/server/mcpserver/server.py)
- [src/mcp/shared/message.py](src/mcp/shared/message.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/issues/test_176_progress_token.py](tests/issues/test_176_progress_token.py)
- [tests/server/mcpserver/test_server.py](tests/server/mcpserver/test_server.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



## Purpose and Scope

The `MCPServer` (formerly `FastMCP`) framework is a high-level, decorator-based API designed for building Model Context Protocol servers with minimal boilerplate. It abstracts the complexities of the low-level protocol, providing automatic JSON schema generation from Python type hints, context injection for server capabilities (like logging and progress), and integrated lifespan management.

This page provides a high-level overview of the framework. For detailed implementation guides, refer to the child pages:
- [Creating a FastMCP Server](#2.1) — Server instantiation, identity, and transports.
- [Tool System](#2.2) — Defining tools with `@mcp.tool()`.
- [Resources & Prompts](#2.3) — Exposing data via URIs and prompt templates.
- [Function Metadata & Schema Generation](#2.4) — How type hints become JSON schemas.
- [Context Injection & Lifespan Management](#2.5) — Logging, progress, and shared resources.
- [Extensions, Apps & Middleware](#2.6) — Bundling behavior and UI extensions.
- [Subscriptions & Caching](#2.7) — Real-time notifications and result freshness.

Sources: [src/mcp/server/mcpserver/server.py:1-41](), [README.md:49-85]()

---

## Architecture Overview

The framework acts as an ergonomic wrapper around the low-level `Server` class. It uses a series of "Managers" to track registered tools, resources, and prompts, and automatically maps incoming JSON-RPC requests to the appropriate decorated Python functions.

### Code Entity Relationship

```mermaid
graph TB
    subgraph "MCPServer Layer"
        MCPS["MCPServer Instance"]
        TM["ToolManager"]
        RM["ResourceManager"]
        PM["PromptManager"]
        CTX["Context Object"]
        
        MCPS --> TM
        MCPS --> RM
        MCPS --> PM
    end
    
    subgraph "Low-Level Protocol Layer"
        LLS["Server (lowlevel)"]
        TRANS["Transport (stdio/SSE/HTTP)"]
        
        MCPS -.->|delegates to| LLS
        LLS --> TRANS
    end
    
    subgraph "User Implementation"
        T_FN["@mcp.tool()"]
        R_FN["@mcp.resource()"]
        P_FN["@mcp.prompt()"]
    end
    
    T_FN -->|registered in| TM
    R_FN -->|registered in| RM
    P_FN -->|registered in| PM
    
    TM -.->|invokes| T_FN
    RM -.->|invokes| R_FN
    PM -.->|invokes| P_FN
    
    CTX -.->|injected into| T_FN
```

**Architecture Flow**: `MCPServer` initializes a low-level `Server` instance [src/mcp/server/mcpserver/server.py:160-184](). When a user decorates a function, the respective manager (`ToolManager`, `ResourceManager`, or `PromptManager`) stores the metadata [src/mcp/server/mcpserver/server.py:172-179](). At runtime, the `Server` receives requests and delegates them back to `MCPServer` handlers, which resolve the correct function and inject a `Context` object if requested [src/mcp/server/mcpserver/context.py:32-63]().

Sources: [src/mcp/server/mcpserver/server.py:159-250](), [src/mcp/server/mcpserver/tools.py:83-83](), [src/mcp/server/mcpserver/resources.py:80-80](), [src/mcp/server/mcpserver/prompts.py:75-75]()

---

## Core Components

### 1. Server Instantiation and Identity
The `MCPServer` class captures metadata like name, version, and icons, which are reported to the client during the initialization handshake.
- **Transports**: Supports `stdio_server` [src/mcp/server/mcpserver/server.py:88-88](), `SseServerTransport` [src/mcp/server/mcpserver/server.py:87-87](), and `StreamableHTTPSessionManager` [src/mcp/server/mcpserver/server.py:90-90]().
- **Settings**: Configuration is managed via the `Settings` class, which supports environment variables with the `MCP_` prefix [src/mcp/server/mcpserver/server.py:101-114]().

For details, see [Creating a FastMCP Server](#2.1).

Sources: [src/mcp/server/mcpserver/server.py:160-184](), [src/mcp/server/mcpserver/server.py:101-136]()

### 2. The Tool System
Tools are defined using the `@mcp.tool()` decorator [src/mcp/server/mcpserver/server.py:534-554](). The framework automatically:
- Converts function docstrings into tool descriptions.
- Translates Python type hints (including Pydantic models) into JSON Schema [src/mcp/server/mcpserver/server.py:541-545]().
- Supports structured outputs via the `output_schema` parameter.

For details, see [Tool System](#2.2) and [Function Metadata & Schema Generation](#2.4).

Sources: [src/mcp/server/mcpserver/server.py:534-560](), [README.md:60-63]()

### 3. Resources and Prompts
- **Resources**: Expose data via URI templates (e.g., `greeting://{name}`) using the `@mcp.resource()` decorator [src/mcp/server/mcpserver/server.py:562-585]().
- **Prompts**: Create reusable templates for LLM interactions using `@mcp.prompt()` [src/mcp/server/mcpserver/server.py:587-606]().

For details, see [Resources & Prompts](#2.3).

Sources: [src/mcp/server/mcpserver/server.py:562-606](), [README.md:66-70]()

### 4. Context and Lifespan
- **Context**: Functions can request a `Context` object to perform logging, report progress, or read other resources [src/mcp/server/mcpserver/context.py:32-63]().
- **Lifespan**: Use the `lifespan` parameter to manage external connections that should persist across the server's life [src/mcp/server/mcpserver/server.py:147-156]().

For details, see [Context Injection & Lifespan Management](#2.5).

Sources: [src/mcp/server/mcpserver/context.py:113-121](), [src/mcp/server/mcpserver/server.py:181-181]()

---

## Natural Language to Code Mapping

This diagram maps common development tasks to the specific classes and methods in the framework.

```mermaid
graph LR
    subgraph "Development Goal"
        START["Start Server"]
        LOG["Log Messages"]
        PROGRESS["Report Progress"]
        SCHEMA["Define Inputs"]
        RESOURCES["Serve Files"]
    end

    subgraph "Code Entity"
        RUN["MCPServer.run()"]
        CTX_LOG["Context.info()"]
        CTX_PROG["Context.report_progress()"]
        HINTS["Python Type Hints"]
        RES_DEC["@mcp.resource()"]
    end

    START --> RUN
    LOG --> CTX_LOG
    PROGRESS --> CTX_PROG
    SCHEMA --> HINTS
    RESOURCES --> RES_DEC
```

**Mapping Logic**:
- Starting a server is handled by the `run()` method of `MCPServer` [src/mcp/server/mcpserver/server.py:465-474]().
- Observability (logging and progress) is provided by the `Context` object injected into handlers [src/mcp/server/mcpserver/context.py:113-121]().
- Argument definitions rely on standard Python type hints, which are processed into tool and resource schemas [README.md:83-84]().

Sources: [src/mcp/server/mcpserver/server.py:465-510](), [src/mcp/server/mcpserver/context.py:32-63](), [README.md:55-70]()

---

