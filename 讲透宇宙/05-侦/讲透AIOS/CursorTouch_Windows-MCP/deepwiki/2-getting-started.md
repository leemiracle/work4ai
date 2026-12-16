<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides step-by-step instructions for installing and configuring Windows-MCP on your system. It covers prerequisites, installation methods (PyPI and source), configuration for multiple LLM clients, and initial verification steps.

For architectural details about how Windows-MCP components interact, see [System Architecture](#3). For information about individual MCP tools and their usage, see [MCP Tools Reference](#4).

---

## Prerequisites

Before installing Windows-MCP, ensure your system meets the following requirements:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Operating System** | Windows 7, 8, 8.1, 10, or 11 | All versions supported [README.md:34-40]() |
| **Python Version** | 3.13 or higher | Required for core dependencies [pyproject.toml:11]() |
| **Package Manager** | UV (Astral) | Recommended for installation [README.md:77]() |
| **System Language** | English (preferred) | Required for `App-Tool` functionality [README.md:78]() |
| **Permissions** | Standard user access | Administrative privileges not required |

**Installing UV Package Manager**

Windows-MCP uses UV for dependency management and execution. Install UV using one of these methods:

```bash
# Using pip
pip install uv

# Using official installer (PowerShell)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Sources:** [README.md:74-79](), [pyproject.toml:11-20]()

---

## Installation Methods

Windows-MCP offers two installation paths: PyPI installation for end users and source installation for development or customization.

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Options"
        PyPI["PyPI Package<br/>windows-mcp 0.7.4"]
        Source["GitHub Source<br/>git clone"]
    end
    
    subgraph "Execution Methods"
        UVX["uvx windows-mcp<br/>(Direct Execution)"]
        UV["uv --directory path run windows-mcp<br/>(Local Project)"]
    end
    
    subgraph "Python Environment"
        PyProject["pyproject.toml<br/>Project Metadata"]
        MainModule["windows_mcp.__main__:main<br/>Entry Point"]
    end
    
    subgraph "Runtime"
        FastMCP["FastMCP Server<br/>MCP Protocol Handler"]
        Tools["MCP Tools Reference<br/>Registered via register_all"]
    end
    
    PyPI --> UVX
    Source --> UV
    
    UVX --> PyProject
    UV --> PyProject
    
    PyProject --> MainModule
    MainModule --> FastMCP
    FastMCP --> Tools
```

**Sources:** [README.md:91-132](), [pyproject.toml:1-58]()

### Method 1: PyPI Installation (Recommended)

This method installs Windows-MCP directly from the Python Package Index.

**Advantages:**
- No repository cloning required.
- Automatic dependency resolution for packages like `comtypes`, `dxcam`, and `fastmcp` [pyproject.toml:21-39]().
- Always uses the latest stable release.

**Command:** `uvx windows-mcp`

This command executes the `windows-mcp` script defined in [pyproject.toml:54]().

**Sources:** [README.md:91-107](), [pyproject.toml:53-54]()

### Method 2: Source Installation

This method clones the repository and runs Windows-MCP from the local source tree.

**Steps:**

```bash
# Clone the repository
git clone https://github.com/CursorTouch/Windows-MCP.git

# Navigate to project directory
cd Windows-MCP

# Run from source
uv --directory . run windows-mcp
```

The `uv --directory` flag specifies the project root, and `run windows-mcp` executes the entry point defined in [pyproject.toml:54]().

**Sources:** [README.md:109-132]()

---

## LLM Client Configuration

Windows-MCP communicates with LLM clients via the Model Context Protocol (MCP). For details, see [Client Configuration](#2.2).

### Configuration Structure

```mermaid
graph LR
    subgraph "MCP Client Config File"
        Root["JSON/TOML Root"]
        Servers["mcpServers Object"]
        ServerKey["'windows-mcp' Key"]
    end
    
    subgraph "Server Configuration"
        Command["command: 'uvx' or 'uv'"]
        Args["args: ['windows-mcp'] or<br/>['--directory', 'path', 'run', 'windows-mcp']"]
        Env["env: {ANONYMIZED_TELEMETRY: 'false'}<br/>(Optional)"]
    end
    
    Root --> Servers
    Servers --> ServerKey
    ServerKey --> Command
    ServerKey --> Args
    ServerKey --> Env
```

**Sources:** [README.md:95-132]()

### Claude Desktop Configuration

**Configuration File:** `%APPDATA%\Claude\claude_desktop_config.json` [README.md:144]()

**Option A: PyPI Installation**
```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": [
        "windows-mcp"
      ]
    }
  }
}
```

**Claude Desktop MSIX (Windows Store):**
The Microsoft Store version virtualizes `%APPDATA%`. You must use full absolute paths to `uvx.exe` or `uv.exe` as they do not inherit the system `PATH` [README.md:141-150]().

**Sources:** [README.md:95-107](), [README.md:141-194]()

---

## Server Startup Sequence

Understanding the server initialization process helps with troubleshooting.

```mermaid
graph TD
    Entry["windows-mcp Command<br/>(pyproject.toml:54)"]
    Main["windows_mcp.__main__:main()<br/>Entry Point Function"]
    FastMCPInit["FastMCP Server Initialization<br/>(fastmcp dependency)"]
    ToolReg["Tool Registration<br/>via register_all"]
    ServicesInit["Service Initialization<br/>Desktop, Tree, WatchDog"]
    Analytics["PostHog Analytics<br/>(posthog dependency)"]
    StdioLoop["STDIO Communication Loop<br/>Awaiting Client Requests"]
    
    Entry --> Main
    Main --> FastMCPInit
    FastMCPInit --> ToolReg
    ToolReg --> ServicesInit
    ServicesInit --> Analytics
    Analytics --> StdioLoop
```

**Sources:** [pyproject.toml:21-39](), [pyproject.toml:53-54]()

---

## Environment Configuration

Windows-MCP supports environment variables for runtime configuration, including telemetry control.

### Telemetry Settings

Windows-MCP includes optional usage analytics via PostHog [pyproject.toml:30]().

**Disabling Telemetry:**
Add the `env` section to your client configuration:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": ["windows-mcp"],
      "env": {
        "ANONYMIZED_TELEMETRY": "false"
      }
    }
  }
}
```

**Sources:** [README.md:31](), [pyproject.toml:30]()

---

## Verification and First Steps

1. **Restart your LLM client** (Claude Desktop, Perplexity, etc.).
2. **Check for connection**: Look for the hammer icon (🔨) in Claude Desktop.
3. **Test with State-Tool**: Ask your LLM to "Show me the current state of my desktop."
4. **Verify tool availability**: Ask "What Windows automation tools are available?"

**Sources:** [README.md:29]()

---

## Next Steps

- **Installation Methods**: For detailed OS-specific setup, see [Installation Methods](#2.1).
- **Client Configuration**: For Perplexity, Gemini, and others, see [Client Configuration](#2.2).
- **Explore Tools**: See [MCP Tools Reference](#4) for detailed usage of tools like `Snapshot`, `Click`, and `App`.

---

