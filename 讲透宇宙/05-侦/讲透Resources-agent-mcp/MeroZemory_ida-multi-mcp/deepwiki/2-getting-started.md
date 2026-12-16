<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides a high-level overview of the installation and initial setup process for ida-multi-mcp. It covers the essential steps to get the system operational and verify that all components are working correctly.

For detailed installation instructions including platform-specific commands and troubleshooting, see [Installation](#2.1). For a step-by-step walkthrough of your first analysis session, see [Quick Start Guide](#2.2). For configuring specific MCP clients, see [Client Configuration](#2.3).

## Overview

Getting started with ida-multi-mcp involves three phases:

1. **Package Installation** — Install the Python package for both your terminal environment and IDA Pro's Python interpreter
2. **Component Deployment** — Run the `--install` command to deploy the IDA plugin and configure MCP clients
3. **Verification** — Confirm that IDA instances register correctly and MCP clients can communicate with the server

The installation process automates most configuration, but understanding the underlying components helps troubleshooting and customization.

Sources: [README.md:40-124](), [docs/installation.md:1-35]()

## Prerequisites

| Requirement | Minimum Version | Recommended |
|------------|----------------|-------------|
| Python | 3.11 | 3.11+ |
| IDA Pro | 8.3 | 9.0 |
| pip | Any recent version | Latest |

**Critical: Python Version Matching**

IDA Pro bundles or links its own Python interpreter, which often differs from your system Python. The ida-multi-mcp package must be importable from IDA's Python environment. For example:
- macOS: System Python 3.14, IDA uses Homebrew Python 3.11
- Windows: System Python 3.13, IDA uses bundled Python 3.12

The plugin loader [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() searches common installation paths, but installing for IDA's specific Python version ensures reliability.

Sources: [README.md:36-39](), [docs/installation.md:9-24]()

## Installation Workflow

### Installation Component Architecture

```mermaid
graph TB
    subgraph UserTerminal["User Terminal Environment"]
        PipxInstall["pipx install / pip install"]
        CliCmd["ida-multi-mcp CLI<br/>(--install, --list, --serve)"]
    end
    
    subgraph IDAEnvironment["IDA Pro Python Environment"]
        IDAInstall["python3.11 -m pip install --user"]
        PackageImport["import ida_multi_mcp.plugin"]
    end
    
    subgraph DeploymentTarget["Deployment Targets"]
        PluginLoader["~/.idapro/plugins/<br/>ida_multi_mcp.py"]
        Registry["~/.ida-mcp/<br/>instances.json"]
        MCPConfigs["MCP Client Configs<br/>(20+ clients)"]
    end
    
    subgraph InstallProcess["cmd_install() Flow"]
        CheckPackage["Check package availability<br/>import ida_multi_mcp"]
        CopyLoader["Copy/symlink loader<br/>ida_multi_mcp_loader.py"]
        AutoConfigure["install_mcp_servers()<br/>Auto-configure clients"]
    end
    
    PipxInstall --> CliCmd
    IDAInstall --> PackageImport
    
    CliCmd --> CheckPackage
    CheckPackage --> CopyLoader
    CopyLoader --> PluginLoader
    CopyLoader --> AutoConfigure
    AutoConfigure --> MCPConfigs
    
    PackageImport -.->|"Required for<br/>IDA plugin load"| PluginLoader
    
    PluginLoader -.->|"Writes on<br/>registration"| Registry
    
    style CheckPackage fill:#f9f9f9
    style CopyLoader fill:#f9f9f9
    style AutoConfigure fill:#f9f9f9
```

**Installation Process Mapping**

The `ida-multi-mcp --install` command executes [cmd_install()]() at [src/ida_multi_mcp/__main__.py:808-876]():

1. **Package Verification** — Imports `ida_multi_mcp` to confirm package availability
2. **Plugin Deployment** — Copies [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() to IDA's plugins directory via [_get_ida_plugins_dir()]() at [src/ida_multi_mcp/__main__.py:783-806]()
3. **Client Auto-Configuration** — Calls [install_mcp_servers()]() at [src/ida_multi_mcp/__main__.py:145-734]() to configure 20+ MCP clients

Sources: [src/ida_multi_mcp/__main__.py:808-876](), [src/ida_multi_mcp/__main__.py:145-734](), [README.md:40-124]()

### Platform-Specific Installation Paths

| Platform | IDA Plugins Directory | Registry Location | MCP Client Configs |
|----------|----------------------|-------------------|-------------------|
| macOS | `~/.idapro/plugins/` | `~/.ida-mcp/` | `~/Library/Application Support/Claude/`, `~/.cursor/`, etc. |
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\` | `%USERPROFILE%\.ida-mcp\` | `%APPDATA%\Claude\`, `%USERPROFILE%\.cursor\`, etc. |
| Linux | `~/.idapro/plugins/` | `~/.ida-mcp/` | `~/.config/Code/`, `~/.cursor/`, etc. |

The [_get_ida_plugins_dir()]() function at [src/ida_multi_mcp/__main__.py:783-806]() detects the correct path per platform.

Sources: [src/ida_multi_mcp/__main__.py:783-806](), [README.md:326-345]()

### Installation Command Reference

```bash
# Check prerequisites
python --version  # Should be 3.11+

# macOS: Install for both terminal and IDA Python
pipx install git+https://github.com/MeroZemory/ida-multi-mcp.git
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git

# Windows: Install for system Python
python -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# Deploy plugin and configure clients
ida-multi-mcp --install
```

For detailed platform-specific instructions and troubleshooting, see [Installation](#2.1).

Sources: [README.md:54-109](), [docs/installation.md:83-174]()

## Component Deployment Details

### Plugin Loader Mechanism

The installer copies [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() to IDA's plugins directory as `ida_multi_mcp.py`. This loader file:

1. Imports `ida_multi_mcp.plugin` from the installed package
2. IDA's `PLUGIN_FIX` flag causes auto-loading on startup
3. The plugin registers the instance via the `InstanceRegistry`

The loader searches 15+ installation paths to find the package, supporting pip `--user`, pipx, Homebrew, and other installation methods.

Sources: [src/ida_multi_mcp/__main__.py:822-863]()

### MCP Client Auto-Configuration

The [install_mcp_servers()]() function at [src/ida_multi_mcp/__main__.py:145-734]() auto-configures detected MCP clients by:

1. Detecting client config files (platform-specific paths at [src/ida_multi_mcp/__main__.py:156-560]())
2. Reading existing JSON/TOML configs
3. Injecting the ida-multi-mcp server entry via [generate_mcp_config()]() at [src/ida_multi_mcp/__main__.py:119-133]()
4. Atomic file replacement using [_replace_or_overwrite_file()]() at [src/ida_multi_mcp/__main__.py:21-62]()

**Supported Clients** (see [src/ida_multi_mcp/__main__.py:156-560]()):
- Claude Code, Claude Desktop, Cursor, Windsurf, VS Code, Zed
- Cline, Roo Code, Kilo Code extensions
- 20+ additional clients (LM Studio, Warp, Amazon Q, etc.)

Sources: [src/ida_multi_mcp/__main__.py:145-734](), [README.md:151-160]()

## Verification Workflow

### First-Run Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant IDA["IDA Pro Process"]
    participant Loader["ida_multi_mcp.py<br/>(Plugin Loader)"]
    participant Plugin["MultiMCP class<br/>(plugin/plugin.py)"]
    participant Registry["InstanceRegistry<br/>(~/.ida-mcp/instances.json)"]
    participant CLI["ida-multi-mcp --list"]
    
    User->>IDA: Open IDA with binary
    IDA->>Loader: Load plugin (PLUGIN_FIX)
    Loader->>Plugin: Import and initialize
    Plugin->>Plugin: Generate instance_id<br/>hash(pid:port:idb_path)
    Plugin->>Plugin: Start HTTP server<br/>port=0 (OS-assigned)
    Plugin->>Registry: register_instance()<br/>{id, pid, port, binary_path}
    Registry-->>Plugin: Registration confirmed
    Plugin->>IDA: Print to console:<br/>"Registered as instance 'k7m2'"
    
    User->>CLI: ida-multi-mcp --list
    CLI->>Registry: list_instances()
    Registry-->>CLI: {k7m2: {binary_name, port, ...}}
    CLI-->>User: Display registered instances
```

**Verification Steps**

1. **Check CLI Availability**
   ```bash
   ida-multi-mcp --config
   ```
   Should print valid MCP configuration JSON. Calls [cmd_config()]() at [src/ida_multi_mcp/__main__.py:921-924]().

2. **Verify Plugin Deployment**
   ```bash
   # macOS/Linux
   ls -l ~/.idapro/plugins/ida_multi_mcp.py
   
   # Windows
   dir "%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"
   ```
   The loader file should exist.

3. **Check IDA Registration**
   - Open IDA Pro with any binary
   - Look for console message: `[ida-multi-mcp] Registered as instance 'xxxx'`
   - Run `ida-multi-mcp --list` to see the registered instance

4. **Test MCP Client Connection**
   - Restart your MCP client (Claude, Cursor, etc.)
   - Call the `list_instances()` tool
   - Should return at least one instance

Sources: [README.md:189-232](), [docs/installation.md:186-239]()

### Verification Command Outputs

**`ida-multi-mcp --list` Output Example**

The [cmd_list()]() function at [src/ida_multi_mcp/__main__.py:762-780]() queries the `InstanceRegistry` and displays:

```
Registered IDA instances (2):

  k7m2
    Binary: malware.exe
    Path: C:/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345

  px3a
    Binary: dropper.dll
    Path: C:/samples/dropper.dll
    Arch: x86_64
    Port: 49153
    PID: 12346
```

Sources: [src/ida_multi_mcp/__main__.py:762-780](), [README.md:204-232]()

## First Usage

Once verification completes, you can begin analysis. The Quick Start workflow:

1. Open one or more IDA Pro instances with binaries
2. Note the `instance_id` from `ida-multi-mcp --list` or the IDA console
3. In your MCP client, call IDA tools with the `instance_id` parameter

**Example Tool Call**

All 71+ IDA tools require the `instance_id` parameter to specify which IDA instance to target:

```python
# Example: Decompile a function in instance k7m2
decompile(instance_id="k7m2", addr="0x401000")

# Example: List functions in instance px3a
list_funcs(instance_id="px3a", limit=50)
```

For a detailed walkthrough of common analysis tasks, see [Quick Start Guide](#2.2).

Sources: [README.md:189-246](), [README.md:234-246]()

## Troubleshooting Quick Reference

| Symptom | Likely Cause | Fix Reference |
|---------|--------------|---------------|
| `No module named 'ida_multi_mcp'` in IDA | Python version mismatch | [Installation](#2.1) - Python version section |
| `No IDA instances registered` | Plugin not loaded or IDA not running | Verify plugin deployment, check IDA console |
| `ida-multi-mcp: command not found` | CLI not in PATH | Use `python -m ida_multi_mcp` instead |
| MCP client shows `Status: failed` | Wrong Python in config | [Client Configuration](#2.3) |

The [install_mcp_servers()]() function at [src/ida_multi_mcp/__main__.py:145-734]() handles most configuration automatically, but manual edits may be needed for edge cases.

For comprehensive troubleshooting including error messages and remediation playbooks, see [Troubleshooting](#3.4).

Sources: [README.md:372-460](), [docs/installation.md:263-291]()

## Next Steps

After successful installation and verification:

1. **Explore Available Tools** — See [Available Tools](#3.2) for the complete catalog of 71+ IDA tools
2. **Learn Multi-Instance Workflows** — See [Working with Multiple IDA Instances](#3.1) for cross-binary analysis patterns
3. **Understand Instance Lifecycle** — See [Instance Lifecycle](#4.4) for how instances register, expire, and are cleaned up
4. **CLI Command Reference** — See [CLI Commands](#3.3) for `--serve`, `--list`, `--config`, `--uninstall`

The [serve()]() function in [src/ida_multi_mcp/server.py]() is the core MCP server entry point, automatically invoked when an MCP client spawns the process.

Sources: [README.md:248-283](), [README.md:284-321]()

---

