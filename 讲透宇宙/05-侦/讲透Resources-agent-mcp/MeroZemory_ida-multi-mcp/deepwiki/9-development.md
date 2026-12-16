<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 9 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides guidance for developers who want to contribute to or extend ida-multi-mcp. It covers development environment setup, codebase organization, key development workflows, and architectural patterns that developers need to understand.

For information about installing and using ida-multi-mcp as an end user, see [Getting Started](#2). For detailed architecture documentation, see [Architecture](#4). For specific implementation details of core components, see [Core Components](#5).

---

## Development Environment Setup

### Prerequisites

The following software is required for development:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11+ | Core runtime and development |
| IDA Pro | 7.x or 8.x | Required for plugin testing |
| Git | Any recent | Source control |

### Installing from Source

```bash
# Clone the repository
git clone https://github.com/MeroZemory/ida-multi-mcp.git
cd ida-multi-mcp

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e ".[dev]"

# Install the plugin (uses symlink in development)
ida-multi-mcp --install
```

The `--install` command creates a symlink from IDA's plugins directory to the source code, enabling live plugin development without reinstallation.

**Sources:** [src/ida_multi_mcp/__main__.py:808-875]()

### Development Tools

The project uses standard Python development tools:

- **pytest**: Test runner
- **black**: Code formatting
- **mypy**: Static type checking
- **ruff**: Linting

---

## Codebase Organization

The codebase follows a layered architecture with clear separation between the MCP protocol layer, routing layer, IDA integration layer, and tool implementation layer.

### Module Structure Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["__main__.py<br/>CLI commands"]
        PluginLoader["plugin/ida_multi_mcp_loader.py<br/>IDA plugin bootstrap"]
    end
    
    subgraph "MCP Protocol Layer"
        Server["server.py<br/>IdaMultiMcpServer"]
        ZeroMCP["vendor/zeromcp/<br/>McpServer, JsonRpcRegistry"]
    end
    
    subgraph "Routing Layer"
        Router["router.py<br/>InstanceRouter"]
        Registry["registry.py<br/>InstanceRegistry"]
        InstanceID["instance_id.py<br/>generate_instance_id()"]
        Health["health.py<br/>cleanup_stale()"]
    end
    
    subgraph "IDA Integration Layer"
        Plugin["plugin/ida_multi_mcp.py<br/>MultiMCP class"]
        Registration["plugin/registration.py<br/>register_instance()<br/>IDB_Hooks"]
        HTTPServer["plugin/http_server.py<br/>port 0 binding"]
    end
    
    subgraph "Tool Layer"
        Management["tools/management.py<br/>list_instances<br/>refresh_tools"]
        IdaMcp["ida_mcp/<br/>71+ tools from ida-pro-mcp"]
    end
    
    subgraph "Utilities"
        FileLock["filelock.py<br/>FileLock class"]
    end
    
    CLI --> Server
    CLI --> Registry
    
    Server --> Router
    Server --> Management
    Server --> ZeroMCP
    
    Router --> Registry
    Router --> Health
    Health --> Registry
    
    PluginLoader --> Plugin
    Plugin --> Registration
    Plugin --> HTTPServer
    Plugin --> IdaMcp
    
    Registration --> Registry
    Registration --> InstanceID
    
    Registry --> FileLock
    
    style Server fill:#e1f5ff
    style Registry fill:#ffe1e1
    style Router fill:#e1ffe1
    style Plugin fill:#fff4e1
```

**Sources:** [DESIGN.md:302-333](), [src/ida_multi_mcp/__main__.py:1-974]()

### Key Files and Responsibilities

| File Path | Primary Classes/Functions | Responsibility |
|-----------|---------------------------|----------------|
| `src/ida_multi_mcp/__main__.py` | `main()`, `cmd_install()`, `cmd_list()`, `install_mcp_servers()` | CLI entry point, installation automation, client configuration |
| `src/ida_multi_mcp/server.py` | `IdaMultiMcpServer`, `serve()` | MCP protocol implementation, tool aggregation, request routing |
| `src/ida_multi_mcp/router.py` | `InstanceRouter` | Dispatches requests to IDA instances by `instance_id` |
| `src/ida_multi_mcp/registry.py` | `InstanceRegistry` | File-based instance metadata storage, CRUD operations |
| `src/ida_multi_mcp/instance_id.py` | `generate_instance_id()` | Deterministic 4-character base36 ID generation |
| `src/ida_multi_mcp/health.py` | `cleanup_stale()`, `check_instance_health()` | Instance health monitoring, stale cleanup |
| `src/ida_multi_mcp/filelock.py` | `FileLock` | Cross-platform file locking (fcntl/msvcrt) |
| `src/ida_multi_mcp/tools/management.py` | `list_instances()`, `refresh_tools()` | Management tools exposed via MCP |
| `src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py` | `PLUGIN_ENTRY()` | Bootstrap plugin that loads from site-packages |
| `src/ida_multi_mcp/plugin/ida_multi_mcp.py` | `MultiMCP` | Main IDA plugin class (PLUGIN_FIX) |
| `src/ida_multi_mcp/plugin/registration.py` | `register_instance()`, `IDB_Hooks`, `UI_Hooks` | Instance registration, binary change detection |
| `src/ida_multi_mcp/plugin/http_server.py` | `start_http_server()` | HTTP server with OS-assigned port |

**Sources:** [DESIGN.md:302-333]()

### Package Structure Mapping

```mermaid
graph LR
    subgraph "src/ida_multi_mcp/"
        Main["__main__.py"]
        Server["server.py"]
        Router["router.py"]
        Registry["registry.py"]
        
        subgraph "tools/"
            Mgmt["management.py"]
        end
        
        subgraph "plugin/"
            Loader["ida_multi_mcp_loader.py"]
            PluginImpl["ida_multi_mcp.py"]
            Reg["registration.py"]
        end
    end
    
    subgraph "vendor/"
        ZeroMCP["zeromcp/"]
    end
    
    subgraph "External (reused)"
        IdaMcp["ida_mcp/<br/>from ida-pro-mcp"]
    end
    
    Main -->|imports| Server
    Main -->|imports| Registry
    Server -->|imports| Router
    Server -->|imports| Mgmt
    Server -->|imports| ZeroMCP
    Router -->|imports| Registry
    
    Loader -->|imports| PluginImpl
    PluginImpl -->|imports| Reg
    PluginImpl -->|imports| IdaMcp
    Reg -->|imports| Registry
```

**Sources:** [DESIGN.md:302-333]()

---

## Key Entry Points

### CLI Entry Point: `__main__.py`

The `main()` function at [src/ida_multi_mcp/__main__.py:927-974]() provides the command-line interface:

```mermaid
graph TD
    Main["main()"] --> ParseArgs["argparse.ArgumentParser"]
    
    ParseArgs --> Install{--install?}
    ParseArgs --> Uninstall{--uninstall?}
    ParseArgs --> List{--list?}
    ParseArgs --> Config{--config?}
    ParseArgs --> Serve["Default: serve()"]
    
    Install --> CmdInstall["cmd_install()<br/>1. Install IDA plugin<br/>2. Configure MCP clients"]
    Uninstall --> CmdUninstall["cmd_uninstall()<br/>1. Remove plugin<br/>2. Clean registry<br/>3. Remove configs"]
    List --> CmdList["cmd_list()<br/>Display instances"]
    Config --> CmdConfig["cmd_config()<br/>Print JSON config"]
    Serve --> ServeFunc["serve(registry_path)<br/>Start MCP server"]
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### IDA Plugin Entry Point: `ida_multi_mcp_loader.py`

The plugin loader provides the `PLUGIN_ENTRY()` function that IDA Pro calls. This bootstrap pattern enables the plugin to be installed via symlink while the actual implementation comes from the site-packages installation.

```python
# Simplified structure of the loader
def PLUGIN_ENTRY():
    """Called by IDA Pro to load the plugin"""
    # Import the actual plugin from site-packages
    from ida_multi_mcp.plugin.ida_multi_mcp import MultiMCP
    return MultiMCP()
```

The `MultiMCP` class has `flags = idaapi.PLUGIN_FIX`, which causes IDA to automatically load and initialize the plugin without user interaction.

**Sources:** [src/ida_multi_mcp/__main__.py:829-862](), [DESIGN.md:479-518]()

---

## Development Workflows

### Running the MCP Server Locally

For development, run the server directly:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run server with stdio transport (for MCP client testing)
python -m ida_multi_mcp

# Run with explicit registry path (for debugging)
python -m ida_multi_mcp --registry /tmp/test-instances.json

# List registered instances (for verification)
python -m ida_multi_mcp --list
```

The server reads from stdin and writes to stdout in JSON-RPC format, which MCP clients use for communication.

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### Testing IDA Plugin Changes

When developing the IDA plugin:

1. **Install in development mode** (creates symlink):
   ```bash
   ida-multi-mcp --install
   ```

2. **Make changes to plugin code** in `src/ida_multi_mcp/plugin/`

3. **Restart IDA Pro** to reload the plugin. IDA automatically loads `PLUGIN_FIX` plugins at startup.

4. **Check console output** for registration messages:
   ```
   [Multi-MCP] Registered instance 'k7m2' on port 49152
   [Multi-MCP] Binary: /path/to/sample.exe
   ```

5. **Verify registration**:
   ```bash
   python -m ida_multi_mcp --list
   ```

The plugin uses `flags = idaapi.PLUGIN_FIX` for automatic loading rather than `PLUGIN_KEEP` which requires manual activation.

**Sources:** [DESIGN.md:469-518](), [src/ida_multi_mcp/__main__.py:808-875]()

### Testing Installation Logic

The installation system is complex, handling 20+ MCP clients across 3 platforms. Test installation without modifying real config files:

```python
# Test approach from test suite
import tempfile
from pathlib import Path
from unittest import mock

with tempfile.TemporaryDirectory() as td:
    home = Path(td)
    (home / ".factory").mkdir(parents=True, exist_ok=True)
    
    with mock.patch("os.path.expanduser", return_value=str(home)):
        install_mcp_servers(quiet=True)
    
    # Verify config was written correctly
    config_path = home / ".factory" / "mcp.json"
    config = json.loads(config_path.read_text())
    assert "mcpServers" in config
    assert "ida-multi-mcp" in config["mcpServers"]
```

**Sources:** [tests/test_install_factory_droid.py:1-54]()

### Debugging Request Flow

To trace a request through the system:

1. **Enable verbose logging** in the router (add print statements)
2. **Monitor registry file** changes:
   ```bash
   watch -n 1 'cat ~/.ida-mcp/instances.json | jq .'
   ```
3. **Check IDA console** for plugin output
4. **Use MCP client logging** (e.g., Claude Desktop's developer tools)

The request flow is:
```
MCP Client → server.py (stdio) → router.py (extract instance_id) 
→ HTTP POST to IDA instance → plugin http_server.py → ida_mcp tools
```

**Sources:** [DESIGN.md:649-713]()

---

## Architecture Patterns for Developers

### File-Based Coordination Pattern

The system uses `~/.ida-mcp/instances.json` as a shared registry between the MCP server process and multiple IDA Pro processes. This avoids complex IPC:

```mermaid
sequenceDiagram
    participant IDA1 as "IDA Pro<br/>PID 12345"
    participant Registry as "~/.ida-mcp/<br/>instances.json"
    participant IDA2 as "IDA Pro<br/>PID 12346"
    participant Server as "MCP Server"
    
    Note over IDA1,Server: Instance Registration
    IDA1->>Registry: FileLock.acquire()
    IDA1->>Registry: register({id:"k7m2", port:49152, ...})
    IDA1->>Registry: FileLock.release()
    
    IDA2->>Registry: FileLock.acquire()
    IDA2->>Registry: register({id:"px3a", port:49153, ...})
    IDA2->>Registry: FileLock.release()
    
    Note over IDA1,Server: Request Routing
    Server->>Registry: FileLock.acquire()
    Server->>Registry: get_instance("k7m2")
    Registry-->>Server: {port:49152, binary_path:...}
    Server->>Registry: FileLock.release()
    
    Server->>IDA1: HTTP POST /mcp
    IDA1-->>Server: Response
    
    Note over IDA1,Server: Heartbeat (every 60s)
    IDA1->>Registry: FileLock.acquire()
    IDA1->>Registry: update_heartbeat("k7m2")
    IDA1->>Registry: FileLock.release()
```

Key classes involved:
- `InstanceRegistry` at [src/ida_multi_mcp/registry.py](): Provides atomic read-modify-write operations
- `FileLock` at [src/ida_multi_mcp/filelock.py](): Cross-platform file locking wrapper

**Sources:** [DESIGN.md:333-465](), [src/ida_multi_mcp/__main__.py:21-62]()

### Dynamic Tool Discovery Pattern

Tools are not hardcoded in the MCP server. Instead, they are discovered at runtime by querying IDA instances:

```mermaid
graph TD
    Start["Server startup"] --> LoadRegistry["Load instances.json"]
    LoadRegistry --> QueryIDA["For each instance:<br/>POST /mcp<br/>{method: 'tools/list'}"]
    QueryIDA --> ReceiveSchemas["Receive tool schemas<br/>(71+ tools)"]
    ReceiveSchemas --> InjectParam["Inject 'instance_id'<br/>parameter into each schema"]
    InjectParam --> AddMgmt["Add management tools:<br/>list_instances<br/>refresh_tools"]
    AddMgmt --> ServeMCP["Serve aggregated<br/>tool catalog"]
    
    style QueryIDA fill:#e1f5ff
    style InjectParam fill:#e1ffe1
```

This approach means:
- No hardcoded list of 71+ IDA tools in `server.py`
- Automatically compatible with future ida-pro-mcp updates
- Each IDA instance can have different tool versions

**Sources:** [DESIGN.md:649-673]()

### Deterministic Instance ID Pattern

Instance IDs are generated using `hash(pid:port:idb_path)` rather than random UUIDs:

```python
# Conceptual implementation
def generate_instance_id(pid: int, port: int, idb_path: str) -> str:
    """Generate 4-character base36 ID"""
    raw = hashlib.sha256(f"{pid}:{port}:{idb_path}".encode()).digest()
    n = int.from_bytes(raw[:4], "big") % (36 ** 4)
    # Convert to base36: 0-9, a-z
    return base36_encode(n, length=4)
```

Benefits:
- **Same binary reopened → same ID** (if same PID/port, deterministic)
- **Binary changed → different ID** (idb_path changes, auto-expires old ID)
- **Short IDs** (4 chars, 1.67M combinations, collision probability ~0.003% for 10 instances)

**Sources:** [DESIGN.md:375-423](), [src/ida_multi_mcp/__main__.py:65-91]()

### Dual Binary Change Detection

To handle IDA's binary switching, two strategies work together:

| Strategy | Implementation | Reliability | Performance |
|----------|----------------|-------------|-------------|
| **Primary**: IDA Hooks | `IDB_Hooks.closebase()` + `UI_Hooks.database_inited()` | High (when hooks work) | Zero overhead |
| **Fallback**: Request Validation | Query `ida://idb/metadata` before routing | Medium (hook-independent) | 1 HTTP call per request (cached) |

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Registry as "instances.json"
    participant Router as "InstanceRouter"
    
    Note over User,Router: Primary: IDA Hooks
    User->>IDA: File → Open (new binary)
    IDA->>IDA: IDB_Hooks.closebase()
    IDA->>Registry: expire_instance("k7m2")
    IDA->>IDA: UI_Hooks.database_inited()
    IDA->>Registry: register({id:"px3a", ...})
    
    Note over User,Router: Fallback: Request Validation
    Router->>IDA: POST /mcp<br/>resources/read<br/>ida://idb/metadata
    IDA-->>Router: {path: "/samples/new.exe"}
    Router->>Router: Compare with cached path
    Router->>Registry: expire_instance("k7m2")<br/>if mismatch
```

The fallback ensures safety even if IDA hooks fail due to version differences or edge cases.

**Sources:** [DESIGN.md:520-647]()

---

## Installation System Architecture

The `--install` command automates plugin deployment and client configuration:

### Installation Flow Diagram

```mermaid
graph TD
    CmdInstall["cmd_install()"] --> CheckPackage["Verify ida_multi_mcp<br/>in Python path"]
    CheckPackage --> DetectPluginDir["_get_ida_plugins_dir()<br/>Platform-specific detection"]
    DetectPluginDir --> CopyLoader["Copy/symlink<br/>ida_multi_mcp_loader.py<br/>to plugins/"]
    CopyLoader --> DetectClients["install_mcp_servers()<br/>Detect 20+ clients"]
    DetectClients --> ConfigLoop["For each client:<br/>Read config JSON/TOML"]
    ConfigLoop --> InjectConfig["Inject ida-multi-mcp<br/>server config"]
    InjectConfig --> AtomicWrite["Atomic write:<br/>temp file + os.replace()"]
    
    style CopyLoader fill:#fff4e1
    style InjectConfig fill:#e1ffe1
```

### Platform-Specific Paths

The installation system handles platform differences:

```python
# From _get_ida_plugins_dir()
if sys.platform == "win32":
    # %APPDATA%/Hex-Rays/IDA Pro/plugins/
    return Path(os.environ["APPDATA"]) / "Hex-Rays" / "IDA Pro" / "plugins"
elif sys.platform == "darwin":
    # ~/.idapro/plugins/
    return Path.home() / ".idapro" / "plugins"
else:  # Linux
    # ~/.idapro/plugins/
    return Path.home() / ".idapro" / "plugins"
```

**Sources:** [src/ida_multi_mcp/__main__.py:783-806]()

### MCP Client Configuration Injection

The `install_mcp_servers()` function handles 20+ clients with varying JSON schema requirements:

```mermaid
graph LR
    subgraph "Standard Schema"
        Claude["Claude Desktop<br/>claude_desktop_config.json<br/>{'mcpServers': {...}}"]
        Cursor["Cursor<br/>mcp.json<br/>{'mcpServers': {...}}"]
    end
    
    subgraph "Special Cases"
        VSCode["VS Code<br/>settings.json<br/>{'mcp': {'servers': {...}}}"]
        FactoryDroid["Factory Droid<br/>mcp.json<br/>{'mcpServers': {...},<br/>+ type: 'stdio'}"]
        Codex["Codex<br/>config.toml<br/>[mcp_servers]"]
    end
    
    Generate["generate_mcp_config()"] --> Claude
    Generate --> Cursor
    Generate --> VSCode
    Generate --> FactoryDroid
    Generate --> Codex
```

The `special_json_structures` map at [src/ida_multi_mcp/__main__.py:147-153]() defines clients that deviate from the standard `mcpServers` schema.

**Sources:** [src/ida_multi_mcp/__main__.py:119-143](), [src/ida_multi_mcp/__main__.py:145-734]()

### Atomic Configuration Updates

To prevent corruption during concurrent updates, the installation uses atomic file operations:

```python
# From _replace_or_overwrite_file()
def atomic_write(src: str, dst: str) -> bool:
    # 1. Try atomic replace (POSIX guarantee)
    try:
        os.replace(src, dst)  # Atomic on same filesystem
        return True
    except PermissionError:
        # 2. Windows fallback: retry with backoff
        # 3. Final fallback: non-atomic in-place overwrite
```

This handles Windows-specific issues where files may be locked by editors or applications.

**Sources:** [src/ida_multi_mcp/__main__.py:21-62]()

---

## Extension Points

### Adding New Management Tools

To add new management tools exposed via MCP:

1. **Create tool function** in `src/ida_multi_mcp/tools/management.py`:
   ```python
   from ida_multi_mcp.vendor.zeromcp import tool
   
   @tool
   def my_management_tool(param: str) -> dict:
       """Tool description for LLM"""
       # Implementation
       return {"result": "..."}
   ```

2. **Register in server** at `src/ida_multi_mcp/server.py`

3. The `@tool` decorator automatically generates JSON schema from type hints

**Sources:** [DESIGN.md:715-728]()

### Adding New CLI Commands

To add a new CLI command:

1. **Define command handler** in `src/ida_multi_mcp/__main__.py`:
   ```python
   def cmd_my_command(args):
       """Handler for --my-command"""
       # Implementation
       return 0  # Exit code
   ```

2. **Add argument to parser** in `main()`:
   ```python
   parser.add_argument(
       "--my-command", action="store_true",
       help="Description"
   )
   ```

3. **Route in main()**:
   ```python
   if args.my_command:
       sys.exit(cmd_my_command(args))
   ```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### Supporting New MCP Clients

To add support for a new MCP client:

1. **Add to platform-specific configs** in `install_mcp_servers()`:
   ```python
   configs = {
       "New Client": (
           os.path.join(os.path.expanduser("~"), ".new-client"),
           "config.json"
       ),
       # ...
   }
   ```

2. **Handle special JSON structure** if needed:
   ```python
   special_json_structures = {
       "New Client": ("custom_key", "nested_servers")
   }
   ```

3. **Test with temporary directory** (see test pattern in tests/)

**Sources:** [src/ida_multi_mcp/__main__.py:145-734](), [tests/test_install_factory_droid.py:16-50]()

---

## Testing and Quality Assurance

### Test Structure

Tests are located in the `tests/` directory and use Python's `unittest` framework. Key test patterns:

**Mocking `os.path.expanduser`**: Tests use temporary directories to avoid modifying real config files:
```python
with tempfile.TemporaryDirectory() as td:
    with mock.patch("os.path.expanduser", return_value=str(td)):
        # Test installation logic
```

**Atomic write verification**: Tests check that configuration changes are atomic and don't corrupt files.

**Sources:** [tests/test_install_factory_droid.py:1-54]()

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_install_factory_droid.py

# Run with coverage
pytest --cov=src/ida_multi_mcp tests/
```

### Manual Testing Checklist

For comprehensive testing of the system:

- [ ] Install from source with `--install`
- [ ] Verify plugin appears in IDA's plugins directory
- [ ] Open IDA with a binary, check console for registration message
- [ ] Run `ida-multi-mcp --list`, verify instance appears
- [ ] Open second IDA instance with different binary
- [ ] Verify both instances show in `--list`
- [ ] Test tool call from MCP client with `instance_id`
- [ ] Close one IDA instance, verify stale cleanup after 120s
- [ ] Switch binary in IDA, verify old ID expires and new ID registers
- [ ] Test `--uninstall`, verify plugin and configs removed

**Sources:** [DESIGN.md:795-927]()

---

## Build and Release Process

### Building the Package

```bash
# Build wheel and sdist
python -m build

# Output: dist/ida_multi_mcp-*.whl, dist/ida_multi_mcp-*.tar.gz
```

### Version Management

Version is defined in `pyproject.toml` and `src/ida_multi_mcp/__init__.py`:
```python
__version__ = "1.0.0"
```

### Release Checklist

1. Update `__version__` in `__init__.py`
2. Update `CHANGELOG.md` (if exists)
3. Tag release: `git tag v1.0.0`
4. Build: `python -m build`
5. Test installation: `pip install dist/*.whl`
6. Test `--install` on all platforms (Windows, macOS, Linux)
7. Publish to PyPI: `twine upload dist/*`

**Sources:** [src/ida_multi_mcp/__main__.py:813-819]()

---

