<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 6 Core Components · fetched 2026-11-25 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)
- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



This document provides detailed technical documentation of the major components in the mcp-run-python system. Each component is described with its primary responsibilities, key code entities, and relationships to other components.

For architectural context and how these components fit into the overall system flow, see [Architecture](#5). For implementation details of specific subsystems, see the child pages under this section.

## Component Overview

The system consists of five major components that work together to provide secure Python code execution through the MCP protocol:

```mermaid
graph TB
    subgraph "Python Layer"
        CLI["CLI Component<br/>_cli.py::cli_logic()"]
        EnvPrep["Environment Preparation<br/>main.py::prepare_deno_env()"]
        AsyncEnvPrep["main.py::async_prepare_deno_env()"]
        CodeSandbox["code_sandbox.py::code_sandbox()"]
        
        CLI -->|"calls"| EnvPrep
        CodeSandbox -->|"uses"| AsyncEnvPrep
        AsyncEnvPrep -->|"wraps"| EnvPrep
    end
    
    subgraph "Deno Runtime"
        MainTS["MCP Server<br/>main.ts::main()"]
        CreateServer["main.ts::createServer()"]
        RunStdio["main.ts::runStdio()"]
        RunHTTP["main.ts::runStreamableHttp()"]
        InstallDeps["main.ts::installDeps()"]
        
        MainTS -->|"delegates to"| CreateServer
        MainTS -->|"delegates to"| RunStdio
        MainTS -->|"delegates to"| RunHTTP
        MainTS -->|"delegates to"| InstallDeps
    end
    
    subgraph "Execution Layer"
        RunCodeClass["Execution Engine<br/>runCode.ts::RunCode"]
        PyodideLoader["runCode.ts::loadPyodide()"]
        PrepareEnv["runCode.ts::preparePyEnv()"]
        
        RunCodeClass -->|"uses"| PyodideLoader
        RunCodeClass -->|"uses"| PrepareEnv
    end
    
    EnvPrep -->|"spawns subprocess"| MainTS
    CreateServer -->|"instantiates"| RunCodeClass
    InstallDeps -->|"instantiates"| RunCodeClass
```

**Sources:** [mcp_run_python/main.py:1-214](), [mcp_run_python/_cli.py:1-73](), [mcp_run_python/deno/src/main.ts:1-357]()

## Component Relationships and Data Flow

The following diagram illustrates how data and control flow between components during typical operations:

```mermaid
sequenceDiagram
    participant CLI as "_cli.py::cli_logic()"
    participant Prep as "main.py::prepare_deno_env()"
    participant DenoEnv as "DenoEnv dataclass"
    participant MainTS as "main.ts::main()"
    participant CreateSrv as "main.ts::createServer()"
    participant RunCode as "runCode.ts::RunCode"
    
    CLI->>Prep: "prepare_deno_env(mode, deps, ...)"
    Prep->>Prep: "Create temp directory"
    Prep->>Prep: "Copy deno files to temp"
    Prep->>Prep: "_deno_install_args(deps)"
    Prep->>MainTS: "subprocess.Popen('deno run ... noop')"
    MainTS->>RunCode: "installDeps(deps)"
    RunCode-->>MainTS: "success/error"
    MainTS-->>Prep: "exit code"
    Prep->>Prep: "_deno_run_args(mode, ...)"
    Prep->>DenoEnv: "DenoEnv(cwd, args)"
    Prep-->>CLI: "yield DenoEnv"
    CLI->>MainTS: "subprocess.run(env.args)"
    MainTS->>CreateSrv: "createServer(deps, returnMode)"
    CreateSrv->>RunCode: "new RunCode()"
    CreateSrv-->>MainTS: "McpServer instance"
```

**Sources:** [mcp_run_python/_cli.py:16-61](), [mcp_run_python/main.py:76-137](), [mcp_run_python/deno/src/main.ts:20-59]()

## Python Orchestration Components

### Environment Preparation Module

The `main.py` module provides the core orchestration logic for setting up and managing the Deno runtime environment.

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `prepare_deno_env()` | Synchronous environment setup | Creates temp directory, copies Deno files, installs dependencies, yields `DenoEnv` |
| `async_prepare_deno_env()` | Async variant of environment setup | Wraps `prepare_deno_env()` using `_asyncify()` |
| `run_mcp_server()` | Complete server lifecycle management | Calls `prepare_deno_env()`, spawns subprocess, handles cleanup |

**Key Data Structures:**

```python
@dataclass
class DenoEnv:
    cwd: Path          # Working directory for Deno subprocess
    args: list[str]    # Command-line arguments for 'deno run'
```

The `DenoEnv` dataclass encapsulates all information needed to spawn the Deno subprocess in the correct environment.

**Two-Phase Initialization:**

The environment preparation follows a two-phase pattern:

1. **Dependency Installation Phase** ([main.py:111-124]())
   - Spawns subprocess with `_deno_install_args()` which includes `--allow-write=./node_modules`
   - Runs `main.ts noop` mode to trigger dependency installation
   - Captures and forwards log output via `deps_log_handler`

2. **Execution Environment Phase** ([main.py:126-133]())
   - Builds args with `_deno_run_args()` which uses `--allow-read=./node_modules` (no write permission)
   - Returns `DenoEnv` with read-only access to installed dependencies

**Sources:** [mcp_run_python/main.py:70-214]()

### CLI Component

The `_cli.py` module provides the command-line interface and argument parsing.

**Core Function:** `cli_logic(args_list)` ([_cli.py:16-61]())

**Supported Modes:**
- `stdio`: Process-based communication using stdin/stdout
- `streamable-http`: HTTP transport with stateful sessions
- `streamable-http-stateless`: HTTP transport without session management
- `example`: Runs a demonstration script

**Key Arguments:**

| Argument | Type | Purpose |
|----------|------|---------|
| `--port` | int | HTTP server port (default: 3001) |
| `--deps` | str | Comma-separated list of Python packages to install |
| `--disable-networking` | flag | Blocks network access during code execution |
| `--verbose` | flag | Enables debug logging |
| `--version` | flag | Displays version and exits |

The CLI delegates to `run_mcp_server()` after parsing arguments and provides a `deps_log_handler` callback to format installation logs.

**Sources:** [mcp_run_python/_cli.py:1-73]()

## Deno Runtime Components

### MCP Server Entry Point

The `main.ts` file serves as the entry point for the Deno runtime and orchestrates all server modes.

**Main Function Flow:**

```mermaid
graph TB
    MainFunc["main.ts::main()"]
    ParseArgs["parseArgs(Deno.args)"]
    
    MainFunc -->|"parse flags"| ParseArgs
    
    ParseArgs -->|"args[0] === 'stdio'"| RunStdio["runStdio(deps, returnMode)"]
    ParseArgs -->|"args[0] === 'streamable_http'"| RunHTTP["runStreamableHttp(port, deps, returnMode, false)"]
    ParseArgs -->|"args[0] === 'streamable_http_stateless'"| RunHTTPStateless["runStreamableHttp(port, deps, returnMode, true)"]
    ParseArgs -->|"args[0] === 'example'"| Example["example(deps)"]
    ParseArgs -->|"args[0] === 'noop'"| InstallDeps["installDeps(deps)"]
    
    RunStdio -->|"creates"| McpServer1["McpServer + StdioServerTransport"]
    RunHTTP -->|"creates"| McpServer2["McpServer + StreamableHTTPServerTransport"]
    RunHTTPStateless -->|"creates"| McpServer3["McpServer + StreamableHTTPServerTransport"]
```

**Sources:** [mcp_run_python/deno/src/main.ts:20-59]()

### Server Factory Function

The `createServer(deps, returnMode)` function ([main.ts:64-125]()) creates and configures an `McpServer` instance with the `run_python_code` tool.

**Server Configuration:**

```typescript
new McpServer(
  {
    name: 'MCP Run Python',
    version: VERSION,
  },
  {
    instructions: 'Call the "run_python_code" tool with the Python code to run.',
    capabilities: { logging: {} },
  }
)
```

**Tool Registration:** ([main.ts:93-123]())

| Parameter | Schema | Description |
|-----------|--------|-------------|
| `python_code` | `z.string()` | Python code to execute |
| `global_variables` | `z.record(z.string(), z.any()).default({})` | Global variables available during execution |

The tool handler:
1. Instantiates a `RunCode` instance
2. Calls `runCode.run(deps, logCallback, codeFile, global_variables, useJson)`
3. Formats results using `asXml()` or `asJson()`
4. Returns `ToolResult` with `TextContent`

**Sources:** [mcp_run_python/deno/src/main.ts:64-125]()

### Transport Implementations

The server supports three transport modes, each implemented as a separate function:

#### Stdio Transport

**Function:** `runStdio(deps, returnMode)` ([main.ts:296-300]())

Creates a single `McpServer` instance connected to `StdioServerTransport`. Used for local process communication and subprocess integration.

#### HTTP Stateful Transport

**Function:** `createStatefulHttpServer(deps, returnMode)` ([main.ts:214-291]())

Implements session management with the following endpoints:
- `POST /mcp`: Initialize session (with `mcp-session-id` header) or send requests
- `GET /mcp`: Server-to-client notifications (requires session ID)
- `DELETE /mcp`: Session termination

Session lifecycle:
1. Client sends `POST /mcp` with initialize request (no session ID)
2. Server generates UUID via `randomUUID()` and returns in response
3. Server stores `StreamableHTTPServerTransport` in `transports[sessionId]` map
4. Subsequent requests reuse the same transport
5. Transport cleanup occurs on `onclose` event

**Sources:** [mcp_run_python/deno/src/main.ts:214-291]()

#### HTTP Stateless Transport

**Function:** `createStatelessHttpServer(deps, returnMode)` ([main.ts:181-212]())

Creates a fresh `McpServer` and `StreamableHTTPServerTransport` for each request. No session state is maintained. The transport and server are closed when the response completes.

**Sources:** [mcp_run_python/deno/src/main.ts:181-212]()

## Execution Engine Component

The `RunCode` class in `runCode.ts` manages Pyodide initialization, dependency installation, and Python code execution. This is covered in detail in [Code Execution Engine](#6.3).

Key responsibilities:
- Loading Pyodide runtime
- Installing packages via micropip
- Executing Python code with output capture
- Serializing return values to JSON/XML

## Dependency Installation Component

The `installDeps(deps)` function ([main.ts:305-315]()) provides standalone dependency installation:

```mermaid
graph LR
    InstallDeps["main.ts::installDeps(deps)"]
    RunCode["new RunCode()"]
    RunMethod["runCode.run(deps, logCallback)"]
    
    InstallDeps -->|"instantiate"| RunCode
    RunCode -->|"call"| RunMethod
    RunMethod -->|"status !== 'success'"| ExitError["Deno.exit(1)"]
    RunMethod -->|"status === 'success'"| Return["return"]
```

This function is invoked by the `noop` mode ([main.ts:42-44]()) during the dependency installation phase managed by `prepare_deno_env()`.

**Sources:** [mcp_run_python/deno/src/main.ts:305-315](), [mcp_run_python/main.py:111-124]()

## Component Integration Summary

The following table summarizes the primary interfaces between components:

| From Component | To Component | Interface | Purpose |
|----------------|--------------|-----------|---------|
| CLI | `prepare_deno_env()` | Function call | Environment setup |
| `prepare_deno_env()` | Deno subprocess | `subprocess.Popen()` | Dependency installation |
| `prepare_deno_env()` | Deno subprocess | `subprocess.run()` | Server execution (via returned `DenoEnv`) |
| `main.ts::main()` | `createServer()` | Function call | Server instantiation |
| `createServer()` | `RunCode` | Class instantiation | Execution engine creation |
| `McpServer` | Tool handler | Callback | Code execution requests |
| Tool handler | `RunCode.run()` | Method call | Python code execution |
| `main.ts` | `StdioServerTransport` / `StreamableHTTPServerTransport` | MCP SDK classes | Protocol transport |

**Sources:** [mcp_run_python/main.py:1-214](), [mcp_run_python/_cli.py:1-73](), [mcp_run_python/deno/src/main.ts:1-357]()

---

