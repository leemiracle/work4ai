<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 8 Configuration and Deployment · fetched 2026-11-16 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifest.json](manifest.json)
- [pyproject.toml](pyproject.toml)
- [src/windows_mcp/config.py](src/windows_mcp/config.py)

</details>



This page provides a comprehensive guide to configuring and deploying Windows-MCP as an MCP server. It covers package structure, installation methods, operating modes, transport options, client integration, and environment configuration. For detailed information about specific deployment aspects, see the subsections: [Package Configuration](#8.1), [Server Manifest](#8.2), [Environment Variables](#8.3), [Transport Options](#8.4), [Local Mode Operation](#8.5), and [Remote Mode Operation](#8.6).

## Package Structure Overview

Windows-MCP is distributed as a Python package with two primary configuration files that define its structure and behavior:

| File | Purpose | Key Contents |
|------|---------|--------------|
| `pyproject.toml` | Python package metadata and build configuration | Dependencies, entry points, metadata, ruff linting |
| `manifest.json` | MCP server manifest and user-facing configuration | Tool definitions, user config schema, server entry point |

### Package Entry Point

The server is invoked through the entry point defined in [pyproject.toml:53-54]():

```toml
[project.scripts]
windows-mcp = "windows_mcp.__main__:main"
```

This maps the `windows-mcp` command to the `main()` function in `src/windows_mcp/__main__.py`, which initializes the FastMCP server instance.

**Sources:** [pyproject.toml:1-77](), [manifest.json:1-108]()

---

## Installation Methods and Package Distribution

```mermaid
graph TD
    subgraph "Package Definition"
        PyProject["pyproject.toml<br/>name: windows-mcp<br/>version: 0.7.4<br/>entry_point: windows_mcp.__main__:main"]
        Manifest["manifest.json<br/>manifest_version: 0.4<br/>server.type: uv<br/>server.entry_point"]
    end
    
    subgraph "Distribution Channels"
        PyPI["PyPI Package<br/>pypi.org/project/windows-mcp"]
        GitHub["GitHub Repository<br/>github.com/CursorTouch/Windows-MCP"]
    end
    
    subgraph "Installation Commands"
        UVX["uvx windows-mcp<br/>(PyPI install)"]
        UVRun["uv run windows-mcp<br/>(source install)"]
    end
    
    subgraph "Runtime Process"
        Main["windows_mcp.__main__:main<br/>Initializes FastMCP server"]
        Config["config.py<br/>is_debug() check"]
    end
    
    PyProject --> PyPI
    PyProject --> GitHub
    Manifest -.defines.-> Main
    
    PyPI --> UVX
    GitHub --> UVRun
    
    UVX --> Main
    UVRun --> Main
    Main --> Config
```

### PyPI Installation

The recommended installation method uses `uvx` to run the latest version from PyPI:

```bash
uvx windows-mcp
```

This command downloads the package and executes the `windows-mcp` entry point defined in [pyproject.toml:54]().

### Source Installation

For development or customization, install from source using `uv`:

```bash
git clone https://github.com/CursorTouch/Windows-MCP.git
cd Windows-MCP
uv run windows-mcp
```

The `manifest.json` specifies the server entry point as `src/windows_mcp/__main__.py` [manifest.json:21]().

**Sources:** [pyproject.toml:1-77](), [manifest.json:19-38]()

---

## Operating Modes Architecture

Windows-MCP is primarily designed for local execution but supports configuration via environment variables for various behaviors.

### Mode Comparison

| Aspect | Local Mode | Debug Mode |
|--------|-----------|-------------|
| **Execution Location** | User's Windows machine | User's Windows machine |
| **Trigger** | Default state | `WINDOWS_MCP_DEBUG=true` |
| **Logging** | Standard tool output | Verbose troubleshooting logs |
| **Performance Tracking** | Standard | `WINDOWS_MCP_PROFILE_SNAPSHOT=true` |

The `is_debug()` helper in [src/windows_mcp/config.py:4-6]() checks the `WINDOWS_MCP_DEBUG` environment variable to toggle verbose logging.

**Sources:** [src/windows_mcp/config.py:1-12](), [manifest.json:39-68]()

---

## Client Configuration Patterns

All MCP clients follow a similar configuration structure. The server executable and arguments vary based on installation method.

### Common Configuration Structure

```mermaid
graph LR
    subgraph "Client Config (e.g. Claude Desktop)"
        ConfigKey["mcpServers.windows-mcp"]
        Command["command: uv"]
        Args["args: [--directory, path, run, windows-mcp]"]
        Env["env: ANONYMIZED_TELEMETRY,<br/>WINDOWS_MCP_DEBUG,<br/>WINDOWS_MCP_SCREENSHOT_BACKEND"]
    end
    
    subgraph "Execution Flow"
        ClientProcess["MCP Client Process"]
        ServerProcess["windows-mcp subprocess<br/>__main__.py"]
        StdioTransport["stdio transport<br/>(JSON-RPC)"]
    end
    
    ConfigKey --> Command
    ConfigKey --> Args
    ConfigKey --> Env
    
    Command --> ClientProcess
    Args --> ClientProcess
    Env --> ClientProcess
    
    ClientProcess -->|"spawn"| ServerProcess
    ServerProcess <-->|"stdin/stdout"| StdioTransport
```

### Configuration Examples

The `manifest.json` provides a template for `mcp_config` using `uv` [manifest.json:22-37]().

**Claude Desktop Configuration Example:**
```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uv",
      "args": ["--directory", "C:\\path\\to\\server", "run", "windows-mcp"],
      "env": {
        "WINDOWS_MCP_DEBUG": "false",
        "ANONYMIZED_TELEMETRY": "true"
      }
    }
  }
}
```

**Sources:** [manifest.json:22-37](), [pyproject.toml:53-54]()

---

## Transport Configuration

Windows-MCP supports multiple transport mechanisms via the underlying `FastMCP` framework.

### Transport Options

| Transport | Description | Typical Use Case |
|-----------|-------------|------------------|
| **stdio** | JSON-RPC over standard input/output | Default for local desktop clients (Claude, etc.) |
| **sse** | Server-Sent Events over HTTP | Network-based access or remote web clients |
| **streamable-http** | HTTP streaming | High-performance network deployments |

The `manifest.json` defaults to a `uv` command which typically uses `stdio` for communication with the host client [manifest.json:23-29]().

**Sources:** [manifest.json:19-38](), [pyproject.toml:25]()

---

## Environment Variables Reference

Environment variables configure runtime behavior, telemetry, and performance optimizations.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `WINDOWS_MCP_DEBUG` | boolean | `false` | Enables verbose logging [src/windows_mcp/config.py:6](). |
| `ANONYMIZED_TELEMETRY` | boolean | `true` | Toggles basic usage data collection [manifest.json:40-46](). |
| `WINDOWS_MCP_PROFILE_SNAPSHOT` | boolean | `false` | Enables performance logging for snapshots [manifest.json:47-53](). |
| `WINDOWS_MCP_SCREENSHOT_BACKEND` | string | `auto` | Selects engine: `auto`, `dxgi`, `mss`, or `pillow` [manifest.json:54-60](). |

The `config.py` module provides utility functions `is_debug()` and `enable_debug()` to manage the debug state programmatically [src/windows_mcp/config.py:4-12]().

**Sources:** [src/windows_mcp/config.py:1-12](), [manifest.json:30-36](), [manifest.json:39-68]()

---

## Platform and Runtime Requirements

### Supported Platforms

Windows-MCP requires a Windows environment as specified in the package classifiers [pyproject.toml:15-16]():
- **Windows 10**
- **Windows 11**

### Runtime Dependencies

Key dependencies defined in [pyproject.toml:21-39]():
- **Python:** `3.13+`
- **Automation:** `pywin32`, `comtypes`
- **Graphics:** `dxcam`, `pillow`
- **System:** `psutil`, `click`
- **MCP:** `fastmcp`

**Sources:** [pyproject.toml:11-39]()

---

## Manifest User Configuration Schema

The `manifest.json` defines a `user_config` section [manifest.json:39-68]() that allows clients to present configuration options to users. These values are injected as environment variables [manifest.json:30-36]().

### Configurable Parameters
- **Anonymized Telemetry:** `boolean` toggle for PostHog analytics.
- **Profile Snapshot Performance:** `boolean` toggle for detailed latency logging.
- **Screenshot Backend:** `string` choice between `auto` or specific engines like `pillow`.
- **Debug Mode:** `boolean` toggle for troubleshooting.

**Sources:** [manifest.json:30-68]()

---

