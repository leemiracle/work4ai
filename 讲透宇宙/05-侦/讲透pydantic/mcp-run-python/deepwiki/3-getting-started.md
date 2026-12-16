<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 3 Getting Started · fetched 2026-11-25 -->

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

