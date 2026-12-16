<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 7 Server Management · fetched 2026-11-19 -->

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

The Server Management system provides automatic installation, configuration, and lifecycle management for a local ComfyUI server instance. This page documents the `Server` class and its state machine, which coordinate server installation, startup, shutdown, and maintenance operations.

For detailed installation steps and dependency management, see [Server Installation and Lifecycle](#7.1). For connection state management and client communication, see [Connection Management](#7.2). For backend configuration options (CUDA, CPU, DirectML, etc.), see [Backend Configuration](#7.3).

Sources: [ai_diffusion/backend/server.py:70-743]()

## Server State Machine

The `Server` class operates as a state machine with nine distinct states that govern allowed operations and UI presentation. The `ServerState` enum [ai_diffusion/backend/server.py:48-58]() defines these phases.

```mermaid
stateDiagram-v2
    [*] --> not_installed: "check_install()"
    not_installed --> installing: "install()"
    not_installed --> [*]
    
    installing --> stopped: "success"
    installing --> missing_resources: "success (models missing)"
    installing --> not_installed: "error"
    
    missing_resources --> installing: "download()"
    missing_resources --> starting: "start()"
    missing_resources --> update_required: "check_install()"
    
    stopped --> starting: "start()"
    stopped --> verifying: "verify()"
    stopped --> uninstalling: "uninstall()"
    stopped --> update_required: "check_install()"
    
    starting --> running: "server ready"
    starting --> stopped: "error"
    
    running --> stopped: "stop()"
    
    verifying --> stopped: "complete"
    
    uninstalling --> not_installed: "complete"
    
    update_required --> installing: "upgrade()"
```

**State Descriptions:**

| State | Description | Allowed Operations |
|-------|-------------|-------------------|
| `not_installed` | No ComfyUI installation found | `install()` |
| `installing` | Installation in progress | Wait for completion |
| `missing_resources` | ComfyUI installed but models/nodes missing | `download()`, `start()` (limited) |
| `stopped` | Fully installed, not running | `start()`, `verify()`, `uninstall()` |
| `starting` | Server process launching | Wait for ready signal |
| `running` | Server process active | `stop()`, execute workflows |
| `verifying` | Checking model file integrity | Wait for completion |
| `uninstalling` | Removing installation | Wait for completion |
| `update_required` | Version mismatch or backend change detected | `upgrade()` |

Sources: [ai_diffusion/backend/server.py:48-58](), [ai_diffusion/backend/server.py:94-174]()

## Server Class Architecture

### Core Properties

The `Server` class [ai_diffusion/backend/server.py:70-85]() maintains state about the ComfyUI installation, including hardware target and process handles.

```mermaid
classDiagram
    class Server {
        +Path path
        +Optional~str~ url
        +ServerBackend backend
        +ServerState state
        +list~str~ missing_resources
        +Optional~Path~ comfy_dir
        +Optional~str~ version
        -Optional~Path~ _uv_cmd
        -Optional~Path~ _python_cmd
        -Path _cache_dir
        -Path _version_file
        -Optional~Process~ _process
        -Optional~Task~ _task
        -Optional~ServerBackend~ _installed_backend
        
        +__init__(path, backend)
        +check_install()
        +install(callback)
        +download(packages, callback)
        +upgrade(callback)
        +start(port) url
        +run()
        +stop()
        +verify(callback)
        +fix_models(bad_models, callback)
        +uninstall(callback, delete_models)
    }
    
    class ServerState {
        <<enumeration>>
        not_installed
        missing_resources
        installing
        stopped
        starting
        running
        verifying
        uninstalling
        update_required
    }
    
    class ServerBackend {
        <<enumeration>>
        cpu
        cuda
        mps
        directml
        xpu
        rocm
    }
    
    Server --> ServerState
    Server --> ServerBackend
```

**Key Path Properties:**

- `path`: Root installation directory (default: `settings.server_path`) [ai_diffusion/backend/server.py:88]()
- `comfy_dir`: Location of ComfyUI installation (typically `path / "ComfyUI"`) [ai_diffusion/backend/server.py:111]()
- `_uv_cmd`: Path to `uv` package manager executable [ai_diffusion/backend/server.py:114]()
- `_python_cmd`: Path to Python interpreter in virtual environment [ai_diffusion/backend/server.py:126]()
- `_cache_dir`: Downloaded archives and temporary files (`path / ".cache"`) [ai_diffusion/backend/server.py:96]()
- `_version_file`: Tracks installation version and backend (`path / ".version"`) [ai_diffusion/backend/server.py:98]()

Sources: [ai_diffusion/backend/server.py:70-85](), [ai_diffusion/settings.py:188-195]()

### Installation Detection

The `check_install()` method [ai_diffusion/backend/server.py:94]() determines the current server state by inspecting the filesystem:

```mermaid
flowchart TD
    start["check_install()"] --> version["Read .version file"]
    version --> comfy["Search for ComfyUI<br/>(main.py, nodes.py)"]
    comfy --> uv["Find uv executable"]
    uv --> python["Find Python in venv"]
    
    python --> check_mismatch{"Backend mismatch<br/>or version != current?"}
    check_mismatch -->|Yes| update["state = update_required"]
    check_mismatch -->|No| check_comfy{"Has ComfyUI<br/>and Python?"}
    
    check_comfy -->|No| not_inst["state = not_installed"]
    check_comfy -->|Yes| check_nodes["Check custom nodes"]
    
    check_nodes --> check_models["Check required models"]
    check_models --> check_missing{"Any missing?"}
    
    check_missing -->|Yes| missing["state = missing_resources"]
    check_missing -->|No| stopped["state = stopped"]
    
    update --> done
    not_inst --> done
    missing --> done
    stopped --> done
    done["Return state"]
```

**Detection Logic:**

1. **Version File**: Reads `.version` to determine installed version and backend [ai_diffusion/backend/server.py:100-105]()
2. **ComfyUI Detection**: Searches for `main.py`, `nodes.py`, `custom_nodes` directory [ai_diffusion/backend/server.py:110-111]()
3. **UV Detection**: Looks for `uv` executable in `path/uv/` or system PATH [ai_diffusion/backend/server.py:113-117]()
4. **Python Detection**: Searches `venv/bin/python3` or `venv/Scripts/python.exe` [ai_diffusion/backend/server.py:119-126]()
5. **Custom Nodes**: Verifies each required custom node folder exists [ai_diffusion/backend/server.py:150-154]()
6. **Models**: Checks for required model files using `find_missing` [ai_diffusion/backend/server.py:158-173]()
7. **Version/Backend Mismatch**: Triggers `update_required` state if versions differ or backend changed [ai_diffusion/backend/server.py:135-140]()

Sources: [ai_diffusion/backend/server.py:94-174]()

## Server Lifecycle Operations

### Starting the Server

The `start()` method [ai_diffusion/backend/server.py:467]() launches the ComfyUI server process and monitors startup:

```mermaid
sequenceDiagram
    participant Caller
    participant Server
    participant Process as "ComfyUI Process"
    participant Stdout
    
    Caller->>Server: start(port=8188)
    Server->>Server: assert state in [stopped, missing_resources]
    Server->>Server: _log_python_version()
    Server->>Server: state = starting
    
    Server->>Process: create_process(python, main.py, --port 8188)
    activate Process
    
    loop Read stdout
        Process->>Stdout: output line
        Stdout->>Server: decode_pipe_bytes(line)
        Server->>Server: log to server_logger
        
        alt Startup complete
            Stdout-->>Server: "To see the GUI go to: http://..."
            Server->>Server: state = running
            Server->>Server: extract URL
            Server-->>Caller: return url
        end
    end
    
    Server->>Server: create_task(run())
    
    Note over Process: Server continues running
    deactivate Process
```

**Startup Arguments:**

The server is started with command-line arguments based on `ServerBackend` [ai_diffusion/settings.py:25-31]():
- `--cpu`: For CPU backend [ai_diffusion/backend/server.py:488]()
- `--directml`: For DirectML backend [ai_diffusion/backend/server.py:490]()
- `--port <port>`: Custom port (default: 8188) [ai_diffusion/backend/server.py:467]()
- Additional arguments from `settings.server_arguments` [ai_diffusion/backend/server.py:497]()
- Environment: `ONEDNN_MAX_CPU_ISA=AVX2` for GPU backends [ai_diffusion/backend/server.py:481]()

Sources: [ai_diffusion/backend/server.py:467-530]()

### Running and Monitoring

The `run()` coroutine [ai_diffusion/backend/server.py:531]() continuously monitors the server process:

```mermaid
flowchart TD
    start["run() task started"] --> check{"state == running?"}
    check -->|No| error["Error: invalid state"]
    check -->|Yes| read["Read stdout line"]
    
    read --> log["Log to server_logger"]
    log --> more{"More lines?"}
    
    more -->|Yes| read
    more -->|No| wait["Wait for process exit"]
    
    wait --> code{"Exit code?"}
    code -->|0| success["Log success"]
    code -->|non-zero| err["Log error"]
    
    success --> cleanup
    err --> cleanup
    cleanup["state = stopped<br/>_process = None"]
    
    error --> cleanup
```

**Error Handling:**

The server monitors stdout continuously and logs all output to `server_logger` [ai_diffusion/backend/server.py:537](). If the process exits unexpectedly during startup, it captures error output and raises an exception with a parsed error message via `parse_common_errors` [ai_diffusion/backend/server.py:526]().

Sources: [ai_diffusion/backend/server.py:531-552]()

### Stopping the Server

The `stop()` method [ai_diffusion/backend/server.py:553]() gracefully terminates the server:

1. Asserts `state == running` [ai_diffusion/backend/server.py:554]()
2. Calls `process.terminate()` to send SIGTERM [ai_diffusion/backend/server.py:560]()
3. Waits up to 5 seconds for the `run()` task to complete [ai_diffusion/backend/server.py:563]()
4. On timeout, logs a warning but continues [ai_diffusion/backend/server.py:568]()

The `terminate()` method provides a non-async alternative that forcefully kills the process without waiting [ai_diffusion/backend/server.py:570-572]().

Sources: [ai_diffusion/backend/server.py:553-572]()

## Integration with Root Orchestration

The `Server` instance is managed by the `Root` singleton [ai_diffusion/model/root.py]() and accessed through `Connection` [ai_diffusion/model/connection.py]().

```mermaid
flowchart LR
    Root["Root Singleton"] --> Connection["Connection"]
    Connection --> Server["Server"]
    
    UI["Settings UI"] -.->|"configure"| Settings["settings.server_mode<br/>settings.server_backend<br/>settings.server_path"]
    
    Settings -.->|"read"| Server
    
    Server --> ComfyUI["ComfyUI Process"]
    
    Connection -->|"when ServerMode.managed"| Start["start() / stop()"]
    Start --> ComfyUI
```

**Creation and Configuration:**

- `Root._server` is created during `Root.__init__()` with path from `settings.server_path` [ai_diffusion/model/root.py]()
- Backend is set from `settings.server_backend` (CUDA, CPU, DirectML, MPS, XPU, ROCm) [ai_diffusion/backend/server.py:91]()
- Only used when `settings.server_mode == ServerMode.managed` [ai_diffusion/settings.py:108-114]()

Sources: [ai_diffusion/backend/server.py:70-76](), [ai_diffusion/ui/server.py:40-41]()

## Installation Progress Reporting

All long-running operations (`install()`, `download()`, `upgrade()`, `verify()`, `uninstall()`) use a callback-based progress reporting system using `InstallationProgress` [ai_diffusion/backend/server.py:60-67]().

```mermaid
classDiagram
    class InstallationProgress {
        +str stage
        +DownloadProgress|tuple~int,int~|None progress
        +str message
    }
    
    class DownloadProgress {
        +float received
        +float total
        +float speed
        +float value
    }
    
    class Callback {
        <<type>>
        Callable[[InstallationProgress], None]
    }
    
    InstallationProgress --> DownloadProgress : "optional"
    Callback ..> InstallationProgress : "receives"
```

**Progress Stages:**

Common stage names include:
- `"Installing"`: Generic installation step [ai_diffusion/backend/server.py:177]()
- `"Downloading <name>"`: File download in progress [ai_diffusion/backend/server.py:348]()
- `"Installing <name>"`: Package installation (PyTorch, ComfyUI, custom nodes) [ai_diffusion/backend/server.py:191]()
- `"Verifying model files"`: SHA256 verification [ai_diffusion/backend/server.py:581]()
- `"Uninstalling"`: Removal in progress [ai_diffusion/backend/server.py:649]()

Sources: [ai_diffusion/backend/server.py:60-67](), [ai_diffusion/backend/server.py:340-403]()

## Model Verification and Repair

The Server provides integrity checking for downloaded model files via `verify()` [ai_diffusion/backend/server.py:573]().

```mermaid
flowchart TD
    start["verify(callback)"] --> thread["Run in thread"]
    thread --> scan["Scan all resources<br/>in path and comfy_dir"]
    
    scan --> iter["For each model file"]
    iter --> hash["Compute SHA256"]
    hash --> compare{"Hash matches<br/>expected?"}
    
    compare -->|Yes| next1["Continue"]
    compare -->|No| record["Record VerificationStatus<br/>(mismatch)"]
    
    record --> next1
    next1 --> more1{"More files?"}
    more1 -->|Yes| iter
    more1 -->|No| return["Return list of errors"]
    
    return --> fix{"User requests<br/>fix_models()?"}
    fix -->|Yes| remove["Remove corrupted files"]
    remove --> download["Re-download from URLs"]
    download --> verify2["Verify again"]
```

**Verification States:**

- `in_progress`: Currently computing hash [ai_diffusion/backend/resources.py:34]()
- `mismatch`: Hash doesn't match expected SHA256 [ai_diffusion/backend/resources.py:35]()
- `error`: File not found or read error [ai_diffusion/backend/resources.py:36]()

Sources: [ai_diffusion/backend/server.py:573-646](), [ai_diffusion/backend/resources.py:34-36]()

---

