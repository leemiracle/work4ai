<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 5 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



This document explains the multi-layer architecture of `mcp-run-python`, covering how the system bridges Python, Deno, and WebAssembly environments to provide sandboxed Python code execution via the Model Context Protocol. For detailed information about specific components, see subsections: [System Overview](#5.1), [Python Orchestration Layer](#5.2), [Deno/TypeScript Runtime](#5.3), [Communication Transports](#5.4), and [MCP Protocol Integration](#5.5).

## Architectural Overview

`mcp-run-python` uses a three-layer architecture that separates concerns across different runtime environments:

```mermaid
graph TB
    subgraph Layer1["Python Layer (mcp_run_python)"]
        CLI["_cli.py<br/>CLI Entry Point"]
        MainPy["main.py<br/>prepare_deno_env()<br/>async_prepare_deno_env()"]
        Sandbox["code_sandbox.py<br/>code_sandbox()<br/>CodeSandbox class"]
    end
    
    subgraph Layer2["Deno Runtime (deno/src/)"]
        MainTs["main.ts<br/>createServer()<br/>runStdio()<br/>runStreamableHttp()"]
        RunCodeTs["runCode.ts<br/>RunCode class<br/>run() method"]
        PrepEnvCode["prepareEnvCode.ts<br/>Inlined Python installer"]
    end
    
    subgraph Layer3["Pyodide Execution"]
        PyodideRuntime["Pyodide<br/>loadPyodide()<br/>runPythonAsync()"]
        Micropip["micropip<br/>install()"]
    end
    
    CLI -->|"spawns subprocess"| MainPy
    Sandbox -->|"uses"| MainPy
    MainPy -->|"subprocess.Popen()<br/>deno run noop"| MainTs
    MainPy -->|"subprocess.run()<br/>deno run stdio/http"| MainTs
    
    MainTs -->|"instantiates"| RunCodeTs
    RunCodeTs -->|"loadPyodide()"| PyodideRuntime
    RunCodeTs -->|"preparePyEnv()"| PrepEnvCode
    PrepEnvCode -->|"executes via Pyodide"| Micropip
    
    PyodideRuntime -->|"executes"| UserCode["User Python Code"]
    
    style Layer1 fill:#f9f9f9
    style Layer2 fill:#f0f0f0
    style Layer3 fill:#e8e8e8
```

**Sources:** [mcp_run_python/main.py:1-214](), [mcp_run_python/deno/src/main.ts:1-357](), [mcp_run_python/deno/src/runCode.ts:1-200]()

### Layer Responsibilities

| Layer | Runtime | Primary Components | Responsibility |
|-------|---------|-------------------|----------------|
| **Python Layer** | CPython | `main.py`, `code_sandbox.py`, `_cli.py` | Environment setup, subprocess orchestration, simplified APIs |
| **Deno Runtime** | Deno (TypeScript) | `main.ts`, `runCode.ts` | MCP protocol server, Pyodide management, result formatting |
| **Execution Environment** | Pyodide (WASM) | Pyodide runtime, micropip | Sandboxed Python execution, package installation |

**Sources:** [mcp_run_python/main.py:1-214](), [mcp_run_python/deno/src/main.ts:20-59]()

## Two-Phase Execution Model

The system uses a two-phase initialization pattern for security and performance:

```mermaid
sequenceDiagram
    participant Python as "main.py"
    participant TempDir as "Temporary Directory"
    participant DenoInstall as "Deno Process (noop)"
    participant DenoRun as "Deno Process (stdio/http)"
    participant Pyodide as "Pyodide Runtime"
    
    rect rgb(245, 245, 245)
        Note over Python,Pyodide: Phase 1: Environment Preparation
        Python->>TempDir: "tempfile.mkdtemp()"
        Python->>TempDir: "shutil.copytree(deno/)"
        Python->>DenoInstall: "subprocess.Popen(['deno', 'run',<br/>'--allow-write=./node_modules',<br/>'noop', '--deps=...'])"
        DenoInstall->>Pyodide: "loadPyodide()"
        DenoInstall->>Pyodide: "micropip.install(packages)"
        Pyodide-->>DenoInstall: "Packages installed"
        DenoInstall-->>Python: "Exit code 0"
    end
    
    rect rgb(250, 250, 250)
        Note over Python,Pyodide: Phase 2: Code Execution
        Python->>DenoRun: "subprocess.run(['deno', 'run',<br/>'--allow-read=./node_modules',<br/>'{mode}'])"
        DenoRun->>DenoRun: "createServer()"
        DenoRun->>DenoRun: "StdioServerTransport or<br/>StreamableHTTPServerTransport"
        
        loop "For each code execution request"
            DenoRun->>Pyodide: "runPythonAsync(code)"
            Pyodide-->>DenoRun: "result + stdout/stderr"
            DenoRun-->>DenoRun: "asXml() or asJson()"
        end
    end
    
    rect rgb(245, 245, 245)
        Note over Python,Pyodide: Phase 3: Cleanup
        Python->>DenoRun: "terminate"
        Python->>TempDir: "shutil.rmtree()"
    end
```

**Sources:** [mcp_run_python/main.py:76-137](), [mcp_run_python/main.py:165-178](), [mcp_run_python/main.py:180-206]()

### Phase 1: Environment Preparation

The `prepare_deno_env()` function [mcp_run_python/main.py:76-137]() performs:

1. **Temporary Directory Creation**: Creates a temporary directory via `tempfile.mkdtemp()` [mcp_run_python/main.py:104]()
2. **Deno Files Copy**: Copies `deno/` directory to temp location using `shutil.copytree()` [mcp_run_python/main.py:108]()
3. **Dependency Installation**: Spawns a Deno subprocess with write permissions [mcp_run_python/main.py:112]():
   - Uses `--allow-write=./node_modules` flag
   - Runs `main.ts` with `noop` command [mcp_run_python/deno/src/main.ts:42-45]()
   - Calls `installDeps()` which invokes `RunCode.run()` [mcp_run_python/deno/src/main.ts:305-315]()
   - Pyodide downloads and installs packages via micropip

### Phase 2: Code Execution

After dependencies are installed, a second Deno subprocess runs with **read-only** permissions to `node_modules` [mcp_run_python/main.py:189-194](). This subprocess:

1. **Starts MCP Server**: Calls `createServer()` [mcp_run_python/deno/src/main.ts:64-125]() which:
   - Instantiates `RunCode` [mcp_run_python/deno/src/main.ts:65]()
   - Creates `McpServer` with metadata [mcp_run_python/deno/src/main.ts:66-77]()
   - Registers `run_python_code` tool [mcp_run_python/deno/src/main.ts:93-123]()

2. **Handles Execution Requests**: Each MCP tool call triggers [mcp_run_python/deno/src/main.ts:105-122]():
   - `runCode.run()` with code and global variables
   - Pyodide executes via `runPythonAsync()`
   - Results formatted as XML or JSON [mcp_run_python/deno/src/main.ts:120]()

### Phase 3: Cleanup

The context manager ensures cleanup via `finally` block [mcp_run_python/main.py:135-136]():
- Subprocess terminated (implicit on context exit)
- Temporary directory removed with `shutil.rmtree()`

**Sources:** [mcp_run_python/main.py:76-137](), [mcp_run_python/deno/src/main.ts:20-125]()

## Communication Architecture

The system supports three transport mechanisms, all converging on the same MCP server:

```mermaid
graph TB
    subgraph Interfaces["User Interfaces"]
        CodeSandboxAPI["code_sandbox()<br/>async context manager"]
        DirectClient["Direct MCP Client<br/>mcp.Client SDK"]
        CLIAPI["CLI<br/>uvx mcp-run-python"]
    end
    
    subgraph Transports["Transport Layer"]
        StdioTransport["StdioServerTransport<br/>Process pipes<br/>stdin/stdout/stderr"]
        HTTPStateful["StreamableHTTPServerTransport<br/>stateful=True<br/>Session management"]
        HTTPStateless["StreamableHTTPServerTransport<br/>stateless=True<br/>No session state"]
    end
    
    subgraph Server["MCP Server"]
        McpServerInstance["McpServer<br/>registerTool('run_python_code')"]
    end
    
    CodeSandboxAPI -->|"spawns subprocess<br/>Popen(['deno', 'stdio'])"| StdioTransport
    DirectClient -->|"mcp.Client(stdio=...)"| StdioTransport
    DirectClient -->|"mcp.Client(streamableHttp=...)"| HTTPStateful
    CLIAPI -->|"mode='stdio'"| StdioTransport
    CLIAPI -->|"mode='streamable_http'"| HTTPStateful
    CLIAPI -->|"mode='streamable_http_stateless'"| HTTPStateless
    
    StdioTransport --> McpServerInstance
    HTTPStateful --> McpServerInstance
    HTTPStateless --> McpServerInstance
    
    style StdioTransport fill:#f0f0f0
    style HTTPStateful fill:#f5f5f5
    style HTTPStateless fill:#fafafa
```

**Sources:** [mcp_run_python/code_sandbox.py:1-100](), [mcp_run_python/deno/src/main.ts:28-38](), [mcp_run_python/deno/src/main.ts:174-291]()

### Transport Implementation Details

| Transport | Entry Point | Use Case | Session State | Server-to-Client Notifications |
|-----------|-------------|----------|---------------|-------------------------------|
| **stdio** | `runStdio()` [mcp_run_python/deno/src/main.ts:296-300]() | Local subprocess | Implicit (process lifetime) | Yes |
| **streamable_http** | `createStatefulHttpServer()` [mcp_run_python/deno/src/main.ts:214-291]() | Remote server, stateful sessions | Explicit via `mcp-session-id` header | Yes |
| **streamable_http_stateless** | `createStatelessHttpServer()` [mcp_run_python/deno/src/main.ts:181-212]() | Remote server, simple deployment | None (new server per request) | No |

**Sources:** [mcp_run_python/deno/src/main.ts:174-300]()

### Stateful HTTP Session Management

The stateful HTTP mode [mcp_run_python/deno/src/main.ts:214-291]() maintains a session registry:

```typescript
const transports: { [sessionId: string]: StreamableHTTPServerTransport } = {}
```

Sessions are created on initialization requests [mcp_run_python/deno/src/main.ts:254-270]():
- `isInitializeRequest(body)` checks for new session
- `randomUUID()` generates session ID [mcp_run_python/deno/src/main.ts:257]()
- Transport stored in `transports` object [mcp_run_python/deno/src/main.ts:260]()

**Sources:** [mcp_run_python/deno/src/main.ts:214-291]()

## Type System and Serialization Boundaries

The architecture crosses multiple language boundaries, requiring careful type management:

```mermaid
graph LR
    subgraph Python["Python Types"]
        RunSuccess["RunSuccess<br/>TypedDict<br/>status, output, return_value"]
        RunError["RunError<br/>TypedDict<br/>status, output, error"]
    end
    
    subgraph Boundary["Serialization Layer"]
        JSON["JSON via<br/>pydantic_core.to_json()"]
        XML["XML via<br/>asXml()"]
    end
    
    subgraph TypeScript["TypeScript Types"]
        RunResult["RunResult type<br/>status: 'success'|'error'"]
        PyodideInterface["PyodideInterface<br/>loadPyodide()<br/>runPythonAsync()"]
    end
    
    subgraph MCP["MCP Protocol"]
        ToolSchema["ToolSchema<br/>inputSchema: z.object({})<br/>TextContent output"]
    end
    
    RunSuccess -->|"serialized via"| JSON
    RunError -->|"serialized via"| JSON
    JSON -->|"parsed in"| TypeScript
    
    RunResult -->|"formatted via"| XML
    XML -->|"embedded in"| ToolSchema
    
    style Boundary fill:#f0f0f0
```

**Sources:** [mcp_run_python/deno/src/runCode.ts:1-200](), [mcp_run_python/deno/src/main.ts:93-123]()

### Key Type Definitions

**Python Side** [mcp_run_python/deno/src/runCode.ts:10-35]():
- `RunSuccess`: TypedDict with `status='success'`, `output`, `return_value`
- `RunError`: TypedDict with `status='error'`, `output`, `error`

**TypeScript Side** [mcp_run_python/deno/src/runCode.ts:37-48]():
- `CodeFile`: Interface with `name` and `content` properties
- `RunResult`: Union type of success/error results
- Result formatting functions: `asXml()`, `asJson()` [mcp_run_python/deno/src/runCode.ts:198-216]()

**MCP Protocol** [mcp_run_python/deno/src/main.ts:98-103]():
- Tool input schema defined with Zod: `python_code: z.string()`, `global_variables: z.record(z.string(), z.any())`
- Tool output: `TextContent` wrapping XML or JSON string

**Sources:** [mcp_run_python/deno/src/runCode.ts:10-48](), [mcp_run_python/deno/src/main.ts:93-123]()

## Build-Time Code Generation

A critical architectural feature is the embedding of Python code into TypeScript at build time:

```mermaid
graph LR
    PrepEnvPy["build/prepare_env.py<br/>Python installer script"]
    BuildScript["build/build.py<br/>Inliner script"]
    PrepEnvTs["deno/src/prepareEnvCode.ts<br/>TypeScript constant"]
    RunCodeTs["deno/src/runCode.ts<br/>Uses prepareEnvCode"]
    
    PrepEnvPy -->|"read by"| BuildScript
    BuildScript -->|"generates"| PrepEnvTs
    PrepEnvTs -->|"imported by"| RunCodeTs
    
    style BuildScript fill:#f0f0f0
```

The `build.py` script [build/build.py:1-50]() reads `prepare_env.py` and embeds it as a string literal in `prepareEnvCode.ts`. This allows the Deno runtime to have self-contained dependency installation code without external file dependencies.

At runtime, `RunCode.run()` executes this embedded Python code via Pyodide [mcp_run_python/deno/src/runCode.ts:100-120]() to install packages using micropip.

**Sources:** [build/build.py:1-50](), [mcp_run_python/deno/src/runCode.ts:100-120]()

## Security Architecture

The two-phase execution model provides security isolation:

1. **Phase 1 (Write Phase)**: Deno has `--allow-write=./node_modules` [mcp_run_python/main.py:170]()
   - Only used for dependency installation
   - Process terminates after installation
   
2. **Phase 2 (Read-Only Phase)**: Deno has `--allow-read=./node_modules` [mcp_run_python/main.py:192]()
   - User code cannot modify installed packages
   - Optional `--allow-net` flag [mcp_run_python/main.py:189-190]()

3. **WebAssembly Isolation**: Pyodide runs in WASM environment
   - No direct filesystem access
   - No direct system call access
   - Network access controlled by Deno

**Note**: See [Security Model and Known Limitations](#7.1) for critical security vulnerabilities that led to project retirement.

**Sources:** [mcp_run_python/main.py:165-206](), [README.md:19-35]()

## Entry Points and Usage Patterns

The system provides multiple entry points for different use cases:

| Entry Point | File | Function | Use Case |
|-------------|------|----------|----------|
| CLI | `_cli.py` | `cli_logic()` | Command-line usage, AI agent integration |
| Python API | `code_sandbox.py` | `code_sandbox()` | Embedded Python applications |
| Direct MCP | `main.py` | `prepare_deno_env()`, `async_prepare_deno_env()` | Custom MCP client integration |
| Deno Direct | `main.ts` | `main()` | Direct Deno execution (development) |

**Sources:** [mcp_run_python/_cli.py:1-80](), [mcp_run_python/code_sandbox.py:1-100](), [mcp_run_python/main.py:1-214]()

---

For detailed information about specific architectural layers and components, see:
- [System Overview](#5.1) - High-level component relationships
- [Python Orchestration Layer](#5.2) - Environment preparation and subprocess management
- [Deno/TypeScript Runtime](#5.3) - MCP server and Pyodide integration
- [Communication Transports](#5.4) - stdio, HTTP stateful/stateless details
- [MCP Protocol Integration](#5.5) - Tool schema and protocol implementation

---

