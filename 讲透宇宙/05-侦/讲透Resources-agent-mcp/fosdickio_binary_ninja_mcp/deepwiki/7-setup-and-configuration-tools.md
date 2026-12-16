<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 7 Setup and Configuration Tools · fetched 2026-11-16 -->

# Setup and Configuration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)
- [scripts/setup_claude_desktop.py](scripts/setup_claude_desktop.py)

</details>



This document describes the automated and manual tools for configuring MCP clients to work with Binary Ninja MCP. These tools handle virtual environment creation, Python executable detection, and injection of MCP server entries into client configuration files across multiple platforms.

For details on the Binary Ninja plugin initialization and server startup, see [Plugin Components](#6). For troubleshooting setup issues, see [Troubleshooting](#10).

## Overview

The Binary Ninja MCP system provides two primary setup mechanisms:

1. **Automatic Setup** (`auto_setup.py`) - Runs when the plugin loads, silently configuring detected MCP clients
2. **CLI Installer** (`mcp_client_installer.py`) - Standalone script for manual installation, uninstallation, and configuration management

Both tools share common functionality for Python environment detection, virtual environment creation, and client configuration. They support seven MCP clients across Windows, macOS, and Linux platforms.

**Sources:** [plugin/utils/auto_setup.py:1-183](), [scripts/mcp_client_installer.py:1-234]()

## Setup Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        PluginLoad["Plugin Load<br/>(__init__.py)"]
        CLIInvoke["CLI Invocation<br/>(--install flag)"]
    end
    
    subgraph "Setup Modules"
        AutoSetup["auto_setup.py<br/>install_mcp_clients()"]
        Installer["mcp_client_installer.py<br/>install_mcp_servers()"]
    end
    
    subgraph "Shared Utilities"
        PythonDetect["python_detection.py<br/>get_python_executable()<br/>create_venv_with_system_python()<br/>copy_python_env()"]
    end
    
    subgraph "Configuration Targets"
        ConfigTargets["_targets() / _config_targets()<br/>Platform-specific paths"]
    end
    
    subgraph "Virtual Environment"
        VenvCreate["Create .venv/<br/>Install requirements.txt"]
        VenvPython["Get venv Python path<br/>_venv_python()"]
    end
    
    subgraph "Config Writing"
        ReadConfigs["Read existing configs<br/>(JSON)"]
        InjectEntry["Inject mcpServers entry<br/>binary_ninja_mcp"]
        WriteConfigs["Write updated configs"]
        Sentinel["Write .mcp_auto_setup_done"]
    end
    
    PluginLoad --> AutoSetup
    CLIInvoke --> Installer
    
    AutoSetup --> ConfigTargets
    Installer --> ConfigTargets
    
    AutoSetup --> PythonDetect
    Installer --> PythonDetect
    
    PythonDetect --> VenvCreate
    VenvCreate --> VenvPython
    
    ConfigTargets --> ReadConfigs
    VenvPython --> InjectEntry
    ReadConfigs --> InjectEntry
    InjectEntry --> WriteConfigs
    WriteConfigs --> Sentinel
    
    style AutoSetup fill:#f9f9f9
    style Installer fill:#f9f9f9
    style PythonDetect fill:#f0f0f0
```

**Sources:** [plugin/utils/auto_setup.py:88-183](), [scripts/mcp_client_installer.py:117-194]()

## Configuration Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Setup Tool"
    participant Sentinel as "Sentinel File"
    participant Detect as "Client Detection"
    participant Venv as "Virtual Environment"
    participant Config as "Client Configs"
    
    User->>Tool: Trigger setup
    Tool->>Sentinel: Check .mcp_auto_setup_done
    
    alt Sentinel exists
        Sentinel-->>Tool: exists
        Tool->>Config: Verify install exists
        alt Already installed
            Config-->>Tool: Found binary_ninja_mcp
            Tool-->>User: Skip setup (already done)
        else Not installed
            Config-->>Tool: Not found
            Note over Tool: Continue setup
        end
    end
    
    Tool->>Detect: Get platform targets
    Detect-->>Tool: Config paths per client
    
    Tool->>Venv: ensure_local_venv()
    Venv->>Venv: create_venv_with_system_python()
    Venv-->>Tool: Python executable path
    
    loop For each detected client
        Tool->>Config: Read config file
        Config-->>Tool: Existing JSON
        Tool->>Tool: Inject mcpServers entry
        Tool->>Config: Write updated JSON
        Config-->>Tool: Success
    end
    
    Tool->>Sentinel: Write sentinel file
    Tool-->>User: Setup complete
```

**Sources:** [plugin/utils/auto_setup.py:88-183](), [scripts/mcp_client_installer.py:117-194]()

## Automatic Setup System

The `auto_setup.py` module runs automatically when the Binary Ninja plugin loads. It performs one-time configuration of detected MCP clients.

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `install_mcp_clients()` | [plugin/utils/auto_setup.py:88-183]() | Main entry point; configures all detected clients |
| `_ensure_local_venv()` | [plugin/utils/auto_setup.py:35-49]() | Creates and returns path to `.venv` Python executable |
| `_targets()` | [plugin/utils/auto_setup.py:51-86]() | Returns platform-specific config paths for supported clients |
| `_repo_root()` | [plugin/utils/auto_setup.py:8-10]() | Calculates plugin repository root directory |
| `_sentinel_path()` | [plugin/utils/auto_setup.py:17-18]() | Returns path to `.mcp_auto_setup_done` marker file |

### Sentinel-Based Execution

The auto-setup uses a sentinel file to prevent redundant configuration:

1. Checks for `.mcp_auto_setup_done` at repository root
2. If sentinel exists, verifies at least one client has `binary_ninja_mcp` entry
3. If no installations found despite sentinel, proceeds with setup
4. Creates sentinel only after successful modification of at least one config

**Sources:** [plugin/utils/auto_setup.py:94-114]()

### Configuration Injection

For each detected client, the tool:

1. Reads existing configuration JSON or creates empty dict
2. Ensures `mcpServers` object exists
3. Handles legacy `binary_ninja_mcp_max` key by copying to `binary_ninja_mcp`
4. Injects server configuration with command, args, timeout, and environment
5. Writes JSON back with 2-space indentation

**Sources:** [plugin/utils/auto_setup.py:127-172]()

## CLI Installer

The `mcp_client_installer.py` script provides manual control over MCP client configuration.

### Command-Line Interface

```bash
# Install MCP server entries
python scripts/mcp_client_installer.py --install

# Uninstall MCP server entries
python scripts/mcp_client_installer.py --uninstall

# Print generic config for unsupported clients
python scripts/mcp_client_installer.py --config

# Reduce output verbosity
python scripts/mcp_client_installer.py --install --quiet
```

**Sources:** [scripts/mcp_client_installer.py:196-230]()

### Install vs Uninstall Behavior

**Install Mode:**
- Creates virtual environment if missing
- Reads existing configs or creates new ones
- Preserves existing environment variables
- Injects `binary_ninja_mcp` server entry
- Creates config directories if needed

**Uninstall Mode:**
- Removes `binary_ninja_mcp` entry from configs
- Removes `.mcp_auto_setup_done` sentinel
- Skips configs that don't have the entry
- Preserves other MCP servers in config

**Sources:** [scripts/mcp_client_installer.py:117-194]()

## Supported MCP Clients

The following table shows supported clients and their configuration file locations:

| Client | Windows | macOS | Linux |
|--------|---------|-------|-------|
| **Cline** | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json` | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| **Roo Code** | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\mcp_settings.json` | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json` | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json` |
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | `~/Library/Application Support/Claude/claude_desktop_config.json` | Not supported |
| **Cursor** | `~\.cursor\mcp.json` | `~/.cursor/mcp.json` | `~/.cursor/mcp.json` |
| **Windsurf** | `~\.codeium\windsurf\mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` |
| **Claude Code** | `~\.claude.json` | `~/.claude.json` | `~/.claude.json` |
| **LM Studio** | `~\.lmstudio\mcp.json` | `~/.lmstudio/mcp.json` | `~/.lmstudio/mcp.json` |

**Sources:** [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-114]()

## Configuration Structure

The tools inject the following structure into each client's `mcpServers` object:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": [
        "/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "PYTHONPATH": "/path/to/binary/ninja",
        "BN_ENTERPRISE_SERVER": "...",
        "BN_DISABLE_USER_SETTINGS": "..."
      }
    }
  }
}
```

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `command` | string | Path to virtual environment Python executable |
| `args` | array | Arguments passed to Python; contains bridge script path |
| `timeout` | integer | MCP server timeout in seconds (1800 = 30 minutes) |
| `disabled` | boolean | Whether server is enabled; always `false` |
| `env` | object | Optional environment variables for Binary Ninja Python API |

**Sources:** [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

## Python Environment Management

```mermaid
graph TB
    subgraph "Environment Detection"
        GetPython["get_python_executable()"]
        CheckBinja["Check if Binary Ninja Python"]
        FindSystem["Find system Python >= 3.10"]
    end
    
    subgraph "Virtual Environment Creation"
        VenvDir[".venv directory<br/>at repo root"]
        CreateVenv["create_venv_with_system_python()"]
        InstallDeps["Install requirements.txt"]
    end
    
    subgraph "Platform-Specific Paths"
        Windows["Windows:<br/>.venv/Scripts/python.exe"]
        Unix["macOS/Linux:<br/>.venv/bin/python3"]
    end
    
    subgraph "Environment Variables"
        CopyEnv["copy_python_env()"]
        PythonPath["PYTHONPATH"]
        BNVars["BN_* variables"]
    end
    
    GetPython --> CheckBinja
    CheckBinja -->|Is Binary Ninja| FindSystem
    CheckBinja -->|Not Binary Ninja| VenvDir
    FindSystem --> CreateVenv
    
    CreateVenv --> VenvDir
    VenvDir --> InstallDeps
    InstallDeps --> Windows
    InstallDeps --> Unix
    
    CopyEnv --> PythonPath
    CopyEnv --> BNVars
    
    Windows --> CopyEnv
    Unix --> CopyEnv
    
    style VenvDir fill:#f9f9f9
    style CreateVenv fill:#f9f9f9
```

**Sources:** [plugin/utils/auto_setup.py:35-49](), [scripts/mcp_client_installer.py:45-54]()

### Virtual Environment Creation

The setup tools create a dedicated virtual environment at `.venv` in the repository root:

1. **Detect Python:** Uses `get_python_executable()` to find system Python >= 3.10
2. **Avoid Binary Ninja Python:** On Windows, always uses real `python.exe`, not `binaryninja.exe`
3. **Create Venv:** Calls `create_venv_with_system_python()`
4. **Install Dependencies:** Installs packages from `bridge/requirements.txt`
5. **Return Path:** Returns platform-specific path to venv Python

**Sources:** [plugin/utils/auto_setup.py:35-49](), [scripts/mcp_client_installer.py:45-54]()

### Environment Variable Propagation

The `copy_python_env()` function extracts Binary Ninja-specific environment variables and includes them in the MCP server configuration:

- `PYTHONPATH` - Binary Ninja Python API location
- `BN_ENTERPRISE_SERVER` - Enterprise server URL
- `BN_DISABLE_USER_SETTINGS` - User settings flag
- Other `BN_*` variables

This ensures the MCP bridge has access to the Binary Ninja Python API even when running in an isolated virtual environment.

**Sources:** [plugin/utils/auto_setup.py:121](), [scripts/mcp_client_installer.py:167-168]()

## Legacy Setup Scripts

### setup_claude_desktop.py

The `setup_claude_desktop.py` script is a legacy, macOS-specific setup tool for Claude Desktop. It remains for backward compatibility but is superseded by the unified auto-setup and CLI installer.

**Key Differences:**
- macOS only (checks `platform.system() == "Darwin"`)
- Claude Desktop specific configuration
- Manual venv creation with fallback strategies
- Does not use shared utilities from `python_detection.py`

**Sources:** [scripts/setup_claude_desktop.py:1-162]()

## Configuration Verification

Both setup tools provide feedback on configuration status:

### Auto-Setup (Silent)
- Runs silently in plugin context
- Returns count of modified configs
- Creates sentinel on success
- Best-effort; skips failures without notification

### CLI Installer (Verbose)
- Prints status for each client
- Shows config file paths
- Warns about custom Python environment variables
- Prints generic config if no clients detected

**Example Output:**
```
Installed Cline MCP server (restart required)
  Config: /home/user/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
Installed Claude Desktop MCP server (restart required)
  Config: /home/user/Library/Application Support/Claude/claude_desktop_config.json
```

**Sources:** [scripts/mcp_client_installer.py:185-192]()

---

