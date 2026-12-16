<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)

</details>



This page provides step-by-step instructions for installing the Binary Ninja MCP plugin and configuring it to work with supported MCP clients. The installation process consists of installing the plugin itself, setting up a Python virtual environment, and configuring one or more MCP clients to communicate with the Binary Ninja MCP server.

For architectural details about how these components interact, see [Architecture Deep Dive](#3). For reference documentation on the MCP bridge tools, see [MCP Bridge Reference](#4).

## Overview

The installation process involves three main steps:

1. **Prerequisites**: Ensure Binary Ninja, Python 3.12+, and at least one MCP client are installed
2. **Plugin Installation**: Install via Binary Ninja Plugin Manager or manually
3. **Client Configuration**: Automatic setup for supported clients or manual configuration
4. **Server Startup**: Launch the MCP server and verify connectivity

The system includes automated setup utilities that detect installed MCP clients and configure them automatically, minimizing manual configuration steps.

## Prerequisites

Before installing Binary Ninja MCP, ensure the following software is installed:

| Requirement | Version | Notes |
|------------|---------|-------|
| Binary Ninja | Any current version | Commercial or Personal license |
| Python | 3.12 or higher | System Python for virtual environment creation |
| MCP Client | Latest version | At least one from supported list below |

### Supported MCP Clients

The following MCP clients support automatic configuration:

1. **Cline** (recommended for VS Code users)
2. **Roo Code** 
3. **Claude Desktop** (recommended for standalone use)
4. **Cursor**
5. **Windsurf**
6. **Claude Code**
7. **LM Studio**

**Important**: Install your chosen MCP client(s) *before* installing the Binary Ninja MCP plugin to enable automatic configuration. If you install an MCP client after the plugin, you may need to reinstall the plugin or run the manual setup script.

**Sources**: [README.md:27-46]()

## Installing the Plugin

Binary Ninja MCP can be installed through the Plugin Manager or manually. Both methods trigger automatic setup of detected MCP clients.

### Via Binary Ninja Plugin Manager

The recommended installation method is through Binary Ninja's built-in Plugin Manager:

1. Open Binary Ninja
2. Navigate to `Plugins > Manage Plugins`
3. Search for "Binary Ninja MCP"
4. Click `Install`
5. Restart Binary Ninja when prompted

The Plugin Manager installation automatically:
- Downloads the plugin to Binary Ninja's plugin directory
- Creates a Python virtual environment at `.venv`
- Installs Python dependencies from `bridge/requirements.txt`
- Detects and configures installed MCP clients
- Creates a sentinel file `.mcp_auto_setup_done` to prevent redundant setup

### Manual Installation

To install manually, clone or download the repository to Binary Ninja's plugin directory:

```bash
# On macOS
cd ~/Library/Application\ Support/Binary\ Ninja/plugins/
git clone https://github.com/fosdickio/binary_ninja_mcp

# On Linux
cd ~/.binaryninja/plugins/
git clone https://github.com/fosdickio/binary_ninja_mcp

# On Windows
cd %APPDATA%\Binary Ninja\plugins\
git clone https://github.com/fosdickio/binary_ninja_mcp
```

After manual installation, restart Binary Ninja. The plugin will automatically execute the setup process on first load.

### Installation Flow

```mermaid
graph TD
    User["User initiates<br/>installation"]
    PluginMgr["Binary Ninja<br/>Plugin Manager"]
    ManualCopy["Manual git clone<br/>to plugin directory"]
    
    PluginInit["plugin/__init__.py<br/>BinaryNinjaMCP class"]
    AutoSetup["auto_setup.install_mcp_clients()"]
    
    CheckSentinel["Check .mcp_auto_setup_done"]
    DetectClients["Detect installed clients<br/>via _targets()"]
    CreateVenv["create_venv_with_system_python()<br/>creates .venv"]
    InstallDeps["pip install -r<br/>bridge/requirements.txt"]
    InjectConfigs["Inject mcpServers entry<br/>into client configs"]
    WriteSentinel["Write .mcp_auto_setup_done"]
    
    User --> |"Option 1"| PluginMgr
    User --> |"Option 2"| ManualCopy
    
    PluginMgr --> PluginInit
    ManualCopy --> PluginInit
    
    PluginInit --> AutoSetup
    AutoSetup --> CheckSentinel
    CheckSentinel --> |"Not found"| DetectClients
    CheckSentinel --> |"Found"| End["Setup complete"]
    
    DetectClients --> CreateVenv
    CreateVenv --> InstallDeps
    InstallDeps --> InjectConfigs
    InjectConfigs --> WriteSentinel
    WriteSentinel --> End
```

**Diagram**: Installation and auto-setup flow showing the path from user action through plugin initialization to configured MCP clients.

**Sources**: [README.md:33-62](), [plugin/utils/auto_setup.py:88-182]()

## Configuring MCP Clients

Binary Ninja MCP uses an automated configuration system that detects installed MCP clients and injects the necessary server configuration. For unsupported clients, manual configuration is available.

### Automatic Configuration

The automatic setup process is handled by the `install_mcp_clients()` function, which:

1. Detects the operating system (Windows, macOS, Linux)
2. Searches for known MCP client configuration directories
3. Creates or updates client configuration files with the `binary_ninja_mcp` server entry
4. Uses the virtual environment Python interpreter for launching the bridge

The configuration entry includes:

| Field | Value | Purpose |
|-------|-------|---------|
| `command` | `.venv/bin/python3` (Unix)<br/>`.venv/Scripts/python.exe` (Windows) | Python interpreter in virtual environment |
| `args` | `["bridge/binja_mcp_bridge.py"]` | Path to MCP bridge script |
| `timeout` | `1800` | 30-minute timeout for bridge operations |
| `disabled` | `false` | Server enabled by default |
| `env` | Platform-specific variables | Python path and environment variables |

### Configuration File Locations

```mermaid
graph TD
    Platform{"Operating System"}
    
    Windows["Windows"]
    macOS["macOS"]
    Linux["Linux"]
    
    Platform --> Windows
    Platform --> macOS
    Platform --> Linux
    
    Windows --> ClineWin["Cline<br/>%APPDATA%/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
    Windows --> ClaudeWin["Claude Desktop<br/>%APPDATA%/Claude/<br/>claude_desktop_config.json"]
    Windows --> CursorWin["Cursor<br/>~/.cursor/<br/>mcp.json"]
    
    macOS --> ClineMac["Cline<br/>~/Library/Application Support/Code/<br/>User/globalStorage/saoudrizwan.claude-dev/<br/>settings/cline_mcp_settings.json"]
    macOS --> ClaudeMac["Claude Desktop<br/>~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
    macOS --> CursorMac["Cursor<br/>~/.cursor/<br/>mcp.json"]
    
    Linux --> ClineLinux["Cline<br/>~/.config/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
    Linux --> CursorLinux["Cursor<br/>~/.cursor/<br/>mcp.json"]
```

**Diagram**: Platform-specific configuration file paths used by `_targets()` function to locate and update MCP client configurations.

**Sources**: [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-114]()

### Manual Configuration

If automatic setup fails or for unsupported MCP clients, use the standalone installer script:

```bash
# From the plugin directory
cd ~/Library/Application\ Support/Binary\ Ninja/plugins/binary_ninja_mcp

# Install configuration for all detected clients
python scripts/mcp_client_installer.py --install

# Uninstall configuration from all clients
python scripts/mcp_client_installer.py --uninstall

# Print generic configuration template
python scripts/mcp_client_installer.py --config
```

For completely unsupported clients, manually add this configuration to the client's MCP settings file:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/ABSOLUTE/PATH/TO/.venv/bin/python3",
      "args": [
        "/ABSOLUTE/PATH/TO/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

Replace `/ABSOLUTE/PATH/TO` with the actual path to the plugin directory. The command must point to the Python interpreter inside the `.venv` directory, not Binary Ninja's embedded Python.

**Sources**: [README.md:63-91](), [scripts/mcp_client_installer.py:60-73]()

### Virtual Environment Setup

The plugin creates an isolated Python virtual environment to avoid dependency conflicts with Binary Ninja's embedded Python:

```mermaid
graph LR
    SystemPython["System Python 3.12+<br/>get_python_executable()"]
    CreateVenv["python -m venv<br/>.venv directory"]
    InstallReqs["pip install<br/>bridge/requirements.txt"]
    VenvPython[".venv/bin/python3<br/>Isolated interpreter"]
    BridgeScript["bridge/binja_mcp_bridge.py<br/>FastMCP server"]
    
    SystemPython --> |"create_venv_with_system_python()"| CreateVenv
    CreateVenv --> InstallReqs
    InstallReqs --> VenvPython
    VenvPython --> |"Executes"| BridgeScript
    
    subgraph ".venv Contents"
        VenvPython
        FastMCP["fastmcp package"]
        HTTPx["httpx package"]
        OtherDeps["Other dependencies"]
    end
```

**Diagram**: Virtual environment creation flow managed by `create_venv_with_system_python()` from [plugin/utils/python_detection.py]().

The virtual environment approach ensures:
- MCP bridge dependencies (FastMCP, httpx) are isolated
- Binary Ninja's embedded Python is not modified
- MCP clients can communicate with the bridge via standard stdio
- Windows compatibility (Binary Ninja's embedded interpreter launcher causes stdio issues)

**Sources**: [plugin/utils/auto_setup.py:35-48](), [scripts/mcp_client_installer.py:45-54]()

## Starting the Server

The MCP server starts automatically when Binary Ninja launches if the plugin is installed. Manual control is available through plugin commands and a UI status indicator.

### Automatic Startup

The plugin attempts to start the HTTP server on initialization:

1. Binary Ninja loads the plugin from `plugin.json`
2. `BinaryNinjaMCP.__init__()` instantiates the plugin class
3. `MCPServer` instance is created and `server.start()` is called
4. HTTP server binds to `localhost:9009`
5. Status indicator appears in the bottom-left corner of the UI

If port 9009 is already in use, the server will fail to start. Check the Binary Ninja log console for error messages.

### Manual Server Control

Two plugin commands provide manual control:

| Command | Action | Location |
|---------|--------|----------|
| `Start MCP Server` | Starts the HTTP server on `localhost:9009` | `Plugins > Start MCP Server` |
| `Stop MCP Server` | Stops the HTTP server and closes all connections | `Plugins > Stop MCP Server` |

These commands are registered via `PluginCommand.register()` in the plugin initialization.

### Status Indicator

A visual status indicator appears in Binary Ninja's status bar (bottom-left corner):

| Indicator | Meaning |
|-----------|---------|
| 🟢 Green dot | Server is running and accepting connections |
| 🔴 Red dot | Server is stopped or failed to start |

The indicator is implemented as a `QPushButton` widget that updates every 500ms via a `QTimer`. Clicking the indicator toggles the server on/off.

```mermaid
graph TD
    PluginInit["BinaryNinjaMCP.__init__()"]
    CreateServer["MCPServer instance<br/>localhost:9009"]
    StartServer["server.start()<br/>Daemon thread"]
    
    CreateButton["QPushButton<br/>status indicator"]
    IndicatorTimer["QTimer<br/>500ms interval"]
    UpdateStatus["_update_indicator_button()<br/>Check server.is_running()"]
    
    BVMonitorTimer["QTimer<br/>1000ms interval"]
    DiscoverBinaries["_discover_open_binaries()<br/>Register BinaryViews"]
    
    PluginInit --> CreateServer
    PluginInit --> CreateButton
    PluginInit --> StartServer
    
    CreateButton --> IndicatorTimer
    IndicatorTimer --> UpdateStatus
    UpdateStatus --> |"Update text and color"| CreateButton
    
    StartServer --> BVMonitorTimer
    BVMonitorTimer --> DiscoverBinaries
```

**Diagram**: Server lifecycle and UI integration showing the components from `plugin/__init__.py` that manage server state and visual feedback.

**Sources**: [plugin/__init__.py:1-200]() (entire file)

### Verifying the Connection

To verify the server is running and accepting connections:

1. Check the status indicator in Binary Ninja's UI (should be green 🟢)
2. Open a terminal and test the health endpoint:

```bash
curl http://localhost:9009/health
```

Expected response:
```json
{"status": "OK"}
```

3. Check the Binary Ninja log console for startup messages
4. In your MCP client, attempt to list available tools - you should see 64 tools from the `binary_ninja_mcp` server

If the connection fails:
- Verify port 9009 is not in use by another application
- Check that the virtual environment was created successfully
- Ensure the MCP client configuration points to the correct Python interpreter
- Review the Binary Ninja console log for error messages

For detailed troubleshooting, see [Troubleshooting](#10).

**Sources**: [README.md:92-97]()

## Configuration Reference

### MCP Server Entry Structure

The complete structure of the MCP server configuration entry:

```json
{
  "binary_ninja_mcp": {
    "command": "/path/to/.venv/bin/python3",
    "args": [
      "/path/to/bridge/binja_mcp_bridge.py"
    ],
    "timeout": 1800,
    "disabled": false,
    "env": {
      "PYTHONPATH": "/path/to/binary/ninja",
      "BN_DISABLE_AUTO_UPDATE": "1"
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `command` | string | Absolute path to virtual environment Python interpreter |
| `args` | array | Command-line arguments - path to bridge script |
| `timeout` | integer | Maximum seconds for bridge operations (default 1800) |
| `disabled` | boolean | Whether the server is disabled (default false) |
| `env` | object | Optional environment variables passed to the bridge process |

The `env` object is populated by `copy_python_env()` and may include Binary Ninja-specific paths and Python environment variables required for the bridge to locate Binary Ninja's API modules.

**Sources**: [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

### Sentinel File

The `.mcp_auto_setup_done` sentinel file prevents redundant auto-setup on every Binary Ninja launch:

- **Location**: Plugin root directory
- **Content**: Single line containing `"ok"`
- **Purpose**: Marks successful completion of automatic configuration
- **Removal**: Deleted by `--uninstall` flag to allow re-running setup

The sentinel check in `install_mcp_clients()` includes logic to proceed with setup if the sentinel exists but no client actually has the `binary_ninja_mcp` server configured, handling edge cases where the sentinel was created but configuration failed.

**Sources**: [plugin/utils/auto_setup.py:94-114](), [scripts/mcp_client_installer.py:214-224]()

---

