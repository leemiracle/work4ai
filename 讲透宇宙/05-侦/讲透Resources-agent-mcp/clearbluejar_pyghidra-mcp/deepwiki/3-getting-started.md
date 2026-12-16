<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 3 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the prerequisites, installation steps, and first-run workflow needed to get a working `pyghidra-mcp` server. It is scoped to getting the server running locally with a binary. For detailed configuration flags, see [Configuration Reference](#7). For transport-specific client code patterns, see [Client Integration Patterns](#3.3). For the companion CLI client, see [CLI Client](#3.4).

---

## Prerequisites

Before installing `pyghidra-mcp`, confirm the following are available in your environment:

| Requirement | Details |
|---|---|
| **Python** | 3.10, 3.11, 3.12, or 3.13 |
| **Ghidra** | Any supported release; must be installed on disk |
| **`GHIDRA_INSTALL_DIR`** | Environment variable pointing to the Ghidra installation root |
| **`uv`** (recommended) | For `uvx`-based zero-install execution |

The `GHIDRA_INSTALL_DIR` variable is required by `pyghidra` (the JVM bridge) to locate Ghidra at startup.

```bash
# Linux / macOS
export GHIDRA_INSTALL_DIR="/path/to/ghidra_12.0_PUBLIC"

# Windows PowerShell
[System.Environment]::SetEnvironmentVariable('GHIDRA_INSTALL_DIR','C:\ghidra_12.0_PUBLIC')
```

Sources: [README.md:288-295](), [pyproject.toml:6-14]()

---

## Installation

Two primary installation paths are supported.

### Option A: `uvx` (zero-install, recommended)

`uvx` runs the package directly from PyPI without permanently installing it into an environment. This is the simplest path for first use.

```bash
uvx pyghidra-mcp
```

### Option B: `pip`

Install into an active virtual environment:

```bash
pip install pyghidra-mcp
```

### Dependencies

The package pulls in the following core dependencies (declared in [pyproject.toml:7-14]()):

| Package | Role |
|---|---|
| `pyghidra` | Bridges the Ghidra JVM to Python via `jpype` |
| `mcp[cli]` | FastMCP server and transport infrastructure |
| `chromadb` | Vector store for semantic code search |
| `ghidrecomp` | Ghidra decompilation utilities |
| `click` / `click-option-group` | CLI argument parsing |

Sources: [pyproject.toml:1-14](), [README.md:387-388]()

---

## First Run

The entry point registered by `pyproject.toml` is `pyghidra_mcp.server:main`, exposed as the `pyghidra-mcp` command [pyproject.toml:78-79]().

The minimal invocation starts the server in `stdio` mode with no binary pre-loaded:

```bash
uvx pyghidra-mcp
```

To pre-load and analyze a binary at startup, pass a path as a positional argument:

```bash
uvx pyghidra-mcp /bin/ls
```

To use the HTTP transport instead of `stdio` (required for the CLI client and browser-based agents):

```bash
uvx pyghidra-mcp --transport streamable-http /bin/ls
```

> **Note:** In `stdio` mode the process appears to hang with no output — this is expected. The server is reading MCP messages from stdin and writing responses to stdout.

Sources: [README.md:146-158](), [README.md:481-515]()

---

## What Happens at Startup

The following diagram maps the startup sequence to the code components that execute it.

**Diagram: Startup sequence and code components**

```mermaid
sequenceDiagram
    participant CLI as "pyghidra-mcp (CLI)"
    participant server as "server.py:main()"
    participant ctx as "context.py:PyGhidraContext"
    participant pyghidra as "pyghidra (JVM bridge)"
    participant ghidra as "Ghidra Headless"
    participant chroma as "chromadb (vector store)"

    CLI->>server: "parse argv (click)"
    server->>ctx: "construct PyGhidraContext"
    ctx->>pyghidra: "start JVM via pyghidra.start()"
    pyghidra->>ghidra: "launch headless Ghidra"
    ghidra-->>ctx: "JVM ready"
    ctx->>ghidra: "open / create Ghidra project"
    ctx->>ghidra: "import + analyze input_paths (threaded)"
    ctx->>chroma: "populate ChromaDB collection"
    ctx-->>server: "context ready"
    server->>server: "FastMCP.run(transport)"
```

Sources: [README.md:41-88](), [README.md:391-438]()

---

## Transport Selection

`pyghidra-mcp` supports three MCP transports. The choice affects how clients connect. For full details, see [Transport Layer](#2.3).

| Transport flag | Default endpoint | Use case |
|---|---|---|
| `stdio` (default) | stdin / stdout | Local agents, Claude Desktop, CI pipelines |
| `streamable-http` | `127.0.0.1:8000/mcp` | Shared HTTP service, CLI client, MCPO |
| `sse` (legacy) | `127.0.0.1:8000/sse` | Backwards compatibility only |

```bash
# stdio (default)
pyghidra-mcp /bin/ls

# Streamable HTTP
pyghidra-mcp -t streamable-http /bin/ls

# SSE (legacy)
pyghidra-mcp -t sse /bin/ls
```

Sources: [README.md:391-438](), [README.md:481-544]()

---

## Project Directory Structure

Every invocation creates or opens a **Ghidra project** on disk. By default, projects land in `./pyghidra_mcp_projects/`. `pyghidra-mcp` adds its own artifact subdirectory alongside the standard Ghidra `.gpr` / `.rep` files.

**Diagram: Project directory layout**

```mermaid
graph TD
    root["pyghidra_mcp_projects/"]
    gpr["my_project.gpr (Ghidra project file)"]
    rep["my_project.rep/ (Ghidra data store)"]
    artifacts["my_project-pyghidra-mcp/"]
    chroma["chromadb/ (vector embeddings)"]
    gzfs["gzfs/ (compressed function stores)"]

    root --> gpr
    root --> rep
    root --> artifacts
    artifacts --> chroma
    artifacts --> gzfs
```

Override the location and name with `--project-path` and `--project-name`:

```bash
pyghidra-mcp --project-path ~/analysis/my_study --project-name malware_analysis /bin/ls
```

To open an **existing** Ghidra project, pass the `.gpr` file directly:

```bash
pyghidra-mcp --project-path ~/existing/my_research.gpr
```

Sources: [README.md:200-267](), [README.md:403-412]()

---

## Docker

A pre-built container image is published to `ghcr.io/clearbluejar/pyghidra-mcp`. The container defaults to SSE transport; pass `-t stdio` and `-i` to use stdio mode.

```bash
# SSE (default in container, expose port)
docker run -p 8000:8000 ghcr.io/clearbluejar/pyghidra-mcp

# stdio mode
docker run -i --rm ghcr.io/clearbluejar/pyghidra-mcp -t stdio

# Mount a local binary directory
docker run -i --rm \
  -v "$(pwd)/binaries:/binaries" \
  ghcr.io/clearbluejar/pyghidra-mcp /binaries/*
```

Sources: [README.md:154-158](), [README.md:440-454](), [README.md:494-501]()

---

## Claude Desktop Integration

To connect Claude Desktop as an MCP client, add the following block to `claude_desktop_config.json`:

```json
{
    "mcpServers": {
        "pyghidra-mcp": {
            "command": "uvx",
            "args": [
                "--from",
                "git+https://github.com/clearbluejar/pyghidra-mcp",
                "pyghidra-mcp",
                "--project-path",
                "/tmp/pyghidra",
                "/bin/ls"
            ],
            "env": {
                "GHIDRA_INSTALL_DIR": "/path/to/ghidra/ghidra_12.0_PUBLIC"
            }
        }
    }
}
```

Sources: [README.md:551-574]()

---

## Quick Reference: Common Startup Patterns

**Diagram: CLI flags mapped to server.py entry point**

```mermaid
graph LR
    subgraph "CLI Flags (click)"
        f1["--transport stdio|streamable-http|sse"]
        f2["--project-path PATH"]
        f3["--project-name TEXT"]
        f4["--port INTEGER (default 8000)"]
        f5["--threaded / --no-threaded"]
        f6["--wait-for-analysis"]
        f7["INPUT_PATHS (positional)"]
    end

    subgraph "server.py:main()"
        main["main()"]
    end

    subgraph "context.py:PyGhidraContext"
        ctx["PyGhidraContext.__init__()"]
    end

    f1 --> main
    f2 --> main
    f3 --> main
    f4 --> main
    f5 --> main
    f6 --> main
    f7 --> main

    main --> ctx
```

| Goal | Command |
|---|---|
| Quickest start | `uvx pyghidra-mcp` |
| Analyze a binary (stdio) | `uvx pyghidra-mcp /bin/ls` |
| HTTP server mode | `uvx pyghidra-mcp -t streamable-http /bin/ls` |
| Custom project location | `uvx pyghidra-mcp --project-path ~/projects/rev --project-name my_rev /bin/ls` |
| Open existing project | `uvx pyghidra-mcp --project-path ~/projects/my_rev.gpr` |
| Block until analysis done | `uvx pyghidra-mcp --wait-for-analysis /bin/ls` |
| Multiple binaries | `uvx pyghidra-mcp /bin/ls /bin/cat /usr/bin/file` |

Sources: [README.md:391-438](), [pyproject.toml:78-79]()

---

## Next Steps

- [Installation](#3.1) — Detailed dependency setup, devcontainer, and `GHIDRA_INSTALL_DIR` configuration.
- [Basic Usage](#3.2) — Project management commands (`--list-project-binaries`, `--delete-project-binary`), switching transports, and multi-binary workflows.
- [Client Integration Patterns](#3.3) — Show how to write MCP clients that connect to pyghidra-mcp using stdio_client, streamablehttp_client, and sse_client.
- [CLI Client](#3.4) — The `pyghidra-mcp-cli` companion package for interactive HTTP-based access without per-command Ghidra startup overhead.
- [API Reference](#4) — All 13 MCP tools and their parameters.

---

