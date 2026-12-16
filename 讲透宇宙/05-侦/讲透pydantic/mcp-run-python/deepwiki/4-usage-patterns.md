<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 4 Usage Patterns · fetched 2026-11-25 -->

# Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)
- [mcp_run_python/code_sandbox.py](mcp_run_python/code_sandbox.py)

</details>



This page provides an overview of the different ways to use `mcp-run-python` for executing Python code in a sandboxed environment. Each pattern is designed for specific use cases, ranging from quick command-line invocation to programmatic integration with AI agents.

For detailed documentation on specific APIs and configurations, see [API Reference](#8). For security considerations across all usage patterns, see [Security and Isolation](#6).

## Overview

`mcp-run-python` supports four primary usage patterns, each serving different needs:

| Pattern | Entry Point | Use Case | Transport Mode |
|---------|-------------|----------|----------------|
| **Code Sandbox API** | `code_sandbox()` context manager | Direct Python code execution in your application | Internal MCP over stdio |
| **CLI Usage** | `mcp-run-python` command | Standalone server for external MCP clients | stdio or streamable_http |
| **Direct MCP Client Integration** | `async_prepare_deno_env()` | Custom MCP client with full control | Any transport |
| **Pydantic AI Integration** | `MCPServerStdio` with toolsets | AI agents that need Python execution | stdio |

**Sources:** [README.md:30-168]()

## Architecture by Usage Pattern

The following diagram illustrates how each usage pattern maps to the system architecture layers:

```mermaid
graph TB
    subgraph "Pattern 1: Code Sandbox API"
        CS["code_sandbox()"]
        CS_User["Your Application Code"]
    end
    
    subgraph "Pattern 2: CLI Usage"
        CLI["mcp-run-python CLI"]
        External["External MCP Client<br/>(Claude Desktop, etc)"]
    end
    
    subgraph "Pattern 3: Direct MCP Integration"
        PrepEnv["async_prepare_deno_env()"]
        MCPClient["Your MCP Client<br/>(e.g., MCPServerStdio)"]
    end
    
    subgraph "Pattern 4: Pydantic AI"
        PAI["Pydantic AI Agent"]
        Toolset["toolsets=[server]"]
    end
    
    subgraph "Orchestration Layer"
        Main["main.py"]
        Sandbox["code_sandbox.py"]
    end
    
    subgraph "Deno Runtime"
        MainTS["main.ts"]
        RunCode["runCode.ts"]
    end
    
    subgraph "Execution"
        Pyodide["Pyodide Runtime"]
    end
    
    CS_User --> CS
    CS --> Sandbox
    Sandbox --> Main
    
    External --> CLI
    CLI --> Main
    
    MCPClient --> PrepEnv
    PrepEnv --> Main
    
    PAI --> Toolset
    Toolset --> PrepEnv
    PrepEnv --> Main
    
    Main --> MainTS
    MainTS --> RunCode
    RunCode --> Pyodide
```

**Sources:** [README.md:30-168](), [mcp_run_python/deno/src/main.ts:20-55]()

## Pattern 1: Code Sandbox API

The `code_sandbox()` context manager provides the simplest way to execute Python code programmatically. It manages the entire lifecycle of the Deno environment and MCP server internally.

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant CS as "code_sandbox()"
    participant Main as "main.py"
    participant Deno as "Deno Process"
    participant Pyodide as "Pyodide"
    
    App->>CS: async with code_sandbox(dependencies=['numpy'])
    CS->>Main: prepare_deno_env()
    Main->>Deno: spawn main.ts stdio
    Deno->>Pyodide: initialize
    CS-->>App: sandbox object
    
    App->>CS: await sandbox.eval(code)
    CS->>Deno: MCP request
    Deno->>Pyodide: execute code
    Pyodide-->>Deno: result
    Deno-->>CS: MCP response
    CS-->>App: result
    
    App->>CS: exit context
    CS->>Deno: terminate
```

**Key characteristics:**
- Context manager handles setup and teardown automatically
- Dependencies specified once at initialization
- Multiple code blocks can be executed in the same sandbox
- Results returned directly as Python objects
- Internal stdio-based MCP communication

For detailed API documentation, see [Code Sandbox API](#3.1).

**Sources:** [README.md:125-152](), [mcp_run_python/code_sandbox.py]()

## Pattern 2: CLI Usage

The command-line interface runs `mcp-run-python` as a standalone MCP server, suitable for integration with external MCP clients like Claude Desktop.

```mermaid
graph LR
    User["User/Client"] --> CLI["mcp-run-python CLI"]
    
    CLI --> Stdio["stdio mode<br/>(subprocess)"]
    CLI --> HTTP["streamable_http mode<br/>(HTTP server)"]
    CLI --> Example["example mode<br/>(test script)"]
    
    Stdio --> MainTS["main.ts runStdio()"]
    HTTP --> MainTS2["main.ts runStreamableHttp()"]
    Example --> MainTS3["main.ts example()"]
    
    MainTS --> MCP["MCP Server"]
    MainTS2 --> MCP
    MainTS3 --> Direct["Direct Execution"]
```

**Transport modes:**
- **stdio**: For local subprocess communication [mcp_run_python/deno/src/main.ts:255-259]()
- **streamable_http**: For HTTP-based remote access [mcp_run_python/deno/src/main.ts:170-250]()
- **example**: For testing the installation [mcp_run_python/deno/src/main.ts:279-301]()

The CLI accepts these common arguments:
- `--deps`: Comma-separated list of Python packages to install
- `--port`: HTTP server port (streamable_http mode only)
- `--return-mode`: Output format (`xml` or `json`)

For complete CLI reference, see [CLI Reference](#8.2).

**Sources:** [README.md:34-51](), [mcp_run_python/deno/src/main.ts:20-55](), [tests/test_cli.py:1-20]()

## Pattern 3: Direct MCP Client Integration

The `async_prepare_deno_env()` function provides direct control over the Deno environment for custom MCP client implementations. This pattern is useful when you need fine-grained control over the server lifecycle or want to implement custom transport mechanisms.

```mermaid
graph TB
    App["Your Application"]
    PrepEnv["async_prepare_deno_env(mode, deps)"]
    DenoEnv["DenoEnv object"]
    MCPClient["Your MCP Client"]
    Deno["Deno Process"]
    
    App --> PrepEnv
    PrepEnv --> |"returns"| DenoEnv
    DenoEnv --> |".args, .cwd"| MCPClient
    MCPClient --> |"spawns with args"| Deno
    
    DenoEnv -.-> |"__aenter__: install deps"| PrepEnv
    DenoEnv -.-> |"__aexit__: cleanup"| PrepEnv
```

**Key components:**
- `async_prepare_deno_env(mode, deps=None)`: Async context manager that returns a `DenoEnv` object
- `DenoEnv.args`: Command-line arguments for spawning the Deno process
- `DenoEnv.cwd`: Working directory for the Deno process

This pattern gives you:
- Control over when dependencies are installed
- Ability to customize the MCP client implementation
- Direct access to Deno process parameters
- Support for any MCP transport mechanism

For detailed usage examples, see [Direct MCP Client Integration](#3.3).

**Sources:** [README.md:92-123](), [mcp_run_python/main.py]()

## Pattern 4: Pydantic AI Integration

`mcp-run-python` integrates seamlessly with Pydantic AI agents through the `MCPServerStdio` class. The server is registered as a toolset, making the `run_python_code` tool available to the AI agent.

```mermaid
graph TB
    Agent["Pydantic AI Agent"]
    Toolset["toolsets=[server]"]
    MCPServer["MCPServerStdio"]
    PrepEnv["async_prepare_deno_env()"]
    Deno["Deno Process"]
    Tool["run_python_code tool"]
    
    Agent --> Toolset
    Toolset --> MCPServer
    MCPServer --> PrepEnv
    PrepEnv --> Deno
    
    Agent -.-> |"agent.run(query)"| Tool
    Tool -.-> Deno
    Deno -.-> |"result"| Agent
```

**Two integration approaches:**

1. **Using uvx** (simplest, suitable for quick prototypes):
   - Server command: `uvx mcp-run-python@latest stdio`
   - No dependency management in code
   - Dependencies passed via `--deps` CLI argument

2. **Using async_prepare_deno_env** (recommended for production):
   - Full control over Deno environment
   - Dependencies specified in Python code
   - Better error handling and logging

The agent automatically discovers the `run_python_code` tool and can invoke it to execute Python code based on natural language requests.

For complete integration examples, see [Pydantic AI Integration](#3.4).

**Sources:** [README.md:52-123]()

## Choosing the Right Pattern

Use this decision tree to select the appropriate usage pattern:

```mermaid
graph TD
    Start["Need to execute Python code?"]
    Start --> Q1{"In your own<br/>Python application?"}
    
    Q1 --> |Yes| Q2{"Need MCP protocol<br/>features?"}
    Q1 --> |No| External["Use CLI Usage<br/>(Pattern 2)"]
    
    Q2 --> |No| Simple["Use Code Sandbox API<br/>(Pattern 1)"]
    Q2 --> |Yes| Q3{"Using Pydantic AI?"}
    
    Q3 --> |Yes| PAI["Use Pydantic AI Integration<br/>(Pattern 4)"]
    Q3 --> |No| Direct["Use Direct MCP Integration<br/>(Pattern 3)"]
    
    External --> Q4{"Local or remote?"}
    Q4 --> |Local| Stdio["stdio mode"]
    Q4 --> |Remote| HTTP["streamable_http mode"]
```

**Pattern selection criteria:**

| Choose | When you need |
|--------|---------------|
| **Code Sandbox API** | Simple, direct code execution without MCP overhead |
| **CLI Usage** | Standalone server for external clients or testing |
| **Direct MCP Integration** | Custom MCP client with full lifecycle control |
| **Pydantic AI Integration** | AI agents with Python execution capabilities |

**Sources:** [README.md:30-168]()

## Common Features Across All Patterns

Regardless of which pattern you use, all share these core capabilities:

- **Dependency installation**: Specify Python packages to install via `micropip`
- **Sandboxed execution**: Code runs in Pyodide WebAssembly environment
- **Complete output capture**: stdout, stderr, and return values
- **Error reporting**: Detailed error messages and stack traces
- **Async support**: All APIs support `async`/`await` patterns
- **Logging**: MCP logging messages for stdout/stderr [README.md:153-157]()

The dependency installation follows a two-phase process for security:
1. Dependencies installed with write permissions to `node_modules`
2. User code executed with read-only permissions

For details on the security model, see [Security and Isolation](#6).

**Sources:** [README.md:20-27](), [README.md:159-168]()

---

