<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 10 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/__init__.py](plugin/__init__.py)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)

</details>



This document provides solutions to common issues encountered when installing, configuring, or using Binary Ninja MCP. It covers three main areas: server connection problems, client configuration issues, and Python environment errors.

For information about initial installation and setup, see [Installation and Setup](#2). For details on the auto-setup system internals, see [Auto-Setup System](#7.1).

---

## Overview

The Binary Ninja MCP system has several potential failure points across its three-tier architecture. Issues can arise at the plugin level (server startup), the bridge level (MCP client configuration), or the environment level (Python interpreter and dependencies). This page systematically addresses each category.

**Sources:** [README.md:27-91](), [plugin/__init__.py:1-692](), [plugin/utils/auto_setup.py:1-183]()

---

## Common Diagnostic Steps

Before diving into specific issues, these general diagnostic steps apply to most problems:

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1. Check Logs | Open Binary Ninja's log console (`View > Log`) | Look for `MCP` prefixed messages |
| 2. Verify Status | Look for status button in bottom-left corner | Should show `🟢 MCP: Running` or `🔴 MCP: Stopped` |
| 3. Check Port | Test `http://localhost:9009/binaries` in browser | Should return JSON list of open binaries |
| 4. Verify Binary Loaded | Ensure a binary file is open in Binary Ninja | Required for server to start |
| 5. Check Sentinel | Look for `.mcp_auto_setup_done` in plugin directory | Indicates auto-setup completed |

**Sources:** [plugin/__init__.py:162-268](), [plugin/__init__.py:46-52]()

---

## Server Startup Troubleshooting Flow

```mermaid
flowchart TD
    Start["User starts MCP server"]
    CheckBV{"BinaryView<br/>active?"}
    ShowNoBV["_show_no_bv_popup()<br/>plugin/__init__.py:109-130"]
    CheckRunning{"self.server.server<br/>exists?"}
    AlreadyRunning["Log 'already running'<br/>plugin/__init__.py:24-36"]
    SetCurrentView["self.server.binary_ops.current_view = bv<br/>plugin/__init__.py:37"]
    RegisterView["binary_ops.register_view(bv)<br/>plugin/__init__.py:39"]
    CallStart["self.server.start()<br/>plugin/__init__.py:42"]
    StartSuccess{"Server started<br/>successfully?"}
    SetIndicator["_set_status_indicator(True)<br/>plugin/__init__.py:48"]
    ShowSuccess["Show success popup<br/>plugin/__init__.py:49-52"]
    LogError["Log error<br/>plugin/__init__.py:54"]
    ShowError["Show error popup<br/>plugin/__init__.py:55"]
    
    Start --> CheckBV
    CheckBV -->|No| ShowNoBV
    CheckBV -->|Yes| CheckRunning
    CheckRunning -->|Yes| AlreadyRunning
    CheckRunning -->|No| SetCurrentView
    SetCurrentView --> RegisterView
    RegisterView --> CallStart
    CallStart --> StartSuccess
    StartSuccess -->|Yes| SetIndicator
    SetIndicator --> ShowSuccess
    StartSuccess -->|No| LogError
    LogError --> ShowError
```

**Sources:** [plugin/__init__.py:16-56]()

---

## 10.1 Server Connection Issues

### Server Won't Start - No BinaryView Active

**Symptom:** Clicking the status button or using the menu command shows "No BinaryView is active, please open a binary first".

**Cause:** The MCP server requires an active BinaryView to function. The check occurs at [plugin/__init__.py:18-23]().

**Solution:**
1. Open a binary file in Binary Ninja (`File > Open`)
2. Wait for initial analysis to complete
3. Click the status button again or use `Plugins > MCP Server > Start MCP Server`

The requirement is enforced by the `_can_start` predicate at [plugin/__init__.py:661-662]().

**Sources:** [plugin/__init__.py:16-23](), [plugin/__init__.py:109-130](), [plugin/__init__.py:661-662]()

---

### Server Won't Start - Port Already in Use

**Symptom:** Server fails to start with an error about the port being unavailable.

**Cause:** Another process is listening on port 9009 (the default MCP server port).

**Solution:**

**Option 1 - Stop Conflicting Process:**
```bash
# On Linux/macOS:
lsof -i :9009
kill <PID>

# On Windows:
netstat -ano | findstr :9009
taskkill /PID <PID> /F
```

**Option 2 - Change Port (Not Currently Supported):**
The port is hardcoded in the `Config` class. To change it, you would need to modify the configuration system (see [Development and Contributing](#9) for extension guidance).

**Sources:** [README.md:95-96]()

---

### Server Shows "Already Running" But Can't Connect

**Symptom:** Status indicator shows `🟢 MCP: Running`, but HTTP requests to `localhost:9009` fail.

**Cause:** The server thread may have crashed while the `self.server.server` reference remains set, or the server is listening but the BinaryView became invalid.

**Diagnostic Flow:**

```mermaid
flowchart TD
    Issue["Server shows running<br/>but unreachable"]
    CheckRef["Check self.server.server<br/>plugin/__init__.py:24"]
    RefExists{"Reference<br/>exists?"}
    CheckPort["Test http://localhost:9009/binaries<br/>in browser"]
    PortResponds{"Port<br/>responds?"}
    BVIssue["BinaryView invalid<br/>or closed"]
    ThreadCrash["Server thread crashed<br/>but ref not cleared"]
    StopStart["Stop and restart server"]
    CheckBVList["Check /binaries endpoint<br/>for active binary"]
    SelectBinary["Use /selectBinary endpoint<br/>or select_binary tool"]
    
    Issue --> CheckRef
    CheckRef --> RefExists
    RefExists -->|Yes| CheckPort
    RefExists -->|No| StopStart
    CheckPort --> PortResponds
    PortResponds -->|No| ThreadCrash
    PortResponds -->|Yes| CheckBVList
    ThreadCrash --> StopStart
    CheckBVList --> BVIssue
    BVIssue --> SelectBinary
```

**Solution:**
1. Stop the server: Click status button or use `Plugins > MCP Server > Stop MCP Server`
2. Verify the port is free: `curl http://localhost:9009/binaries` should fail
3. Ensure a binary is loaded and analyzed
4. Start the server again

The server status check is at [plugin/__init__.py:24-36](), and the stop logic clears the reference at [plugin/__init__.py:57-73]().

**Sources:** [plugin/__init__.py:24-36](), [plugin/__init__.py:57-73](), [plugin/__init__.py:654-658]()

---

### Status Indicator Doesn't Appear

**Symptom:** The MCP status button doesn't appear in the Binary Ninja status bar.

**Cause:** The UI context may not be initialized yet, or the indicator creation failed.

**Solution:**

The plugin uses multiple strategies to ensure the indicator appears:

1. **Immediate Creation:** [plugin/__init__.py:611-613]()
2. **Delayed Retries:** [plugin/__init__.py:354-358]()
3. **Indicator Watcher Timer:** [plugin/__init__.py:292-332]()
4. **UI Event Triggers:** [plugin/__init__.py:541-606]()

If the indicator still doesn't appear after 2-3 seconds:

1. Restart Binary Ninja
2. Check the log for UI-related errors: `grep -i "mcp max ui" ~/.binaryninja/binaryninjaui.log`
3. Verify that `binaryninjaui` module is available (required for GUI features)

The indicator is created in [plugin/__init__.py:162-268]() and positioned at status bar index 1 at [plugin/__init__.py:253-259]().

**Sources:** [plugin/__init__.py:162-268](), [plugin/__init__.py:292-332](), [plugin/__init__.py:335-361]()

---

### Auto-Start Not Triggering

**Symptom:** Opening a binary doesn't automatically start the MCP server.

**Cause:** The `_mcp_user_stopped` flag is set, suppressing auto-start after a manual stop.

**Mechanism:**

```mermaid
flowchart TD
    OpenBinary["Binary opened"]
    UINotif["UIContextNotification<br/>OnViewChange or OnAfterOpenFile"]
    CheckFlag{"_mcp_user_stopped<br/>flag set?"}
    Suppress["Log 'autostart suppressed'<br/>plugin/__init__.py:88"]
    TryStart["_try_autostart_for_bv(bv)<br/>plugin/__init__.py:83-92"]
    CheckRunning{"Server already<br/>running?"}
    CallStartServer["plugin.start_server(bv)<br/>plugin/__init__.py:90"]
    ClearFlag["_mcp_user_stopped = False<br/>plugin/__init__.py:44"]
    
    OpenBinary --> UINotif
    UINotif --> CheckFlag
    CheckFlag -->|Yes| Suppress
    CheckFlag -->|No| TryStart
    TryStart --> CheckRunning
    CheckRunning -->|No| CallStartServer
    CallStartServer --> ClearFlag
    CheckRunning -->|Yes| ClearFlag
```

**Solution:**
1. Manually start the server once using the status button or menu command
2. This clears the suppression flag at [plugin/__init__.py:43-44]()
3. Auto-start will resume on subsequent binary opens

The suppression logic is at [plugin/__init__.py:83-92]().

**Sources:** [plugin/__init__.py:6-8](), [plugin/__init__.py:43-44](), [plugin/__init__.py:64-65](), [plugin/__init__.py:83-92]()

---

## 10.2 Client Configuration Problems

### Auto-Setup Didn't Run

**Symptom:** MCP client doesn't show `binary_ninja_mcp` server option.

**Cause:** Auto-setup may have been skipped due to sentinel file existence, or the client was installed after the plugin.

**Diagnostic Steps:**

| Check | Location | Action |
|-------|----------|--------|
| Sentinel File | `<plugin_dir>/.mcp_auto_setup_done` | Delete to force re-run |
| Virtual Environment | `<plugin_dir>/.venv/` | Must exist with dependencies |
| Client Config | See table below | Check for `mcpServers.binary_ninja_mcp` |

**Client Configuration Paths:**

```mermaid
graph TB
    subgraph Windows
        W_Cline["Cline<br/>%APPDATA%/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
        W_Roo["Roo Code<br/>%APPDATA%/Code/User/globalStorage/<br/>rooveterinaryinc.roo-cline/settings/<br/>mcp_settings.json"]
        W_Claude["Claude Desktop<br/>%APPDATA%/Claude/<br/>claude_desktop_config.json"]
        W_Cursor["Cursor<br/>~/.cursor/mcp.json"]
        W_Windsurf["Windsurf<br/>~/.codeium/windsurf/mcp_config.json"]
    end
    
    subgraph macOS
        M_Cline["Cline<br/>~/Library/Application Support/Code/<br/>User/globalStorage/saoudrizwan.claude-dev/<br/>settings/cline_mcp_settings.json"]
        M_Claude["Claude Desktop<br/>~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
        M_Cursor["Cursor<br/>~/.cursor/mcp.json"]
    end
    
    subgraph Linux
        L_Cline["Cline<br/>~/.config/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
        L_Cursor["Cursor<br/>~/.cursor/mcp.json"]
    end
```

**Solution 1 - Re-run Auto-Setup:**

```bash
cd "<Binary Ninja plugins directory>/repositories/community/plugins/fosdickio_binary_ninja_mcp"
rm .mcp_auto_setup_done
# Restart Binary Ninja - auto-setup runs on plugin load
```

The sentinel check is at [plugin/utils/auto_setup.py:94-114]().

**Solution 2 - Manual Setup:**

```bash
python scripts/mcp_client_installer.py --install
```

This invokes the standalone installer at [scripts/mcp_client_installer.py]().

**Sources:** [plugin/utils/auto_setup.py:51-86](), [plugin/utils/auto_setup.py:88-182](), [README.md:64-73]()

---

### Configuration File Corrupted or Invalid

**Symptom:** MCP client fails to start or shows configuration errors.

**Cause:** The JSON configuration file is malformed, has syntax errors, or contains invalid values.

**Diagnostic:**

```bash
# Test JSON validity
python -m json.tool < path/to/config.json
```

If the file is corrupted, the auto-setup logic handles this defensively at [plugin/utils/auto_setup.py:134-139]() by catching exceptions and skipping the client.

**Solution:**

**Option 1 - Let Auto-Setup Recreate:**
```bash
# Back up existing config
cp path/to/config.json path/to/config.json.bak

# Delete or fix the file, then delete sentinel
cd "<plugin_directory>"
rm .mcp_auto_setup_done

# Restart Binary Ninja to trigger auto-setup
```

**Option 2 - Manual Repair:**

The expected structure is:
```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": ["/path/to/binja_mcp_bridge.py"],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "DYLD_LIBRARY_PATH": "...",
        "BN_DISABLE_USER_PLUGINS": "..."
      }
    }
  }
}
```

The structure is created at [plugin/utils/auto_setup.py:158-164]().

**Sources:** [plugin/utils/auto_setup.py:134-139](), [plugin/utils/auto_setup.py:141-164](), [README.md:77-88]()

---

### Wrong Python Interpreter Path

**Symptom:** MCP client shows error about Python not found or module import failures.

**Cause:** The `command` field in the config points to an incorrect Python interpreter.

**Expected Values:**

| Platform | Expected Path |
|----------|--------------|
| Windows | `<plugin_dir>/.venv/Scripts/python.exe` |
| macOS/Linux | `<plugin_dir>/.venv/bin/python3` |

The paths are computed at [plugin/utils/auto_setup.py:25-33]():

```python
def _venv_python() -> str:
    d = _venv_dir()
    if sys.platform == "win32":
        py = os.path.join(d, "Scripts", "python.exe")
        return py
    return os.path.join(d, "bin", "python3")
```

**Solution:**

1. Verify the virtual environment exists: `ls <plugin_dir>/.venv/`
2. Check the Python executable: `<plugin_dir>/.venv/bin/python3 --version` (or `Scripts\python.exe --version` on Windows)
3. If missing, delete `.venv` and `.mcp_auto_setup_done`, then restart Binary Ninja

The virtual environment creation is at [plugin/utils/auto_setup.py:35-48]().

**Sources:** [plugin/utils/auto_setup.py:25-33](), [plugin/utils/auto_setup.py:35-48]()

---

### Legacy Configuration Key Present

**Symptom:** Configuration has `binary_ninja_mcp_max` key instead of `binary_ninja_mcp`.

**Cause:** Upgrade from an older version of the plugin.

**Auto-Migration:**

The auto-setup system automatically migrates legacy keys at [plugin/utils/auto_setup.py:144-156]():

```python
legacy_key = "binary_ninja_mcp_max"
if legacy_key in servers and server_key not in servers:
    try:
        legacy_cfg = dict(servers[legacy_key])
        # merge env
        if env:
            merged_env = dict(legacy_cfg.get("env", {}))
            merged_env.update(env)
            legacy_cfg["env"] = merged_env
        servers[server_key] = legacy_cfg
    except Exception:
        pass
```

**Solution:**

If auto-migration didn't occur:
1. Manually rename `binary_ninja_mcp_max` to `binary_ninja_mcp` in the config file
2. Restart the MCP client

The old key is preserved to avoid breaking existing setups.

**Sources:** [plugin/utils/auto_setup.py:144-156]()

---

## 10.3 Python Environment Issues

### Virtual Environment Not Created

**Symptom:** No `.venv` directory in plugin folder, or auto-setup fails silently.

**Cause:** System Python detection failed, or insufficient permissions to create directories.

**Diagnostic:**

```bash
cd "<plugin_directory>"
ls -la .venv/  # Should show bin/ or Scripts/ directory

# Test Python detection
python3 --version  # macOS/Linux
python --version   # Windows
```

The virtual environment creation is attempted at [plugin/utils/auto_setup.py:35-48]():

```python
def _ensure_local_venv() -> str:
    vdir = _venv_dir()
    req = os.path.join(_repo_root(), "bridge", "requirements.txt")
    
    try:
        py = create_venv_with_system_python(vdir, req if os.path.exists(req) else None)
        return py if os.path.exists(py) else get_python_executable()
    except Exception:
        return get_python_executable()
```

**Solution:**

**Manual Creation:**
```bash
cd "<plugin_directory>"

# macOS/Linux
python3 -m venv .venv
.venv/bin/pip install -r bridge/requirements.txt

# Windows
python -m venv .venv
.venv\Scripts\pip install -r bridge\requirements.txt
```

If this fails, check:
1. Python 3.12+ is installed: `python3 --version`
2. `venv` module is available: `python3 -m venv --help`
3. Write permissions in plugin directory: `ls -ld <plugin_directory>`

The Python detection logic is in [plugin/utils/python_detection.py]().

**Sources:** [plugin/utils/auto_setup.py:35-48](), [plugin/utils/auto_setup.py:21-23](), [README.md:30]()

---

### Missing Dependencies in Virtual Environment

**Symptom:** MCP bridge fails to start with `ModuleNotFoundError` for packages like `fastmcp`, `httpx`, etc.

**Cause:** The `requirements.txt` wasn't installed into the virtual environment.

**Diagnostic:**

```bash
# Check installed packages
<plugin_dir>/.venv/bin/pip list  # macOS/Linux
<plugin_dir>/.venv/Scripts/pip list  # Windows

# Should include: fastmcp, httpx, pydantic, etc.
```

**Solution:**

```bash
cd "<plugin_directory>"

# macOS/Linux
.venv/bin/pip install -r bridge/requirements.txt

# Windows
.venv\Scripts\pip install -r bridge\requirements.txt
```

If `requirements.txt` is missing or corrupted, check the repository integrity:
```bash
cd "<plugin_directory>"
git status  # If installed via git
# Or reinstall via Plugin Manager
```

The requirements installation occurs in `create_venv_with_system_python` called from [plugin/utils/auto_setup.py:45]().

**Sources:** [plugin/utils/auto_setup.py:42-46](), [README.md:90]()

---

### Python Version Mismatch

**Symptom:** Virtual environment creation fails with Python version errors, or dependencies fail to install.

**Cause:** System Python is older than 3.12 (the minimum required version).

**Diagnostic:**

```bash
python3 --version
# Should be 3.12.0 or higher
```

**Solution:**

**Option 1 - Install Python 3.12+:**
- macOS: `brew install python@3.12`
- Ubuntu/Debian: `sudo apt install python3.12 python3.12-venv`
- Windows: Download from [python.org](https://www.python.org/downloads/)

**Option 2 - Use Specific Python Version:**
```bash
cd "<plugin_directory>"
python3.12 -m venv .venv
.venv/bin/pip install -r bridge/requirements.txt
```

Then update the MCP client configuration to use the correct path to this virtual environment's Python.

**Sources:** [README.md:30]()

---

### Platform-Specific Path Issues

**Symptom:** MCP client can't execute the Python interpreter, or wrong executable is used.

**Windows-Specific Issues:**

The virtual environment uses `Scripts\python.exe` instead of `bin/python3`. This is handled at [plugin/utils/auto_setup.py:27-31]():

```python
if sys.platform == "win32":
    # Always prefer a real Python interpreter (python.exe) for MCP stdio servers.
    # Returning binaryninja.exe here causes the MCP client to fail on Windows.
    py = os.path.join(d, "Scripts", "python.exe")
    return py
```

**Common Windows Error:** Using `binaryninja.exe` instead of `python.exe` causes MCP clients to fail. The code explicitly avoids this at [plugin/utils/auto_setup.py:28-29]().

**macOS-Specific Issues:**

System Integrity Protection (SIP) may interfere with environment variable propagation. The `env` field in the config includes necessary paths:

```json
"env": {
  "DYLD_LIBRARY_PATH": "/Applications/Binary Ninja.app/Contents/MacOS",
  "BN_DISABLE_USER_PLUGINS": "1"
}
```

This environment is copied into the configuration at [plugin/utils/auto_setup.py:163]() via the `copy_python_env` helper.

**Linux-Specific Issues:**

Executable is named `python3` not `python`. The path resolution at [plugin/utils/auto_setup.py:32]() returns `bin/python3`.

**Sources:** [plugin/utils/auto_setup.py:25-33](), [plugin/utils/auto_setup.py:119-124]()

---

## Python Environment Setup Flow

```mermaid
flowchart TD
    Start["Auto-setup triggered<br/>plugin/__init__.py:686-691"]
    CheckSentinel{"Sentinel file<br/>.mcp_auto_setup_done<br/>exists?"}
    CheckExistingConfigs["Check if any client<br/>has binary_ninja_mcp key<br/>auto_setup.py:98-110"]
    HasConfig{"Any config<br/>found?"}
    ReturnEarly["Return 0<br/>Skip setup"]
    GetTargets["_targets() returns<br/>client config paths<br/>auto_setup.py:51-86"]
    CopyEnv["copy_python_env(env)<br/>auto_setup.py:121"]
    EnsureVenv["_ensure_local_venv()<br/>auto_setup.py:35-48"]
    CreateVenv["create_venv_with_system_python<br/>python_detection.py"]
    InstallReqs["pip install -r requirements.txt"]
    VenvSuccess{"Venv created<br/>successfully?"}
    GetSysPython["get_python_executable()<br/>fallback<br/>auto_setup.py:48"]
    IterateClients["For each client in targets<br/>auto_setup.py:127-172"]
    CheckConfigDir{"Config dir<br/>exists?"}
    SkipClient["Skip this client<br/>Continue loop"]
    ReadConfig["Read existing config<br/>or create empty dict<br/>auto_setup.py:131-139"]
    CheckLegacy{"Legacy key<br/>exists?"}
    MigrateLegacy["Copy legacy config<br/>to new key<br/>auto_setup.py:147-156"]
    CreateEntry["Create mcpServers entry<br/>auto_setup.py:158-164"]
    WriteConfig["Write config file<br/>auto_setup.py:166-172"]
    WriteSuccess{"Write<br/>successful?"}
    IncrementCount["modified += 1"]
    CheckModified{"modified > 0?"}
    WriteSentinel["Write sentinel file<br/>auto_setup.py:176-180"]
    ReturnCount["Return modified count"]
    
    Start --> CheckSentinel
    CheckSentinel -->|Yes| CheckExistingConfigs
    CheckSentinel -->|No| GetTargets
    CheckExistingConfigs --> HasConfig
    HasConfig -->|Yes| ReturnEarly
    HasConfig -->|No| GetTargets
    GetTargets --> CopyEnv
    CopyEnv --> EnsureVenv
    EnsureVenv --> CreateVenv
    CreateVenv --> InstallReqs
    InstallReqs --> VenvSuccess
    VenvSuccess -->|No| GetSysPython
    VenvSuccess -->|Yes| IterateClients
    GetSysPython --> IterateClients
    IterateClients --> CheckConfigDir
    CheckConfigDir -->|No| SkipClient
    CheckConfigDir -->|Yes| ReadConfig
    ReadConfig --> CheckLegacy
    CheckLegacy -->|Yes| MigrateLegacy
    CheckLegacy -->|No| CreateEntry
    MigrateLegacy --> WriteConfig
    CreateEntry --> WriteConfig
    WriteConfig --> WriteSuccess
    WriteSuccess -->|Yes| IncrementCount
    WriteSuccess -->|No| SkipClient
    IncrementCount --> IterateClients
    SkipClient --> IterateClients
    IterateClients -->|Done| CheckModified
    CheckModified -->|Yes| WriteSentinel
    CheckModified -->|No| ReturnCount
    WriteSentinel --> ReturnCount
```

**Sources:** [plugin/utils/auto_setup.py:88-182](), [plugin/__init__.py:685-691]()

---

## Configuration File Resolution by Client

The following table maps each supported MCP client to its configuration file location and format:

| Client | Platform | Config Directory | Config File | Server Key |
|--------|----------|------------------|-------------|------------|
| **Cline** | Windows | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings` | `cline_mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | macOS | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `cline_mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | Linux | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `cline_mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| **Roo Code** | Windows | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings` | `mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | macOS | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings` | `mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | Linux | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings` | `mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| **Claude Desktop** | Windows | `%APPDATA%\Claude` | `claude_desktop_config.json` | `mcpServers.binary_ninja_mcp` |
| | macOS | `~/Library/Application Support/Claude` | `claude_desktop_config.json` | `mcpServers.binary_ninja_mcp` |
| | Linux | Not supported | - | - |
| **Cursor** | All | `~/.cursor` | `mcp.json` | `mcpServers.binary_ninja_mcp` |
| **Windsurf** | All | `~/.codeium/windsurf` | `mcp_config.json` | `mcpServers.binary_ninja_mcp` |
| **Claude Code** | All | `~` (home) | `.claude.json` | `mcpServers.binary_ninja_mcp` |
| **LM Studio** | All | `~/.lmstudio` | `mcp.json` | `mcpServers.binary_ninja_mcp` |

**Sources:** [plugin/utils/auto_setup.py:51-86]()

---

## Manual Configuration Verification

If auto-setup completed but the client still doesn't recognize the server, verify the configuration manually:

```bash
# Example for Cline on macOS
CONFIG_FILE="$HOME/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json"

# Check if file exists
ls -l "$CONFIG_FILE"

# Validate JSON structure
python3 -m json.tool < "$CONFIG_FILE"

# Check for binary_ninja_mcp entry
cat "$CONFIG_FILE" | python3 -c "import sys, json; config = json.load(sys.stdin); print('binary_ninja_mcp' in config.get('mcpServers', {}))"

# Verify Python path exists
cat "$CONFIG_FILE" | python3 -c "import sys, json, os; config = json.load(sys.stdin); cmd = config.get('mcpServers', {}).get('binary_ninja_mcp', {}).get('command', ''); print('EXISTS' if os.path.exists(cmd) else f'MISSING: {cmd}')"
```

**Expected Structure:**
```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/absolute/path/to/.venv/bin/python3",
      "args": [
        "/absolute/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "DYLD_LIBRARY_PATH": "/Applications/Binary Ninja.app/Contents/MacOS",
        "BN_DISABLE_USER_PLUGINS": "1"
      }
    }
  }
}
```

**Sources:** [plugin/utils/auto_setup.py:141-172](), [README.md:77-88]()

---

## Getting Further Help

If issues persist after following this guide:

1. **Check Logs:** Binary Ninja log console shows detailed MCP server output
2. **Review README:** [README.md]() contains installation and usage instructions
3. **Check Configuration:** Review [Configuring MCP Clients](#2.3) for setup details
4. **Report Issues:** Open an issue at the GitHub repository with:
   - Binary Ninja version
   - Plugin version
   - Operating system and Python version
   - Relevant log excerpts
   - MCP client being used

**Sources:** [README.md:1-215]()

---

