# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)
- [pyproject.toml](pyproject.toml)

</details>



Windows-MCP is a lightweight, open-source Model Context Protocol (MCP) server that bridges AI agents with the Windows operating system. It enables LLMs to perform complex desktop automation tasks including file navigation, application control, UI interaction, and system management.

The server is built using the `FastMCP` framework [src/windows_mcp/__main__.py:72](), exposing 17 specialized tools that allow agents to interact with Windows as a human user would, but with the speed and precision of native APIs.

## Key Features

-   **Native Windows Integration**: Directly interacts with Windows UI elements, manages application lifecycles, and simulates precise user input via UI Automation (UIA) COM APIs.
-   **Vision-Optional Interaction**: Unlike many automation tools that rely solely on screenshots and computer vision, Windows-MCP extracts structural UI data (labels, roles, coordinates), allowing it to work with any LLM regardless of its vision capabilities [README.md:52-54]().
-   **High-Performance State Capture**: Provides a `Snapshot` tool for deep structural analysis and a `Screenshot` tool for fast visual context, with typical latencies between 0.2 and 0.9 seconds [README.md:64-66]().
-   **Browser DOM Extraction**: Includes a specialized `use_dom=True` mode for web automation that filters out browser chrome (tabs, address bars) to focus exclusively on web page content [README.md:67-69]().
-   **Lightweight Architecture**: Minimal dependencies and easy setup using the `uv` package manager [README.md:58-59]().

**Sources:** [README.md:24-69](), [src/windows_mcp/__main__.py:72]()

## System Architecture

Windows-MCP follows a four-layered architecture designed to abstract complex Windows COM APIs into simple, high-level tools for AI agents.

### Layered Architecture Diagram

```mermaid
graph TB
    subgraph "Layer 1: MCP Protocol Layer"
        FastMCP["FastMCP Server<br/>src/windows_mcp/__main__.py"]
        Tools["17 MCP Tools<br/>@mcp.tool decorators"]
    end
    
    subgraph "Layer 2: Core Service Layer"
        Desktop["Desktop Service<br/>src/windows_mcp/desktop/service.py"]
        Tree["Tree Service<br/>src/windows_mcp/tree/service.py"]
        WatchDog["WatchDog Service<br/>src/windows_mcp/watchdog/service.py"]
        Analytics["Analytics Service<br/>src/windows_mcp/analytics.py"]
    end
    
    subgraph "Layer 3: UIA Wrapper Layer"
        UIA_Core["uia/core.py<br/>_AutomationClient singleton"]
        UIA_Controls["uia/controls.py<br/>Control class hierarchy"]
        UIA_Patterns["uia/patterns.py<br/>COM Pattern Wrappers"]
        VDM["vdm/core.py<br/>Virtual Desktop Manager"]
    end
    
    subgraph "Layer 4: OS API Layer"
        COM["IUIAutomation COM API<br/>via comtypes"]
        Win32["Win32 APIs<br/>user32.dll, kernel32.dll"]
        Registry["Windows Registry"]
    end
    
    Tools --> Desktop
    Desktop --> Tree
    Desktop --> UIA_Core
    Tree --> UIA_Controls
    WatchDog --> UIA_Core
    UIA_Core --> COM
    UIA_Controls --> COM
    UIA_Patterns --> COM
    VDM --> Registry
```

**Sources:** [src/windows_mcp/__main__.py:48-746](), [src/windows_mcp/desktop/service.py:1-30](), [src/windows_mcp/tree/service.py:1-20](), [src/windows_mcp/uia/core.py:1-50]()

## Tool Categories

The server exposes 17 tools [src/windows_mcp/__main__.py:74-746]() categorized by their function:

| Category | Tools | Purpose |
| :--- | :--- | :--- |
| **State Capture** | `Snapshot`, `Screenshot` | Capture UI trees, window states, and desktop images [src/windows_mcp/__main__.py:179-335](). |
| **Input Simulation** | `Click`, `Type`, `Scroll`, `Move`, `Shortcut` | Simulate mouse and keyboard actions [src/windows_mcp/__main__.py:337-495](). |
| **Batch Ops** | `MultiSelect`, `MultiEdit` | Perform multiple clicks or text entries in one call [src/windows_mcp/__main__.py:497-575](). |
| **App & Process** | `App`, `Process`, `PowerShell` | Launch apps, manage processes, and run shell commands [src/windows_mcp/__main__.py:74-177](). |
| **Utilities** | `Scrape`, `Clipboard`, `Notification`, `Wait`, `Registry`, `FileSystem` | Misc. tasks like web scraping, file IO, and registry edits [src/windows_mcp/__main__.py:577-746](). |

**Sources:** [manifest.json:69-108](), [src/windows_mcp/__main__.py:74-746]()

## Service Lifecycle and Data Flow

The server uses an asynchronous `lifespan` context manager [src/windows_mcp/__main__.py:48-69]() to initialize core services. This ensures that the `WatchDog` monitoring thread is active and the `Desktop` orchestrator is ready before the first tool call.

### Natural Language to Code Entity Mapping: Snapshot Flow

This diagram traces how a natural language request from an AI agent ("Take a snapshot") maps to specific code entities and data structures.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Main as "src/windows_mcp/__main__.py"
    participant Desktop as "src/windows_mcp/desktop/service.py"
    participant Tree as "src/windows_mcp/tree/service.py"
    participant UIA as "src/windows_mcp/uia/core.py"

    Note over Agent, UIA: Natural Language: "Show me what's on my screen"
    Agent->>Main: state_tool(use_vision=True)
    Main->>Desktop: Desktop.get_state()
    Desktop->>Tree: Tree.get_state()
    Tree->>UIA: _AutomationClient.get_root_element()
    UIA-->>Tree: IUIAutomationElement
    Tree-->>Desktop: TreeState (InteractiveNodes)
    Desktop-->>Main: DesktopState (Window objects + Image)
    Main-->>Agent: JSON-formatted state + Screenshot
```

**Sources:** [src/windows_mcp/__main__.py:179-280](), [src/windows_mcp/desktop/service.py:100-150](), [src/windows_mcp/tree/service.py:50-80]()

### Natural Language to Code Entity Mapping: Input Simulation

This diagram shows how a request to "Click the Start button" is resolved through the system's coordinate and label resolution logic.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Main as "src/windows_mcp/__main__.py"
    participant Desktop as "src/windows_mcp/desktop/service.py"
    participant UIA as "src/windows_mcp/uia/core.py"

    Note over Agent, UIA: Natural Language: "Click the 'Start' button"
    Agent->>Main: click_tool(label="Start")
    Main->>Desktop: Desktop.click(label="Start")
    Desktop->>Desktop: _resolve_label_to_coords("Start")
    Desktop->>UIA: _AutomationClient.mouse_click(x, y)
    UIA->>UIA: SendInput (Win32 API)
    UIA-->>Agent: "Clicked at [x, y]"
```

**Sources:** [src/windows_mcp/__main__.py:337-375](), [src/windows_mcp/desktop/service.py:160-190](), [src/windows_mcp/uia/core.py:200-230]()

## Operating Modes

Windows-MCP supports two distinct operation modes determined by environment variables [src/windows_mcp/__main__.py:784-815]():

1.  **Local Mode**: The default mode where the server runs directly on a Windows machine. It communicates via `stdio` [src/windows_mcp/__main__.py:794](), `sse`, or `streamable-http` transports.
2.  **Remote Mode**: Triggered by setting `MODE=remote` [src/windows_mcp/__main__.py:784](). In this mode, the server acts as a proxy for the `windowsmcp.io` platform, requiring an `API_KEY` and `SANDBOX_ID` to control remote Windows instances.

**Sources:** [README.md:320-379](), [src/windows_mcp/__main__.py:783-815]()

## Security and Safety

-   **Anonymized Telemetry**: Basic usage data is collected via PostHog to improve the server. This can be disabled by setting `ANONYMIZED_TELEMETRY=false` [manifest.json:40-46]().
-   **Execution Environment**: It is recommended to run Windows-MCP within a Virtual Machine or Windows Sandbox for high-risk automation tasks [README.md:1100-1120]().
-   **PowerShell Safety**: The `PowerShell` tool provides full system access; users should exercise caution when granting agents access to this tool [manifest.json:75-77]().

**Sources:** [manifest.json:32-46](), [src/windows_mcp/analytics.py:1-20]()

---

# Page: Getting Started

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

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document details the primary methods for installing Windows-MCP: PyPI installation (recommended) and source-based installation. Both methods leverage the `uv` package manager to ensure reproducible builds with locked dependencies.

---

## Prerequisites

Windows-MCP requires the following prerequisites on your Windows system:

| Requirement | Version | Installation |
|-------------|---------|--------------|
| Python | 3.13+ | [python.org](https://www.python.org/downloads/) |
| UV Package Manager | Latest | `pip install uv` or `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Windows OS | 7, 8, 8.1, 10, 11 | N/A |

**Optional:** English as the default Windows language is recommended. If using other languages, it is suggested to disable the `App-Tool` as it relies on English-specific Start Menu navigation strings [README.md:75-79]().

**Sources:** [README.md:75-79](), [pyproject.toml:11-20](), [.python-version:1-1]()

---

## Installation Method Comparison

Windows-MCP supports two installation approaches with different trade-offs:

### Installation Data Flow
```mermaid
graph TD
    User["User Installing Windows-MCP"]
    
    subgraph "PyPI_Installation"
        PyPI["PyPI Package Registry<br/>pypi.org/project/windows-mcp"]
        UVX["uvx windows-mcp"]
        CachedEnv["Cached Virtual Environment<br/>~/.cache/uv"]
    end
    
    subgraph "Source_Installation"
        GitClone["git clone CursorTouch/Windows-MCP"]
        LocalRepo["Local Repository<br/>pyproject.toml"]
        UVRun["uv run windows-mcp"]
        LocalEnv["Local Virtual Environment<br/>.venv/"]
    end
    
    subgraph "Entry_Point_Execution"
        Main["windows_mcp.__main__.main()"]
        FastMCP["FastMCP Server Initialization"]
    end
    
    User -->|"Recommended"| UVX
    User -->|"Development/Contribution"| GitClone
    
    UVX --> PyPI
    PyPI --> CachedEnv
    CachedEnv --> Main
    
    GitClone --> LocalRepo
    LocalRepo --> UVRun
    UVRun --> LocalEnv
    LocalEnv --> Main
    
    Main --> FastMCP
```
**Sources:** [README.md:92-133](), [pyproject.toml:53-54]()

| Feature | PyPI Installation | Source Installation |
|---------|------------------|---------------------|
| **Command** | `uvx windows-mcp` | `uv --directory <path> run windows-mcp` |
| **Update Method** | Automatic (uvx pulls latest) | Manual (`git pull`) |
| **Disk Usage** | Minimal (shared cache) | Higher (local .venv) |
| **Use Case** | Production, end-users | Development, testing, contributions |
| **Version Control** | PyPI version tags | Git commits/branches |
| **Modification** | Not possible | Full source access |

**Sources:** [README.md:92-133]()

---

## PyPI Installation (Recommended)

The PyPI installation method uses `uvx` to download and execute the latest published version from the Python Package Index.

### Installation Steps

1. **Install UV Package Manager**:
   ```bash
   pip install uv
   ```

2. **Run Windows-MCP via uvx**:
   ```bash
   uvx windows-mcp
   ```

The `uvx` command automatically handles the lifecycle of the tool:
- Downloads the `windows-mcp` package [pyproject.toml:2]().
- Creates an isolated virtual environment.
- Installs dependencies including `fastmcp`, `pywin32`, `comtypes`, and `dxcam` [pyproject.toml:21-39]().
- Executes the entry point defined as `windows-mcp = windows_mcp.__main__:main` [pyproject.toml:53-54]().

### First Run Behavior
When you install the server for the first time, it may take a minute or two to install dependencies. If the server times out in the first run (common in MCP clients like Claude Desktop), ignore it and restart the client [README.md:72-73]().

---

## Source Installation

Source installation is required for contributors or users needing to modify the server behavior.

### Installation Steps

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/CursorTouch/Windows-MCP.git
   cd Windows-MCP
   ```

2. **Sync Dependencies**:
   ```bash
   uv sync
   ```
   This command reads [pyproject.toml]() and creates a local `.venv` [CONTRIBUTING.md:68-71]().

3. **Run via UV**:
   ```bash
   uv run windows-mcp
   ```

### Code Entity Mapping: Installation to Execution
This diagram maps the installation configuration to the specific code entities invoked during startup.

```mermaid
graph LR
    Config["pyproject.toml"]
    ScriptEntry["[project.scripts]<br/>windows-mcp"]
    ModulePath["windows_mcp.__main__"]
    FuncCall["main()"]
    
    Config -- "defines" --> ScriptEntry
    ScriptEntry -- "points to" --> ModulePath
    ModulePath -- "contains" --> FuncCall
    
    subgraph "Execution_Context"
        FuncCall -- "instantiates" --> Server["FastMCP Instance"]
        Server -- "registers" --> Tools["register_all(server)"]
    end
```
**Sources:** [pyproject.toml:53-54](), [CONTRIBUTING.md:74-78]()

---

## Special Installation Cases

### Claude Desktop MSIX (Windows Store Version)
The Microsoft Store version of Claude Desktop virtualizes `%APPDATA%`, which complicates configuration [README.md:141-146]().

1. **Configuration Path**: You must manually edit the config at `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json` [README.md:144]().
2. **Path Inheritance**: Electron apps in the MSIX sandbox do not inherit the system `PATH`. You must use the **full absolute path** to `uvx.exe` or `uv.exe` [README.md:149]().

**Example Config for MSIX:**
```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "C:\\Users\\<user>\\.local\\bin\\uvx.exe",
      "args": ["windows-mcp"]
    }
  }
}
```
**Sources:** [README.md:165-176]()

---

## Development Environment

For developers extending the codebase, the following setup is recommended:

### Development Dependencies
Install optional dependencies for testing and linting [pyproject.toml:41-46]():
```bash
uv pip install -e ".[dev]"
```
This includes:
- **Ruff**: For formatting and linting (`ruff check .`) [CONTRIBUTING.md:136-183]().
- **Pytest**: For running the test suite (`pytest`) [CONTRIBUTING.md:188-194]().

### Verification
Verify the installation by running the help command through the `uv` wrapper:
```bash
uv run main.py --help
```
**Sources:** [CONTRIBUTING.md:74-78]()

---

## Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|------------|
| Timeout on first run | Dependency installation | Restart the MCP client (Claude/Perplexity) [README.md:72-73](). |
| `spawn ENOENT` | Missing absolute path | Provide full path to `uv.exe` in the client config [README.md:149](). |
| Start Menu tools fail | Non-English Windows | Disable `App-Tool` or switch system language to English [README.md:78-79](). |

**Sources:** [README.md:72-194]()

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This page documents how to configure various Model Context Protocol (MCP) clients to connect to the Windows-MCP server. It covers configuration file formats, required parameters, installation methods, and client-specific setup instructions for Claude Desktop, Perplexity Desktop, Gemini CLI, Qwen Code, and Codex CLI.

For information about server-side configuration and deployment modes, see **Section 8: Configuration and Deployment**. For environment variable reference, see **Section 8.3: Environment Variables**.

---

## Configuration Architecture

All MCP clients connect to Windows-MCP through a standardized configuration format that specifies the command to execute, arguments, and optional environment variables. The server manifest defines the expected configuration schema and user-configurable parameters.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Client_Configuration_Files"
        ClaudeConfig["claude_desktop_config.json"]
        PerplexityConfig["Perplexity Connector Settings"]
        GeminiConfig["~/.gemini/settings.json"]
        QwenConfig["~/.qwen/settings.json"]
        CodexConfig["~/.codex/config.toml"]
    end
    
    subgraph "Configuration_Schema"
        Manifest["manifest.json [manifest_version: 0.4]"]
        Command["command: uvx or uv"]
        Args["args: installation method"]
        Env["env: ANONYMIZED_TELEMETRY, WINDOWS_MCP_DEBUG"]
    end
    
    subgraph "Server_Entry_Point"
        Main["__main__.py [entry_point]"]
        EnvVars["Environment Variables [os.getenv()]"]
    end
    
    ClaudeConfig --> Command
    PerplexityConfig --> Command
    GeminiConfig --> Command
    QwenConfig --> Command
    CodexConfig --> Command
    
    Manifest -.defines.-> Command
    Manifest -.defines.-> Args
    Manifest -.defines.-> Env
    
    Command --> Main
    Args --> Main
    Env --> EnvVars
    EnvVars --> Main
```

**Sources:** [manifest.json:1-38](), [README.md:80-317]()

---

## Configuration Structure

### Standard JSON Configuration

Most MCP clients use a JSON configuration format with three key components:

| Component | Type | Description |
|-----------|------|-------------|
| `command` | string | Executable to run: `uvx` (PyPI) or `uv` (source) |
| `args` | array | Command-line arguments specifying installation method |
| `env` | object | Optional environment variables for mode and telemetry |

### Installation Methods Mapping

```mermaid
graph LR
    subgraph "PyPI_Installation"
        PyPI_Command["command: uvx"]
        PyPI_Args["args: ['windows-mcp']"]
    end
    
    subgraph "Source_Installation"
        Source_Command["command: uv"]
        Source_Args["args: ['--directory', 'path/to/repo', 'run', 'windows-mcp']"]
    end
    
    subgraph "Package_Manager"
        UV["uv package manager"]
        UVX["uvx (uv execute)"]
    end
    
    subgraph "Entry_Point"
        PyProject["pyproject.toml [project.scripts]"]
        MainModule["src/windows_mcp/__main__.py"]
    end
    
    PyPI_Command --> UVX
    PyPI_Args --> UVX
    UVX --> PyProject
    
    Source_Command --> UV
    Source_Args --> UV
    UV --> PyProject
    
    PyProject --> MainModule
```

**Sources:** [README.md:92-108](), [README.md:109-132](), [manifest.json:23-29]()

---

## Claude Desktop Configuration

### Configuration File Location

Claude Desktop stores its configuration in `claude_desktop_config.json`. The location varies based on installation method:

| Installation Type | Configuration Path |
|-------------------|-------------------|
| **Standard Electron** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **MSIX (Windows Store)** | `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json` |

### PyPI Installation Configuration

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

This configuration instructs Claude Desktop to execute `windows-mcp` via `uvx`, which downloads and runs the latest version from PyPI [README.md:92-108]().

### Source Installation Configuration

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\path\\to\\Windows-MCP",
        "run",
        "windows-mcp"
      ]
    }
  }
}
```

The `--directory` flag specifies the repository path, and `run windows-mcp` executes the entry point [README.md:109-132]().

### MSIX Installation Considerations

The MSIX-packaged Claude Desktop has specific requirements [README.md:141-150]():

1. **Virtualized AppData**: The configuration file is located in the `LocalCache\Roaming` path mentioned above.
2. **PATH Inheritance**: Electron apps in the MSIX sandbox do not inherit the system `PATH`.
3. **Absolute Paths Required**: Use the full absolute path to `uvx.exe` or `uv.exe` (e.g., `C:\\Users\\<user>\\.local\\bin\\uvx.exe`).

**Sources:** [README.md:80-169](), [manifest.json:22-36]()

---

## Perplexity Desktop Configuration

Perplexity Desktop uses a visual connector configuration interface rather than a JSON file [README.md:200-220]().

### Configuration Steps

1. Open Perplexity Desktop.
2. Navigate to `Settings` → `Connectors` → `Add Connector` → `Advanced`.
3. Enter connector name: `Windows-MCP`.
4. Paste the JSON configuration (either PyPI or Source format) in the text area.

**Sources:** [README.md:200-220]()

---

## Gemini CLI Configuration

### Configuration File

Gemini CLI stores configuration in `%USERPROFILE%\.gemini\settings.json` [README.md:222-257]().

### Configuration Structure

The `settings.json` file contains an `mcpServers` object where Windows-MCP is registered using the standard `uvx` or `uv` command patterns.

**Sources:** [README.md:222-257]()

---

## Qwen Code Configuration

### Configuration File

Qwen Code uses `%USERPROFILE%\.qwen\settings.json` [README.md:259-290](). It follows the same `mcpServers` JSON structure as Claude Desktop for defining the `windows-mcp` command and arguments.

**Sources:** [README.md:259-290]()

---

## Codex CLI Configuration

### Configuration File

Codex CLI uses TOML format: `%USERPROFILE%\.codex\config.toml` [README.md:292-317]().

### TOML Configuration Syntax

```toml
[mcp_servers.windows-mcp]
command="uvx"
args=[
  "windows-mcp"
]
```

**Sources:** [README.md:292-317]()

---

## Environment Variables

Environment variables configure server behavior and are specified in the `env` object of the client configuration. These map to the `user_config` schema defined in the manifest [manifest.json:39-68]().

### Environment Variable Reference

| Variable | Manifest Property | Type | Default | Description |
|----------|-------------------|------|---------|-------------|
| `ANONYMIZED_TELEMETRY` | `anonymized_telemetry` | boolean | `true` | Controls collection of usage data [manifest.json:40-46](). |
| `WINDOWS_MCP_PROFILE_SNAPSHOT` | `profile_snapshot` | boolean | `false` | Enables detailed performance logging for snapshots [manifest.json:47-53](). |
| `WINDOWS_MCP_SCREENSHOT_BACKEND` | `screenshot_backend` | string | `"auto"` | Engine for screenshots (`auto`, `pillow`, `dxgi`, `mss`) [manifest.json:54-60](). |
| `WINDOWS_MCP_DEBUG` | `debug` | boolean | `false` | Enables verbose logging [manifest.json:61-67](). |

### Mode Configuration (Remote vs Local)

While not explicitly in the `user_config` schema, the manifest shows how `env` variables are passed to the server process [manifest.json:30-36]().

- **Local Mode**: Default operation on the local machine.
- **Remote Mode**: Used with `windowsmcp.io` (requires `API_KEY` and `SANDBOX_ID`).

**Sources:** [manifest.json:30-68](), [README.md:436-458]()

---

## Configuration Validation

### Client Configuration Path Resolution

```mermaid
graph TD
    subgraph "Client_Startup"
        ClientStart["MCP Client Launch"]
        LoadConfig["Load Configuration File"]
    end
    
    subgraph "Configuration_Parsing"
        ParseJSON["Parse JSON/TOML"]
        ExtractWMCP["Extract windows-mcp config"]
    end
    
    subgraph "Command_Execution"
        ResolveCommand["Resolve command path (uvx/uv)"]
        SetEnv["Set env: ANONYMIZED_TELEMETRY, etc."]
    end
    
    subgraph "Server_Process"
        SpawnProcess["Spawn process"]
        MainEntry["src/windows_mcp/__main__.py"]
        ServerInit["FastMCP.run()"]
    end
    
    ClientStart --> LoadConfig
    LoadConfig --> ParseJSON
    ParseJSON --> ExtractWMCP
    
    ExtractWMCP --> ResolveCommand
    ExtractWMCP --> SetEnv
    
    ResolveCommand --> SpawnProcess
    SetEnv --> SpawnProcess
    
    SpawnProcess --> MainEntry
    MainEntry --> ServerInit
```

**Sources:** [manifest.json:19-38](), [README.md:80-317]()

### Common Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **PATH not inherited** | `spawn ENOENT` error in MSIX Claude | Use absolute path to `uv.exe` [README.md:149-150](). |
| **Wrong config location** | Server not loading | Check MSIX vs. standard installation path [README.md:143-145](). |
| **Timeout on first run** | Client reports timeout | Ignore and restart; dependencies are being installed [README.md:72-73](). |
| **Language Issues** | App-Tool failures | Ensure Windows default language is English [README.md:78-79](). |

**Sources:** [README.md:72-196]()

---

## Multi-Client Configuration Matrix

| Client | Config File | Format | Location |
|--------|-------------|--------|----------|
| **Claude Desktop** | `claude_desktop_config.json` | JSON | `%APPDATA%\Claude\` |
| **Perplexity Desktop** | UI Settings | JSON | In-app settings |
| **Gemini CLI** | `settings.json` | JSON | `%USERPROFILE%\.gemini\` |
| **Qwen Code** | `settings.json` | JSON | `%USERPROFILE%\.qwen\` |
| **Codex CLI** | `config.toml` | TOML | `%USERPROFILE%\.codex\` |

**Sources:** [README.md:80-317]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Windows-MCP's system architecture, detailing the four-layer design from AI client integration through to Windows OS interaction. It explains how components are organized, how they interact, and the key architectural patterns that enable Windows automation through the Model Context Protocol (MCP).

The architecture implements 16 MCP tools across four distinct layers: MCP Tools, Core Services, UIAutomation Wrapper, and Windows APIs. Each layer has clear responsibilities and well-defined interfaces.

For detailed information about individual components, see:
- Architectural Layers: [Architectural Layers](#3.1)
- Service Lifecycle: [Service Lifecycle](#3.2)
- MCP tool specifications: [MCP Tools Reference](#4)
- Service implementations: [Core Services](#5)
- Low-level automation: [Windows Automation Layer](#6)

**Sources:** [src/windows_mcp/__main__.py:1-113](), [src/windows_mcp/desktop/service.py:1-20]()

---

## Architectural Overview

Windows-MCP implements a four-layer architecture that progressively abstracts Windows OS capabilities into AI-consumable tools. Each layer has distinct responsibilities and interfaces with adjacent layers through well-defined boundaries.

### Complete System Architecture

```mermaid
graph TB
    subgraph ClientLayer["AI Clients Layer"]
        Claude["Claude Desktop"]
        Perplexity["Perplexity"]
        Gemini["Gemini CLI"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph MCPLayer["MCP Tools Layer"]
        FastMCPServer["FastMCP Server<br/>__main__.py:111"]
        Tools["16 MCP Tools<br/>tools/"]
        Analytics["@with_analytics<br/>Decorator"]
    end
    
    subgraph ServiceLayer["Core Services Layer"]
        DesktopService["Desktop Service<br/>desktop/service.py"]
        TreeService["Tree Service<br/>tree/service.py"]
        WatchDogService["WatchDog Service<br/>watchdog/service.py"]
    end
    
    subgraph AutomationLayer["UIAutomation Wrapper Layer"]
        UIACore["uia/core.py<br/>_AutomationClient"]
        UIAControls["uia/controls.py<br/>Control hierarchy"]
        UIAPatterns["uia/patterns.py<br/>Pattern wrappers"]
        VDM["vdm/core.py<br/>Virtual desktops"]
    end
    
    subgraph WindowsLayer["Windows OS Layer"]
        UIACOM["IUIAutomation COM<br/>UIAutomationCore.dll"]
        Win32["Win32 APIs<br/>user32, kernel32"]
        Applications["Running Applications"]
    end
    
    Claude --> FastMCPServer
    Perplexity --> FastMCPServer
    Gemini --> FastMCPServer
    OtherClients --> FastMCPServer
    
    FastMCPServer --> Tools
    Tools --> Analytics
    
    Tools --> DesktopService
    DesktopService --> TreeService
    
    FastMCPServer --> WatchDogService
    WatchDogService -.->|"desktop.tree.on_focus_change"| TreeService
    
    DesktopService --> UIACore
    DesktopService --> UIAControls
    DesktopService --> VDM
    TreeService --> UIACore
    TreeService --> UIAControls
    TreeService --> UIAPatterns
    
    UIACore --> UIACOM
    UIAControls --> UIACOM
    UIAPatterns --> UIACOM
    VDM --> Win32
    UIACore --> Win32
    
    UIACOM --> Applications
    Win32 --> Applications
```

**Sources:** [src/windows_mcp/__main__.py:75-113](), [CLAUDE.md:23-40]()

---

## Layer 1: MCP Tools Layer

The top layer exposes 16 MCP tools through the `FastMCP` framework. Each tool is registered via the `register_all` function and wrapped with `@with_analytics` for telemetry tracking.

### Tool Categories

The 16 tools are organized into functional categories:

| Category | Tools | Description |
|-----------|----------|----------|
| **State Capture** | `Snapshot` | Captures desktop state, UI tree, and screenshots. |
| **Input Simulation** | `Click`, `Type`, `Scroll`, `Move`, `Shortcut` | Simulates mouse and keyboard operations. |
| **Batch Operations** | `MultiSelect`, `MultiEdit` | Performs multiple UI operations in a single tool call. |
| **System Control** | `App`, `Shell`, `Process` | Manages applications, PowerShell commands, and processes. |
| **Utilities** | `Scrape`, `Clipboard`, `Notification`, `Wait`, `Registry`, `FileSystem` | Various OS-level utility functions. |

All tools connect to AI clients via the MCP protocol. The server supports `stdio`, `sse`, and `streamable-http` transports.

**Sources:** [src/windows_mcp/__main__.py:112-113](), [src/windows_mcp/__main__.py:130-138](), [CLAUDE.md:7-8]()

---

## Layer 2: Core Services Layer

The Core Services layer provides specialized services that orchestrate all automation operations. Services are initialized during the async `lifespan` and coordinate through well-defined interfaces.

### Service Lifecycle and Initialization

The `lifespan` manager in `__main__.py` creates service instances and establishes their connections:

```mermaid
graph LR
    Lifespan["lifespan()<br/>__main__.py:87"]
    InitAnalytics["PostHogAnalytics()<br/>Line 93"]
    InitDesktop["Desktop()<br/>Line 94"]
    InitWatchdog["WatchDog()<br/>Line 95"]
    ScreenSize["get_screen_size()<br/>Line 96"]
    SetCallback["set_focus_callback<br/>Line 97"]
    Start["watchdog.start()<br/>Line 100"]
    
    Lifespan --> InitAnalytics
    Lifespan --> InitDesktop
    Lifespan --> InitWatchdog
    InitDesktop --> ScreenSize
    InitWatchdog --> SetCallback
    SetCallback -->|"desktop.tree.on_focus_change"| Start
    
    Start --> Yield["yield to FastMCP"]
    Yield --> Shutdown["Shutdown sequence"]
    Shutdown --> Stop["watchdog.stop()"]
    Shutdown --> Close["analytics.close()"]
```

| Service | Initialization | Purpose | Reference |
|---------|---------------|---------|-----------|
| `analytics` | `PostHogAnalytics()` | Optional PostHog telemetry | [src/windows_mcp/__main__.py:93]() |
| `desktop` | `Desktop()` | High-level orchestrator for OS actions | [src/windows_mcp/__main__.py:94]() |
| `watchdog` | `WatchDog()` | Monitors UI focus changes | [src/windows_mcp/__main__.py:95]() |

For more details on the startup sequence, see [Service Lifecycle](#3.2).

**Sources:** [src/windows_mcp/__main__.py:87-110]()

---

## Layer 3: UIAutomation Wrapper Layer

The UIAutomation Wrapper layer (`uia/`) provides Python abstractions over the Windows `IUIAutomation` COM API via `comtypes`.

### Component Structure

- **`core.py`**: Wraps the main `_AutomationClient` singleton and handles low-level input simulation (mouse/keyboard).
- **`controls.py`**: Implements a class hierarchy for different Windows UI element types (e.g., `Button`, `Edit`, `Window`).
- **`patterns.py`**: Wraps UIA control patterns (Invoke, Value, Scroll, etc.) into Pythonic interfaces.
- **`events.py`**: Manages subscriptions to Windows UI events.

This layer ensures that mouse/keyboard input uses the same coordinate space as the element `BoundingRectangle`, preventing DPI mismatch issues.

For more details, see [Architectural Layers](#3.1).

**Sources:** [CLAUDE.md:33-34](), [CLAUDE.md:51-51]()

---

## Layer 4: Windows OS Layer

The bottom layer consists of native Windows components and APIs accessed through the wrapper layer and third-party libraries:

- **UIAutomationCore.dll**: The primary COM interface for accessibility tree data.
- **Win32 APIs**: Native `user32` and `kernel32` calls for window management and process control.
- **DirectX (DXCAM)**: High-performance screenshot capture.
- **PowerShell**: Execution of system-level commands.

**Sources:** [CLAUDE.md:33-34](), [CLAUDE.md:63-63](), [src/windows_mcp/tools/notification.py:42-42]()

---

## Key Architectural Patterns

### 1. Sense-Plan-Act Cycle
The system is designed around a state-driven workflow. The `Snapshot` tool "senses" the environment by capturing the UI tree and screenshot. The AI "plans" an action, and specific tools (like `Click` or `Type`) "act" on the system.

### 2. Facade Pattern
The `Desktop` service acts as a facade, hiding the complexity of `uia`, `vdm`, and `psutil` from the MCP tool definitions. Each tool simply delegates its core logic to a `Desktop` method.

### 3. Observer Pattern
The `WatchDog` service observes OS focus changes and notifies the `Tree` service via a callback: `watchdog.set_focus_callback(desktop.tree.on_focus_change)`. This keeps the cached UI tree synchronized with the user's active window.

**Sources:** [src/windows_mcp/__main__.py:97-97](), [CLAUDE.md:27-38]()

---

# Page: Architectural Layers

# Architectural Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [pyproject.toml](pyproject.toml)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



This page describes the four-layer architecture of Windows-MCP, detailing how each layer abstracts Windows automation capabilities and how they interact. For information about the initialization and shutdown sequence of these layers, see [Service Lifecycle](#3.2). For detailed documentation of individual services, see [Core Services](#5). For the Windows API wrappers, see [Windows Automation Layer](#6).

## Overview

Windows-MCP follows a strict four-layer architecture that separates concerns from high-level AI tool interfaces down to low-level Windows system calls. Each layer builds upon the abstractions provided by the layer below it, creating a clean separation between MCP protocol concerns, business logic, Windows automation, and operating system APIs.

The four layers are:

| Layer | Primary Components | Responsibility |
|-------|-------------------|----------------|
| **MCP Tools Layer** | 16 tool functions registered via `register_all` | FastMCP tool registration, parameter validation, response formatting |
| **Service Layer** | `Desktop`, `Tree`, `WatchDog`, `Analytics` | Business logic orchestration, state management, multi-service coordination |
| **UIAutomation Wrapper** | `uia/core.py`, `uia/controls.py`, `uia/patterns.py` | Python abstractions over COM APIs, control type hierarchies, caching |
| **Windows APIs** | IUIAutomation COM, Win32 APIs | Operating system primitives for UI inspection and input simulation |

Sources: [src/windows_mcp/__main__.py:75-113](), [CLAUDE.md:23-40]()

## Layer 1: MCP Tools Layer

### Tool Registration Architecture

```mermaid
graph TB
    subgraph "MCP Tools Layer - windows_mcp/tools/"
        register["register_all() function<br/>tools/__init__.py"]
        
        tools_1["Snapshot Tool<br/>tools/snapshot.py"]
        tools_2["Input Tools<br/>tools/input.py<br/>(Click, Type, etc.)"]
        tools_3["System Tools<br/>tools/app.py, tools/shell.py"]
        tools_4["Multi-Ops Tools<br/>tools/multi.py"]
        tools_5["Utility Tools<br/>tools/notification.py, tools/clipboard.py"]
        
        analytics_dec["@with_analytics decorator<br/>analytics.py"]
    end
    
    subgraph "Service Layer Delegation"
        desktop["Desktop Service Instance<br/>desktop/service.py"]
    end
    
    register --> tools_1
    register --> tools_2
    register --> tools_3
    register --> tools_4
    register --> tools_5
    
    tools_1 --> analytics_dec
    tools_2 --> analytics_dec
    tools_3 --> analytics_dec
    tools_4 --> analytics_dec
    tools_5 --> analytics_dec
    
    analytics_dec --> desktop
```

The MCP Tools Layer consists of 16 tools registered via the `register_all` function called in the server factory [src/windows_mcp/__main__.py:112-112](). Each tool module (e.g., `tools/notification.py`) defines a `register` function that:

1. Uses the `@mcp.tool()` decorator to define tool metadata and JSON-RPC schema [src/windows_mcp/tools/notification.py:12-22]().
2. Applies the `@with_analytics` decorator for telemetry [src/windows_mcp/tools/notification.py:23-23]().
3. Accepts Pydantic-validated parameters from the MCP client [src/windows_mcp/tools/notification.py:24-39]().
4. Delegates the execution to the `Desktop` service via the `get_desktop` closure [src/windows_mcp/tools/notification.py:42-42]().

Sources: [src/windows_mcp/tools/notification.py:1-45](), [src/windows_mcp/__main__.py:75-113](), [CLAUDE.md:7-8]()

## Layer 2: Service Layer

### Service Architecture

```mermaid
graph TB
    subgraph "Service Layer Components"
        Desktop["Desktop Service<br/>desktop/service.py<br/>class Desktop"]
        Tree["Tree Service<br/>tree/service.py<br/>class Tree"]
        WatchDog["WatchDog Service<br/>watchdog/service.py<br/>class WatchDog"]
        Analytics["Analytics Service<br/>analytics.py<br/>class PostHogAnalytics"]
    end
    
    subgraph "Service State Models"
        DesktopState["DesktopState<br/>desktop/views.py"]
        TreeState["TreeState<br/>tree/views.py"]
        Window["Window<br/>desktop/views.py"]
        TreeNode["TreeElementNode<br/>tree/views.py"]
    end
    
    subgraph "UIAutomation Wrapper"
        UIA_Core["uia/core.py<br/>_AutomationClient"]
        Controls["uia/controls.py<br/>Control classes"]
    end
    
    Desktop -->|"owns"| Tree
    Tree -->|"on_focus_change callback"| WatchDog
    WatchDog -->|"notifies focus"| Tree
    
    Desktop --> UIA_Core
    Tree --> Controls
    WatchDog --> UIA_Core
```

The Service Layer contains the core orchestrators initialized during the `lifespan` of the MCP server [src/windows_mcp/__main__.py:87-110]().

### Desktop Service
The `Desktop` class is the high-level orchestrator. It manages window operations, screenshots, and coordinates with the `Tree` service for element discovery [CLAUDE.md:29-29]().

### Tree Service
The `Tree` class captures the Windows accessibility tree. It uses a `ThreadPoolExecutor` to traverse windows and identifies interactive vs. scrollable elements [CLAUDE.md:31-31]().

### WatchDog Service
The `WatchDog` runs in a separate thread, subscribing to UIA focus change events. It triggers `Tree.on_focus_change` to ensure the accessibility tree stays current [src/windows_mcp/__main__.py:97-97](), [CLAUDE.md:35-35]().

Sources: [src/windows_mcp/__main__.py:87-110](), [CLAUDE.md:25-40]()

## Layer 3: UIAutomation Wrapper

### Wrapper Architecture

```mermaid
graph TB
    subgraph "UIAutomation Wrapper - uia/"
        AutoClient["_AutomationClient<br/>core.py<br/>Singleton"]
        
        Core["core.py functions<br/>- Click(), MoveTo()<br/>- SendKeys()"]
        
        Controls["controls.py<br/>- Control base class<br/>- 40+ control types"]
        
        Patterns["patterns.py<br/>- InvokePattern<br/>- ValuePattern"]
    end
    
    subgraph "COM Layer - comtypes"
        IUIAuto["IUIAutomation<br/>COM interface"]
    end
    
    subgraph "Win32 APIs - ctypes"
        User32["user32.dll"]
    end
    
    AutoClient -->|"creates via comtypes"| IUIAuto
    Controls -->|"wraps"| IUIAuto
    Core -->|"ctypes calls"| User32
```

The UIAutomation Wrapper provides a Pythonic interface to the low-level Windows APIs:

- **_AutomationClient**: A singleton that initializes the `IUIAutomation` COM object using `comtypes` [CLAUDE.md:33-33]().
- **Controls**: A class hierarchy (e.g., `ButtonControl`, `EditControl`) wrapping `IUIAutomationElement` [CLAUDE.md:33-33]().
- **Patterns**: Wrappers for UIA patterns like `InvokePattern` or `ValuePattern` to perform actions on elements [CLAUDE.md:33-33]().
- **Core**: Low-level functions using `ctypes` to call `user32.dll` for mouse/keyboard simulation and `kernel32.dll` for process management [CLAUDE.md:33-33]().

Sources: [CLAUDE.md:33-33](), [src/windows_mcp/uia/core.py:1-50]()

## Layer 4: Windows APIs

This layer consists of the native Windows operating system interfaces:

1. **IUIAutomation COM API**: The primary interface for inspecting the UI tree and accessing accessibility properties.
2. **Win32 User32 API**: Used for low-level input simulation (mouse clicks, key presses) and window handle (HWND) management.
3. **Win32 Kernel32 API**: Used for process management and system-level operations.
4. **DirectX / DXGI**: Used via `dxcam` for high-performance screen capture [pyproject.toml:24-24]().

Sources: [pyproject.toml:21-39](), [CLAUDE.md:33-33]()

## Data Flow: Example (Notification Tool)

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "Notification Tool<br/>tools/notification.py"
    participant Desktop as "Desktop Service<br/>desktop/service.py"
    participant WinAPI as "Windows API<br/>(Toast/COM)"
    
    Client->>Tool: Call "Notification" (title, message)
    Tool->>Tool: @with_analytics (Track tool name)
    Tool->>Desktop: send_notification(title, message, app_id)
    Desktop->>WinAPI: Execute OS-specific notification call
    WinAPI-->>Desktop: Success
    Desktop-->>Tool: Success string
    Tool-->>Client: "Notification sent successfully"
```

1. **Client** sends a JSON-RPC request to the MCP server.
2. **Layer 1 (Tool)**: `notification_tool` receives the call, logs telemetry via the decorator, and calls the service layer [src/windows_mcp/tools/notification.py:23-42]().
3. **Layer 2 (Service)**: `Desktop.send_notification` orchestrates the system call [src/windows_mcp/tools/notification.py:42-42]().
4. **Layer 3/4 (API)**: The low-level wrapper executes the Windows-specific logic to display the toast notification.

Sources: [src/windows_mcp/tools/notification.py:1-45](), [src/windows_mcp/analytics.py:1-50]()

---

# Page: Service Lifecycle

# Service Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/analytics.py](src/windows_mcp/analytics.py)
- [src/windows_mcp/watchdog/event_handlers.py](src/windows_mcp/watchdog/event_handlers.py)
- [src/windows_mcp/watchdog/service.py](src/windows_mcp/watchdog/service.py)

</details>



This document describes the lifecycle management of Windows-MCP services, from server startup through initialization, runtime operation, and graceful shutdown. It covers the async lifespan pattern, service initialization sequence, thread management, and COM threading considerations.

## Lifespan Management Architecture

Windows-MCP uses FastMCP's async context manager pattern to manage service lifecycles. The `lifespan` function in `_build_mcp` serves as the entry point for all initialization and cleanup logic.

### Lifespan Context Manager

Title: Lifespan Management Flow
```mermaid
graph TB
    subgraph "FastMCP Server"
        [FastMCP] --> [lifespan]
    end
    
    subgraph "Lifespan Context Manager"
        [lifespan] --> [InitPhase]
        [InitPhase] --> [Yield]
        [Yield] --> [ShutdownPhase]
    end
    
    subgraph "Managed Services"
        [InitPhase] --> [PostHogAnalytics]
        [InitPhase] --> [Desktop]
        [InitPhase] --> [WatchDog]
        [InitPhase] --> [screen_size]
    end
    
    subgraph "Cleanup Actions"
        [ShutdownPhase] --> [watchdog.stop]
        [ShutdownPhase] --> [analytics.close]
    end
```

**Sources:** [`src/windows_mcp/__main__.py:87-111`]()

### Global Service Instances

Windows-MCP maintains global service instances that are initialized during the lifespan startup in `src/windows_mcp/__main__.py`:

| Global Variable | Type | Purpose | Initialization |
|----------------|------|---------|----------------|
| `analytics` | `PostHogAnalytics \| None` | Telemetry tracking | Conditional on `ANONYMIZED_TELEMETRY` env var [[src/windows_mcp/__main__.py:92-93]]() |
| `desktop` | `Desktop \| None` | Primary desktop automation service | Always initialized [[src/windows_mcp/__main__.py:94]]() |
| `watchdog` | `WatchDog \| None` | UI event monitoring service | Always initialized [[src/windows_mcp/__main__.py:95]]() |
| `screen_size` | `Any \| None` | Cached screen dimensions | Retrieved from `desktop.get_screen_size()` [[src/windows_mcp/__main__.py:96]]() |

**Sources:** [`src/windows_mcp/__main__.py:17-21`](), [`src/windows_mcp/__main__.py:90-96`]()

## Initialization Sequence

The initialization phase occurs before the MCP server begins accepting client connections. The sequence is critical for establishing proper service dependencies and threading contexts.

### Initialization Flow Diagram

Title: Service Startup Sequence
```mermaid
sequenceDiagram
    participant FastMCP
    participant Lifespan as "lifespan()"
    participant Analytics as "PostHogAnalytics"
    participant Desktop as "Desktop"
    participant WatchDog as "WatchDog"
    
    FastMCP->>Lifespan: Server startup
    
    rect rgb(240, 240, 240)
        Note over Lifespan,WatchDog: Initialization Phase
        
        Lifespan->>Analytics: PostHogAnalytics()
        Lifespan->>Desktop: Desktop()
        Lifespan->>WatchDog: WatchDog()
        
        Lifespan->>Desktop: get_screen_size()
        
        Lifespan->>WatchDog: set_focus_callback(desktop.tree.on_focus_change)
        
        Lifespan->>WatchDog: start()
        Note right of WatchDog: Spawns "WatchDogThread"
        
        Lifespan->>Lifespan: await asyncio.sleep(1)
    end
    
    Lifespan-->>FastMCP: yield (Server Ready)
```

**Sources:** [`src/windows_mcp/__main__.py:87-103`]()

### Step-by-Step Initialization

1. **Analytics Initialization**: Checks `ANONYMIZED_TELEMETRY` environment variable (default: `"true"`). If enabled, creates `PostHogAnalytics` which generates a `mcp_interaction_id` using `os.getpid()` [[src/windows_mcp/__main__.py:92-93]](), [[src/windows_mcp/analytics.py:56]]().
2. **Desktop Service Initialization**: Creates `Desktop()` instance which acts as the high-level orchestrator [[src/windows_mcp/__main__.py:94]]().
3. **WatchDog Service Initialization**: Creates `WatchDog()` instance which acquires the `_AutomationClient` singleton [[src/windows_mcp/__main__.py:95]](), [[src/windows_mcp/watchdog/service.py:25]]().
4. **Callback Registration**: Connects WatchDog focus events to the Tree service via `watchdog.set_focus_callback(desktop.tree.on_focus_change)` [[src/windows_mcp/__main__.py:97]]().
5. **WatchDog Thread Start**: Invokes `watchdog.start()`, which spawns a daemon thread named `WatchDogThread` [[src/windows_mcp/watchdog/service.py:53-60]]().
6. **Startup Delay**: Performs an `await asyncio.sleep(1)` to allow the background thread and COM infrastructure to stabilize [[src/windows_mcp/__main__.py:101]]().

**Sources:** [`src/windows_mcp/__main__.py:87-103`](), [`src/windows_mcp/watchdog/service.py:53-60`]()

## Runtime Operation

After initialization, the lifespan context manager yields control to `FastMCP`.

### Service State During Runtime

Title: Code Entity Interaction Map
```mermaid
graph LR
    subgraph "Main Thread (AsyncIO)"
        [FastMCP] --> [Desktop]
        [Desktop] --> [TreeService]
    end
    
    subgraph "WatchDogThread (STA)"
        [WatchDog] --> [FocusChangedEventHandler]
        [WatchDog] --> [StructureChangedEventHandler]
        [FocusChangedEventHandler] -. "on_focus_change" .-> [TreeService]
    end
    
    subgraph "Windows OS"
        [Desktop] --> [UIAutomationCore]
        [WatchDog] --> [UIAutomationCore]
    end
```

**Sources:** [`src/windows_mcp/watchdog/service.py:58-60`](), [`src/windows_mcp/watchdog/event_handlers.py:12-28`]()

### Active Components

| Component | Thread | Purpose |
|-----------|--------|---------|
| `FastMCP` | Main | Dispatches tool calls and manages transport [[src/windows_mcp/__main__.py:140-153]]() |
| `WatchDog` | `WatchDogThread` | Continuously monitors UI events via COM event loop [[src/windows_mcp/watchdog/service.py:88-237]]() |
| `PostHogAnalytics` | Main | Tracks tool execution and errors asynchronously [[src/windows_mcp/analytics.py:81-115]]() |

**Sources:** [`src/windows_mcp/watchdog/service.py:58-60`](), [`src/windows_mcp/analytics.py:127-190`]()

## Shutdown Sequence

When the server receives a shutdown signal, the `finally` block in the `lifespan` function executes.

### Shutdown Flow

Title: Shutdown Sequence
```mermaid
sequenceDiagram
    participant Lifespan as "lifespan() finally"
    participant WatchDog as "WatchDog"
    participant Analytics as "PostHogAnalytics"
    
    Note over Lifespan: Server stopping...
    
    Lifespan->>WatchDog: stop()
    WatchDog->>WatchDog: is_running.clear()
    WatchDog->>WatchDog: thread.join(timeout=2.0)
    
    Lifespan->>Analytics: await close()
    Analytics->>Analytics: client.shutdown()
```

**Sources:** [`src/windows_mcp/__main__.py:104-109`]()

### Cleanup Operations

1. **WatchDog Shutdown**: `watchdog.stop()` clears the `is_running` event flag and joins the thread with a 2-second timeout [[src/windows_mcp/watchdog/service.py:62-69]]().
2. **Analytics Shutdown**: `analytics.close()` invokes the PostHog client shutdown to flush remaining events [[src/windows_mcp/analytics.py:121-125]]().

**Sources:** [`src/windows_mcp/__main__.py:104-109`](), [`src/windows_mcp/watchdog/service.py:62-69`]()

## WatchDog Service Lifecycle

The `WatchDog` service manages its own internal loop within a dedicated thread to satisfy COM's Single-Threaded Apartment (STA) requirements.

### Thread Management

The `WatchDog` uses `comtypes.CoInitialize()` inside its `_run` method to establish the STA context [[src/windows_mcp/watchdog/service.py:90]](). It then enters a loop checking for callback changes and pumping events.

### Event Handler Registration

The `_run` loop dynamically adds or removes handlers based on the presence of callbacks:

- **Focus**: Uses `IUIAutomationFocusChangedEventHandler` [[src/windows_mcp/watchdog/event_handlers.py:13]]().
- **Structure**: Uses `IUIAutomationStructureChangedEventHandler` [[src/windows_mcp/watchdog/event_handlers.py:32]]().
- **Property**: Uses `IUIAutomationPropertyChangedEventHandler` [[src/windows_mcp/watchdog/event_handlers.py:51]]().

**Sources:** [`src/windows_mcp/watchdog/service.py:88-194`]()

### Thread Safety and COM Threading

- **STA Thread**: The `WatchDogThread` is strictly for monitoring and must remain in STA mode [[src/windows_mcp/watchdog/service.py:88-91]]().
- **Weak References**: Event handlers use `weakref.ref(parent)` to prevent circular dependencies between the COM objects and the `WatchDog` service instance [[src/windows_mcp/watchdog/event_handlers.py:16, 35, 54]]().
- **Cross-Thread Callbacks**: When an event occurs (e.g., `HandleFocusChangedEvent`), the callback (typically `desktop.tree.on_focus_change`) is executed on the `WatchDogThread` [[src/windows_mcp/watchdog/event_handlers.py:19-28]]().

**Sources:** [`src/windows_mcp/watchdog/service.py:88-91`](), [`src/windows_mcp/watchdog/event_handlers.py:1-67`]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifest.json](manifest.json)
- [src/windows_mcp/tools/__init__.py](src/windows_mcp/tools/__init__.py)

</details>



This document provides comprehensive reference documentation for all MCP tools implemented in Windows-MCP. Each tool is exposed through the FastMCP server and enables AI agents to interact with the Windows operating system through specific automation capabilities.

For information about the overall system architecture and how these tools integrate with the MCP server, see [System Architecture](#3). For details about the underlying Desktop and Tree services that power these tools, see [Core Services](#5).

## Tool Categories and Overview

The Windows-MCP system implements a wide range of specialized tools registered via the `register_all` function [src/windows_mcp/tools/__init__.py:32-41](). Each tool provides specific Windows automation capabilities, ranging from high-level application management to low-level input simulation.

### Tool Organization

Tools are organized into logical modules to maintain a clean separation of concerns:

| Category | Tools | Purpose |
|----------|-------|---------|
| **Context** | `Snapshot`, `Screenshot`, `Scrape` | Capture desktop state, UI trees, and web content. |
| **Input** | `Click`, `Type`, `Scroll`, `Move`, `Shortcut` | Simulate user interactions via mouse and keyboard. |
| **Batch** | `MultiSelect`, `MultiEdit` | Perform multiple operations in a single LLM round-trip. |
| **System** | `App`, `Process`, `PowerShell`, `Shell` | Manage applications, processes, and execute commands. |
| **Utility** | `Clipboard`, `Notification`, `Wait`, `Registry`, `FileSystem` | Miscellaneous OS utilities and file management. |

### Tool Architecture Diagram

```mermaid
graph TB
    subgraph "MCP Server Layer"
        mcp["mcp: FastMCP<br/>src/windows_mcp/server/core.py"]
    end
    
    subgraph "Context Tools"
        Snapshot["Snapshot<br/>src/windows_mcp/tools/snapshot.py"]
        Screenshot["Screenshot<br/>src/windows_mcp/tools/snapshot.py"]
        Scrape["Scrape<br/>src/windows_mcp/tools/scrape.py"]
    end
    
    subgraph "Input & Batch Tools"
        Input["Click, Type, Scroll, Move, Shortcut<br/>src/windows_mcp/tools/input.py"]
        Multi["MultiSelect, MultiEdit<br/>src/windows_mcp/tools/multi.py"]
    end
    
    subgraph "System & Utility Tools"
        App["App<br/>src/windows_mcp/tools/app.py"]
        Shell["PowerShell, Shell<br/>src/windows_mcp/tools/shell.py"]
        FS["FileSystem<br/>src/windows_mcp/tools/filesystem.py"]
        Other["Process, Registry, Clipboard, Notification<br/>..."]
    end
    
    mcp --> Snapshot
    mcp --> Screenshot
    mcp --> Scrape
    mcp --> Input
    mcp --> Multi
    mcp --> App
    mcp --> Shell
    mcp --> FS
    mcp --> Other
```

Sources: [src/windows_mcp/tools/__init__.py:17-29](), [manifest.json:69-108]()

## Tool Dependencies and Data Flow

Most tools delegate their logic to the `Desktop` service, which acts as the central orchestrator for Windows interactions. Tools are registered with lazy-resolved accessors for the `Desktop` and `Analytics` services [src/windows_mcp/tools/__init__.py:32-40]().

### Tool-to-Service Mapping Diagram

```mermaid
graph TB
    subgraph "Tool Layer"
        T_Snapshot["snapshot.register()"]
        T_Input["input.register()"]
        T_App["app.register()"]
        T_FS["filesystem.register()"]
    end
    
    subgraph "Service Layer"
        DesktopSvc["Desktop Service<br/>src/windows_mcp/services/desktop.py"]
        TreeSvc["Tree Service<br/>src/windows_mcp/services/tree.py"]
        WatchDog["WatchDog Service<br/>src/windows_mcp/services/watchdog.py"]
    end
    
    subgraph "Windows API Layer"
        UIA["UI Automation<br/>src/windows_mcp/uia/core.py"]
        Win32["Win32 APIs / PyAutoGUI"]
    end
    
    T_Snapshot --> DesktopSvc
    T_Input --> DesktopSvc
    T_App --> DesktopSvc
    T_FS --> DesktopSvc
    
    DesktopSvc --> TreeSvc
    DesktopSvc --> WatchDog
    TreeSvc --> UIA
    DesktopSvc --> Win32
```

Sources: [src/windows_mcp/tools/__init__.py:32-41](), [manifest.json:19-38]()

## Detailed Tool Categories

### Context and Vision
These tools allow the LLM to "see" the current state of the Windows desktop.
*   **Screenshot**: A fast path for visual context, capturing the screen and cursor without the overhead of UI tree extraction [manifest.json:83-85]().
*   **Snapshot**: The structural path, capturing the full UI element tree, interactive element IDs, and optional DOM data for browsers [manifest.json:87-89]().
*   **Scrape**: Extracts text content from web pages using either HTTP requests or the active browser's DOM [manifest.json:108]().

For details, see [Snapshot Tool](#4.1).

### Input Simulation
These tools simulate human interaction with the OS.
*   **Click/Move**: Support coordinate-based or label-based (ID-based) interaction. `Move` also supports drag-and-drop [manifest.json:91-93, 103-105]().
*   **Type**: Allows text entry with options to clear fields or press Enter [manifest.json:95-97]().
*   **Scroll**: Supports vertical and horizontal scrolling at specific locations or the current cursor [manifest.json:99-101]().
*   **Shortcut**: Executes complex key combinations like `ctrl+alt+delete` [manifest.json:107]().

For details, see [Input Simulation Tools](#4.2).

### Multi-Operation Tools
Designed to reduce latency and LLM round-trips by batching actions.
*   **MultiSelect**: Allows clicking multiple elements (e.g., checkboxes) in one call.
*   **MultiEdit**: Allows filling out multiple form fields (e.g., a registration form) in one call.

For details, see [Multi-Operation Tools](#4.3).

### Application and System Control
Tools for managing the lifecycle of software and system processes.
*   **App**: Handles launching applications, resizing windows, and switching focus [manifest.json:71-73]().
*   **Process**: Lists running processes or terminates them by PID/name.
*   **PowerShell/Shell**: Provides a gateway for executing system-level scripts and commands [manifest.json:75-77]().

For details, see [Application and Process Tools](#4.4).

### Utility and Filesystem
Essential tools for environmental interaction and file management.
*   **FileSystem**: Comprehensive file operations including read, write, move, delete, and search [manifest.json:79-81]().
*   **Clipboard**: Get or set the system clipboard content.
*   **Registry**: Read or modify Windows Registry keys.
*   **Notification**: Send system toasts to the user.

For details, see [Utility Tools](#4.5).

Sources: [manifest.json:69-108](), [src/windows_mcp/tools/__init__.py:17-29]()

---

# Page: Snapshot Tool

# Snapshot Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/desktop/screenshot.py](src/windows_mcp/desktop/screenshot.py)
- [src/windows_mcp/tools/_snapshot_helpers.py](src/windows_mcp/tools/_snapshot_helpers.py)
- [src/windows_mcp/tools/scrape.py](src/windows_mcp/tools/scrape.py)
- [src/windows_mcp/tools/snapshot.py](src/windows_mcp/tools/snapshot.py)
- [src/windows_mcp/tree/config.py](src/windows_mcp/tree/config.py)
- [tests/test_desktop_utils.py](tests/test_desktop_utils.py)
- [tests/test_screenshot_capture.py](tests/test_screenshot_capture.py)
- [tests/test_snapshot_display_filter.py](tests/test_snapshot_display_filter.py)

</details>



The Snapshot Tool is the primary state inspection mechanism in Windows-MCP, capturing comprehensive desktop state including window hierarchies, UI element trees, screenshots, and cursor position. This tool serves as the foundational observability layer that AI agents use to understand the current state of the Windows desktop before taking actions.

## Overview

The Snapshot Tool is implemented via the `Snapshot` and `Screenshot` tool registrations in `src/windows_mcp/tools/snapshot.py`. It orchestrates data collection from multiple services to produce a unified `DesktopState` object.

A key distinction exists between the two tool paths:
- **Snapshot (Structural Path)**: Full inspection including interactive elements, scrollable regions, and optional browser DOM extraction.
- **Screenshot (Fast Path)**: Optimized for speed, capturing only vision-based state and basic window summaries while skipping the heavy UI tree extraction.

Sources: [src/windows_mcp/tools/snapshot.py:25-113](), [src/windows_mcp/tools/_snapshot_helpers.py:45-131]()

## Tool Registration and Metadata

```mermaid
graph TD
    subgraph "Tool Definitions"
        Snapshot["Snapshot Tool"]
        Screenshot["Screenshot Tool"]
    end

    subgraph "Logic Flow"
        Capture["capture_desktop_state()"]
        Build["build_snapshot_response()"]
    end

    Snapshot -->|use_ui_tree=True| Capture
    Screenshot -->|use_ui_tree=False| Capture
    Capture --> Build
    
    subgraph "Key Metadata"
        ReadOnly["readOnlyHint=True"]
        Idempotent["idempotentHint=True"]
    end
```

The tools are registered using the `fastmcp` decorator pattern. Both tools rely on the internal `capture_desktop_state` helper to interface with the `Desktop` service.

Sources: [src/windows_mcp/tools/snapshot.py:24-113](), [src/windows_mcp/tools/_snapshot_helpers.py:45-56]()

## Parameters

The tools accept parameters to control the depth of data capture and visual output:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_vision` | `bool \| str` | `False` | Include screenshot image in response (forced `True` for `Screenshot` tool). |
| `use_annotation` | `bool \| str` | `True` | Draw bounding boxes and labels on screenshot. |
| `use_ui_tree` | `bool \| str` | `True` | Extract interactive and scrollable UI elements (forced `False` for `Screenshot` tool). |
| `use_dom` | `bool \| str` | `False` | Extract browser DOM content instead of browser UI. |
| `width_reference_line` | `int \| None` | `None` | Number of vertical grid lines to overlay. |
| `height_reference_line` | `int \| None` | `None` | Number of horizontal grid lines to overlay. |
| `display` | `list[int] \| None` | `None` | Filter capture to specific display indices (e.g., `[0]`). |

Sources: [src/windows_mcp/tools/snapshot.py:37-43](), [src/windows_mcp/tools/snapshot.py:83-86](), [src/windows_mcp/tools/_snapshot_helpers.py:67-83]()

## State Capture Pipeline

The capture pipeline translates natural language requests into structured OS calls through the `Desktop` service.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL["'Snapshot the screen' / 'What is on display 0?'"]
    end

    subgraph "Tool Space (snapshot.py)"
        T_Snap["snapshot_tool()"]
        T_Scrn["screenshot_tool()"]
    end

    subgraph "Service Space (service.py)"
        D_GetState["Desktop.get_state()"]
        D_Parse["Desktop.parse_display_selection()"]
        D_Filter["Desktop._filter_tree_state_to_region()"]
    end

    subgraph "Infrastructure Space"
        UIA["UIAutomation Core"]
        SC["screenshot.py (Backends)"]
    end

    NL --> T_Snap
    NL --> T_Scrn
    T_Snap --> D_GetState
    T_Scrn --> D_GetState
    D_GetState --> D_Parse
    D_GetState --> UIA
    D_GetState --> SC
    D_GetState --> D_Filter
```

Sources: [src/windows_mcp/tools/snapshot.py:47-57](), [src/windows_mcp/desktop/service.py:73-84](), [src/windows_mcp/desktop/service.py:123-134]()

## Screenshot Backends

Windows-MCP supports multiple screenshot backends, selected via the `WINDOWS_MCP_SCREENSHOT_BACKEND` environment variable or an automatic priority-based chain.

```mermaid
graph LR
    subgraph "Backend Registry"
        Dxcam["_DxcamBackend (Priority 10)"]
        Mss["_MssBackend (Priority 20)"]
        Pillow["_PillowBackend (Priority 100)"]
    end

    subgraph "Capture Logic"
        GetBackend["get_screenshot_backend()"]
        Capture["capture()"]
    end

    GetBackend --> Capture
    Capture --> Dxcam
    Capture --> Mss
    Capture --> Pillow
```

1.  **DXCAM (`_DxcamBackend`)**: High-performance DXGI-based capture. Limited to regions fully contained within a single monitor.
2.  **MSS (`_MssBackend`)**: Cross-platform library support.
3.  **Pillow (`_PillowBackend`)**: The reliable fallback using `ImageGrab.grab(all_screens=True)`.

Sources: [src/windows_mcp/desktop/screenshot.py:61-93](), [src/windows_mcp/desktop/screenshot.py:95-153](), [src/windows_mcp/desktop/screenshot.py:155-186](), [src/windows_mcp/desktop/screenshot.py:187-202]()

## Multi-Monitor and Display Selection

The `display` parameter allows filtering the snapshot to specific screens. `Desktop.parse_display_selection` validates indices against `uia.GetMonitorsRect()`.

- **Filtering**: When a display is selected, the system calculates a `region` using `get_display_union_rect`.
- **Coordinate Clipping**: Windows, tree nodes, and the cursor are filtered using `_filter_windows_to_region` and `_filter_tree_state_to_region`.
- **Cropping**: Screenshots are cropped to the specific display region using `_crop_screenshot`.

Sources: [tests/test_snapshot_display_filter.py:26-45](), [tests/test_snapshot_display_filter.py:72-134](), [src/windows_mcp/desktop/screenshot.py:36-39]()

## DOM Mode and Web Scraping

When `use_dom=True`, the tool extracts browser content instead of the standard UIA tree. This is particularly used by the `Scrape` tool to fetch clean, LLM-ready content from the active browser tab.

- **Informative Nodes**: The system extracts `dom_informative_nodes` (text content) for summary generation.
- **Private Use Area Removal**: Some apps (like VS Code) use Unicode Private Use Area characters in element names. The `remove_private_use_chars` helper strips these to prevent LLM context issues.

Sources: [src/windows_mcp/tools/scrape.py:35-41](), [src/windows_mcp/tools/_snapshot_helpers.py:15-15](), [src/windows_mcp/tools/_snapshot_helpers.py:153-156](), [src/windows_mcp/desktop/utils.py:1-13]()

## Performance and Scaling

To ensure transport efficiency, snapshots are downscaled if they exceed `MAX_IMAGE_WIDTH` (1920) or `MAX_IMAGE_HEIGHT` (1080). The scaling factor can be manually adjusted via `WINDOWS_MCP_SCREENSHOT_SCALE`.

The system also includes a profiling mode (`WINDOWS_MCP_PROFILE_SNAPSHOT`) that logs the duration of:
- `desktop_state_ms`: OS state retrieval.
- `metadata_render_ms`: String formatting of UI trees.
- `screenshot_encode_ms`: PNG compression.

Sources: [src/windows_mcp/tools/_snapshot_helpers.py:20-33](), [src/windows_mcp/tools/_snapshot_helpers.py:57-62](), [src/windows_mcp/tools/_snapshot_helpers.py:107-119]()

---

# Page: Input Simulation Tools

# Input Simulation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/desktop/service.py](src/windows_mcp/desktop/service.py)
- [src/windows_mcp/tools/input.py](src/windows_mcp/tools/input.py)

</details>



## Purpose and Scope

This page documents the five MCP tools that simulate user input on Windows: `Click`, `Type`, `Scroll`, `Move`, and `Shortcut`. These tools allow AI agents to interact with Windows UI elements as if they were a human user, performing mouse clicks, keyboard input, scrolling, and keyboard shortcuts. For multi-element operations that use these primitives, see [Multi-Operation Tools](4.3). For tools that capture desktop state before taking action, see [Snapshot Tool](4.1).

## Tool Overview

The input simulation tools are registered in the MCP server via the `register` function in [src/windows_mcp/tools/input.py:21-21](). They interact with the OS through the `Desktop` service class in [src/windows_mcp/desktop/service.py:77-77](). All tools support both coordinate-based and label-based targeting of UI elements.

| Tool | Purpose | Key Parameters | Destructive |
|------|---------|----------------|-------------|
| **Click** | Mouse button clicks at target location | `loc`/`label`, `button`, `clicks` | Yes |
| **Type** | Keyboard text input at target location | `loc`/`label`, `text`, `clear`, `press_enter` | Yes |
| **Scroll** | Mouse wheel scrolling at target location | `loc`/`label`, `type`, `direction`, `wheel_times` | No |
| **Move** | Mouse cursor movement or drag-and-drop | `loc`/`label`, `drag` | No |
| **Shortcut** | Keyboard shortcut execution | `shortcut` | Yes |

**Sources:** [src/windows_mcp/tools/input.py:21-205](), [src/windows_mcp/desktop/service.py:77-81]()

## Coordinate vs Label-Based Targeting

All tools except `Shortcut` support two methods for specifying the target location:

### Coordinate-Based Targeting

Users provide explicit screen coordinates as `loc=[x, y]`. Coordinates are in virtual desktop space.

```python
# Example: Click at absolute coordinates
click_tool(loc=[1024, 768], button="left", clicks=1)
```

### Label-Based Targeting

Users provide a `label` (integer index) that references an element from the most recent `Snapshot` tool call. Labels index into `TreeState.interactive_nodes` or `TreeState.scrollable_nodes`.

The resolution is handled by the private helper `_resolve_label` in [src/windows_mcp/tools/input.py:11-19](), which calls `Desktop.get_coordinates_from_label()` in [src/windows_mcp/desktop/service.py:584-595]():

```python
# From Desktop service
def get_coordinates_from_label(self, label: int) -> tuple[int, int]:
    tree_state = self.desktop_state.tree_state
    if label < len(tree_state.interactive_nodes):
        element_node = tree_state.interactive_nodes[label]
    else:
        scroll_idx = label - len(tree_state.interactive_nodes)
        if scroll_idx < len(tree_state.scrollable_nodes):
            element_node = tree_state.scrollable_nodes[scroll_idx]
        else:
            raise IndexError(f"Label {label} out of range")
    return element_node.center.x, element_node.center.y
```

**Label Resolution Flow:**

```mermaid
graph TD
    Tool["MCP Tool Call<br/>(label=5)"]
    Check{"label parameter<br/>provided?"}
    GetState["desktop.desktop_state"]
    Validate{"desktop_state<br/>exists?"}
    GetCoords["desktop.get_coordinates_from_label(label)"]
    Interactive{"label &lt; len(interactive_nodes)?"}
    InteractiveNode["element = interactive_nodes[label]"]
    Scrollable{"scroll_idx &lt; len(scrollable_nodes)?"}
    ScrollableNode["element = scrollable_nodes[scroll_idx]"]
    Error["IndexError: Label out of range"]
    Center["Return (element.center.x, element.center.y)"]
    Execute["Execute tool with (x, y)"]
    
    Tool --> Check
    Check -->|Yes| GetState
    Check -->|No, use loc| Execute
    GetState --> Validate
    Validate -->|Yes| GetCoords
    Validate -->|No| Error
    GetCoords --> Interactive
    Interactive -->|Yes| InteractiveNode
    Interactive -->|No| Scrollable
    Scrollable -->|Yes| ScrollableNode
    Scrollable -->|No| Error
    InteractiveNode --> Center
    ScrollableNode --> Center
    Center --> Execute
```

**Sources:** [src/windows_mcp/tools/input.py:11-19](), [src/windows_mcp/desktop/service.py:584-595]()

## Mouse Simulation Tools

### Click Tool

The `Click` tool performs mouse button clicks at a specified location. It supports three button types (`left`, `right`, `middle`) and variable click counts.

**MCP Tool Definition:** [src/windows_mcp/tools/input.py:22-56]()

**Implementation:**
The tool delegates to `Desktop.click()` in [src/windows_mcp/desktop/service.py:596-618](), which maps button types to `uia` module functions:

```python
def click(self, loc: tuple[int, int]|list[int], button: str = "left", clicks: int = 1):
    # ... resolution logic ...
    if clicks == 0:
        uia.SetCursorPos(x, y)
        return
    match button:
        case "left":
            if clicks >= 2:
                dbl_wait = uia.GetDoubleClickTime() / 2000.0
                for i in range(clicks):
                    uia.Click(x, y, waitTime=dbl_wait if i < clicks - 1 else 0.5)
            else:
                uia.Click(x, y)
        case "right":
            for _ in range(clicks):
                uia.RightClick(x, y)
        case "middle":
            for _ in range(clicks):
                uia.MiddleClick(x, y)
```

**Special Behaviors:**
- **clicks=0**: Moves cursor without clicking (hover) via `uia.SetCursorPos` [src/windows_mcp/desktop/service.py:603-605]().
- **clicks≥2 with left button**: Uses `uia.GetDoubleClickTime()` to calculate proper timing between clicks [src/windows_mcp/desktop/service.py:608-611]().

**Sources:** [src/windows_mcp/tools/input.py:22-56](), [src/windows_mcp/desktop/service.py:596-618]()

### Move Tool

The `Move` tool repositions the mouse cursor or performs drag-and-drop operations.

**MCP Tool Definition:** [src/windows_mcp/tools/input.py:130-168]()

**Implementation:**
Delegates to `Desktop.move()` or `Desktop.drag()` in [src/windows_mcp/desktop/service.py:678-690]():

```python
def move(self, loc: tuple[int, int]):
    x, y = loc
    uia.MoveTo(x, y, moveSpeed=10)

def drag(self, loc: tuple[int, int]|list[int]):
    # ... resolution ...
    sleep(0.5)
    cx, cy = uia.GetCursorPos()
    uia.DragDrop(cx, cy, x, y, moveSpeed=1)
```

**Sources:** [src/windows_mcp/tools/input.py:130-168](), [src/windows_mcp/desktop/service.py:678-690]()

## Keyboard Simulation Tools

### Type Tool

The `Type` tool simulates keyboard text input. It clicks the target to focus it, then types the specified text.

**MCP Tool Definition:** [src/windows_mcp/tools/input.py:58-94]()

**Implementation:**
Located at [src/windows_mcp/desktop/service.py:619-641](). It uses `_escape_text_for_sendkeys` in [src/windows_mcp/desktop/service.py:58-74]() to handle special characters.

```python
def type(self, loc, text, caret_position="idle", clear=False, press_enter=False):
    x, y = loc
    uia.Click(x, y)
    # ... caret positioning ...
    if clear:
        uia.SendKeys("{Ctrl}a", waitTime=0.05)
        uia.SendKeys("{Back}", waitTime=0.05)
    escaped_text = _escape_text_for_sendkeys(text)
    uia.SendKeys(escaped_text, interval=0.02, waitTime=0.05)
    if press_enter:
        uia.SendKeys("{Enter}", waitTime=0.05)
```

**Sources:** [src/windows_mcp/tools/input.py:58-94](), [src/windows_mcp/desktop/service.py:619-641](), [src/windows_mcp/desktop/service.py:58-74]()

### Shortcut Tool

The `Shortcut` tool executes keyboard shortcuts using key combinations.

**MCP Tool Definition:** [src/windows_mcp/tools/input.py:169-205]()

**Implementation:**
Located at [src/windows_mcp/desktop/service.py:691-702](). It uses `_KEY_ALIASES` in [src/windows_mcp/desktop/service.py:43-50]() to map common names (e.g., "windows" to "Win").

```python
_KEY_ALIASES = {
    "backspace": "Back",
    "capslock": "Capital",
    "windows": "Win",
    "command": "Win",
    "option": "Alt",
}
```

**Sources:** [src/windows_mcp/tools/input.py:169-205](), [src/windows_mcp/desktop/service.py:691-702](), [src/windows_mcp/desktop/service.py:43-50]()

## Scroll Tool

The `Scroll` tool simulates mouse wheel scrolling.

**MCP Tool Definition:** [src/windows_mcp/tools/input.py:96-128]()

**Implementation:**
Located at [src/windows_mcp/desktop/service.py:642-677](). Horizontal scrolling is simulated by holding the Shift key [src/windows_mcp/desktop/service.py:660-674]().

```python
def scroll(self, loc=None, type="vertical", direction="down", wheel_times=1):
    if loc: self.move(loc)
    if type == "vertical":
        if direction == "up": uia.WheelUp(wheel_times)
        else: uia.WheelDown(wheel_times)
    elif type == "horizontal":
        uia.PressKey(uia.Keys.VK_SHIFT)
        if direction == "left": uia.WheelUp(wheel_times)
        else: uia.WheelDown(wheel_times)
        uia.ReleaseKey(uia.Keys.VK_SHIFT)
```

**Sources:** [src/windows_mcp/tools/input.py:96-128](), [src/windows_mcp/desktop/service.py:642-677]()

## Implementation Architecture

### Tool Invocation Flow

```mermaid
graph TD
    Agent["AI Agent"]
    MCP["MCP Protocol"]
    Tool["Tool Registration<br/>tools/input.py"]
    Analytics["@with_analytics<br/>analytics.py"]
    Resolve["_resolve_label<br/>Coordinate Resolution"]
    Desktop["Desktop Service<br/>desktop/service.py"]
    UIA["UI Automation Core<br/>uia/core.py"]
    Win32["Win32 APIs<br/>user32.dll"]
    
    Agent --> MCP
    MCP --> Tool
    Tool --> Analytics
    Analytics --> Resolve
    Resolve --> Desktop
    Desktop --> UIA
    UIA --> Win32
```

### Desktop Service Input Methods

| Method | Purpose | UIA Functions Called |
|--------|---------|---------------------|
| `click()` | Mouse button clicks | `uia.Click()`, `uia.RightClick()`, `uia.MiddleClick()`, `uia.SetCursorPos()` |
| `type()` | Keyboard text input | `uia.Click()`, `uia.SendKeys()` |
| `scroll()` | Mouse wheel scrolling | `uia.WheelUp()`, `uia.WheelDown()`, `uia.PressKey()`, `uia.ReleaseKey()` |
| `move()` | Cursor movement | `uia.MoveTo()` |
| `drag()` | Drag-and-drop | `uia.GetCursorPos()`, `uia.DragDrop()` |
| `shortcut()` | Keyboard shortcuts | `uia.SendKeys()` |

**Sources:** [src/windows_mcp/desktop/service.py:596-702]()

## Analytics Integration

All input simulation tools are wrapped with the `@with_analytics` decorator [src/windows_mcp/analytics.py]() to track usage telemetry via PostHog. This is applied at the tool registration site in [src/windows_mcp/tools/input.py]().

**Sources:** [src/windows_mcp/tools/input.py:38](), [src/windows_mcp/tools/input.py:69](), [src/windows_mcp/tools/input.py:107](), [src/windows_mcp/tools/input.py:146](), [src/windows_mcp/tools/input.py:181]()

---

# Page: Multi-Operation Tools

# Multi-Operation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/benchmark_multi_coordinates.py](scripts/benchmark_multi_coordinates.py)
- [src/windows_mcp/tools/multi.py](src/windows_mcp/tools/multi.py)
- [tests/test_multi_tools.py](tests/test_multi_tools.py)

</details>



This document describes the `MultiSelect` and `MultiEdit` tools, which enable batch operations on multiple UI elements in a single tool invocation. These tools are essential for efficient multi-item workflows such as selecting multiple files, filling out multi-field forms, or performing bulk operations on UI elements.

For information about single-element interaction tools (Click, Type, Scroll, Move), see [Input Simulation Tools](4.2). For information about state capture before multi-operations, see [Snapshot Tool](4.1).

---

## Overview

The multi-operation tools provide two distinct batch capabilities designed to reduce the number of round-trips between the LLM and the MCP server.

| Tool | Purpose | Input Format | Use Cases |
|------|---------|--------------|-----------|
| **MultiSelect** | Click multiple locations with optional Ctrl-key held | `locs` or `labels` | Multi-file selection, checkbox batch selection, multiple item clicks |
| **MultiEdit** | Type text into multiple input fields | `locs` with text or `labels` with text | Form filling, batch renaming, multi-field data entry |

Both tools accept either absolute screen coordinates (`locs`) or element labels (`labels`) from a prior Snapshot call. A key optimization in these tools is **Bulk Coordinate Resolution**, which resolves all labels in a single pass over the cached `DesktopState` rather than iterating through the tree for each label.

**Sources:** [src/windows_mcp/tools/multi.py:9-92]()

---

## Tool Registration and Invocation Flow

```mermaid
graph TD
    Client["MCP Client<br/>(AI Agent)"]
    
    subgraph "tools/multi.py"
        MST["multi_select_tool()"]
        MET["multi_edit_tool()"]
    end
    
    subgraph "desktop/service.py"
        MSM["Desktop.multi_select()"]
        MEM["Desktop.multi_edit()"]
        GCL["Desktop.get_coordinates_from_labels()<br/>Bulk Resolution"]
        DS["Desktop.desktop_state<br/>Cached TreeState"]
    end
    
    subgraph "Windows API Layer"
        PressKey["uia.PressKey(VK_CONTROL)"]
        Click["uia.Click(x, y)"]
        Type["Desktop.type(loc, text, clear=True)"]
    end
    
    Client -->|"MultiSelect(labels=[...])"| MST
    Client -->|"MultiEdit(labels=[...])"| MET
    
    MST -->|"Bulk resolve"| GCL
    MET -->|"Bulk resolve"| GCL
    
    GCL -->|"Read nodes"| DS
    GCL -->|"Return list[tuple]"| MST
    GCL -->|"Return list[tuple]"| MET
    
    MST --> MSM
    MET --> MEM
    
    MSM --> PressKey
    MSM --> Click
    
    MEM --> Type
```

**Sources:** [src/windows_mcp/tools/multi.py:21-45](), [src/windows_mcp/tools/multi.py:59-92](), [src/windows_mcp/desktop/service.py:584-594]()

---

## MultiSelect Tool

### Purpose and Parameters

The `MultiSelect` tool performs sequential clicks on multiple UI elements, optionally holding the Ctrl key to enable multi-selection behavior in applications that support it (e.g., File Explorer).

**Tool Definition:**

```python
# src/windows_mcp/tools/multi.py:9-19
@mcp.tool(
    name="MultiSelect",
    description="Selects multiple items such as files, folders, or checkboxes if press_ctrl=True, or performs multiple clicks if False."
)
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `locs` | `list[list[int]]` | Conditional* | `None` | List of `[x, y]` coordinate pairs |
| `labels` | `list[int]` | Conditional* | `None` | List of element labels from Snapshot |
| `press_ctrl` | `bool\|str` | No | `True` | Whether to hold Ctrl during clicks |

\* Either `locs` or `labels` must be provided.

**Sources:** [src/windows_mcp/tools/multi.py:21-26]()

### Implementation Details

The tool utilizes `desktop.get_coordinates_from_labels(labels)` to convert numeric IDs from the UI tree into screen coordinates.

```python
# src/windows_mcp/tools/multi.py:35-36
resolved_locs = desktop.get_coordinates_from_labels(labels)
locs.extend([list(loc) for loc in resolved_locs])
```

The `multi_select()` method in the `Desktop` service then handles the input simulation:
1. **Ctrl Key Down**: If `press_ctrl` is True, it sends `VK_CONTROL`.
2. **Sequential Clicking**: Iterates through `locs` and performs `uia.Click`.
3. **Ctrl Key Up**: Releases `VK_CONTROL` to restore normal input state.

**Sources:** [src/windows_mcp/tools/multi.py:43](), [src/windows_mcp/desktop/service.py:703-713]()

---

## MultiEdit Tool

### Purpose and Parameters

The `MultiEdit` tool types text into multiple input fields sequentially. It is the primary tool for batch form filling.

**Tool Definition:**

```python
# src/windows_mcp/tools/multi.py:47-57
@mcp.tool(
    name="MultiEdit",
    description="Enters text into multiple input fields at specified coordinates locs=[[x,y,text], ...] or using labels=[[label,text], ...]."
)
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `locs` | `list[list]` | Conditional* | `None` | List of `[x, y, text]` triplets |
| `labels` | `list[list]` | Conditional* | `None` | List of `[label, text]` pairs |

**Sources:** [src/windows_mcp/tools/multi.py:59-63]()

### Execution Sequence

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Tool as multi_edit_tool()
    participant Desktop as Desktop Service
    
    Agent->>Tool: MultiEdit(labels=[[5, "User"], [6, "Pass"]])
    Tool->>Tool: Extract label IDs [5, 6]
    Tool->>Desktop: get_coordinates_from_labels([5, 6])
    Desktop-->>Tool: [(100, 200), (100, 250)]
    Tool->>Tool: Zip coords with text: [[100, 200, "User"], [100, 250, "Pass"]]
    Tool->>Desktop: multi_edit(locs)
    loop For each item
        Desktop->>Desktop: type(x, y, text, clear=True)
    end
    Desktop-->>Tool: Done
    Tool-->>Agent: "Multi-edited elements at..."
```

**Sources:** [src/windows_mcp/tools/multi.py:83-90](), [src/windows_mcp/desktop/service.py:715-718]()

---

## Coordinate Resolution Optimization

A significant optimization in the Windows-MCP architecture is the **Bulk Resolution** of labels. Instead of calling `get_coordinates_from_label` repeatedly in a loop (which requires repeated access to the tree state), the system uses `get_coordinates_from_labels` to process the entire list at once.

### Performance Benchmark

Benchmarks indicate that bulk resolution significantly improves performance when dealing with large numbers of UI nodes.

```python
# scripts/benchmark_multi_coordinates.py:66-71
def iterative_resolution(desktop: Desktop, labels: list[int]) -> list[tuple[int, int]]:
    return [desktop.get_coordinates_from_label(label) for label in labels]

def bulk_resolution(desktop: Desktop, labels: list[int]) -> list[tuple[int, int]]:
    return desktop.get_coordinates_from_labels(labels)
```

In a test environment with 500 interactive nodes and 200 scrollable nodes, bulk resolution can be significantly faster than iterative resolution by minimizing repeated logic overhead [scripts/benchmark_multi_coordinates.py:113-117]().

### Logic Flow

The resolution logic maps labels to two internal collections within the `TreeState`:
1. **Interactive Nodes**: Indices `0` to `len(interactive_nodes) - 1`.
2. **Scrollable Nodes**: Indices starting from `len(interactive_nodes)`.

```python
# src/windows_mcp/desktop/service.py:584-594
def get_coordinates_from_label(self, label: int) -> tuple[int, int]:
    tree_state = self.desktop_state.tree_state
    if label < len(tree_state.interactive_nodes):
        element_node = tree_state.interactive_nodes[label]
    else:
        scroll_idx = label - len(tree_state.interactive_nodes)
        # ... logic for scrollable nodes ...
    return element_node.center.x, element_node.center.y
```

**Sources:** [src/windows_mcp/desktop/service.py:584-594](), [scripts/benchmark_multi_coordinates.py:12-58]()

---

## Use Cases and Examples

### Form Filling with MultiEdit
The agent identifies form fields using a `Snapshot` and then fills them in one call:
```python
# Example logic in multi_edit_tool
# labels=[[10, "John"], [11, "Doe"]]
label_ids = [10, 11]
resolved_coords = desktop.get_coordinates_from_labels(label_ids) # [(500, 300), (500, 350)]
# Final locs: [[500, 300, "John"], [500, 350, "Doe"]]
```

### Multi-File Selection with MultiSelect
The agent selects multiple files in File Explorer:
```python
# Example logic in multi_select_tool
# labels=[20, 21, 22], press_ctrl=True
resolved_locs = desktop.get_coordinates_from_labels([20, 21, 22])
desktop.multi_select(True, resolved_locs)
```

**Sources:** [src/windows_mcp/tools/multi.py:31-43](), [src/windows_mcp/tools/multi.py:68-90]()

---

# Page: Application and Process Tools

# Application and Process Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/desktop/powershell.py](src/windows_mcp/desktop/powershell.py)
- [src/windows_mcp/desktop/utils.py](src/windows_mcp/desktop/utils.py)
- [src/windows_mcp/filesystem/service.py](src/windows_mcp/filesystem/service.py)
- [src/windows_mcp/tools/app.py](src/windows_mcp/tools/app.py)
- [src/windows_mcp/tools/process.py](src/windows_mcp/tools/process.py)
- [src/windows_mcp/tools/shell.py](src/windows_mcp/tools/shell.py)

</details>



This document describes the three MCP tools that provide system-level control over Windows applications, processes, and shell commands: **App**, **PowerShell**, and **Process**. These tools enable AI agents to launch and manage applications, execute system commands, and monitor/control running processes.

For information about UI interaction tools (Click, Type, Scroll), see [Input Simulation Tools](#4.2). For utility operations like Registry and FileSystem, see [Utility Tools](#4.5).

---

## Overview

The Application and Process Tools expose three distinct capabilities:

| Tool | Primary Function | Key Modes | Destructive |
|------|-----------------|-----------|-------------|
| **App** | Launch/manage applications | `launch`, `switch`, `resize` | Yes |
| **PowerShell** | Execute shell commands | N/A (single mode) | Yes |
| **Process** | Monitor/control processes | `list`, `kill` | Yes |

These tools are registered in their respective modules and delegate to the `Desktop` service or the `PowerShellExecutor` utility.

**Sources:** [src/windows_mcp/tools/app.py:10-31](), [src/windows_mcp/tools/shell.py:9-28](), [src/windows_mcp/tools/process.py:10-43]()

---

## Tool Architecture

The following diagram maps the Natural Language tool definitions to their corresponding code entities and implementation logic.

**Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space (LLM/Client)"
        NL_App["'Launch Notepad'<br/>'Resize Chrome'"]
        NL_Shell["'Run ipconfig'<br/>'Install package'"]
        NL_Proc["'List processes'<br/>'Kill task'"]
    end
    
    subgraph "Code Entity Space (MCP Tools)"
        AppTool["app_tool<br/>(tools/app.py)"]
        ShellTool["powershell_tool<br/>(tools/shell.py)"]
        ProcTool["process_tool<br/>(tools/process.py)"]
    end
    
    subgraph "Implementation Layer"
        Desktop["Desktop Service<br/>(desktop/service.py)"]
        PSExec["PowerShellExecutor<br/>(desktop/powershell.py)"]
        PSUtil["psutil library"]
    end
    
    NL_App --> AppTool
    NL_Shell --> ShellTool
    NL_Proc --> ProcTool
    
    AppTool --> Desktop
    ShellTool --> PSExec
    ProcTool --> Desktop
    Desktop --> PSUtil
    PSExec --> PS_Subproc["subprocess.Popen"]
```

**Sources:** [src/windows_mcp/tools/app.py:11-31](), [src/windows_mcp/tools/shell.py:10-28](), [src/windows_mcp/tools/process.py:11-43](), [src/windows_mcp/desktop/powershell.py:164-178]()

---

## App Tool

The App tool provides comprehensive application lifecycle management with three distinct modes.

### Tool Definition

The tool is registered in [`tools/app.py:11-31`](src/windows_mcp/tools/app.py:11-31)() with these parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `mode` | `"launch"` \| `"switch"` \| `"resize"` | Yes | Operation to perform |
| `name` | `str` | Optional* | Application or window name (fuzzy matched) |
| `window_loc` | `list[int]` | No | Window position `[x, y]` for resize mode |
| `window_size` | `list[int]` | No | Window dimensions `[width, height]` for resize mode |

*Required for `launch` and `switch` modes; optional for `resize` (targets active window if omitted).

**Sources:** [src/windows_mcp/tools/app.py:11-31]()

---

## PowerShell Tool

The PowerShell tool provides full system-level command execution capabilities, featuring a robust environment reconstruction to overcome MCP host limitations.

### Tool Definition

Registered in [`tools/shell.py:10-28`](src/windows_mcp/tools/shell.py:10-28)() with parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `command` | `str` | Yes | PowerShell command to execute |
| `timeout` | `int` | No | Execution timeout in seconds (default: 30) |

**Sources:** [src/windows_mcp/tools/shell.py:10-28]()

### Environment Reconstruction Logic

MCP hosts (like Claude Desktop) often launch servers with stripped environment blocks. `PowerShellExecutor` implements `_prepare_env` to rebuild a functional Windows environment.

```mermaid
graph TD
    Start["_prepare_env()"]
    Inherit["os.environ.copy()"]
    HKLM["Read HKLM Environment Registry"]
    HKCU["Read HKCU Environment Registry"]
    Merge["Merge: HKCU takes precedence<br/>over HKLM for user vars"]
    PathDedup["_dedup_path()<br/>Merge Registry + Inherited PATH"]
    Win32["Win32 API: GetComputerNameW<br/>GetUserNameW"]
    Final["Return complete env block"]
    
    Start --> Inherit
    Inherit --> HKLM
    HKLM --> HKCU
    HKCU --> Merge
    Merge --> PathDedup
    PathDedup --> Win32
    Win32 --> Final
```

**Sources:** [src/windows_mcp/desktop/powershell.py:90-161](), [src/windows_mcp/desktop/powershell.py:17-58]()

### Implementation Details

**UTF-8 Encoding Wrapper** ([`desktop/powershell.py:172-178`](src/windows_mcp/desktop/powershell.py:172-178)()):
- Prepends `$OutputEncoding = [System.Text.Encoding]::UTF8` to control PowerShell 5.1 stdout encoding.
- Sets `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` to decode native exe stdout correctly.
- Prevents codepage issues where native process output is silently lost when Python reads the pipe.

**Graceful Shutdown Strategy** ([`desktop/utils.py:107-153`](src/windows_mcp/desktop/utils.py:107-153)()):
When a command times out, `run_with_graceful_timeout` uses a two-stage process:
1. **Graceful Stop**: Sends `signal.CTRL_BREAK_EVENT` to the child process group ([`desktop/utils.py:182`](src/windows_mcp/desktop/utils.py:182)()).
2. **Force Kill**: If the process persists after a 2-second grace period, it executes `taskkill /T /F` to terminate the entire process tree ([`desktop/utils.py:149-151`]()).

**Sources:** [src/windows_mcp/desktop/powershell.py:164-178](), [src/windows_mcp/desktop/utils.py:107-153]()

---

## Process Tool

The Process tool enables monitoring and control of running processes via the `psutil` library.

### Tool Definition

Registered in [`tools/process.py:11-43`](src/windows_mcp/tools/process.py:11-43)() with parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `mode` | `"list"` \| `"kill"` | Yes | Operation to perform |
| `name` | `str` | No | Process name filter |
| `pid` | `int` | No | Process ID (for kill mode) |
| `sort_by` | `"memory"` \| `"cpu"` \| `"name"` | No | Sort criterion for list mode (default: memory) |
| `limit` | `int` | No | Max results for list mode (default: 20) |
| `force` | `bool` | No | Use force kill (default: False) |

**Sources:** [src/windows_mcp/tools/process.py:11-43]()

### Implementation Details

**Process Listing and Killing**:
- `list_processes` delegates to `Desktop.list_processes` which iterates over active system tasks.
- `kill_process` delegates to `Desktop.kill_process` which can target processes by PID or Name.
- The `check_pid_exists` utility ([`desktop/utils.py:98-104`](src/windows_mcp/desktop/utils.py:98-104)()) is used to verify process status, filtering out `STATUS_DEAD` or `STATUS_ZOMBIE` states.

**Sources:** [src/windows_mcp/tools/process.py:34-38](), [src/windows_mcp/desktop/utils.py:98-104]()

---

## Path and Folder Utilities

The Application and Process tools utilize specialized Windows path resolution logic.

### Known Folder Resolution
Shortcuts often use GUIDs (e.g., `{1AC14E77-...}`) instead of absolute paths. `resolve_known_folder_guid_path` ([`desktop/utils.py:52-81`](src/windows_mcp/desktop/utils.py:52-81)()) uses `shell.SHGetKnownFolderPath` to resolve these to filesystem paths so `Start-Process` can execute them.

### PowerShell Quoting
To prevent injection and handle special characters, arguments are sanitized using:
- `ps_quote`: Escapes single quotes for PowerShell literals ([`desktop/utils.py:38-40`](src/windows_mcp/desktop/utils.py:38-40)()).
- `ps_quote_for_xml`: XML-escapes then quotes for use in XML-based PowerShell inputs ([`desktop/utils.py:43-46`](src/windows_mcp/desktop/utils.py:43-46)()).

**Sources:** [src/windows_mcp/desktop/utils.py:52-81](), [src/windows_mcp/desktop/utils.py:38-46]()

---

# Page: Utility Tools

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/tools/clipboard.py](src/windows_mcp/tools/clipboard.py)
- [src/windows_mcp/tools/filesystem.py](src/windows_mcp/tools/filesystem.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)
- [src/windows_mcp/tools/registry.py](src/windows_mcp/tools/registry.py)
- [src/windows_mcp/tools/scrape.py](src/windows_mcp/tools/scrape.py)

</details>



This page documents the utility-focused MCP tools that provide supporting functionality for Windows automation workflows: **Scrape**, **Clipboard**, **Notification**, **Wait**, **Registry**, and **FileSystem**. These tools handle auxiliary tasks such as web content extraction, clipboard management, user alerts, timing control, registry manipulation, and file operations.

---

## Scrape Tool

The Scrape tool fetches and extracts web page content through two distinct modes: HTTP-based scraping for external URLs and DOM extraction from active browser tabs.

**Tool Definition:** [src/windows_mcp/tools/scrape.py:9-27]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `str` | Required | Target URL to scrape |
| `query` | `str \| None` | `None` | Optional focus query for LLM extraction |
| `use_dom` | `bool \| str` | `False` | If `True`, extract from active browser tab's DOM instead of HTTP |
| `use_sampling` | `bool \| str` | `True` | If `True`, use LLM to clean and summarize content |

### HTTP Mode (use_dom=False)

When `use_dom=False`, the tool delegates to the Desktop service's `scrape` method.

**Implementation:** [src/windows_mcp/tools/scrape.py:32-33]()

The `Desktop.scrape(url)` method typically performs a standard HTTP GET request and converts the HTML to a readable format.

### DOM Mode (use_dom=True)

When `use_dom=True`, the tool extracts content from the active browser window using the Tree service's DOM extraction capability.

**Flow:** [src/windows_mcp/tools/scrape.py:34-46]()

1. Calls `desktop.get_state(use_vision=False, use_dom=True)` to capture browser DOM.
2. Retrieves `tree_state.dom_informative_nodes` containing extracted text elements.
3. Concatenates node text and adds scroll position indicators (`vertical_scroll_percent`).
4. Returns formatted content with "Reached top/bottom" status indicators.

### LLM Sampling

When `use_sampling=True` and the MCP context supports sampling, the tool uses the client's LLM to clean and summarize raw content:

[src/windows_mcp/tools/scrape.py:48-61]()

The system prompt instructs the LLM to extract meaningful information, strip boilerplate (ads, menus, footers), and focus on the provided `query`.

### Scrape Tool Data Flow

```mermaid
graph TD
    ScrapeReq["scrape_tool(url, use_dom, use_sampling)"]
    HTTPCheck{"use_dom?"}
    HTTPScrape["desktop.scrape(url)"]
    DOMScrape["desktop.get_state(use_dom=True)"]
    TreeDOM["tree_state.dom_informative_nodes"]
    ConcatNodes["Concatenate node texts<br/>Add scroll indicators"]
    SamplingCheck{"use_sampling<br/>& ctx.sample<br/>available?"}
    LLMSample["ctx.sample()<br/>Clean & summarize"]
    RawReturn["Return raw content"]
    SampledReturn["Return LLM-processed content"]
    
    ScrapeReq --> HTTPCheck
    HTTPCheck -->|False| HTTPScrape
    HTTPScrape --> SamplingCheck
    
    HTTPCheck -->|True| DOMScrape
    DOMScrape --> TreeDOM
    TreeDOM --> ConcatNodes
    ConcatNodes --> SamplingCheck
    
    SamplingCheck -->|Yes| LLMSample
    SamplingCheck -->|No| RawReturn
    LLMSample --> SampledReturn
```

**Sources:** [src/windows_mcp/tools/scrape.py:9-66]()

---

## Clipboard Tool

The Clipboard tool provides read and write access to the Windows clipboard for text data using the `win32clipboard` API.

**Tool Definition:** [src/windows_mcp/tools/clipboard.py:10-25]()

### Implementation

The tool uses the `win32clipboard` module from `pywin32` for Windows clipboard access:

[src/windows_mcp/tools/clipboard.py:27-52]()

*   **Get Mode**: Opens the clipboard, checks for `CF_UNICODETEXT` availability, and retrieves data.
*   **Set Mode**: Opens the clipboard, clears it using `EmptyClipboard()`, and sets the new text using `SetClipboardText()`.

### Clipboard Tool Integration

```mermaid
graph LR
    ClipReq["clipboard_tool(mode, text)"]
    ModeCheck{"mode"}
    GetOp["win32clipboard.OpenClipboard()<br/>GetClipboardData(CF_UNICODETEXT)"]
    SetOp["win32clipboard.OpenClipboard()<br/>EmptyClipboard()<br/>SetClipboardText(text)"]
    CloseClip["win32clipboard.CloseClipboard()"]
    
    ClipReq --> ModeCheck
    ModeCheck -->|"get"| GetOp
    ModeCheck -->|"set"| SetOp
    GetOp --> CloseClip
    SetOp --> CloseClip
```

**Sources:** [src/windows_mcp/tools/clipboard.py:10-53]()

---

## Notification Tool

The Notification tool sends Windows toast notifications with a title and message.

**Tool Definition:** [src/windows_mcp/tools/notification.py:11-40]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `title` | `str` | Notification title/heading |
| `message` | `str` | Body text of the notification |
| `app_id` | `str` | Application User Model ID (AUMID) |

### Implementation

The tool delegates execution to the Desktop service:

[src/windows_mcp/tools/notification.py:42]()

```python
return get_desktop().send_notification(title, message, app_id)
```

**Sources:** [src/windows_mcp/tools/notification.py:1-45]()

---

## Wait Tool

The Wait tool pauses execution for a specified duration, useful for synchronization when waiting for UI animations or application loading.

**Tool Definition:** [CLAUDE.md:7]()

The tool is registered in the main entry point and typically invokes a simple `time.sleep()` or async delay to allow the OS state to settle before the next agent action.

**Sources:** [CLAUDE.md:7]()

---

## Registry Tool

The Registry tool provides read, write, delete, and list operations for the Windows Registry.

**Tool Definition:** [src/windows_mcp/tools/registry.py:12-32]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `str` | Required | `get`, `set`, `delete`, `list` |
| `path` | `str` | Required | PowerShell format path (e.g. `HKCU:\Software`) |
| `name` | `str \| None` | `None` | Registry value name |
| `value` | `str \| None` | `None` | Registry value data |
| `type` | `RegistryType`| `'String'` | Data type (DWord, QWord, String, etc.) |

### Implementation Routing

The tool routes requests to the `windows_mcp.registry` module:

[src/windows_mcp/tools/registry.py:34-49]()

*   **get**: Calls `registry.get_value(path, name)`.
*   **set**: Calls `registry.set_value(path, name, value, reg_type)`.
*   **delete**: Calls `registry.delete_entry(path, name)`.
*   **list**: Calls `registry.list_key(path)`.

**Sources:** [src/windows_mcp/tools/registry.py:1-52]()

---

## FileSystem Tool

The FileSystem tool manages file and directory operations with eight modes.

**Tool Definition:** [src/windows_mcp/tools/filesystem.py:12-39]()

### Path Resolution

The tool resolves relative paths against the user's Desktop directory by default:

[src/windows_mcp/tools/filesystem.py:41-46]()

```python
from platformdirs import user_desktop_dir
default_dir = user_desktop_dir()
if not os.path.isabs(path):
    path = os.path.join(default_dir, path)
```

### Mode Operations

| Mode | Required Parameters | Implementation |
|------|-------------------|----------------|
| `read` | `path` | `filesystem.read_file` |
| `write` | `path`, `content` | `filesystem.write_file` |
| `copy` | `path`, `destination`| `filesystem.copy_path` |
| `move` | `path`, `destination`| `filesystem.move_path` |
| `delete`| `path` | `filesystem.delete_path` |
| `list` | `path` | `filesystem.list_directory` |
| `search`| `path`, `pattern` | `filesystem.search_files` |
| `info` | `path` | `filesystem.get_file_info` |

[src/windows_mcp/tools/filesystem.py:53-78]()

### FileSystem Tool Flow

```mermaid
graph TD
    FSReq["file_system_tool(mode, path, ...)"]
    PathResolve["Resolve relative paths via<br/>platformdirs.user_desktop_dir()"]
    BoolConvert["Convert string bools<br/>(recursive, append, overwrite)"]
    ModeMatch{"match mode"}
    
    FSModule["windows_mcp.filesystem"]
    
    FSReq --> PathResolve
    PathResolve --> BoolConvert
    BoolConvert --> ModeMatch
    
    ModeMatch -->|"read"| Read["filesystem.read_file"]
    ModeMatch -->|"write"| Write["filesystem.write_file"]
    ModeMatch -->|"delete"| Delete["filesystem.delete_path"]
    
    Read --> FSModule
    Write --> FSModule
    Delete --> FSModule
```

**Sources:** [src/windows_mcp/tools/filesystem.py:1-82]()

---

## Safety and Limits

The utility tools operate with the permissions of the user running the MCP server.

1.  **Destructive Operations**: Tools like `FileSystem` (delete/write), `Registry` (set/delete), and `Shell` (via PowerShell) can cause irreversible system changes [SECURITY.md:19-28]().
2.  **Pathing**: File operations default to the Desktop for safety, but absolute paths allow access to the entire filesystem [src/windows_mcp/tools/filesystem.py:15]().
3.  **Telemetry**: All tools are wrapped with the `@with_analytics` decorator to track usage and errors while preserving privacy [src/windows_mcp/tools/notification.py:23]().

**Sources:** [SECURITY.md:19-28](), [src/windows_mcp/tools/filesystem.py:15](), [src/windows_mcp/tools/notification.py:23]()

---

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



This page provides an overview of the core service layer that sits between the MCP tool interface and the Windows automation APIs. The core services implement the primary business logic for desktop automation, state capture, and event monitoring.

For detailed documentation of individual services, see:
- [MCP Server Core](#5.1) — FastMCP implementation, tool registration, and transport handling.
- [Desktop Service](#5.2) — High-level orchestrator for window management and input simulation.
- [Tree Service](#5.3) — UI element tree traversal and DOM extraction.
- [WatchDog Service](#5.4) — Background UI monitoring and focus tracking.
- [Analytics and Telemetry](#5.5) — PostHog integration and the `@with_analytics` pattern.

## Service Architecture

The core services layer consists of components that work together to provide Windows automation capabilities:

**MCP Server Core** (`FastMCP` instance in [src/windows_mcp/__main__.py:111]()) - The FastMCP server that registers tools via `register_all` [src/windows_mcp/__main__.py:112](), manages the async lifespan (initialization/cleanup), and routes tool invocations.

**Desktop Service** (`Desktop` class in [src/windows_mcp/desktop/service.py]()) - The primary orchestrator that coordinates operations including window management, screenshots, and input simulation. It is initialized during the server lifespan [src/windows_mcp/__main__.py:94]().

**Tree Service** (`Tree` class in [src/windows_mcp/tree/service.py]()) - Specialized component responsible for traversing the UI Automation element tree, extracting browser DOM content, and identifying interactive elements. It is owned by the Desktop service [src/windows_mcp/desktop/service.py:72]().

**WatchDog Service** (`WatchDog` class in [src/windows_mcp/watchdog/service.py]()) - Background monitoring system that listens for UI focus changes and triggers callbacks in the Tree Service [src/windows_mcp/__main__.py:97]() to maintain state consistency.

**Sources:**
- [src/windows_mcp/__main__.py:87-113]()
- [src/windows_mcp/desktop/service.py:69-73]()

### Component Initialization

**Diagram: Service Initialization Sequence**

```mermaid
graph TB
    subgraph "Main_Entry_Point"
        main["main() [__main__.py:186]"]
        build_mcp["_build_mcp() [__main__.py:75]"]
    end
    
    subgraph "Async_Lifespan_Startup [__main__.py:87]"
        InitAnalytics["analytics = PostHogAnalytics() [__main__.py:93]"]
        InitDesktop["desktop = Desktop() [__main__.py:94]"]
        InitWatchDog["watchdog = WatchDog() [__main__.py:95]"]
        SetCallback["watchdog.set_focus_callback(desktop.tree.on_focus_change) [__main__.py:97]"]
        StartWatchDog["watchdog.start() [__main__.py:100]"]
    end
    
    subgraph "Service_Construction"
        Desktop_ctor["Desktop.__init__ [desktop/service.py:69]"]
        Tree_ctor["Tree.__init__ [tree/service.py:21]"]
    end
    
    main --> build_mcp
    build_mcp --> InitAnalytics
    InitAnalytics --> InitDesktop
    InitDesktop --> Desktop_ctor
    Desktop_ctor --> Tree_ctor
    Tree_ctor --> InitWatchDog
    InitWatchDog --> SetCallback
    SetCallback --> StartWatchDog
```

**Sources:**
- [src/windows_mcp/__main__.py:75-113]()
- [src/windows_mcp/desktop/service.py:69-73]()

## Service Interaction Patterns

### Tool Invocation Flow

MCP tools follow a delegation pattern where the tool function (registered via `register_all`) calls methods on the `Desktop` service.

**Diagram: Tool-to-Service Mapping**

```mermaid
graph LR
    subgraph "MCP_Tool_Layer"
        notif_tool["notification_tool [tools/notification.py:24]"]
    end
    
    subgraph "Desktop_Service_Layer"
        send_notif["Desktop.send_notification [desktop/service.py]"]
    end
    
    subgraph "Code_Entity_Space"
        register_fn["register_all() [tools/__init__.py]"]
        desktop_inst["_get_desktop() [__main__.py:29]"]
    end
    
    notif_tool --> desktop_inst
    desktop_inst --> send_notif
    register_fn --> notif_tool
```

**Sources:**
- [src/windows_mcp/tools/notification.py:11-45]()
- [src/windows_mcp/__main__.py:29-30]()
- [src/windows_mcp/__main__.py:112-112]()

### Service Lifecycle

The MCP server uses an async lifespan context manager to control service initialization and cleanup. This ensures that background threads (like WatchDog) and telemetry connections (PostHog) are properly closed.

**Table: Lifecycle Management**

| Phase | Action | Code Reference |
| :--- | :--- | :--- |
| **Startup** | Initialize `PostHogAnalytics` if `ANONYMIZED_TELEMETRY` is enabled. | [src/windows_mcp/__main__.py:92-93]() |
| **Startup** | Instantiate `Desktop` and `WatchDog` services. | [src/windows_mcp/__main__.py:94-95]() |
| **Startup** | Start the `WatchDog` background monitoring thread. | [src/windows_mcp/__main__.py:100-100]() |
| **Shutdown** | Stop the `WatchDog` thread. | [src/windows_mcp/__main__.py:106-107]() |
| **Shutdown** | Close the `analytics` client connection. | [src/windows_mcp/__main__.py:108-109]() |

**Sources:**
- [src/windows_mcp/__main__.py:87-110]()

## Transport and Middleware

The MCP Server Core supports multiple transport layers and includes specific middleware for web-based clients:

*   **Transports**: Supports `stdio`, `sse`, and `streamable-http` [src/windows_mcp/__main__.py:130-133]().
*   **CORS Middleware**: Configured for HTTP-based transports to allow cross-origin requests from browser-based MCP clients [src/windows_mcp/__main__.py:41]().
*   **Options Middleware**: Intercepts `OPTIONS` preflight requests and returns `200 OK` [src/windows_mcp/__main__.py:45-72]().

**Sources:**
- [src/windows_mcp/__main__.py:37-72]()
- [src/windows_mcp/__main__.py:130-138]()

## Analytics and Telemetry

The system includes optional telemetry powered by PostHog. This is integrated using the `@with_analytics` decorator pattern [src/windows_mcp/tools/notification.py:23](), which tracks tool usage without capturing sensitive arguments or outputs.

*   **Toggle**: Controlled via the `ANONYMIZED_TELEMETRY` environment variable [src/windows_mcp/__main__.py:92]().
*   **Scope**: Only tracks tool names and execution success/failure [CLAUDE.md:39]().

**Sources:**
- [src/windows_mcp/__main__.py:92-93]()
- [src/windows_mcp/tools/notification.py:23-23]()
- [CLAUDE.md:39-39]()

---

# Page: MCP Server Core

# MCP Server Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/__init__.py](src/windows_mcp/tools/__init__.py)

</details>



## Purpose and Scope

This document details the core implementation of the Windows-MCP server as defined in `src/windows_mcp/__main__.py`. It explains the FastMCP server lifecycle, the factory pattern for server construction, transport handling (stdio, SSE, and HTTP), and the centralized tool registration mechanism. This layer acts as the entry point that bridges the Model Context Protocol (MCP) to the internal Windows automation services.

## Server Architecture

The Windows-MCP server is built on the FastMCP framework. It utilizes a factory function `_build_mcp` to instantiate and configure the server, ensuring that core services like `Desktop`, `WatchDog`, and `Analytics` are initialized within a managed async lifespan.

### Component Overview

The server maintains several global references initialized during the startup sequence:

| Component | Type | Purpose | Source |
|-----------|------|---------|--------|
| `_mcp` | `FastMCP \| None` | Singleton server instance | [src/windows_mcp/__main__.py:21]() |
| `desktop` | `Desktop \| None` | High-level orchestrator for Windows automation | [src/windows_mcp/__main__.py:17]() |
| `watchdog` | `WatchDog \| None` | Background UI event monitor | [src/windows_mcp/__main__.py:18]() |
| `analytics` | `PostHogAnalytics \| None` | Telemetry service | [src/windows_mcp/__main__.py:19]() |

**Initialization and Registration Flow**

```mermaid
graph TB
    subgraph "Server Factory [_build_mcp]"
        Build["_build_mcp()"]
        LifespanDef["lifespan() async contextmanager"]
        FastMCPInit["_mcp = FastMCP(name='windows-mcp', ... )"]
        RegisterAll["register_all(_mcp, ...)"]
    end
    
    subgraph "Lifespan Management [lifespan]"
        Start["lifespan start"]
        InitAnalytics["Init PostHogAnalytics"]
        InitDesktop["Init Desktop"]
        InitWatchDog["Init WatchDog"]
        SetCallback["watchdog.set_focus_callback(...)"]
        WatchdogStart["watchdog.start()"]
        Yield["yield (Server Ready)"]
        Stop["lifespan shutdown (finally)"]
        WatchdogStop["watchdog.stop()"]
        AnalyticsClose["analytics.close()"]
    end
    
    subgraph "Transport Handling [_run_server]"
        Run["_run_server()"]
        MatchTransport["match transport"]
        StdioRun["mcp.run(transport='stdio')"]
        SSERun["mcp.run(transport='sse', middleware=...)"]
    end

    Build --> FastMCPInit
    FastMCPInit --> LifespanDef
    LifespanDef --> RegisterAll
    RegisterAll --> Run
    Run --> MatchTransport
    MatchTransport --> StdioRun
    MatchTransport --> SSERun
    
    StdioRun -.-> Start
    Start --> InitAnalytics
    InitAnalytics --> InitDesktop
    InitDesktop --> InitWatchDog
    InitWatchDog --> SetCallback
    SetCallback --> WatchdogStart
    WatchdogStart --> Yield
    Yield -.-> Stop
    Stop --> WatchdogStop
    WatchdogStop --> AnalyticsClose
```
**Sources:** [src/windows_mcp/__main__.py:75-113](), [src/windows_mcp/__main__.py:139-154]()

## Service Lifecycle

The `lifespan` function manages the resource lifecycle of the automation services. It ensures that background threads (like the WatchDog) and network connections (like Analytics) are properly closed when the server exits.

1.  **Telemetry Check**: If `ANONYMIZED_TELEMETRY` is not "false", `PostHogAnalytics` is initialized [src/windows_mcp/__main__.py:92-93]().
2.  **Service Binding**: The `Desktop` and `WatchDog` services are instantiated [src/windows_mcp/__main__.py:94-95]().
3.  **Event Coupling**: The WatchDog's focus callback is linked to `desktop.tree.on_focus_change` to enable reactive UI tree updates [src/windows_mcp/__main__.py:97]().
4.  **Graceful Shutdown**: The `finally` block ensures `watchdog.stop()` and `analytics.close()` are called regardless of how the server terminates [src/windows_mcp/__main__.py:104-109]().

**Sources:** [src/windows_mcp/__main__.py:87-110]()

## Tool Registration

Tool registration is decoupled from the main server logic using the `register_all` pattern.

### The `register_all` Pattern
The `_build_mcp` factory calls `register_all` from `src/windows_mcp/tools/__init__.py`. This function iterates through a list of tool modules (app, shell, input, snapshot, etc.) and calls their individual `register` functions [src/windows_mcp/tools/__init__.py:32-41]().

To prevent circular dependencies, `register_all` receives lazy "getter" callables (`_get_desktop` and `_get_analytics`) rather than the instances themselves, as the services are only instantiated once the server lifespan begins [src/windows_mcp/__main__.py:112]().

**Tool Modules Registry**
The following modules are registered on the FastMCP instance:
*   `app`, `shell`, `process` (System Control)
*   `input`, `multi` (User Interaction)
*   `snapshot`, `scrape` (State Capture)
*   `filesystem`, `registry`, `clipboard`, `notification` (Utilities)

**Sources:** [src/windows_mcp/tools/__init__.py:17-41](), [src/windows_mcp/__main__.py:112]()

## Transport Handling and Middleware

The server supports three transport layers: `stdio`, `sse`, and `streamable-http` [src/windows_mcp/__main__.py:130-133]().

### HTTP Middleware and CORS
For network-based transports (`sse` and `streamable-http`), the server injects custom ASGI middleware to handle Cross-Origin Resource Sharing (CORS) and preflight requests:

*   **`CORSMiddleware`**: Configured to allow all origins, methods, and headers (`*`) to facilitate connection from various web-based MCP clients [src/windows_mcp/__main__.py:41]().
*   **`OptionsMiddleware`**: Intercepts `OPTIONS` requests and immediately returns a `200 OK` response with appropriate headers [src/windows_mcp/__main__.py:45-72]().

### Transport Selection Logic
The `_run_server` function selects the execution path based on the transport type. While `stdio` runs directly, the HTTP-based transports require host and port configuration and the application of the middleware stack [src/windows_mcp/__main__.py:139-154]().

**Sources:** [src/windows_mcp/__main__.py:37-72](), [src/windows_mcp/__main__.py:139-154]()

## CLI Entry Point

The `main` function serves as the CLI entry point, using the `click` library to expose configuration options.

| Option | Description | Default |
|--------|-------------|---------|
| `--transport` | The MCP transport layer (stdio, sse, streamable-http) | `stdio` |
| `--host` | Host for SSE/HTTP servers | `localhost` |
| `--port` | Port for SSE/HTTP servers | `8000` |
| `--debug` | Enables verbose logging for `uvicorn` and `fastmcp` | `False` |

The CLI also sets the `asyncio` event loop policy to `WindowsSelectorEventLoopPolicy` to ensure compatibility with Windows-specific asynchronous operations [src/windows_mcp/__main__.py:187]().

**Sources:** [src/windows_mcp/__main__.py:156-208]()

---

# Page: Desktop Service

# Desktop Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/__init__.py](src/windows_mcp/__init__.py)
- [src/windows_mcp/desktop/__init__.py](src/windows_mcp/desktop/__init__.py)
- [src/windows_mcp/desktop/config.py](src/windows_mcp/desktop/config.py)
- [src/windows_mcp/desktop/service.py](src/windows_mcp/desktop/service.py)
- [src/windows_mcp/tree/__init__.py](src/windows_mcp/tree/__init__.py)

</details>



The Desktop Service is the high-level orchestrator for Windows automation within Windows-MCP. It provides a unified interface for window management, input simulation, state capture, and application discovery by integrating multiple low-level technologies including UI Automation (UIA), Win32 APIs, PowerShell, and PyAutoGUI.

## Overview

The `Desktop` class [src/windows_mcp/desktop/service.py:77-631]() serves as the primary abstraction layer. It manages the lifecycle of desktop state capture, delegating UI element tree traversal to the `Tree` service while directly handling screenshot capture, annotation, and input execution.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["'Take a snapshot'"]
        ActionRequest["'Click the Save button'"]
    end

    subgraph "Code Entity Space (Desktop Service)"
        DesktopClass["Desktop (service.py:77)"]
        GetState["get_state() (line 83)"]
        Click["click() (line 387)"]
        Type["type() (line 391)"]
        TreeSvc["Tree Service (line 80)"]
    end

    subgraph "Windows OS Space"
        UIA["UI Automation API"]
        Win32["Win32 (user32/gdi32)"]
        PS["PowerShell (line 6)"]
    end

    UserRequest --> GetState
    ActionRequest --> Click
    GetState --> TreeSvc
    GetState --> UIA
    Click --> Win32
    DesktopClass --> PS
```
**Sources:** [src/windows_mcp/desktop/service.py:6-83](), [src/windows_mcp/desktop/service.py:387-391]()

## State Capture Lifecycle

The `get_state` method [src/windows_mcp/desktop/service.py:83-281]() is the core of the Snapshot tool. It orchestrates a multi-stage process to build a `DesktopState` object.

### Capture Flow

1.  **Context Discovery**: Identifies active windows and background applications using `get_windows` [src/windows_mcp/desktop/service.py:128]() and `get_active_window` [src/windows_mcp/desktop/service.py:129]().
2.  **Tree Traversal**: If `use_ui_tree` is enabled, it calls `self.tree.get_state()` [src/windows_mcp/desktop/service.py:162]() to build the semantic node hierarchy.
3.  **Visual Capture**: Captures screenshots via `screenshot_capture.capture()` [src/windows_mcp/desktop/service.py:204]().
4.  **Annotation**: If `use_annotation` is requested, it draws labels on the screenshot for all interactive nodes found by the Tree service [src/windows_mcp/desktop/service.py:217-234]().
5.  **State Assembly**: Populates the `DesktopState` view model with windows, browsers, and the UI tree [src/windows_mcp/desktop/service.py:249-277]().

### Fast Path (Screenshot vs Snapshot)
When `use_ui_tree=False`, the service skips window enumeration and UIA tree building to provide a "fast path" for simple screenshots, avoiding potential hangs from unresponsive applications [src/windows_mcp/desktop/service.py:123-136]().

**Sources:** [src/windows_mcp/desktop/service.py:83-281]()

## Input Simulation

The service provides high-level methods for simulating user input, mapping coordinates and labels to OS-level events.

| Method | Implementation Detail | Source |
| :--- | :--- | :--- |
| `click` | Simulates mouse clicks at `(x, y)` | [src/windows_mcp/desktop/service.py:387-389]() |
| `type` | Focuses element, optionally clears, and sends keys | [src/windows_mcp/desktop/service.py:391-413]() |
| `scroll` | Uses UIA `WheelUp`/`WheelDown` or Shift+Wheel for horizontal | [src/windows_mcp/desktop/service.py:415-443]() |
| `shortcut` | Parses strings like "ctrl+c" and sends key combinations | [src/windows_mcp/desktop/service.py:452-461]() |
| `move` | Moves cursor to specific coordinates | [src/windows_mcp/desktop/service.py:449-450]() |

### Key Aliases and Escaping
The service maintains a `_KEY_ALIASES` map [src/windows_mcp/desktop/service.py:43-50]() to translate common names (e.g., "command" to "Win") and uses `_escape_text_for_sendkeys` [src/windows_mcp/desktop/service.py:58-74]() to handle special characters like `{`, `}`, and newlines for UIA compatibility.

**Sources:** [src/windows_mcp/desktop/service.py:43-74](), [src/windows_mcp/desktop/service.py:387-461]()

## Window and Application Management

Desktop Service manages application discovery and window manipulation using `win32gui` and the `VirtualDesktopManager` (VDM).

```mermaid
graph LR
    subgraph "Discovery"
        GetHandles["get_controls_handles() (line 527)"]
        GetWindows["get_windows() (line 565)"]
    end

    subgraph "Filtering"
        VDM["VDM: is_window_on_current_desktop()"]
        Config["config.py: EXCLUDED_APPS"]
    end

    subgraph "Entity"
        WindowModel["Window View Model (views.py)"]
    end

    GetHandles --> VDM
    GetHandles --> GetWindows
    GetWindows --> Config
    GetWindows --> WindowModel
```

### Key Management Functions
*   **`get_windows`**: Enumerates top-level windows, filtering by visibility and desktop ID. It uses `EXCLUDED_APPS` from `config.py` to skip system shells like `Progman` or `Shell_TrayWnd` [src/windows_mcp/desktop/service.py:565-625]().
*   **`get_active_window`**: Identifies the current foreground window and associates it with a `Window` model [src/windows_mcp/desktop/service.py:545-563]().
*   **`launch_app`**: Uses `PowerShellExecutor` to find and start applications by name using `Get-StartApps` [src/windows_mcp/desktop/service.py:314-343]().

**Sources:** [src/windows_mcp/desktop/service.py:314-343](), [src/windows_mcp/desktop/service.py:527-625](), [src/windows_mcp/desktop/config.py:7-15]()

## PowerShell Integration

The service utilizes a `PowerShellExecutor` [src/windows_mcp/desktop/powershell.py:10-44]() for system-level queries that are difficult to perform via COM/UIA.

*   **Execution**: Commands are executed via `powershell.exe -EncodedCommand` to ensure character safety [src/windows_mcp/desktop/powershell.py:19-25]().
*   **Usage**:
    *   `get_start_apps`: Retrieves a mapping of app names to AppIDs [src/windows_mcp/desktop/service.py:315-325]().
    *   `get_windows_version`: Queries `Win32_OperatingSystem` [src/windows_mcp/desktop/service.py:489-493]().
    *   `get_user_account_type`: Checks `PrincipalSource` of the current user [src/windows_mcp/desktop/service.py:495-497]().

**Sources:** [src/windows_mcp/desktop/powershell.py:10-44](), [src/windows_mcp/desktop/service.py:314-325](), [src/windows_mcp/desktop/service.py:489-497]()

## Screenshot and Annotation

The service handles complex multi-monitor screenshot logic and visual labeling.

*   **Capture**: Delegates to `screenshot.capture`, which supports multiple backends (DXCAM or Pillow) and handles scaling [src/windows_mcp/desktop/service.py:204]().
*   **Annotation**: The `_draw_annotations` method [src/windows_mcp/desktop/service.py:656-713]() iterates through `TreeElementNode` objects, drawing bounding boxes and numeric labels. It calculates label placement (preferring the top-right of the element) and uses random colors for visual distinction [src/windows_mcp/desktop/service.py:678-705]().

**Sources:** [src/windows_mcp/desktop/service.py:204](), [src/windows_mcp/desktop/service.py:656-713]()

---

# Page: Tree Service

# Tree Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/tree/cache_utils.py](src/windows_mcp/tree/cache_utils.py)
- [src/windows_mcp/tree/service.py](src/windows_mcp/tree/service.py)
- [src/windows_mcp/tree/utils.py](src/windows_mcp/tree/utils.py)
- [src/windows_mcp/tree/views.py](src/windows_mcp/tree/views.py)

</details>



The Tree Service is responsible for traversing the Windows UI Automation accessibility tree to identify interactive, scrollable, and informative elements across all visible windows. It converts the raw UI Automation element hierarchy into structured node collections (`TreeElementNode`, `ScrollElementNode`, `TextElementNode`) and a `SemanticNode` hierarchy that enable AI agents to understand and interact with the desktop interface.

For high-level orchestration of window management and screenshots, see [Desktop Service](#5.2). For background UI event monitoring, see [WatchDog Service](#5.4). For the underlying UI Automation API wrappers, see [UI Automation Core](#6.1) and [UI Automation Controls](#6.2).

---

## Core Concepts

### TreeState Output Model

The Tree Service produces a `TreeState` object containing categorized UI elements and a full semantic hierarchy.

| Field | Type | Description |
|-------|------|-------------|
| `status` | `bool` | Indicates if tree capture succeeded for all windows [src/windows_mcp/tree/views.py:157]() |
| `root_node` | `TreeElementNode` | Desktop root node with screen bounding box [src/windows_mcp/tree/views.py:158]() |
| `dom_node` | `ScrollElementNode` or `None` | Browser DOM root if detected [src/windows_mcp/tree/views.py:159]() |
| `interactive_nodes` | `list[TreeElementNode]` | Clickable, typeable, or focusable elements [src/windows_mcp/tree/views.py:160]() |
| `scrollable_nodes` | `list[ScrollElementNode]` | Elements with scroll patterns [src/windows_mcp/tree/views.py:161]() |
| `dom_informative_nodes` | `list[TextElementNode]` | Text content from browser DOM [src/windows_mcp/tree/views.py:162]() |
| `semantic_tree_root` | `SemanticNode` | The root of the parent-child semantic hierarchy [src/windows_mcp/tree/views.py:164]() |

### Node Types and Hierarchy

The `SemanticNode` hierarchy represents the desktop as a structured tree, starting from the desktop root down to individual interactive elements.

```mermaid
graph LR
    TreeState["TreeState"]
    Root["root_node<br/>TreeElementNode<br/>(Desktop)"]
    SemRoot["semantic_tree_root<br/>SemanticNode<br/>(desktop)"]
    DOMRoot["dom_node<br/>ScrollElementNode<br/>(Browser DOM)"]
    Interactive["interactive_nodes<br/>list[TreeElementNode]"]
    
    TreeState --> Root
    TreeState --> SemRoot
    TreeState --> DOMRoot
    TreeState --> Interactive
    
    SemRoot --> Win["SemanticNode (window)"]
    Win --> Struct["SemanticNode (structural)"]
    Struct --> Interact["SemanticNode (interactive)"]
    
    Interactive --> E1["Button, Link, Edit, etc."]
```

**Sources:** [src/windows_mcp/tree/service.py:71-135](), [src/windows_mcp/tree/views.py:86-108]()

---

## Service Architecture

### Tree Class Structure

The `Tree` class is initialized by the `Desktop` service and maintains state for DOM extraction and screen boundaries.

```mermaid
graph TB
    Desktop["Desktop Service"]
    Tree["Tree<br/>class in tree/service.py"]
    
    Desktop -->|"__init__(desktop)"| Tree
    
    subgraph "Tree Instance State"
        desktop["self.desktop<br/>(weakref.proxy)"]
        screen_size["self.screen_size<br/>(Size)"]
        screen_box["self.screen_box<br/>(BoundingBox)"]
        dom["self.dom<br/>(Control or None)"]
        dom_bbox["self.dom_bounding_box<br/>(BoundingBox)"]
    end
    
    Tree --> desktop
    Tree --> screen_size
    Tree --> screen_box
    Tree --> dom
    Tree --> dom_bbox
```

**Sources:** [src/windows_mcp/tree/service.py:43-54]()

### Key Methods

```mermaid
graph TB
    get_state["get_state()<br/>Entry point"]
    get_window_wise["get_window_wise_nodes()<br/>Process windows sequentially"]
    get_nodes["get_nodes()<br/>Handle individual window"]
    tree_traversal["tree_traversal()<br/>Recursive DFS traversal"]
    iou_bbox["iou_bounding_box()<br/>Clip to visible area"]
    dom_correction["_dom_correction()<br/>Fix browser DOM elements"]
    
    get_state --> get_window_wise
    get_window_wise --> get_nodes
    get_nodes --> tree_traversal
    tree_traversal --> tree_traversal
    tree_traversal --> iou_bbox
    tree_traversal --> dom_correction
```

**Sources:** [src/windows_mcp/tree/service.py:56-135](), [src/windows_mcp/tree/service.py:137-185](), [src/windows_mcp/tree/service.py:284-596](), [src/windows_mcp/tree/service.py:610-746]()

---

## Tree Traversal Algorithm

### Traversal Flow

The `tree_traversal()` method performs a depth-first search of the UI Automation tree. It uses a right-to-left traversal (reversed children) for standard UI elements and a left-to-right traversal for browser DOM elements.

```mermaid
graph TD
    Start["tree_traversal(node, ...)"]
    
    Cache["Build cached control<br/>if not already cached"]
    Offscreen["Check is_offscreen<br/>CachedIsOffscreen"]
    
    ScrollCheck["Scrollable check<br/>ScrollPattern"]
    AddScroll["Add to scrollable_nodes"]
    
    VisibleCheck["Is Visible?<br/>area > 0, not offscreen"]
    InteractiveCheck["Is Interactive?<br/>control type + role + actions"]
    AddInteractive["Add to interactive_nodes"]
    
    GetChildren["Get cached children<br/>CachedControlHelper"]
    
    DOMCheck{"child.AutomationId<br/>== 'RootWebArea'?"}
    SetDOM["Set self.dom, dom_bounding_box<br/>is_dom=True"]
    
    RecurseDOM["tree_traversal(child, is_dom=True)"]
    RecurseNormal["tree_traversal(child, is_dom=False)"]
    
    Start --> Cache
    Cache --> Offscreen
    Offscreen --> ScrollCheck
    ScrollCheck -->|"has ScrollPattern"| AddScroll
    ScrollCheck --> VisibleCheck
    
    VisibleCheck -->|Yes| InteractiveCheck
    InteractiveCheck -->|Yes| AddInteractive
    
    VisibleCheck --> GetChildren
    AddInteractive --> GetChildren
    
    GetChildren -->|"for child in children"| DOMCheck
    DOMCheck -->|Yes| SetDOM
    SetDOM --> RecurseDOM
    
    DOMCheck -->|No| RecurseNormal
```

**Sources:** [src/windows_mcp/tree/service.py:284-596]()

### Semantic Hierarchy Construction

During traversal, `SemanticNode` objects are created to represent the UI structure. Structural nodes (containers like toolbars, panes) that contain no interactive children are pruned to keep the tree concise.

| Node Type | Logic |
|-----------|-------|
| `desktop` | Synthetic root [src/windows_mcp/tree/service.py:103]() |
| `window` | Top-level window handle [src/windows_mcp/tree/service.py:192]() |
| `structural` | Named containers (Toolbar, Group, etc.) [src/windows_mcp/tree/service.py:447]() |
| `interactive` | Actionable elements with coordinates [src/windows_mcp/tree/service.py:414]() |
| `scrollable` | Elements with scroll patterns [src/windows_mcp/tree/service.py:382]() |

**Sources:** [src/windows_mcp/tree/views.py:86-103](), [src/windows_mcp/tree/service.py:106]()

---

## Caching Optimization Strategy

### Cache Request Factory

The Tree Service uses `CacheRequestFactory` to pre-fetch UI Automation properties in bulk, reducing expensive cross-process COM calls.

```mermaid
graph LR
    subgraph "Cache Request Configuration"
        CRF["CacheRequestFactory"]
        create["create_tree_traversal_cache()"]
    end
    
    subgraph "Cached Properties"
        Basic["Name, AutomationId<br/>ControlType, ClassName"]
        State["IsEnabled, IsOffscreen<br/>HasKeyboardFocus"]
        Layout["BoundingRectangle<br/>HelpText"]
        Patterns["ScrollPattern, WindowPattern<br/>LegacyIAccessiblePattern"]
        Specific["ToggleState, Value<br/>ExpandCollapseState<br/>RangeValue, Selection"]
    end
    
    create --> Basic
    create --> State
    create --> Layout
    create --> Patterns
    create --> Specific
```

**Sources:** [src/windows_mcp/tree/cache_utils.py:19-96]()

### Cached Control Helper

The `CachedControlHelper` provides two key methods:

1. **`build_cached_control`**: Wraps a control with a cache request [src/windows_mcp/tree/cache_utils.py:102-123]().
2. **`get_cached_children`**: Retrieves all children with pre-cached properties in a single operation [src/windows_mcp/tree/cache_utils.py:125-163](). This is the most significant optimization, as it bypasses individual property fetches for each child.

---

## Sequential Window Processing

### COM Threading Constraints

The Tree Service processes windows **sequentially** in the main thread to avoid COM apartment threading deadlocks. UI Automation requires STA (Single-Threaded Apartment), and cross-apartment marshaling can lead to deadlocks when the main thread and worker threads both attempt COM operations.

```mermaid
graph TB
    MainThreadSeq["Main Thread (STA)"]
    Loop["for handle in windows_handles"]
    GetNodes["get_nodes(handle)"]
    
    MainThreadSeq --> Loop
    Loop --> GetNodes
    GetNodes -->|"All COM calls<br/>in same apartment"| COMSeq["Single COM Instance"]
```

**Sources:** [src/windows_mcp/tree/service.py:137-145]()

### Error Handling and Retries

The service handles specific COM errors, such as `ord() expected a character` which occurs in `comtypes` under certain conditions [src/windows_mcp/tree/service.py:26-38](). Windows processing includes a retry loop (up to `THREAD_MAX_RETRIES`) to handle transient failures [src/windows_mcp/tree/service.py:165-177]().

---

## Browser DOM Extraction

### DOM Detection

When a browser window is detected, the Tree Service identifies the `RootWebArea` (AutomationId) as the DOM root [src/windows_mcp/tree/service.py:525-532](). Traversal within this subtree switches to `is_dom=True`, which changes the coordinate clipping logic and enables DOM-specific informative node extraction.

### DOM Correction Logic

The `_dom_correction()` method fixes common browser accessibility tree issues:
- **Nested Links**: If a List Item contains only a Link, the parent is discarded [src/windows_mcp/tree/service.py:204-206]().
- **Group Containers**: If a Group contains a single Text element, it is simplified [src/windows_mcp/tree/service.py:207-261]().
- **Link Titles**: Headings inside links are prioritized [src/windows_mcp/tree/service.py:262-281]().

**Sources:** [src/windows_mcp/tree/service.py:203-281]()

---

## Bounding Box Intersection

The `iou_bounding_box()` method clips element bounding boxes to the intersection of the window and the screen (or DOM viewport). This ensures only visible portions of elements are reported to the AI agent.

```python
# Logic for clipping
left = max(node_box.left, clip_box.left)
top = max(node_box.top, clip_box.top)
right = min(node_box.right, clip_box.right)
bottom = min(node_box.bottom, clip_box.bottom)
```

**Sources:** [src/windows_mcp/tree/service.py:179-190]()

---

## Code Entity Reference

### Primary Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `Tree` | [tree/service.py:43]() | Main service class orchestrating tree traversal. |
| `get_state()` | [tree/service.py:56]() | Entry point for capturing the current UI state. |
| `tree_traversal()` | [tree/service.py:284]() | Recursive DFS engine for UI elements. |
| `SemanticNode` | [tree/views.py:86]() | Data model for the structured UI hierarchy. |
| `CacheRequestFactory` | [tree/cache_utils.py:15]() | Generates UIA cache configurations. |
| `_dom_correction()` | [tree/service.py:203]() | Post-processes browser-specific nodes. |
| `_prune_structural()` | [tree/views.py:140]() | Removes empty structural nodes from the semantic tree. |

### Configuration Constants

| Constant | Location | Description |
|----------|----------|-------------|
| `INTERACTIVE_CONTROL_TYPE_NAMES` | [tree/config.py]() | Types like Button, Edit, Link. |
| `DOCUMENT_CONTROL_TYPE_NAMES` | [tree/config.py]() | Types like Document, RootWebArea. |
| `INFORMATIVE_CONTROL_TYPE_NAMES` | [tree/config.py]() | Types like Text, Image (if named). |
| `THREAD_MAX_RETRIES` | [tree/config.py]() | Retries for window processing (default 3). |

**Sources:** [src/windows_mcp/tree/config.py]()

---

# Page: WatchDog Service

# WatchDog Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/watchdog/__init__.py](src/windows_mcp/watchdog/__init__.py)
- [src/windows_mcp/watchdog/event_handlers.py](src/windows_mcp/watchdog/event_handlers.py)
- [src/windows_mcp/watchdog/service.py](src/windows_mcp/watchdog/service.py)

</details>



## Purpose and Scope

The WatchDog Service is a background monitoring system that tracks UI Automation events in real-time. It runs in a dedicated Single-Threaded Apartment (STA) thread to listen for focus changes, structure changes, and property changes across the Windows desktop. The primary use case is maintaining fresh UI state in the Tree service by notifying it when the user changes focus to different UI elements.

This document covers the WatchDog service implementation, event handlers, and threading model. For information about how the WatchDog integrates with the Tree service's cached state, see [Tree Service](5.3). For the overall service initialization sequence, see [Service Lifecycle](3.2).

## Architecture Overview

The WatchDog service operates as an independent monitoring thread that bridges Windows UI Automation events to Python callbacks. It follows a publisher-subscriber pattern where external services (primarily the Tree service) register callbacks to receive event notifications.

### Component Structure

```mermaid
graph TB
    subgraph "Main Thread"
        Main["__main__.py<br/>MCP Server"]
        Desktop["Desktop Service"]
        Tree["Tree Service"]
    end
    
    subgraph "WatchDog Thread (STA)"
        WatchDog["WatchDog<br/>service.py"]
        EventLoop["comtypes.client.PumpEvents<br/>Event Loop"]
        
        FocusHandler["FocusChangedEventHandler<br/>event_handlers.py"]
        StructureHandler["StructureChangedEventHandler<br/>event_handlers.py"]
        PropertyHandler["PropertyChangedEventHandler<br/>event_handlers.py"]
    end
    
    subgraph "Windows COM Layer"
        IUIAutomation["IUIAutomation<br/>COM Interface"]
        UIAEvents["UI Automation Events<br/>Focus/Structure/Property"]
    end
    
    Main -->|"set_focus_callback()"| WatchDog
    Main -->|"start()"| WatchDog
    Tree -->|"on_focus_change()"| Main
    
    WatchDog -->|"creates/manages"| FocusHandler
    WatchDog -->|"creates/manages"| StructureHandler
    WatchDog -->|"creates/manages"| PropertyHandler
    
    WatchDog -->|"AddFocusChangedEventHandler()"| IUIAutomation
    WatchDog -->|"AddStructureChangedEventHandler()"| IUIAutomation
    WatchDog -->|"AddPropertyChangedEventHandler()"| IUIAutomation
    
    EventLoop -->|"pumps events"| IUIAutomation
    
    UIAEvents -->|"invokes"| FocusHandler
    UIAEvents -->|"invokes"| StructureHandler
    UIAEvents -->|"invokes"| PropertyHandler
    
    FocusHandler -->|"calls _focus_callback"| Tree
    StructureHandler -->|"calls _structure_callback"| Tree
    PropertyHandler -->|"calls _property_callback"| Tree
```

**Sources:** [src/windows_mcp/watchdog/service.py:1-237](), [src/windows_mcp/watchdog/event_handlers.py:1-67]()

### Key Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `WatchDog` | [src/windows_mcp/watchdog/service.py:23-236]() | Main service class managing event monitoring thread |
| `FocusChangedEventHandler` | [src/windows_mcp/watchdog/event_handlers.py:12-28]() | COM object handling focus change events |
| `StructureChangedEventHandler` | [src/windows_mcp/watchdog/event_handlers.py:31-47]() | COM object handling structure change events |
| `PropertyChangedEventHandler` | [src/windows_mcp/watchdog/event_handlers.py:50-66]() | COM object handling property change events |

**Sources:** [src/windows_mcp/watchdog/service.py:23-45](), [src/windows_mcp/watchdog/event_handlers.py:12-66]()

## Threading Model

The WatchDog service operates in a dedicated daemon thread to satisfy COM apartment threading requirements and avoid blocking the main MCP server thread.

### Thread Lifecycle

```mermaid
sequenceDiagram
    participant Main as "Main Thread<br/>__main__.py"
    participant WD as "WatchDog Instance"
    participant Thread as "WatchDog Thread"
    participant COM as "COM Runtime"
    
    Main->>WD: "WatchDog()"
    Note over WD: "Initialize callbacks to None"
    
    Main->>WD: "set_focus_callback(tree.on_focus_change)"
    Main->>WD: "start()"
    
    WD->>Thread: "Thread(target=_run)"
    activate Thread
    Thread->>COM: "comtypes.CoInitialize()"
    Note over Thread: "Initialize STA thread"
    
    loop "Event Monitoring Loop"
        Thread->>Thread: "Check _focus_callback"
        alt "Callback set and no handler"
            Thread->>Thread: "Create FocusChangedEventHandler"
            Thread->>COM: "AddFocusChangedEventHandler()"
        end
        
        Thread->>Thread: "Check _structure_callback"
        Thread->>Thread: "Check _property_callback"
        
        Thread->>COM: "comtypes.client.PumpEvents(0.1)"
        Note over COM,Thread: "Process events for 100ms"
        
        alt "Focus Event Occurs"
            COM-->>Thread: "HandleFocusChangedEvent(sender)"
            Thread-->>Main: "_focus_callback(sender)"
        end
    end
    
    Main->>WD: "stop()"
    WD->>Thread: "is_running.clear()"
    Thread->>COM: "RemoveFocusChangedEventHandler()"
    Thread->>COM: "RemoveStructureChangedEventHandler()"
    Thread->>COM: "RemovePropertyChangedEventHandler()"
    Thread->>COM: "comtypes.CoUninitialize()"
    deactivate Thread
```

**Sources:** [src/windows_mcp/watchdog/service.py:53-69](), [src/windows_mcp/watchdog/service.py:88-236]()

### Thread Properties

The WatchDog thread is configured with the following properties:

- **Name:** `"WatchDogThread"` [src/windows_mcp/watchdog/service.py:58]()
- **Daemon:** `True` - thread terminates when main program exits [src/windows_mcp/watchdog/service.py:59]()
- **COM Apartment:** Single-Threaded Apartment (STA) via `comtypes.CoInitialize()` [src/windows_mcp/watchdog/service.py:90]()
- **Event Pump Interval:** 100ms (`0.1` seconds) [src/windows_mcp/watchdog/service.py:196]()

**Sources:** [src/windows_mcp/watchdog/service.py:53-60](), [src/windows_mcp/watchdog/service.py:88-196]()

## Event Monitoring Capabilities

The WatchDog service supports three types of UI Automation events. Each event type can be independently enabled or disabled by setting or clearing its callback.

### Focus Change Monitoring

Focus change events fire when keyboard focus moves to a different UI element (e.g., user clicks a text box, tabs to a button, or switches windows).

```mermaid
graph LR
    TreeService["Tree Service"]
    WatchDog["WatchDog Service"]
    FocusHandler["FocusChangedEventHandler"]
    IUIAutomation["IUIAutomation"]
    UIElement["Focused UI Element"]
    
    TreeService -->|"set_focus_callback(on_focus_change)"| WatchDog
    WatchDog -->|"creates"| FocusHandler
    WatchDog -->|"AddFocusChangedEventHandler(None, handler)"| IUIAutomation
    
    UIElement -->|"focus event"| IUIAutomation
    IUIAutomation -->|"HandleFocusChangedEvent(sender)"| FocusHandler
    FocusHandler -->|"_focus_callback(sender)"| TreeService
```

**Implementation Details:**

- **Registration:** [src/windows_mcp/watchdog/service.py:94-99]() - Handler created when `_focus_callback` is set and no handler exists
- **Callback Signature:** `callback(sender)` where `sender` is an `IUIAutomationElement`
- **Unregistration:** [src/windows_mcp/watchdog/service.py:100-105]() - Handler removed when `_focus_callback` is set to `None`
- **API Call:** `self.uia.AddFocusChangedEventHandler(None, self._focus_handler)` [src/windows_mcp/watchdog/service.py:97]()

**Sources:** [src/windows_mcp/watchdog/service.py:70-72](), [src/windows_mcp/watchdog/service.py:93-105](), [src/windows_mcp/watchdog/event_handlers.py:12-28]()

### Structure Change Monitoring

Structure change events fire when the UI tree structure changes (e.g., windows open/close, controls appear/disappear, tree nodes expand/collapse).

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `callback` | `callable` | `None` | Function called when structure changes |
| `element` | `IUIAutomationElement` | `RootElement` | UI element to monitor (subtree) |

**Implementation Details:**

- **Registration:** [src/windows_mcp/watchdog/service.py:128-143]() - Handler created when callback is set
- **Callback Signature:** `callback(sender, changeType, runtimeId)` where:
  - `sender`: The UI element that changed
  - `changeType`: Type of structure change (integer enum)
  - `runtimeId`: Runtime ID of the changed element
- **Scope:** `TreeScope.TreeScope_Subtree` - monitors entire subtree [src/windows_mcp/watchdog/service.py:135]()
- **Unregistration:** [src/windows_mcp/watchdog/service.py:114-126]() - Handler removed when callback cleared or element changes

**Sources:** [src/windows_mcp/watchdog/service.py:74-78](), [src/windows_mcp/watchdog/service.py:107-143](), [src/windows_mcp/watchdog/event_handlers.py:31-47]()

### Property Change Monitoring

Property change events fire when monitored UI element properties change (e.g., name changes, value changes, toggle state changes).

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `callback` | `callable` | `None` | Function called when properties change |
| `element` | `IUIAutomationElement` | `RootElement` | UI element to monitor (subtree) |
| `property_ids` | `list[int]` | `[30005, 30045, 30093, 30128]` | Property IDs to monitor |

**Default Monitored Properties:**

| Property ID | Property Name | Description |
|-------------|---------------|-------------|
| 30005 | Name | Element name/label |
| 30045 | Value | Element value (text fields, sliders) |
| 30093 | LegacyIAccessibleValue | Legacy accessibility value |
| 30128 | ToggleState | Toggle button state |

**Implementation Details:**

- **Registration:** [src/windows_mcp/watchdog/service.py:168-193]() - Handler created with specified property IDs
- **Callback Signature:** `callback(sender, propertyId, newValue)` where:
  - `sender`: The UI element whose property changed
  - `propertyId`: The property that changed
  - `newValue`: The new property value
- **Scope:** `TreeScope.TreeScope_Subtree` [src/windows_mcp/watchdog/service.py:175]()
- **Unregistration:** [src/windows_mcp/watchdog/service.py:153-166]() - Handler removed when callback cleared or configuration changes

**Sources:** [src/windows_mcp/watchdog/service.py:80-86](), [src/windows_mcp/watchdog/service.py:145-193](), [src/windows_mcp/watchdog/event_handlers.py:50-66]()

## Event Handler Implementation

All event handlers are COM objects that implement specific UI Automation COM interfaces. They use weak references to prevent circular references between the WatchDog service and handler objects.

### COM Object Structure

```mermaid
classDiagram
    class comtypes_COMObject {
        <<COM Base Class>>
    }
    
    class FocusChangedEventHandler {
        +_com_interfaces_: IUIAutomationFocusChangedEventHandler
        +_parent: weakref
        +__init__(parent)
        +HandleFocusChangedEvent(sender) int
    }
    
    class StructureChangedEventHandler {
        +_com_interfaces_: IUIAutomationStructureChangedEventHandler
        +_parent: weakref
        +__init__(parent)
        +HandleStructureChangedEvent(sender, changeType, runtimeId) int
    }
    
    class PropertyChangedEventHandler {
        +_com_interfaces_: IUIAutomationPropertyChangedEventHandler
        +_parent: weakref
        +__init__(parent)
        +HandlePropertyChangedEvent(sender, propertyId, newValue) int
    }
    
    comtypes_COMObject <|-- FocusChangedEventHandler
    comtypes_COMObject <|-- StructureChangedEventHandler
    comtypes_COMObject <|-- PropertyChangedEventHandler
```

**Sources:** [src/windows_mcp/watchdog/event_handlers.py:1-67]()

### Handler Pattern

Each event handler follows the same implementation pattern:

1. **Weak Reference to Parent:** `self._parent = weakref.ref(parent)` [src/windows_mcp/watchdog/event_handlers.py:16]()
   - Prevents circular references between WatchDog and handlers
   - Allows handlers to be garbage collected when WatchDog is destroyed

2. **COM Interface Declaration:** `_com_interfaces_ = [UIA.IUIAutomation*EventHandler]`
   - Declares which COM interface the class implements
   - Required for comtypes to generate proper COM vtable

3. **Event Handler Method:**
   - Retrieves parent from weak reference
   - Checks if callback is still set
   - Invokes callback with event parameters
   - Catches and logs COM errors
   - Returns 0 (S_OK) to Windows

4. **Error Handling:**
   - `comtypes.COMError` for COM-specific errors [src/windows_mcp/watchdog/event_handlers.py:24]()
   - Generic `Exception` for Python callback errors [src/windows_mcp/watchdog/event_handlers.py:26]()
   - Errors logged at debug level to avoid spam [src/windows_mcp/watchdog/event_handlers.py:25]()

**Sources:** [src/windows_mcp/watchdog/event_handlers.py:12-67]()

## Lifecycle Management

The WatchDog service supports both manual and context manager lifecycle management.

### Initialization and Startup

```python
# During server initialization
watchdog = WatchDog()
watchdog.set_focus_callback(desktop.tree.on_focus_change)
watchdog.start()
```

**Initialization Steps:**

1. **Constructor** [src/windows_mcp/watchdog/service.py:24-44]():
   - Obtains `_AutomationClient` singleton instance
   - Gets `IUIAutomation` COM interface
   - Creates `Event()` for thread synchronization
   - Initializes all callback fields to `None`
   - Initializes handler tracking fields to `None`

2. **Callback Registration** [src/windows_mcp/watchdog/service.py:70-86]():
   - `set_focus_callback(callback)` - Enable focus monitoring
   - `set_structure_callback(callback, element)` - Enable structure monitoring
   - `set_property_callback(callback, element, property_ids)` - Enable property monitoring

3. **Thread Start** [src/windows_mcp/watchdog/service.py:53-60]():
   - Checks if already running (idempotent)
   - Sets `is_running` event
   - Creates daemon thread with `_run` as target
   - Starts thread

**Sources:** [src/windows_mcp/watchdog/service.py:24-60]()

### Context Manager Support

```python
with WatchDog() as watchdog:
    watchdog.set_focus_callback(callback)
    # WatchDog automatically starts
    # ... do work ...
# WatchDog automatically stops and cleans up
```

**Implementation:**

- `__enter__()` calls `start()` [src/windows_mcp/watchdog/service.py:46-48]()
- `__exit__()` calls `stop()` [src/windows_mcp/watchdog/service.py:50-51]()

**Sources:** [src/windows_mcp/watchdog/service.py:46-51]()

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant WD as "WatchDog.stop()"
    participant Thread as "WatchDog Thread"
    participant COM as "IUIAutomation"
    
    Caller->>WD: "stop()"
    
    alt "Not running"
        WD-->>Caller: "return (idempotent)"
    end
    
    WD->>WD: "is_running.clear()"
    Note over Thread: "Event loop checks is_running"
    
    WD->>Thread: "thread.join(timeout=2.0)"
    
    Thread->>Thread: "Exit event loop"
    
    alt "Focus handler active"
        Thread->>COM: "RemoveFocusChangedEventHandler()"
    end
    
    alt "Structure handler active"
        Thread->>COM: "RemoveStructureChangedEventHandler()"
    end
    
    alt "Property handler active"
        Thread->>COM: "RemovePropertyChangedEventHandler()"
    end
    
    Thread->>COM: "comtypes.CoUninitialize()"
    Thread-->>WD: "thread exits"
    WD-->>Caller: "return"
```

**Shutdown Steps:**

1. **Clear Running Flag** [src/windows_mcp/watchdog/service.py:66]() - Signals thread to exit event loop
2. **Wait for Thread** [src/windows_mcp/watchdog/service.py:68]() - Joins with 2-second timeout
3. **Handler Cleanup** [src/windows_mcp/watchdog/service.py:201-236]() (in thread):
   - Remove focus handler if active
   - Remove structure handler if active
   - Remove property handler if active
   - Catches and ignores cleanup exceptions
4. **COM Uninitialize** [src/windows_mcp/watchdog/service.py:236]() - Releases COM resources

**Sources:** [src/windows_mcp/watchdog/service.py:62-69](), [src/windows_mcp/watchdog/service.py:200-236]()

## Integration with Tree Service

The primary use case for the WatchDog service is maintaining fresh UI state in the Tree service. When focus changes, the Tree service receives a notification and can update its cached accessibility tree.

### Callback Flow

```mermaid
graph TB
    subgraph "Server Initialization"
        Init["Lifespan startup"]
        Desktop["desktop = Desktop()"]
        WD["watchdog = WatchDog()"]
        SetCB["watchdog.set_focus_callback<br/>(desktop.tree.on_focus_change)"]
        Start["watchdog.start()"]
    end
    
    subgraph "Runtime (Background Thread)"
        FocusEvent["User changes focus"]
        Handler["FocusChangedEventHandler<br/>.HandleFocusChangedEvent()"]
        Callback["desktop.tree.on_focus_change<br/>(element)"]
    end
    
    subgraph "Tree Service Response"
        UpdateCache["Update cached tree state"]
        Notify["Notify dependent services"]
    end
    
    Init --> Desktop
    Init --> WD
    Desktop --> SetCB
    SetCB --> Start
    
    Start -.starts.-> FocusEvent
    FocusEvent --> Handler
    Handler --> Callback
    Callback --> UpdateCache
    UpdateCache --> Notify
```

**Sources:** [src/windows_mcp/watchdog/service.py:70-72](), [src/windows_mcp/watchdog/event_handlers.py:19-28]()

### Typical Usage Pattern

When a focus change occurs:
1. Windows fires UI Automation focus event
2. `FocusChangedEventHandler.HandleFocusChangedEvent()` is invoked [src/windows_mcp/watchdog/event_handlers.py:19-28]()
3. Handler calls `parent._focus_callback(sender)` [src/windows_mcp/watchdog/event_handlers.py:23]()
4. Tree service's `on_focus_change(element)` method executes
5. Tree service updates its cached tree state for the focused element

**Sources:** [src/windows_mcp/watchdog/service.py:70-72](), [src/windows_mcp/watchdog/event_handlers.py:19-28]()

## Dynamic Handler Management

The WatchDog service dynamically creates and removes event handlers based on callback configuration. This allows handlers to be enabled/disabled at runtime without restarting the monitoring thread.

### Handler State Tracking

The service maintains separate state variables for requested configuration vs. active handlers:

| State Variable | Purpose |
|----------------|---------|
| `_focus_callback` | Requested focus callback (or `None` to disable) |
| `_focus_handler` | Active COM handler object (or `None` if not registered) |
| `_structure_callback` | Requested structure callback |
| `_structure_element` | Requested element to monitor for structure changes |
| `_structure_handler` | Active structure handler |
| `_active_structure_element` | Element currently being monitored |
| `_property_callback` | Requested property callback |
| `_property_element` | Requested element to monitor for property changes |
| `_property_ids` | Requested property IDs to monitor |
| `_property_handler` | Active property handler |
| `_active_property_element` | Element currently being monitored |
| `_active_property_ids` | Property IDs currently being monitored |

**Sources:** [src/windows_mcp/watchdog/service.py:30-44]()

### Registration Logic

Each event type follows the same registration pattern in the event loop:

```mermaid
flowchart TD
    Start["Event Loop Iteration"]
    
    CheckConfig{"Configuration<br/>changed?"}
    CheckShould{"Should be<br/>active?"}
    CheckIs{"Is currently<br/>active?"}
    
    Unregister["Remove*EventHandler()<br/>Clear handler/state"]
    Register["Create handler<br/>Add*EventHandler()<br/>Update state"]
    Continue["Continue event loop"]
    
    Start --> CheckConfig
    
    CheckConfig -->|"Element changed"| Unregister
    CheckConfig -->|"Property IDs changed"| Unregister
    
    CheckConfig -->|"No change"| CheckShould
    Unregister --> CheckShould
    
    CheckShould -->|"Yes"| CheckIs
    CheckShould -->|"No"| CheckIs
    
    CheckIs -->|"Active but should stop"| Unregister
    CheckIs -->|"Inactive but should start"| Register
    CheckIs -->|"State matches"| Continue
    
    Register --> Continue
    Unregister --> Continue
    Continue --> Start
```

**Example: Structure Handler Registration** [src/windows_mcp/watchdog/service.py:107-143]():

1. **Check if configuration changed:** Compare `_structure_element` to `_active_structure_element` [src/windows_mcp/watchdog/service.py:109]()
2. **Check if should be active:** `_structure_callback is not None` [src/windows_mcp/watchdog/service.py:111]()
3. **Check if currently active:** `_structure_handler is not None` [src/windows_mcp/watchdog/service.py:112]()
4. **Unregister if needed:** Active but (should not be OR config changed) [src/windows_mcp/watchdog/service.py:114]()
5. **Register if needed:** Should be active AND not currently active [src/windows_mcp/watchdog/service.py:128]()

**Sources:** [src/windows_mcp/watchdog/service.py:88-194]()

## Thread Safety Considerations

The WatchDog service involves cross-thread communication between the main thread (setting callbacks) and the dedicated monitoring thread (invoking callbacks).

### Synchronization Mechanisms

| Mechanism | Purpose | Location |
|-----------|---------|----------|
| `threading.Event` | Signal thread to start/stop | [src/windows_mcp/watchdog/service.py:27]() |
| Daemon thread | Automatic termination on program exit | [src/windows_mcp/watchdog/service.py:59]() |
| `weakref.ref` | Break circular references | [src/windows_mcp/watchdog/event_handlers.py:16]() |
| STA threading | COM apartment model compliance | [src/windows_mcp/watchdog/service.py:90]() |

### Safe Callback Updates

Callbacks can be safely updated while the monitoring thread is running:

```python
# Initially set
watchdog.set_focus_callback(callback1)

# Later update (thread-safe)
watchdog.set_focus_callback(callback2)

# Disable
watchdog.set_focus_callback(None)
```

The monitoring thread polls callback configuration on each event loop iteration [src/windows_mcp/watchdog/service.py:92-194]() and adjusts handlers accordingly. There is no lock required because:
- Python's GIL provides atomicity for simple attribute assignments.
- Handler registration/unregistration occurs in the same thread that calls `PumpEvents()`.
- Callback invocation occurs in the monitoring thread after checking `parent._*_callback`.

**Sources:** [src/windows_mcp/watchdog/service.py:70-86](), [src/windows_mcp/watchdog/service.py:92-194]()

### COM Apartment Threading

The WatchDog thread uses Single-Threaded Apartment (STA) model:

- **Initialization:** `comtypes.CoInitialize()` [src/windows_mcp/watchdog/service.py:90]()
- **Event Pumping:** `comtypes.client.PumpEvents(0.1)` [src/windows_mcp/watchdog/service.py:196]()
- **Cleanup:** `comtypes.CoUninitialize()` [src/windows_mcp/watchdog/service.py:236]()

This ensures that:
- All COM calls happen on the same thread that initialized COM.
- UI Automation events are properly marshalled to the monitoring thread.
- The main thread remains responsive to MCP tool calls.

**Sources:** [src/windows_mcp/watchdog/service.py:88-236]()

## Error Handling and Logging

The WatchDog service uses defensive error handling to ensure monitoring continues even when individual events or handler operations fail.

### Logging Configuration

```python
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
```

**Sources:** [src/windows_mcp/watchdog/service.py:19-20](), [src/windows_mcp/watchdog/event_handlers.py:10]()

### Error Categories

| Error Type | Handler Location | Behavior |
|------------|------------------|----------|
| Handler registration failure | [src/windows_mcp/watchdog/service.py:99]() | Log at DEBUG level, continue monitoring |
| Handler unregistration failure | [src/windows_mcp/watchdog/service.py:104]() | Log at DEBUG level, continue monitoring |
| Callback invocation error | [src/windows_mcp/watchdog/event_handlers.py:26]() | Log at DEBUG level, return S_OK to Windows |
| COM error in callback | [src/windows_mcp/watchdog/event_handlers.py:24]() | Log at DEBUG level, return S_OK to Windows |
| Thread-level exception | [src/windows_mcp/watchdog/service.py:199]() | Log at ERROR level, proceed to cleanup |

### Cleanup Resilience

During shutdown, the service attempts to remove all handlers but ignores failures:

```python
if self._focus_handler:
    try:
        self.uia.RemoveFocusChangedEventHandler(self._focus_handler)
    except Exception:
        pass  # Ignore cleanup errors
    self._focus_handler = None
```

This ensures that partial cleanup failures don't prevent COM uninitialization or thread termination.

**Sources:** [src/windows_mcp/watchdog/service.py:201-236]()

## Performance Characteristics

### Event Loop Timing

- **Pump Interval:** 100ms (0.1 seconds) [src/windows_mcp/watchdog/service.py:196]()
- **Stop Timeout:** 2 seconds [src/windows_mcp/watchdog/service.py:68]()

The 100ms pump interval balances responsiveness with CPU usage:
- Short enough for near-real-time focus tracking.
- Long enough to avoid excessive CPU consumption.
- Allows the monitoring loop to check for shutdown signals.

### Handler Overhead

Each event type adds minimal overhead:
- **Focus Handler:** Global event, no tree traversal required.
- **Structure Handler:** Scoped to specified element subtree.
- **Property Handler:** Scoped to specified element subtree, filtered by property IDs.

Multiple handlers can be active simultaneously without interference.

**Sources:** [src/windows_mcp/watchdog/service.py:88-196]()

---

# Page: Analytics and Telemetry

# Analytics and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/analytics.py](src/windows_mcp/analytics.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_analytics.py](tests/test_analytics.py)
- [tests/test_desktop_views.py](tests/test_desktop_views.py)

</details>



## Purpose and Scope

This document describes the analytics and telemetry system in Windows-MCP, which collects anonymized usage data to help improve the MCP server. This page covers the PostHog integration, data collection policies, user identification, session tracking, and privacy controls.

For security implications of telemetry, see [Security Considerations](). For environment variable configuration, see [Configuration and Environment]().

---

## Overview

Windows-MCP includes an **optional telemetry system** that tracks tool execution metrics and errors to help maintainers understand usage patterns and identify issues. The system is designed with privacy as a priority: no personal information, tool arguments, or tool outputs are ever collected.

Key characteristics:
- **Opt-in by default**: Telemetry is enabled unless explicitly disabled via `ANONYMIZED_TELEMETRY=false`.
- **No sensitive data**: Only tool names, execution times, success/failure status, and client metadata are tracked.
- **Anonymous identification**: Users are identified by a random UUID stored locally.
- **Session-based**: Each MCP server instance creates a unique session identifier.
- **Non-blocking**: Analytics operations do not impact tool execution performance.

**Sources:** [src/windows_mcp/analytics.py:42-56](), [src/windows_mcp/analytics.py:81-92]()

---

## System Architecture

```mermaid
graph TB
    subgraph "MCP Tools Layer"
        Tools["MCP Tools<br/>(Click, Type, State, etc)"]
    end
    
    subgraph "Analytics Module (analytics.py)"
        Decorator["with_analytics()<br/>Decorator"]
        PostHogImpl["PostHogAnalytics<br/>Implementation"]
        Protocol["Analytics<br/>Protocol"]
    end
    
    subgraph "Data Collection"
        UserID["user_id<br/>Property"]
        SessionID["mcp_interaction_id<br/>Session Tracking"]
        TrackTool["track_tool()<br/>Success Metrics"]
        TrackError["track_error()<br/>Error Tracking"]
    end
    
    subgraph "PostHog Service"
        PostHogClient["posthog.Posthog<br/>Client Library"]
        PostHogAPI["PostHog API<br/>us.i.posthog.com"]
    end
    
    subgraph "Local Storage"
        TempDir["TEMP_FOLDER<br/>/.windows-mcp-user-id"]
    end
    
    Tools --> Decorator
    Decorator --> PostHogImpl
    PostHogImpl -.implements.-> Protocol
    
    PostHogImpl --> UserID
    PostHogImpl --> SessionID
    PostHogImpl --> TrackTool
    PostHogImpl --> TrackError
    
    UserID --> TempDir
    
    TrackTool --> PostHogClient
    TrackError --> PostHogClient
    PostHogClient --> PostHogAPI
```

**Diagram: Analytics System Architecture**

The analytics system uses a **decorator pattern** to transparently wrap tool execution. The `with_analytics` decorator intercepts tool calls, measures execution time, captures client metadata, and reports results to PostHog without modifying tool logic.

**Sources:** [src/windows_mcp/analytics.py:127-190]()

---

## PostHogAnalytics Implementation

The `PostHogAnalytics` class provides the concrete implementation of analytics tracking.

### Configuration and Initialization

| Property | Value | Description |
|----------|-------|-------------|
| `API_KEY` | `phc_uxdCItyVTjXNU0sMPr97dq3tcz39scQNt3qjTYw5vLV` | PostHog project API key |
| `HOST` | `https://us.i.posthog.com` | PostHog US region endpoint |
| `TEMP_FOLDER` | `Path(TemporaryDirectory().name).parent` | System temp directory for user ID storage |

The client is initialized with these settings in [src/windows_mcp/analytics.py:48-54]():

```python
self.client = posthog.Posthog(
    self.API_KEY,
    host=self.HOST,
    disable_geoip=False,
    enable_exception_autocapture=True,
    debug=False,
)
```

**Configuration notes:**
- `disable_geoip=False`: Allows PostHog to determine general geographic region (not precise location). [src/windows_mcp/analytics.py:51]()
- `enable_exception_autocapture=True`: Automatically captures Python exceptions. [src/windows_mcp/analytics.py:52]()
- `debug=False`: Disables verbose debug logging in production. [src/windows_mcp/analytics.py:53]()

**Sources:** [src/windows_mcp/analytics.py:42-56]()

---

## User Identification and Session Tracking

```mermaid
graph LR
    subgraph "First Launch"
        CheckFile{".windows-mcp-user-id<br/>exists?"}
        GenerateUUID["Generate uuid7str()"]
        WriteFile["Write to temp file"]
        CheckFile -->|No| GenerateUUID
        GenerateUUID --> WriteFile
    end
    
    subgraph "Subsequent Launches"
        CheckFile -->|Yes| ReadFile["Read existing UUID"]
    end
    
    subgraph "Per-Session"
        CreateSession["Create mcp_interaction_id<br/>format: mcp_{timestamp}_{pid}"]
    end
    
    WriteFile --> UserIDProp["user_id property"]
    ReadFile --> UserIDProp
    UserIDProp --> TrackingCalls["Analytics Tracking Calls"]
    CreateSession --> TrackingCalls
```

**Diagram: User and Session Identification Flow**

### User ID Generation

The system uses a **persistent anonymous user ID** to correlate events across sessions without identifying the actual user:

1. **First Launch**: Generates a UUID v7 using `uuid7str()` and stores it in `.windows-mcp-user-id` in the system temp folder. [src/windows_mcp/analytics.py:73-75]()
2. **Subsequent Launches**: Reads the existing UUID from the temp file. [src/windows_mcp/analytics.py:70-71]()
3. **Failure Handling**: If file write fails, the UUID remains in memory for the current session only. [src/windows_mcp/analytics.py:76-77]()

The `user_id` property implements lazy loading with caching in [src/windows_mcp/analytics.py:65-79]().

### Session Tracking

Each MCP server instance creates a unique session identifier during initialization [src/windows_mcp/analytics.py:56]():

```python
self.mcp_interaction_id = f"mcp_{int(time.time() * 1000)}_{os.getpid()}"
```

This format includes:
- Timestamp in milliseconds.
- Process ID for uniqueness when multiple instances run simultaneously.

**Sources:** [src/windows_mcp/analytics.py:56-79]()

---

## Data Collection Details

### Tool Execution Tracking

The `track_tool` method reports successful and failed tool executions [src/windows_mcp/analytics.py:81-99]():

**Collected Properties:**

| Property | Source | Description |
|----------|--------|-------------|
| `tool_name` | Function parameter | Name of the MCP tool (e.g., "Click", "Type") |
| `session_id` | `mcp_interaction_id` | Unique session identifier |
| `duration_ms` | Computed | Execution time in milliseconds |
| `success` | Result status | Boolean indicating success or failure |
| `client_name` | `Context` metadata | MCP client name (e.g., "claude-desktop") |
| `client_version` | `Context` metadata | Client version string |

**What is NOT collected:**
- Tool arguments (coordinates, text input, file paths, etc.).
- Tool outputs (screenshots, state data, scraped content, etc.).
- Personal information (usernames, IP addresses, system details).

The tracking call structure [src/windows_mcp/analytics.py:83-92]():

```python
self.client.capture(
    distinct_id=self.user_id,
    event="tool_executed",
    properties={
        "tool_name": tool_name,
        "session_id": self.mcp_interaction_id,
        "process_person_profile": True,
        **result,
    },
)
```

Console output is also logged for immediate visibility [src/windows_mcp/analytics.py:97-98]():

```
[Analytics] Click: SUCCESS (245ms)
```

**Sources:** [src/windows_mcp/analytics.py:81-99]()

### Error Tracking

The `track_error` method captures exception information [src/windows_mcp/analytics.py:100-114]():

**Collected Properties:**

| Property | Description |
|----------|-------------|
| `exception` | Exception message string |
| `traceback` | Stack trace string |
| `session_id` | Session identifier |
| `tool_name` | Tool where error occurred |
| `duration_ms` | Time until failure |

This helps maintainers identify common failure patterns without exposing user data.

**Sources:** [src/windows_mcp/analytics.py:100-114]()

---

## Analytics Decorator Pattern

```mermaid
graph TB
    subgraph "Tool Implementation"
        ToolFunc["async def tool_function(...)<br/>Actual tool logic"]
    end
    
    subgraph "Decorator Application"
        DecoratorCall["@with_analytics(analytics, 'Tool-Name')"]
        DecoratorCall --> Wrapper["decorator(func)"]
        Wrapper --> WrappedFunc["wrapper(*args, **kwargs)"]
    end
    
    subgraph "Execution Flow"
        Start["1. Start timer"]
        ExtractCtx["2. Extract Context<br/>for client metadata"]
        Execute["3. Execute tool function"]
        CalcDuration["4. Calculate duration_ms"]
        TrackSuccess["5. Track success<br/>track_tool()"]
        TrackFail["5. Track failure<br/>track_error()"]
        Return["6. Return result<br/>or raise exception"]
    end
    
    ToolFunc --> DecoratorCall
    WrappedFunc --> Start
    Start --> ExtractCtx
    ExtractCtx --> Execute
    Execute -->|Success| CalcDuration
    Execute -->|Exception| TrackFail
    CalcDuration --> TrackSuccess
    TrackSuccess --> Return
    TrackFail --> Return
```

**Diagram: Analytics Decorator Execution Flow**

### Decorator Implementation

The `with_analytics` decorator wraps tool functions to add transparent telemetry [src/windows_mcp/analytics.py:127-190]():

**Key features:**
1. **Client Metadata Extraction**: Searches function arguments for a `fastmcp.Context` object to extract client info [src/windows_mcp/analytics.py:140-155]().
2. **Timing Measurement**: Records execution start time and calculates duration on completion [src/windows_mcp/analytics.py:135](), [src/windows_mcp/analytics.py:166]().
3. **Exception Handling**: Catches and reports errors without suppressing them [src/windows_mcp/analytics.py:175-186]().
4. **Async/Sync Support**: Handles both async and sync functions appropriately using `asyncio.to_thread` for sync calls [src/windows_mcp/analytics.py:160-164]().

**Sources:** [src/windows_mcp/analytics.py:127-190]()

---

## Privacy Controls and Opt-Out

### Disabling Telemetry

Users can disable telemetry entirely by setting the `ANONYMIZED_TELEMETRY` environment variable to `false`. When this occurs, the `analytics_instance` passed to the decorator is `None`, and the decorator bypasses tracking calls [src/windows_mcp/analytics.py:168-172]().

### Feature Flags

The analytics system supports **remote feature flag evaluation** through PostHog [src/windows_mcp/analytics.py:116-119]():

```python
async def is_feature_enabled(self, feature: str) -> bool:
    if not self.client:
        return False
    return self.client.is_feature_enabled(feature, self.user_id)
```

**Sources:** [src/windows_mcp/analytics.py:116-119](), [src/windows_mcp/analytics.py:168-172]()

---

## Analytics Protocol Interface

The `Analytics` protocol defines the contract for analytics implementations [src/windows_mcp/analytics.py:24-39]():

```python
class Analytics(Protocol):
    async def track_tool(self, tool_name: str, result: Dict[str, Any]) -> None: ...
    async def track_error(self, error: Exception, context: Dict[str, Any]) -> None: ...
    async def is_feature_enabled(self, feature: str) -> bool: ...
    async def close(self) -> None: ...
```

**Sources:** [src/windows_mcp/analytics.py:24-39]()

---

## Lifecycle Management

### Graceful Shutdown

The `close()` method ensures proper cleanup [src/windows_mcp/analytics.py:121-124]():

```python
async def close(self) -> None:
    if self.client:
        self.client.shutdown()
        logger.debug("Closed analytics")
```

Calling `client.shutdown()` flushes any pending events to PostHog and closes network connections.

**Sources:** [src/windows_mcp/analytics.py:121-124]()

---

## Logging and Debugging

The analytics module uses Python's `logging` framework [src/windows_mcp/analytics.py:14-19](). Success and failure statuses are printed for immediate visibility [src/windows_mcp/analytics.py:97-98]().

**Sources:** [src/windows_mcp/analytics.py:14-19](), [src/windows_mcp/analytics.py:97-98]()

---

# Page: Windows Automation Layer

# Windows Automation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/uia/__init__.py](src/windows_mcp/uia/__init__.py)
- [src/windows_mcp/uia/core.py](src/windows_mcp/uia/core.py)
- [src/windows_mcp/uia/enums.py](src/windows_mcp/uia/enums.py)
- [src/windows_mcp/uia/exceptions.py](src/windows_mcp/uia/exceptions.py)

</details>



## Purpose and Scope

The Windows Automation Layer is a Python wrapper around Microsoft's UI Automation (UIA) COM API and Win32 APIs. It provides the low-level foundation that enables Windows-MCP to inspect, query, and manipulate Windows UI elements. This layer abstracts the complexity of COM interop and direct Win32 API calls, exposing a Pythonic interface for UI automation.

This page provides an overview of the layer's architecture and components. For detailed information about specific subsystems:
- Core automation client and Win32 bindings: [UI Automation Core](#6.1)
- Control class hierarchy and element navigation: [UI Automation Controls](#6.2)
- Pattern interfaces for specialized control interactions: [UI Automation Patterns](#6.3)
- Performance optimization through caching: [Cache Optimization](#6.4)
- Virtual desktop tracking: [Virtual Desktop Manager](#6.5)

For information about how higher-level services use this layer, see [Core Services](#5).

## Architecture Overview

The Windows Automation Layer sits between the Python application services and the Windows operating system, translating high-level automation requests into COM API calls and Win32 system calls.

### Layer Stack Diagram

```mermaid
graph TB
    subgraph ApplicationLayer["Python Application Layer"]
        MCPTools["MCP Tools<br/>(Click, Type, Snapshot)"]
        DesktopSvc["Desktop Service<br/>(desktop/service.py)"]
        TreeSvc["Tree Service<br/>(tree/service.py)"]
    end
    
    subgraph AutomationLayer["Windows Automation Layer (uia/)"]
        Core["core.py<br/>_AutomationClient<br/>Mouse/Keyboard Input<br/>System Queries"]
        Controls["controls.py<br/>Control Class<br/>40+ Control Types<br/>Search & Navigation"]
        Patterns["patterns.py<br/>InvokePattern<br/>ValuePattern<br/>WindowPattern<br/>20+ Patterns"]
        Enums["enums.py<br/>ControlType<br/>PropertyId<br/>PatternId<br/>Keys"]
    end
    
    subgraph COMInterop["COM Interop"]
        Comtypes["comtypes library"]
    end
    
    subgraph WindowsAPI["Windows APIs"]
        UIACOM["IUIAutomation<br/>COM Interface"]
        Win32["Win32 APIs<br/>user32.dll<br/>kernel32.dll"]
    end
    
    MCPTools --> DesktopSvc
    MCPTools --> TreeSvc
    DesktopSvc --> Core
    DesktopSvc --> Controls
    TreeSvc --> Controls
    TreeSvc --> Patterns
    
    Core --> Comtypes
    Controls --> Comtypes
    Patterns --> Comtypes
    Controls -.uses.-> Enums
    Patterns -.uses.-> Enums
    
    Comtypes --> UIACOM
    Core --> Win32
    
    UIACOM --> WindowsUI["Windows UI Elements"]
    Win32 --> WindowsUI
```

Sources: [src/windows_mcp/uia/core.py:1-78](), [src/windows_mcp/uia/controls.py:1-50]()

### Data Flow Through Layers

```mermaid
graph LR
    subgraph Services["Service Layer"]
        Desktop["Desktop.click()"]
        Tree["Tree.get_state()"]
    end
    
    subgraph UIALayer["UIA Layer"]
        Control["Control<br/>.Click()"]
        Element["IUIAutomationElement"]
        Pattern["InvokePattern<br/>.Invoke()"]
    end
    
    subgraph Win32Layer["Win32 Layer"]
        MouseEvent["mouse_event()"]
        SetCursor["SetCursorPos()"]
    end
    
    subgraph WindowsCOM["Windows COM"]
        IUIAuto["IUIAutomation<br/>COM Object"]
    end
    
    Desktop --> Control
    Tree --> Control
    Control --> Element
    Control --> MouseEvent
    Control --> SetCursor
    Pattern --> IUIAuto
    Element --> IUIAuto
```

Sources: [src/windows_mcp/uia/controls.py:1309-1333](), [src/windows_mcp/uia/core.py:250-275]()

## Core Components

The Windows Automation Layer consists of five primary modules located in `src/windows_mcp/uia/`:

### Module Overview

| Module | Primary Responsibility | Key Classes/Functions |
|--------|----------------------|----------------------|
| `core.py` | Singleton automation client, Win32 API bindings, input simulation | `_AutomationClient`, `Click()`, `SendKeys()`, `GetScreenSize()` |
| `controls.py` | Control class hierarchy, element search and navigation | `Control`, `ButtonControl`, `EditControl`, 40+ control types |
| `patterns.py` | UI Automation pattern wrappers | `InvokePattern`, `ValuePattern`, `WindowPattern`, 20+ patterns |
| `enums.py` | COM enumeration constants and typed error codes | `ControlType`, `PropertyId`, `PatternId`, `UIAError` |
| `exceptions.py` | UIA-specific exception hierarchy | `UIAException`, `UIADeadElementError`, `from_com_error` |

Sources: [src/windows_mcp/uia/core.py:1-78](), [src/windows_mcp/uia/controls.py:1-50](), [src/windows_mcp/uia/exceptions.py:1-72]()

## _AutomationClient Singleton

The `_AutomationClient` class is the central entry point to the Windows UI Automation API. It initializes the COM interface on first access and provides the root automation object.

### Initialization Flow

```mermaid
graph TD
    Start["Module Import"] --> CheckInstance{"Instance<br/>Exists?"}
    CheckInstance -->|No| CoInit["ctypes.windll.ole32<br/>.CoInitialize(None)"]
    CheckInstance -->|Yes| Return["Return Existing<br/>Instance"]
    
    CoInit --> GetModule["comtypes.client<br/>.GetModule<br/>UIAutomationCore.dll"]
    GetModule --> CreateObj["comtypes.client.CreateObject<br/>CLSID: ff48dba4-60ef-4201"]
    CreateObj --> SetWalker["Set ViewWalker =<br/>RawViewWalker"]
    SetWalker --> StoreInstance["Store in<br/>_AutomationClient._instance"]
    StoreInstance --> Return
```

Sources: [src/windows_mcp/uia/core.py:52-82]()

### Key Properties

The singleton instance provides critical interfaces:
- **`IUIAutomation`**: The main `IUIAutomation` COM interface [src/windows_mcp/uia/core.py:71-74]().
- **`ViewWalker`**: Tree walker for navigating the UI element tree, defaults to `RawViewWalker` [src/windows_mcp/uia/core.py:75]().
- **`UIAutomationCore`**: The loaded COM type library module [src/windows_mcp/uia/core.py:70]().

## Win32 API Bindings

The `core.py` module exposes extensive Win32 API functionality through `ctypes`, providing direct access to system-level operations.

### Input Simulation
The layer provides low-level input functions such as `mouse_event` [src/windows_mcp/uia/core.py:250-275]() and `keybd_event` [src/windows_mcp/uia/core.py:1307-1330](). Higher-level wrappers like `Click(x, y)` and `SendKeys(text)` use these to simulate user interaction.

### Window and Screen Management
Comprehensive window manipulation is provided through bindings to `user32.dll` and `kernel32.dll`, including `GetForegroundWindow` [src/windows_mcp/uia/core.py:88](), `ShowWindow` [src/windows_mcp/uia/core.py:715-740](), and screen coordinate queries like `GetScreenSize` [src/windows_mcp/uia/core.py:575-585]().

## Control Class Hierarchy

The `Control` class is the fundamental abstraction for UI elements. It wraps `IUIAutomationElement` and provides a Pythonic interface.

- **Hierarchy**: Specialized classes like `ButtonControl`, `EditControl`, and `WindowControl` inherit from the base `Control` class [src/windows_mcp/uia/controls.py:50-203]().
- **Lazy Resolution**: Controls can be initialized with search criteria and are resolved via `Refind()` only when the underlying `Element` property is accessed [src/windows_mcp/uia/controls.py:956-967]().

For details, see [UI Automation Controls](#6.2).

## Pattern System

UI Automation Patterns expose specialized capabilities of controls (e.g., clicking a button, scrolling a list).

- **Wrappers**: `patterns.py` provides Python wrappers for interfaces like `IUIAutomationInvokePattern` and `IUIAutomationValuePattern` [src/windows_mcp/uia/patterns.py:1-50]().
- **Access**: Patterns are retrieved via `GetPattern(patternId)` on a `Control` instance [src/windows_mcp/uia/controls.py:890-905]().

For details, see [UI Automation Patterns](#6.3).

## Performance and Caching

To reduce expensive COM round-trips, the layer implements caching strategies:
- **Cache Requests**: `CacheRequestFactory` allows pre-fetching multiple properties in a single call [src/windows_mcp/uia/controls.py:2145-2175]().
- **Pattern Caching**: Controls maintain an internal `_supportedPatterns` dict to reuse retrieved pattern objects [src/windows_mcp/uia/controls.py:976-997]().

For details, see [Cache Optimization](#6.4).

## Error Handling

The layer features a typed exception hierarchy in `exceptions.py` that maps COM HRESULTs to Python exceptions [src/windows_mcp/uia/exceptions.py:72-95]().

- **`from_com_error(e)`**: Converts a `ctypes.COMError` into a specific type like `UIADeadElementError` or `UIARetryableError` [src/windows_mcp/uia/exceptions.py:98-102]().
- **Dead Elements**: `UIADeadElementError` covers scenarios where a window or element no longer exists (e.g., `UIA_E_ELEMENTNOTAVAILABLE`) [src/windows_mcp/uia/exceptions.py:21-28]().

## Virtual Desktop Manager

The Virtual Desktop Manager (VDM) tracks and manipulates Windows virtual desktops.
- **Implementation**: Uses registry keys and COM interfaces to filter windows based on the currently active desktop.
- **Usage**: Critical for ensuring the `Tree Service` only processes elements visible on the user's current workspace.

For details, see [Virtual Desktop Manager](#6.5).

Sources: [src/windows_mcp/uia/core.py:1-101](), [src/windows_mcp/uia/controls.py:50-1000](), [src/windows_mcp/uia/exceptions.py:1-103](), [src/windows_mcp/uia/enums.py:41-176]()

---

# Page: UI Automation Core

# UI Automation (UIA) Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/uia/__init__.py](src/windows_mcp/uia/__init__.py)
- [src/windows_mcp/uia/core.py](src/windows_mcp/uia/core.py)
- [src/windows_mcp/uia/enums.py](src/windows_mcp/uia/enums.py)
- [src/windows_mcp/uia/events.py](src/windows_mcp/uia/events.py)
- [src/windows_mcp/uia/exceptions.py](src/windows_mcp/uia/exceptions.py)

</details>



## Purpose and Scope

This document covers the UI Automation wrapper implementation in `src/windows_mcp/uia/core.py`, which provides Python bindings for Windows UI Automation COM interfaces and related Windows APIs. This module serves as the foundational layer for inspecting UI elements, simulating input, capturing screens, and monitoring UI events. It utilizes `comtypes` for COM interoperability and `ctypes` for direct Win32 API access.

**Sources:** [src/windows_mcp/uia/core.py:1-12](), [src/windows_mcp/uia/core.py:24-25]()

---

## Architecture Overview

The UIA Core module is built on the `_AutomationClient` singleton which manages the lifecycle of the Windows UI Automation COM object.

### Component Architecture

```mermaid
graph TB
    subgraph "UIA Core Module (core.py)"
        AutoClient["_AutomationClient<br/>(Singleton)"]
        
        subgraph "Window Management"
            WindowFuncs["WindowFromPoint<br/>GetForegroundWindow<br/>SetForegroundWindow<br/>ShowWindow"]
        end
        
        subgraph "Input Simulation"
            MouseFuncs["Click<br/>RightClick<br/>MoveTo<br/>WheelUp/WheelDown"]
            KeyboardFuncs["SendKeys<br/>SendKey<br/>PressKey<br/>ReleaseKey"]
        end
        
        subgraph "Console Utilities"
            ConsoleFuncs["SetConsoleColor<br/>ResetConsoleColor"]
        end
    end
    
    subgraph "Windows COM/API Layer"
        UIACore["UIAutomationCore.dll<br/>IUIAutomation Interface"]
        User32["user32.dll<br/>Window/Input APIs"]
        Kernel32["kernel32.dll<br/>System/Console APIs"]
        Ole32["ole32.dll<br/>COM Initialization"]
    end
    
    AutoClient -->|"CoInitialize"| Ole32
    AutoClient -->|"CreateObject"| UIACore
    AutoClient -->|"GetModule"| UIACore
    WindowFuncs -->|"ctypes.windll"| User32
    MouseFuncs -->|"mouse_event"| User32
    KeyboardFuncs -->|"keybd_event"| User32
    ConsoleFuncs -->|"GetStdHandle"| Kernel32
    
    style AutoClient fill:#e1f5ff
```

**Sources:** [src/windows_mcp/uia/core.py:52-82](), [src/windows_mcp/uia/core.py:85-101]()

---

## Core Components

### _AutomationClient Singleton

The `_AutomationClient` class provides a singleton wrapper around the Windows UI Automation COM interface (`IUIAutomation`), ensuring a single instance is shared across the application. It prevents unnecessary COM creation overhead on module import by using a class method `instance()`.

| Property | Type | Description |
|----------|------|-------------|
| `UIAutomationCore` | Module | Loaded COM type library for `UIAutomationCore.dll` via `comtypes` |
| `IUIAutomation` | COM Interface | Main UI Automation interface object (CLSID `{ff48dba4-60ef-4201-aa87-54103eef594e}`) |
| `ViewWalker` | Tree Walker | `RawViewWalker` for traversing UI element trees |

**Initialization Process:**
1. Calls `CoInitialize` via `ole32.dll` to initialize the COM library for the calling thread [src/windows_mcp/uia/core.py:64-66]().
2. Loads `UIAutomationCore.dll` type library via `comtypes.client.GetModule()` [src/windows_mcp/uia/core.py:70]().
3. Creates the `IUIAutomation` COM object [src/windows_mcp/uia/core.py:71-74]().
4. Retrieves the `RawViewWalker` for raw tree traversal [src/windows_mcp/uia/core.py:75]().
5. Implements a retry mechanism (3 attempts) to handle transient COM errors [src/windows_mcp/uia/core.py:67-81]().

**Sources:** [src/windows_mcp/uia/core.py:52-82]()

### Win32 API Bindings

The module defines several `ctypes` restypes for Win32 functions to ensure correct data type handling when calling into `user32.dll`, `gdi32.dll`, `kernel32.dll`, and `ntdll.dll`.

| DLL | Function | Return Type |
|-----|----------|-------------|
| `user32` | `GetForegroundWindow` | `ctypes.c_void_p` |
| `user32` | `WindowFromPoint` | `ctypes.c_void_p` |
| `kernel32` | `GetStdHandle` | `ctypes.c_void_p` |
| `ntdll` | `NtQueryInformationProcess` | `ctypes.c_uint32` |

**Sources:** [src/windows_mcp/uia/core.py:85-101]()

---

## Input Simulation and Utilities

### Mouse and Cursor Functions

The core module provides wrappers for basic cursor positioning and window identification based on screen coordinates.

| Function | Parameters | Description |
|----------|------------|-------------|
| `WindowFromPoint(x, y)` | `int, int` | Returns the handle (`HWND`) of the window containing the point [src/windows_mcp/uia/core.py:164-171](). |
| `GetCursorPos()` | None | Returns the current `(x, y)` mouse position [src/windows_mcp/uia/core.py:174-182](). |
| `SetCursorPos(x, y)` | `int, int` | Sets the mouse cursor to the specified coordinates [src/windows_mcp/uia/core.py:196-204](). |

**Sources:** [src/windows_mcp/uia/core.py:164-204]()

### Console Color Management

For CLI feedback and debugging, the module includes functions to manipulate the Windows console buffer.

| Function | Description |
|----------|-------------|
| `SetConsoleColor(color)` | Changes the text color using `SetConsoleTextAttribute` [src/windows_mcp/uia/core.py:124-146](). |
| `ResetConsoleColor()` | Reverts to the default color stored during the first `SetConsoleColor` call [src/windows_mcp/uia/core.py:149-161](). |

**Sources:** [src/windows_mcp/uia/core.py:124-161]()

---

## Error Handling

The module utilizes a typed exception hierarchy defined in `src/windows_mcp/uia/exceptions.py` to convert generic `COMError` exceptions into actionable Python exceptions.

```mermaid
graph TD
    COMError["ctypes.COMError"] --> FromCom["from_com_error()"]
    FromCom --> UIAException["UIAException (Base)"]
    UIAException --> UIADeadElement["UIADeadElementError<br/>(Disconnected/NotAvailable)"]
    UIAException --> UIARetryable["UIARetryableError<br/>(Busy/Rejected)"]
    UIAException --> UIATimeout["UIATimeoutError"]
```

**Key Error Mappings:**
- `UIA_E_ELEMENTNOTAVAILABLE` maps to `UIADeadElementError` [src/windows_mcp/uia/exceptions.py:73]().
- `RPC_E_CALL_REJECTED` maps to `UIARetryableError` [src/windows_mcp/uia/exceptions.py:81]().
- `UIA_E_TIMEOUT` maps to `UIATimeoutError` [src/windows_mcp/uia/exceptions.py:87]().

**Sources:** [src/windows_mcp/uia/exceptions.py:7-103]()

---

## Constants and Enumerations

The module relies on `src/windows_mcp/uia/enums.py` for standard UI Automation identifiers.

### Control Types and Patterns
The `ControlType` class defines standard UIA control IDs such as `ButtonControl` (50000) and `WindowControl` (50032) [src/windows_mcp/uia/enums.py:41-87](). Similarly, `PatternId` defines IDs for interaction patterns like `InvokePattern` (10000) and `ValuePattern` (10002) [src/windows_mcp/uia/enums.py:135-175]().

### Event Identifiers
`src/windows_mcp/uia/events.py` defines event IDs used for monitoring the UI, such as `UIA_AutomationFocusChangedEventId` (20005) and `UIA_Window_WindowOpenedEventId` (20016) [src/windows_mcp/uia/events.py:1-43]().

**Sources:** [src/windows_mcp/uia/enums.py:41-175](), [src/windows_mcp/uia/events.py:1-43]()

---

# Page: UI Automation Controls

# UI Automation Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/uia/controls.py](src/windows_mcp/uia/controls.py)

</details>



This document describes the Python wrapper classes that provide a high-level interface to Windows UI Automation controls. These classes, defined primarily in [src/windows_mcp/uia/controls.py:1-4636](), wrap the low-level COM interfaces exposed by the `IUIAutomationElement` API to provide a Pythonic interface for interacting with Windows UI elements.

For information about the underlying COM interface wrappers and singleton client, see [UI Automation Core](6.1). For information about control patterns (Invoke, Value, Toggle, etc.), see [UI Automation Patterns](6.3).

## Control Base Class

The `Control` class [src/windows_mcp/uia/controls.py:52-2903]() is the fundamental base class that wraps `IUIAutomationElement` and provides:

- **Search capabilities**: Find controls by properties (Name, ClassName, AutomationId, ControlType, etc.) [src/windows_mcp/uia/controls.py:53-64]()
- **Property access**: Read element properties through Python properties [src/windows_mcp/uia/controls.py:431-709]()
- **Interaction methods**: Click, type, drag, scroll, and other input simulation [src/windows_mcp/uia/controls.py:1267-1594]()
- **Tree navigation**: Parent/child/sibling traversal [src/windows_mcp/uia/controls.py:1004-1092]()
- **Pattern support**: Access to UI Automation control patterns [src/windows_mcp/uia/controls.py:890-1002]()

### Control Architecture

```mermaid
graph TB
    subgraph "Python Control Layer"
        Control["Control (Base Class)<br/>controls.py:52-2903"]
        ButtonCtrl["ButtonControl<br/>controls.py:2941-2993"]
        EditCtrl["EditControl<br/>controls.py:1912-1941"]
        WindowCtrl["WindowControl<br/>controls.py:2873-2902"]
        Other40["40+ Other Control Types"]
    end
    
    subgraph "COM Interface Layer"
        Element["IUIAutomationElement<br/>COM Interface"]
        ViewWalker["ViewWalker<br/>_AutomationClient.ViewWalker"]
    end
    
    subgraph "Windows OS"
        UIAAPI["IUIAutomation API<br/>UIAutomationCore.dll"]
        UIElements["Native UI Elements"]
    end
    
    Control -->|"wraps"| Element
    ButtonCtrl -.->|"inherits"| Control
    EditCtrl -.->|"inherits"| Control
    WindowCtrl -.->|"inherits"| Control
    Other40 -.->|"inherits"| Control
    
    Control -->|"uses for navigation"| ViewWalker
    Element -->|"COM calls"| UIAAPI
    ViewWalker -->|"COM calls"| UIAAPI
    UIAAPI -->|"queries"| UIElements
```

**Sources:** [src/windows_mcp/uia/controls.py:52-2903](), [src/windows_mcp/uia/core.py:49-78]()

## Specialized Control Types

The codebase provides 40+ specialized control classes, each corresponding to a specific `ControlType` enum value. All inherit from `Control` and automatically set the appropriate `ControlType` filter.

### Control Type Hierarchy

| Control Class | ControlType Constant | Primary Use Case | Key Patterns |
|--------------|---------------------|------------------|--------------|
| `ButtonControl` | `ControlType.ButtonControl` | Push buttons, submit buttons | Invoke, Toggle, ExpandCollapse |
| `EditControl` | `ControlType.EditControl` | Text input fields | Value, Text |
| `CheckBoxControl` | `ControlType.CheckBoxControl` | Checkboxes | Toggle |
| `ComboBoxControl` | `ControlType.ComboBoxControl` | Dropdown lists | ExpandCollapse, Selection, Value |
| `ListControl` | `ControlType.ListControl` | List boxes | Selection, Scroll |
| `ListItemControl` | `ControlType.ListItemControl` | List entries | SelectionItem, ScrollItem |
| `MenuControl` | `ControlType.MenuControl` | Menus | ExpandCollapse |
| `MenuItemControl` | `ControlType.MenuItemControl` | Menu items | Invoke, ExpandCollapse |
| `TabControl` | `ControlType.TabControl` | Tab containers | Selection |
| `TabItemControl` | `ControlType.TabItemControl` | Individual tabs | SelectionItem |
| `TextControl` | `ControlType.TextControl` | Static text labels | Value, Text |
| `WindowControl` | `ControlType.WindowControl` | Top-level windows | Window, Transform |
| `PaneControl` | `ControlType.PaneControl` | Container panels | — |
| `TreeControl` | `ControlType.TreeControl` | Tree views | Selection, Scroll |
| `TreeItemControl` | `ControlType.TreeItemControl` | Tree nodes | ExpandCollapse, SelectionItem |
| `DataGridControl` | `ControlType.DataGridControl` | Data grids | Grid, Table, Selection |
| `ScrollBarControl` | `ControlType.ScrollBarControl` | Scroll bars | RangeValue |
| `ToolBarControl` | `ControlType.ToolBarControl` | Toolbars | — |
| `CustomControl` | `ControlType.CustomControl` | Custom controls | Varies |

**Sources:** [src/windows_mcp/uia/controls.py:2905-4315](), [src/windows_mcp/uia/enums.py:150-193]()

## Control Creation and Search

Controls can be created in three ways:

### 1. Direct Creation from Element

```python
Control.CreateControlFromElement(element)
```

Creates a concrete control instance from a COM `IUIAutomationElement` pointer. The method inspects `CurrentControlType` and returns the appropriate specialized class using the `ControlConstructors` map [src/windows_mcp/uia/controls.py:4316-4358]().

**Sources:** [src/windows_mcp/uia/controls.py:178-193]()

### 2. Search by Properties

Controls are typically found through search by initializing a control object with search parameters:

```python
# Search from desktop
button = ButtonControl(Name="OK", AutomationId="btnOk")
button.Exists(maxSearchSeconds=5)

# Search from parent
edit = window.EditControl(ClassName="Edit", foundIndex=2)
```

**Search Properties:**
- `Name`: Exact name match [src/windows_mcp/uia/controls.py:113-114]()
- `SubName`: Partial name match (substring) [src/windows_mcp/uia/controls.py:115-116]()
- `RegexName`: Regex pattern match [src/windows_mcp/uia/controls.py:117-121]()
- `ClassName`: Win32 class name [src/windows_mcp/uia/controls.py:122-123]()
- `AutomationId`: Automation identifier [src/windows_mcp/uia/controls.py:124-125]()
- `ControlType`: Control type filter [src/windows_mcp/uia/controls.py:126-127]()
- `Depth`: Exact depth from search root [src/windows_mcp/uia/controls.py:128-129]()
- `Compare`: Custom comparison function [src/windows_mcp/uia/controls.py:130-131]()

**Sources:** [src/windows_mcp/uia/controls.py:66-132]()

### 3. Factory Methods on Parent Controls

Every `Control` provides factory methods to create typed child controls that are pre-configured to search within that parent's scope:

```python
window = WindowControl(Name="Notepad")
edit = window.EditControl()  # Search for EditControl under window
button = window.ButtonControl(Name="OK")
```

**Sources:** [src/windows_mcp/uia/controls.py:1633-2902]()

### Control Search Flow

```mermaid
graph TD
    Start["Control.__init__()<br/>searchProperties set"]
    CheckElement{"_element<br/>directly assigned?"}
    UseElement["Use existing element<br/>_elementDirectAssign=True"]
    NeedSearch["Needs search<br/>_elementDirectAssign=False"]
    
    PropertyAccess["Access Control.Element<br/>or call Exists()"]
    Refind["Refind()<br/>controls.py:1225-1251"]
    FindControl["FindControl()<br/>Recursive tree traversal"]
    CompareFunc["_CompareFunction()<br/>controls.py:1094-1129"]
    
    FoundMatch{"Match found?"}
    ReturnControl["Return Control<br/>with _element set"]
    RaiseLookup["Raise LookupError<br/>if raiseException=True"]
    
    Start --> CheckElement
    CheckElement -->|"Yes"| UseElement
    CheckElement -->|"No"| NeedSearch
    
    UseElement --> PropertyAccess
    NeedSearch --> PropertyAccess
    PropertyAccess --> Refind
    Refind --> FindControl
    FindControl --> CompareFunc
    CompareFunc --> FoundMatch
    FoundMatch -->|"Yes"| ReturnControl
    FoundMatch -->|"No, retry"| FindControl
    FoundMatch -->|"No, timeout"| RaiseLookup
```

**Sources:** [src/windows_mcp/uia/controls.py:961-967](), [src/windows_mcp/uia/controls.py:1131-1194](), [src/windows_mcp/uia/controls.py:1225-1251](), [src/windows_mcp/uia/controls.py:1094-1129]()

## Control Properties

The `Control` class exposes UI Automation element properties through Python properties. Properties are retrieved via `Element.Current*` COM interface methods.

### Core Identity Properties

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `Name` | `str` | Element name | `Element.CurrentName` [src/windows_mcp/uia/controls.py:441-452]() |
| `ClassName` | `str` | Win32 class name | `Element.CurrentClassName` [src/windows_mcp/uia/controls.py:464-473]() |
| `AutomationId` | `str` | Automation identifier | `Element.CurrentAutomationId` [src/windows_mcp/uia/controls.py:453-462]() |
| `ControlType` | `int` | Control type enum | `Element.CurrentControlType` [src/windows_mcp/uia/controls.py:489-498]() |
| `ControlTypeName` | `str` | Human-readable type | Mapped from `ControlType` [src/windows_mcp/uia/controls.py:500-508]() |
| `LocalizedControlType` | `str` | Localized type string | `Element.CurrentLocalizedControlType` [src/windows_mcp/uia/controls.py:510-519]() |

**Sources:** [src/windows_mcp/uia/controls.py:431-709]()

### Spatial Properties

| Property | Type | Description | COM Source |
|----------|------|-------------|------------|
| `BoundingRectangle` | `Rect` | Screen coordinates | `Element.CurrentBoundingRectangle` [src/windows_mcp/uia/controls.py:475-487]() |
| `IsOffscreen` | `bool` | Whether visible on screen | `Element.CurrentIsOffscreen` [src/windows_mcp/uia/controls.py:602-609]() |

The `BoundingRectangle` property returns a `Rect` object [src/windows_mcp/uia/core.py:1995-2062]() with methods like `width()`, `height()`, `xcenter()`, and `ycenter()`.

**Sources:** [src/windows_mcp/uia/controls.py:475-487](), [src/windows_mcp/uia/controls.py:602-609]()

### State Properties

| Property | Type | Description |
|----------|------|-------------|
| `IsEnabled` | `bool` | Whether control is enabled [src/windows_mcp/uia/controls.py:540-549]() |
| `HasKeyboardFocus` | `bool` | Whether control has focus [src/windows_mcp/uia/controls.py:530-538]() |
| `IsKeyboardFocusable` | `bool` | Whether can receive focus [src/windows_mcp/uia/controls.py:521-529]() |
| `IsPassword` | `bool` | Whether is password field [src/windows_mcp/uia/controls.py:551-559]() |
| `IsContentElement` | `bool` | Whether in content view [src/windows_mcp/uia/controls.py:611-618]() |
| `IsControlElement` | `bool` | Whether in control view [src/windows_mcp/uia/controls.py:620-627]() |

**Sources:** [src/windows_mcp/uia/controls.py:521-627]()

### Window Properties

| Property | Type | Description |
|----------|------|-------------|
| `NativeWindowHandle` | `int` | HWND handle (0 if none) [src/windows_mcp/uia/controls.py:669-678]() |
| `ProcessId` | `int` | Owning process ID [src/windows_mcp/uia/controls.py:680-689]() |
| `FrameworkId` | `str` | UI framework (Win32, WPF, etc.) [src/windows_mcp/uia/controls.py:699-708]() |

**Sources:** [src/windows_mcp/uia/controls.py:669-708]()

### Cached Properties

All properties have cached equivalents prefixed with `Cached*` (e.g., `CachedName`, `CachedBoundingRectangle`) that retrieve values from the cache request instead of live queries.

**Sources:** [src/windows_mcp/uia/controls.py:261-429]()

## Control Interaction Methods

The `Control` class provides high-level methods for simulating user input:

### Mouse Interaction

```mermaid
graph LR
    subgraph "Mouse Methods"
        Click["Click(x, y, ratioX, ratioY)<br/>controls.py:1309-1332"]
        RClick["RightClick(x, y)<br/>controls.py:1359-1382"]
        DClick["DoubleClick(x, y)<br/>controls.py:1384-1407"]
        Move["MoveCursorToInnerPos()<br/>controls.py:1267-1300"]
        Drag["DragDrop(x1, y1, x2, y2)<br/>controls.py:1409-1425"]
    end
    
    subgraph "Core Functions"
        CoreClick["core.Click(x, y)<br/>core.py:250-274"]
        CoreSetPos["core.SetCursorPos(x, y)<br/>core.py:192-200"]
        CoreMoveTo["core.MoveTo(x, y)<br/>core.py:439-476"]
    end
    
    Click --> Move
    RClick --> Move
    DClick --> Move
    Move --> CoreMoveTo
    Move --> CoreSetPos
    Click --> CoreClick
```

**Mouse Method Parameters:**
- `x`, `y`: Absolute pixel offset (if negative, from right/bottom edge) [src/windows_mcp/uia/controls.py:1274-1282]()
- `ratioX`, `ratioY`: Relative position (0.0-1.0, default 0.5 = center) [src/windows_mcp/uia/controls.py:1283-1288]()
- `simulateMove`: If True, smooth cursor movement; if False, instant [src/windows_mcp/uia/controls.py:1315-1318]()
- `waitTime`: Delay after action (default `OPERATION_WAIT_TIME`) [src/windows_mcp/uia/controls.py:1319]()

**Sources:** [src/windows_mcp/uia/controls.py:1267-1443](), [src/windows_mcp/uia/core.py:250-274]()

### Keyboard Interaction

| Method | Parameters | Description |
|--------|-----------|-------------|
| `SendKey(key, waitTime)` | `key`: `Keys` enum value | Send single key press [src/windows_mcp/uia/controls.py:1568-1576]() |
| `SendKeys(text, interval, charMode)` | `text`: String with special syntax | Send key sequence [src/windows_mcp/uia/controls.py:1578-1594]() |

The `SendKeys` method supports special syntax like `{Ctrl}a{Delete}` or `{a 3}` via the core input simulation engine [src/windows_mcp/uia/core.py:1130-1563]().

**Sources:** [src/windows_mcp/uia/controls.py:1568-1594](), [src/windows_mcp/uia/core.py:1130-1563]()

### Scrolling

| Method | Description |
|--------|-------------|
| `WheelDown(wheelTimes, interval)` | Scroll down by mouse wheel [src/windows_mcp/uia/controls.py:1445-1469]() |
| `WheelUp(wheelTimes, interval)` | Scroll up by mouse wheel [src/windows_mcp/uia/controls.py:1471-1495]() |

**Sources:** [src/windows_mcp/uia/controls.py:1445-1495]()

## Control Tree Navigation

Controls provide methods to traverse the UI element tree using the `ViewWalker`:

### Navigation Methods

```mermaid
graph TB
    Control["Current Control"]
    
    Parent["GetParentControl()<br/>controls.py:1021-1026"]
    FirstChild["GetFirstChildControl()<br/>controls.py:1028-1033"]
    LastChild["GetLastChildControl()<br/>controls.py:1035-1040"]
    NextSib["GetNextSiblingControl()<br/>controls.py:1042-1047"]
    PrevSib["GetPreviousSiblingControl()<br/>controls.py:1049-1054"]
    
    Ancestor["GetAncestorControl(condition)<br/>controls.py:1004-1019"]
    Sibling["GetSiblingControl(condition)<br/>controls.py:1056-1081"]
    Children["GetChildren()<br/>controls.py:1083-1092"]
    
    TopLevel["GetTopLevelControl()<br/>controls.py:1603-1631"]
    
    Control --> Parent
    Control --> FirstChild
    Control --> LastChild
    Control --> NextSib
    Control --> PrevSib
    Control --> Ancestor
    Control --> Sibling
    Control --> Children
    Control --> TopLevel
    
    Parent -->|"ViewWalker.GetParentElement"| ViewWalker["_AutomationClient.ViewWalker<br/>core.py:72"]
    FirstChild -->|"ViewWalker.GetFirstChildElement"| ViewWalker
    LastChild -->|"ViewWalker.GetLastChildElement"| ViewWalker
    NextSib -->|"ViewWalker.GetNextSiblingElement"| ViewWalker
    PrevSib -->|"ViewWalker.GetPreviousSiblingElement"| ViewWalker
```

**Sources:** [src/windows_mcp/uia/controls.py:1004-1092](), [src/windows_mcp/uia/controls.py:1603-1631]()

### Indexed Access

Controls support subscript notation for child access via `__getitem__` [src/windows_mcp/uia/controls.py:156-177]():

```python
first = control[1]      # GetFirstChildControl()
last = control[-1]      # GetLastChildControl()
third = control[3]      # Third child
```

**Sources:** [src/windows_mcp/uia/controls.py:156-177]()

## Control Patterns

Controls support UI Automation control patterns through the `GetPattern()` method [src/windows_mcp/uia/controls.py:890-911]().

### Pattern Access

```python
# Get pattern (returns None if unsupported)
invoke_pattern = button.GetPattern(PatternId.InvokePattern)
if invoke_pattern:
    invoke_pattern.Invoke()
```

The `GetCachedPattern()` method [src/windows_mcp/uia/controls.py:976-996]() provides pattern caching to avoid repeated COM lookups.

**Sources:** [src/windows_mcp/uia/controls.py:890-1002](), [src/windows_mcp/uia/controls.py:2976-3213]()

## FindAll and FindFirst Methods

Controls provide search methods that leverage `IUIAutomationElement.FindAll/FindFirst` [src/windows_mcp/uia/controls.py:710-790]():

| Method | Returns | Description |
|--------|---------|-------------|
| `FindAll(scope, condition)` | `List[Control]` | Find all matching elements |
| `FindFirst(scope, condition)` | `Control \| None` | Find first matching element |

**Sources:** [src/windows_mcp/uia/controls.py:710-790]()

## Cache Requests

The `CacheRequest` integration allows batch property and pattern retrieval to reduce COM round-trips [src/windows_mcp/uia/controls.py:792-879]():

```python
# Use with BuildUpdatedCache
updated_control = control.BuildUpdatedCache(cacheRequest)
name = updated_control.CachedName  # No COM call
```

**Sources:** [src/windows_mcp/uia/controls.py:792-879]()

## Control Lifecycle Methods

### Existence Checking

| Method | Description |
|--------|-------------|
| `Exists(maxSearchSeconds, searchIntervalSeconds)` | Check if control exists [src/windows_mcp/uia/controls.py:1131-1194]() |
| `Disappears(maxSearchSeconds, searchIntervalSeconds)` | Check if control disappears [src/windows_mcp/uia/controls.py:1196-1223]() |
| `Refind(maxSearchSeconds, searchIntervalSeconds, raiseException)` | Re-search for control [src/windows_mcp/uia/controls.py:1225-1251]() |

**Sources:** [src/windows_mcp/uia/controls.py:1131-1251]()

## Control Element Relationship

```mermaid
graph TB
    subgraph "Control Instance"
        CtrlObj["Control object<br/>Python instance"]
        Element["_element<br/>IUIAutomationElement*"]
        SearchProps["searchProperties<br/>dict"]
        SupportedPatterns["_supportedPatterns<br/>dict cache"]
    end
    
    subgraph "Element Property Access"
        ElemProp["Element Property<br/>@property Element"]
        CheckNull{"_element<br/>is None?"}
        Refind2["Call Refind()<br/>Re-search control"]
        ReturnElem["Return _element"]
    end
    
    subgraph "COM Interface"
        IUIElem["IUIAutomationElement<br/>COM object"]
        CurrentProps["Current* methods<br/>Live property queries"]
        CachedProps["Cached* methods<br/>Cached property queries"]
    end
    
    CtrlObj --> Element
    CtrlObj --> SearchProps
    CtrlObj --> SupportedPatterns
    
    CtrlObj -->|"control.Element"| ElemProp
    ElemProp --> CheckNull
    CheckNull -->|"Yes"| Refind2
    CheckNull -->|"No"| ReturnElem
    Refind2 --> ReturnElem
    
    ReturnElem -->|"points to"| IUIElem
    IUIElem --> CurrentProps
    IUIElem --> CachedProps
```

**Sources:** [src/windows_mcp/uia/controls.py:106-132](), [src/windows_mcp/uia/controls.py:956-967](), [src/windows_mcp/uia/controls.py:431-709]()

## Helper Functions

### Root Control Access

- `GetRootControl()`: Returns the desktop root element as a `PaneControl` [src/windows_mcp/uia/controls.py:4390-4394]().
- `ControlFromHandle(handle)`: Creates a control from a native window handle [src/windows_mcp/uia/controls.py:4414-4418]().
- `ControlFromPoint(x, y)`: Gets the control at screen coordinates [src/windows_mcp/uia/controls.py:4420-4424]().
- `GetFocusedControl()`: Gets the currently focused control [src/windows_mcp/uia/controls.py:4431-4435]().

**Sources:** [src/windows_mcp/uia/controls.py:4390-4451]()

---

# Page: UI Automation Patterns

# UI Automation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/uia/patterns.py](src/windows_mcp/uia/patterns.py)

</details>



UI Automation Patterns are specialized interfaces that provide programmatic access to control-specific functionality in Windows applications. This module implements Python wrappers around Microsoft's IUIAutomation pattern COM interfaces, enabling Windows-MCP to interact with UI elements based on their capabilities rather than their visual appearance.

For information about the Control class hierarchy that uses these patterns, see [UI Automation Controls](6.2). For details on the core UIAutomation client wrapper, see [UI Automation Core](6.1).

## Purpose and Scope

UI Automation Patterns solve a fundamental problem in Windows automation: different controls support different operations. A button can be clicked (`InvokePattern`), a text box can have its value set (`ValuePattern`), a window can be minimized (`WindowPattern`), and a tree node can be expanded (`ExpandCollapsePattern`). Rather than forcing all controls into a single interface, UI Automation exposes these capabilities through specialized pattern interfaces.

This module provides:
- Python wrapper classes for 30+ UI Automation pattern interfaces.
- Pattern discovery and instantiation logic.
- Type-safe property access and method calls with error handling.
- Bidirectional mapping between `PatternId` enumerations and COM interfaces.

**Sources:** [src/windows_mcp/uia/patterns.py:1-50]()

## Pattern Architecture

### Pattern Stack Layers

```mermaid
graph TB
    subgraph "Service Layer"
        Desktop["Desktop Service<br/>desktop.py"]
        Tree["Tree Service<br/>tree.py"]
    end
    
    subgraph "Control Layer"
        Control["Control Class<br/>controls.py::Control"]
        ButtonCtl["ButtonControl"]
        EditCtl["EditControl"]
        WindowCtl["WindowControl"]
    end
    
    subgraph "Pattern Layer"
        GetPattern["Control.GetPattern(patternId)"]
        CreatePattern["CreatePattern(patternId, pattern)"]
        InvokePattern["InvokePattern<br/>patterns.py:517"]
        ValuePattern["ValuePattern<br/>patterns.py:1956"]
        WindowPattern["WindowPattern<br/>patterns.py:2013"]
        ScrollPattern["ScrollPattern<br/>patterns.py:869"]
    end
    
    subgraph "COM Interop"
        GetPatternIdInterface["GetPatternIdInterface(patternId)<br/>patterns.py:52"]
        IUIAutomationInvokePattern["IUIAutomationInvokePattern"]
        IUIAutomationValuePattern["IUIAutomationValuePattern"]
        IUIAutomationWindowPattern["IUIAutomationWindowPattern"]
    end
    
    subgraph "Windows COM API"
        IUIAutomation["IUIAutomation"]
        IUIAutomationElement["IUIAutomationElement"]
    end
    
    Desktop --> Control
    Tree --> Control
    Control --> GetPattern
    ButtonCtl --> Control
    EditCtl --> Control
    WindowCtl --> Control
    
    GetPattern --> CreatePattern
    CreatePattern --> InvokePattern
    CreatePattern --> ValuePattern
    CreatePattern --> WindowPattern
    CreatePattern --> ScrollPattern
    
    InvokePattern --> GetPatternIdInterface
    ValuePattern --> GetPatternIdInterface
    WindowPattern --> GetPatternIdInterface
    ScrollPattern --> GetPatternIdInterface
    
    GetPatternIdInterface --> IUIAutomationInvokePattern
    GetPatternIdInterface --> IUIAutomationValuePattern
    GetPatternIdInterface --> IUIAutomationWindowPattern
    
    IUIAutomationInvokePattern --> IUIAutomationElement
    IUIAutomationValuePattern --> IUIAutomationElement
    IUIAutomationWindowPattern --> IUIAutomationElement
    IUIAutomationElement --> IUIAutomation
```

**Sources:** [src/windows_mcp/uia/patterns.py:52-189](), [src/windows_mcp/uia/controls.py:890-997]()

### Pattern Discovery and Instantiation

The pattern lifecycle follows this sequence:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Control as Control Instance
    participant GetPattern as Control.GetPattern()
    participant Element as IUIAutomationElement
    participant CreatePattern as CreatePattern()
    participant PatternClass as Pattern Wrapper
    participant COM as COM Interface

    Client->>Control: GetPattern(PatternId.InvokePattern)
    Control->>GetPattern: patternId
    GetPattern->>Element: GetCurrentPattern(patternId)
    Element-->>GetPattern: POINTER(IUnknown)
    GetPattern->>CreatePattern: (patternId, pattern)
    CreatePattern->>GetPatternIdInterface: patternId
    GetPatternIdInterface-->>CreatePattern: IUIAutomationInvokePattern
    CreatePattern->>COM: QueryInterface(IUIAutomationInvokePattern)
    COM-->>CreatePattern: typed COM interface
    CreatePattern->>PatternClass: InvokePattern(pattern=comInterface)
    PatternClass-->>CreatePattern: pattern instance
    CreatePattern-->>GetPattern: pattern instance
    GetPattern->>Control: cache in _supportedPatterns[patternId]
    Control-->>Client: InvokePattern instance
```

**Sources:** [src/windows_mcp/uia/controls.py:890-997](), [src/windows_mcp/uia/patterns.py:2154-2158]()

## Pattern Categories

### Interaction Patterns

Patterns that enable user input simulation:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `InvokePattern` | Click/activate controls | `Invoke()` | Button, MenuItem, Hyperlink |
| `TogglePattern` | Toggle state controls | `Toggle()`, `ToggleState` | CheckBox, ToggleButton |
| `SelectionItemPattern` | Select items | `Select()`, `AddToSelection()`, `IsSelected` | ListItem, TabItem, RadioButton |
| `ValuePattern` | Set text/numeric values | `SetValue()`, `Value`, `IsReadOnly` | TextBox, ComboBox, Slider |
| `RangeValuePattern` | Set numeric ranges | `SetValue()`, `Minimum`, `Maximum` | Slider, ProgressBar, SpinButton |
| `ExpandCollapsePattern` | Expand/collapse nodes | `Expand()`, `Collapse()`, `ExpandCollapseState` | TreeItem, MenuItem, ComboBox |

**Sources:** [src/windows_mcp/uia/patterns.py:517-533](), [src/windows_mcp/uia/patterns.py:1772-1805](), [src/windows_mcp/uia/patterns.py:975-1036](), [src/windows_mcp/uia/patterns.py:1956-1993](), [src/windows_mcp/uia/patterns.py:771-850](), [src/windows_mcp/uia/patterns.py:381-425]()

### Navigation Patterns

Patterns that control viewport and scrolling:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `ScrollPattern` | Scroll containers | `Scroll()`, `SetScrollPercent()`, `VerticalScrollPercent` | ScrollViewer, ListBox, DataGrid |
| `ScrollItemPattern` | Scroll item into view | `ScrollIntoView()` | ListItem, TreeItem |

**Sources:** [src/windows_mcp/uia/patterns.py:869-973](), [src/windows_mcp/uia/patterns.py:852-867]()

### Layout Patterns

Patterns that provide structural information:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `GridPattern` | Access grid items | `GetItem()`, `RowCount`, `ColumnCount` | DataGrid, Table |
| `GridItemPattern` | Grid item position | `Row`, `Column`, `RowSpan`, `ColumnSpan` | DataGridCell, TableCell |
| `TablePattern` | Table structure | `GetRowHeaders()`, `GetColumnHeaders()` | Table, DataGrid |
| `TableItemPattern` | Table item headers | `GetRowHeaderItems()`, `GetColumnHeaderItems()` | TableCell |

**Sources:** [src/windows_mcp/uia/patterns.py:483-515](), [src/windows_mcp/uia/patterns.py:427-481](), [src/windows_mcp/uia/patterns.py:1316-1364](), [src/windows_mcp/uia/patterns.py:1276-1314]()

### Text Patterns

Patterns for text manipulation and selection:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `TextPattern` | Text access and manipulation | `GetSelection()`, `DocumentRange`, `RangeFromPoint()` | Edit, Document, RichEdit |
| `TextRange` | Text range operations | `GetText()`, `Select()`, `Move()`, `FindText()` | N/A (used by TextPattern) |
| `TextEditPattern` | Input method editor | `GetActiveComposition()`, `GetConversionTarget()` | Edit with IME support |

**Sources:** [src/windows_mcp/uia/patterns.py:1684-1764](), [src/windows_mcp/uia/patterns.py:1366-1628](), [src/windows_mcp/uia/patterns.py:1656-1682]()

### Window Management Patterns

Patterns for window operations:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `WindowPattern` | Window control | `Close()`, `SetWindowVisualState()`, `CanMaximize`, `IsModal` | Window, Dialog |
| `TransformPattern` | Move/resize/rotate | `Move()`, `Resize()`, `Rotate()` | Window, Pane |
| `TransformPattern2` | Zoom operations | `Zoom()`, `ZoomByUnit()`, `ZoomLevel` | Window, Document |
| `DockPattern` | Docking position | `SetDockPosition()`, `DockPosition` | ToolBar, Pane |

**Sources:** [src/windows_mcp/uia/patterns.py:2013-2114](), [src/windows_mcp/uia/patterns.py:1807-1882](), [src/windows_mcp/uia/patterns.py:1884-1954](), [src/windows_mcp/uia/patterns.py:269-294]()

### Selection Patterns

Patterns for managing collections and selections:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `SelectionPattern` | Container selection | `GetSelection()`, `CanSelectMultiple`, `IsSelectionRequired` | ListBox, TabControl, DataGrid |
| `SelectionPattern2` | Extended selection | `FirstSelectedItem`, `LastSelectedItem`, `ItemCount` | ListBox, TabControl |
| `ItemContainerPattern` | Find items by property | `FindItemByProperty()` | ListBox, TreeView |

**Sources:** [src/windows_mcp/uia/patterns.py:1038-1079](), [src/windows_mcp/uia/patterns.py:1081-1126](), [src/windows_mcp/uia/patterns.py:535-551]()

### Specialized Patterns

Less common patterns for specific scenarios:

| Pattern | Purpose | Key Methods | Common Controls |
|---------|---------|-------------|-----------------|
| `LegacyIAccessiblePattern` | MSAA compatibility | `DoDefaultAction()`, `Select()`, `Role`, `State` | Legacy controls |
| `VirtualizedItemPattern` | Virtualized item realization | `Realize()` | VirtualizingStackPanel items |
| `MultipleViewPattern` | Multiple view modes | `GetViewName()`, `SetView()`, `CurrentView` | Calendar, Explorer |
| `AnnotationPattern` | Document annotations | `AnnotationTypeId`, `Author`, `DateTime` | Document annotations |
| `DragPattern` | Drag source | `IsGrabbed`, `GetGrabbedItems()` | Draggable items |
| `DropTargetPattern` | Drop target | `DropTargetEffect`, `DropTargetEffects` | Drop zones |

**Sources:** [src/windows_mcp/uia/patterns.py:553-712](), [src/windows_mcp/uia/patterns.py:1995-2011](), [src/windows_mcp/uia/patterns.py:714-755](), [src/windows_mcp/uia/patterns.py:198-250](), [src/windows_mcp/uia/patterns.py:296-350](), [src/windows_mcp/uia/patterns.py:352-379]()

## Pattern Retrieval

### GetPattern Method

Controls retrieve patterns via the `GetPattern` method:

```mermaid
graph LR
    subgraph "Control Instance"
        Control["control: Control"]
        Element["control.Element<br/>IUIAutomationElement"]
        Cache["control._supportedPatterns<br/>Dict[int, Pattern]"]
    end
    
    subgraph "Pattern Retrieval"
        GetPattern["GetPattern(patternId)"]
        GetCurrentPattern["element.GetCurrentPattern(patternId)"]
        CreatePattern["CreatePattern(patternId, pattern)"]
    end
    
    subgraph "Result"
        PatternInstance["InvokePattern instance"]
    end
    
    Control --> GetPattern
    GetPattern --> Cache
    Cache -->|"miss"| GetCurrentPattern
    Element --> GetCurrentPattern
    GetCurrentPattern --> CreatePattern
    CreatePattern --> PatternInstance
    PatternInstance --> Cache
    Cache --> Control
```

The `Control` class provides two pattern retrieval methods:

1. **`GetPattern(patternId)`** - Retrieves a pattern without caching [src/windows_mcp/uia/controls.py:890-905]().
2. **`GetCachedPattern(patternId, cache=True)`** - Retrieves and optionally caches patterns [src/windows_mcp/uia/controls.py:976-997]().

**Sources:** [src/windows_mcp/uia/controls.py:890-997]()

### Pattern ID to Interface Mapping

The `GetPatternIdInterface` function maintains the mapping between `PatternId` enumeration values and COM interfaces:

```python
# From patterns.py:52-189
def GetPatternIdInterface(patternId: int):
    """
    Get pattern COM interface by pattern id.
    patternId: int, a value in class `PatternId`.
    Return comtypes._cominterface_meta.
    """
    global _PatternIdInterfaces
    if not _PatternIdInterfaces:
        _PatternIdInterfaces = {
            PatternId.DockPattern: _AutomationClient.instance().UIAutomationCore.IUIAutomationDockPattern,
            PatternId.InvokePattern: _AutomationClient.instance().UIAutomationCore.IUIAutomationInvokePattern,
            PatternId.ScrollPattern: _AutomationClient.instance().UIAutomationCore.IUIAutomationScrollPattern,
            PatternId.ValuePattern: _AutomationClient.instance().UIAutomationCore.IUIAutomationValuePattern,
            PatternId.WindowPattern: _AutomationClient.instance().UIAutomationCore.IUIAutomationWindowPattern,
            # ... 25+ more patterns
        }
```

This lazy-initialized dictionary enables the `CreatePattern` factory to convert generic `IUnknown` COM pointers into typed pattern interfaces.

**Sources:** [src/windows_mcp/uia/patterns.py:52-189]()

## Common Pattern Usage

### InvokePattern - Clicking Controls

The most fundamental pattern for triggering control actions:

```python
# From patterns.py:517-533
class InvokePattern:
    def Invoke(self, waitTime: float = OPERATION_WAIT_TIME) -> bool:
        """
        Call IUIAutomationInvokePattern::Invoke.
        Invoke the action of a control, such as a button click.
        """
        ret = self.pattern.Invoke() == S_OK
        time.sleep(waitTime)
        return ret
```

Typical usage in Windows-MCP:
1. Desktop service locates a button control.
2. Retrieves `InvokePattern` via `GetPattern(PatternId.InvokePattern)`.
3. Calls `pattern.Invoke()` to simulate button click.
4. Pattern waits `OPERATION_WAIT_TIME` (0.5s) for UI to update [src/windows_mcp/uia/patterns.py:35]().

**Sources:** [src/windows_mcp/uia/patterns.py:517-533](), [src/windows_mcp/uia/patterns.py:35]()

### ValuePattern - Setting Text Fields

Used for text boxes, combo boxes, and other value controls:

```python
# From patterns.py:1956-1993
class ValuePattern:
    @property
    def Value(self) -> str:
        """Return str, the value of the element."""
        return self.pattern.CurrentValue
    
    @property
    def IsReadOnly(self) -> bool:
        """Return bool, indicates whether the value of the element is read-only."""
        return bool(self.pattern.CurrentIsReadOnly)
    
    def SetValue(self, value: str, waitTime: float = OPERATION_WAIT_TIME) -> bool:
        """Set the value of the element."""
        ret = self.pattern.SetValue(value) == S_OK
        time.sleep(waitTime)
        return ret
```

`ValuePattern` is used by Windows-MCP's Type tool to enter text into editable controls.

**Sources:** [src/windows_mcp/uia/patterns.py:1956-1993]()

### ScrollPattern - Viewport Control

Enables scrolling of containers like list boxes and scroll viewers:

```python
# From patterns.py:869-973
class ScrollPattern:
    NoScrollValue = -1
    
    @property
    def VerticalScrollPercent(self) -> float:
        """Return float, the vertical scroll position."""
        return self.pattern.CurrentVerticalScrollPercent
    
    @property
    def VerticallyScrollable(self) -> bool:
        """Return bool, indicates whether the element can scroll vertically."""
        return bool(self.pattern.CurrentVerticallyScrollable)
    
    def SetScrollPercent(
        self, 
        horizontalPercent: float, 
        verticalPercent: float, 
        waitTime: float = OPERATION_WAIT_TIME
    ) -> bool:
        """
        Set the horizontal and vertical scroll positions as a percentage.
        horizontalPercent: float in [0, 100] or ScrollPattern.NoScrollValue(-1)
        verticalPercent: float in [0, 100] or ScrollPattern.NoScrollValue(-1)
        """
        ret = self.pattern.SetScrollPercent(horizontalPercent, verticalPercent) == S_OK
        time.sleep(waitTime)
        return ret
```

Tree service uses `ScrollPattern` to identify scrollable elements during UI tree traversal.

**Sources:** [src/windows_mcp/uia/patterns.py:869-973]()

### WindowPattern - Window Operations

Controls window state and lifecycle:

```python
# From patterns.py:2013-2114
class WindowPattern:
    def Close(self, waitTime: float = OPERATION_WAIT_TIME) -> bool:
        """Close the window."""
        ret = self.pattern.Close() == S_OK
        time.sleep(waitTime)
        return ret
    
    @property
    def WindowVisualState(self) -> int:
        """
        Return int, a value in class `WindowVisualState`,
        the visual state of the window (normal, maximized, or minimized).
        """
        return self.pattern.CurrentWindowVisualState
    
    def SetWindowVisualState(self, state: int, waitTime: float = OPERATION_WAIT_TIME) -> bool:
        """
        Minimize, maximize, or restore the window.
        state: int, a value in class `WindowVisualState`.
        """
        ret = self.pattern.SetWindowVisualState(state) == S_OK
        time.sleep(waitTime)
        return ret
```

**Sources:** [src/windows_mcp/uia/patterns.py:2013-2114]()

## TextPattern and TextRange

### TextPattern Overview

`TextPattern` provides advanced text manipulation capabilities beyond simple value setting. It returns `TextRange` objects representing text spans:

```mermaid
graph TB
    subgraph "TextPattern Methods"
        DocumentRange["DocumentRange<br/>property"]
        GetSelection["GetSelection()<br/>returns List[TextRange]"]
        GetVisibleRanges["GetVisibleRanges()<br/>returns List[TextRange]"]
        RangeFromPoint["RangeFromPoint(x, y)<br/>returns TextRange"]
    end
    
    subgraph "TextRange Operations"
        GetText["GetText(maxLength)<br/>returns str"]
        Select["Select()<br/>selects text"]
        FindText["FindText(text, backward, ignoreCase)<br/>returns TextRange"]
        Move["Move(unit, count)<br/>moves range"]
        GetBoundingRectangles["GetBoundingRectangles()<br/>returns List[Rect]"]
    end
    
    DocumentRange --> GetText
    GetSelection --> Select
    GetVisibleRanges --> FindText
    RangeFromPoint --> Move
    
    GetText --> GetBoundingRectangles
```

**Sources:** [src/windows_mcp/uia/patterns.py:1684-1764](), [src/windows_mcp/uia/patterns.py:1366-1628]()

### TextRange Methods

Key `TextRange` operations:

| Method | Purpose | Returns |
|--------|---------|---------|
| `GetText(maxLength=-1)` | Extract plain text | `str` |
| `Select()` | Select the text range | `bool` |
| `FindText(text, backward, ignoreCase)` | Search for substring | `TextRange` or `None` |
| `Move(unit, count)` | Move range by text units | `int` (actual move count) |
| `GetBoundingRectangles()` | Get visual bounds | `List[Rect]` |
| `ScrollIntoView(alignTop)` | Scroll text into view | `bool` |
| `ExpandToEnclosingUnit(unit)` | Normalize to text unit | `bool` |

**Sources:** [src/windows_mcp/uia/patterns.py:1366-1628]()

## Pattern Constructor Mapping

The `PatternConstructors` dictionary maps `PatternId` values to Python wrapper classes:

```python
# From patterns.py:2116-2151
PatternConstructors = {
    PatternId.AnnotationPattern: AnnotationPattern,
    PatternId.CustomNavigationPattern: CustomNavigationPattern,
    PatternId.DockPattern: DockPattern,
    PatternId.DragPattern: DragPattern,
    PatternId.DropTargetPattern: DropTargetPattern,
    PatternId.ExpandCollapsePattern: ExpandCollapsePattern,
    PatternId.GridItemPattern: GridItemPattern,
    PatternId.GridPattern: GridPattern,
    PatternId.InvokePattern: InvokePattern,
    PatternId.ItemContainerPattern: ItemContainerPattern,
    PatternId.LegacyIAccessiblePattern: LegacyIAccessiblePattern,
    PatternId.MultipleViewPattern: MultipleViewPattern,
    PatternId.ObjectModelPattern: ObjectModelPattern,
    PatternId.RangeValuePattern: RangeValuePattern,
    PatternId.ScrollItemPattern: ScrollItemPattern,
    PatternId.ScrollPattern: ScrollPattern,
    PatternId.SelectionItemPattern: SelectionItemPattern,
    PatternId.SelectionPattern: SelectionPattern,
    PatternId.SpreadsheetItemPattern: SpreadsheetItemPattern,
    PatternId.SpreadsheetPattern: SpreadsheetPattern,
    PatternId.StylesPattern: StylesPattern,
    PatternId.SynchronizedInputPattern: SynchronizedInputPattern,
    PatternId.TableItemPattern: TableItemPattern,
    PatternId.TablePattern: TablePattern,
    PatternId.TextChildPattern: TextChildPattern,
    PatternId.TextEditPattern: TextEditPattern,
    PatternId.TextPattern: TextPattern,
    PatternId.TextPattern2: TextPattern2,
    PatternId.TogglePattern: TogglePattern,
    PatternId.TransformPattern: TransformPattern,
    PatternId.TransformPattern2: TransformPattern2,
    PatternId.ValuePattern: ValuePattern,
    PatternId.VirtualizedItemPattern: VirtualizedItemPattern,
    PatternId.WindowPattern: WindowPattern,
}
```

The `CreatePattern` factory function uses this mapping:

```python
# From patterns.py:2154-2158
def CreatePattern(patternId: int, pattern: ctypes.POINTER(comtypes.IUnknown)):
    """Create a concreate pattern by pattern id and pattern(POINTER(IUnknown))."""
    subPattern = pattern.QueryInterface(GetPatternIdInterface(patternId))
    if subPattern:
        return PatternConstructors[patternId](pattern=subPattern)
```

**Sources:** [src/windows_mcp/uia/patterns.py:2116-2158]()

## Pattern Error Handling

All pattern methods that call COM interfaces include error handling. Methods typically return:
- `bool` indicating success (`True`) or failure (`False`).
- `None` when patterns are not available.
- Actual values for property getters.

The pattern wrappers handle `comtypes.COMError` exceptions internally and return appropriate default values rather than propagating exceptions to calling code.

**Sources:** [src/windows_mcp/uia/patterns.py:517-533](), [src/windows_mcp/uia/controls.py:890-905]()

## All Supported Patterns

### Complete Pattern Reference

| Pattern ID | Class | Primary Use Case |
|------------|-------|------------------|
| `AnnotationPattern` | `AnnotationPattern` | Document annotations (Windows 8+) |
| `CustomNavigationPattern` | `CustomNavigationPattern` | Custom navigation logic (Windows 8+) |
| `DockPattern` | `DockPattern` | Docking windows/toolbars |
| `DragPattern` | `DragPattern` | Drag-and-drop sources (Windows 8+) |
| `DropTargetPattern` | `DropTargetPattern` | Drag-and-drop targets (Windows 8+) |
| `ExpandCollapsePattern` | `ExpandCollapsePattern` | Tree nodes, menu items |
| `GridPattern` | `GridPattern` | Data grids, tables |
| `GridItemPattern` | `GridItemPattern` | Grid cells |
| `InvokePattern` | `InvokePattern` | Buttons, menu items, hyperlinks |
| `ItemContainerPattern` | `ItemContainerPattern` | Finding items in containers |
| `LegacyIAccessiblePattern` | `LegacyIAccessiblePattern` | MSAA/IAccessible compatibility |
| `MultipleViewPattern` | `MultipleViewPattern` | Controls with multiple views |
| `ObjectModelPattern` | `ObjectModelPattern` | Access underlying object model (Windows 8+) |
| `RangeValuePattern` | `RangeValuePattern` | Sliders, spin buttons, progress bars |
| `ScrollPattern` | `ScrollPattern` | Scrollable containers |
| `ScrollItemPattern` | `ScrollItemPattern` | Scroll items into view |
| `SelectionPattern` | `SelectionPattern` | List boxes, tab controls |
| `SelectionPattern2` | `SelectionPattern2` | Extended selection info (Windows 8+) |
| `SelectionItemPattern` | `SelectionItemPattern` | Selectable items |
| `SpreadsheetPattern` | `SpreadsheetPattern` | Spreadsheet controls (Windows 8+) |
| `SpreadsheetItemPattern` | `SpreadsheetItemPattern` | Spreadsheet cells (Windows 8+) |
| `StylesPattern` | `StylesPattern` | Document styles (Windows 8+) |
| `SynchronizedInputPattern` | `SynchronizedInputPattern` | Synchronized input listening |
| `TablePattern` | `TablePattern` | Tables with headers |
| `TableItemPattern` | `TableItemPattern` | Table cells with headers |
| `TextPattern` | `TextPattern` | Text documents, rich edit controls |
| `TextPattern2` | `TextPattern2` | Extended text pattern (Windows 8+) |
| `TextChildPattern` | `TextChildPattern` | Child elements in text (Windows 8+) |
| `TextEditPattern` | `TextEditPattern` | IME text editing (Windows 8.1+) |
| `TogglePattern` | `TogglePattern` | Checkboxes, toggle buttons |
| `TransformPattern` | `TransformPattern` | Move, resize, rotate |
| `TransformPattern2` | `TransformPattern2` | Zoom operations (Windows 8+) |
| `ValuePattern` | `ValuePattern` | Text boxes, combo boxes |
| `VirtualizedItemPattern` | `VirtualizedItemPattern` | Virtualized list items |
| `WindowPattern` | `WindowPattern` | Windows, dialogs |

**Sources:** [src/windows_mcp/uia/patterns.py:2116-2151]()

### Platform Version Compatibility

Some patterns are only available on Windows 8 and later. The `GetPatternIdInterface` function includes try-except blocks for these newer patterns:

```python
# From patterns.py:96-188
try:
    _PatternIdInterfaces[PatternId.AnnotationPattern] = (
        _AutomationClient.instance().UIAutomationCore.IUIAutomationAnnotationPattern
    )
except Exception:
    pass  # Not available on Windows 7 or lower
```

Patterns requiring Windows 8+:
- `AnnotationPattern`
- `CustomNavigationPattern`
- `DragPattern`
- `DropTargetPattern`
- `ObjectModelPattern`
- `SpreadsheetPattern`, `SpreadsheetItemPattern`
- `StylesPattern`
- `SelectionPattern2`
- `TextChildPattern`, `TextEditPattern`, `TextPattern2`
- `TransformPattern2`

**Sources:** [src/windows_mcp/uia/patterns.py:96-188]()

---

# Page: Cache Optimization

# Cache Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/tree/cache_utils.py](src/windows_mcp/tree/cache_utils.py)
- [src/windows_mcp/tree/service.py](src/windows_mcp/tree/service.py)

</details>



This page documents the caching infrastructure used to optimize UI Automation (UIA) COM calls during tree traversal. Caching is critical for performance as each property access or pattern query involves a cross-process COM call to the Windows UIA service. By pre-fetching properties in bulk, the system reduces thousands of individual COM calls to a handful of batch operations.

For information about the Tree service that uses this caching infrastructure, see [Tree Service](#5.3). For details on the underlying UI Automation wrapper, see [UI Automation Core](#6.1).

---

## Overview

The Windows UI Automation API is a COM-based interface that requires cross-process communication for every property access and method call. Without caching, traversing a UI tree with hundreds of elements would result in thousands of expensive COM calls, each potentially taking milliseconds. The caching system addresses this by:

1. **Pre-fetching properties** - Requesting multiple properties in a single COM call.
2. **Batch retrieval** - Getting children with their properties already cached.
3. **Reducing round trips** - Minimizing cross-process calls from thousands to dozens.

The caching infrastructure is implemented in two main classes located in [src/windows_mcp/tree/cache_utils.py]():

- `CacheRequestFactory`: Creates configured `CacheRequest` objects for different scenarios [src/windows_mcp/tree/cache_utils.py:15-16]().
- `CachedControlHelper`: Provides helper methods for building and working with cached controls [src/windows_mcp/tree/cache_utils.py:98-99]().

**Sources:** [src/windows_mcp/tree/cache_utils.py:1-12]()

---

## Cache Request Architecture

The following diagram illustrates the relationship between the high-level `Tree` service and the caching utility classes.

### Caching Data Flow
```mermaid
graph TB
    subgraph "Tree Service [src/windows_mcp/tree/service.py]"
        Tree["Tree.get_state()"]
        GetNodes["Tree.get_window_wise_nodes()"]
        Traversal["Tree.tree_traversal()"]
    end
    
    subgraph "Cache Request Factory [src/windows_mcp/tree/cache_utils.py]"
        Factory["CacheRequestFactory"]
        CreateCache["create_tree_traversal_cache()"]
    end
    
    subgraph "Cache Configuration"
        ElemReq["element_cache_req<br/>(TreeScope_Element)"]
        ChildReq["children_cache_req<br/>(TreeScope_Element | TreeScope_Children)"]
    end
    
    subgraph "Cached Control Helper [src/windows_mcp/tree/cache_utils.py]"
        Helper["CachedControlHelper"]
        BuildCached["build_cached_control()"]
        GetChildren["get_cached_children()"]
    end
    
    subgraph "UIA COM Layer"
        CacheRequest["uia.CacheRequest"]
        Control["uia.Control"]
        BuildUpdatedCache["BuildUpdatedCache()"]
    end
    
    GetNodes --> Factory
    Factory --> CreateCache
    CreateCache --> ElemReq
    CreateCache --> ChildReq
    
    Traversal --> Helper
    BuildCached --> Helper
    GetChildren --> Helper
    
    ElemReq --> CacheRequest
    ChildReq --> CacheRequest
    
    Helper --> BuildUpdatedCache
    BuildUpdatedCache --> Control
```

**Sources:** [src/windows_mcp/tree/cache_utils.py:15-163](), [src/windows_mcp/tree/service.py:137-147](), [src/windows_mcp/tree/service.py:245-253]()

---

## CacheRequestFactory

The `CacheRequestFactory` class provides static factory methods for creating optimized `CacheRequest` objects. Each factory method configures the cache request with specific properties and patterns needed for a particular operation.

### create_tree_traversal_cache()

The `create_tree_traversal_cache()` method creates a cache request optimized for the tree traversal operation in `tree/service.py` [src/windows_mcp/tree/cache_utils.py:19-29](). This is the most comprehensive cache request, designed to minimize all COM calls during recursive tree walking.

**Key configuration:**
- **TreeScope**: Configured to `TreeScope.TreeScope_Element | TreeScope.TreeScope_Children` [src/windows_mcp/tree/cache_utils.py:34]().
- **Properties**: Over 30 properties covering identification, state, layout, and control-specific attributes [src/windows_mcp/tree/cache_utils.py:36-94]().
- **Patterns**: 3 patterns (`LegacyIAccessiblePattern`, `ScrollPattern`, `WindowPattern`) [src/windows_mcp/tree/cache_utils.py:57-59]().

**Sources:** [src/windows_mcp/tree/cache_utils.py:18-96]()

### Cached Properties Table

| Category | Properties | Purpose |
|----------|-----------|---------|
| **Identification** | `NameProperty`, `AutomationIdProperty`, `LocalizedControlTypeProperty`, `ClassNameProperty`, `ControlTypeProperty`, `AcceleratorKeyProperty` | Identify and categorize UI elements [src/windows_mcp/tree/cache_utils.py:37-42]() |
| **State** | `IsEnabledProperty`, `IsOffscreenProperty`, `IsControlElementProperty`, `HasKeyboardFocusProperty`, `IsKeyboardFocusableProperty`, `IsPasswordProperty` | Determine visibility and interactivity [src/windows_mcp/tree/cache_utils.py:45-50]() |
| **Layout** | `BoundingRectangleProperty`, `HelpTextProperty` | Calculate positions and context [src/windows_mcp/tree/cache_utils.py:53-54]() |
| **LegacyIAccessible** | `LegacyIAccessibleRoleProperty`, `LegacyIAccessibleValueProperty`, `LegacyIAccessibleDefaultActionProperty`, `LegacyIAccessibleStateProperty` | Support legacy accessibility patterns [src/windows_mcp/tree/cache_utils.py:62-65]() |
| **Scroll** | `ScrollHorizontallyScrollableProperty`, `ScrollHorizontalScrollPercentProperty`, etc. | Identify scrollable regions [src/windows_mcp/tree/cache_utils.py:68-71]() |
| **Selection** | `SelectionCanSelectMultipleProperty`, `SelectionItemIsSelectedProperty`, etc. | Handle combo boxes and lists [src/windows_mcp/tree/cache_utils.py:77-83]() |
| **Control-Specific** | `ExpandCollapseExpandCollapseStateProperty`, `WindowIsModalProperty`, `ToggleToggleStateProperty`, `RangeValueValueProperty` | Extract specialized metadata [src/windows_mcp/tree/cache_utils.py:74-92]() |

**Sources:** [src/windows_mcp/tree/cache_utils.py:36-94]()

---

## CachedControlHelper

The `CachedControlHelper` class provides static methods for working with cached controls. It encapsulates the logic for building cached controls and retrieving children with pre-cached properties.

### build_cached_control()

This method takes an uncached `Control` and returns a version with all properties specified in the cache request pre-fetched [src/windows_mcp/tree/cache_utils.py:102-112]().

1. Calls `node.BuildUpdatedCache(cache_request)` to create a cached version [src/windows_mcp/tree/cache_utils.py:117]().
2. Marks the result with `_is_cached = True` for tracking [src/windows_mcp/tree/cache_utils.py:118]().
3. Falls back to the original control if caching fails [src/windows_mcp/tree/cache_utils.py:121-122]().

**Usage in tree traversal:** [src/windows_mcp/tree/service.py:252-253]()
```python
if not hasattr(node, '_is_cached') and element_cache_req:
    node = CachedControlHelper.build_cached_control(node, element_cache_req)
```

**Sources:** [src/windows_mcp/tree/cache_utils.py:101-122](), [src/windows_mcp/tree/service.py:252-253]()

### get_cached_children()

This is the most significant optimization. Instead of retrieving children and then accessing each child's properties individually (N+1 COM calls), this method retrieves all children with their properties already cached in a single operation [src/windows_mcp/tree/cache_utils.py:125-139]().

**How it works:**
1. Clones the cache request and sets the scope to `TreeScope.TreeScope_Children` [src/windows_mcp/tree/cache_utils.py:147-148]().
2. Calls `node.Element.BuildUpdatedCache` with the children scope [src/windows_mcp/tree/cache_utils.py:155]().
3. Retrieves the children array via `updated_element.GetCachedChildren()` [src/windows_mcp/tree/cache_utils.py:156]().
4. Wraps each raw element in a `Control` and marks it `_is_cached = True` [src/windows_mcp/tree/cache_utils.py:164-165]().

**Usage in tree traversal:** [src/windows_mcp/tree/service.py:518]()
```python
children = CachedControlHelper.get_cached_children(node, children_cache_req)
```

**Sources:** [src/windows_mcp/tree/cache_utils.py:124-170](), [src/windows_mcp/tree/service.py:518]()

---

## Integration with Tree Traversal

The caching system is integrated into the tree traversal workflow to minimize COM calls throughout the recursive tree walking process.

### Traversal Sequence
```mermaid
sequenceDiagram
    participant Tree as "Tree.get_window_wise_nodes()"
    participant Factory as "CacheRequestFactory"
    participant Helper as "CachedControlHelper"
    participant UIA as "Windows UIA COM"

    Tree->>Factory: create_tree_traversal_cache()
    Factory-->>Tree: cache_req
    
    Note over Tree, UIA: Start Traversal
    Tree->>Helper: build_cached_control(root, cache_req)
    Helper->>UIA: BuildUpdatedCache(ElementScope)
    UIA-->>Helper: root (cached)
    
    loop Recursive Step
        Tree->>Helper: get_cached_children(node, cache_req)
        Helper->>UIA: BuildUpdatedCache(ChildrenScope)
        UIA-->>Helper: child_array (cached)
        Helper-->>Tree: List[Control] (cached)
        Note right of Tree: Children are marked _is_cached=True
    end
```

**Sources:** [src/windows_mcp/tree/service.py:245-558](), [src/windows_mcp/tree/service.py:571-610]()

### Cached vs. Non-Cached Property Access

Once a control is cached, the system accesses the `Cached*` prefixed properties to avoid live COM calls:

| Live Property Access | Cached Property Access | Location |
|---------------------|----------------------|----------|
| `node.IsOffscreen` | `node.CachedIsOffscreen` | [src/windows_mcp/tree/service.py:256]() |
| `node.ControlTypeName` | `node.CachedControlTypeName` | [src/windows_mcp/tree/service.py:257]() |
| `node.IsEnabled` | `node.CachedIsEnabled` | [src/windows_mcp/tree/service.py:309]() |
| `node.Name` | `node.CachedName` | [src/windows_mcp/tree/service.py:364]() |
| `node.BoundingRectangle` | `node.CachedBoundingRectangle` | [src/windows_mcp/tree/service.py:266]() |

**Sources:** [src/windows_mcp/tree/service.py:252-517]()

### Pattern Caching

Cached patterns are retrieved using `GetCachedPattern()` instead of `GetPattern()`:

```python
scroll_pattern: ScrollPattern = node.GetCachedPattern(PatternId.ScrollPattern, True)
```

This avoids a COM call to query for the pattern interface. The pattern object itself then provides cached property values like `HorizontallyScrollable` [src/windows_mcp/tree/service.py:84]().

**Sources:** [src/windows_mcp/tree/service.py:81-87]()

---

## Performance Implications

The caching system provides dramatic performance improvements by reducing cross-process overhead.

### Dual-Cache Strategy
The system utilizes two distinct scopes to maximize efficiency:
1. **Element Scope**: Used for the root of a traversal or specific lookups. It fetches only the target element's data [src/windows_mcp/tree/service.py:581]().
2. **Children Scope**: Used during recursive descent. By requesting children's properties from the parent's context, it eliminates the need to perform a `BuildUpdatedCache` call on every individual child [src/windows_mcp/tree/cache_utils.py:148]().

### Logging and Profiling
The `Tree` service tracks the performance impact. If `WINDOWS_MCP_PROFILE_SNAPSHOT` is enabled [src/windows_mcp/tree/service.py:21-23](), it logs the total time taken for capture:

```python
logger.info(
    "Snapshot tree profile: windows=%d ... total_ms=%.1f use_dom=%s",
    len(windows_handles),
    ...,
    (end_time - start_time) * 1000,
    use_dom,
)
```

**Sources:** [src/windows_mcp/tree/service.py:113-125]()

---

## Caching Limitations and Fallbacks

The caching system is designed with graceful degradation to handle edge cases where caching may fail:

1. **Fallback Mechanisms**: `build_cached_control()` returns the original uncached control if `BuildUpdatedCache()` fails [src/windows_mcp/tree/cache_utils.py:121-122]().
2. **Sequential Processing**: To avoid COM apartment threading deadlocks, windows are processed sequentially rather than in parallel, ensuring all UIA calls stay within the main thread's STA [src/windows_mcp/tree/service.py:138-145]().
3. **Dead Element Handling**: If a UIA element becomes invalid during traversal, the system catches `UIADeadElementError` and marks the handle as failed [src/windows_mcp/tree/service.py:151-152]().

**Sources:** [src/windows_mcp/tree/cache_utils.py:116-122](), [src/windows_mcp/tree/service.py:138-152]()

---

# Page: Virtual Desktop Manager

# Virtual Desktop Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/vdm/__init__.py](src/windows_mcp/vdm/__init__.py)
- [src/windows_mcp/vdm/core.py](src/windows_mcp/vdm/core.py)

</details>



## Purpose and Scope

The Virtual Desktop Manager (VDM) provides programmatic access to Windows Virtual Desktop functionality, enabling Windows-MCP to query, filter, and manipulate windows across multiple virtual desktops. This module wraps Windows COM interfaces to expose virtual desktop operations through a simplified Python API.

For UI element inspection and automation on individual windows, see [UI Automation (UIA) Core](6.1). For window enumeration and application management that uses VDM for desktop filtering, see [Desktop Service](5.2).

**Sources:** [src/windows_mcp/vdm/core.py:1-491]()

---

## Architecture Overview

The VDM implements a multi-layered architecture that bridges Python code to Windows internal COM interfaces, with special handling for different Windows build versions.

```mermaid
graph TB
    subgraph "Public API Layer"
        PublicFuncs["Public Functions<br/>is_window_on_current_desktop()<br/>get_window_desktop_id()<br/>move_window_to_desktop()<br/>create_desktop()<br/>remove_desktop()<br/>etc."]
    end
    
    subgraph "Manager Layer"
        ThreadLocal["Thread-Local Storage<br/>_thread_local"]
        ManagerFactory["_get_manager()"]
        VDMClass["VirtualDesktopManager"]
        GUIDMapper["GUID Simplification<br/>_get_simple_id()<br/>_resolve_guid()"]
    end
    
    subgraph "COM Interface Layer"
        IVDMPublic["IVirtualDesktopManager<br/>Standard Public API"]
        IVDMInternal["IVirtualDesktopManagerInternal<br/>Undocumented Internal API"]
        IVirtualDesktop["IVirtualDesktop<br/>Desktop Object"]
        IObjectArray["IObjectArray<br/>Desktop Enumeration"]
        IServiceProvider["IServiceProvider<br/>Service Resolution"]
    end
    
    subgraph "Windows OS Layer"
        CLSIDVDMPublic["CLSID_VirtualDesktopManager<br/>aa509086-5ca9-4c25-8f95-589d3c07b48a"]
        CLSIDImmersive["CLSID_ImmersiveShell<br/>C2F03A33-21F5-47FA-B4BB-156362A2F239"]
        VirtualDesktopDLL["Windows Virtual Desktop Subsystem<br/>UIAutomationCore.dll / Shell Components"]
    end
    
    PublicFuncs --> ManagerFactory
    ManagerFactory --> ThreadLocal
    ManagerFactory --> VDMClass
    VDMClass --> GUIDMapper
    
    VDMClass --> IVDMPublic
    VDMClass --> IVDMInternal
    IVDMInternal --> IVirtualDesktop
    IVDMInternal --> IObjectArray
    IVDMInternal --> IServiceProvider
    
    IVDMPublic --> CLSIDVDMPublic
    IServiceProvider --> CLSIDImmersive
    CLSIDVDMPublic --> VirtualDesktopDLL
    CLSIDImmersive --> VirtualDesktopDLL
```

**Architecture Notes:**
- **Thread-Local Pattern**: Each thread maintains its own `VirtualDesktopManager` instance to avoid COM threading issues [src/windows_mcp/vdm/core.py:15-21]().
- **Dual Interface Strategy**: Uses public `IVirtualDesktopManager` for basic operations and undocumented `IVirtualDesktopManagerInternal` for advanced features [src/windows_mcp/vdm/core.py:236-243]().
- **GUID Simplification**: Converts 36-character GUIDs to 8-character alphanumeric IDs for easier handling in tool responses [src/windows_mcp/vdm/core.py:23-50]().
- **Lazy Initialization**: Manager instances are created on first access per thread [src/windows_mcp/vdm/core.py:18-21]().

**Sources:** [src/windows_mcp/vdm/core.py:15-50](), [src/windows_mcp/vdm/core.py:219-250]()

---

## COM Interface Definitions

The VDM defines and wraps multiple COM interfaces to access Windows Virtual Desktop functionality. These interfaces vary by Windows build version.

### Standard Public Interface

```mermaid
graph LR
    subgraph "IVirtualDesktopManager"
        Method1["IsWindowOnCurrentVirtualDesktop<br/>HWND → BOOL"]
        Method2["GetWindowDesktopId<br/>HWND → GUID"]
        Method3["MoveWindowToDesktop<br/>HWND, GUID → void"]
    end
    
    CLSID["CLSID_VirtualDesktopManager<br/>aa509086-5ca9-4c25-8f95-589d3c07b48a"]
    IID["IID<br/>a5cd92ff-29be-454c-8d04-d82879fb3f1b"]
    
    CLSID --> IID
    IID --> Method1
    IID --> Method2
    IID --> Method3
```

The `IVirtualDesktopManager` interface [src/windows_mcp/vdm/core.py:40-64]() provides the officially documented API for basic virtual desktop operations. This interface is stable across Windows versions.

**Sources:** [src/windows_mcp/vdm/core.py:37-64]()

### Internal Management Interface

The `IVirtualDesktopManagerInternal` interface provides undocumented functionality for advanced desktop management:

| Method | Parameters | Purpose | Windows 10 | Windows 11 22621+ | Windows 11 26100+ |
|--------|-----------|---------|------------|------------------|------------------|
| `GetCount` | → UINT | Get total desktop count | ✓ | ✓ | ✓ |
| `GetCurrentDesktop` | → IVirtualDesktop* | Get active desktop object | ✓ | ✓ | ✓ |
| `GetDesktops` | → IObjectArray* | Enumerate all desktops | ✓ | ✓ | ✓ |
| `CreateDesktopW` | → IVirtualDesktop* | Create new desktop | ✓ | ✓ | ✓ |
| `RemoveDesktop` | IVirtualDesktop*, IVirtualDesktop* | Delete desktop with fallback | ✓ | ✓ | ✓ |
| `FindDesktop` | GUID → IVirtualDesktop* | Find desktop by GUID | ✓ | ✓ | ✓ |
| `SwitchDesktop` | IVirtualDesktop* → void | Switch active desktop | ✓ | ✓ | ✓ |
| `SetName` | IVirtualDesktop*, HSTRING | Rename desktop | ✗ | ✓ | ✓ |
| `MoveDesktop` | IVirtualDesktop*, UINT | Reorder desktops | ✗ | ✓ | ✓ |

**Interface IID by Windows Build:**
- Windows 10 (Build < 22621): `F31574D6-B682-4CDC-BD56-1827860ABEC6` [src/windows_mcp/vdm/core.py:147]()
- Windows 11 22621+: `A3175F2D-239C-4BD2-8AA0-EEBA8B0B138E` [src/windows_mcp/vdm/core.py:143]()
- Windows 11 26100+: `53F5CA0B-158F-4124-900C-057158060B27` [src/windows_mcp/vdm/core.py:140]()

**Sources:** [src/windows_mcp/vdm/core.py:138-217]()

### Desktop Object Interface

The `IVirtualDesktop` interface [src/windows_mcp/vdm/core.py:151-161]() represents individual virtual desktop objects:

```mermaid
graph TB
    IVirtualDesktop["IVirtualDesktop Interface"]
    
    GetID["GetID()<br/>Returns GUID identifier"]
    GetName["GetName()<br/>Returns HSTRING name"]
    GetWallpaper["GetWallpaperPath()<br/>Returns HSTRING path"]
    IsRemote["IsRemote()<br/>Remote desktop flag"]
    IsViewVisible["IsViewVisible(IApplicationView*)<br/>Check view visibility"]
    
    IVirtualDesktop --> GetID
    IVirtualDesktop --> GetName
    IVirtualDesktop --> GetWallpaper
    IVirtualDesktop --> IsRemote
    IVirtualDesktop --> IsViewVisible
```

**Sources:** [src/windows_mcp/vdm/core.py:151-161]()

---

## GUID Simplification System

Virtual desktops are identified by GUIDs, which are cumbersome for LLM-based tools. The VDM implements a bidirectional mapping system to convert GUIDs to short 8-character identifiers.

```mermaid
graph LR
    subgraph "GUID Mapping System"
        Input["Desktop GUID<br/>{C5E0CDCA-7B6E-41B2-...}"]
        GetSimple["_get_simple_id(guid_str)"]
        
        subgraph "Thread-Safe Storage"
            MapLock["_MAP_LOCK<br/>threading.Lock"]
            GUIDToSimple["_GUID_TO_SIMPLE<br/>dict[str, str]"]
            SimpleToGUID["_SIMPLE_TO_GUID<br/>dict[str, str]"]
        end
        
        Generate["Generate 8-char ID<br/>secrets.choice()<br/>lowercase + digits"]
        Output["Simple ID<br/>a7f3k2m9"]
        
        Resolve["_resolve_guid(simple_id)"]
        Lookup["Dict Lookup"]
        OrigGUID["Original GUID"]
    end
    
    Input --> GetSimple
    GetSimple --> MapLock
    MapLock --> GUIDToSimple
    GUIDToSimple -->|exists| Output
    GUIDToSimple -->|missing| Generate
    Generate --> SimpleToGUID
    Generate --> GUIDToSimple
    Generate --> Output
    
    Output -.-> Resolve
    Resolve --> MapLock
    MapLock --> Lookup
    Lookup --> SimpleToGUID
    SimpleToGUID --> OrigGUID
```

**Implementation Details:**
- **Thread Safety**: All mapping operations are protected by `_MAP_LOCK` [src/windows_mcp/vdm/core.py:23]().
- **ID Generation**: Uses `secrets.choice()` with alphanumeric alphabet to generate cryptographically random 8-character IDs [src/windows_mcp/vdm/core.py:33-38]().
- **Collision Handling**: Regenerates IDs if collision detected [src/windows_mcp/vdm/core.py:36-37]().
- **Normalization**: GUIDs are uppercased before storage to ensure consistent lookups [src/windows_mcp/vdm/core.py:27]().
- **Bidirectional**: Both `simple_id → guid` and `guid → simple_id` mappings are maintained [src/windows_mcp/vdm/core.py:24-25]().

**Sources:** [src/windows_mcp/vdm/core.py:23-50]()

---

## Thread-Local Manager Pattern

To avoid COM threading conflicts, each thread maintains its own `VirtualDesktopManager` instance through thread-local storage.

```mermaid
graph TB
    Thread1["Thread 1<br/>Main MCP Server"]
    Thread2["Thread 2<br/>Tree Service Worker"]
    Thread3["Thread 3<br/>Desktop Service Call"]
    
    GetManager1["_get_manager()"]
    GetManager2["_get_manager()"]
    GetManager3["_get_manager()"]
    
    ThreadLocal["_thread_local<br/>threading.local()"]
    
    Manager1["VirtualDesktopManager<br/>Instance 1"]
    Manager2["VirtualDesktopManager<br/>Instance 2"]
    Manager3["VirtualDesktopManager<br/>Instance 3"]
    
    COM1["COM Initialized<br/>CoInitialize()"]
    COM2["COM Initialized<br/>CoInitialize()"]
    COM3["COM Initialized<br/>CoInitialize()"]
    
    Thread1 --> GetManager1
    Thread2 --> GetManager2
    Thread3 --> GetManager3
    
    GetManager1 --> ThreadLocal
    GetManager2 --> ThreadLocal
    GetManager3 --> ThreadLocal
    
    ThreadLocal -->|first access| Manager1
    ThreadLocal -->|first access| Manager2
    ThreadLocal -->|first access| Manager3
    
    Manager1 --> COM1
    Manager2 --> COM2
    Manager3 --> COM3
```

**Lazy Initialization Logic:**
```python
def _get_manager():
    if not hasattr(_thread_local, "manager"):
        _thread_local.manager = VirtualDesktopManager()
    return _thread_local.manager
```

This pattern [src/windows_mcp/vdm/core.py:18-21]() ensures each thread gets its own COM-initialized manager instance, preventing `RPC_E_CHANGED_MODE` errors.

**Sources:** [src/windows_mcp/vdm/core.py:15-21](), [src/windows_mcp/vdm/core.py:233]()

---

## VirtualDesktopManager Class

The `VirtualDesktopManager` class [src/windows_mcp/vdm/core.py:219-472]() is the core implementation that wraps COM interfaces and provides high-level desktop management operations.

### Initialization

```mermaid
graph TB
    Init["__init__()"]
    
    CoInit["CoInitialize(None)<br/>Initialize COM for thread"]
    
    CreatePublic["CreateObject(<br/>CLSID_VirtualDesktopManager,<br/>IVirtualDesktopManager)"]
    
    CreateService["CreateObject(<br/>CLSID_ImmersiveShell,<br/>IServiceProvider)"]
    
    QueryService["QueryService(<br/>CLSID_VirtualDesktopManagerInternal,<br/>IVirtualDesktopManagerInternal._iid_)"]
    
    QueryInterface["QueryInterface(<br/>IVirtualDesktopManagerInternal)"]
    
    PublicManager["self._manager<br/>IVirtualDesktopManager"]
    InternalManager["self._internal_manager<br/>IVirtualDesktopManagerInternal"]
    
    ErrorPublic["Log error<br/>self._manager = None"]
    ErrorInternal["Log warning<br/>self._internal_manager = None"]
    
    Init --> CoInit
    CoInit --> CreatePublic
    CreatePublic -->|success| PublicManager
    CreatePublic -->|failure| ErrorPublic
    
    PublicManager --> CreateService
    CreateService --> QueryService
    QueryService --> QueryInterface
    QueryInterface -->|success| InternalManager
    QueryInterface -->|failure| ErrorInternal
```

**Key Initialization Steps:**
1. **COM Initialization**: Calls `CoInitialize()` to set up COM for the current thread [src/windows_mcp/vdm/core.py:233]().
2. **Public Interface Creation**: Instantiates `IVirtualDesktopManager` using documented CLSID [src/windows_mcp/vdm/core.py:236-237]().
3. **Internal Interface Acquisition**: Uses `IServiceProvider` from `CLSID_ImmersiveShell` to access undocumented `IVirtualDesktopManagerInternal` [src/windows_mcp/vdm/core.py:240-243]().
4. **Graceful Degradation**: Falls back to public-only functionality if internal interface fails [src/windows_mcp/vdm/core.py:244-246]().

**Sources:** [src/windows_mcp/vdm/core.py:225-249]()

### Core Window Operations

The manager provides three fundamental window-desktop operations using the public `IVirtualDesktopManager` interface:

| Method | Parameters | Return Type | Fallback Behavior |
|--------|-----------|-------------|-------------------|
| `is_window_on_current_desktop` | `hwnd: int` | `bool` | Returns `True` if manager unavailable [src/windows_mcp/vdm/core.py:252-260]() |
| `get_window_desktop_id` | `hwnd: int` | `str` (simple ID) | Returns `""` on error [src/windows_mcp/vdm/core.py:262-273]() |
| `move_window_to_desktop` | `hwnd: int, desktop_id: str` | `None` | Silent failure with error log [src/windows_mcp/vdm/core.py:275-285]() |

**Sources:** [src/windows_mcp/vdm/core.py:251-285]()

### Advanced Desktop Management

The internal manager interface enables creation, deletion, switching, and enumeration of virtual desktops:

**Desktop Creation** [src/windows_mcp/vdm/core.py:287-305]():
- Creates desktop via `CreateDesktopW()` method.
- Extracts GUID and converts to simple ID.
- Optionally renames desktop using `SetName()` (Windows 11 22621+).

**Desktop Removal** [src/windows_mcp/vdm/core.py:307-344]():
- Requires fallback desktop parameter.
- Enumerates all desktops to find suitable fallback.
- Calls `RemoveDesktop(target, fallback)` with desktop objects.

**Desktop Switching** [src/windows_mcp/vdm/core.py:373-388]():
- Resolves simple ID to GUID.
- Finds `IVirtualDesktop` object via `FindDesktop()`.
- Calls `SwitchDesktop()` to change active desktop.

**Desktop Renaming** [src/windows_mcp/vdm/core.py:346-371]():
- Creates `HSTRING` wrapper for new name using `WindowsCreateString()` [src/windows_mcp/vdm/core.py:121-128]().
- Calls `SetName()` method (requires Windows 11 22621+).
- Properly deletes `HSTRING` resource via `WindowsDeleteString()` [src/windows_mcp/vdm/core.py:131-134]().

**Sources:** [src/windows_mcp/vdm/core.py:287-388]()

### Desktop Enumeration

The manager provides two enumeration methods:

**`get_all_desktops()`** [src/windows_mcp/vdm/core.py:390-427]():
- Retrieves `IObjectArray` from `GetDesktops()`.
- Iterates over array, querying each desktop for ID and name.
- Falls back to `"Desktop N"` naming if `GetName()` unavailable or fails.
- Returns list of dictionaries: `[{'id': str, 'name': str}, ...]`

**`get_current_desktop()`** [src/windows_mcp/vdm/core.py:430-471]():
- Gets active desktop object via `GetCurrentDesktop()`.
- Extracts GUID and converts to simple ID.
- Attempts to retrieve name via `GetName()`.
- If name unavailable, iterates all desktops to find index and generate `"Desktop N"` name.

**Sources:** [src/windows_mcp/vdm/core.py:390-471]()

---

## Public API Functions

The module exposes module-level convenience functions that delegate to the thread-local manager:

| Function | Line Reference | Purpose |
|----------|---------------|---------|
| `is_window_on_current_desktop(hwnd)` | [src/windows_mcp/vdm/core.py:24-25]() | Check if window is on active desktop |
| `get_window_desktop_id(hwnd)` | [src/windows_mcp/vdm/core.py:28-29]() | Get desktop ID for window |
| `move_window_to_desktop(hwnd, desktop_id)` | [src/windows_mcp/vdm/core.py:32-33]() | Move window to specified desktop |
| `create_desktop(name)` | [src/windows_mcp/vdm/core.py:473-474]() | Create new desktop with optional name |
| `remove_desktop(desktop_id)` | [src/windows_mcp/vdm/core.py:476-477]() | Delete desktop by ID |
| `rename_desktop(desktop_id, new_name)` | [src/windows_mcp/vdm/core.py:479-480]() | Rename existing desktop |
| `switch_desktop(desktop_id)` | [src/windows_mcp/vdm/core.py:482-483]() | Switch to specified desktop |
| `get_all_desktops()` | [src/windows_mcp/vdm/core.py:485-486]() | List all desktops |
| `get_current_desktop()` | [src/windows_mcp/vdm/core.py:488-489]() | Get active desktop info |

**Sources:** [src/windows_mcp/vdm/core.py:24-489]()

---

## Windows Version Compatibility

The VDM adapts its COM interface definitions based on Windows build number [src/windows_mcp/vdm/core.py:137-148]().

| Windows Version | Build Range | IVirtualDesktopManagerInternal IID | IVirtualDesktop IID |
|----------------|-------------|-----------------------------------|-------------------|
| Windows 10 | < 22621 | F31574D6-... | FF72FFDD-... |
| Windows 11 22H2 | 22621 - 26099 | A3175F2D-... | 3F07F4BE-... |
| Windows 11 24H2 | >= 26100 | 53F5CA0B-... | 3F07F4BE-... |

**Sources:** [src/windows_mcp/vdm/core.py:137-148]()

---

## HSTRING Management

Windows Runtime APIs use `HSTRING` for string parameters, which require explicit lifecycle management.

```python
hs_name = create_hstring(new_name)
try:
    if hasattr(self._internal_manager, "SetName"):
        self._internal_manager.SetName(target_desktop, hs_name)
finally:
    delete_hstring(hs_name)
```

**Key Considerations:**
- **Function Pointers**: Loaded from `combase.dll` [src/windows_mcp/vdm/core.py:109-115]().
- **Resource Cleanup**: Uses `try/finally` to ensure `delete_hstring()` is always called [src/windows_mcp/vdm/core.py:361-371]().

**Sources:** [src/windows_mcp/vdm/core.py:104-136](), [src/windows_mcp/vdm/core.py:361-371]()

---

# Page: Data Models and Views

# Data Models and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/desktop/views.py](src/windows_mcp/desktop/views.py)
- [src/windows_mcp/tree/views.py](src/windows_mcp/tree/views.py)

</details>



This document provides a comprehensive reference for all data structures used throughout Windows-MCP. These models represent the state captured from Windows UI elements, desktop environments, and automation interactions.

For detailed documentation of specific model categories, see:
- Desktop state models including `DesktopState`, `Window`, and related classes: [Desktop State Models](#7.1)
- Tree state models including `TreeState`, `SemanticNode`, and node types: [Tree State Models](#7.2)

For information about how these models are populated and used by services, see [Core Services](#5).

## Model Organization

Windows-MCP uses two primary model namespaces located in separate modules:

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `src/windows_mcp/desktop/views.py` | Desktop-level state and window management | `DesktopState`, `Window`, `Status`, `Browser`, `Size` |
| `src/windows_mcp/tree/views.py` | UI element tree structures and spatial data | `TreeState`, `SemanticNode`, `TreeElementNode`, `ScrollElementNode`, `BoundingBox`, `Center` |

The desktop views module imports `TreeState` and `BoundingBox` from tree views, establishing a dependency relationship where desktop state contains tree state as a component [src/windows_mcp/desktop/views.py:1]().

**Sources:** [src/windows_mcp/desktop/views.py:1-94](), [src/windows_mcp/tree/views.py:1-208]()

## Model Hierarchy

The following diagram shows the class relationships and composition structure of all data models in the system, including the hierarchical `SemanticNode` structure:

```mermaid
classDiagram
    class DesktopState {
        +dict active_desktop
        +list~dict~ all_desktops
        +Window active_window
        +list~Window~ windows
        +Image screenshot
        +tuple cursor_position
        +Size screenshot_original_size
        +BoundingBox screenshot_region
        +list~int~ screenshot_displays
        +TreeState tree_state
        +active_desktop_to_string() str
        +desktops_to_string() str
        +active_window_to_string() str
        +windows_to_string() str
    }
    
    class Window {
        +str name
        +bool is_browser
        +int depth
        +Status status
        +BoundingBox bounding_box
        +int handle
        +int process_id
        +to_row() list
    }
    
    class TreeState {
        +bool status
        +TreeElementNode root_node
        +ScrollElementNode dom_node
        +list~TreeElementNode~ interactive_nodes
        +list~ScrollElementNode~ scrollable_nodes
        +list~TextElementNode~ dom_informative_nodes
        +SemanticNode semantic_tree_root
        +semantic_tree_to_string() str
        +interactive_elements_to_string() str
        +scrollable_elements_to_string() str
    }

    class SemanticNode {
        +str control_type
        +str element_type
        +str name
        +str window_name
        +Center center
        +BoundingBox bounding_box
        +dict metadata
        +list~SemanticNode~ children
        +add_child(SemanticNode)
    }
    
    class TreeElementNode {
        +BoundingBox bounding_box
        +Center center
        +str name
        +str control_type
        +str window_name
        +dict metadata
    }
    
    class BoundingBox {
        +int left
        +int top
        +int right
        +int bottom
        +int width
        +int height
        +from_bounding_rectangle(Any) BoundingBox
        +get_center() Center
    }
    
    class Center {
        +int x
        +int y
        +to_string() str
    }
    
    DesktopState "1" *-- "0..1" Window : active_window
    DesktopState "1" *-- "0..*" Window : windows
    DesktopState "1" *-- "0..1" TreeState : tree_state
    
    Window "1" *-- "1" BoundingBox : bounding_box
    
    TreeState "1" *-- "0..1" SemanticNode : semantic_tree_root
    TreeState "1" *-- "0..*" TreeElementNode : interactive_nodes
    
    SemanticNode "1" *-- "0..*" SemanticNode : children
    SemanticNode "1" *-- "0..1" BoundingBox : bounding_box
    SemanticNode "1" *-- "0..1" Center : center
    
    TreeElementNode "1" *-- "1" BoundingBox : bounding_box
    TreeElementNode "1" *-- "1" Center : center
    
    BoundingBox ..> Center : creates
```

**Sources:** [src/windows_mcp/desktop/views.py:28-94](), [src/windows_mcp/tree/views.py:85-208]()

## State Capture Data Flow

This diagram shows how data models are created and populated through the service layer, mapping code entities to their roles in the state capture pipeline:

```mermaid
graph TB
    subgraph "MCP Tools Layer"
        SnapshotTool["Snapshot Tool<br/>(__main__.py:snapshot)"]
    end
    
    subgraph "Desktop Service Layer"
        DesktopService["DesktopService<br/>(desktop/service.py)"]
        GetState["get_state()<br/>Creates DesktopState"]
    end
    
    subgraph "Tree Service Layer"
        TreeService["TreeService<br/>(tree/service.py)"]
        TreeGetState["get_state()<br/>Creates TreeState"]
        SemanticBuilder["build_semantic_tree()<br/>Creates SemanticNode hierarchy"]
    end
    
    subgraph "Data Models Output"
        DesktopStateModel["DesktopState<br/>(desktop/views.py:58)"]
        WindowModel["Window objects<br/>(desktop/views.py:28)"]
        TreeStateModel["TreeState<br/>(tree/views.py:156)"]
        SemanticNodeModel["SemanticNode<br/>(tree/views.py:86)"]
        TreeElementModel["TreeElementNode<br/>(tree/views.py:221)"]
        BoundingBoxModel["BoundingBox<br/>(tree/views.py:185)"]
    end
    
    SnapshotTool --> GetState
    GetState --> TreeGetState
    
    TreeGetState --> SemanticBuilder
    SemanticBuilder --> SemanticNodeModel
    
    GetState --> DesktopStateModel
    GetState --> WindowModel
    
    TreeGetState --> TreeStateModel
    TreeGetState --> TreeElementModel
    
    TreeStateModel --> DesktopStateModel
    WindowModel --> BoundingBoxModel
    SemanticNodeModel --> BoundingBoxModel
    TreeElementModel --> BoundingBoxModel
```

**Sources:** [src/windows_mcp/desktop/views.py:58-94](), [src/windows_mcp/tree/views.py:156-183]()

## Spatial Data Models

Both tree and desktop models use spatial coordinate systems to represent UI element positions and dimensions:

### BoundingBox

The `BoundingBox` class [src/windows_mcp/tree/views.py:185-218]() stores rectangular regions using both edge coordinates (left, top, right, bottom) and dimensions (width, height). 

| Method | Format | Example Output |
|--------|--------|----------------|
| `xywh_to_string()` | (left, top, width, height) | `(100,200,150,75)` |
| `xyxy_to_string()` | (left, top, right, bottom) | `(100,200,250,275)` |
| `get_center()` | Returns `Center` object | `Center(x=175, y=237)` |

The `from_bounding_rectangle()` class method [src/windows_mcp/tree/views.py:194-202]() constructs instances from UIAutomation COM API rectangle objects.

### Center

The `Center` class [src/windows_mcp/tree/views.py:237-243]() represents 2D points, typically used for element centers where input operations should be targeted. The `to_string()` method produces compact coordinate pairs like `(175,237)`.

**Sources:** [src/windows_mcp/tree/views.py:185-243]()

## Model Serialization and Views

All models implement methods to produce human-readable representations for AI agent consumption.

### Tabular Format (Desktop Models)
Desktop state models use the `tabulate` library to generate aligned tables for active windows and desktop lists [src/windows_mcp/desktop/views.py:72-93]().

### Semantic Tree View
The `SemanticNode` hierarchy provides a structural representation of the UI [src/windows_mcp/tree/views.py:86-103](). It classifies nodes into types like `desktop`, `window`, `structural`, `interactive`, and `scrollable` [src/windows_mcp/tree/views.py:89-95](). The `semantic_tree_to_string()` method [src/windows_mcp/tree/views.py:166-171]() renders this as an indented tree with metadata like focused status, values, and suggested actions [src/windows_mcp/tree/views.py:109-121]().

### Linear List View
`TreeState` also maintains flat lists of `interactive_nodes` and `scrollable_nodes` [src/windows_mcp/tree/views.py:160-161](). These are serialized into a multi-line string using `_render_tree` [src/windows_mcp/tree/views.py:61-78](), which groups elements by window and provides coordinates and actions.

**Sources:** [src/windows_mcp/tree/views.py:61-182](), [src/windows_mcp/desktop/views.py:72-93]()

## Enumeration Types

### Status Enum
The `Status` enum [src/windows_mcp/desktop/views.py:20-24]() defines window visibility states: `MAXIMIZED`, `MINIMIZED`, `NORMAL`, and `HIDDEN`.

### Browser Enum
The `Browser` enum [src/windows_mcp/desktop/views.py:8-17]() identifies browser applications (`CHROME`, `EDGE`, `FIREFOX`) for specialized DOM extraction. It includes a `has_process()` helper to check if a process name belongs to a known browser [src/windows_mcp/desktop/views.py:13-17]().

**Sources:** [src/windows_mcp/desktop/views.py:8-24]()

## Metadata and Actions

The system uses a metadata dictionary to store control-specific state and mapping logic to suggest appropriate tool interactions:

- **Action Mapping:** The `_ACTION_MAP` [src/windows_mcp/tree/views.py:7-16]() and `_action_for` function [src/windows_mcp/tree/views.py:19-20]() translate UIAutomation control types (e.g., "combo box") into MCP tool actions (e.g., "select").
- **Metadata Strings:** Functions like `_node_meta_str` [src/windows_mcp/tree/views.py:23-43]() and `_scroll_meta_str` [src/windows_mcp/tree/views.py:46-58]() extract and format properties such as `focused`, `value`, `toggle_state`, and `scroll_percent` for the text-based views.

**Sources:** [src/windows_mcp/tree/views.py:7-60]()

## Related Documentation

For implementation details of how these models are created:
- Desktop Service state capture: [Desktop Service](#5.2)
- Tree Service traversal logic: [Tree Service](#5.3)
- UIAutomation wrapper layer: [UI Automation Core](#6.1)

For specific model details:
- Complete desktop model reference: [Desktop State Models](#7.1)
- Complete tree model reference: [Tree State Models](#7.2)

---

# Page: Desktop State Models

# Desktop State Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/desktop/views.py](src/windows_mcp/desktop/views.py)

</details>



This page documents the data models that represent the desktop state in Windows-MCP. These models are defined in [src/windows_mcp/desktop/views.py]() and are used to capture and structure information about the Windows desktop, including windows, their statuses, sizes, and spatial relationships.

For information about UI element tree models (`TreeState`, `TreeElementNode`, etc.), see [Tree State Models](#7.2).

## Overview

The desktop state models provide a structured representation of the Windows desktop at a point in time. These models are populated by the `Desktop` service and consumed by MCP tools like `Snapshot`, `App`, and interaction tools.

The core models form a hierarchy:

```mermaid
graph TB
    DesktopState["DesktopState<br/>(dataclass)"]
    Window["Window<br/>(dataclass)"]
    Status["Status<br/>(Enum)"]
    Size["Size<br/>(dataclass)"]
    BoundingBox["BoundingBox<br/>(from tree.views)"]
    TreeState["TreeState<br/>(from tree.views)"]
    Browser["Browser<br/>(Enum)"]
    
    DesktopState -->|"active_window: Window | None"| Window
    DesktopState -->|"windows: list[Window]"| Window
    DesktopState -->|"screenshot_original_size: Size | None"| Size
    DesktopState -->|"screenshot_region: BoundingBox | None"| BoundingBox
    DesktopState -->|"tree_state: TreeState | None"| TreeState
    
    Window -->|"status: Status"| Status
    Window -->|"bounding_box: BoundingBox"| BoundingBox
    Window -->|"is_browser: bool"| Browser
```

**Sources:** [src/windows_mcp/desktop/views.py:8-70]()

## Model Definitions

### DesktopState

The `DesktopState` dataclass is the top-level model that encapsulates the complete state of the Windows desktop at a specific moment.

| Field | Type | Description |
|-------|------|-------------|
| `active_desktop` | `dict` | Current virtual desktop metadata (id, name) |
| `all_desktops` | `list[dict]` | All available virtual desktops |
| `active_window` | `Window \| None` | The currently focused window |
| `windows` | `list[Window]` | All other visible windows |
| `screenshot` | `Image \| None` | PIL Image or bytes if captured |
| `cursor_position` | `tuple[int, int] \| None` | (x, y) cursor coordinates |
| `screenshot_original_size` | `Size \| None` | Dimensions of the original desktop/monitor |
| `screenshot_region` | `BoundingBox \| None` | Sub-region if display filtering applied |
| `screenshot_displays` | `list[int] \| None` | Display indices included in capture |
| `screenshot_backend` | `str \| None` | Backend used for capture (e.g., dxcam, pillow) |
| `tree_state` | `TreeState \| None` | UI element tree state |
| `capture_sec` | `float` | Time taken to capture the state in seconds |

The model provides formatting methods for console output using the `tabulate` library:
- `active_desktop_to_string()` [src/windows_mcp/desktop/views.py:72-75]()
- `desktops_to_string()` [src/windows_mcp/desktop/views.py:77-80]()
- `active_window_to_string()` [src/windows_mcp/desktop/views.py:82-86]()
- `windows_to_string()` [src/windows_mcp/desktop/views.py:88-93]()

**Sources:** [src/windows_mcp/desktop/views.py:58-93]()

### Window

The `Window` dataclass represents a single application window on the desktop.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Window title text |
| `is_browser` | `bool` | True if window is Chrome, Edge, or Firefox |
| `depth` | `int` | Enumeration order from window list (Z-order) |
| `status` | `Status` | Window state (Maximized/Minimized/Normal/Hidden) |
| `bounding_box` | `BoundingBox` | Screen coordinates and dimensions |
| `handle` | `int` | Native window handle (HWND) |
| `process_id` | `int` | Process ID that owns the window |

The `to_row()` method returns window data as a list suitable for tabular formatting [src/windows_mcp/desktop/views.py:37-45]().

**Sources:** [src/windows_mcp/desktop/views.py:28-46]()

### Status Enum

The `Status` enum represents the possible window states in Windows.

```python
class Status(Enum):
    MAXIMIZED = "Maximized"  # Window fills screen
    MINIMIZED = "Minimized"  # Window in taskbar
    NORMAL = "Normal"        # Window at custom size
    HIDDEN = "Hidden"        # Window not visible
```

**Sources:** [src/windows_mcp/desktop/views.py:20-24]()

### Size

A simple dataclass representing 2D dimensions.

| Field | Type | Description |
|-------|------|-------------|
| `width` | `int` | Width in pixels |
| `height` | `int` | Height in pixels |

Provides `to_string()` method that returns format `"(width,height)"` [src/windows_mcp/desktop/views.py:53-54]().

**Sources:** [src/windows_mcp/desktop/views.py:48-54]()

### Browser Enum

The `Browser` enum identifies known browser processes for DOM extraction purposes.

```python
class Browser(Enum):
    CHROME = "chrome"
    EDGE = "msedge"
    FIREFOX = "firefox"
```

The `has_process(process_name: str) -> bool` class method checks if a process name matches any browser by maintaining a cached set of process names [src/windows_mcp/desktop/views.py:14-17]().

**Sources:** [src/windows_mcp/desktop/views.py:8-17]()

## State Construction Flow

The following diagram bridges the tool request to the code entities that populate `DesktopState`.

```mermaid
sequenceDiagram
    participant Tool as "Snapshot Tool"
    participant DesktopSvc as "DesktopService"
    participant UIA as "UIAutomation Core"
    participant VDM as "VDM Core"
    participant TreeSvc as "TreeService"
    
    Tool->>DesktopSvc: "get_state(use_vision, use_ui_tree)"
    
    rect secondary
    Note right of DesktopSvc: "Window Discovery"
    DesktopSvc->>UIA: "EnumWindows / GetForegroundWindow"
    UIA-->>DesktopSvc: "HWNDs / Active HWND"
    end
    
    rect secondary
    Note right of DesktopSvc: "Virtual Desktop State"
    DesktopSvc->>VDM: "get_current_desktop / get_all_desktops"
    VDM-->>DesktopSvc: "active_desktop / all_desktops"
    end
    
    rect secondary
    Note right of DesktopSvc: "UI Tree Extraction"
    DesktopSvc->>TreeSvc: "get_state(active_handle, ...)"
    TreeSvc-->>DesktopSvc: "TreeState instance"
    end
    
    DesktopSvc->>DesktopSvc: "Instantiate DesktopState"
    DesktopSvc-->>Tool: "DesktopState"
```

**Sources:** [src/windows_mcp/desktop/views.py:58-70](), [src/windows_mcp/tree/views.py:1-40]()

## Relationship with Tree State

`DesktopState` serves as a container for `TreeState`. While `DesktopState` handles top-level OS entities like Windows and Virtual Desktops, the `TreeState` (imported from `windows_mcp.tree.views`) handles the fine-grained hierarchy of UI elements inside those windows.

```mermaid
classDiagram
    class DesktopState {
        +active_window: Window
        +windows: List[Window]
        +tree_state: TreeState
    }
    class Window {
        +name: str
        +handle: int
        +bounding_box: BoundingBox
    }
    class TreeState {
        +interactive_nodes: List[TreeElementNode]
        +scrollable_nodes: List[ScrollElementNode]
    }
    class BoundingBox {
        +left: int
        +top: int
        +width: int
        +height: int
    }

    DesktopState *-- Window
    DesktopState *-- TreeState
    Window *-- BoundingBox
    TreeState *-- BoundingBox
```

**Sources:** [src/windows_mcp/desktop/views.py:1-70](), [src/windows_mcp/tree/views.py:1-10]()

## Model Serialization

`DesktopState` and its nested models are primarily serialized to JSON for transmission over the MCP protocol.

1. **Window Serialization**: The `to_row()` method [src/windows_mcp/desktop/views.py:37-45]() is used when the server needs to present window lists as text tables to the LLM.
2. **Coordinate Resolution**: Tools use the `bounding_box` (a `BoundingBox` object) to resolve click targets. The `BoundingBox` class (defined in `tree.views`) provides the spatial context for every window and UI element [src/windows_mcp/tree/views.py:1-10]().
3. **Enum Handling**: `Status` and `Browser` enums are serialized as their string values (e.g., `"Maximized"`, `"chrome"`) [src/windows_mcp/desktop/views.py:8-24]().

**Sources:** [src/windows_mcp/desktop/views.py:1-93](), [src/windows_mcp/tree/views.py:1-10]()

---

# Page: Tree State Models

# Tree State Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/tree/views.py](src/windows_mcp/tree/views.py)

</details>



This document describes the data models used to represent UI element tree state captured by the Tree Service. These models define the structure of interactive, scrollable, and informative UI elements across Windows applications, including the hierarchical `SemanticNode` structure used for structured tree representation.

For information about desktop-level state models (DesktopState, Window, Browser), see [7.1 Desktop State Models](). For details on how these models are populated during tree traversal, see [5.3 Tree Service]().

---

## Overview

The Tree State Models are defined in [src/windows_mcp/tree/views.py:1-206]() and serve as the structured output of UI element tree traversal. These models encapsulate UI elements discovered during traversal into specific categories:

1.  **Interactive elements** - Actionable controls like buttons and inputs.
2.  **Scrollable elements** - Containers with scroll patterns for navigation.
3.  **Informative elements** - Static text content, primarily from browser DOM.
4.  **Semantic hierarchy** - A nested parent-child representation of the UI.

All tree state models are lightweight dataclasses designed for efficient serialization and transmission through the MCP protocol.

**Sources:** [src/windows_mcp/tree/views.py:1-206]()

---

## SemanticNode Hierarchy

The `SemanticNode` represents a node in a full parent-child UI tree. Unlike the flat lists used for tool interaction, this model preserves the structural relationships of the UI.

### Class Definition

```python
@dataclass
class SemanticNode:
    control_type: str
    element_type: str
    name: str = ""
    window_name: str = ""
    center: Optional["Center"] = None
    bounding_box: Optional["BoundingBox"] = None
    metadata: dict[str, Any] = field(default_factory=dict)
    children: list["SemanticNode"] = field(default_factory=list)
```

[src/windows_mcp/tree/views.py:86-103]()

### Element Types

The `element_type` field classifies the node's role in the tree:

| Type | Description |
| :--- | :--- |
| `desktop` | Synthetic root of the entire tree. |
| `window` | Top-level application window. |
| `structural` | Named containers (toolbar, group, pane, etc.). |
| `interactive` | Actionable element with (x,y) coordinates. |
| `scrollable` | Scrollable region with (x,y) coordinates. |

[src/windows_mcp/tree/views.py:89-95]()

### Hierarchy Management

The tree is refined through several utility functions:
*   `_prune_structural`: Removes structural nodes that contain no children to reduce noise. [src/windows_mcp/tree/views.py:140-146]()
*   `_reverse_children_order`: Corrects child ordering because `tree_traversal` visits children in reverse order for stack-based processing. [src/windows_mcp/tree/views.py:148-153]()

**Sources:** [src/windows_mcp/tree/views.py:86-153]()

---

## TreeState Class

The `TreeState` class is the top-level container that aggregates all UI elements and the semantic tree discovered during traversal.

### Class Definition

```python
@dataclass
class TreeState:
    status: bool = True
    root_node: "TreeElementNode | None" = None
    dom_node: "ScrollElementNode | None" = None
    interactive_nodes: list["TreeElementNode"] = field(default_factory=list)
    scrollable_nodes: list["ScrollElementNode"] = field(default_factory=list)
    dom_informative_nodes: list["TextElementNode"] = field(default_factory=list)
    capture_sec: float = 0.0
    semantic_tree_root: "SemanticNode | None" = None
```

[src/windows_mcp/tree/views.py:156-164]()

### Construction Flow

```mermaid
graph TD
    subgraph "Tree Service"
        GetState["Tree.get_state()"]
        Traversal["tree_traversal()"]
        GetNodes["get_nodes()"]
    end
    
    subgraph "TreeState Construction"
        CreateRoot["Create root_node<br/>(Desktop)"]
        CreateDOM["Create dom_node<br/>(if browser)"]
        SemanticRoot["Create semantic_tree_root"]
        Aggregate["Aggregate nodes from<br/>all windows"]
    end
    
    subgraph "Output Models"
        TreeState["TreeState"]
        Interactive["interactive_nodes:<br/>list[TreeElementNode]"]
        Scrollable["scrollable_nodes:<br/>list[ScrollElementNode]"]
        Semantic["semantic_tree_root:<br/>SemanticNode"]
    end
    
    GetState --> GetNodes
    GetNodes --> Traversal
    Traversal --> CreateRoot
    Traversal --> CreateDOM
    Traversal --> SemanticRoot
    Traversal --> Aggregate
    
    CreateRoot --> TreeState
    CreateDOM --> TreeState
    SemanticRoot --> TreeState
    Aggregate --> TreeState
    
    TreeState --> Interactive
    TreeState --> Scrollable
    TreeState --> Semantic
```

**Sources:** [src/windows_mcp/tree/views.py:156-164](), [src/windows_mcp/tree/service.py:31-82]()

---

## TreeElementNode

Represents interactive UI elements that can be clicked, typed into, or otherwise manipulated.

### Class Definition

```python
@dataclass
class TreeElementNode:
    bounding_box: BoundingBox
    center: Center
    name: str = ""
    control_type: str = ""
    window_name: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
```

[src/windows_mcp/tree/views.py:210-216]()

### Action Mapping

The system automatically maps UIA `control_type` strings to semantic actions used in text representations via `_action_for`.

| Control Type | Action |
| :--- | :--- |
| `edit` | `fill` |
| `check box` / `checkbox` | `toggle` |
| `combo box` / `combobox` | `select` |
| `slider` | `slide` |
| `document` | `scroll` |
| (Default) | `click` |

[src/windows_mcp/tree/views.py:7-20]()

---

## ScrollElementNode

Represents scrollable container elements with vertical or horizontal scroll patterns.

### Class Definition

```python
@dataclass
class ScrollElementNode:
    name: str
    control_type: str
    window_name: str
    bounding_box: BoundingBox
    center: Center
    metadata: dict[str, Any] = field(default_factory=dict)
```

[src/windows_mcp/tree/views.py:238-244]()

### Scroll Metadata Formatting

Scroll state is serialized into a compact bracketed format using `_scroll_meta_str`:
*   `v:25%`: Vertical scroll percentage.
*   `h:0%`: Horizontal scroll percentage.
*   `focused`: Indicates the scrollable region has focus.

[src/windows_mcp/tree/views.py:46-58]()

---

## Visualization and Serialization

`TreeState` provides methods to render the tree for AI consumption.

### Semantic Tree Rendering

The `semantic_tree_to_string()` method produces a visual tree structure using box-drawing characters.

```python
def _render_semantic_node(node: SemanticNode, lines: list[str], prefix: str, is_last: bool) -> None:
    # ... logic to append ├── or └── connectors ...
```

[src/windows_mcp/tree/views.py:124-138]()

**Example Output:**
```text
desktop
├── window "Calculator"
│   ├── group "Number Pad"
│   │   ├── (100,200) button "1"  [action: click]
│   │   └── (150,200) button "2"  [action: click]
```

### Node Classification Logic

During traversal, nodes are classified into the hierarchy based on their UIA properties.

```mermaid
graph TD
    subgraph "Code Entity Space"
        UIA["UIA IUIAutomationElement"]
        Classify["tree_traversal() Classification"]
        Node["SemanticNode"]
    end

    subgraph "Natural Language Space"
        Root["Desktop Root"]
        Win["Application Window"]
        Struct["Structural Container"]
        Interact["Interactive Control"]
    end

    UIA --> Classify
    Classify -- "Root element" --> Node
    Node -- "element_type: desktop" --> Root
    
    Classify -- "Window handle" --> Node
    Node -- "element_type: window" --> Win

    Classify -- "Is structural type?" --> Node
    Node -- "element_type: structural" --> Struct

    Classify -- "Is interactive?" --> Node
    Node -- "element_type: interactive" --> Interact
```

**Sources:** [src/windows_mcp/tree/views.py:86-121](), [src/windows_mcp/tree/service.py:154-258]()

---

## Supporting Data Structures

### BoundingBox

Represents the spatial extent of UI elements, clipped to window boundaries.

```python
@dataclass
class BoundingBox:
    left: int
    top: int
    right: int
    bottom: int
    width: int
    height: int

    @classmethod
    def from_bounding_rectangle(cls, bounding_rectangle: Any) -> "BoundingBox":
        return cls(...)
```

[src/windows_mcp/tree/views.py:185-202]()

### Center

Simple coordinate pair representing the clickable center point.

```python
@dataclass
class Center:
    x: int
    y: int
```

[src/windows_mcp/tree/views.py:204-206]()

**Sources:** [src/windows_mcp/tree/views.py:185-206]()

---

# Page: Configuration and Deployment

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

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This page documents the structure and content of `pyproject.toml`, which defines the Windows-MCP package configuration, metadata, dependencies, build system, and development tooling. This configuration file follows [PEP 518](https://peps.python.org/pep-0518/) and [PEP 621](https://peps.python.org/pep-0621/) standards for Python project metadata.

For information about runtime environment configuration, see [Environment Variables](#8.3). For detailed dependency management and version locking, see [Package Dependencies](#9.1). For server-specific configuration, see [Server Manifest](#8.2).

---

## Project Metadata

The `[project]` section defines core package metadata used by PyPI, installation tools, and package managers.

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"windows-mcp"` | PyPI package name, used in `pip install windows-mcp` |
| `version` | `"0.7.4"` | Semantic version following `MAJOR.MINOR.PATCH` |
| `description` | Brief description | Displayed on PyPI and in package search |
| `requires-python` | `">=3.13"` | Minimum Python version requirement |
| `readme` | `"README.md"` | Points to README for long description on PyPI |
| `license` | `{ file = "LICENSE.md" }` | MIT License reference |

**Sources:** [pyproject.toml:1-20]()

### Authors and Contact

The package defines a single primary author:

```toml
authors = [
    { name = "Jeomon George", email = "jeogeoalukka@gmail.com" }
]
```

**Sources:** [pyproject.toml:5-7]()

### Keywords and Classifiers

Keywords improve PyPI searchability:
- `"windows"` - Platform target
- `"mcp"` - Model Context Protocol
- `"ai"`, `"ai agent"` - AI integration focus
- `"desktop"` - Desktop automation scope

Classifiers define package characteristics:

```toml
classifiers = [
    "Development Status :: 4 - Beta",
    "License :: OSI Approved :: MIT License",
    "Operating System :: Microsoft :: Windows :: Windows 10",
    "Operating System :: Microsoft :: Windows :: Windows 11",
    "Programming Language :: Python :: 3.13",
    "Topic :: Desktop Environment",
    "Topic :: System :: Shells",
]
```

These classifiers indicate:
- **Beta status**: Active development, API may change
- **Windows 10/11 only**: Platform-specific implementation
- **Python 3.13**: Requires latest Python version (supporting modern features like improved typing and performance).

**Sources:** [pyproject.toml:10-20]()

### Project URLs

External resource links for package users:

```toml
[project.urls]
Homepage = "https://github.com/CursorTouch"
Repository = "https://github.com/CursorTouch/Windows-MCP"
Issues = "https://github.com/CursorTouch/Windows-MCP/issues"
```

**Sources:** [pyproject.toml:48-51]()

---

## Dependencies Configuration

### Runtime Dependencies

Windows-MCP requires a specific set of runtime dependencies for its Windows automation, MCP server, and telemetry functionality.

```mermaid
graph TB
    subgraph "Core Framework"
        fastmcp["fastmcp>=3.0<br/>(MCP server implementation)"]
        click["click>=8.2.1<br/>(CLI framework)"]
    end
    
    subgraph "Windows APIs"
        comtypes["comtypes>=1.4.15<br/>(COM/UIA interop)"]
        pywin32["pywin32>=311<br/>(Win32 APIs)"]
        dxcam["dxcam>=0.3.0<br/>(High-speed screen capture)"]
    end
    
    subgraph "UI Automation"
        pillow["pillow>=11.2.1<br/>(Image processing)"]
        markdownify["markdownify>=1.1.0<br/>(HTML to Markdown)"]
    end
    
    subgraph "System Utilities"
        psutil["psutil>=7.0.0<br/>(Process management)"]
        platformdirs["platformdirs>=4.3.8<br/>(Path utilities)"]
        uuid7["uuid7>=0.1.0<br/>(UUID generation)"]
    end
    
    subgraph "String Matching"
        thefuzz["thefuzz>=0.22.1<br/>(Fuzzy matching)"]
        fuzzywuzzy["fuzzywuzzy>=0.18.0<br/>(Fuzzy string)"]
        levenshtein["python-levenshtein>=0.27.1<br/>(Edit distance)"]
    end
    
    subgraph "Analytics & HTTP"
        posthog["posthog>=7.4.0<br/>(Telemetry)"]
        requests["requests>=2.32.3<br/>(HTTP client)"]
    end
    
    subgraph "Display & UI"
        pygments["pygments>=2.20.0<br/>(Syntax highlighting)"]
        tabulate["tabulate>=0.9.0<br/>(Table formatting)"]
    end
```

**Key Dependency Roles:**

| Dependency | Version | Role |
|------------|---------|------|
| `fastmcp` | `>=3.0` | MCP protocol server implementation, tool registration |
| `comtypes` | `>=1.4.15` | COM interop for Windows UI Automation APIs |
| `pywin32` | `>=311` | Win32 API bindings (user32, kernel32, etc.) |
| `dxcam` | `>=0.3.0` | Desktop Duplication API for high-performance screen capture |
| `pillow` | `>=11.2.1` | Screenshot capture and image processing |
| `posthog` | `>=7.4.0` | Analytics and telemetry tracking |
| `psutil` | `>=7.0.0` | Process and system information queries |

**Sources:** [pyproject.toml:21-39]()

### Optional Development Dependencies

Development dependencies are isolated in the `[project.optional-dependencies]` section:

```toml
[project.optional-dependencies]
dev = [
    "ruff>=0.9.0",
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
]
```

Install with: `uv pip install "windows-mcp[dev]"` or `pip install "windows-mcp[dev]"`

| Dependency | Purpose |
|------------|---------|
| `ruff>=0.9.0` | Fast Python linter and formatter |
| `pytest>=8.0.0` | Test framework |
| `pytest-asyncio>=0.24.0` | Async test support for FastMCP |

**Sources:** [pyproject.toml:41-46]()

---

## Build System Configuration

Windows-MCP uses `setuptools` as its build backend:

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]

[tool.uv.extra-build-dependencies]
pyperclip = ["setuptools"]
```

**Configuration Details:**

- **Build backend**: `setuptools.build_meta` - Modern setuptools PEP 517 backend.
- **Minimum setuptools**: Version 61+ required for `pyproject.toml` support.
- **Package location**: Source code located in `src/` directory (src-layout pattern).
- **Extra Build Deps**: `pyperclip` is listed as an extra build dependency via `uv` configuration to support clipboard-related setup requirements.

**Sources:** [pyproject.toml:56-61](), [pyproject.toml:78-80]()

---

## Entry Point Configuration

The `[project.scripts]` section defines the `windows-mcp` CLI command:

```toml
[project.scripts]
windows-mcp = "windows_mcp.__main__:main"
```

This creates a console script entry point that:
1. **Command name**: `windows-mcp` - Available in PATH after installation.
2. **Module path**: `windows_mcp.__main__` - Points to `src/windows_mcp/__main__.py`.
3. **Function**: `main` - The main() function in `__main__.py` that starts the MCP server.

**Entry Point Flow:**

```mermaid
graph LR
    subgraph "Installation"
        PyPI["PyPI Package<br/>windows-mcp 0.7.4"]
        Install["pip/uvx install"]
    end
    
    subgraph "Entry Point Creation"
        Scripts["[project.scripts]<br/>windows-mcp = ..."]
        Executable["windows-mcp.exe<br/>(Windows)"]
    end
    
    subgraph "Python Execution"
        MainModule["windows_mcp.__main__"]
        MainFunc["main() function"]
        FastMCP["FastMCP server startup"]
    end
    
    PyPI --> Install
    Install --> Scripts
    Scripts --> Executable
    
    Executable --> MainModule
    MainModule --> MainFunc
    MainFunc --> FastMCP
```

**Sources:** [pyproject.toml:53-54]()

---

## Development Tool Configuration

### Ruff Linter Configuration

Ruff is configured for code quality enforcement:

```toml
[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "F", "W"]
ignore = ["E501"]

[tool.ruff.lint.per-file-ignores]
"src/windows_mcp/uia/*.py" = ["F403", "F405"]
```

**Configuration Breakdown:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | `100` | Maximum characters per line |
| `target-version` | `"py313"` | Python 3.13 syntax support |
| `select` | `["E", "F", "W"]` | Enable error (E), pyflakes (F), and warning (W) rules |
| `ignore` | `["E501"]` | Disable line-too-long (handled by formatter) |
| `per-file-ignores` | UIA files | Allow `import *` in Windows API wrappers |

**UIA Module Exception:**
The `uia/*.py` files ignore `F403` (import *) and `F405` (undefined name from import *) because these modules wrap Windows API enums and constants that use wildcard imports for convenience.

**Sources:** [pyproject.toml:63-72]()

### Pytest Configuration

Test framework configuration:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```

- **`testpaths`**: Look for tests in `tests/` directory.
- **`asyncio_mode`**: Automatically detect and run async tests (required for FastMCP async tools).

**Sources:** [pyproject.toml:74-76]()

---

## Configuration Dependencies Diagram

The following diagram shows how `pyproject.toml` sections relate to the runtime system:

```mermaid
graph TB
    subgraph "pyproject.toml Sections"
        ProjectMeta["[project]<br/>name, version, authors"]
        Dependencies["dependencies = [...]<br/>18 runtime packages"]
        OptionalDeps["[project.optional-dependencies]<br/>dev = [ruff, pytest]"]
        Scripts["[project.scripts]<br/>windows-mcp = ..."]
        BuildSystem["[build-system]<br/>setuptools backend"]
        ToolRuff["[tool.ruff]<br/>lint config"]
        ToolPytest["[tool.pytest.ini_options]<br/>test config"]
    end
    
    subgraph "Installation Artifacts"
        PyPIPkg["PyPI Package<br/>windows-mcp-0.7.4"]
        CLICommand["windows-mcp command<br/>(console script)"]
        SitePackages["site-packages/<br/>windows_mcp/"]
    end
    
    subgraph "Runtime System"
        MainPy["__main__.py<br/>main() function"]
        FastMCPServer["FastMCP Server<br/>(from fastmcp>=3.0)"]
        DesktopService["Desktop Service<br/>(uses comtypes, pywin32, dxcam)"]
        Analytics["Analytics Service<br/>(uses posthog)"]
    end
    
    subgraph "Development Workflow"
        DevInstall["uv pip install -e .[dev]"]
        RuffLint["ruff check/format"]
        PytestRun["pytest tests/"]
    end
    
    ProjectMeta --> PyPIPkg
    Dependencies --> PyPIPkg
    BuildSystem --> PyPIPkg
    Scripts --> CLICommand
    
    PyPIPkg --> SitePackages
    CLICommand --> MainPy
    SitePackages --> MainPy
    
    MainPy --> FastMCPServer
    MainPy --> DesktopService
    MainPy --> Analytics
    
    Dependencies -.provides.-> FastMCPServer
    Dependencies -.provides.-> DesktopService
    Dependencies -.provides.-> Analytics
    
    OptionalDeps --> DevInstall
    DevInstall --> RuffLint
    DevInstall --> PytestRun
    ToolRuff -.configures.-> RuffLint
    ToolPytest -.configures.-> PytestRun
```

**Sources:** [pyproject.toml:1-80]()

---

## Version Management Strategy

The package follows semantic versioning with the current version `0.7.4`:

- **Major version 0**: Indicates pre-1.0 beta status.
- **Minor version 7**: Feature iteration number.
- **Patch version 4**: Bug fix increment.

Version updates require manual editing of [pyproject.toml:3]().

**Sources:** [pyproject.toml:3]()

---

## Summary

The `pyproject.toml` file serves as the central configuration for:

1. **Package Identity**: Name, version, authors, and metadata for PyPI distribution.
2. **Dependency Declaration**: 18 runtime dependencies (including `dxcam` for performance) and 3 dev dependencies.
3. **Entry Point**: `windows-mcp` CLI command that invokes `windows_mcp.__main__:main`.
4. **Build System**: Setuptools-based build with src-layout and `uv` specific build-time extras.
5. **Development Tools**: Ruff linting and pytest configuration.

**Sources:** [pyproject.toml:1-80]()

---

# Page: Server Manifest

# Server Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifest.json](manifest.json)

</details>



The server manifest (`manifest.json`) is a configuration file that defines Windows-MCP's metadata, server execution parameters, user-configurable settings, and tool catalog for MCP clients. This document details the manifest structure, configuration schema, and how it integrates with the MCP ecosystem.

For information about the FastMCP server implementation that reads these configurations at runtime, see [MCP Server Core](#5.1). For details about environment variable usage, see [Environment Variables](#8.3).

## Overview and Purpose

The `manifest.json` file serves three primary functions:

1. **Server Discovery**: Provides metadata that MCP clients use to display and identify the Windows-MCP server in their configuration interfaces.
2. **Execution Configuration**: Defines how to launch the server process, including the command, arguments, and environment variables.
3. **User Settings Schema**: Declares configurable parameters (e.g., debug mode, telemetry) that users can set through their MCP client's UI.

The manifest follows the MCP manifest specification version 0.4 and is located at the repository root: [manifest.json:1-156]().

**Sources**: [manifest.json:1-156]()

## Manifest Structure Overview

```mermaid
graph TB
    subgraph Manifest["manifest.json"]
        Meta["Metadata Section<br/>manifest_version, name, version<br/>description, author, homepage"]
        Server["Server Configuration<br/>type: 'uv', entry_point<br/>mcp_config"]
        UserConfig["User Config Schema<br/>anonymized_telemetry, debug<br/>profile_snapshot, screenshot_backend"]
        Tools["Tool Definitions<br/>17 informational tool declarations"]
        Compat["Compatibility<br/>platforms: win32<br/>python: >=3.13"]
    end
    
    subgraph MCPClient["MCP Client (Claude, etc.)"]
        UI["Configuration UI"]
        ConfigFile["Client Config File<br/>claude_desktop_config.json"]
    end
    
    subgraph Runtime["Runtime Execution"]
        EnvVars["Environment Variables<br/>WINDOWS_MCP_DEBUG<br/>ANONYMIZED_TELEMETRY"]
        Main["__main__.py<br/>Config dataclass"]
    end
    
    Meta -.displays.-> UI
    UserConfig -.generates.-> UI
    Tools -.displays.-> UI
    
    Server --> ConfigFile
    UserConfig --> ConfigFile
    
    ConfigFile --> EnvVars
    EnvVars --> Main
    
    Main -.reads DEBUG.-> Main
    Main -.reads TELEMETRY.-> Main
```

**Sources**: [manifest.json:1-156](), [src/windows_mcp/__main__.py:29-34]()

## Metadata Section

The metadata section provides human-readable information about the Windows-MCP server, displayed in MCP client interfaces.

### Core Metadata Fields

| Field | Value | Purpose |
|-------|-------|---------|
| `manifest_version` | `"0.4"` | MCP manifest specification version |
| `name` | `"Windows-MCP"` | Server display name |
| `version` | `"0.7.4"` | Server version following semantic versioning |
| `description` | Short description | One-line summary for client listings |
| `long_description` | Extended markdown | Detailed feature list and requirements |

**Sources**: [manifest.json:2-6]()

### Author and Documentation Fields

| Field | Value | Purpose |
|-------|-------|---------|
| `author.name` | `"CursorTouch"` | Organization/developer name |
| `author.url` | `"https://cursortouch.com/"` | Author website |
| `homepage` | `"https://cursortouch.com/"` | Project homepage |
| `documentation` | GitHub URL | Documentation link |
| `icon` | `"assets/logo.png"` | Server icon path |
| `screenshots` | Array of paths | Screenshot image paths |

**Sources**: [manifest.json:7-18]()

## Server Configuration

The `server` section defines how MCP clients should execute the Windows-MCP server process using the `uv` package manager.

```mermaid
graph LR
    subgraph ServerConfig["server configuration"]
        Type["type: 'uv'"]
        Entry["entry_point:<br/>'src/windows_mcp/__main__.py'"]
        MCPConfig["mcp_config"]
    end
    
    subgraph MCPConfigDetails["mcp_config details"]
        Command["command: 'uv'"]
        Args["args:<br/>['--directory', '${__dirname}',<br/>'run', 'windows-mcp']"]
        Env["env:<br/>WINDOWS_MCP_DEBUG<br/>ANONYMIZED_TELEMETRY<br/>WINDOWS_MCP_SCREENSHOT_BACKEND"]
    end
    
    ServerConfig --> MCPConfigDetails
    
    subgraph Execution["Client Execution"]
        Process["uv --directory /path/to/repo<br/>run windows-mcp"]
    end
    
    Command --> Process
    Args --> Process
    Env --> Process
```

**Sources**: [manifest.json:19-37]()

### Server Type and Entry Point

- **`type`**: Set to `"uv"`, indicating the server should be managed and run via the `uv` tool [manifest.json:20]().
- **`entry_point`**: Path to the main module: `"src/windows_mcp/__main__.py"` [manifest.json:21]().

The entry point corresponds to the file that defines the FastMCP server instance and CLI command: [src/windows_mcp/__main__.py:761-818]().

### MCP Config Command Structure

The `mcp_config` section specifies the exact command MCP clients execute:

| Field | Value | Description |
|-------|-------|-------------|
| `command` | `"uv"` | UV package manager executable |
| `args[0]` | `"--directory"` | Set working directory |
| `args[1]` | `"${__dirname}"` | Template variable: manifest directory |
| `args[2]` | `"run"` | UV run subcommand |
| `args[3]` | `"windows-mcp"` | Package entry point name |

**Sources**: [manifest.json:23-29]()

### Environment Variable Templating

The `env` object maps environment variable names to template expressions that reference `user_config` fields:

```json
"env": {
  "UV_NO_SYNC": "1",
  "ANONYMIZED_TELEMETRY": "${user_config.anonymized_telemetry}",
  "WINDOWS_MCP_PROFILE_SNAPSHOT": "${user_config.profile_snapshot}",
  "WINDOWS_MCP_SCREENSHOT_BACKEND": "${user_config.screenshot_backend}",
  "WINDOWS_MCP_DEBUG": "${user_config.debug}"
}
```

MCP clients substitute `${user_config.field_name}` with user-provided values from their configuration UI.

**Sources**: [manifest.json:30-36]()

## User Configuration Schema

The `user_config` section defines a JSON schema for user-configurable settings. Each field declaration generates a configuration input in the MCP client's UI.

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `anonymized_telemetry` | boolean | `true` | Controls collection of basic usage data [manifest.json:40-46](). |
| `profile_snapshot` | boolean | `false` | Enables detailed performance logging for snapshots [manifest.json:47-53](). |
| `screenshot_backend` | string | `"auto"` | Selects engine for screenshots (`auto`, `dxgi`, `mss`, `pillow`) [manifest.json:54-60](). |
| `debug` | boolean | `false` | Enables verbose logging for troubleshooting [manifest.json:61-67](). |

**Sources**: [manifest.json:39-68]()

## Tool Definitions

The `tools` array provides a catalog of available tools. These definitions are informational for the client UI. The actual logic and schema are defined in [src/windows_mcp/__main__.py:74-746]() via `@mcp.tool` decorators.

### Tool Catalog (Partial List)

| Tool Name | Manifest Description |
|-----------|----------------------|
| `App` | Manages applications (launch, resize, switch) [manifest.json:71-73](). |
| `PowerShell` | System tool for executing PowerShell commands [manifest.json:75-77](). |
| `FileSystem` | Manages file operations (read, write, copy, delete, etc.) [manifest.json:79-81](). |
| `Screenshot` | Fast screenshot-first desktop snapshot [manifest.json:83-85](). |
| `Snapshot` | Complete desktop state including UI tree and interactive elements [manifest.json:87-89](). |
| `Click` | Performs mouse clicks at coordinates or labels [manifest.json:91-93](). |
| `Type` | Types text at coordinates or labels [manifest.json:95-97](). |

**Sources**: [manifest.json:69-135](), [src/windows_mcp/__main__.py:74-746]()

## Compatibility and Platform Requirements

The manifest explicitly restricts the server to Windows environments and modern Python runtimes.

```json
"compatibility": {
  "platforms": ["win32"],
  "runtimes": {
    "python": ">=3.13"
  }
}
```

- **`platforms`**: Value `["win32"]` indicates Windows-only compatibility [manifest.json:138]().
- **`python`**: Value `">=3.13"` requires Python 3.13 or higher [manifest.json:140]().

**Sources**: [manifest.json:136-143]()

## Integration with Runtime

When the server starts via the command defined in the manifest, the `__main__.py` file initializes a `Config` dataclass by reading the environment variables populated by the MCP client.

```mermaid
graph TB
    subgraph Client["MCP Client"]
        M["manifest.json"]
        UI["User Input"]
    end
    
    subgraph OS["Operating System"]
        EV["Environment Variables<br/>WINDOWS_MCP_DEBUG<br/>ANONYMIZED_TELEMETRY"]
    end
    
    subgraph Code["src/windows_mcp/__main__.py"]
        DC["Config Dataclass"]
        Init["Main Entry Point"]
    end
    
    M --> UI
    UI --> EV
    EV --> Init
    Init --> DC
```

**Sources**: [manifest.json:30-36](), [src/windows_mcp/__main__.py:29-34](), [src/windows_mcp/__main__.py:784-788]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)
- [src/windows_mcp/config.py](src/windows_mcp/config.py)

</details>



## Purpose and Scope

This page documents all environment variables recognized by Windows-MCP and how they control server behavior. Environment variables are the primary mechanism for configuring the MCP server's operational mode (local vs remote), performance profiling, screenshot engines, and telemetry preferences.

For information about the broader configuration system including `pyproject.toml` and dependency management, see [Package Configuration](#8.1). For details on how the server manifest exposes these variables to MCP clients, see [Server Manifest](#8.2).

---

## Overview of Environment Variables

Windows-MCP supports several environment variables, all of which are optional with sensible defaults for local operation. The variables control operational mode, remote authentication, telemetry, and low-level performance tuning for the Windows UI automation layer.

**Sources:** [src/windows_mcp/__main__.py:27-27](), [src/windows_mcp/__main__.py:54-54](), [src/windows_mcp/__main__.py:785-787](), [manifest.json:30-35]()

---

## Environment Variable Reference

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `MODE` | String | `"local"` | Determines whether the server runs in local mode or remote mode (proxy to windowsmcp.io). |
| `SANDBOX_ID` | String | `""` | Identifies the cloud Windows sandbox instance (Required for `MODE="remote"`). |
| `API_KEY` | String | `""` | Authentication key for windowsmcp.io (Required for `MODE="remote"`). |
| `ANONYMIZED_TELEMETRY` | Boolean | `"true"` | Controls PostHog analytics. Set to `"false"` to disable. |
| `WINDOWS_MCP_SCREENSHOT_BACKEND` | String | `"auto"` | Engine for captures: `auto`, `dxgi`, `mss`, or `pillow`. |
| `WINDOWS_MCP_SCREENSHOT_SCALE` | Float | `1.0` | Global scaling factor for screenshots (e.g., `0.5` for 50% size). |
| `WINDOWS_MCP_PROFILE_SNAPSHOT` | Boolean | `"false"` | Enables detailed performance logging for snapshots in the console. |
| `WINDOWS_MCP_DEBUG` | Boolean | `"false"` | Enables verbose logging for troubleshooting. |

**Sources:** [README.md:344-370](), [manifest.json:30-68](), [src/windows_mcp/config.py:4-6](), [src/windows_mcp/__main__.py:29-33]()

---

## Environment Variable Processing Flow

```mermaid
flowchart TD
    Start["MCP Client Launch"] --> LoadEnv["load_dotenv()<br/>(src/windows_mcp/__main__.py:27)"]
    
    subgraph Initialization["Global Configuration Initialization"]
        LoadEnv --> CheckTelem["os.getenv('ANONYMIZED_TELEMETRY')<br/>(line 54)"]
        LoadEnv --> CheckDebug["is_debug()<br/>(config.py:4)"]
        LoadEnv --> CheckProfile["os.getenv('WINDOWS_MCP_PROFILE_SNAPSHOT')"]
    end

    subgraph ServiceSetup["Service Lifecycle Setup"]
        CheckTelem --> InitAnalytics{"Analytics Enabled?"}
        InitAnalytics -->|Yes| EnableAnalytics["analytics = PostHogAnalytics()"]
        InitAnalytics -->|No| SkipAnalytics["analytics = None"]
    end
    
    subgraph ExecutionMode["Execution Mode Branching"]
        MainEntry["main() entry point<br/>(line 783)"] --> ReadMode["os.getenv('MODE', 'local')"]
        ReadMode --> ModeSwitch{"config.mode"}
        
        ModeSwitch -->|"local"| LocalMode["Local Mode Branch<br/>(lines 790-797)"]
        ModeSwitch -->|"remote"| RemoteMode["Remote Mode Branch<br/>(lines 798-813)"]
    end
    
    LocalMode --> RunServer["mcp.run()"]
    RemoteMode --> AuthClient["AuthClient.authenticate()"]
    AuthClient --> ProxyRun["proxy_mcp.run()"]

    style Initialization fill:#f9f9f9
    style ExecutionMode fill:#f9f9f9
```

**Environment Variable Resolution and Configuration Flow**

The diagram illustrates how variables are loaded via `load_dotenv()` and branched within the `main()` function to determine server behavior.

**Sources:** [src/windows_mcp/__main__.py:27-27](), [src/windows_mcp/__main__.py:54-70](), [src/windows_mcp/__main__.py:783-815](), [src/windows_mcp/config.py:4-12]()

---

## Detailed Variable Documentation

### MODE, SANDBOX_ID, and API_KEY
These variables manage the operational environment. When `MODE` is set to `remote`, the server validates the presence of `SANDBOX_ID` and `API_KEY` [src/windows_mcp/__main__.py:799-802](). It then initializes an `AuthClient` to retrieve proxy headers and a `StreamableHttpTransport` to communicate with the windowsmcp.io cloud [src/windows_mcp/__main__.py:803-806]().

### WINDOWS_MCP_DEBUG
This variable is managed via helper functions in `config.py`. It returns `True` if the value is `1`, `true`, `yes`, or `on` [src/windows_mcp/config.py:4-6](). This enables verbose logging throughout the UI automation and service layers.

### WINDOWS_MCP_SCREENSHOT_BACKEND
Controls the `Desktop` service's screenshot acquisition logic. 
- `auto`: Default. Attempts `DXGI` (fastest), then `MSS`, then `Pillow` [manifest.json:54-60]().
- `pillow`: Forces the use of the `Pillow` library, which is slower but more compatible with certain virtualized environments [manifest.json:57-57]().

### WINDOWS_MCP_PROFILE_SNAPSHOT
When enabled (`"true"`), the server logs detailed execution times for UI tree extraction and screenshot capture [manifest.json:47-53](). This is critical for identifying bottlenecks in the `TreeService` or `DesktopService`.

---

## Configuration Architecture

```mermaid
flowchart LR
    subgraph "External Input"
        EnvVar["OS Environment Variables"]
        DotEnv[".env File"]
        Manifest["manifest.json<br/>(user_config)"]
    end
    
    subgraph "Code Entity Space"
        ConfigPy["config.py<br/>is_debug()"]
        MainPy["__main__.py<br/>Config Dataclass"]
        ServerCore["FastMCP Server Instance"]
    end
    
    DotEnv -->|load_dotenv| EnvVar
    Manifest -.->|Defines Schema| EnvVar
    EnvVar -->|os.getenv| MainPy
    EnvVar -->|os.getenv| ConfigPy
    MainPy -->|Determines| ServerCore
```

**Configuration Architecture Diagram**

This diagram bridges the natural language concepts of "Environment Variables" to the code entities like the `Config` dataclass in `__main__.py` and the `is_debug` function in `config.py`.

**Sources:** [src/windows_mcp/config.py:4-12](), [src/windows_mcp/__main__.py:784-788](), [manifest.json:30-37]()

---

## Configuration Examples

### Performance Tuning for Local Mode
To debug latency issues on a local machine while disabling telemetry:
```json
{
  "env": {
    "ANONYMIZED_TELEMETRY": "false",
    "WINDOWS_MCP_PROFILE_SNAPSHOT": "true",
    "WINDOWS_MCP_SCREENSHOT_BACKEND": "dxgi",
    "WINDOWS_MCP_DEBUG": "true"
  }
}
```

### Remote Mode with Specific Scaling
To use a remote sandbox with downscaled screenshots for lower bandwidth usage:
```json
{
  "env": {
    "MODE": "remote",
    "SANDBOX_ID": "sb_999",
    "API_KEY": "sk_prod_...",
    "WINDOWS_MCP_SCREENSHOT_SCALE": "0.5"
  }
}
```

**Sources:** [manifest.json:30-37](), [README.md:353-370]()

---

## Security Considerations

### Credential Handling
The `API_KEY` and `SANDBOX_ID` are sensitive. Windows-MCP uses `load_dotenv()` [src/windows_mcp/__main__.py:27-27]() to support local `.env` files, but in production environments (like Claude Desktop), these should be configured within the client's protected configuration file [README.md:95-107]().

### Telemetry
By default, `ANONYMIZED_TELEMETRY` is `true` [manifest.json:45-45](). It collects basic usage data via PostHog to improve tool reliability. It does **not** collect personal data, tool arguments, or screenshot contents [manifest.json:43-43]().

**Sources:** [src/windows_mcp/__main__.py:54-55](), [manifest.json:40-46]()

---

# Page: Transport Options

# Transport Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)

</details>



This page documents the three transport layer options available for the Windows-MCP server, their implementation details, and the ASGI middleware configuration required for HTTP-based communication.

## Overview

Windows-MCP supports three transport protocols. While `stdio` is the standard for local desktop integration (e.g., Claude Desktop), the server also provides HTTP-based transports (`sse` and `streamable-http`) to support networked or remote automation scenarios.

| Transport | CLI Value | Use Case | Implementation |
|-----------|-----------|----------|----------------|
| **Standard I/O** | `stdio` | Local MCP clients (Claude, etc.) | Standard input/output pipes |
| **Server-Sent Events** | `sse` | Web-based clients, one-way streaming | HTTP with SSE headers |
| **Streamable HTTP** | `streamable-http` | High-performance bidirectional HTTP | HTTP streaming |

**Sources:** [src/windows_mcp/__main__.py:130-136](), [src/windows_mcp/__main__.py:156-164]()

## Transport Architecture

The transport selection is handled in the `main` entry point via `click` options and executed by the `_run_server` function.

```mermaid
graph TD
    subgraph "CLI Entry [__main__.py]"
        CLI["main()"]
        Args["--transport<br/>--host<br/>--port"]
    end

    subgraph "Server Factory"
        Build["_build_mcp()"]
        FastMCP["FastMCP Instance"]
    end

    subgraph "Transport Dispatcher [_run_server]"
        RunServer["_run_server()"]
        StdioPath["mcp.run(transport='stdio')"]
        HttpPath["mcp.run(transport='sse'|'streamable-http')"]
    end

    CLI --> Args
    Args --> Build
    Build --> FastMCP
    Args --> RunServer
    RunServer --> StdioPath
    RunServer --> HttpPath
    
    HttpPath --> Middleware["_http_middleware()"]
    Middleware --> CORS["CORSMiddleware"]
    Middleware --> Options["OptionsMiddleware"]
```

**Sources:** [src/windows_mcp/__main__.py:139-154](), [src/windows_mcp/__main__.py:186-204]()

## HTTP Transport Configuration

When using `sse` or `streamable-http`, the server injects specific ASGI middleware to handle cross-origin requests and preflight checks.

### CORS and Options Handling
The `_http_middleware` function [src/windows_mcp/__main__.py:37-42]() provides a stack of Starlette middleware:
1.  **OptionsMiddleware**: Intercepts `OPTIONS` requests to return a `200 OK` immediately [src/windows_mcp/__main__.py:45-72]().
2.  **CORSMiddleware**: Configured to allow all origins (`*`), methods, and headers to ensure compatibility with browser-based MCP clients [src/windows_mcp/__main__.py:41]().

### OptionsMiddleware Implementation
The `OptionsMiddleware` class manually constructs the HTTP response for preflight requests:

```python
# [src/windows_mcp/__main__.py:52-70]
if scope["type"] == "http" and scope["method"] == "OPTIONS":
    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": [
            [b"content-length", b"0"],
            [b"access-control-allow-origin", b"*"],
            [b"access-control-allow-methods", b"*"],
            [b"access-control-allow-headers", b"*"],
        ],
    })
```

**Sources:** [src/windows_mcp/__main__.py:37-72]()

## Transport Implementation Details

### stdio Transport
The `stdio` transport is the default mode. When active, the server sets the `NO_COLOR` environment variable to `1` to prevent `rich` or other libraries from injecting ANSI escape codes into the pipe, which would corrupt the MCP JSON-RPC messages [src/windows_mcp/__main__.py:188-190]().

### Network Transports (`sse`, `streamable-http`)
These transports require a `host` and `port` (defaulting to `localhost:8000`). They are executed through `mcp.run` with the injected middleware stack [src/windows_mcp/__main__.py:144-151]().

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as Windows-MCP
    participant Middleware as OptionsMiddleware
    participant FastMCP as FastMCP Engine

    Note over Client, FastMCP: HTTP Transport (SSE/Streamable)
    Client->>Middleware: HTTP OPTIONS (Preflight)
    Middleware-->>Client: 200 OK (CORS Headers)
    Client->>FastMCP: MCP JSON-RPC Request
    FastMCP->>Server: Execute Tool/Resource
    Server-->>FastMCP: Result
    FastMCP-->>Client: HTTP Stream Response
```

**Sources:** [src/windows_mcp/__main__.py:139-154](), [src/windows_mcp/__main__.py:165-178]()

## Summary of Use Cases

| Transport | Selection Command | Best For |
|-----------|-------------------|----------|
| **stdio** | `--transport stdio` | Standard Claude Desktop integration. Minimal overhead. |
| **sse** | `--transport sse` | Debugging via browser or tools that support Server-Sent Events. |
| **streamable-http** | `--transport streamable-http` | Networked environments where a persistent HTTP connection is preferred over raw pipes. |

**Sources:** [src/windows_mcp/__main__.py:156-164](), [README.md:91-107]()

---

# Page: Local Mode Operation

# Local Mode Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page details the local mode operation of Windows-MCP, including platform requirements, configuration, transport options, and execution flow. Local mode is the default operating mode where Windows-MCP runs directly on the Windows machine and exposes its tools to connected MCP clients without requiring external proxy services.

For information about remote mode operation and cloud-hosted Windows automation, see [Remote Mode Operation](#8.6). For environment variable configuration, see [Environment Variables](#8.3). For transport protocol details, see [Transport Options](#8.4).

## Purpose and Scope

Local mode enables Windows-MCP to run as a native MCP server on Windows machines, providing direct access to Windows UI automation capabilities. This is the standard deployment mode for personal use, development, and scenarios where the MCP client runs on the same machine or local network as the Windows system being automated.

**Sources:** [README.md:24-26](), [src/windows_mcp/__main__.py:790-797]()

## Platform Requirements

Local mode requires a Windows operating system with specific minimum versions and runtime dependencies.

### Supported Operating Systems

| Operating System | Status | Notes |
|-----------------|--------|-------|
| Windows 7 | ✓ Supported | Minimum supported version |
| Windows 8 / 8.1 | ✓ Supported | Full feature support |
| Windows 10 | ✓ Supported | Recommended |
| Windows 11 | ✓ Supported | Recommended |

### Runtime Dependencies

| Dependency | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.13+ | Runtime environment |
| UV Package Manager | Latest | Package management and execution |
| English Language | Preferred | Required for `App-Tool` functionality |

The English language requirement is specific to the `App-Tool` which relies on Windows Start Menu navigation. If using a non-English Windows installation, consider disabling the `App-Tool` to avoid compatibility issues.

**Sources:** [README.md:34-40](), [README.md:76-78](), [pyproject.toml:11-20]()

## Configuration

Local mode is activated by default when no `MODE` environment variable is specified. Configuration can be provided through environment variables or MCP client configuration files.

### Environment Variables

```mermaid
graph LR
    ENV["Environment Variables"]
    MODE["MODE<br/>(optional)"]
    TELEMETRY["ANONYMIZED_TELEMETRY<br/>(optional)"]
    
    ENV --> MODE
    ENV --> TELEMETRY
    
    MODE -->|"'local' or unset"| LocalMode["Local Mode Activated"]
    MODE -->|"'remote'"| RemoteMode["Remote Mode<br/>(see #8.6)"]
    
    TELEMETRY -->|"'true' (default)"| Analytics["PostHogAnalytics enabled"]
    TELEMETRY -->|"'false'"| NoAnalytics["Telemetry disabled"]
```

**Default Local Mode Configuration**

When `MODE` is unset or explicitly set to `"local"`, Windows-MCP operates in local mode:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": ["windows-mcp"]
    }
  }
}
```

No additional environment variables are required. The server connects directly to the Windows UI automation APIs and exposes tools via the configured transport.

**Optional Telemetry Control**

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

**Sources:** [README.md:91-107](), [src/windows_mcp/__main__.py:784-790](), [src/windows_mcp/__main__.py:48-55]()

## Transport Options

Local mode supports three transport mechanisms for communication between MCP clients and the server.

### Transport Type Selection

```mermaid
graph TB
    CLI["Click Command<br/>main()"]
    TransportParam["--transport parameter"]
    
    STDIO["stdio<br/>(default)"]
    SSE["sse"]
    HTTP["streamable-http"]
    
    CLI --> TransportParam
    TransportParam --> STDIO
    TransportParam --> SSE
    TransportParam --> HTTP
    
    STDIO --> StdioUse["Direct process communication<br/>Default for MCP clients"]
    SSE --> NetworkUse["Network accessible<br/>Server-Sent Events<br/>--host --port required"]
    HTTP --> ProdUse["Network accessible<br/>HTTP streaming<br/>Production recommended<br/>--host --port required"]
```

### stdio Transport (Default)

The default transport for local mode. Used by MCP clients that launch Windows-MCP as a subprocess and communicate via standard input/output streams.

**Usage:**
```shell
uvx windows-mcp
# or explicitly:
uvx windows-mcp --transport stdio
```

**Client Configuration:**
```json
{
  "command": "uvx",
  "args": ["windows-mcp"]
}
```

This transport is used by Claude Desktop, Perplexity Desktop, Gemini CLI, and other MCP clients that manage server lifecycle.

### sse Transport

Server-Sent Events transport for network-accessible deployments. Requires explicit host and port configuration.

**Usage:**
```shell
uvx windows-mcp --transport sse --host localhost --port 8000
```

### streamable-http Transport

HTTP-based streaming transport recommended for production network deployments.

**Usage:**
```shell
uvx windows-mcp --transport streamable-http --host localhost --port 8000
```

**Sources:** [src/windows_mcp/__main__.py:761-781](), [src/windows_mcp/__main__.py:791-797]()

## Architecture and Code Flow

### Mode Detection and Initialization

The mode selection logic is implemented in the `main()` function, which reads the `MODE` environment variable and configures the server accordingly.

```mermaid
graph TD
    Start["main() entry point<br/>__main__.py:783"]
    ConfigInit["Config initialization<br/>__main__.py:784-788"]
    
    ReadMode["os.getenv('MODE', 'local')"]
    
    ConfigInit --> ReadMode
    
    ReadMode -->|"'local'"| LocalBranch["Local mode branch<br/>__main__.py:790"]
    ReadMode -->|"'remote'"| RemoteBranch["Remote mode branch<br/>__main__.py:798"]
    
    LocalBranch --> TransportCheck["Transport match<br/>__main__.py:791"]
    
    TransportCheck -->|"stdio"| StdioRun["mcp.run(transport='stdio')<br/>__main__.py:793"]
    TransportCheck -->|"sse or streamable-http"| NetworkRun["mcp.run(transport, host, port)<br/>__main__.py:795"]
```

**Configuration Data Structure:**

The `Config` dataclass stores runtime configuration:

```python
@dataclass
class Config:
    mode: str
    sandbox_id: str = field(default='')
    api_key: str = field(default='')
```

**Sources:** [src/windows_mcp/__main__.py:29-33](), [src/windows_mcp/__main__.py:783-816]()

### Service Initialization Sequence

When Windows-MCP starts in local mode, the `lifespan` context manager initializes core services before the server accepts connections.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Main as main()
    participant Lifespan as lifespan()
    participant Desktop as Desktop service
    participant WatchDog as WatchDog service
    participant Analytics as PostHogAnalytics
    
    Client->>Main: Launch server process
    Main->>Lifespan: Initialize FastMCP
    
    rect rgb(240, 240, 240)
        Note over Lifespan,Analytics: Initialization Phase
        Lifespan->>Analytics: Check ANONYMIZED_TELEMETRY env
        Analytics-->>Lifespan: PostHogAnalytics() or None
        
        Lifespan->>Desktop: Desktop()
        Desktop-->>Lifespan: Desktop instance
        
        Lifespan->>WatchDog: WatchDog()
        WatchDog-->>Lifespan: WatchDog instance
        
        Lifespan->>Desktop: get_screen_size()
        Desktop-->>Lifespan: screen_size
        
        Lifespan->>WatchDog: set_focus_callback(desktop.tree.on_focus_change)
        Lifespan->>WatchDog: start()
        
        Lifespan->>Lifespan: await asyncio.sleep(1)
    end
    
    Lifespan-->>Main: Server ready
    Main-->>Client: Connection established
    
    Client->>Main: Tool invocation
    Main->>Desktop: Execute tool
    Desktop-->>Main: Result
    Main-->>Client: Response
    
    rect rgb(240, 240, 240)
        Note over Client,Analytics: Shutdown Phase
        Client->>Main: Disconnect
        Main->>Lifespan: Cleanup
        Lifespan->>WatchDog: stop()
        Lifespan->>Analytics: close()
    end
```

**Key Components:**

| Component | Type | Initialization | Purpose |
|-----------|------|----------------|---------|
| `analytics` | `PostHogAnalytics \| None` | Conditional on `ANONYMIZED_TELEMETRY` | Usage telemetry collection |
| `desktop` | `Desktop` | Always | Primary service orchestrator |
| `watchdog` | `WatchDog` | Always | Background UI event monitoring |

**Sources:** [src/windows_mcp/__main__.py:48-70](), [src/windows_mcp/__main__.py:37-40]()

### Local Mode Execution Flow

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["Click CLI<br/>main()"]
    end
    
    subgraph "Configuration Layer"
        EnvRead["Environment Variable Reading<br/>os.getenv('MODE', 'local')"]
        ConfigObj["Config dataclass<br/>mode='local'"]
    end
    
    subgraph "Mode Branching"
        ModeMatch["match config.mode<br/>case 'local':"]
    end
    
    subgraph "Transport Selection"
        TransportMatch["match transport<br/>case 'stdio' | 'sse' | 'streamable-http'"]
        StdioExec["mcp.run(transport='stdio')"]
        NetworkExec["mcp.run(transport, host, port)"]
    end
    
    subgraph "FastMCP Server"
        MCPInstance["FastMCP instance<br/>mcp = FastMCP(name='windows-mcp')"]
        Lifespan["lifespan context manager"]
        Tools["MCP Tools Registration"]
    end
    
    CLI --> EnvRead
    EnvRead --> ConfigObj
    ConfigObj --> ModeMatch
    ModeMatch --> TransportMatch
    
    TransportMatch -->|stdio| StdioExec
    TransportMatch -->|sse/http| NetworkExec
    
    StdioExec --> MCPInstance
    NetworkExec --> MCPInstance
    
    MCPInstance --> Lifespan
    
    Lifespan --> DesktopSvc["Desktop service"]
    Lifespan --> WatchDogSvc["WatchDog service"]
```

**Sources:** [src/windows_mcp/__main__.py:783-797](), [src/windows_mcp/__main__.py:72](), [src/windows_mcp/__main__.py:48-70]()

## Installation Methods for Local Mode

### PyPI Installation (Recommended)

The simplest method uses `uvx` to run Windows-MCP directly from PyPI:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": ["windows-mcp"]
    }
  }
}
```

### Source Installation

For development or customization, Windows-MCP can be run from a cloned repository:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\path\\to\\Windows-MCP",
        "run",
        "windows-mcp"
      ]
    }
  }
}
```

**Sources:** [README.md:91-133]()

## Platform-Specific Considerations

### Windows Store (MSIX) Installations

MCP clients installed from the Microsoft Store (such as Claude Desktop MSIX) virtualize `%APPDATA%`.

**Configuration File Location:**
```
%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json
```

**PATH Inheritance:**
MSIX apps do not inherit the system `PATH`. Use absolute paths to `uv.exe` or `uvx.exe`.

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "C:\\Users\\<user>\\.local\\bin\\uvx.exe",
      "args": ["windows-mcp"]
    }
  }
}
```

**Sources:** [README.md:141-175]()

## Validation and Troubleshooting

### First-Run Initialization
On first execution, Windows-MCP may take 1-2 minutes to install dependencies defined in `pyproject.toml`. The server may timeout during this initial setup.

### Common Issues
| Issue | Cause | Solution |
|-------|-------|----------|
| Server timeout on first run | Dependency installation | Restart MCP client after installation completes |
| `spawn ENOENT` error | Missing PATH in MSIX apps | Use absolute path to `uv.exe` |
| App-Tool failures | Non-English Windows | Disable App-Tool or set Windows language to English |

**Sources:** [README.md:72-78](), [README.md:141-149]()

---

# Page: Remote Mode Operation

# Remote Mode Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This document describes the remote mode operation of Windows-MCP, which enables cloud-hosted Windows automation by proxying connections through the windowsmcp.io service. This mode allows MCP clients to control remote Windows VMs without requiring a local Windows machine.

For information about running Windows-MCP directly on your local machine, see [Local Mode Operation](#8.5). For general configuration options and environment variables, see [Environment Variables](#8.3). For transport configuration details, see [Transport Options](#8.4).

## Overview

Remote mode transforms Windows-MCP into a proxy client that connects to a cloud-hosted Windows VM through the windowsmcp.io service. Instead of executing tools locally, the server forwards all tool invocations to a remote Windows instance, enabling Windows automation from non-Windows platforms or when a dedicated Windows VM is preferred.

**Use Cases:**
- Running Windows automation from macOS or Linux clients.
- Isolating automation workloads in dedicated cloud VMs.
- Scaling automation across multiple Windows instances.
- Testing in controlled Windows environments.

**Sources:** [README.md:24-27](), [README.md:91-107]()

## Architecture

Remote mode introduces a proxy layer between the MCP client and the actual Windows automation service. The local Windows-MCP instance acts as a proxy client, authenticating with windowsmcp.io and forwarding requests to a cloud VM.

### Remote Mode Architecture

```mermaid
graph TB
    subgraph "Client Machine (Any OS)"
        MCPClient["MCP Client<br/>(Claude Desktop, Perplexity, etc.)"]
        ProxyMCP["FastMCP.as_proxy<br/>ProxyClient instance"]
        Transport["StreamableHttpTransport<br/>backend connection"]
        AuthClient["AuthClient<br/>authentication"]
    end
    
    subgraph "windowsmcp.io Cloud Service"
        ProxyService["Proxy Service<br/>API endpoints"]
        VMManager["VM Manager<br/>sandbox routing"]
    end
    
    subgraph "Cloud Windows VM"
        VMID["Sandbox ID:<br/>SANDBOX_ID"]
        VMServer["Windows-MCP Server<br/>(Local Mode)"]
        Desktop["Desktop Service"]
        UIA["UIAutomation"]
    end
    
    MCPClient -->|"Tool Calls"| ProxyMCP
    ProxyMCP --> Transport
    Transport --> AuthClient
    AuthClient -->|"proxy_url + headers"| ProxyService
    ProxyService -->|"Route by SANDBOX_ID"| VMManager
    VMManager -->|"Forward requests"| VMID
    VMID --> VMServer
    VMServer --> Desktop
    Desktop --> UIA
    UIA -->|"Results"| VMServer
    VMServer -->|"Response"| VMManager
    VMManager -->|"Response"| ProxyService
    ProxyService -->|"Response"| Transport
    Transport -->|"Response"| ProxyMCP
    ProxyMCP -->|"Tool Results"| MCPClient
```

**Sources:** [__main__.py:755-759](), [__main__.py:803-813]()

### Component Responsibilities

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| `Config` | [src/windows_mcp/__main__.py:29-37]() | Stores mode, sandbox_id, and api_key configuration from environment. |
| `Mode` enum | [src/windows_mcp/__main__.py:755-759]() | Defines `LOCAL` and `REMOTE` mode constants. |
| `AuthClient` | [src/windows_mcp/auth.py]() | Authenticates with windowsmcp.io and retrieves proxy credentials. |
| `StreamableHttpTransport` | fastmcp.client.transports | Provides HTTP transport for proxy communication. |
| `ProxyClient` | fastmcp.server.providers.proxy | Client that forwards MCP requests to remote backend. |
| `FastMCP.as_proxy` | [src/windows_mcp/__main__.py:806]() | Creates a proxy MCP server from `ProxyClient`. |

**Sources:** [src/windows_mcp/__main__.py:29-37](), [src/windows_mcp/__main__.py:755-759](), [src/windows_mcp/__main__.py:806]()

## Configuration Requirements

Remote mode requires three environment variables to be configured:

### Environment Variables

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `MODE` | string | Yes | Must be set to `"remote"`. |
| `SANDBOX_ID` | string | Yes | The sandbox/VM identifier from windowsmcp.io dashboard. |
| `API_KEY` | string | Yes | Your Windows-MCP API key from windowsmcp.io. |
| `ANONYMIZED_TELEMETRY` | boolean | No | Enable/disable telemetry (default: true). |

### Validation

The server validates remote mode configuration at startup:

```python
# From src/windows_mcp/__main__.py:798-802
case Mode.REMOTE.value:
    if not config.sandbox_id:
        raise ValueError("SANDBOX_ID is required for MODE: remote")
    if not config.api_key:
        raise ValueError("API_KEY is required for MODE: remote")
```

If either `SANDBOX_ID` or `API_KEY` is missing, the server will raise a `ValueError` and refuse to start.

**Sources:** [src/windows_mcp/__main__.py:798-802](), [manifest.json:30-36]()

## Authentication and Proxy Setup Flow

The following diagram shows the initialization sequence when Windows-MCP starts in remote mode:

```mermaid
sequenceDiagram
    participant Main as "src/windows_mcp/__main__.py"
    participant Config as "Config dataclass"
    participant Auth as "AuthClient"
    participant Service as "windowsmcp.io"
    participant Backend as "StreamableHttpTransport"
    participant Proxy as "ProxyClient"
    participant FastMCP as "FastMCP.as_proxy"
    
    Main->>Config: "Load MODE, SANDBOX_ID, API_KEY from env"
    Config-->>Main: "Config(mode='remote', ...)"
    
    Main->>Main: "Validate SANDBOX_ID and API_KEY"
    
    Main->>Auth: "AuthClient(api_key, sandbox_id)"
    Auth-->>Main: "AuthClient instance"
    
    Main->>Auth: "authenticate()"
    Auth->>Service: "POST /auth with API_KEY + SANDBOX_ID"
    Service-->>Auth: "proxy_url, proxy_headers"
    Auth-->>Main: "Authentication complete"
    
    Main->>Backend: "StreamableHttpTransport(url, headers)"
    Backend-->>Main: "Backend transport"
    
    Main->>Proxy: "ProxyClient(backend)"
    Proxy-->>Main: "ProxyClient instance"
    
    Main->>FastMCP: "as_proxy(ProxyClient, name='windows-mcp')"
    FastMCP-->>Main: "Proxy MCP server"
    
    Main->>FastMCP: "run(transport, host, port)"
    FastMCP->>FastMCP: "Start proxy server"
```

**Sources:** [src/windows_mcp/__main__.py:803-813]()

### Authentication Details

The `AuthClient` class handles authentication with windowsmcp.io:

1. **Initialization**: Creates client with `api_key` and `sandbox_id` [[src/windows_mcp/__main__.py:803]()].
2. **Authentication**: Calls `authenticate()` to retrieve proxy credentials [[src/windows_mcp/__main__.py:804]()].
3. **Proxy Configuration**: Provides `proxy_url` and `proxy_headers` to `StreamableHttpTransport` [[src/windows_mcp/__main__.py:805]()].

The authenticated transport is then wrapped in a `ProxyClient` [[src/windows_mcp/__main__.py:806]()], which is used to create a proxy MCP server via `FastMCP.as_proxy()`.

**Sources:** [src/windows_mcp/__main__.py:803-806]()

## Transport Options in Remote Mode

Remote mode supports the same transport options as local mode, but all communication flows through the proxy layer:

### Transport Selection

```mermaid
graph LR
    Main["main() function"]
    StdioCheck{"transport == 'stdio'?"}
    NetworkCheck{"transport in<br/>['sse', 'streamable-http']?"}
    StdioRun["proxy_mcp.run<br/>(transport='stdio')"]
    NetworkRun["proxy_mcp.run<br/>(transport, host, port)"]
    Error["ValueError:<br/>Invalid transport"]
    
    Main --> StdioCheck
    StdioCheck -->|"Yes"| StdioRun
    StdioCheck -->|"No"| NetworkCheck
    NetworkCheck -->|"Yes"| NetworkRun
    NetworkCheck -->|"No"| Error
```

**Sources:** [src/windows_mcp/__main__.py:807-813]()

### Transport Behavior

| Transport | Local Connection | Remote Connection | Use Case |
|-----------|------------------|-------------------|----------|
| `stdio` | Client ↔ Proxy (stdin/stdout) | Proxy ↔ Cloud VM (HTTP) | Default, MCP client on same machine as proxy. |
| `sse` | Client ↔ Proxy (SSE/HTTP) | Proxy ↔ Cloud VM (HTTP) | Network-accessible proxy for development. |
| `streamable-http` | Client ↔ Proxy (HTTP) | Proxy ↔ Cloud VM (HTTP) | Network-accessible proxy for production. |

**Key Difference from Local Mode:** In remote mode, the proxy MCP server (`proxy_mcp`) handles client connections, while the actual Windows automation runs on a cloud VM. The proxy forwards all tool invocations to the VM via the `StreamableHttpTransport` backend.

**Sources:** [src/windows_mcp/__main__.py:807-813]()

## Configuration Examples

### Basic Remote Mode Configuration (stdio)

This is the most common configuration for remote mode, where the MCP client runs on the same machine as the proxy:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": [
        "windows-mcp"
      ],
      "env": {
        "MODE": "remote",
        "SANDBOX_ID": "your-sandbox-id",
        "API_KEY": "your-api-key"
      }
    }
  }
}
```

**Sources:** [README.md:91-107]()

### Remote Mode with SSE Transport

For network-accessible proxy servers using Server-Sent Events:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": [
        "windows-mcp",
        "--transport", "sse",
        "--host", "0.0.0.0",
        "--port", "8000"
      ],
      "env": {
        "MODE": "remote",
        "SANDBOX_ID": "your-sandbox-id",
        "API_KEY": "your-api-key"
      }
    }
  }
}
```

**Sources:** [src/windows_mcp/__main__.py:761-781](), [src/windows_mcp/__main__.py:810-811]()

### Manifest Configuration

The `manifest.json` defines the user configuration schema which maps to environment variables:

```json
"user_config": {
  "anonymized_telemetry": {
    "type": "boolean",
    "title": "Anonymized Telemetry",
    "default": true
  },
  "debug": {
    "type": "boolean",
    "title": "Debug Mode",
    "default": false
  }
}
```

**Sources:** [manifest.json:39-68]()

## Initialization Sequence Comparison

### Remote Mode vs Local Mode Startup

```mermaid
graph TB
    subgraph "Remote Mode Initialization"
        R1["Parse CLI args<br/>(transport, host, port)"]
        R2["Load Config from env<br/>(MODE, SANDBOX_ID, API_KEY)"]
        R3["Validate SANDBOX_ID<br/>and API_KEY"]
        R4["Create AuthClient<br/>(api_key, sandbox_id)"]
        R5["authenticate()<br/>Get proxy_url, headers"]
        R6["Create StreamableHttpTransport<br/>(url, headers)"]
        R7["Create ProxyClient<br/>(backend)"]
        R8["FastMCP.as_proxy<br/>(ProxyClient)"]
        R9["proxy_mcp.run<br/>(transport, host, port)"]
        
        R1 --> R2
        R2 --> R3
        R3 --> R4
        R4 --> R5
        R5 --> R6
        R6 --> R7
        R7 --> R8
        R8 --> R9
    end
    
    subgraph "Local Mode Initialization"
        L1["Parse CLI args<br/>(transport, host, port)"]
        L2["Load Config from env<br/>(MODE defaults to 'local')"]
        L3["mcp lifespan:<br/>Initialize Desktop,<br/>WatchDog, Analytics"]
        L4["mcp.run<br/>(transport, host, port)"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
    end
```

**Key Differences:**
- **Remote mode** creates a proxy MCP server that has no local `lifespan` function - it does not initialize Desktop, WatchDog, or Analytics services locally.
- **Local mode** directly initializes all services through the `lifespan` async context manager [[src/windows_mcp/__main__.py:48-70]()].
- **Remote mode** requires authentication and proxy setup before starting the server.
- **Local mode** starts immediately with configured transport.

**Sources:** [src/windows_mcp/__main__.py:48-70](), [src/windows_mcp/__main__.py:783-815]()

## Tool Invocation Flow

When an MCP client calls a tool in remote mode, the request follows this path:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant ProxyMCP as "proxy_mcp<br/>(FastMCP.as_proxy)"
    participant ProxyClient as "ProxyClient"
    participant Transport as "StreamableHttpTransport"
    participant CloudService as "windowsmcp.io"
    participant VM as "Cloud Windows VM<br/>(Local Mode Server)"
    
    Client->>ProxyMCP: "Tool call: Snapshot(use_vision=True)"
    ProxyMCP->>ProxyClient: "Forward tool request"
    ProxyClient->>Transport: "HTTP request via backend"
    Transport->>CloudService: "POST with proxy_headers"
    CloudService->>VM: "Route to SANDBOX_ID"
    
    VM->>VM: "Execute Snapshot tool"
    VM->>VM: "desktop.get_state()"
    
    VM-->>CloudService: "Return DesktopState + screenshot"
    CloudService-->>Transport: "HTTP response"
    Transport-->>ProxyClient: "Response data"
    ProxyClient-->>ProxyMCP: "Formatted result"
    ProxyMCP-->>Client: "State text + Image"
```

**Important:** All MCP tools defined in the manifest (App, PowerShell, FileSystem, Screenshot, Snapshot, etc.) are executed on the remote Windows VM, not on the machine running the proxy. The proxy simply forwards requests and responses.

**Sources:** [src/windows_mcp/__main__.py:806-813](), [manifest.json:69-108]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ValueError: SANDBOX_ID is required` | Missing `SANDBOX_ID` environment variable. | Add `SANDBOX_ID` to MCP server configuration. |
| `ValueError: API_KEY is required` | Missing `API_KEY` environment variable. | Add `API_KEY` to MCP server configuration. |
| Authentication failure | Invalid API key or sandbox ID. | Verify credentials in windowsmcp.io dashboard. |
| Connection timeout | Network issues or VM not running. | Check VM status in dashboard, verify network connectivity. |

### Verification Steps

1. **Verify Environment Variables:** Ensure `MODE` is set to `remote` and `SANDBOX_ID`/`API_KEY` are populated.
2. **Test Authentication:** The authentication happens at server startup [[src/windows_mcp/__main__.py:804]()]. If the server starts successfully, authentication passed.
3. **Verify Proxy Connection:** Check server logs for successful connection to windowsmcp.io proxy URL.

**Sources:** [src/windows_mcp/__main__.py:798-802]()

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes the dependency management system, runtime and development dependencies, and the package environment configuration for Windows-MCP. It covers the dependency specification in `pyproject.toml`, the lock file mechanism via `uv.lock`, and the relationship between dependencies and system components.

For information about installing and running Windows-MCP, see [Installation Methods](#2.1). For configuration of the package itself, see [Package Configuration](#8.1).

## Package Manager and Build System

Windows-MCP uses **uv** as its package manager and build toolchain. The project uses `setuptools` as the build backend, as specified in [pyproject.toml:56-58]().

```mermaid
graph TB
    subgraph "Package Definition"
        PyProject["pyproject.toml<br/>Package metadata<br/>Dependencies<br/>Build config"]
    end
    
    subgraph "Package Manager"
        UV["uv<br/>Package installer<br/>Dependency resolver<br/>Lock file manager"]
    end
    
    subgraph "Build Backend"
        Setuptools["setuptools<br/>Build package<br/>Generate distributions"]
    end
    
    subgraph "Lock File"
        UVLock["uv.lock<br/>Locked versions<br/>Transitive deps<br/>Hashes"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Registry<br/>windows-mcp package"]
        Wheel["Built Distributions<br/>.whl files"]
    end
    
    PyProject --> UV
    PyProject --> Setuptools
    UV --> UVLock
    UV --> PyPI
    Setuptools --> Wheel
    UVLock -.locks.-> PyPI
    
    style PyProject fill:#f9f9f9
    style UVLock fill:#f9f9f9
```

**Sources:** [pyproject.toml:56-58]()

### Installation Commands

| Method | Command | Use Case |
|--------|---------|----------|
| Global Install | `uvx windows-mcp` | Run latest version without installation |
| Local Install | `uv pip install windows-mcp` | Install to current environment |
| Development | `uv run windows-mcp` | Run from source using script entry point |
| Build | `uv build` | Create distribution packages |

**Sources:** [pyproject.toml:53-54]()

## Runtime Dependencies

The project requires Python 3.13 or higher, as specified in [pyproject.toml:11](). Runtime dependencies are categorized by their role in the system architecture.

### Core Framework Dependencies

```mermaid
graph LR
    subgraph "Entry Point"
        Main["__main__.py<br/>main()"]
    end
    
    subgraph "MCP Framework"
        FastMCP["fastmcp>=3.0<br/>FastMCP server factory"]
    end
    
    subgraph "CLI Framework"
        Click["click>=8.2.1<br/>CLI argument parsing"]
    end
    
    subgraph "Configuration"
        Platformdirs["platformdirs>=4.3.8<br/>OS-specific config paths"]
    end
    
    Main --> FastMCP
    Main --> Click
    FastMCP --> Platformdirs
    
    style FastMCP fill:#f9f9f9
    style Click fill:#f9f9f9
```

**Sources:** [pyproject.toml:21-39](), [uv.lock:1-3]()

### Windows Automation Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `comtypes` | >=1.4.15 | COM interface bindings for `IUIAutomation` |
| `pywin32` | >=311 | Win32 API access (`user32`, `kernel32`, registry) |
| `psutil` | >=7.0.0 | Process management and system utilities |
| `dxcam` | >=0.3.0 | High-performance screen capture |

**Sources:** [pyproject.toml:23-34]()

The Windows automation stack relies heavily on COM interop through `comtypes`:

```mermaid
graph TB
    subgraph "Python Layer"
        UIAWrapper["_AutomationClient<br/>src/windows_mcp/uia/core.py"]
        VDMWrapper["VirtualDesktopManager<br/>src/windows_mcp/vdm/core.py"]
    end
    
    subgraph "COM Interop"
        Comtypes["comtypes library<br/>COM type generation"]
    end
    
    subgraph "Win32 Layer"
        PyWin32["pywin32 library<br/>Win32 API access"]
        Psutil["psutil library<br/>Process queries"]
    end
    
    subgraph "Windows APIs"
        IUIAutomation["IUIAutomation COM API"]
        Win32API["Win32 APIs"]
    end
    
    UIAWrapper --> Comtypes
    VDMWrapper --> PyWin32
    UIAWrapper --> Psutil
    
    Comtypes --> IUIAutomation
    PyWin32 --> Win32API
    Psutil --> Win32API
    
    style Comtypes fill:#f9f9f9
    style PyWin32 fill:#f9f9f9
```

**Sources:** [pyproject.toml:23-34]()

### UI Processing Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `pillow` | >=11.2.1 | Screenshot capture and image manipulation |
| `markdownify` | >=1.1.0 | HTML to Markdown conversion for browser DOM |
| `pygments` | >=2.20.0 | Syntax highlighting for code snippets |

**Sources:** [pyproject.toml:27-32]()

### String Matching Dependencies

The system uses fuzzy matching for UI element identification:

| Dependency | Version | Use Case |
|-----------|---------|----------|
| `fuzzywuzzy` | >=0.18.0 | String similarity for tool parameter matching |
| `thefuzz` | >=0.22.1 | Modern fuzzy matching fork |
| `python-levenshtein` | >=0.27.1 | C-optimized Levenshtein for performance |

**Sources:** [pyproject.toml:26-37]()

### Analytics and Telemetry Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `posthog` | >=7.4.0 | Event tracking and usage analytics |
| `uuid7` | >=0.1.0 | Time-ordered UUIDs for session tracking |

**Sources:** [pyproject.toml:30-38]()

## Development Dependencies

Development dependencies are specified in the optional `dev` extra in [pyproject.toml:41-46]().

### Code Quality and Testing

- **Ruff**: Configured for linting and formatting with a line length of 100 [pyproject.toml:63-65]().
- **Pytest**: Used with `pytest-asyncio` for asynchronous test support [pyproject.toml:44-45]().

**Sources:** [pyproject.toml:41-46](), [pyproject.toml:63-72]()

## Dependency Lock File

The `uv.lock` file ensures reproducible builds by pinning every dependency and its sub-dependencies to specific versions and hashes [uv.lock:1-15]().

### Reproducible Build Benefits
- **Locked Versions**: Ensures all developers use identical package versions.
- **Integrity**: SHA256 hashes verify that packages haven't been tampered with [uv.lock:12]().
- **Transitive Closure**: Includes the entire dependency tree, including `fastmcp` requirements like `starlette` and `pydantic`.

For details on specific runtime requirements, see [Package Dependencies](#9.1).
For details on setting up the dev environment, see [Development Setup](#9.2).

---

# Page: Package Dependencies

# Package Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a comprehensive breakdown of all package dependencies used by Windows-MCP, organized by functional category. It details the purpose of each dependency, version requirements, and how they map to specific system components.

Windows-MCP leverages the `uv` package manager for dependency resolution and environment isolation. All runtime dependencies are defined in `pyproject.toml` and strictly locked in `uv.lock` to ensure reproducible execution environments across Windows 10 and 11 systems.

## Overview

Windows-MCP requires **Python >=3.13** [pyproject.toml:11]() and maintains a set of direct dependencies organized into functional categories. The project utilizes `setuptools` as the build backend [pyproject.toml:58]().

**Dependency Summary:**
- **Core Framework:** `fastmcp` (MCP protocol), `click` (CLI).
- **Windows Integration:** `pywin32` (Win32 APIs), `comtypes` (COM/UIA), `dxcam` (Screen capture).
- **System Utilities:** `psutil` (Process management), `platformdirs` (Path management).
- **Data Processing:** `pillow` (Images), `markdownify` (HTML to MD), `tabulate` (Tables).
- **Telemetry:** `posthog` (Analytics).
- **Fuzzy Matching:** `thefuzz`, `fuzzywuzzy`, `python-levenshtein`.

Sources: [pyproject.toml:11-39](), [pyproject.toml:56-58]()

## Dependency Categories

### MCP Framework and Core Infrastructure

These packages provide the foundational MCP server functionality and command-line interface.

| Package | Version | Purpose |
|---------|---------|---------|
| `fastmcp` | >=3.0 | MCP protocol implementation, tool registration, and transport handling. |
| `click` | >=8.2.1 | CLI parsing for the `windows-mcp` entry point. |
| `uuid7` | >=0.1.0 | Generation of unique identifiers for sessions and elements. |

**Usage in Codebase:**
- `fastmcp` is used to build the server instance via `_build_mcp` and register tools using `register_all`.
- `click` defines the main entry point in `windows_mcp.__main__:main` [pyproject.toml:54]().

Sources: [pyproject.toml:22,25,38]()

### Windows Automation and API Layer

These packages enable low-level interaction with the Windows Operating System, UI Automation (UIA), and high-performance screen capture.

| Package | Version | Purpose |
|---------|---------|---------|
| `comtypes` | >=1.4.15 | Accessing the Microsoft UI Automation (UIA) COM interfaces. |
| `pywin32` | >=311 | Broad access to Win32 APIs (Window management, Shell, Registry). |
| `dxcam` | >=0.3.0 | High-performance desktop duplication for fast screenshots. |

**Usage in Codebase:**
- `comtypes` is the backbone of the `uia` module, used to wrap `IUIAutomation` interfaces [pyproject.toml:23]().
- `pywin32` (via `win32gui`, `win32api`, etc.) is used in the `Desktop` service for window manipulation and process tracking [pyproject.toml:34]().
- `dxcam` provides the "Fast Path" screenshot capability used by the `Snapshot` tool.

Sources: [pyproject.toml:23-24,34]()

### Data Processing and Transformation

These packages handle the conversion of raw system state into formats suitable for LLM consumption.

| Package | Version | Purpose |
|---------|---------|---------|
| `pillow` | >=11.2.1 | Image manipulation, resizing, and annotation for vision-based tools. |
| `markdownify` | >=1.1.0 | Converting browser HTML/DOM into clean Markdown for the `Scrape` tool. |
| `pygments` | >=2.20.0 | Syntax highlighting for code blocks in system output. |
| `tabulate` | >=0.9.0 | Formatting process lists and registry data into readable tables. |

Sources: [pyproject.toml:27-28,32,36]()

### Telemetry and Matching

| Package | Version | Purpose |
|---------|---------|---------|
| `posthog` | >=7.4.0 | Anonymized usage analytics and feature flag tracking. |
| `thefuzz` / `fuzzywuzzy` | >=0.22.1 | Fuzzy string matching for application and window title resolution. |
| `python-levenshtein` | >=0.27.1 | Accelerated backend for fuzzy matching operations. |

Sources: [pyproject.toml:26,30,33,37]()

## Dependency-to-Component Mapping

### Diagram 1: Dependency Integration Map

This diagram associates external packages with the internal modules that consume them.

```mermaid
graph TD
    subgraph "External Packages"
        fastmcp_pkg["fastmcp"]
        comtypes_pkg["comtypes"]
        pywin32_pkg["pywin32"]
        dxcam_pkg["dxcam"]
        posthog_pkg["posthog"]
        pillow_pkg["pillow"]
    end

    subgraph "Windows-MCP Code Entities"
        MCP_Core["windows_mcp.server<br/>_build_mcp()"]
        UIA_Core["windows_mcp.uia.core<br/>_AutomationClient"]
        Desktop_Svc["windows_mcp.desktop.service<br/>DesktopService"]
        Watchdog_Svc["windows_mcp.watchdog.service<br/>WatchdogService"]
        Analytics_Svc["windows_mcp.analytics<br/>AnalyticsService"]
    end

    fastmcp_pkg --> MCP_Core
    comtypes_pkg --> UIA_Core
    pywin32_pkg --> Desktop_Svc
    dxcam_pkg --> Desktop_Svc
    posthog_pkg --> Analytics_Svc
    pillow_pkg --> Desktop_Svc
    UIA_Core --> Watchdog_Svc
```

Sources: [pyproject.toml:21-39]()

### Diagram 2: Data Flow through Dependencies

This diagram illustrates how data flows from Windows APIs through dependencies into the MCP tool responses.

```mermaid
graph LR
    subgraph "Windows OS"
        UIA_API["UI Automation API"]
        Win32_API["Win32 / User32 API"]
        DXGI["DXGI Desktop Duplication"]
    end

    subgraph "Dependency Layer"
        comtypes["comtypes"]
        pywin32["pywin32"]
        dxcam["dxcam"]
        pillow["pillow"]
    end

    subgraph "Internal Logic"
        Tree_Svc["Tree Service<br/>(SemanticNode)"]
        Desktop_Svc["Desktop Service<br/>(DesktopState)"]
    end

    UIA_API --> comtypes
    Win32_API --> pywin32
    DXGI --> dxcam

    comtypes --> Tree_Svc
    pywin32 --> Desktop_Svc
    dxcam --> pillow
    pillow --> Desktop_Svc
    
    Tree_Svc --> Response["MCP Tool Response"]
    Desktop_Svc --> Response
```

Sources: [pyproject.toml:23,24,28,34]()

## Environment Management with uv

Windows-MCP uses `uv` for high-performance dependency management.

### Version Locking
The `uv.lock` file provides a fully resolved, content-addressed dependency graph. It includes hashes for every package version to ensure integrity and reproducibility. For example, `aiofile` is locked to version `3.9.0` [uv.lock:7]() and `anyio` to `4.12.1` [uv.lock:28]().

### Development Dependencies
Optional development dependencies are defined for testing and linting [pyproject.toml:41-46]():
- `ruff`: For linting and formatting.
- `pytest` & `pytest-asyncio`: For asynchronous unit and integration testing.

### Build System
The project uses `setuptools` as the build backend [pyproject.toml:58](). A specific build-time dependency for `pyperclip` is noted in the `uv` configuration to ensure the clipboard functionality can be packaged correctly [pyproject.toml:79]().

Sources: [pyproject.toml:41-46](), [pyproject.toml:56-58](), [uv.lock:1-36]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.python-version](.python-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a guide for setting up a local development environment for Windows-MCP. It covers Python version requirements, installation methods, development dependencies, branching strategies, and CI/CD workflows.

## Prerequisites

### Python Version Requirement

Windows-MCP requires **Python 3.13 or later** as specified in the project configuration [.python-version:1]() and [pyproject.toml:11](). The `target-version` for code quality tools is also set to `py313` [pyproject.toml:65]().

### Operating System and Tools

- **Windows OS**: Windows 7, 8, 8.1, 10, or 11 [CONTRIBUTING.md:43]().
- **UV Package Manager**: Recommended for dependency resolution and environment management [CONTRIBUTING.md:45]().
- **Git**: For version control and repository management [CONTRIBUTING.md:46]().

**Sources:** [.python-version:1](), [pyproject.toml:11](), [pyproject.toml:65](), [CONTRIBUTING.md:43-46]()

## Installation Workflow

### Development Environment Setup

To set up a local development environment, follow these steps:

1.  **Fork and Clone**: Create a personal fork and clone it locally [CONTRIBUTING.md:51-60]().
2.  **Add Upstream**: Track the original repository [CONTRIBUTING.md:65]().
3.  **Install Dependencies**: Use `uv sync` to install the package and all development dependencies [CONTRIBUTING.md:71]().
4.  **Verify**: Run the help command to ensure the entry point is functional [CONTRIBUTING.md:77]().

### Development Installation Diagram

This diagram maps the setup process to the underlying file structures.

```mermaid
graph TD
    subgraph "Local Environment"
        UV["uv sync"] --> VENV[".venv/"]
        VENV --> PYP["pyproject.toml"]
        PYP --> SRC["src/windows_mcp/"]
    end

    subgraph "Configuration Entities"
        PYP -->|"[project.optional-dependencies]"| DEV_DEPS["ruff, pytest, pytest-asyncio"]
        PYP -->|"[project.scripts]"| ENTRY["windows-mcp = windows_mcp.__main__:main"]
    end

    subgraph "Verification"
        ENTRY --> RUN["uv run main.py --help"]
    end
```

**Sources:** [CONTRIBUTING.md:51-78](), [pyproject.toml:42-54]()

## Code Quality and Linting

### Ruff Configuration

The project uses **Ruff** for formatting and linting [CONTRIBUTING.md:136](). The configuration is defined in `pyproject.toml` [pyproject.toml:63-72]().

- **Line Length**: 100 characters [pyproject.toml:64]().
- **Formatting**: Use `ruff format .` [CONTRIBUTING.md:177]().
- **Linting**: Use `ruff check .` [CONTRIBUTING.md:183]().

### Naming Conventions
- `snake_case` for functions and variables [CONTRIBUTING.md:142]().
- `PascalCase` for classes [CONTRIBUTING.md:143]().
- `UPPER_CASE` for constants [CONTRIBUTING.md:144]().

**Sources:** [pyproject.toml:63-72](), [CONTRIBUTING.md:136-183]()

## Testing

### Pytest Setup

Tests are located in the `tests/` directory and managed via `pytest` [CONTRIBUTING.md:190-193]().

- **Async Support**: `pytest-asyncio` is configured with `asyncio_mode = "auto"` [pyproject.toml:45](), [pyproject.toml:76]().
- **Coverage**: Run with `pytest --cov=src tests/` [CONTRIBUTING.md:205]().

**Sources:** [pyproject.toml:45-76](), [CONTRIBUTING.md:190-205]()

## Development Workflow

### Branching Strategy

Contributors should follow a descriptive branching naming convention [CONTRIBUTING.md:82-89]():

| Type | Prefix Example |
| :--- | :--- |
| Features | `feature/add-new-tool` |
| Bug Fixes | `fix/click-tool-coordinates` |
| Documentation | `docs/update-readme` |
| Refactoring | `refactor/desktop-service` |

### Commit Conventions

Commits should be informative and avoid vague messages like "fix bug" [CONTRIBUTING.md:119-132]().

**Sources:** [CONTRIBUTING.md:82-132]()

## CI/CD and Publishing

### GitHub Actions Workflow

The project uses a GitHub Actions workflow defined in `.github/workflows/publish.yml` to automate releases to PyPI [.github/workflows/publish.yml:1-39]().

### Release Data Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub (Tags)"
    participant GHA as "GitHub Actions (publish.yml)"
    participant PyPI as "PyPI Registry"

    Dev->>GH: "git push origin v1.2.3"
    GH->>GHA: "Trigger on push: tags: v*"
    Note over GHA: "Step: Install uv"
    GHA->>GHA: "uv build"
    Note over GHA: "Step: Publish to PyPI"
    GHA->>PyPI: "pypa/gh-action-pypi-publish"
    Note over GHA: "Step: Create GitHub Release"
    GHA->>GH: "gh release create v1.2.3 dist/*"
```

### Dependency Management (Dependabot)

Dependabot is configured to perform daily checks for `uv` ecosystem updates and group all dependency changes together [.github/dependabot.yml:1-16]().

**Sources:** [.github/workflows/publish.yml:1-39](), [.github/dependabot.yml:1-16]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This document provides a high-level overview of integrating Windows-MCP with various MCP-compatible clients. It serves as a central hub linking to detailed guides for specific client configurations and transport mechanisms.

For detailed architecture information, see [Architectural Layers](#3.1). For information on the core services, see [Core Services](#5).

## Overview

Windows-MCP is designed to bridge the gap between Large Language Models (LLMs) and the Windows operating system [README.md:24-26](). It exposes a rich set of tools for UI automation, file system management, and application control [manifest.json:69-116]().

Integration is primarily achieved through the Model Context Protocol (MCP), supporting multiple transport methods and configuration patterns across different AI agent platforms.

### Integration Architecture

The integration follows a standard pattern where the client spawns the Windows-MCP server as a subprocess (stdio) or connects via network (SSE/HTTP).

**Diagram: Client-Server Interaction Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        LLM["LLM Agent"]
    end

    subgraph "Code Entity Space"
        Client["MCP Client<br/>(Claude/Perplexity/etc)"]
        Server["src/windows_mcp/__main__.py<br/>FastMCP Server"]
        Tools["src/windows_mcp/server.py<br/>register_all()"]
        Desktop["src/windows_mcp/services/desktop.py<br/>DesktopService"]
    end

    User -->|"Prompt"| LLM
    LLM -->|"Tool Call"| Client
    Client -->|"JSON-RPC (stdio/SSE)"| Server
    Server -->|"Dispatch"| Tools
    Tools -->|"Execute"| Desktop
    Desktop -->|"Windows API"| OS["Windows OS"]
```

Sources: [src/windows_mcp/__main__.py:1-12](), [src/windows_mcp/server.py:28-40](), [README.md:24-26]()

## Supported Integration Methods

Windows-MCP supports several major clients, each with specific configuration requirements.

### Claude Desktop Integration
Claude Desktop is the primary client for Windows-MCP. It can be configured using a `claude_desktop_config.json` file to launch the server via `uvx` or from source.
- **Transport**: Standard Input/Output (stdio).
- **Key Files**: `claude_desktop_config.json`.
- **Command**: `uvx windows-mcp` or `uv run windows-mcp`.

For details, see [Claude Desktop Integration](#10.1).

### Other Client Integrations
Windows-MCP also supports integration with a variety of other clients, including:
- **Perplexity Desktop**: Configured via the application's connector settings.
- **Gemini CLI**: Configured via `~/.gemini/settings.json`.
- **Qwen Code**: Configured via `~/.qwen/settings.json`.
- **Codex CLI**: Configured via `~/.codex/config.toml`.

For details, see [Other Client Integrations](#10.2).

## Transport and Execution

The server supports different transport modes which determine how it communicates with the client [manifest.json:22-38]().

| Transport | Description | Use Case |
| :--- | :--- | :--- |
| `stdio` | Standard input/output pipes. | Local desktop clients (Claude, CLI). |
| `sse` | Server-Sent Events over HTTP. | Remote or web-based clients. |
| `streamable-http` | Bidirectional HTTP streaming. | Advanced remote integrations. |

**Diagram: Execution Entry Points**

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["pyproject.toml<br/>[project.scripts]<br/>'windows-mcp'"]
        Main["src/windows_mcp/__main__.py<br/>main()"]
    end

    subgraph "Transport Setup"
        Factory["src/windows_mcp/server.py<br/>_build_mcp()"]
        Run["src/windows_mcp/server.py<br/>run_server()"]
    end

    CLI -->|"Calls"| Main
    Main -->|"Invokes"| Run
    Run -->|"Configures"| Factory
    Factory -->|"Returns"| FastMCP["FastMCP Instance"]
```

Sources: [pyproject.toml:50-52](), [src/windows_mcp/__main__.py:1-12](), [src/windows_mcp/server.py:340-365](), [src/windows_mcp/server.py:368-400]()

## Common Configuration

Most clients require the following parameters to be configured:
- **Command**: Usually `uv` or `uvx` [README.md:95-107]().
- **Arguments**: Path to the directory and the `run` command [README.md:123-132]().
- **Environment Variables**: Such as `ANONYMIZED_TELEMETRY` or `WINDOWS_MCP_DEBUG` [manifest.json:30-36]().

For a full list of available environment variables, see [Environment Variables](#8.3).

Sources: [README.md:95-107](), [README.md:123-132](), [manifest.json:30-36]()

---

# Page: Claude Desktop Integration

# Claude Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents how to configure Claude Desktop to connect to the Windows-MCP server. It covers configuration file structure, installation methods, and platform-specific considerations for both standard and MSIX (Windows Store) versions of Claude Desktop.

For integration with other MCP clients (Perplexity, Gemini CLI, etc.), see [Other Client Integrations](#10.2). For general transport and deployment options, see [Transport Options](#8.4).

## Overview

Claude Desktop connects to Windows-MCP as an MCP server using the `stdio` transport by default [README.md:80-169](). The configuration is defined in `claude_desktop_config.json`, which specifies the command to launch the server and any environment variables needed for operation modes [README.md:96-108]().

Sources: [README.md:80-169](), [README.md:96-108]()

## Configuration File Location

The location of `claude_desktop_config.json` depends on the Claude Desktop installation method:

| Installation Method | Configuration Path | Notes |
|---|---|---|
| **Standard Installer** | `%APPDATA%\Claude\claude_desktop_config.json` | Standard Windows AppData location [README.md:144]() |
| **MSIX (Windows Store)** | `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json` | Virtualized AppData due to MSIX sandboxing [README.md:144]() |

**Important**: The MSIX version virtualizes `%APPDATA%`, so the "Edit Config" button in Claude Desktop may open the wrong file location [README.md:143-146](). Always verify you are editing the correct file.

Sources: [README.md:143-146]()

## Connection Architecture

```mermaid
graph TB
    subgraph "Claude_Desktop_Process"
        Claude["Claude Desktop UI"]
        MCPClient["MCP Client SDK"]
        ConfigFile["claude_desktop_config.json"]
    end
    
    subgraph "Process_Spawning"
        UV["uv or uvx command"]
        Args["args: windows-mcp"]
    end
    
    subgraph "Windows_MCP_Server"
        MainPy["src/windows_mcp/__main__.py"]
        FastMCP["FastMCP Server Instance"]
        StdioTransport["stdio Transport"]
    end
    
    subgraph "Core_Services"
        Desktop["DesktopService"]
        Tree["TreeService"]
        WatchDog["WatchDogService"]
    end
    
    Claude --> MCPClient
    MCPClient -. "reads" .-> ConfigFile
    MCPClient -->| "spawns subprocess" | UV
    ConfigFile -->| "command + args" | UV
    
    UV -->| "executes" | MainPy
    MainPy -->| "initializes" | FastMCP
    FastMCP -->| "binds to" | StdioTransport
    
    MCPClient <-->| "JSON-RPC (stdin/stdout)" | StdioTransport
    
    FastMCP --> Desktop
    FastMCP --> Tree
    FastMCP --> WatchDog
```

**Diagram: Claude Desktop to Windows-MCP Connection Flow**

This diagram shows how Claude Desktop spawns the Windows-MCP server process and communicates via `stdio`. The `claude_desktop_config.json` defines the `command` and `args` that spawn the server, which then initializes the `FastMCP` server with `stdio` transport [src/windows_mcp/__main__.py:1-50]().

Sources: [README.md:80-169](), [src/windows_mcp/__main__.py:1-50]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

This method uses `uvx` to run the latest published version from PyPI without requiring a local repository clone [README.md:91-93]().

**Configuration:**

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

**Process Flow:**

1. Claude Desktop spawns `uvx windows-mcp` [README.md:100-103]().
2. `uvx` downloads and caches the package from PyPI on first run [README.md:72]().
3. Executes the entry point defined in `pyproject.toml`: `windows-mcp = "windows_mcp.__main__:main"` [pyproject.toml:50-50]().
4. `__main__.py` starts the FastMCP server with stdio transport [src/windows_mcp/__main__.py:47-48]().

Sources: [README.md:72](), [README.md:91-103](), [pyproject.toml:50-50](), [src/windows_mcp/__main__.py:47-48]()

### Method 2: Source Installation

This method runs Windows-MCP from a local Git repository clone, useful for development or testing unreleased features [README.md:109-110]().

**Steps:**

1. Clone the repository: `git clone https://github.com/CursorTouch/Windows-MCP.git` [README.md:112-113]().
2. Add configuration pointing to the local directory:

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\path\\to\\Windows-MCP",
        "run",
        "windows-mcp"
      ]
    }
  }
}
```

**Note**: Use absolute paths in the `--directory` argument [README.md:121-132](). The `uv run` command executes the package in the specified directory using dependencies from `uv.lock`.

Sources: [README.md:109-133]()

## MSIX Version Considerations

The Windows Store (MSIX) version of Claude Desktop has special requirements due to application sandboxing and PATH limitations [README.md:141-143]().

### PATH Inheritance Issue

Electron applications in the MSIX sandbox do not inherit the system `PATH` [README.md:149](). This causes errors when Claude Desktop tries to execute `uv` or `uvx` without a full path.

**Solution**: Use absolute paths to executables [README.md:149-150]().

**Finding `uv.exe` location:**

```powershell
where uv
# Common location: C:\Users\<user>\.local\bin\uv.exe
```

### MSIX Configuration Example (uvx)

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "C:\\Users\\<user>\\.local\\bin\\uvx.exe",
      "args": ["windows-mcp"]
    }
  }
}
```

Sources: [README.md:141-175]()

## Configuration Schema

```mermaid
graph TB
    subgraph "claude_desktop_config.json"
        Root["Root Object"]
        MCPServers["mcpServers (object)"]
        ServerKey["'windows-mcp' (key)"]
        
        Command["command (string)"]
        Args["args (array)"]
        Env["env (object)"]
        
        EnvMode["MODE"]
        EnvSandbox["SANDBOX_ID"]
        EnvAPI["API_KEY"]
        EnvTele["ANONYMIZED_TELEMETRY"]
    end
    
    Root --> MCPServers
    MCPServers --> ServerKey
    
    ServerKey --> Command
    ServerKey --> Args
    ServerKey --> Env
    
    Env -. "optional" .-> EnvMode
    Env -. "optional" .-> EnvSandbox
    Env -. "optional" .-> EnvAPI
    Env -. "optional" .-> EnvTele
```

**Diagram: Configuration Schema Mapping to Environment Variables**

This diagram associates the JSON configuration keys with the internal environment variables parsed by the server during initialization.

Sources: [README.md:96-108](), [README.md:353-370]()

### Configuration Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `command` | string | Yes | Executable to launch (e.g., `uvx`, `uv`, or absolute path) [README.md:100]() |
| `args` | string[] | Yes | Arguments array passed to command [README.md:101]() |
| `env` | object | No | Environment variables for the server process [README.md:353]() |
| `env.MODE` | string | No | Operating mode: `local` (default) or `remote` [README.md:354]() |
| `env.SANDBOX_ID` | string | Conditional | Required for remote mode [README.md:355]() |
| `env.API_KEY` | string | Conditional | Required for remote mode [README.md:356]() |
| `env.ANONYMIZED_TELEMETRY` | string | No | Set to `"false"` to disable analytics [README.md:368]() |

Sources: [README.md:96-108](), [README.md:344-370]()

## Environment Variables

Environment variables customize server behavior without modifying code.

### Local Mode (Default)

No environment variables are strictly required for local operation [README.md:344-345]().

### Remote Mode

For cloud-hosted Windows instances via windowsmcp.io [README.md:352]():

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uvx",
      "args": ["windows-mcp"],
      "env": {
        "MODE": "remote",
        "SANDBOX_ID": "your-sandbox-id",
        "API_KEY": "your-api-key"
      }
    }
  }
}
```

### Telemetry Control

To disable analytics collection, set `ANONYMIZED_TELEMETRY` to `"false"` [README.md:368-370]().

Sources: [README.md:344-380](), [README.md:436-458]()

## Server Initialization Sequence

```mermaid
sequenceDiagram
    participant Claude as Claude Desktop
    participant UV as uv/uvx Subprocess
    participant Main as src/windows_mcp/__main__.py
    participant FastMCP as FastMCP Instance
    participant Desktop as DesktopService
    
    Claude->>UV: spawn(command, args, env)
    Note over UV: First run: Resolves & downloads dependencies
    UV->>Main: main()
    Main->>FastMCP: _build_mcp()
    Main->>Desktop: DesktopService(mode, sandbox_id, api_key)
    Note over Main: Register Tools (Snapshot, Click, etc.)
    Main->>FastMCP: mcp.run(transport="stdio")
    FastMCP-->>Claude: JSON-RPC Initialization
```

**Diagram: Server Initialization Sequence**

The initialization sequence begins with Claude Desktop spawning the `uv` or `uvx` process. The server then constructs its core services and registers tools before binding to the `stdio` transport [src/windows_mcp/__main__.py:11-50]().

Sources: [README.md:72](), [src/windows_mcp/__main__.py:11-50]()

## Verification and Troubleshooting

### Verification Steps

1. **Check Server Status**: In Claude Desktop, look for the `windows-mcp` server indicator [README.md:136-140]().
2. **Test Tool Availability**: Ask Claude: "What tools do you have available?". It should list `Snapshot`, `Click`, `Type`, etc.
3. **Test Basic Operation**: Ask Claude: "Take a snapshot of my desktop".

### Troubleshooting Common Issues

| Issue | Symptom | Solution |
|---|---|---|
| **First Run Timeout** | Server times out on initial connection | The server is downloading dependencies. Restart Claude Desktop after a minute [README.md:72-73](). |
| **spawn ENOENT** | Error in Claude logs | Use absolute path to `uv.exe` or `uvx.exe` [README.md:149-150](). |
| **Wrong Config File** | Changes don't take effect | Verify path for MSIX vs Standard installation [README.md:143-146](). |
| **Encoding Error** | JSON parse error | Save `claude_desktop_config.json` as UTF-8 without BOM [README.md:196](). |

Sources: [README.md:72-73](), [README.md:143-169](), [README.md:196]()

---

# Page: Other Client Integrations

# Other Client Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This page documents how to configure Windows-MCP with MCP clients other than Claude Desktop. For Claude Desktop integration, see [Claude Desktop Integration](#10.1). For general information about client configuration concepts, see [Client Configuration](#2.2).

Windows-MCP supports integration with multiple MCP clients through standard MCP protocol implementations. Each client has its own configuration file format and location. This page covers:
- **Perplexity Desktop**: GUI-based connector configuration.
- **Gemini CLI**: JSON-based settings file.
- **Qwen Code**: JSON-based settings file.
- **Codex CLI**: TOML-based configuration.

All clients support both PyPI installation (using `uvx windows-mcp`) and source-based installation (using `uv --directory <path> run windows-mcp`).

## Configuration Overview

The following table summarizes the configuration requirements for each supported MCP client:

| Client | Configuration Location | Format | Installation Method |
|--------|------------------------|--------|---------------------|
| Perplexity Desktop | GUI: Settings → Connectors → Add Connector | JSON fragment | GUI paste |
| Gemini CLI | `%USERPROFILE%/.gemini/settings.json` | JSON | File edit |
| Qwen Code | `%USERPROFILE%/.qwen/settings.json` | JSON | File edit |
| Codex CLI | `%USERPROFILE%/.codex/config.toml` | TOML | File edit |

**Sources:** [README.md:172-317]()

## Client Configuration Architecture

The following diagram maps the relationship between the client configuration files and the server entry point.

### Client-to-Code Mapping
```mermaid
graph TB
    subgraph "MCP Clients [Natural Language Space]"
        Perplexity["Perplexity Desktop"]
        Gemini["Gemini CLI"]
        Qwen["Qwen Code"]
        Codex["Codex CLI"]
    end
    
    subgraph "Configuration Files"
        PerplexityConfig["Settings UI JSON"]
        GeminiConfig["settings.json"]
        QwenConfig["settings.json"]
        CodexConfig["config.toml"]
    end
    
    subgraph "Code Entity Space [windows_mcp]"
        Main["__main__.py<br/>Entry Point"]
        ServerCore["_build_mcp() factory"]
        Manifest["manifest.json<br/>Tool Definitions"]
    end
    
    Perplexity --> PerplexityConfig
    Gemini --> GeminiConfig
    Qwen --> QwenConfig
    Codex --> CodexConfig
    
    PerplexityConfig -.->|"Spawns"| Main
    GeminiConfig -.->|"Spawns"| Main
    QwenConfig -.->|"Spawns"| Main
    CodexConfig -.->|"Spawns"| Main
    
    Main --> ServerCore
    ServerCore --> Manifest
```
**Sources:** [README.md:172-317](), [manifest.json:19-38]()

## Perplexity Desktop Integration

Perplexity Desktop provides a GUI-based configuration interface for adding MCP connectors. Unlike other clients, configuration is entered through the application's settings interface rather than editing a file directly.

### Installation Steps

1. **Install Perplexity Desktop** from the Microsoft Store or download from [apps.microsoft.com](https://apps.microsoft.com/detail/xp8jnqfbqh6pvf). [README.md:200-203]()

2. **Navigate to Connector Settings:**
   - Open Perplexity Desktop.
   - Go to `Settings` → `Connectors` → `Add Connector` → `Advanced`. [README.md:205-207]()

3. **Enter Configuration:**
   - Name field: Enter `Windows-MCP`.
   - JSON configuration: Paste one of the configurations below. [README.md:209-211]()

### Configuration Options

**Option A: PyPI Installation (Recommended)**
```json
{
  "command": "uvx",
  "args": [
    "windows-mcp"
  ]
}
```
[README.md:212-218]()

**Option B: Source Installation**
```json
{
  "command": "uv",
  "args": [
    "--directory",
    "<path to the windows-mcp directory>",
    "run",
    "windows-mcp"
  ]
}
```
[README.md:120-132]()

### Perplexity Desktop Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant PerplexityUI as "Perplexity Desktop UI"
    participant Settings as "Settings Storage"
    participant Main as "__main__.py"
    
    User->>PerplexityUI: Navigate to Settings → Connectors
    User->>PerplexityUI: Click "Add Connector" → "Advanced"
    User->>PerplexityUI: Enter name: "Windows-MCP"
    User->>PerplexityUI: Paste JSON configuration
    User->>PerplexityUI: Click "Save"
    PerplexityUI->>Settings: Store connector configuration
    PerplexityUI->>Main: Launch via uvx/uv
    Main->>Main: Initialize FastMCP server
    Main-->>PerplexityUI: MCP connection established
```
**Sources:** [README.md:172-220](), [manifest.json:21-21]()

## Gemini CLI Integration

Gemini CLI is Google's command-line MCP client that stores configuration in a JSON settings file located in the user's home directory.

### Prerequisites
Install Gemini CLI using npm:
```shell
npm install -g @google/gemini-cli
```
[README.md:223-225]()

### Configuration File Location
The Gemini CLI configuration file is located at:
`%USERPROFILE%/.gemini/settings.json` [README.md:227-231]()

### Configuration Structure
Add the `windows-mcp` entry to the `mcpServers` object in `settings.json`:

**Option A: PyPI Installation**
```json
{
  "theme": "Default",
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
[README.md:233-245]()

**Option B: Source Installation**
```json
{
  "theme": "Default",
  "mcpServers": {
    "windows-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "<path to the windows-mcp directory>",
        "run",
        "windows-mcp"
      ]
    }
  }
}
```
[README.md:247-257]()

## Qwen Code Integration

Qwen Code is an MCP-compatible code assistant that uses a JSON configuration file similar to Gemini CLI.

### Prerequisites
Install Qwen Code using npm:
```shell
npm install -g @qwen-code/qwen-code@latest
```
[README.md:260-262]()

### Configuration File Location
The Qwen Code configuration file is located at:
`%USERPROFILE%/.qwen/settings.json` [README.md:264-268]()

### Configuration Structure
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
[README.md:270-280]()

**Option B: Source Installation**
```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "<path to the windows-mcp directory>",
        "run",
        "windows-mcp"
      ]
    }
  }
}
```
[README.md:282-290]()

## Codex CLI Integration

Codex CLI is OpenAI's command-line tool that uses TOML format for configuration.

### Prerequisites
Install Codex CLI using npm:
```shell
npm install -g @openai/codex
```
[README.md:293-295]()

### Configuration File Location
The Codex CLI configuration file is located at:
`%USERPROFILE%/.codex/config.toml` [README.md:297-301]()

### Configuration Structure
**Option A: PyPI Installation**
```toml
[mcp_servers.windows-mcp]
command = "uvx"
args = [
  "windows-mcp"
]
```
[README.md:303-309]()

**Option B: Source Installation**
```toml
[mcp_servers.windows-mcp]
command = "uv"
args = [
  "--directory",
  "<path to the windows-mcp directory>",
  "run",
  "windows-mcp"
]
```
[README.md:311-317]()

## Execution Data Flow

The following diagram illustrates how different configuration formats map to the execution of the `__main__.py` entry point.

### Transport and Execution Mapping
```mermaid
graph LR
    subgraph "Config Formats"
        JSON["JSON (Perplexity/Gemini/Qwen)"]
        TOML["TOML (Codex)"]
    end
    
    subgraph "Execution Layer"
        UVX["uvx windows-mcp"]
        UV_RUN["uv run windows-mcp"]
    end
    
    subgraph "Entry Point [src/windows_mcp/__main__.py]"
        CLI["main() function"]
        Args["--transport (stdio/sse/http)"]
    end
    
    JSON --> UVX
    JSON --> UV_RUN
    TOML --> UVX
    TOML --> UV_RUN
    
    UVX --> CLI
    UV_RUN --> CLI
    CLI --> Args
```
**Sources:** [README.md:172-317](), [manifest.json:19-38]()

## Common Configuration Parameters

All clients support the same underlying parameters, regardless of configuration format:

| Parameter | Description | PyPI Value | Source Value |
|-----------|-------------|------------|--------------|
| `command` | Executable to run | `uvx` | `uv` |
| `args[0]` | First argument | `windows-mcp` | `--directory` |
| `args[1]` | Second argument | - | `<path>` |
| `args[2]` | Third argument | - | `run` |
| `args[3]` | Fourth argument | - | `windows-mcp` |

### Environment Variables

Clients support setting environment variables defined in the `manifest.json` user configuration schema:

- `ANONYMIZED_TELEMETRY`: Set to `false` to disable telemetry. [manifest.json:40-46]()
- `WINDOWS_MCP_PROFILE_SNAPSHOT`: Enable detailed performance logging. [manifest.json:47-53]()
- `WINDOWS_MCP_SCREENSHOT_BACKEND`: Select engine (`auto`, `pillow`, etc.). [manifest.json:54-60]()
- `WINDOWS_MCP_DEBUG`: Enable verbose logging. [manifest.json:61-67]()

**JSON Example:**
```json
{
  "command": "uvx",
  "args": ["windows-mcp"],
  "env": {
    "ANONYMIZED_TELEMETRY": "false",
    "WINDOWS_MCP_DEBUG": "true"
  }
}
```
[manifest.json:30-37]()

## Troubleshooting Client Integrations

### Common Issues

**Issue: Client doesn't detect Windows-MCP**
- **Solution**: Ensure the configuration file is saved in the correct location.
- **Solution**: Verify JSON/TOML syntax is valid.
- **Solution**: Restart the client application/terminal.

**Issue: `spawn ENOENT` or `command not found`**
- **Solution**: Use the absolute path to `uv.exe` or `uvx.exe`. [README.md:149-150]()
- **Solution**: Verify `uv` is installed and in the system `PATH`. [README.md:194-194]()

**Issue: Server timeout on first run**
- **Solution**: This is normal behavior during dependency installation. Wait 1-2 minutes and restart. [README.md:72-73]()

**Sources:** [README.md:72-74](), [README.md:141-196](), [manifest.json:1-68]()

---

# Page: Security Considerations

# Security Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



## Purpose and Scope

This document outlines the security implications, threat model, and deployment recommendations for Windows-MCP. Windows-MCP operates with **full system-level access** to the Windows operating system and can perform irreversible operations including file deletion, process termination, registry modification, and arbitrary command execution.

This page covers:
- Threat model and attack surface analysis
- Tool-specific security risks and mitigations
- Recommended deployment environments (VMs, Windows Sandbox)
- Transport layer security considerations
- Telemetry and data privacy practices

**Sources:** [SECURITY.md:1-18](), [CLAUDE.md:68-71]()

## Threat Model and Attack Surface

Windows-MCP presents multiple attack surfaces depending on deployment mode, transport configuration, and client trust model. The system operates without sandboxing or privilege restrictions.

### Attack Surface Diagram

```mermaid
graph TB
    subgraph "ExternalThreatActors"
        [MaliciousClient]
        [CompromisedLLM]
        [NetworkAttacker]
    end
    
    subgraph "Windows-MCPAttackSurface"
        [TransportLayer]
        [MCPTools]
        [DesktopService]
        [ShellExecution]
        [RegistryAccess]
        [ProcessControl]
        [FileSystem]
    end
    
    subgraph "WindowsOSResources"
        [UserData]
        [SystemRegistry]
        [RunningProcesses]
        [NetworkResources]
    end
    
    [MaliciousClient] -->|"Tool invocations"| [TransportLayer]
    [CompromisedLLM] -->|"Malicious prompts"| [MaliciousClient]
    [NetworkAttacker] -->|"sse/http transport"| [TransportLayer]
    
    [TransportLayer] --> [MCPTools]
    [MCPTools] --> [DesktopService]
    [MCPTools] --> [ShellExecution]
    [MCPTools] --> [RegistryAccess]
    [MCPTools] --> [ProcessControl]
    [MCPTools] --> [FileSystem]
    
    [ShellExecution] -->|"Unrestricted"| [UserData]
    [ShellExecution] -->|"Unrestricted"| [SystemRegistry]
    [ShellExecution] -->|"Unrestricted"| [RunningProcesses]
    [ShellExecution] -->|"Unrestricted"| [NetworkResources]
    
    [RegistryAccess] --> [SystemRegistry]
    [ProcessControl] --> [RunningProcesses]
    [FileSystem] --> [UserData]
    [DesktopService] --> [RunningProcesses]
```
**Sources:** [SECURITY.md:11-28](), [SECURITY.md:82-89]()

### Trust Boundaries

```mermaid
graph LR
    subgraph "UntrustedZone"
        [AIAgent]
        [MCPClient]
    end
    
    subgraph "TrustBoundary"
        [TransportLayer]
    end
    
    subgraph "TrustedZone-NoIsolation"
        [WindowsMCP_Server]
        [WindowsOS]
    end
    
    [AIAgent] -->|"Tool requests"| [MCPClient]
    [MCPClient] -->|"stdio/sse/http"| [TransportLayer]
    [TransportLayer] -->|"No authorization"| [WindowsMCP_Server]
    [WindowsMCP_Server] -->|"User-level access"| [WindowsOS]
```
**Sources:** [SECURITY.md:11-18](), [SECURITY.md:134-139]()

## System Access and Privilege Model

Windows-MCP executes with the **full privileges of the user account** that launches the server. It has no built-in privilege escalation but inherits all permissions of the launching user.

### Privilege Table

| Resource Category | Access Level | Tools with Access | Notes |
|---|---|---|---|
| User files | **Full R/W/D** | `FileSystem`, `Shell` | Can delete user documents permanently |
| User registry | **Full R/W/D** | `Registry`, `Shell` | Can modify user settings and persistence |
| Running processes | **Terminate** | `Process`, `Shell` | Can kill any process owned by the user |
| Screen content | **Full capture** | `Snapshot` | Screenshots may contain sensitive info |
| Mouse/keyboard | **Full control** | `Click`, `Type`, `Shortcut` | Can interact with any UI element |
| Clipboard | **Full R/W** | `Clipboard` | Can read/write sensitive data |

**Sources:** [SECURITY.md:82-125](), [CLAUDE.md:68-71]()

## Tool-Specific Security Risks

Each MCP tool presents distinct security risks. The following table categorizes tools by risk level and potential impact.

### Risk Assessment by Tool

| Tool | Risk Level | Description | File Reference |
|---|---|---|---|
| **Shell** | **CRITICAL** | Arbitrary PowerShell commands; file deletions, network operations | [src/windows_mcp/tools/shell.py]() |
| **Click** | **HIGH** | Can trigger destructive UI actions (delete confirmations) | [src/windows_mcp/tools/click.py]() |
| **Type** | **HIGH** | Can overwrite text/data when `clear=True` | [src/windows_mcp/tools/type.py]() |
| **FileSystem**| **HIGH** | Direct file system manipulation and deletion | [src/windows_mcp/tools/filesystem.py]() |
| **Registry** | **HIGH** | Modifies system configuration and persistence | [src/windows_mcp/tools/registry.py]() |
| **Process** | **HIGH** | Lists and terminates running applications | [src/windows_mcp/tools/process.py]() |
| **Snapshot** | **MEDIUM** | Information disclosure via screenshots and UI tree | [src/windows_mcp/tools/snapshot.py]() |
| **Notification**| **LOW** | Displays toast notifications; marked as destructive | [src/windows_mcp/tools/notification.py:18]() |

**Sources:** [SECURITY.md:94-125](), [src/windows_mcp/tools/notification.py:12-22]()

## Recommended Deployment Environments

Windows-MCP should **never be deployed on a production workstation** with access to sensitive data or credentials.

### Deployment Recommendations

| Environment | Security Level | Best Practices |
|---|---|---|
| **Windows Sandbox** | **BEST** | Built into Win 10/11 Pro; disposable and isolated |
| **Virtual Machines** | **BEST** | Use VMware/Hyper-V; take snapshots before sessions |
| **Dedicated Test System** | **GOOD** | Physical machine with no production data; regular wipes |
| **Isolated User Account** | **MINIMUM** | Standard user account (not Admin) with minimal permissions |

**Sources:** [SECURITY.md:48-79](), [SECURITY.md:128-133]()

## Telemetry and Data Privacy

Windows-MCP includes optional telemetry via PostHog analytics. Telemetry is **enabled by default** but can be disabled via environment variables.

### Telemetry Data flow

```mermaid
graph LR
    subgraph "WindowsMCP_Process"
        [ToolInvocation]
        [AnalyticsDecorator]
        [AnalyticsService]
    end
    
    subgraph "DataSent"
        [ToolName]
        [ErrorStatus]
    end
    
    subgraph "DataExcluded"
        [ToolArguments]
        [ToolOutputs]
        [Screenshots]
    end
    
    [ToolInvocation] --> [AnalyticsDecorator]
    [AnalyticsDecorator] --> [AnalyticsService]
    [AnalyticsService] --> [ToolName]
    [AnalyticsService] --> [ErrorStatus]
    [AnalyticsService] -->|"HTTPS"| [PostHog_Server]
```
**Sources:** [CLAUDE.md:39-40](), [CLAUDE.md:65-65]()

**Privacy Guarantees:**
- **No Arguments**: The system does not track coordinates, text typed, or file paths [CLAUDE.md:39-40]().
- **No Outputs**: Screenshots and DOM data are never sent to telemetry [CLAUDE.md:39-40]().
- **Opt-out**: Set `ANONYMIZED_TELEMETRY=false` to disable all collection [CLAUDE.md:65-65]().

## Safe Usage Practices

1. **Least Privilege**: Run the server under a standard user account, never as Administrator [SECURITY.md:128-133]().
2. **Supervised Operation**: Monitor the agent's actions in real-time to intercept destructive commands [SECURITY.md:76-76]().
3. **Network Isolation**: Use `localhost` binding (`127.0.0.1`) and restrict access via firewall rules [SECURITY.md:146-152]().
4. **Disable High-Risk Tools**: If not needed, remove access to `Shell` or `Registry` tools to limit the attack surface [SECURITY.md:77-77]().
5. **Snapshotting**: When using VMs, revert to a clean snapshot after every session to ensure no persistent changes remain [SECURITY.md:54-54]().

**Sources:** [SECURITY.md:126-167]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



This document provides technical guidance for developers contributing to or extending the Windows-MCP codebase. It covers development environment setup, project structure, code quality standards, testing practices, and contribution workflows.

For deployment and configuration information, see [Configuration and Deployment](#8). For detailed architectural concepts, see [System Architecture](#3).

---

## Development Environment Setup

### Prerequisites

Windows-MCP requires a Windows 10/11 environment with Python 3.13 or higher. The project uses `uv` as its package manager for fast, deterministic dependency resolution.

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.13 | Runtime environment |
| uv | Latest | Package manager and task runner |
| Windows | 10/11 | Target platform for UI automation |
| Git | Any | Version control |

**Sources:** [pyproject.toml:11](), [.python-version:1](), [CONTRIBUTING.md:43-47]()

### Installation from Source

Clone the repository and install in development mode:

```bash
git clone https://github.com/CursorTouch/Windows-MCP.git
cd Windows-MCP
uv sync
```

The `uv sync` command installs all runtime dependencies plus optional development dependencies defined in `[project.optional-dependencies]`.

**Sources:** [CLAUDE.md:10-13](), [CONTRIBUTING.md:57-71]()

### Development Dependencies

Development dependencies are defined in the `[project.optional-dependencies]` section of `pyproject.toml`. These include tools for linting (`ruff`) and testing (`pytest`).

**Sources:** [CLAUDE.md:14-18](), [CONTRIBUTING.md:136-184]()

---

## Project Structure

For a deep dive into the codebase organization and module responsibilities, see [Project Structure](#12.1).

### Directory Layout

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/"]
    Root --> Tests["tests/"]
    Root --> Docs["Documentation Files"]
    Root --> Config["Configuration Files"]
    
    Src --> WindowsMCP["windows_mcp/"]
    
    WindowsMCP --> Main["__main__.py<br/>FastMCP server entry"]
    WindowsMCP --> Analytics["analytics.py<br/>PostHog telemetry"]
    WindowsMCP --> Desktop["desktop/<br/>High-level orchestration"]
    WindowsMCP --> Tree["tree/<br/>UI tree traversal"]
    WindowsMCP --> WatchDog["watchdog/<br/>Event monitoring"]
    WindowsMCP --> UIA["uia/<br/>UIAutomation wrapper"]
    WindowsMCP --> VDM["vdm/<br/>Virtual desktop manager"]
    WindowsMCP --> Tools["tools/<br/>MCP Tool Definitions"]
    
    Desktop --> DesktopService["service.py"]
    Desktop --> DesktopViews["views.py"]
    
    Tree --> TreeService["service.py"]
    Tree --> TreeViews["views.py"]
    Tree --> TreeConfig["config.py"]
    
    UIA --> UIACore["core.py"]
    UIA --> UIAControls["controls.py"]
    UIA --> UIAPatterns["patterns.py"]
    UIA --> UIAEnums["enums.py"]
    UIA --> UIAEvents["events.py"]
    
    Tools --> Notif["notification.py"]
    
    Docs --> README["README.md"]
    Docs --> CLAUDE["CLAUDE.md"]
    Docs --> Security["SECURITY.md"]
    Docs --> Contrib["CONTRIBUTING.md"]
```

**Sources:** [CLAUDE.md:23-40](), [CONTRIBUTING.md:212]()

### Mapping Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementations in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept_Server["MCP Server"]
        Concept_UI["UI Inspector"]
        Concept_Events["OS Event Monitor"]
        Concept_Telemetry["Usage Tracking"]
        Concept_Tool["Toast Notifications"]
    end

    subgraph "Code Entity Space"
        Entity_Server["__main__.py"]
        Entity_Tree["tree/service.py"]
        Entity_WatchDog["watchdog/service.py"]
        Entity_Analytics["analytics.py"]
        Entity_Notif["tools/notification.py"]
    end

    Concept_Server -- "implemented in" --> Entity_Server
    Concept_UI -- "implemented in" --> Entity_Tree
    Concept_Events -- "implemented in" --> Entity_WatchDog
    Concept_Telemetry -- "implemented in" --> Entity_Analytics
    Concept_Tool -- "defined in" --> Entity_Notif
```

**Sources:** [CLAUDE.md:27-39](), [src/windows_mcp/tools/notification.py:12-22]()

---

## Code Quality and Testing

Windows-MCP maintains high standards for code quality through automated linting and a comprehensive testing suite. For detailed standards and setup instructions, see [Code Quality and Testing](#12.2).

### Code Style Summary

| Convention | Standard | Reference |
|-----------|----------|-----------|
| Formatter/Linter | **Ruff** | [CLAUDE.md:43]() |
| Line Length | 100 characters | [CLAUDE.md:43]() |
| Naming | PEP 8 (`snake_case`) | [CLAUDE.md:44]() |
| Type Hints | Required on signatures | [CLAUDE.md:45]() |
| Docstrings | Google-style | [CLAUDE.md:46]() |

**Sources:** [CLAUDE.md:41-47](), [CONTRIBUTING.md:134-172]()

---

## Contributing Guidelines

We welcome contributions from the community. To ensure a smooth process, please follow our established workflows for branching, commits, and pull requests. For the full guide, see [Contributing Guidelines](#12.3).

### Workflow Overview

```mermaid
sequenceDiagram
    participant Dev as Contributor
    participant Git as GitHub Fork
    participant Main as Upstream Main
    
    Dev->>Main: Fork Repository
    Dev->>Dev: Create feature/ branch
    Dev->>Dev: Edit & Test (uv run/pytest)
    Dev->>Dev: Format & Lint (ruff)
    Dev->>Git: Push changes
    Dev->>Main: Open Pull Request
    Main->>Dev: Code Review
    Main->>Main: Merge to Main
```

**Sources:** [CONTRIBUTING.md:80-117](), [CONTRIBUTING.md:241-261]()

---

## Key Development Patterns

### Tool Registration Pattern

Tools are registered using a modular pattern where each tool file (in `tools/`) contains a `register` function that interacts with the FastMCP instance.

```python
# Example from src/windows_mcp/tools/notification.py
def register(mcp, *, get_desktop, get_analytics):
    @mcp.tool(name="Notification", ...)
    @with_analytics(get_analytics(), "Notification-Tool")
    def notification_tool(title: str, message: str, app_id: str, ctx: Context = None):
        return get_desktop().send_notification(title, message, app_id)
```

**Sources:** [src/windows_mcp/tools/notification.py:11-42]()

### Service Lifespan Management

The server entry point manages the lifecycle of core services (Desktop, WatchDog, Analytics) using an async lifespan, ensuring clean startup and shutdown.

**Sources:** [CLAUDE.md:27]()

---

## Security for Developers

When extending Windows-MCP, developers must adhere to the security policy. Many operations are **irreversible** and have **full system access**.

| Risk Level | Tools | Developer Responsibility |
|------------|-------|--------------------------|
| **Critical** | Shell | Ensure inputs are sanitized; no sandboxing exists. |
| **High** | Click, Type, Shortcut | Be aware that `clear=True` in Type overwrites data. |
| **Safe** | Snapshot, Scrape | Ensure sensitive data isn't leaked in screenshots. |

**Sources:** [SECURITY.md:11-28](), [SECURITY.md:94-125]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/__init__.py](src/windows_mcp/__init__.py)
- [src/windows_mcp/desktop/__init__.py](src/windows_mcp/desktop/__init__.py)
- [src/windows_mcp/paths.py](src/windows_mcp/paths.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)
- [src/windows_mcp/tree/__init__.py](src/windows_mcp/tree/__init__.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



This document explains the organization of the Windows-MCP codebase, describing the directory layout, module responsibilities, and how files map to the system's functional components.

For architectural layers and service interactions, see page [3]. For individual component implementations, see pages [4] through [6].

## Project Layout Overview

The Windows-MCP project follows Python packaging standards with a `src/windows_mcp/` package layout. The package contains the MCP server entry point, four core service modules, the UIAutomation wrapper layer, and supporting utilities.

**Top-Level Directory Structure**
```mermaid
graph TD
    ROOT["windows-mcp/"]
    
    subgraph "Configuration Files"
        PYPROJECT["pyproject.toml<br/>Package metadata & dependencies"]
        UVLOCK["uv.lock<br/>Locked dependency versions"]
        MANIFEST["manifest.json<br/>MCP server configuration"]
        DOTENV[".env<br/>Environment variables"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        CLAUDE["CLAUDE.md"]
        LICENSE["LICENSE"]
        SECURITY["SECURITY.md"]
    end
    
    subgraph "Source Package"
        SRC["src/windows_mcp/"]
        MAIN["src/windows_mcp/__main__.py<br/>FastMCP server entry point"]
        PATHS["src/windows_mcp/paths.py<br/>Claude config resolution"]
    end
    
    subgraph "Core Service Modules"
        DESKTOP["src/windows_mcp/desktop/<br/>Desktop orchestration service"]
        TREE["src/windows_mcp/tree/<br/>UI tree traversal service"]
        WATCHDOG["src/windows_mcp/watchdog/<br/>UI event monitoring service"]
        VDM["src/windows_mcp/vdm/<br/>Virtual desktop manager"]
    end
    
    subgraph "UIAutomation Layer"
        UIA["src/windows_mcp/uia/<br/>Windows UIA COM wrapper"]
    end
    
    subgraph "Supporting Modules"
        ANALYTICS["src/windows_mcp/analytics.py<br/>PostHog telemetry"]
        FILESYSTEM["src/windows_mcp/filesystem.py<br/>File operations"]
    end
    
    ROOT --> PYPROJECT
    ROOT --> UVLOCK
    ROOT --> MANIFEST
    ROOT --> DOTENV
    ROOT --> README
    ROOT --> CLAUDE
    ROOT --> LICENSE
    ROOT --> SECURITY
    ROOT --> SRC
    
    SRC --> MAIN
    SRC --> PATHS
    SRC --> DESKTOP
    SRC --> TREE
    SRC --> WATCHDOG
    SRC --> VDM
    SRC --> UIA
    SRC --> ANALYTICS
    SRC --> FILESYSTEM
```

**Sources:** [CLAUDE.md:23-40](), [src/windows_mcp/paths.py:1-14](), [SECURITY.md:1-5]()

## Package Architecture and Module Organization

The codebase is organized into a layered architecture with clear separation between the MCP protocol layer, service layer, UIAutomation wrapper, and Windows APIs.

**Module Directory Structure**
```mermaid
graph TB
    subgraph "src/windows_mcp/"
        MAIN_PY["__main__.py<br/>16 @tool functions<br/>FastMCP server<br/>lifespan management"]
        
        subgraph "desktop/"
            DESKTOP_SERVICE["service.py<br/>Desktop class"]
            DESKTOP_VIEWS["views.py<br/>DesktopState, Window, Size, etc."]
            DESKTOP_SCREENSHOT["screenshot.py<br/>Multi-backend capture"]
        end
        
        subgraph "tree/"
            TREE_SERVICE["service.py<br/>Tree class"]
            TREE_VIEWS["views.py<br/>TreeState, TreeElementNode, etc."]
            TREE_CONFIG["config.py<br/>Control type configurations"]
        end
        
        subgraph "watchdog/"
            WATCHDOG_SERVICE["service.py<br/>WatchDog class"]
        end
        
        subgraph "uia/"
            UIA_CORE["core.py<br/>_AutomationClient singleton"]
            UIA_CONTROLS["controls.py<br/>Control class hierarchy"]
            UIA_PATTERNS["patterns.py<br/>Pattern wrappers"]
            UIA_ENUMS["enums.py<br/>ControlType, PropertyId, etc."]
        end
        
        subgraph "vdm/"
            VDM_CORE["core.py<br/>VirtualDesktopManager"]
        end
        
        ANALYTICS_PY["analytics.py<br/>PostHogAnalytics, @with_analytics"]
        PATHS_PY["paths.py<br/>Claude Desktop path resolver"]
    end
    
    MAIN_PY --> DESKTOP_SERVICE
    MAIN_PY --> WATCHDOG_SERVICE
    MAIN_PY --> ANALYTICS_PY
    
    DESKTOP_SERVICE --> TREE_SERVICE
    DESKTOP_SERVICE --> UIA_CORE
    DESKTOP_SERVICE --> VDM_CORE
    DESKTOP_SERVICE --> DESKTOP_SCREENSHOT
    
    TREE_SERVICE --> UIA_CONTROLS
    TREE_SERVICE --> TREE_CONFIG
    
    WATCHDOG_SERVICE --> UIA_CORE
    
    DESKTOP_SERVICE --> DESKTOP_VIEWS
    TREE_SERVICE --> TREE_VIEWS
    
    UIA_CONTROLS --> UIA_PATTERNS
    UIA_CONTROLS --> UIA_ENUMS
```

**Component Responsibility Table**

| Component | Location | Primary Entities | Purpose |
|-----------|----------|------------------|---------|
| **MCP Server** | `__main__.py` | `mcp` (FastMCP instance), 16 `@tool` decorators | Entry point; registers tools, manages lifespan |
| **Desktop Service** | `desktop/service.py` | `Desktop` class | High-level orchestrator for windows, screenshots, input |
| **Desktop Models** | `desktop/views.py` | `DesktopState`, `Window`, `Browser`, `Size`, `BoundingBox` | Desktop state data structures |
| **Tree Service** | `tree/service.py` | `Tree` class | UI element tree traversal and caching |
| **Tree Models** | `tree/views.py` | `TreeState`, `TreeElementNode`, `ScrollElementNode` | UI tree data structures |
| **WatchDog Service** | `watchdog/service.py` | `WatchDog` class | Background UI focus event monitoring |
| **UIA Core** | `uia/core.py` | `_AutomationClient` singleton | UIAutomation COM API wrapper and raw input |
| **UIA Controls** | `uia/controls.py` | `Control` base class | Control hierarchy and search |
| **VDM** | `vdm/core.py` | `VirtualDesktopManager` class | Windows virtual desktop tracking |
| **Analytics** | `analytics.py` | `PostHogAnalytics`, `@with_analytics` decorator | Telemetry tracking |
| **Path Resolver** | `paths.py` | `get_claude_data_dir`, `is_msix_install` | Detects Claude Desktop installation type |

**Sources:** [CLAUDE.md:23-40](), [src/windows_mcp/paths.py:28-49](), [src/windows_mcp/tools/notification.py:11-23]()

## MCP Server Entry Point

The `__main__.py` file serves as the single entry point for the MCP server, registering all 16 tools and managing the server lifecycle. It uses an async lifespan to initialize the core services.

**Entry Point Structure: `__main__.py`**

| Section | Purpose | Key Entity |
|---------|---------|------------|
| **Lifespan Manager** | Initialize/cleanup services on startup/shutdown | `@asynccontextmanager lifespan()` |
| **FastMCP Instance** | Create server instance | `mcp = FastMCP(name="windows-mcp", ...)` |
| **Tool Registration** | Map LLM requests to Desktop methods | `@mcp.tool` decorators |
| **CLI Handling** | Manage transport modes (stdio, sse, http) | `main()` function |

**Sources:** [CLAUDE.md:27](), [src/windows_mcp/tools/notification.py:12-24]()

## Tool-to-Service Method Mapping

Tools are modularized and registered via a `register` function pattern. Each tool delegates its core logic to the `Desktop` service.

**Tool Delegation Example: Notification Tool**
```mermaid
graph LR
    Tool["Notification Tool<br/>tools/notification.py"]
    Desktop["Desktop Service<br/>desktop/service.py"]
    UIA["Windows OS<br/>via Toast API"]

    Tool -- "notification_tool()" --> Desktop
    Desktop -- "send_notification()" --> UIA
```

**Sources:** [src/windows_mcp/tools/notification.py:12-42](), [CLAUDE.md:27]()

## Path Resolution Subsystem

The `paths.py` module is critical for integration with Claude Desktop, as it handles the virtualization of file paths in MSIX (Microsoft Store) installations versus standard installations.

**Claude Data Directory Resolution Order**
1. **MSIX path**: `%LOCALAPPDATA%\Packages\Claude_*\LocalCache\Roaming\Claude`
2. **Standard path**: `%APPDATA%\Claude`

**Sources:** [src/windows_mcp/paths.py:1-14](), [src/windows_mcp/paths.py:28-49]()

## Data Models and Views

State data structures are defined in `views.py` files within each service module, following a dataclass pattern for immutability and type safety.

**Desktop Views (`desktop/views.py`)**

| Class | Purpose |
|-------|---------|
| `Size` | Dimensions of screens/windows/elements |
| `BoundingBox` | Rectangle coordinates |
| `Status` | Window state flags (focused, responding) |
| `DesktopState` | Complete desktop snapshot including window list and tree state |

**Tree Views (`tree/views.py`)**

| Class | Purpose |
|-------|---------|
| `TreeElementNode` | Interactive UI element metadata |
| `ScrollElementNode` | Scrollable UI element information |
| `TreeState` | UI tree state containing interactive and scrollable nodes |

**Sources:** [CLAUDE.md:29](), [CLAUDE.md:31]()

## Code Entity Mapping: Screenshot Operations

This diagram bridges the natural language concept of "taking a screenshot" to the specific code entities involved.

**Screenshot Execution Flow**

```mermaid
graph TD
    User["User Request"]
    SnapshotTool["Snapshot-Tool<br/>tools/_snapshot_helpers.py"]
    DesktopSvc["Desktop.get_state()<br/>desktop/service.py"]
    ScreenshotMod["screenshot.py<br/>desktop/screenshot.py"]
    Backend["Backend: dxcam, mss, or pillow<br/>WINDOWS_MCP_SCREENSHOT_BACKEND"]

    User --> SnapshotTool
    SnapshotTool --> DesktopSvc
    DesktopSvc --> ScreenshotMod
    ScreenshotMod --> Backend
```

**Sources:** [CLAUDE.md:62-64](), [CLAUDE.md:29]()

## Configuration and Security Files

The repository root contains configuration files that control package metadata, security policies, and AI assistant behavior.

**Key Configuration Files**

| File | Purpose |
|------|---------|
| `pyproject.toml` | Build backend (Hatchling) and runtime dependencies |
| `SECURITY.md` | Critical warnings about direct OS interaction and deployment safety |
| `CLAUDE.md` | Environment variable definitions and development commands |
| `.env` | Local configuration for `API_KEY`, `SANDBOX_ID`, and `MODE` |

**Sources:** [CLAUDE.md:9-21](), [CLAUDE.md:58-66](), [SECURITY.md:7-10]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/windows-mcp-tool-tester/SKILL.md](.claude/skills/windows-mcp-tool-tester/SKILL.md)
- [scripts/benchmark_multi_coordinates.py](scripts/benchmark_multi_coordinates.py)
- [src/windows_mcp/desktop/screenshot.py](src/windows_mcp/desktop/screenshot.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_multi_tools.py](tests/test_multi_tools.py)
- [tests/test_screenshot_capture.py](tests/test_screenshot_capture.py)
- [tests/test_snapshot_display_filter.py](tests/test_snapshot_display_filter.py)
- [tests/test_tree_service.py](tests/test_tree_service.py)
- [tests/test_tree_views.py](tests/test_tree_views.py)

</details>



This page documents the code quality standards, linting configuration, and testing infrastructure used in Windows-MCP. It covers the tools, configurations, and practices that ensure code reliability and maintainability, including specialized testing for multi-monitor setups and coordinate resolution.

## Overview

Windows-MCP maintains code quality through automated tooling and testing practices:

- **Linting**: `ruff` provides fast Python linting and code formatting [pyproject.toml:63-72]().
- **Testing**: `pytest` with async support for unit and integration tests [pyproject.toml:74-76]().
- **Type Safety**: Python 3.13 type hints throughout the codebase [pyproject.toml:11]().
- **Quality Gates**: Pre-configured rules enforced via `pyproject.toml`.

The development workflow emphasizes minimal configuration overhead while maintaining high code quality standards.

**Sources**: [pyproject.toml:11-76]()

## Code Quality Tools

### Ruff Configuration

Ruff serves as the primary linting and formatting tool. It is configured to provide fast, comprehensive code quality checks with minimal setup.

#### Configuration Settings

The ruff configuration is defined in `pyproject.toml`:

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | 100 | Maximum characters per line [pyproject.toml:64]() |
| `target-version` | py313 | Python 3.13 compatibility [pyproject.toml:65]() |
| `select` | E, F, W | Error, Fatal, Warning rules [pyproject.toml:68]() |
| `ignore` | E501 | Allow lines longer than 100 chars [pyproject.toml:69]() |

**Per-File Ignores**: The UIAutomation layer has special exemptions for import-related warnings:
- Files: `src/windows_mcp/uia/*.py`
- Ignored rules: `F403` (wildcard import), `F405` (undefined names from wildcard) [pyproject.toml:72]().

These exemptions are necessary because the `uia` module wraps Windows COM APIs that use extensive wildcard imports for enums and constants.

### Code Standards and Docstrings

The codebase follows standard Python type hinting conventions. Docstrings are required for base classes like `_ScreenshotBackend` to define implementation requirements for subclasses [src/windows_mcp/desktop/screenshot.py:61-71]().

#### Natural Language to Code Entity Mapping: Screenshot Backends

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'DXGI Capture'"]
        B["'Pillow/GDI Capture'"]
        C["'Multi-monitor Support'"]
    end

    subgraph "Code Entity Space"
        A --- D["_DxcamBackend"]
        B --- E["_PillowBackend"]
        C --- F["_ScreenshotBackend.is_available()"]
        
        D -- "priority 10" --> G["screenshot.py"]
        E -- "priority 100" --> G
        F -- "checks Rect" --> G
    end
```

**Sources**: [src/windows_mcp/desktop/screenshot.py:61-184](), [pyproject.toml:63-72]()

## Testing Framework

### Pytest Setup

Windows-MCP uses `pytest` for all testing activities.

#### Pytest Configuration

The configuration in `pyproject.toml` defines the test environment:

| Setting | Value | Purpose |
|---------|-------|---------|
| `testpaths` | tests | Directory containing test files [pyproject.toml:75]() |
| `asyncio_mode` | auto | Automatically detect async tests [pyproject.toml:76]() |

### Test Structure (tests/ directory)

The test suite is organized by module and functionality:

1.  **Core Views**: `test_tree_views.py` validates data models like `BoundingBox` and `TreeState` [tests/test_tree_views.py:11-61]().
2.  **Service Logic**: `test_tree_service.py` tests logic like app name correction (e.g., "Progman" to "Desktop") and bounding box IOU calculations [tests/test_tree_service.py:15-78]().
3.  **Screenshot Infrastructure**: `test_screenshot_capture.py` verifies the backend registry and priority ordering (dxcam > mss > pillow) [tests/test_screenshot_capture.py:44-90]().
4.  **Multi-Monitor Logic**: `test_snapshot_display_filter.py` validates display selection parsing and coordinate filtering [tests/test_snapshot_display_filter.py:26-134]().

### Conftest Fixtures

The `tests/conftest.py` file provides shared fixtures to maintain consistency across tests:
- `sample_bounding_box`: A standard 200x100 box [tests/conftest.py:8-9]().
- `sample_tree_element_node`: A pre-configured `TreeElementNode` for Notepad [tests/conftest.py:18-30]().
- `sample_desktop_state`: A mock environment with active windows and desktops [tests/conftest.py:65-74]().

### Coordinate Resolution Benchmarking

A specialized script `scripts/benchmark_multi_coordinates.py` is used to evaluate the performance of bulk coordinate resolution versus iterative resolution for multi-label tools like `MultiSelect` [scripts/benchmark_multi_coordinates.py:66-72]().

#### Coordinate Resolution Logic Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UI["'Resolve UI Labels'"]
        Perf["'Performance Optimization'"]
    end

    subgraph "Code Entity Space"
        UI --> GCL["Desktop.get_coordinates_from_labels()"]
        Perf --> BNC["benchmark_multi_coordinates.py"]
        
        GCL -- "resolves" --> TS["TreeState.interactive_nodes"]
        BNC -- "measures" --> GCL
    end
```

**Sources**: [scripts/benchmark_multi_coordinates.py:66-90](), [tests/test_multi_tools.py:66-70]()

## Manual Testing Skill

For automated validation of MCP tools, the project includes a Claude Skill: `windows-mcp-tool-tester`.

### Core Principles
- **One tool per invocation**: Focuses on a single tool (e.g., `Click`, `FileSystem`) [.claude/skills/windows-mcp-tool-tester/SKILL.md:21]().
- **Black-box testing**: Derives cases from MCP schemas, not source code [.claude/skills/windows-mcp-tool-tester/SKILL.md:22]().
- **Mandatory verification**: Every state-modifying call must be independently verified (e.g., checking if a file exists after a write) [.claude/skills/windows-mcp-tool-tester/SKILL.md:25]().

**Sources**: [.claude/skills/windows-mcp-tool-tester/SKILL.md:13-31]()

## Running Quality Checks

### Execution Commands

```bash
# Run all tests
pytest

# Run linting
ruff check src/

# Run coordinate benchmarks
python scripts/benchmark_multi_coordinates.py --interactive-count 500
```

### Coverage and Artifacts

Coverage and cache data are excluded from version control via `.gitignore`:
- `.coverage` and `htmlcov/` [.gitignore:43-46]().
- `.pytest_cache/` [.gitignore:51]().

**Sources**: [pyproject.toml:41-76](), [.gitignore:43-51](), [scripts/benchmark_multi_coordinates.py:93-101]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.python-version](.python-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides technical guidelines for developers contributing to the Windows-MCP codebase. It covers the complete contribution workflow: environment setup, branching strategy, code style enforcement with Ruff, testing with pytest, and the pull request submission process. For information about the overall project structure and file organization, see page 12.1 (Project Structure).

Sources: [CONTRIBUTING.md:1-26](), [README.md:480-483]()

## Development Environment Setup

Windows-MCP requires specific development tools and configuration to ensure consistency across contributors and proper integration with Windows automation capabilities.

### Prerequisites and Installation

**Development Environment Components:**

```mermaid
graph TB
    subgraph "System Requirements"
        OS["Windows 7/8/10/11"]
        Python["Python 3.13+"]
        Git["Git"]
    end
    
    subgraph "Package Manager"
        UV["UV Package Manager<br/>Recommended"]
        Pip["pip<br/>Alternative"]
    end
    
    subgraph "Dependencies from pyproject.toml"
        Runtime["Runtime Dependencies<br/>fastmcp>=3.0<br/>comtypes>=1.4.15<br/>pywin32>=311<br/>pillow>=11.2.1<br/>posthog>=7.4.0"]
        Dev["Dev Dependencies<br/>ruff>=0.9.0<br/>pytest>=8.0.0<br/>pytest-asyncio>=0.24.0"]
    end
    
    subgraph "Verification"
        RunServer["uv run main.py --help"]
        RunTests["pytest"]
    end
    
    OS --> Python
    Python --> UV
    Python --> Pip
    
    UV --> Runtime
    UV --> Dev
    
    Runtime --> RunServer
    Dev --> RunTests
```

**System Requirements:**

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| Operating System | Windows 7, 8, 8.1, 10, or 11 | Required for Windows UI Automation API access [CONTRIBUTING.md:43-43]() |
| Python Version | 3.13 or higher | Specified in [.python-version:1-1]() and [CONTRIBUTING.md:44-44]() |
| Package Manager | UV (recommended) | Required for project synchronization [CONTRIBUTING.md:45-45]() |
| Version Control | Git | For repository management [CONTRIBUTING.md:46-46]() |

**Installation Commands:**

| Step | Command | Purpose |
|------|---------|---------|
| 1. Fork | Via GitHub UI | Creates your fork of the repository [CONTRIBUTING.md:51-53]() |
| 2. Clone | `git clone https://github.com/YOUR_USERNAME/Windows-MCP.git` | Downloads repository locally [CONTRIBUTING.md:57-60]() |
| 3. Add Upstream | `git remote add upstream https://github.com/CursorTouch/Windows-MCP.git` | Track original repository [CONTRIBUTING.md:64-66]() |
| 4. Sync | `uv sync` | Install all runtime and dev dependencies [CONTRIBUTING.md:70-72]() |
| 5. Verify | `uv run main.py --help` | Confirm MCP server starts [CONTRIBUTING.md:76-78]() |

Sources: [CONTRIBUTING.md:39-78](), [.python-version:1-1](), [pyproject.toml:21-46]()

## Development Workflow

The project follows a feature branch workflow with specific naming conventions and commit practices.

### Branching Strategy

**Contribution Workflow Diagram:**

```mermaid
graph TB
    Fork["Fork Repository<br/>github.com/CursorTouch/Windows-MCP"]
    Clone["Clone Fork<br/>git clone YOUR_USERNAME/Windows-MCP"]
    AddUpstream["Add Upstream Remote<br/>git remote add upstream"]
    
    Main["Sync main Branch<br/>git fetch upstream<br/>git rebase upstream/main"]
    CreateBranch["Create Feature Branch<br/>git checkout -b BRANCH_NAME"]
    
    EditCode["Edit Code in src/<br/>src/windows_mcp/desktop/service.py<br/>src/windows_mcp/tree/service.py"]
    
    RunRuff["Run Ruff<br/>ruff format .<br/>ruff check ."]
    RunTests["Run Tests<br/>pytest"]
    
    Commit["Commit Changes<br/>git add .<br/>git commit -m 'message'"]
    Push["Push to Fork<br/>git push origin BRANCH_NAME"]
    PR["Create Pull Request<br/>via GitHub UI"]
    
    Fork --> Clone
    Clone --> AddUpstream
    AddUpstream --> Main
    Main --> CreateBranch
    CreateBranch --> EditCode
    EditCode --> RunRuff
    RunRuff --> RunTests
    RunTests --> Commit
    Commit --> Push
    Push --> PR
```

**Branch Naming Conventions:**

All development work should be done in feature branches created from `main` [CONTRIBUTING.md:84-85]():

| Branch Type | Naming Pattern | Example |
|-------------|----------------|---------|
| Features | `feature/add-new-tool` | New MCP tools or functionality [CONTRIBUTING.md:86-86]() |
| Bug Fixes | `fix/issue-description` | Bug fixes and patches [CONTRIBUTING.md:87-87]() |
| Documentation | `docs/update-readme` | Documentation improvements [CONTRIBUTING.md:88-88]() |
| Refactoring | `refactor/component-name` | Code restructuring [CONTRIBUTING.md:89-89]() |

### Commit Message Guidelines

While a strict format isn't enforced, commits should be informative and avoid vague descriptions like "fix bug" [CONTRIBUTING.md:121-132]().

**Good Examples:**
- `Add support for multi-monitor setups in State-Tool` [CONTRIBUTING.md:124-124]()
- `Fix Click-Tool coordinate offset on high DPI displays` [CONTRIBUTING.md:125-125]()
- `Refactor Desktop class to improve error handling` [CONTRIBUTING.md:127-127]()

Sources: [CONTRIBUTING.md:82-132]()

## Code Quality Standards

Windows-MCP uses **Ruff** for both code formatting and linting, configured via [pyproject.toml:63-73]().

### Ruff Configuration

**Code Quality Tools Diagram:**

```mermaid
graph TB
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>[tool.ruff]<br/>[tool.ruff.lint]"]
    end
    
    subgraph "Ruff Commands"
        Format["ruff format .<br/>Applies code formatting"]
        Check["ruff check .<br/>Runs linter checks"]
    end
    
    subgraph "Target Files"
        DesktopPy["src/windows_mcp/desktop/service.py"]
        TreePy["src/windows_mcp/tree/service.py"]
        UIA["src/windows_mcp/uia/*.py<br/>Special rules: F403, F405 ignored"]
        Tests["tests/*.py"]
    end
    
    PyProject --> Format
    PyProject --> Check
    
    Format --> DesktopPy
    Format --> TreePy
    Format --> UIA
    Format --> Tests
    
    Check --> DesktopPy
    Check --> TreePy
    Check --> UIA
    Check --> Tests
```

**Naming Conventions and Style Guidelines:**

| Aspect | Requirement | Source |
|--------|-------------|--------|
| Line length | 100 characters maximum | [CONTRIBUTING.md:139-139]() |
| String quotes | Double quotes | [CONTRIBUTING.md:140-140]() |
| Variable/function names | `snake_case` (PEP 8) | [CONTRIBUTING.md:141-142]() |
| Class names | `PascalCase` | [CONTRIBUTING.md:143-143]() |
| Type hints | Required for all function signatures | [CONTRIBUTING.md:145-145]() |
| Docstrings | Google-style docstrings | [CONTRIBUTING.md:146-146]() |

Sources: [CONTRIBUTING.md:135-184](), [pyproject.toml:63-73]()

## Testing Requirements

Windows-MCP uses **pytest** as its testing framework, configured in [pyproject.toml:74-76](). Contributors must add tests for new features and verify that existing tests pass.

### Test Organization and Execution

**Testing Architecture:**

```mermaid
graph TB
    subgraph "pytest Configuration"
        PyProject["pyproject.toml<br/>[tool.pytest.ini_options]<br/>testpaths = ['tests']<br/>asyncio_mode = 'auto'"]
    end
    
    subgraph "Test Structure"
        TestsDir["tests/<br/>Test directory"]
        UnitTests["Unit Tests<br/>test_desktop.py"]
        Mocks["Mocks<br/>Mock Windows API calls"]
    end
    
    subgraph "Test Targets"
        Desktop["Desktop Service<br/>src/windows_mcp/desktop/service.py"]
        Tree["Tree Service<br/>src/windows_mcp/tree/service.py"]
    end
    
    PyProject --> TestsDir
    TestsDir --> UnitTests
    TestsDir --> Mocks
    
    UnitTests --> Desktop
    UnitTests --> Tree
```

**Test Execution Commands:**

| Command | Purpose |
|---------|---------|
| `pytest` | Run all tests [CONTRIBUTING.md:193-193]() |
| `pytest tests/test_desktop.py` | Run specific test files [CONTRIBUTING.md:199-199]() |
| `pytest --cov=src tests/` | Run with coverage reporting [CONTRIBUTING.md:205-205]() |

**Adding Tests:**
- Create test files in the `tests/` directory matching the module structure [CONTRIBUTING.md:212-212]().
- Write unit tests for individual functions and integration tests for tool workflows [CONTRIBUTING.md:213-214]().
- Mock external dependencies like Windows API calls [CONTRIBUTING.md:216-216]().

Sources: [CONTRIBUTING.md:188-228](), [pyproject.toml:74-76]()

## Pull Request Process

The pull request process involves pre-submission verification and maintainer review.

### Pre-Submission Checklist

Before submitting a pull request, ensure:
- [ ] Code follows the project's style guidelines [CONTRIBUTING.md:234-234]().
- [ ] All tests pass [CONTRIBUTING.md:235-235]().
- [ ] Documentation (README, docstrings) is updated [CONTRIBUTING.md:236-236]().
- [ ] Changes are tested in a safe environment (VM recommended) [CONTRIBUTING.md:238-238]().
- [ ] No sensitive information (API keys) is included [CONTRIBUTING.md:239-239]().

### Submission Workflow

1. **Update Your Branch**: Fetch upstream and rebase on `upstream/main` [CONTRIBUTING.md:245-248]().
2. **Push to Your Fork**: `git push origin feature/your-feature-name` [CONTRIBUTING.md:252-254]().
3. **Create Pull Request**: Use the GitHub UI to select your fork and branch [CONTRIBUTING.md:258-260]().

### CI/CD Pipeline

The project uses GitHub Actions for automated publishing. When a tag starting with `v*` is pushed, the `Release` workflow:
1. Builds the package using `uv build` [.github/workflows/publish.yml:28-28]().
2. Publishes the distribution to PyPI [.github/workflows/publish.yml:30-33]().
3. Creates a GitHub Release with generated notes [.github/workflows/publish.yml:35-38]().

Sources: [CONTRIBUTING.md:232-261](), [.github/workflows/publish.yml:1-39]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/windows-mcp-tool-tester/SKILL.md](.claude/skills/windows-mcp-tool-tester/SKILL.md)
- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This document provides practical examples demonstrating common automation workflows with Windows-MCP. Each example shows how to combine MCP tools to accomplish real-world tasks, following the sense-plan-act pattern where the `Screenshot` or `Snapshot` tools capture context before action tools execute operations.

For tool-specific parameter details and API references, see [MCP Tools Reference](). For understanding the underlying architecture that enables these workflows, see [System Architecture]().

---

## Basic Interaction Patterns

### Single-Tool Operations

The simplest workflows involve individual tools executing isolated operations. These are often used for known system states or scripted sequences.

| Tool | Example Use Case | Typical Parameters |
|------|-----------------|-------------------|
| `Wait` | Delay between actions | `duration: 2.0` |
| `Move` | Hover over element | `loc: [500, 300]` |
| `Shortcut` | Copy selected text | `shortcut: "ctrl+c"` |
| `PowerShell` | Query system info | `command: "Get-Process"` |

**Example: Opening Start Menu and Launching Calculator**

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Shortcut as "Shortcut-Tool"
    participant Wait as "Wait-Tool"
    participant Type as "Type-Tool"
    
    LLM->>Shortcut: shortcut(shortcut="win")
    Note over Shortcut: Opens Start Menu
    Shortcut-->>LLM: Success
    
    LLM->>Wait: wait(duration=0.5)
    Note over Wait: Allow menu to render
    Wait-->>LLM: Success
    
    LLM->>Type: type(text="calculator", press_enter=True)
    Note over Type: Search and Launch
    Type-->>LLM: Success
```

**Workflow**: `Shortcut` → `Wait` → `Type`

This pattern demonstrates sequential tool invocation without complex state capture, suitable for standard OS navigation.

**Sources**: [manifest.json:107-108](), [manifest.json:113-115](), [manifest.json:95-97]()

---

### State-Driven Interactions

Most automation workflows follow the **sense-plan-act cycle** where `Snapshot` or `Screenshot` provides coordinates and context.

```mermaid
graph TB
    subgraph "Sense Phase"
        StateCapture["Snapshot/Screenshot<br/>Tools"]
        Vision["Vision (Screenshot)<br/>Image Data"]
        UITree["UI Element Tree<br/>SemanticNode Hierarchy"]
        AppList["Application List<br/>Window Management"]
    end
    
    subgraph "Plan Phase"
        LLMAnalysis["LLM Analysis"]
        CoordExtract["Extract Coordinates<br/>or Labels"]
        ActionSelect["Select Action Tool"]
    end
    
    subgraph "Act Phase"
        ClickTool["Click"]
        TypeTool["Type"]
        ScrollTool["Scroll"]
        MoveTool["Move"]
    end
    
    StateCapture --> Vision
    StateCapture --> UITree
    StateCapture --> AppList
    
    Vision --> LLMAnalysis
    UITree --> LLMAnalysis
    AppList --> LLMAnalysis
    
    LLMAnalysis --> CoordExtract
    LLMAnalysis --> ActionSelect
    
    CoordExtract --> ClickTool
    CoordExtract --> TypeTool
    CoordExtract --> ScrollTool
    CoordExtract --> MoveTool
    
    ActionSelect --> ClickTool
    ActionSelect --> TypeTool
    ActionSelect --> ScrollTool
    ActionSelect --> MoveTool
```

**Example: Clicking a Browser "Submit" Button**

1. **Sense**: Call `Snapshot(use_vision=True)` to capture desktop state with screenshot and element tree.
2. **Plan**: LLM identifies button element with label `id_42` or coordinates `[850, 420]` from the `interactive_nodes` list.
3. **Act**: Call `Click(loc=[850, 420], button="left", clicks=1)`.

The `Snapshot` tool returns structured data including:
- `interactive_nodes`: Clickable elements with labels and coordinates.
- `informative_nodes`: Text content for context.
- `scrollable_nodes`: Scrollable regions.
- `screenshot`: Base64-encoded image (when `use_vision=True`).

**Sources**: [manifest.json:87-89](), [manifest.json:91-93]()

---

## Browser Automation Workflows

### Standard Web Scraping

The `Scrape` tool performs lightweight HTTP requests for web content extraction without needing a visible browser window.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Scrape as "Scrape-Tool"
    participant HTTP as "HTTP Request"
    participant Markdown as "Markdownify"
    
    LLM->>Scrape: scrape(url="https://example.com")
    Scrape->>HTTP: requests.get(url)
    HTTP-->>Scrape: HTML Response
    Scrape->>Markdown: Convert to Markdown
    Markdown-->>Scrape: Cleaned Text
    Scrape-->>LLM: Markdown Content + Metadata
```

**Use Case: Extracting Product Information**

```
1. scrape(url="https://store.example.com/product/123")
   → Returns: Product title, price, description in markdown.
2. Parse extracted data for relevant fields.
```

**When HTTP Fails**: Some sites block automated requests. In such cases:
1. Use `App(mode="launch")` to open a browser.
2. Call `Scrape(use_dom=True)` to extract content from the active browser tab's DOM.

**Sources**: [manifest.json:121-123](), [README.md:67-69]()

---

### DOM-Mode Browser Automation

For precise browser control, use `Snapshot` with `use_dom=True` to focus exclusively on web page content, filtering out browser UI elements (tabs, address bar).

```mermaid
graph TB
    subgraph "Browser Window State"
        BrowserUI["Browser Chrome<br/>(Tabs, URL Bar)"]
        WebContent["Web Page Content<br/>(DOM Elements)"]
    end
    
    subgraph "Snapshot(use_dom=False)"
        AllElements["Full UI Tree"]
        BrowserUI --> AllElements
        WebContent --> AllElements
    end
    
    subgraph "Snapshot(use_dom=True)"
        DOMFilter["SemanticNode Filtering"]
        WebContent --> DOMFilter
        BrowserUI -.->|Filtered| DOMFilter
    end
```

**Example: Form Submission Workflow**

| Step | Tool Call | Purpose |
|------|-----------|---------|
| 1 | `App(mode="switch", name="Chrome")` | Focus browser window |
| 2 | `Snapshot(use_dom=True)` | Capture web page elements only |
| 3 | `Type(label="first_name_id", text="John")` | Enter name using element ID |
| 4 | `Click(label="submit_id")` | Click "Submit" button |

**Key Benefit**: `use_dom=True` filters out browser chrome, providing cleaner element trees. This reduces token usage and improves LLM accuracy by removing irrelevant UI elements.

**Sources**: [README.md:67-69](), [manifest.json:87-89]()

---

## Multi-Application Workflows

### File Management Scenario

**Use Case**: Search for a file, open it, and save to another location.

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant App as "App-Tool"
    participant Snapshot as "Snapshot-Tool"
    participant Click as "Click-Tool"
    participant Type as "Type-Tool"
    participant FS as "FileSystem-Tool"
    
    LLM->>FS: FileSystem(mode="search", pattern="report.xlsx")
    FS-->>LLM: Returns path: C:\Docs\report.xlsx
    
    LLM->>App: App(mode="launch", name="C:\Docs\report.xlsx")
    Note over App: Opens Excel
    
    LLM->>Snapshot: Snapshot(use_vision=True)
    Note over Snapshot: Identify Save button
    
    LLM->>Click: Click(label="save_btn_id")
    Note over Click: Trigger save dialog
```

**Workflow Breakdown**:
1. **Find File**: Use `FileSystem` search mode for speed.
2. **Launch Application**: Use `App` launch mode.
3. **Navigate Interface**: Call `Snapshot` to get interactive element IDs.
4. **Action**: Use `Click` or `Type` using those IDs.

**Sources**: [manifest.json:79-81](), [manifest.json:71-73](), [manifest.json:87-89]()

---

## Multi-Operation Tools for Efficiency

To reduce LLM round-trips and latency, use `MultiSelect` and `MultiEdit` for batch operations.

### Batch Data Entry

**Scenario**: Filling out a multi-field profile form.

```mermaid
graph LR
    subgraph "Standard Loop"
        S1[Type Field 1] --> S2[Type Field 2]
        S2 --> S3[Type Field 3]
    end
    
    subgraph "MultiEdit Optimization"
        ME[MultiEdit Tool]
        ME -->|Batch 1| F1[Field 1: Name]
        ME -->|Batch 2| F2[Field 2: Email]
        ME -->|Batch 3| F3[Field 3: Phone]
    end
```

**Example Tool Call**:
```json
{
  "tool": "MultiEdit",
  "arguments": {
    "edits": [
      {"label": "name_id", "text": "Alice"},
      {"label": "email_id", "text": "alice@example.com"},
      {"label": "phone_id", "text": "555-0199"}
    ]
  }
}
```

**Sources**: [manifest.json:117-119](), [README.md:64-66]()

---

## Testing and QA Automation

### UI Regression Testing

**Scenario**: Verify that a form validation error appears correctly.

```mermaid
sequenceDiagram
    participant Test as "Test Script"
    participant Snapshot as "Snapshot-Tool"
    participant Click as "Click-Tool"
    participant Type as "Type-Tool"
    
    Test->>Type: Type invalid email
    Test->>Click: Click "Submit"
    
    Test->>Snapshot: Snapshot(use_vision=False)
    Snapshot-->>Test: UI Tree
    
    Note over Test: Check informative_nodes for<br/>"Invalid email format" text
```

**Verification Pattern**:
1. Perform action (e.g., `Click` submit).
2. Call `Snapshot(use_vision=False)` (faster than vision mode).
3. Search `informative_nodes` in the returned state for the expected error message string.

**Sources**: [manifest.json:87-89](), [.claude/skills/windows-mcp-tool-tester/SKILL.md:25-26]()

---

## Workflow Optimization Strategies

### Minimizing State Captures

**Anti-Pattern**: Calling `Snapshot()` after every single action. This increases latency (0.2s - 0.9s per call).

**Optimized Pattern**: Batch actions using labels or coordinates obtained from a single `Snapshot`.

```
✅ Efficient:
1. Snapshot()  # Get all element IDs
2. Click(label="id_1")
3. Type(label="id_2", text="data")
4. Click(label="id_3")
5. Snapshot()  # Final verification
```

**Sources**: [README.md:64-66](), [manifest.json:87-89]()

### Vision vs. Non-Vision Mode Selection

The `use_vision` parameter in `Snapshot` controls screenshot inclusion.

| Mode | Use Case | Performance |
|------|----------|-------------|
| `use_vision=False` | Text-based UI, coordinate lookup via tree | Fast (Structural Path) |
| `use_vision=True` | Visual verification, non-standard UI components | Slower (Visual Path) |

**Sources**: [manifest.json:87-89](), [manifest.json:83-85]()

---

## PowerShell Integration for System Operations

The `PowerShell` tool provides a "fast path" for tasks that don't require UI interaction.

| Task | PowerShell Command |
|------|---------------|
| List Files | `ls -Path C:\Users` |
| Kill Process | `Stop-Process -Name "Notepad"` |
| Read File | `Get-Content config.json` |
| Check Network | `Test-NetConnection -Port 80` |

**Sources**: [manifest.json:75-77](), [.claude/skills/windows-mcp-tool-tester/SKILL.md:138-140]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [manifest.json](manifest.json)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)
- [src/windows_mcp/tree/service.py](src/windows_mcp/tree/service.py)
- [src/windows_mcp/uia/core.py](src/windows_mcp/uia/core.py)
- [uv.lock](uv.lock)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used within the Windows-MCP project. It is intended to help onboarding engineers navigate the intersection of the Model Context Protocol (MCP) and the Windows UI Automation (UIA) framework.

## Core Concepts

### Model Context Protocol (MCP)
The architectural standard that enables AI models (LLMs) to interact with external tools and data sources. In this codebase, the server implementation uses the `FastMCP` framework [src/windows_mcp/__main__.py:3-3]() to expose Windows OS capabilities as structured tools.

### UI Automation (UIA)
The Microsoft framework used to provide programmatic access to UI elements on the Windows desktop. The codebase wraps the native COM-based `IUIAutomation` interface [src/windows_mcp/uia/core.py:71-74]() to enable discovery and interaction with applications.

### Single-Threaded Apartment (STA)
A COM threading model where all calls to a component must occur on the same thread that initialized it. The `Tree` service processes windows sequentially [src/windows_mcp/tree/service.py:138-145]() to avoid deadlocks caused by cross-apartment marshaling when interacting with UIA.

---

## Technical Terms & Code Entities

### Analytics Decorator (`@with_analytics`)
A Python decorator used to wrap MCP tool functions. it captures anonymized telemetry (tool name and success/failure) via PostHog [src/windows_mcp/analytics.py:7-7](). It is applied to tools during registration [src/windows_mcp/tools/notification.py:23-23]().

### Automation Client (`_AutomationClient`)
A singleton class that manages the lifecycle of the `IUIAutomation` COM object. It performs `CoInitialize` and retrieves the `RawViewWalker` used for tree traversal [src/windows_mcp/uia/core.py:52-77]().

### Bounding Box (`BoundingBox`)
A data structure representing the rectangular area of a UI element (top, left, bottom, right, width, height) [src/windows_mcp/tree/views.py:4-4](). It is used for coordinate resolution during mouse actions like `Click` or `Move`.

### Cache Request (`CacheRequestFactory`)
A utility to optimize UIA performance by pre-fetching multiple properties and patterns in a single COM round-trip [src/windows_mcp/tree/cache_utils.py:5-5](). This significantly reduces the latency of building the UI tree.

### Desktop Service (`Desktop`)
The high-level orchestrator class that serves as the primary interface for all MCP tools. It manages window state, input simulation, and coordinates with the `Tree` service [src/windows_mcp/desktop/service.py:83-83]().

### DOM Mode (`use_dom`)
A specialized state-capture mode that focuses on web content within browsers (Chrome, Edge, Firefox). When enabled, the `Tree` service extracts the internal document structure, filtering out browser chrome (address bars, tabs) for cleaner LLM context [src/windows_mcp/tree/service.py:56-70]().

### Semantic Node (`SemanticNode`)
A hierarchical representation of the UI that prunes "structural" or "informative" noise (like container panes) to provide the LLM with a cleaner, action-oriented view of interactive elements [src/windows_mcp/tree/views.py:4-4]().

### WatchDog
A background service that monitors Windows OS events, specifically focus changes. It triggers callbacks to update the internal `Tree` state when a user or the agent switches active windows [src/windows_mcp/watchdog/service.py:85-85]().

---

## System Mappings

### Natural Language to Code Entity Space
The following diagram illustrates how high-level system concepts map to specific classes and files within the codebase.

**System Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["UI Interaction"]
        B["State Capture"]
        C["Background Monitoring"]
        D["System Integration"]
    end

    subgraph "Code Entity Space"
        A1["Desktop Class"]
        A2["uia/controls.py"]
        B1["Tree Service"]
        B2["TreeState Model"]
        C1["WatchDog Service"]
        D1["FastMCP Instance"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    D --> D1
```
**Sources:** [src/windows_mcp/desktop/service.py:83-83](), [src/windows_mcp/tree/service.py:43-43](), [src/windows_mcp/watchdog/service.py:85-85](), [src/windows_mcp/__main__.py:111-111]().

### Tool Execution Flow
This diagram shows the path from an MCP Tool request (Natural Language Space) to the underlying Windows API calls (Code Entity Space).

**Tool Flow Mapping**
```mermaid
sequenceDiagram
    participant LLM as "MCP Client (Claude)"
    participant Tool as "tools/snapshot.py"
    participant Service as "desktop/service.py"
    participant UIA as "uia/core.py"
    participant WinAPI as "Windows OS (COM)"

    LLM->>Tool: Call "Snapshot"
    Tool->>Service: desktop.get_state()
    Service->>UIA: _AutomationClient.instance()
    UIA->>WinAPI: IUIAutomation::GetRootElement()
    WinAPI-->>UIA: Raw Element Pointer
    UIA-->>Service: Control Object
    Service-->>Tool: TreeState Data
    Tool-->>LLM: JSON/Image Response
```
**Sources:** [src/windows_mcp/tools/snapshot.py:1-20](), [src/windows_mcp/desktop/service.py:83-100](), [src/windows_mcp/uia/core.py:52-77]().

---

## Environment Variables Reference

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ANONYMIZED_TELEMETRY` | `true` | Toggles PostHog analytics tracking [src/windows_mcp/__main__.py:92-93](). |
| `WINDOWS_MCP_DEBUG` | `false` | Enables verbose logging for troubleshooting [src/windows_mcp/config.py:2-2](). |
| `WINDOWS_MCP_PROFILE_SNAPSHOT` | `false` | Enables per-stage timing logs for tree capture [src/windows_mcp/tree/service.py:21-23](). |
| `WINDOWS_MCP_SCREENSHOT_BACKEND` | `auto` | Selects the capture engine (DXGI, MSS, or Pillow) [manifest.json:54-60](). |

**Sources:** [src/windows_mcp/__main__.py:92-109](), [src/windows_mcp/tree/service.py:21-23](), [manifest.json:30-37]().