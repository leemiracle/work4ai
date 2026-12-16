<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 9 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)
- [mcp_run_python/code_sandbox.py](mcp_run_python/code_sandbox.py)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



This section provides complete reference documentation for all public APIs exposed by `mcp-run-python`. The codebase offers multiple integration layers to accommodate different use cases, from high-level Python context managers to low-level MCP protocol tools. For architectural context on how these APIs fit into the overall system design, see [Architecture](#5).

**Coverage Scope:**
- **Python APIs** ([9.1](#9.1)): Functions and context managers for embedding Python code execution in applications
- **CLI Interface** ([9.2](#9.2)): Command-line arguments and server modes for standalone deployment
- **MCP Protocol** ([9.3](#9.3)): Tool schemas and data formats for MCP client integration

## API Layers and Entry Points

The system exposes three distinct API layers, each serving different integration patterns:

```mermaid
graph TB
    subgraph "High-Level Python API"
        CodeSandboxFn["code_sandbox()<br/>AsyncContextManager"]
        CodeSandboxCls["CodeSandbox<br/>.eval() method"]
        
        CodeSandboxFn -->|yields| CodeSandboxCls
    end
    
    subgraph "Mid-Level Python API"
        RunMcpServer["run_mcp_server()<br/>Blocking function"]
        PrepDeno["prepare_deno_env()<br/>ContextManager"]
        AsyncPrepDeno["async_prepare_deno_env()<br/>AsyncContextManager"]
        DenoEnvCls["DenoEnv<br/>dataclass"]
        
        PrepDeno -->|yields| DenoEnvCls
        AsyncPrepDeno -->|yields| DenoEnvCls
        RunMcpServer -->|uses| PrepDeno
    end
    
    subgraph "Low-Level CLI API"
        CliLogic["cli_logic()<br/>Function"]
        Cli["cli()<br/>Entry point"]
        
        Cli -->|calls| CliLogic
        CliLogic -->|calls| RunMcpServer
    end
    
    subgraph "MCP Protocol Layer"
        RunPythonCodeTool["run_python_code<br/>Tool"]
        InputSchema["Input Schema<br/>python_code, global_variables"]
        OutputSchema["Output Schema<br/>RunSuccess | RunError"]
        
        RunPythonCodeTool -->|validates| InputSchema
        RunPythonCodeTool -->|produces| OutputSchema
    end
    
    CodeSandboxCls -.calls.-> RunPythonCodeTool
    DenoEnvCls -.spawns server with.-> RunPythonCodeTool
```

**Sources:** [mcp_run_python/code_sandbox.py:1-91](), [mcp_run_python/main.py:1-214](), [mcp_run_python/_cli.py:1-73]()

## Type System Overview

The API uses TypedDict structures and type aliases for cross-language data serialization:

```mermaid
graph LR
    subgraph "Python Input Types"
        CodeStr["str<br/>Python code"]
        GlobalsDict["dict[str, Any]<br/>Global variables"]
        DepsList["list[str]<br/>Package names"]
    end
    
    subgraph "Python Output Types"
        RunSuccess["RunSuccess<br/>TypedDict"]
        RunError["RunError<br/>TypedDict"]
        JsonData["JsonData<br/>TypeAlias"]
        
        RunSuccess -->|contains| JsonData
        RunError -->|excludes| JsonData
    end
    
    subgraph "Configuration Types"
        DenoEnv["DenoEnv<br/>dataclass"]
        Mode["Mode<br/>Literal type"]
        LoggingLevel["LoggingLevel<br/>Literal type"]
        LogHandler["LogHandler<br/>Callable type"]
        
        DenoEnv -->|uses| Mode
        LogHandler -->|receives| LoggingLevel
    end
    
    subgraph "Result Fields"
        StatusField["status: Literal"]
        OutputField["output: list[str]"]
        ReturnField["return_value: JsonData"]
        ErrorField["error: str"]
        
        RunSuccess -->|has| StatusField
        RunSuccess -->|has| OutputField
        RunSuccess -->|has| ReturnField
        RunError -->|has| StatusField
        RunError -->|has| OutputField
        RunError -->|has| ErrorField
    end
    
    CodeStr -->|input to| RunSuccess
    CodeStr -->|input to| RunError
    GlobalsDict -->|input to| RunSuccess
    GlobalsDict -->|input to| RunError
```

**Sources:** [mcp_run_python/code_sandbox.py:12-25](), [mcp_run_python/main.py:17-19]()

## Core API Functions

| Function | Module | Return Type | Primary Use Case |
|----------|--------|-------------|------------------|
| `code_sandbox()` | `code_sandbox` | `AsyncIterator[CodeSandbox]` | High-level async context manager for embedded code execution |
| `async_prepare_deno_env()` | `main` | `AsyncIterator[DenoEnv]` | Async environment preparation without running server |
| `prepare_deno_env()` | `main` | `Iterator[DenoEnv]` | Sync environment preparation for subprocess spawning |
| `run_mcp_server()` | `main` | `int` | Blocking server execution with automatic cleanup |
| `cli_logic()` | `_cli` | `int` | Command-line interface implementation |

**Sources:** [mcp_run_python/main.py:14](), [mcp_run_python/code_sandbox.py:53-91](), [mcp_run_python/_cli.py:16-61]()

## Core API Classes

| Class | Module | Type | Key Methods/Attributes |
|-------|--------|------|----------------------|
| `CodeSandbox` | `code_sandbox` | `dataclass` | `.eval(code, globals)` |
| `DenoEnv` | `main` | `dataclass` | `.cwd: Path`, `.args: list[str]` |

**Sources:** [mcp_run_python/code_sandbox.py:27-51](), [mcp_run_python/main.py:70-74]()

## Type Definitions

### Result Types

```python
# Success result from code execution
class RunSuccess(TypedDict):
    status: Literal['success']
    output: list[str]              # Captured stdout/stderr lines
    return_value: JsonData         # Serialized return value
```

```python
# Error result from code execution or installation
class RunError(TypedDict):
    status: Literal['install-error', 'run-error']
    output: list[str]              # Captured stdout/stderr lines
    error: str                     # Error message
```

**Sources:** [mcp_run_python/code_sandbox.py:15-25]()

### Configuration Types

```python
# Literal type for server modes
Mode = Literal['stdio', 'streamable_http', 'streamable_http_stateless', 'example']

# Literal type for log levels
LoggingLevel = Literal['debug', 'info', 'notice', 'warning', 'error', 'critical', 'alert', 'emergency']

# Callback for log handling
LogHandler = Callable[[LoggingLevel, str], None]

# JSON-serializable data type
JsonData: TypeAlias = 'str | bool | int | float | None | list[JsonData] | dict[str, JsonData]'
```

**Sources:** [mcp_run_python/main.py:17-19](), [mcp_run_python/code_sandbox.py:12]()

## Function Call Hierarchy

This diagram shows the typical call flow from user code to the Deno MCP server:

```mermaid
graph TB
    subgraph "User Code Layer"
        UserApp["User Application Code"]
        UserCLI["Command Line Invocation"]
    end
    
    subgraph "Python Public API"
        CodeSandboxFn["code_sandbox()<br/>line 54-90"]
        RunMcpServerFn["run_mcp_server()<br/>line 22-68"]
        CliLogicFn["cli_logic()<br/>line 16-61"]
    end
    
    subgraph "Python Internal API"
        AsyncPrepDenoEnvFn["async_prepare_deno_env()<br/>line 139-163"]
        PrepDenoEnvFn["prepare_deno_env()<br/>line 76-137"]
        DenoInstallArgsFn["_deno_install_args()<br/>line 165-177"]
        DenoRunArgsFn["_deno_run_args()<br/>line 180-205"]
    end
    
    subgraph "Subprocess Execution"
        DenoInstall["deno run ... noop --deps=..."]
        DenoServer["deno run ... {mode}"]
    end
    
    subgraph "MCP Session"
        StdioClient["stdio_client()<br/>MCP SDK"]
        ClientSession["ClientSession<br/>MCP SDK"]
        CallTool["call_tool('run_python_code', args)"]
    end
    
    UserApp -->|calls| CodeSandboxFn
    UserCLI -->|invokes| CliLogicFn
    
    CodeSandboxFn -->|calls| AsyncPrepDenoEnvFn
    CliLogicFn -->|calls| RunMcpServerFn
    RunMcpServerFn -->|calls| PrepDenoEnvFn
    
    AsyncPrepDenoEnvFn -->|wraps| PrepDenoEnvFn
    PrepDenoEnvFn -->|calls| DenoInstallArgsFn
    PrepDenoEnvFn -->|calls| DenoRunArgsFn
    PrepDenoEnvFn -->|spawns| DenoInstall
    PrepDenoEnvFn -->|returns args for| DenoServer
    
    CodeSandboxFn -->|uses| StdioClient
    StdioClient -->|spawns| DenoServer
    StdioClient -->|creates| ClientSession
    ClientSession -->|exposes| CallTool
```

**Sources:** [mcp_run_python/code_sandbox.py:54-90](), [mcp_run_python/main.py:22-214](), [mcp_run_python/_cli.py:16-61]()

## Parameter Reference Matrix

This table shows all parameters accepted by the main API functions:

| Parameter | `code_sandbox` | `async_prepare_deno_env` | `prepare_deno_env` | `run_mcp_server` | Type | Default |
|-----------|---------------|-------------------------|-------------------|-----------------|------|---------|
| `mode` | ❌ | ✅ | ✅ | ✅ | `Mode` | - |
| `dependencies` | ✅ | ✅ | ✅ | ✅ | `list[str] \| None` | `None` |
| `log_handler` | ✅ | ❌ | ❌ | ❌ | `LogHandler \| None` | `None` |
| `deps_log_handler` | ❌ | ✅ | ✅ | ✅ | `LogHandler \| None` | `None` |
| `allow_networking` | ✅ | ✅ | ✅ | ✅ | `bool` | `True` |
| `http_port` | ❌ | ✅ | ✅ | ✅ | `int \| None` | `None` |
| `return_mode` | ❌ | ✅ | ✅ | ✅ | `Literal['json', 'xml']` | `'xml'` |
| `verbose` | ❌ | ❌ | ❌ | ✅ | `bool` | `False` |

**Note:** `code_sandbox` hardcodes `mode='stdio'` and `return_mode='json'` internally.

**Sources:** [mcp_run_python/code_sandbox.py:54-90](), [mcp_run_python/main.py:22-163]()

## Module Exports

Each module explicitly declares its public API via `__all__`:

```python
# mcp_run_python/main.py
__all__ = 'run_mcp_server', 'DenoEnv', 'prepare_deno_env', 'async_prepare_deno_env'
```

The `code_sandbox` module exports all defined symbols by default (no `__all__` declaration). The CLI module (`_cli.py`) is internal and not intended for import (note the underscore prefix).

**Sources:** [mcp_run_python/main.py:14]()

## Return Value Semantics

### `RunSuccess` Structure

When code execution succeeds, the result contains:

```python
{
    "status": "success",
    "output": ["line 1 from print()", "line 2 from stderr"],
    "return_value": <serialized_python_value>
}
```

The `return_value` field contains the result of evaluating the last expression or explicit `return` statement, serialized to JSON-compatible types. Non-serializable objects are converted to string representations.

### `RunError` Structure

When code execution or dependency installation fails:

```python
{
    "status": "install-error" | "run-error",
    "output": ["dependency installation logs" | "execution output"],
    "error": "Traceback or error message"
}
```

**Sources:** [mcp_run_python/code_sandbox.py:15-25]()

## Environment Lifecycle

The following diagram shows how environment preparation and cleanup work:

```mermaid
graph TB
    subgraph "Context Entry"
        CreateTemp["tempfile.mkdtemp()<br/>Create temporary directory"]
        CopyDeno["shutil.copytree(src, cwd)<br/>Copy deno/ to temp dir"]
        InstallDeps["subprocess.Popen(deno run ... noop)<br/>Install dependencies"]
        YieldEnv["yield DenoEnv(cwd, args)"]
        
        CreateTemp --> CopyDeno
        CopyDeno --> InstallDeps
        InstallDeps --> YieldEnv
    end
    
    subgraph "User Code Execution"
        UserCode["User code runs within context"]
        SpawnServer["User spawns server using DenoEnv.args"]
        
        YieldEnv --> UserCode
        UserCode --> SpawnServer
    end
    
    subgraph "Context Exit"
        Cleanup["finally: shutil.rmtree(cwd)<br/>Remove temporary directory"]
        
        SpawnServer --> Cleanup
    end
```

**Sources:** [mcp_run_python/main.py:104-136]()

## Detailed Sub-Pages

For detailed documentation on specific API layers:

- **[Python API](#9.1)**: Complete reference for `code_sandbox`, environment preparation functions, and data classes
- **[CLI Reference](#9.2)**: Command-line arguments, server modes, and usage examples
- **[MCP Tools Reference](#9.3)**: MCP protocol tool schema, input validation, and output formats

---

