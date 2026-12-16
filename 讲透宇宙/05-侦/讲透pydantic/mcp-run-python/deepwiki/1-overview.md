<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 1 Overview · fetched 2026-11-25 -->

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

