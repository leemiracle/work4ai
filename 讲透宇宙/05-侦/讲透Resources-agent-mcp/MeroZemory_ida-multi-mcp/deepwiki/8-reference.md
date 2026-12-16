<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 8 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides comprehensive reference documentation for ida-multi-mcp. It serves as a quick lookup guide for CLI commands, configuration options, available tools, and error handling. For detailed guides on using these features, see [Getting Started](#2) and [User Guide](#3).

## CLI Commands

The `ida-multi-mcp` command-line interface provides five primary commands for server operation, instance management, and installation. All CLI commands are implemented in [src/ida_multi_mcp/__main__.py]().

### Command Overview

| Command | Purpose | Usage |
|---------|---------|-------|
| `ida-multi-mcp` (default) | Start MCP server on stdio | Used by MCP clients |
| `ida-multi-mcp --list` | List registered IDA instances | Debugging, verification |
| `ida-multi-mcp --install` | Install IDA plugin + configure clients | One-time setup |
| `ida-multi-mcp --uninstall` | Remove plugin + clean registry | Removal |
| `ida-multi-mcp --config` | Print MCP config JSON | Manual client setup |

### Command Details

#### `ida-multi-mcp` (serve)

Starts the MCP server with stdio transport. This is the default command executed by MCP clients.

**Implementation:** [src/ida_multi_mcp/__main__.py:970]()

**Arguments:**
- `--registry <path>` — Custom registry path (default: `~/.ida-mcp/instances.json`)

**Behavior:**
- Loads instance registry
- Performs stale instance cleanup
- Discovers tools from all active IDA instances
- Starts stdio MCP server loop

**Example:**
```bash
ida-multi-mcp --registry /custom/path/instances.json
```

#### `ida-multi-mcp --list`

Lists all registered IDA instances with metadata.

**Implementation:** [src/ida_multi_mcp/__main__.py:762-780]()

**Arguments:**
- `--registry <path>` — Custom registry path

**Output Format:**
```
Registered IDA instances (N):

  k7m2
    Binary: malware.exe
    Path: /path/to/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345
```

#### `ida-multi-mcp --install`

Installs the IDA plugin loader and auto-configures all detected MCP clients.

**Implementation:** [src/ida_multi_mcp/__main__.py:808-875]()

**Arguments:**
- `--ida-dir <path>` — Custom IDA plugins directory (overrides platform defaults)

**Operations:**
1. Detects IDA plugins directory (platform-specific)
2. Copies/symlinks `ida_multi_mcp_loader.py` to `ida_multi_mcp.py` in plugins directory
3. Scans for MCP client configurations (20+ clients)
4. Updates client configs with server entry

**Platform Defaults:**
- **macOS/Linux:** `~/.idapro/plugins/`
- **Windows:** `%APPDATA%\Hex-Rays\IDA Pro\plugins\`

**MCP Configuration Generated:**
```json
{
  "command": "/path/to/python",
  "args": ["-m", "ida_multi_mcp"]
}
```

**Implementation:** [src/ida_multi_mcp/__main__.py:119-133]()

#### `ida-multi-mcp --uninstall`

Removes IDA plugin, cleans registry, and removes MCP client configurations.

**Implementation:** [src/ida_multi_mcp/__main__.py:878-918]()

**Arguments:**
- `--ida-dir <path>` — Custom IDA plugins directory

**Operations:**
1. Deletes `ida_multi_mcp.py` from IDA plugins directory
2. Removes `~/.ida-mcp/instances.json` and lock file
3. Removes server entry from all detected MCP client configs

#### `ida-multi-mcp --config`

Prints MCP server configuration JSON for manual client setup.

**Implementation:** [src/ida_multi_mcp/__main__.py:921-924]()

**Output:**
```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/path/to/python",
      "args": ["-m", "ida_multi_mcp"]
    }
  }
}
```

### CLI Command Flow

```mermaid
graph TB
    CLI["__main__.py:main()"]
    Parser["argparse.ArgumentParser"]
    
    CLI --> Parser
    
    Parser --> |"--install"| CmdInstall["cmd_install()"]
    Parser --> |"--uninstall"| CmdUninstall["cmd_uninstall()"]
    Parser --> |"--list"| CmdList["cmd_list()"]
    Parser --> |"--config"| CmdConfig["cmd_config()"]
    Parser --> |"default"| Serve["serve()"]
    
    CmdInstall --> GetPluginsDir["_get_ida_plugins_dir()"]
    CmdInstall --> CopyLoader["Copy ida_multi_mcp_loader.py"]
    CmdInstall --> InstallMcp["install_mcp_servers()"]
    
    InstallMcp --> ConfigDetect["Detect 20+ MCP client configs"]
    InstallMcp --> GenConfig["generate_mcp_config()"]
    InstallMcp --> AtomicWrite["_replace_or_overwrite_file()"]
    
    CmdUninstall --> RemoveLoader["Remove plugin loader"]
    CmdUninstall --> CleanRegistry["Remove ~/.ida-mcp/"]
    CmdUninstall --> RemoveMcp["install_mcp_servers(uninstall=True)"]
    
    CmdList --> Registry["InstanceRegistry.list_instances()"]
    CmdConfig --> PrintConfig["print_mcp_config()"]
    
    Serve --> ServerModule["server.serve()"]
    
    style CLI fill:#f9f9f9
    style Serve fill:#f9f9f9
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### Supported MCP Clients

The `--install` command auto-detects and configures the following clients:

| Client | Platform | Config Path |
|--------|----------|-------------|
| Claude Code | All | `~/.claude.json` |
| Claude Desktop | macOS/Windows | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Cursor | All | `~/.cursor/mcp.json` |
| Windsurf | All | `~/.codeium/windsurf/mcp_config.json` |
| VS Code | All | Platform-specific `Code/User/settings.json` |
| Zed | All | Platform-specific |
| Cline | All | VS Code global storage |
| Roo Code | All | VS Code global storage |
| Kilo Code | All | VS Code global storage |
| LM Studio | All | `~/.lmstudio/mcp.json` |
| Warp | All | `~/.warp/mcp_config.json` |
| Amazon Q | All | `~/.aws/amazonq/mcp_config.json` |
| Factory Droid | All | `~/.factory/mcp.json` |
| BoltAI | macOS | `~/Library/Application Support/BoltAI/config.json` |
| Perplexity | macOS | `~/Library/Application Support/Perplexity/mcp_config.json` |
| Gemini CLI | All | `~/.gemini/settings.json` |
| Copilot CLI | All | `~/.copilot/mcp-config.json` |
| Augment Code | All | Platform-specific Code settings |
| Qodo Gen | All | Platform-specific Code settings |
| Antigravity IDE | All | `~/.gemini/antigravity/mcp_config.json` |

**Platform-specific paths:** [src/ida_multi_mcp/__main__.py:156-560]()

**Special JSON structures:**
- **VS Code:** Uses `mcp.servers` key path (not `mcpServers`)
- **Factory Droid:** Requires explicit `"type": "stdio"` field

**Sources:** [src/ida_multi_mcp/__main__.py:145-683](), [tests/test_install_factory_droid.py:16-41]()

## Configuration Options

### Environment Variables

The following environment variables are forwarded to MCP server processes to ensure correct Python dependency resolution:

| Variable | Purpose | When Forwarded |
|----------|---------|----------------|
| `PYTHONHOME` | Python installation directory | If set |
| `PYTHONPATH` | Module search path | If set |
| `PYTHONSAFEPATH` | Safe import mode | If set |
| `PYTHONPLATLIBDIR` | Platform-specific library directory | If set |
| `PYTHONPYCACHEPREFIX` | Bytecode cache location | If set |
| `PYTHONNOUSERSITE` | Disable user site-packages | If set |
| `PYTHONUSERBASE` | User base directory | If set |

**Implementation:** [src/ida_multi_mcp/__main__.py:94-116]()

**Rationale:** MCP clients spawn servers without inheriting the full environment. These variables must be explicitly forwarded for correct module resolution.

### Registry Configuration

#### Registry Location

Default registry path:
- **macOS/Linux:** `~/.ida-mcp/instances.json`
- **Windows:** `%USERPROFILE%\.ida-mcp\instances.json`

Override with `--registry` flag:
```bash
ida-multi-mcp --registry /custom/path/instances.json
```

#### Registry File Format

The registry is a JSON file with two top-level keys:

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/full/path/to/malware.exe",
      "arch": "x86_64",
      "registered_at": "2024-01-15T10:30:00",
      "last_heartbeat": "2024-01-15T10:32:00"
    }
  },
  "expired": {
    "old_k7m2": {
      "binary_name": "old_malware.exe",
      "replaced_by": "k7m2",
      "reason": "binary_changed",
      "expired_at": "2024-01-15T10:30:00"
    }
  }
}
```

**Field Descriptions:**

| Field | Type | Description |
|-------|------|-------------|
| `pid` | int | Process ID of IDA Pro instance |
| `host` | str | Always `"127.0.0.1"` (localhost only) |
| `port` | int | HTTP server port (OS auto-assigned) |
| `binary_name` | str | Filename of binary being analyzed |
| `binary_path` | str | Full absolute path to binary |
| `arch` | str | Architecture (x86_64, x86, arm64, etc.) |
| `registered_at` | str | ISO 8601 timestamp of registration |
| `last_heartbeat` | str | ISO 8601 timestamp of last heartbeat |

#### File Locking

Registry operations use `filelock.FileLock` to ensure atomic read-modify-write:

- Lock file: `instances.json.lock`
- Timeout: 10 seconds
- Prevents race conditions during concurrent registration/expiration

**Implementation:** See [Instance Registry](#5.3) for details.

### Plugin Configuration

#### Plugin Loader Path

The plugin loader is installed at:
- **macOS/Linux:** `~/.idapro/plugins/ida_multi_mcp.py`
- **Windows:** `%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py`

Custom location via `--install --ida-dir`:
```bash
ida-multi-mcp --install --ida-dir "/opt/ida-pro-9.0"
```

#### Plugin Search Paths

The loader searches for the `ida_multi_mcp` package in order:

1. `sys.path` (current Python's site-packages)
2. `pip show ida-multi-mcp` (pip user install)
3. `pipx` venv (`~/.local/pipx/venvs/ida-multi-mcp/`)
4. Homebrew site-packages (`/opt/homebrew/lib/pythonX.Y/site-packages/`)
5. System site-packages

**Implementation:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]()

### Server Configuration

#### HTTP Server Settings

Each IDA instance starts an HTTP server with these settings:

- **Host:** `127.0.0.1` (localhost only, no remote access)
- **Port:** `0` (OS auto-assigns available port)
- **CORS:** Disabled by default (see [Security Model](#7.3))
- **Allowed Hosts:** `127.0.0.1`, `::1`, `localhost`

#### Heartbeat Configuration

- **Interval:** 60 seconds
- **Timeout:** 120 seconds (2 missed heartbeats = stale)
- **Cleanup:** Triggered on server startup

#### Tool Discovery Configuration

- **Trigger:** On MCP server initialization
- **Method:** HTTP GET to `/mcp` endpoint with `tools/list` request
- **Caching:** Tools cached until `refresh_tools()` called

**Sources:** [src/ida_multi_mcp/__main__.py](), [README.md:322-357]()

## Instance Lifecycle Reference

### Instance ID Generation

Instance IDs are 4-character base36 strings (0-9, a-z) generated from:

```python
hash(f"{pid}:{port}:{idb_path}") % (36**4)
```

**Properties:**
- **Collision resistance:** 1,679,616 combinations (36^4)
- **Deterministic:** Same binary reopened = same ID
- **Collision handling:** Auto-expands to 5 characters if collision detected

**Example IDs:** `k7m2`, `px3a`, `9bf1`, `b3c8`

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> Unregistered
    
    Unregistered --> Registering: "IDA starts + binary opens"
    
    Registering --> Active: "plugin.init()\ngenerate_instance_id()\nstart_http_server()\nregister_instance()\nstart_heartbeat_thread()"
    
    Active --> Active: "heartbeat every 60s\nupdate_heartbeat()"
    
    Active --> Expired: "IDB_Hooks.closebase()\nOR binary_path mismatch\nmark_expired()\nstop_http_server()"
    
    Active --> Stale: "heartbeat timeout (120s)\ncleanup_stale()"
    
    Expired --> Active: "UI_Hooks.database_inited()\nnew binary loaded\ngenerate_new_instance_id()\nre-register()"
    
    Stale --> [*]: "removed from registry"
    Expired --> [*]: "cleanup_expired() after 1 hour"
    
    Active --> [*]: "plugin.term()\nIDA closed\nunregister_instance()\nstop_http_server()"
```

**Sources:** [Architecture diagrams](#), [README.md:362-370]()

### Registry Operations

```mermaid
graph LR
    Plugin["IDA Plugin\n(ida_multi_mcp.py)"]
    Registry["InstanceRegistry\ninstances.json"]
    Lock["FileLock\ninstances.json.lock"]
    Server["MCP Server\n(server.py)"]
    
    Plugin -->|"register_instance()"| Lock
    Plugin -->|"update_heartbeat()"| Lock
    Plugin -->|"mark_expired()"| Lock
    
    Lock -->|"atomic write"| Registry
    
    Server -->|"list_instances()"| Lock
    Server -->|"get_instance(id)"| Lock
    Server -->|"cleanup_stale()"| Lock
    
    Lock -->|"atomic read"| Registry
    
    Registry -->|"instances: {}"| Active["Active Instances"]
    Registry -->|"expired: {}"| Expired["Expired Instances"]
```

**Sources:** [src/ida_multi_mcp/registry.py]()

## Error Reference

### Common Error Categories

| Category | HTTP Status | MCP Error Code | Description |
|----------|-------------|----------------|-------------|
| Instance Not Found | 404 | -32001 | `instance_id` not in registry |
| Instance Expired | 410 | -32002 | Instance replaced by new ID |
| Binary Mismatch | 400 | -32003 | Request binary path ≠ instance binary path |
| Instance Offline | 503 | -32004 | HTTP server unreachable |
| Missing instance_id | 400 | -32000 | Required parameter not provided |

### Error Message Format

All errors follow this JSON-RPC 2.0 structure:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32001,
    "message": "Instance 'k7m2' not found",
    "data": {
      "instance_id": "k7m2",
      "available_instances": ["px3a", "9bf1"],
      "hint": "Run list_instances() to see active instances"
    }
  }
}
```

### Instance Not Found (404)

**Cause:** Requested `instance_id` does not exist in registry.

**Error Message:**
```
Instance 'k7m2' not found. Available instances: px3a, 9bf1
```

**Resolution:**
1. Run `list_instances()` tool to see active instances
2. Use a valid `instance_id` from the list
3. If no instances shown, open IDA Pro with a binary

**Sources:** [src/ida_multi_mcp/router.py]()

### Instance Expired (410)

**Cause:** Instance was replaced due to binary change.

**Error Message:**
```
Instance 'k7m2' expired. Replaced by 'px3a'. Reason: binary_changed
```

**Resolution:**
1. Use the replacement instance ID (`px3a`)
2. The old instance is no longer valid

**Sources:** [src/ida_multi_mcp/registry.py]()

### Binary Mismatch (400)

**Cause:** Tool call specifies incorrect binary path for the instance.

**Error Message:**
```
Binary path mismatch: instance 'k7m2' is analyzing '/path/to/malware.exe', not '/path/to/other.exe'
```

**Resolution:**
1. Verify the instance ID corresponds to the correct binary
2. Run `list_instances()` to confirm instance-binary mapping

**Sources:** [src/ida_multi_mcp/router.py]()

### Missing instance_id (400)

**Cause:** Tool call missing required `instance_id` parameter.

**Error Message:**
```
Missing required parameter: instance_id
```

**Resolution:**
Add `instance_id` parameter to tool call:
```json
{
  "name": "decompile",
  "arguments": {
    "instance_id": "k7m2",
    "addr": "0x401000"
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py]()

## Tool Reference Summary

For the complete catalog of 71+ IDA tools, see [Tool Catalog](#8.3).

### Tool Categories

| Category | Count | Examples |
|----------|-------|----------|
| Decompilation | 3 | `decompile`, `decompile_to_file` |
| Function Analysis | 12 | `list_funcs`, `get_func_name`, `get_func_calls` |
| Data Access | 8 | `read_bytes`, `read_string`, `get_name` |
| Disassembly | 5 | `disassemble`, `get_mnem`, `get_operands` |
| Cross-References | 4 | `get_xrefs_to`, `get_xrefs_from` |
| Type Information | 6 | `get_type`, `set_type`, `get_struct` |
| Comments | 4 | `get_comment`, `set_comment` |
| Binary Metadata | 8 | `get_binary_info`, `get_entry_points` |
| Management | 4 | `list_instances`, `refresh_tools`, `get_cached_output` |
| Search | 6 | `find_binary`, `find_text`, `find_refs` |

### Required Parameters

**All IDA tool calls require:**
- `instance_id` (string) — Target instance (e.g., `"k7m2"`)

**Common optional parameters:**
- `addr` (int) — Memory address (hex string accepted)
- `size` (int) — Byte count or result limit
- `start_ea` (int) — Range start address
- `end_ea` (int) — Range end address

### Management Tools

| Tool | Purpose | Parameters |
|------|---------|------------|
| `list_instances()` | List all registered instances | None |
| `refresh_tools()` | Re-discover tools from instances | None |
| `get_cached_output()` | Retrieve truncated output | `cache_id`, `offset`, `size` |
| `decompile_to_file()` | Decompile to disk | `instance_id`, `funcs`, `output_path` |

**Sources:** [README.md:249-263]()

## Installation Reference

For detailed installation procedures, see [Installation](#2.1).

### Installation Methods

| Method | Platform | Command |
|--------|----------|---------|
| pip user | All | `pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git` |
| pipx | macOS/Linux | `pipx install git+https://github.com/MeroZemory/ida-multi-mcp.git` |
| pip system | Windows | `python -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git` |
| Specific Python | All | `python3.11 -m pip install --user git+...` |

### Installation Verification

**Post-installation checks:**

```bash
# 1. Check CLI availability
ida-multi-mcp --config

# 2. Check Python import
python -c "import ida_multi_mcp; print(ida_multi_mcp.__version__)"

# 3. Check plugin loader exists
ls ~/.idapro/plugins/ida_multi_mcp.py  # macOS/Linux
dir "%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"  # Windows

# 4. Check instance registration (requires IDA open)
ida-multi-mcp --list
```

**Sources:** [docs/installation.md:192-262]()

### Python Version Mismatch Detection

**Symptom:** `No module named 'ida_multi_mcp'` in IDA console

**Diagnosis:**
1. Check IDA's Python version in IDA console:
   ```
   Python> import sys; print(sys.version)
   ```
2. Compare with system Python:
   ```bash
   python --version
   ```

**Resolution:**
```bash
# Install for IDA's specific Python version
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git
```

**Sources:** [docs/installation.md:265-282](), [README.md:395-420]()

## File Paths Reference

### Registry Paths

| Platform | Registry | Lock File |
|----------|----------|-----------|
| macOS/Linux | `~/.ida-mcp/instances.json` | `~/.ida-mcp/instances.json.lock` |
| Windows | `%USERPROFILE%\.ida-mcp\instances.json` | `%USERPROFILE%\.ida-mcp\instances.json.lock` |

### Plugin Paths

| Platform | Plugin Loader |
|----------|---------------|
| macOS/Linux | `~/.idapro/plugins/ida_multi_mcp.py` |
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py` |

### MCP Client Config Paths

See [Supported MCP Clients](#supported-mcp-clients) table for complete list.

**Key examples:**
- **Claude Code:** `~/.claude.json`
- **Claude Desktop (macOS):** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Cursor:** `~/.cursor/mcp.json`
- **VS Code (macOS):** `~/Library/Application Support/Code/User/settings.json`

**Sources:** [src/ida_multi_mcp/__main__.py:156-560](), [README.md:322-344]()

---

