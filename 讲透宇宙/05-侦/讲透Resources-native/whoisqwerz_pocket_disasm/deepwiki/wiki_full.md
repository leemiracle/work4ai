# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_disasm/__init__.py](pocket_disasm/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



Pocket Disasm is a lightweight, agent-first control layer designed for headless binary analysis via the IDA Pro MCP toolset [README.md:5-10]. It exposes a single unified HTTP-based Model Context Protocol (MCP) endpoint (`/mcp`) that multiplexes requests across multiple isolated IDALib worker processes [README.md:25-27, 78-82]. By wrapping IDALib and a pinned revision of `mrexodia/ida-pro-mcp`, Pocket Disasm enables coding agents to concurrently open, analyze, switch, save, and close multiple binaries without launching interactive GUI windows for each file [README.md:25-33, 65].

The system architecture bridges client-facing MCP tools (`idb_open`, `idb_select`, `decompile`, etc.) to dedicated background workers, isolating process memory spaces and managing analysis lifecycles [README.md:124-147].

```mermaid
flowchart TD
    Client[""Coding Agent / MCP Client""] -->|"HTTP POST /mcp"| Router[""UnifiedMcpRouter<br/>pocket_disasm.router""]
    Router -->|"Session Binding"| Supervisor[""MultiSessionSupervisor<br/>pocket_disasm.supervisor""]
    Supervisor -->|"Spawns Process"| Worker1[""BackendProcess (IDALib)<br/>Binary A""]
    Supervisor -->|"Spawns Process"| Worker2[""BackendProcess (IDALib)<br/>Binary B""]

    subgraph CodeSpace ["Code Entity Space"]
        Router
        Supervisor
        Worker1
        Worker2
    end
```
**Sources:** `README.md:25-33`, `pyproject.toml:13-18`

---

## Code Entity Mapping & System Topology

To bridge natural language concepts to the codebase, the following diagram maps high-level system components to their corresponding Python package modules, entry points, and configuration files defined in `pyproject.toml` and the package structure.

```mermaid
flowchart LR
    CLI[""pocket (CLI Entrypoint)<br/>pocket_disasm.cli""] --> App[""TUI Control Center<br/>pocket_disasm.tui""]
    CLI --> Daemon[""Background Daemon<br/>pocket_disasm.daemon""]
    Daemon --> Supervisor[""MultiSessionSupervisor<br/>pocket_disasm.supervisor""]
    Supervisor --> Worker[""BackendProcess<br/>pocket_disasm.backend""]
    Pkg[""Project Configuration<br/>pyproject.toml""] -.-> CLI

    subgraph PkgScope ["pyproject.toml"]
        Pkg
    end

    subgraph RuntimeScope ["pocket_disasm Package"]
        CLI
        App
        Daemon
        Supervisor
        Worker
    end
```
**Sources:** `pyproject.toml:20-22`, `pocket_disasm/__init__.py:1-4`, `README.md:111-122`

---

## 1.1. Getting Started & Installation

Pocket Disasm provides automated provisioning via PowerShell installation scripts (`install.cmd` and `install.ps1`) that establish an isolated Python virtual environment under `%LOCALAPPDATA%\PocketDisasm`, install pinned dependencies, register executable shims (`pocket` and `pocket-disasm`), and update the user `PATH` [README.md:39-56]. Post-installation diagnostics and doctor checks validate the local Python runtime, IDA directory structure, and `idalib.dll` accessibility.

For detailed instructions on installation scripts, virtual environment provisioning, doctor diagnostics, uninstall/repair workflows, and IDA path configuration, see [Getting Started & Installation](#1.1).

**Sources:** `README.md:39-56`, `pyproject.toml:13-18`

---

## 1.2. Packaging & Project Configuration

The project metadata, dependencies, build system requirements, and console scripts are defined in `pyproject.toml` [pyproject.toml:1-29]. Pocket Disasm pins critical upstream dependencies including a specific commit archive of `ida-pro-mcp` and `idapro==0.0.7`, alongside Textual and Rich for the terminal control center [pyproject.toml:13-18]. Entry points map the `pocket` and `pocket-disasm` commands to `pocket_disasm.cli:main` [pyproject.toml:20-22]. Package assets such as ASCII art templates are bundled via package data configurations [pyproject.toml:27-28].

For complete details on project metadata, pinned package versions, script entrypoints, packaging assets, and repository conventions (`.gitattributes`, `.gitignore`, `LICENSE`), see [Packaging & Project Configuration](#1.2).

**Sources:** `pyproject.toml:1-29`, `pocket_disasm/__init__.py:1-4`

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.cmd](install.cmd)
- [install.ps1](install.ps1)
- [pocket.cmd](pocket.cmd)
- [tests/test_installer.py](tests/test_installer.py)

</details>



## Purpose and Scope
This document specifies the technical architecture, execution flow, and implementation details for installing, repairing, updating PATH variables, and provisioning the environment for `pocket_disasm` on Windows systems. It details the interaction between the bootstrap scripts (`install.cmd`, `install.ps1`), Python virtual environment provisioning, global command-line shim generation, IDA directory configuration, and diagnostic verification.

---

## 1. Installation Workflow & Architecture

The installation sequence is initiated through a batch wrapper `install.cmd` which delegates execution to the core PowerShell script `install.ps1`. The installer provisions an isolated Python runtime, installs the package and its pinned dependencies, configures global command line shims, registers paths, and invokes system diagnostics.

```mermaid
graph TD
    User["User Invocation"] -->|Runs| InstallCmd["install.cmd"]
    InstallCmd -->|Executes| InstallPs1["install.ps1"]
    
    subgraph Initialization["Setup & Environment"]
        InstallPs1 -->|Finds Python| FindPython["Find-Python"]
        FindPython -->|Missing?| Winget["winget install Python.Python.3.12"]
        InstallPs1 -->|Provisions| Venv["venv Provisioning (%LOCALAPPDATA%\PocketDisasm\venv)"]
        Venv -->|Installs| PipInstall["pip install Package & Pinned Deps"]
    end

    subgraph ShimsAndPath["Path & Shims"]
        PipInstall -->|Generates Shims| Shims["pocket.cmd & pocket-disasm.cmd in bin"]
        Shims -->|Updates Environment| UpdatePath["Update-UserPath"]
    end

    subgraph Validation["Verification & Launch"]
        UpdatePath -->|Configures IDA| IdaConfig["pocket_disasm config --ida-dir"]
        IdaConfig -->|Runs Diagnostics| Doctor["pocket_disasm doctor"]
        Doctor -->|Launches Control Center| Control["pocket_disasm control"]
    end
```
*Sources: [install.cmd:1-4](), [install.ps1:1-151]()*

---

## 2. Bootstrap Scripts and PowerShell Implementation

The installation pipeline begins with [install.cmd](), which bypasses execution policy restrictions to run [install.ps1]() with administrative or user-level context:

```cmd
@echo off
setlocal
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
exit /b %errorlevel%
```
*Sources: [install.cmd:1-4]()*

The PowerShell script [install.ps1]() accepts parameters controlling source paths, IDA integration, execution mode, and uninstallation [install.ps1:1-7]():
* `[string]$Source`: Source directory or package archive URL.
* `[string]$IdaDir`: Path to the local IDA Pro installation containing IDALib.
* `[switch]$NoLaunch`: Skips launching the TUI control center post-installation.
* `[switch]$Uninstall`: Triggers full removal of Pocket Disasm artifacts.

### Error Handling & Transcription
Execution is guarded by a global `trap` block that captures exceptions, formats stack/error details, writes them to `$ProductRoot\installer.log`, and outputs a diagnostic failure message before terminating with exit code `1` [install.ps1:15-32]().

```mermaid
graph TD
    Start["Start Install"] --> Transcript["Start-Transcript installer.log"]
    Transcript --> Executing["Execute Installation Steps"]
    Executing -->|Exception Thrown| TrapBlock["trap { Catch Exception }"]
    TrapBlock --> LogDetails["Write Error to installer.log"]
    LogDetails --> StopTranscript["Stop-Transcript"]
    StopTranscript --> ExitFail["Exit 1"]
    Executing -->|Success| SuccessEnd["Normal Completion"]
```
*Sources: [install.ps1:15-32]()*

---

## 3. Python Discovery & Virtual Environment Provisioning

The installer isolates runtime dependencies inside a dedicated virtual environment located at `%LOCALAPPDATA%\PocketDisasm\venv` [install.ps1:10-13]().

### Python Version Discovery (`Find-Python`)
The helper function `Find-Python` iterates over known command candidates (`py -3.12`, `py -3.11`, and `python`) to locate a compatible Python 3.11+ interpreter [install.ps1:46-60](). If no suitable interpreter is found and `winget.exe` is present, it automatically installs Python 3.12 for the current user [install.ps1:84-94]():

```powershell
function Find-Python {
    $commands = @(
        @{ Exe = "py"; Args = @("-3.12") },
        @{ Exe = "py"; Args = @("-3.11") },
        @{ Exe = "python"; Args = @() }
    )
    foreach ($candidate in $commands) {
        try {
            $arguments = $candidate.Args
            $path = & $candidate.Exe @arguments -c "import sys; print(sys.executable if sys.version_info >= (3,11) else '')" 2>$null
            if ($LASTEXITCODE -eq 0 -and $path) { return $path.Trim() }
        } catch { }
    }
    return $null
}
```
*Sources: [install.ps1:46-60]()*

Once `$BootstrapPython` is resolved, the installer provisions the virtual environment and installs the package alongside its pinned dependencies [install.ps1:96-108]():
1. Creates the venv at `$VenvRoot` using `& $BootstrapPython -m venv $VenvRoot` [install.ps1:99]().
2. Upgrades packaging utilities (`pip`, `setuptools`, `wheel`) [install.ps1:104]().
3. Installs the package source via `pip install --upgrade $Source` [install.ps1:106]().

*Sources: [install.ps1:46-108]()*

---

## 4. Shims, PATH Management, and Environment Integration

To expose `pocket` and `pocket-disasm` globally across user shells, the installer generates command-line batch shims inside the binary root directory (`$BinRoot`, pointing to `%LOCALAPPDATA%\PocketDisasm\bin`) [install.ps1:12]().

### Shim Generation
The following batch template is written to both `pocket.cmd` and `pocket-disasm.cmd` [install.ps1:109-120]():

```batch
@echo off
setlocal
if "%~1"=="" (
  "%LOCALAPPDATA%\PocketDisasm\venv\Scripts\python.exe" -m pocket_disasm control
) else (
  "%LOCALAPPDATA%\PocketDisasm\venv\Scripts\python.exe" -m pocket_disasm %*
)
exit /b %errorlevel%
```
*Sources: [install.ps1:109-120]()*

### User PATH Updates (`Update-UserPath`)
The `Update-UserPath` function reads the user-level `Path` environment variable from the registry, strips any stale entries matching `$BinRoot`, appends `$BinRoot` if `$Add` is true, and persists the modified string [install.ps1:39-44]():

```mermaid
graph TD
    GetEnv["[Environment]::GetEnvironmentVariable(Path, User)"] --> SplitPath["Split by ';' & Filter stale $BinRoot"]
    SplitPath --> CheckAdd{Add Flag True?}
    CheckAdd -->|Yes| AppendPath["Append $BinRoot"]
    CheckAdd -->|No| SkipAppend["Skip Append"]
    AppendPath --> SetEnv["[Environment]::SetEnvironmentVariable(Path, NewPath, User)"]
    SkipAppend --> SetEnv
```
*Sources: [install.ps1:39-44]()*

*Sources: [install.ps1:39-44](), [install.ps1:109-122]()*

---

## 5. IDA Directory Configuration & Diagnostics

If an IDA Pro installation path is supplied via the `-IdaDir` parameter, the installer automatically configures the runtime environment by invoking the configuration subcommand [install.ps1:124-128]():

```powershell
if ($IdaDir) {
    Write-Step "Saving the IDA installation"
    & $PythonExe -m pocket_disasm config --ida-dir $IdaDir
    if ($LASTEXITCODE -ne 0) { throw "The selected directory does not contain IDALib." }
}
```
*Sources: [install.ps1:124-128]()*

Following configuration, the installer runs the system diagnostic suite by executing `pocket_disasm doctor` to verify IDALib bindings, worker capabilities, and environment integrity [install.ps1:130-132]().

*Sources: [install.ps1:124-132]()*

---

## 6. Repair, Headless Execution, and Uninstallation

The installation script supports management operations for maintenance and removal:

* **Headless Installation (`-NoLaunch`)**: When specified, the installer skips the final invocation of the TUI control center (`pocket_disasm control`), returning immediately to the shell prompt [install.ps1:5, 149-151]().
* **Uninstallation (`-Uninstall`)**: When invoked with `-Uninstall`, the installer performs cleanup tasks [install.ps1:62-72]():
  1. Gracefully terminates any running background daemon via `& $PythonExe -m pocket_disasm stop` [install.ps1:64-66]().
  2. Removes `$BinRoot` from the user `Path` environment variable via `Update-UserPath $BinRoot $false` [install.ps1:67]().
  3. Recursively deletes the virtual environment (`$VenvRoot`) and binary directory (`$BinRoot`) [install.ps1:68-69]().

*Sources: [install.ps1:5](), [install.ps1:62-72](), [install.ps1:149-151]()*

---

# Page: Packaging & Project Configuration

# Packaging & Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose & Scope
This page details the packaging, project configuration, dependency specifications, repository hygiene rules, and licensing for `pocket_disasm`. It defines how the package is structured for distribution via `pyproject.toml`, how dependencies (including pinned external archives and wheel versions) are resolved, how entrypoints expose the command-line interface, how package data assets are bundled, and how git attributes and ignore rules govern the source tree.

Sources: [pyproject.toml:1-28](), [.gitattributes:1-8](), [.gitignore:1-63](), [LICENSE:1-21]()

---

## Project Metadata & Build System
The project uses modern Python packaging standards defined by PEP 517 and PEP 621. The build system relies on `setuptools` with `setuptools.build_meta` as the backend handler.

The project configuration defines:
- **Name**: `pocket-disasm` [pyproject.toml:6]()
- **Version**: `0.2.1` [pyproject.toml:7]()
- **Description**: A lightweight IDALib desktop shell with an IDA Pro MCP-compatible backend [pyproject.toml:8]()
- **Python Requirement**: `>=3.11` [pyproject.toml:10]()
- **License**: MIT [pyproject.toml:11]()

```mermaid
graph TD
    subgraph "Project Configuration Space"
        pyproj["pyproject.toml"] -->|Configures Build System| bs["setuptools.build_meta"]
        pyproj -->|Defines Package Metadata| meta["pocket-disasm v0.2.1"]
        pyproj -->|Targets Python Version| py["Python >=3.11"]
    end
```

Sources: [pyproject.toml:1-12]()

---

## Dependency Management & Pinned Packages
Dependencies are declared under the `[project]` table in `pyproject.toml`. They include critical third-party integrations, UI frameworks, and a specifically pinned commit archive for the Model Context Protocol (MCP) bridge.

The declared dependencies are:
1. `ida-pro-mcp`: Pinned to a specific commit archive (`ab7a648d344d9c7a368634a88abed69fee296c09.zip`) hosted on GitHub [pyproject.toml:14]().
2. `idapro`: Pinned to exact version `==0.0.7` [pyproject.toml:15]().
3. `rich`: Required for terminal styling, pinned to `>=13.7` [pyproject.toml:16]().
4. `textual`: Required for the Terminal Control Center (TUI), pinned to `>=6.0,<7` [pyproject.toml:17]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        depList["pyproject.toml dependencies"] -->|Archive URL| idamcp["ida-pro-mcp @ ab7a648d34"]
        depList -->|Exact Version| idapro["idapro==0.0.7"]
        depList -->|UI Framework| textual["textual>=6.0,<7"]
        depList -->|Terminal Rich Text| rich["rich>=13.7"]
    end
```

Sources: [pyproject.toml:13-18]()

---

## Entrypoints & Package Data
To make the CLI commands globally or locally accessible within virtual environments, `pyproject.toml` defines console script entrypoints mapping commands to package modules. Furthermore, package data assets (such as HTML templates or UI assets) are explicitly included.

- **Console Scripts**: Both `pocket` and `pocket-disasm` map directly to `pocket_disasm.cli:main` [pyproject.toml:20-22]().
- **Package Discovery**: Uses `setuptools.packages.find` scoped to `pocket_disasm*` [pyproject.toml:24-25]().
- **Package Data**: Bundles all files under `pocket_disasm/assets/*` [pyproject.toml:27-28]().

```mermaid
graph TD
    subgraph "Natural Language to Code Entity Space"
        scriptExec["pocket & pocket-disasm commands"] -->|Dispatches To| mainFunc["pocket_disasm.cli:main"]
        pkgData["Package Assets Rule"] -->|Bundles| assetFiles["pocket_disasm/assets/*"]
    end
```

Sources: [pyproject.toml:20-28]()

---

## Version Control & Repository Conventions
Repository hygiene and platform-independent text/binary handling are enforced via `.gitattributes` and `.gitignore`.

### Line Endings and Attribute Rules (`.gitattributes`)
- Default repository files use automatic normalization (`* text=auto`) [.gitattributes:1]().
- Source files (`.py`, `.toml`, `.md`, `.html`) enforce Unix line endings (`eol=lf`) [.gitattributes:2-5]().
- Windows script files (`.ps1`, `.cmd`) enforce Windows line endings (`eol=crlf`) [.gitattributes:7-8]().
- HTML assets under `pocket_disasm/assets/*.html` are excluded from GitHub Linguist language detection [.gitattributes:6]().

### Ignored Artifacts (`.gitignore`)
The ignore configuration prevents tracking of build intermediates, testing caches, local runtime state, temporary database files, and environment configurations:
- **Python Caches & Builds**: `__pycache__/`, `*.py[co]`, `.egg-info/`, `build/`, `dist/` [.gitignore:1-4,13-14]().
- **Virtual Environments**: `.venv/`, `venv/`, `env/` [.gitignore:15-17]().
- **IDB & Binary Artifacts**: IDA database files (`*.i64`, `*.idb`, `*.id0`, `*.id1`, `*.id2`), compiled binaries, dynamic libraries [.gitignore:32-49]().
- **Runtime & Session Data**: `sessions/`, `runtime/`, log files (`*.log`), PID files (`*.pid`) [.gitignore:51-54]().
- **IDE & Agent State**: `.idea/`, `.vscode/`, `.cursor/`, `.claude/`, `.codex/`, `.agents/`, `.mcp.json` [.gitignore:23-30]().

Sources: [.gitattributes:1-8](), [.gitignore:1-63]()

---

## Licensing
The software is distributed under the MIT License, granting free use, modification, and distribution rights with the standard inclusion of copyright and permission notices.

Sources: [LICENSE:1-21]()

---

# Page: MCP Router & Session Architecture

# MCP Router & Session Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_disasm/router.py](pocket_disasm/router.py)
- [pocket_disasm/supervisor.py](pocket_disasm/supervisor.py)

</details>



This page outlines the core architectural components responsible for multiplexing a single public Model Context Protocol (MCP) HTTP endpoint across isolated, multi-process IDALib background workers. Pocket Disasm decouples binary analysis so that multiple coding agents can simultaneously inspect, query, and decompile distinct binaries without blocking or sharing global state.

For deep technical specifications, refer to the child pages:
- [Unified Router and idb_* Tools](#2.1)
- [Multi-Session Supervisor](#2.2)
- [IDALib Worker Backend](#2.3)
- [MCP HTTP Transport](#2.4)

---

## 2.1 Unified Router and idb_* Tools

The unified router intercepts incoming MCP requests at a single HTTP endpoint and inspects transport session identifiers to bind clients to specific binary sessions (`pocket_disasm/router.py:110-158`). It injects specialized management tools (`idb_open`, `idb_list`, `idb_select`, `idb_close`, `idb_health`, `idb_wait`, `idb_save`, `idb_logs`) into the tool registry while forwarding standard tool and resource requests to the appropriate background worker `[pocket_disasm/router.py:21-108]`.

### Diagram: Router Tool Routing & Code Entities

Title: "Unified Router Component Mapping"

```mermaid
flowchart TD
    ClientReq["Incoming MCP Request"] --> Router["UnifiedMcpRouter (pocket_disasm/router.py)"]
    Router --> Check{"Tool Type?"}
    Check -->|Management Tool| Mgmt["idb_* Functions (idb_open, idb_select, etc.)"]
    Check -->|Analysis Tool| Forward["McpHttpClient Forwarding (pocket_disasm/transport.py)"]
    Mgmt --> Supervisor["MultiSessionSupervisor (pocket_disasm/supervisor.py)"]
    Forward --> Backend["BackendProcess (pocket_disasm/backend.py)"]
```

Sources: `pocket_disasm/router.py:21-158`, `pocket_disasm/supervisor.py:64-138`

For detailed information on session binding, tool catalogs, and argument forwarding, see [Unified Router and idb_* Tools](#2.1).

---

## 2.2 Multi-Session Supervisor

The `MultiSessionSupervisor` class owns and orchestrates independent IDALib execution contexts, preventing analysis calls from serializing across a single global interpreter lock or process `[pocket_disasm/supervisor.py:64-97]`. It manages workspace directory creation, dynamic TCP port allocation via socket probing, and process lifecycle states through `WorkerSession` objects `[pocket_disasm/supervisor.py:22-62]`.

### Diagram: Supervisor and Worker Lifecycle Entities

Title: "Supervisor Workflow and Lifecycle States"

```mermaid
stateDiagram-v2
    [*] --> starting: MultiSessionSupervisor.open_async()
    starting --> ready: _start_worker() succeeds
    starting --> failed: _start_worker() raises exception
    ready --> closed: close(name) called
    failed --> closed: close(name) called
    closed --> [*]
```

Sources: `pocket_disasm/supervisor.py:35-186`

For detailed information on port reservation, thread pooling, and waiting on auto-analysis, see [Multi-Session Supervisor](#2.2).

---

## 2.3 IDALib Worker Backend

Each isolated analysis target runs inside a dedicated child process spawned via `BackendProcess` (`pocket_disasm/backend.py`). The backend interfaces directly with IDALib, provisions per-worker log streams, monitors process health, and exposes internal JSON-RPC endpoints that the router communicates with `[pocket_disasm/supervisor.py:126-133]`.

For detailed information on worker process bootstrapping, status endpoints, and log collection, see [IDALib Worker Backend](#2.3).

---

## 2.4 MCP HTTP Transport

Communication between the unified router and individual IDALib worker backends is handled via JSON-RPC 2.0 messages over HTTP transport (`pocket_disasm/transport.py`). The transport layer manages HTTP client sessions, parses Server-Sent Events (SSE) data streams, handles request framing headers, and translates protocol errors into structured exceptions.

For detailed information on transport clients, JSON-RPC framing, and error handling, see [MCP HTTP Transport](#2.4).

---

# Page: Unified Router and idb_* Tools

# Unified Router and idb_* Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/router.py](pocket_disasm/router.py)
- [tests/test_router.py](tests/test_router.py)

</details>



## Purpose and Scope

The `UnifiedMcpRouter` class and its associated `idb_*` management tools form the core multiplexing layer of `pocket_disasm`. This architecture exposes a single, unified Model Context Protocol (MCP) endpoint to clients (such as coding agents or user interfaces) while internally dispatching tool calls and resource reads to multiple isolated, background IDALib worker processes. 

This page details the initialization of `UnifiedMcpRouter`, per-client session isolation via transport context binding, the complete suite of `idb_*` functions, and the dynamic rewriting of the MCP tool catalog.

Sources: `pocket_disasm/router.py:1-183`

---

## 1. Core Architecture and `UnifiedMcpRouter` Initialization

The router acts as a bridge between the shared MCP server instance and the `MultiSessionSupervisor`. When initialized, `UnifiedMcpRouter` registers custom management endpoints and hooks into the underlying JSON-RPC method registry.

```mermaid
graph TD
    Client["McpClient"] -->|"HTTP / SSE"| Server["MCP_SERVER"]
    Server -->|Interception| Router["UnifiedMcpRouter"]
    Router -->|Manages| Supervisor["MultiSessionSupervisor"]
    Router -->|Stores Bindings| ThreadLock["threading.RLock"]
    
    subCodeEntity["Code Entity Space"]
    RouterCode["pocket_disasm.router.UnifiedMcpRouter"] --> SupervisorCode["pocket_disasm.supervisor.MultiSessionSupervisor"]
    RouterCode --> RouterInit["__init__(supervisor, server)"]

    style Client fill:#fff,stroke:#000,stroke-width:1px
    style Server fill:#fff,stroke:#000,stroke-width:1px
    style Router fill:#fff,stroke:#000,stroke-width:1px
    style Supervisor fill:#fff,stroke:#000,stroke-width:1px
    style ThreadLock fill:#fff,stroke:#000,stroke-width:1px
    style RouterCode fill:#fff,stroke:#000,stroke-width:1px
    style SupervisorCode fill:#fff,stroke:#000,stroke-width:1px
    style RouterInit fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 1: Natural Language Space to Code Entity Space mapping for `UnifiedMcpRouter` initialization.*

During `__init__`, the router performs the following bootstrap actions:
1. Stores references to the `MultiSessionSupervisor` and the MCP server instance [pocket_disasm/router.py:135-143]().
2. Initializes client caches, session binding dictionaries, and a reentrant thread lock (`threading.RLock`) [pocket_disasm/router.py:144-146]().
3. Registers the `idb_*` management tools with the server using `self.server.tool(...)` [pocket_disasm/router.py:148-149]().
4. Overrides the server's registry methods for `tools/list`, `tools/call`, and `resources/read` to inject multi-session multiplexing and database argument forwarding [pocket_disasm/router.py:151-156]().
5. Enforces streamable HTTP sessions and sets the global `_ACTIVE_ROUTER` pointer [pocket_disasm/router.py:157-158]().

Sources: `pocket_disasm/router.py:110-159()`, `tests/test_router.py:63-108()`

---

## 2. Per-Client Session Binding and Isolation

To support multiple concurrent MCP clients (e.g., separate IDE extensions or agent sessions) interacting with distinct binaries simultaneously, `UnifiedMcpRouter` binds each active transport session ID to a specific database session name.

- **Context Identification**: `_context_id()` retrieves the current transport session ID from the underlying server or falls back to `"shared:fallback"` [pocket_disasm/router.py:164-165]().
- **Binding Management**: `bind_current(database: str)` associates the current transport context with a target database name under thread-safe locking [pocket_disasm/router.py:167-170]().
- **Lookup**: `selected_current()` returns the database name currently bound to the calling client session [pocket_disasm/router.py:171-174]().
- **Session Validation**: `require_session(database, *, ready)` resolves a given database name (or defaults to the client's currently bound session), validating that the underlying worker session exists, is active, and is not in a failed state [pocket_disasm/router.py:175-183]().

Sources: `pocket_disasm/router.py:160-183()`, `tests/test_router.py:87-108()`

---

## 3. The `idb_*` Management Tool Suite

The router defines eight primary management functions exposed directly as MCP tools. These tools allow clients to open binaries, inspect worker health, wait for auto-analysis, switch contexts, and close sessions.

| Function | Parameters | Description |
| :--- | :--- | :--- |
| `idb_open` | `input_path`, `session_id`, `wait` | Creates an independent IDALib worker process for a binary and binds it to the current client [pocket_disasm/router.py:21-33](). |
| `idb_list` | None | Enumerates all active binary sessions, their states, processes, and selection flags [pocket_disasm/router.py:35-44](). |
| `idb_select` | `database` | Selects a default database session for subsequent tool/resource calls by the calling client [pocket_disasm/router.py:47-54](). |
| `idb_close` | `database` | Stops a specific IDALib worker and releases its system process [pocket_disasm/router.py:57-63](). |
| `idb_health` | `database` (optional) | Returns readiness and process health metrics for a session [pocket_disasm/router.py:66-72](). |
| `idb_wait` | `database` (optional), `timeout` | Blocks execution until the target worker finishes startup and IDA auto-analysis [pocket_disasm/router.py:75-87](). |
| `idb_save` | `database` (optional), `path` (optional) | Triggers a save operation on the worker's current IDA database [pocket_disasm/router.py:89-97](). |
| `idb_logs` | `database`, `tail` | Retrieves recent startup and IDALib log lines for a given session [pocket_disasm/router.py:100-107](). |

Sources: `pocket_disasm/router.py:21-107()`

---

## 4. Tool Catalog Rewriting and Argument Forwarding

`UnifiedMcpRouter` maintains two distinct sets of tool metadata: `MANAGEMENT_TOOLS` (the `idb_*` wrappers) and `WORKER_MANAGEMENT_TOOLS` (low-level `idalib_*` controls which are hidden from the unified catalog in favor of multi-session management) [pocket_disasm/router.py:113-133]().

```mermaid
sequenceDiagram
    participant Client as "McpClient"
    participant Router as "UnifiedMcpRouter"
    participant Supervisor as "MultiSessionSupervisor"
    participant Worker as "McpHttpClient"

    Client->>Router: "tools/call(name='decompile', arguments={addr: '0x401000', database: 'sample'})"
    Router->>Supervisor: "get_session('sample')"
    Supervisor-->>Router: "WorkerSession"
    Router->>Worker: "call_tool('decompile', {addr: '0x401000'})"
    Worker-->>Router: "Tool Result"
    Router-->>Client: "Structured Response"
```

*Figure 2: Data flow sequence for forwarding tool execution requests to a target worker session.*

When a client requests `tools/list`, the router filters out low-level worker primitives and injects a `database` property into the input schemas of all standard analysis tools [tests/test_router.py:74-78](). When a client executes `tools/call`, the router extracts the target `database` argument (or falls back to `selected_current()`), routes the request to the corresponding `McpHttpClient` instance attached to that worker, and strips the routing metadata before invoking the remote tool [tests/test_router.py:80-84]().

Sources: `pocket_disasm/router.py:110-183()`, `tests/test_router.py:63-108()`

---

# Page: Multi-Session Supervisor

# Multi-Session Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/supervisor.py](pocket_disasm/supervisor.py)
- [tests/test_supervisor.py](tests/test_supervisor.py)

</details>



## Purpose and Scope

The `MultiSessionSupervisor` and `WorkerSession` components manage isolated IDALib-backed analysis worker processes (`BackendProcess`) concurrently. This module coordinates port allocation, workspace directory provisioning, thread pool concurrency limits (`max_workers`), session lifecycle transitions, and synchronization mechanisms required while workers execute independent IDA Pro disassembly and auto-analysis tasks.

Sources: [pocket_disasm/supervisor.py:1-186]()

---

## Core Data Structures and Classes

The supervisor architecture relies on two core constructs defined in `pocket_disasm/supervisor.py`: `WorkerSession`, a dataclass representing an active or closed worker instance, and `MultiSessionSupervisor`, which controls session lifecycles, thread concurrency, and resource allocation.

```
+---------------------------------------------------------------------------------+
|                           MultiSessionSupervisor                                |
|---------------------------------------------------------------------------------|
| - ida_dir: Path                                                                 |
| - host: str                                                                     |
| - base_port: int                                                                |
| - max_workers: int                                                              |
| - workspace_root: Path                                                          |
| - _sessions: dict[str, WorkerSession]                                           |
| - _lock: threading.RLock                                                        |
| - _executor: ThreadPoolExecutor                                                 |
|---------------------------------------------------------------------------------|
| + open_async(binary, name) -> WorkerSession                                     |
| + _spawn(binary, name) -> WorkerSession                                         |
| + _start_worker(session)                                                        |
| + list_sessions() -> list[WorkerSession]                                        |
| + get_session(name) -> WorkerSession | None                                     |
| + wait_session(name, timeout) -> WorkerSession                                  |
| + close(name) -> bool                                                           |
+---------------------------------------------------------------------------------+
         | manages (1 to N)
         v
+---------------------------------------------------------------------------------+
|                                 WorkerSession                                   |
|---------------------------------------------------------------------------------|
| - name: str                                                                     |
| - binary: Path | None                                                           |
| - port: int                                                                     |
| - backend: BackendProcess                                                       |
| - workspace: Path                                                               |
| - analysis_path: Path | None                                                    |
| - state: str ("starting" | "ready" | "failed" | "closed")                         |
| - error: str | None                                                             |
| - started_at: float                                                             |
| - cancelled: bool                                                               |
|---------------------------------------------------------------------------------|
| + endpoint (property) -> str                                                    |
| + as_dict() -> dict                                                             |
+---------------------------------------------------------------------------------+
```

Sources: [pocket_disasm/supervisor.py:35-97]()

---

## Port Allocation and Workspace Provisioning

When a new session is requested, the supervisor allocates an available local TCP port and establishes an isolated working directory.

### Port Allocation (`_free_port`)
The `_free_port` function iterates starting from `base_port` up to `65535`, skipping any ports already reserved by existing sessions. It probes bind availability using a local TCP socket:

```python
def _free_port(host: str, start: int, reserved: set[int]) -> int:
    for port in range(start, 65536):
        if port in reserved:
            continue
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                probe.bind((host, port))
                return port
        except OSError:
            continue
    raise RuntimeError("No free TCP port is available for a new IDALib worker")
```

### Workspace Provisioning
Workspaces provide complete isolation between concurrent analysis runs. If `workspace_root` is not explicitly passed during `MultiSessionSupervisor` initialization, it defaults to:
- Windows: `%LOCALAPPDATA%\PocketDisasm\sessions`
- Unix/macOS: `~/.cache/pocket-disasm/sessions`

Each session receives a unique workspace subdirectory combining the sanitized binary name and a random 8-character hex token (e.g., `sample-binary-a1b2c3d4`). When starting a session, the input binary is copied directly into this workspace so that IDA Pro creates its IDB database files locally within that isolated directory.

Sources: [pocket_disasm/supervisor.py:22-33](), [pocket_disasm/supervisor.py:86-91](), [pocket_disasm/supervisor.py:125-146]()

---

## Concurrency and Worker Capacity (`max_workers`)

The `MultiSessionSupervisor` prevents thread contention and resource exhaustion by bounding concurrency with `max_workers` (defaulting to 8). 

```
Title: "Supervisor Spawning and Concurrency Flow"
graph TD
    A["open_async(binary, name)"] --> B["_spawn(binary, name)"]
    B --> C{{"Live Sessions >= max_workers?"}}
    C -- Yes --> D["Raise RuntimeError Worker limit reached"]
    C -- No --> E["_unique_name(name, binary)"]
    E --> F["_free_port(host, base_port, reserved)"]
    F --> G["Create workspace Path"]
    G --> H["Instantiate BackendProcess"]
    H --> I["Create WorkerSession state='starting'"]
    I --> J["Submit _start_worker to ThreadPoolExecutor"]
    J --> K["Return WorkerSession to caller"]
```

Sources: [pocket_disasm/supervisor.py:73-79](), [pocket_disasm/supervisor.py:108-137](), [tests/test_supervisor.py:10-44]()

### Thread Pool and Reentrant Locks
- **`ThreadPoolExecutor`**: Worker initialization tasks (`_start_worker`) are submitted asynchronously to a `ThreadPoolExecutor` initialized with `max_workers` threads and thread name prefix `"pocket-worker-start"`.
- **`threading.RLock()`**: Session mutations, lookups, and state inspection are protected by a reentrant lock (`self._lock`) to ensure thread-safety across concurrent MCP router dispatch requests.

Sources: [pocket_disasm/supervisor.py:92-97](), [pocket_disasm/supervisor.py:115-136]()

---

## Lifecycle States and Auto-Analysis Synchronization

Each `WorkerSession` tracks its execution progress through discrete lifecycle states: `starting`, `ready`, `failed`, and `closed`.

| State | Description |
| :--- | :--- |
| `starting` | Session has been created, workspace initialized, and backend start task submitted to the thread pool. |
| `ready` | Worker backend process has successfully launched, bound to its port, and completed initial auto-analysis. |
| `failed` | An exception occurred during workspace setup or backend initialization; `error` attribute contains details. |
| `closed` | The worker process has been stopped and its resources released. |

Sources: [pocket_disasm/supervisor.py:35-47](), [tests/test_supervisor.py:28-28]()

### Waiting on Auto-Analysis and Initialization
Callers can block until a worker finishes loading and analyzing a binary by invoking `wait_session` or `wait_until_settled`. The polling loop inspects session states at 100ms intervals until the timeout expires:

```python
    def wait_session(self, name: str, timeout: float = 300.0) -> WorkerSession:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            session = self.get_session(name)
            if session is None:
                raise RuntimeError(f"Session not found: {name}")
            if session.state == "ready":
                return session
            if session.state == "failed":
                raise RuntimeError(session.error or f"Session failed: {name}")
            if session.state == "closed":
                raise RuntimeError(f"Session closed: {name}")
            time.sleep(0.1)
        raise TimeoutError(f"Timed out waiting for session {name!r}")
```

Sources: [pocket_disasm/supervisor.py:167-180]()

---

## State Transition Diagram

```
Title: "WorkerSession Lifecycle State Machine"
stateDiagram-v2
    [*] --> starting: open_async() / _spawn()
    starting --> ready: _start_worker() succeeds
    starting --> failed: Exception during backend start
    starting --> closed: Cancelled before start completes
    ready --> closed: close() / close_all()
    failed --> closed: close() / close_all()
    closed --> [*]
```

Sources: [pocket_disasm/supervisor.py:139-158](), [pocket_disasm/supervisor.py:182-186]()

---

# Page: IDALib Worker Backend

# IDALib Worker Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/backend.py](pocket_disasm/backend.py)
- [tests/test_backend.py](tests/test_backend.py)

</details>



## Purpose and Scope

The `BackendProcess` component manages individual `ida-pro-mcp` worker processes operating against IDALib. It handles process invocation, environment variable configuration (`IDADIR`), health checking, port probing, log stream buffering, and graceful teardown or process adoption. This backend acts as the low-level execution engine that the `MultiSessionSupervisor` invokes to isolate analysis tasks.

Sources: `pocket_disasm/backend.py:41-168`

---

## Core Class: `BackendProcess`

`BackendProcess` encapsulates the lifecycle of a single worker instance running the `ida_pro_mcp.idalib_server` module [pocket_disasm/backend.py:41-61]. 

### Key Attributes and Properties
* `ida_dir`: Path to the local IDA Pro installation directory containing binaries and python modules [pocket_disasm/backend.py:52].
* `host` and `port`: Network binding parameters for the worker's HTTP/MCP transport [pocket_disasm/backend.py:53-54].
* `unsafe` and `verbose`: Flags passed directly to the underlying `ida_pro_mcp` server CLI [pocket_disasm/backend.py:55-56].
* `process`: Internal handle to the active `subprocess.Popen` instance [pocket_disasm/backend.py:58].
* `logs`: A thread-safe bounded `deque` keeping the last 300 output lines [pocket_disasm/backend.py:59].
* `endpoint`: Property returning the fully formatted MCP endpoint URI (`http://{host}:{port}/mcp`) [pocket_disasm/backend.py:63-65].

Sources: `pocket_disasm/backend.py:41-65`

---

## Process Spawning and CLI Command Construction

When a worker needs to be launched, `BackendProcess.command()` constructs the execution vector using `sys.executable` to target the bundled `ida_pro_mcp.idalib_server` entry point [pocket_disasm/backend.py:67-83].

```python
def command(self, input_path: Path | None = None) -> list[str]:
    command = [
        sys.executable,
        "-m",
        "ida_pro_mcp.idalib_server",
        "--host",
        self.host,
        "--port",
        str(self.port),
    ]
    if self.verbose:
        command.append("--verbose")
    if self.unsafe:
        command.append("--unsafe")
    if input_path is not None:
        command.append(str(input_path.resolve()))
    return command
```

When `start()` is invoked, it configures the execution environment by injecting `IDADIR` and setting `PYTHONUNBUFFERED=1` to prevent stream buffering issues [pocket_disasm/backend.py:93-95]. On Windows platforms, it sets `subprocess.CREATE_NO_WINDOW` to suppress console flashing [pocket_disasm/backend.py:96-98].

Sources: `pocket_disasm/backend.py:67-108`

---

## Startup, Adoption, and Health Probing

Before spawning a new OS process, `BackendProcess.start()` probes whether the target port is already open using `port_is_open()` [pocket_disasm/backend.py:33-38, 88]:

1. **Port Adoption**: If an existing MCP server is already listening on `host:port`, the worker adopts the existing service (`self._owned = False`) instead of spawning a duplicate [pocket_disasm/backend.py:88-91].
2. **Process Spawning**: If the port is free, a new subprocess is launched and a background reader thread (`_read_logs`) is started [pocket_disasm/backend.py:99-111].
3. **Health Polling**: `start()` loops with a configurable timeout (default 30 seconds), checking `port_is_open()` and verifying that the subprocess has not unexpectedly exited (`self.process.poll()`) [pocket_disasm/backend.py:85, 113-121].
4. **Startup Error Interception**: If the process crashes during startup, the last 12 lines of output are captured and parsed via `_friendly_startup_error()` to provide actionable diagnostics for missing licenses or uninitialized IDAPython bindings [pocket_disasm/backend.py:17-30, 117-120].

Sources: `pocket_disasm/backend.py:33-38, 85-124`

```mermaid
sequenceDiagram
    participant Supervisor as MultiSessionSupervisor
    participant BP as BackendProcess
    participant Socket as port_is_open
    participant Sub as subprocess.Popen

    Supervisor->>BP: start(input_path, timeout)
    BP->>Socket: port_is_open(host, port)
    alt Port already open
        Socket-->>BP: True
        Note over BP: Adopt existing server (self._owned = False)
    else Port closed
        Socket-->>BP: False
        BP->>Sub: Popen(command, env={IDADIR:...})
        BP->>BP: Spawn _read_logs thread
        loop Until timeout or port opens
            BP->>Socket: port_is_open(host, port)
            alt Port is now open
                Socket-->>BP: True
            else Process died
                BP->>BP: Collect logs & raise BackendError
            end
        end
    end
```
Sources: `pocket_disasm/backend.py:33-124`

---

## Log Management and Buffering

Output streaming from `ida-pro-mcp` is captured asynchronously by `BackendProcess._read_logs()` [pocket_disasm/backend.py:125-143]:

* Standard output and standard error are merged via `stderr=subprocess.STDOUT` during process creation [pocket_disasm/backend.py:102].
* Each line read from `process.stdout` is stripped, appended to the memory ring-buffer `self.logs` (capped at 300 lines), and optionally written out to a persistent `log_path` file if configured [pocket_disasm/backend.py:131-139].

Sources: `pocket_disasm/backend.py:102, 125-143`

---

## Status and Teardown

`BackendProcess` provides two methods for monitoring and terminating worker resources:

* `status()`: Returns a dictionary summarizing health metrics including `running`, `owned`, `pid`, `endpoint`, and `exit_code` [pocket_disasm/backend.py:144-153].
* `stop()`: If the process is owned, it sends `terminate()`, waits up to 8 seconds, and issues a forced `kill()` if the process fails to exit gracefully. It then joins the reader thread and closes file descriptors [pocket_disasm/backend.py:154-168].

Sources: `pocket_disasm/backend.py:144-168`

---

## Component Architecture to Code Space Mapping

The following diagram bridges the natural language concepts of worker management to their exact symbols and functions defined in `pocket_disasm/backend.py`.

```mermaid
graph TD
    subgraph "Natural Language & Control Plane"
        StartReq["Start Worker Request"] --> BPStart["BackendProcess.start()"]
        StatusReq["Query Worker Status"] --> BPStatus["BackendProcess.status()"]
        StopReq["Teardown Worker"] --> BPStop["BackendProcess.stop()"]
    end

    subgraph "Code Entity Space (pocket_disasm/backend.py)"
        BPStart --> PortCheck["port_is_open()"]
        PortCheck -->|False| PopenCall["subprocess.Popen()"]
        PopenCall --> ReadLogs["BackendProcess._read_logs()"]
        PopenCall --> ErrHandler["_friendly_startup_error()"]
        
        BPStatus --> PortCheckStatus["port_is_open()"]
        BPStatus --> DictOut["Status Dictionary Return"]

        BPStop --> TerminateCall["process.terminate()"]
        TerminateCall --> KillCall["process.kill()"]
        BPStop --> JoinReader["_reader.join()"]
    end
```
Sources: `pocket_disasm/backend.py:17-168`

---

# Page: MCP HTTP Transport

# MCP HTTP Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/transport.py](pocket_disasm/transport.py)
- [tests/test_transport.py](tests/test_transport.py)

</details>



This page details the MCP HTTP transport layer implemented in `pocket_disasm/transport.py`. This module provides the client infrastructure used by the Pocket Disasm router to communicate with isolated IDALib worker backends via Model Context Protocol (MCP) over HTTP. It handles JSON-RPC 2.0 message framing, session state preservation, Server-Sent Events (SSE) parsing, tool result extraction, and transport-level error handling.

---

## JSON-RPC 2.0 Framing & Session Management

The transport layer centers around the `McpHttpClient` class defined in `pocket_disasm/transport.py:51-132`. This client manages a persistent connection context to an individual IDALib worker endpoint, ensuring thread-safe request serialization and state management.

`McpHttpClient` uses an `RLock` to synchronize calls across threads and track protocol state `[pocket_disasm/transport.py:54-60]`. When communicating with a worker, it attaches JSON-RPC 2.0 envelopes containing a dynamically incrementing request identifier `[pocket_disasm/transport.py:89-100]`. Session continuity is maintained via the `Mcp-Session-Id` HTTP header, which is captured from worker responses and echoed back on subsequent requests `[pocket_disasm/transport.py:67-78]`.

```
Title: "McpHttpClient Request and Session Flow"

graph TD
    ClientCaller["Client Caller"] -->| "call_tool / request" | ClientLock["McpHttpClient._lock"]
    ClientLock -->| "Build JSON-RPC Payload" | ClientPost["McpHttpClient._post"]
    ClientPost -->| "Add Mcp-Session-Id Header" | HTTPReq["urllib.request.urlopen"]
    HTTPReq -->| "HTTP Response" | CaptureSession["Extract Mcp-Session-Id Header"]
    CaptureSession -->| "Parse Body" | ParseResp["parse_mcp_response"]
    ParseResp -->| "Return Result / Raise Error" | ClientCaller
```

Sources: `[pocket_disasm/transport.py:51-116]()`

---

## Server-Sent Events (SSE) Parsing

MCP workers may return responses encoded as Server-Sent Events (SSE) or standard JSON payloads. The `parse_mcp_response` function handles both formats seamlessly `[pocket_disasm/transport.py:14-28]`.

If the response content type indicates `text/event-stream` or the payload begins with event prefixes, `parse_mcp_response` iterates through the lines, extracts `data:` payloads, filters out control markers like `[DONE]`, parses the JSON objects, and returns the final message in the stream `[pocket_disasm/transport.py:19-28]`. Otherwise, it decodes the raw text directly as JSON `[pocket_disasm/transport.py:28]`.

| Input Format | Detection Mechanism | Parsing Strategy |
| :--- | :--- | :--- |
| Standard JSON | `content_type` lacks SSE indicators / plain text | `json.loads(text)` `[pocket_disasm/transport.py:28]` |
| Server-Sent Events | `text/event-stream` or starts with `event:` / `data:` | Scan lines for `data:`, parse JSON, return latest `[pocket_disasm/transport.py:19-28]` |
| Empty Response | Whitespace or empty body | Returns empty dictionary `{}` `[pocket_disasm/transport.py:16-18]` |

Sources: `[pocket_disasm/transport.py:14-28]()`

---

## Tool Execution & Result Extraction

Tool execution results returned by workers are processed via `extract_tool_result` and guarded against execution failures using `McpTransportError` `[pocket_disasm/transport.py:10-48]`.

```
Title: "Tool Extraction and Error Handling Flow"

graph TD
    ToolCall["McpHttpClient.call_tool"] -->| "call_tool_raw" | RequestExec["McpHttpClient.request"]
    RequestExec -->| "Raw Response Dict" | ExtractResult["extract_tool_result"]
    ExtractResult -->| "isError == True" | RaiseTransportError["raise McpTransportError"]
    ExtractResult -->| "structuredContent present" | ReturnStructured["Return Structured Result"]
    ExtractResult -->| "text content items" | ParseTextContent["Parse Text / JSON Content"]
    ParseTextContent -->| "Success" | ReturnParsed["Return Parsed Output"]
```

When a tool invocation returns `isError: true`, `extract_tool_result` inspects the error content and raises an `McpTransportError` containing the failure message `[pocket_disasm/transport.py:31-35]`. If successful, it checks for `structuredContent` or parses standard text blocks, attempting secondary JSON parsing on single text payloads where appropriate `[pocket_disasm/transport.py:36-48]`.

Sources: `[pocket_disasm/transport.py:10-48]`, `[pocket_disasm/transport.py:117-126]()`

---

# Page: CLI, Daemon & Lifecycle

# CLI, Daemon & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/cli.py](pocket_disasm/cli.py)
- [pocket_disasm/daemon.py](pocket_disasm/daemon.py)
- [tests/test_daemon.py](tests/test_daemon.py)

</details>



## Purpose & Scope
This page provides a high-level overview of how users and external agents drive `pocket_disasm` through the command line interface, manage the background daemon lifecycle, handle persistent configuration, collect diagnostics, and perform self-updates. 

As a parent page, it summarizes the core subsystems and points to dedicated child pages for deep technical details.

Sources: `pocket_disasm/cli.py:1-492`, `pocket_disasm/daemon.py:1-178`

---

## Architectural Overview

The CLI and daemon infrastructure coordinate command routing, process state management, background output redirection, and diagnostics storage.

```mermaid
graph TD
    User["User / Agent"] --> CLI["cli.py:__main__ dispatch"]
    CLI --> Commands["Command Handlers"]
    Commands -->|serve| Supervisor["MultiSessionSupervisor"]
    Commands -->|start/stop| Daemon["daemon.py:start_daemon / stop_daemon"]
    Commands -->|doctor/config| Config["config.py:Settings"]
    Daemon --> RuntimeDir["%LOCALAPPDATA%\\PocketDisasm"]
    RuntimeDir --> Pid["pocket-disasm.pid"]
    RuntimeDir --> Logs["pocket-disasm.out.log / err.log"]
    RuntimeDir --> Events["events.log"]
```

Sources: `pocket_disasm/cli.py:1-492`, `pocket_disasm/daemon.py:1-178`

---

## Command Line Interface (#3.1)

The command line interface (`pocket_disasm/cli.py`) handles argument parsing and subcommand dispatch for managing the system [pocket_disasm/cli.py:1-491](). Subcommands include `control` for launching the Textual TUI [pocket_disasm/cli.py:113-118](), `serve` for starting the MCP server, `doctor` for environment checks [pocket_disasm/cli.py:71-91](), and `start`/`stop`/`restart` for background daemon control.

For details, see [Command Line Interface](#3.1).

Sources: `pocket_disasm/cli.py:1-492`

---

## Daemon Lifecycle (#3.2)

Background execution relies on PID files, cross-platform process probing (`kernel32.OpenProcess` on Windows [pocket_disasm/daemon.py:54-83]() and `os.kill` on POSIX [pocket_disasm/daemon.py:84-88]()), port availability checks, and log redirection. `start_daemon` spawns the server process with detached stdout/stderr streams [pocket_disasm/daemon.py:149-177](), while `stop_daemon` terminates processes gracefully or forcefully [pocket_disasm/daemon.py:129-147]().

```mermaid
graph TD
    Start["start_daemon()"] --> Spawn["subprocess.Popen()"]
    Spawn --> Redirect["Redirect to out/err logs"]
    Inspect["inspect_daemon()"] --> ReadPid["read_pidfile()"]
    ReadPid --> CheckProc["process_is_running()"]
    CheckProc --> Active["DaemonState(running=True)"]
    Stop["stop_daemon()"] --> Term["taskkill / SIGTERM"]
    Term --> Clean["remove_pidfile()"]
```

Sources: `pocket_disasm/daemon.py:1-178`

---

## Configuration & Settings (#3.3)

Persistent runtime configuration is managed by the `Settings` class [pocket_disasm/config.py](), which serializes properties like `ida_dir`, `host`, `port`, `base_port`, and `max_workers` to `config.json` inside the runtime directory located under `%LOCALAPPDATA%\PocketDisasm` on Windows [pocket_disasm/config.py]().

For details, see [Configuration & Settings](#3.3).

Sources: `pocket_disasm/config.py:1-200`

---

## Diagnostics & Event Logging (#3.4)

System activity, errors, and daemon lifecycle events are recorded using structured event logging (`append_event`, `append_exception`) stored in `events.log` alongside `pocket-disasm.out.log` and `pocket-disasm.err.log` [pocket_disasm/diagnostics.py]() [pocket_disasm/daemon.py:154-155](). These logs power diagnostic inspections and live log viewing in the CLI and TUI.

For details, see [Diagnostics & Event Logging](#3.4).

Sources: `pocket_disasm/diagnostics.py:1-150`, `pocket_disasm/daemon.py:149-178`

---

## Self-Update Mechanism (#3.5)

The self-update module (`pocket_disasm/updates.py`) checks GitHub releases for newer package versions (`UpdateInfo`), handles in-place package reinstallation, preserves existing user configuration, and coordinates seamless restarts of the TUI or background daemon.

For details, see [Self-Update Mechanism](#3.5).

Sources: `pocket_disasm/updates.py:1-120`

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/__main__.py](pocket_disasm/__main__.py)
- [pocket_disasm/cli.py](pocket_disasm/cli.py)

</details>



## Purpose and Scope
This page details the implementation of the Command Line Interface (CLI) for `pocket_disasm`, hosted via `pocket_disasm/__main__.py` [pocket_disasm/__main__.py:1-3]() and driven by `pocket_disasm/cli.py` [pocket_disasm/cli.py:1-175](). The CLI provides unified entry points for configuring the system, inspecting dependencies, controlling background daemons, launching the terminal control center (TUI), and integrating with external coding agents.

## Module Dispatch and Entry Point
The package execution is dispatched directly from the module runner `__main__.py`, which imports and executes the `main()` routine defined in the CLI module:

```python
from .cli import main

raise SystemExit(main())
```
*Sources: `pocket_disasm/__main__.py:1-3`*

The CLI uses Python's standard `argparse` library to route subcommands (`doctor`, `config`, `control`, `status`, `start`, `stop`, `restart`, `serve`, `logs`, `port`, `integrate`). Each subcommand delegates to a specific command handler function (e.g., `command_doctor`, `command_config`, `command_control`).

```mermaid
graph TD
    A["python -m pocket_disasm"] --> B["__main__.py"]
    B --> C["cli.py:main()"]
    C --> D{"argparse dispatch"}
    D --> E["command_doctor()"]
    D --> F["command_config()"]
    D --> G["command_control()"]
    D --> H["command_status()"]
    D --> I["command_start()"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Title: CLI Dispatch Architecture*
*Sources: `pocket_disasm/__main__.py:1-3`, `pocket_disasm/cli.py:1-175`*

## Subcommand Reference & Implementation

### Diagnostics (`doctor`)
The `command_doctor` function evaluates the runtime environment. It checks package versions (such as `ida-pro-mcp` and `idapro`), verifies the presence of an IDA installation directory containing `idalib.dll`, and inspects the daemon status via `inspect_daemon()` [pocket_disasm/cli.py:71-91]().

```python
def command_doctor(args: argparse.Namespace) -> int:
    settings = Settings.load()
    ida_dir = discover_ida_dir(args.ida_dir, settings)
    mcp_version = _package_version("ida-pro-mcp")
    ...
```
*Sources: `pocket_disasm/cli.py:71-91`*

### Configuration (`config`)
The `command_config` subcommand updates persistent configuration properties such as `ida_dir`, `base_port`, `port`, and `max_workers` using `Settings` [pocket_disasm/cli.py:94-110](). Validated paths are persisted to disk and logged using `append_event`.

### Terminal Control Center (`control`)
The `command_control` subcommand launches the Textual-based interactive TUI dashboard by calling `run_control_center` from the `.ui` module, optionally accepting custom ASCII art paths [pocket_disasm/cli.py:113-118]().

### Daemon Lifecycle (`start`, `stop`, `restart`, `status`)
Daemon control commands manage background operational processes:
- `command_status` inspects current daemon health by querying the MCP endpoint via `McpHttpClient` and enumerating available tools (`tools/list`) [pocket_disasm/cli.py:120-136]().
- `command_start` checks if the daemon is active using `inspect_daemon()`, spawns a background worker process via `start_daemon()`, and polls until the endpoint responds [pocket_disasm/cli.py:159-175]().

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant CLI as "pocket_disasm/cli.py"
    participant Daemon as "pocket_disasm/daemon.py"
    participant Transport as "pocket_disasm/transport.py"

    User->>CLI: "pocket start"
    CLI->>Daemon: "inspect_daemon(settings)"
    alt Daemon already running
        Daemon-->>CLI: "running = True"
        CLI-->>User: "Already running message"
    else Daemon stopped
        CLI->>Daemon: "start_daemon(_serve_args_from_namespace)"
        Daemon-->>CLI: "subprocess.Popen object"
        loop Health Check Poll
            CLI->>Daemon: "inspect_daemon(settings)"
            Daemon-->>CLI: "endpoint ready"
        end
        CLI-->>User: "Started successfully"
    end
```
*Title: Start Daemon Sequence*
*Sources: `pocket_disasm/cli.py:120-175`, `pocket_disasm/daemon.py`*

### Interactive IDA Discovery
If an IDA directory is not configured when required, `_resolve_ida` prompts the user interactively via `stdin` to supply a valid path containing `idalib.dll`, automatically saving it to user configuration settings upon validation [pocket_disasm/cli.py:47-69]().

```python
def _resolve_ida(args: argparse.Namespace, settings: Settings) -> Path:
    ida_dir = discover_ida_dir(getattr(args, "ida_dir", None), settings)
    if ida_dir is not None:
        return ida_dir
    if sys.stdin.isatty():
        ...
```
*Sources: `pocket_disasm/cli.py:47-69`*

*Sources: `pocket_disasm/__main__.py:1-3`, `pocket_disasm/cli.py:1-175`*

---

# Page: Daemon Lifecycle

# Daemon Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/daemon.py](pocket_disasm/daemon.py)
- [tests/test_daemon.py](tests/test_daemon.py)

</details>



## Purpose and Scope
This page details the implementation of background daemon management, process supervision, PID file handling, cross-platform process and port probing, log redirection, and start/stop operations within `pocket_disasm`. The lifecycle functions enable robust tracking and control of the unified MCP server background worker process.

Sources: `pocket_disasm/daemon.py:1-178`

---

## PID File Operations
The daemon uses a file-system based lock/tracking pattern via PID files stored in the runtime directory. The core utilities handle reading, writing, and unlinking these files.

- `pidfile_path()`: Resolves the target path for the daemon PID file (`pocket-disasm.pid`) within the runtime configuration directory (`[pocket_disasm/daemon.py:24-25]()`).
- `read_pidfile(path)`: Reads and parses an integer PID from the given path, gracefully returning `None` if the file is missing, unreadable, or malformed (`[pocket_disasm/daemon.py:28-33]`).
- `write_pidfile(pid, path)`: Writes either the provided PID or the current process ID (`os.getpid()`) to the target PID file, ensuring parent directories exist (`[pocket_disasm/daemon.py:36-40]`).
- `remove_pidfile(path)`: Unlinks the PID file, ignoring any `OSError` if the file does not exist (`[pocket_disasm/daemon.py:43-49]`).

```mermaid
graph TD
    A["pidfile_path()"] --> B["runtime_dir() / pocket-disasm.pid"]
    C["write_pidfile()"] --> D["Ensure Parent Exists"]
    D --> E["Write PID String"]
    F["read_pidfile()"] --> G["Read Text & Parse int"]
    H["remove_pidfile()"] --> I["Unlink Path"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: PID File Operations Data Flow*

Sources: `pocket_disasm/daemon.py:24-49`, `tests/test_daemon.py:16-29`

---

## Cross-Platform Process and Port Probing
To determine whether a daemon process is currently running, `pocket_disasm` implements platform-specific probing logic.

- `process_is_running(pid)`: 
  - On **Windows (`os.name == "nt"`)**: Uses `ctypes` to invoke `kernel32.OpenProcess` with query access (`0x1000`) and `kernel32.GetExitCodeProcess`, verifying that the process exit code matches `259` (`STILL_ACTIVE`) (`[pocket_disasm/daemon.py:51-89]()`).
  - On **POSIX**: Uses `os.kill(pid, 0)` to check process existence without delivering a signal (`[pocket_disasm/daemon.py:84-88]()`).
- `_windows_pid_for_port(port)`: On Windows, inspects active TCP listening sockets by parsing the output of `netstat -ano -p tcp` to find the process ID bound to the configured daemon port (`[pocket_disasm/daemon.py:91-112]()`).

Sources: `pocket_disasm/daemon.py:51-112`, `tests/test_daemon.py:11-15`

---

## Daemon Inspection and State
The `inspect_daemon` function aggregates configuration settings, PID records, process status checks, and port binding diagnostics into a structured state object.

- `DaemonState`: A slotted dataclass holding `pid`, `endpoint`, `running`, and `source` (`[pocket_disasm/daemon.py:16-22]()`).
- `inspect_daemon(settings)`: Executes the following inspection sequence (`[pocket_disasm/daemon.py:115-127]()`):
  1. Loads current settings and constructs the MCP endpoint URL (`[pocket_disasm/daemon.py:116-117]()`).
  2. Reads the PID file and checks if the process is running using `process_is_running` (`[pocket_disasm/daemon.py:118-120]()`).
  3. Cleans up stale PID files and logs a warning via `append_event` if the PID file exists but the process is dead (`[pocket_disasm/daemon.py:121-123]()`).
  4. Falls back to port probing (`port_is_open`) and `_windows_pid_for_port` if no valid PID file is found (`[pocket_disasm/daemon.py:124-125]()`).
  5. Returns a `DaemonState` describing the current liveness (`[pocket_disasm/daemon.py:120,125,126]()`).

```mermaid
graph TD
    A["inspect_daemon(settings)"] --> B{"Read PID File"}
    B -->|PID Active| C["Return DaemonState running=True source=pidfile"]
    B -->|PID Stale| D["Remove Stale PID & Log Warning"]
    D --> E{"Port Is Open?"}
    B -->|No PID| E
    E -->|Open| F["Get Windows PID via netstat & Return running=True source=port"]
    E -->|Closed| G["Return DaemonState running=False source=none"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Title: Daemon Inspection Logic and Code Entities*

Sources: `pocket_disasm/daemon.py:16-22, 115-127`

---

## Daemon Startup and Log Redirection
Starting the daemon process spawns a detached or background Python subprocess running the `serve` subcommand with unbuffered output (`-u`).

- `start_daemon(args, log_prefix)`: Implements process spawning with standard stream redirection (`[pocket_disasm/daemon.py:149-177]()`).
  - Ensures the runtime directory exists (`[pocket_disasm/daemon.py:150-151]()`).
  - Builds the command vector `[sys.executable, "-u", "-m", "pocket_disasm", "serve", "--no-repl", *args]` (`[pocket_disasm/daemon.py:152]()`).
  - Sets `creationflags = subprocess.CREATE_NO_WINDOW` on Windows to suppress console popups (`[pocket_disasm/daemon.py:153]()`).
  - Opens append-mode file handles for standard output (`{log_prefix}.out.log`) and standard error (`{log_prefix}.err.log`) inside the runtime directory (`[pocket_disasm/daemon.py:154-155]()`).
  - Forces `PYTHONUNBUFFERED="1"` in the environment dictionary (`[pocket_disasm/daemon.py:156-157]()`).
  - Spawns the subprocess via `subprocess.Popen` and records an event via `append_event` (`[pocket_disasm/daemon.py:159-173]()`).

```mermaid
graph TD
    A["start_daemon()"] --> B["Create Runtime Directory"]
    B --> C["Build Command sys.executable -m pocket_disasm serve"]
    C --> D["Open stdout/stderr .out.log / .err.log"]
    D --> E["Configure Environment PYTHONUNBUFFERED=1"]
    E --> F["subprocess.Popen() with CREATE_NO_WINDOW"]
    F --> G["append_event daemon.process.spawned"]
    G --> H["Return subprocess.Popen"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Title: Daemon Startup and Log Redirection Architecture*

Sources: `pocket_disasm/daemon.py:149-178`

---

## Daemon Termination (`stop_daemon`)
Stopping an active daemon gracefully requests termination and cleans up associated resources.

- `stop_daemon(timeout, settings)`: Controls the termination sequence (`[pocket_disasm/daemon.py:129-147]()`):
  1. Inspects the daemon via `inspect_daemon` (`[pocket_disasm/daemon.py:130]()`).
  2. If not running, logs the skipped stop request and returns the state (`[pocket_disasm/daemon.py:131-133]()`).
  3. Issues a termination signal (`[pocket_disasm/daemon.py:135-138]()`):
     - On **Windows**: Executes `taskkill /PID <pid> /T /F` via `subprocess.call` to terminate the process tree forcefully (`[pocket_disasm/daemon.py:135-136]()`).
     - On **POSIX**: Sends `signal.SIGTERM` via `os.kill` (`[pocket_disasm/daemon.py:137-138]()`).
  4. Polls process liveness in a loop up to the specified `timeout` (default `10.0` seconds) with `0.2`-second sleeps (`[pocket_disasm/daemon.py:139-145]()`).
  5. Removes the PID file and records a stopped event upon confirmation (`[pocket_disasm/daemon.py:142-143]()`).

Sources: `pocket_disasm/daemon.py:129-147`

---

# Page: Configuration & Settings

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/config.py](pocket_disasm/config.py)
- [tests/test_config.py](tests/test_config.py)

</details>



## Purpose & Scope
This section covers configuration management, data serialization, and environment layout for `pocket_disasm`. The configuration subsystem manages user preferences (such as the IDA Pro installation directory, server host, bindings, and worker pool sizing) and resolves runtime environment directories across Windows, macOS, and Linux platforms. All settings logic is implemented in `pocket_disasm/config.py` [pocket_disasm/config.py:1-179]() and tested in `tests/test_config.py` [tests/test_config.py:1-45]().

Sources: `pocket_disasm/config.py:1-180](), [tests/test_config.py:1-45]()

---

## Settings Data Model & Serialization

The core configuration state is modeled by the `Settings` data class [pocket_disasm/config.py:27-34](). It defines default values for network binding, operational capacity, and IDA Pro path resolution.

### Fields
* `ida_dir`: `str` — Explicit path to the IDA Pro installation directory (default: `""`).
* `host`: `str` — Bind address for the unified MCP router/HTTP server (default: `"127.0.0.1"`).
* `port`: `int` — Main listening port for the HTTP/MCP service (default: `13339`).
* `base_port`: `int` — Base port allocated for isolated backend worker processes (default: `13400`).
* `max_workers`: `int` — Maximum concurrent IDALib worker processes (default: `8`).

### Loading and Saving
The `Settings.load()` class method [pocket_disasm/config.py:35-49]() reads configuration from disk (`config.json` inside the user config directory). If the file is missing, unreadable, or malformed JSON, it gracefully falls back to default settings [pocket_disasm/config.py:38-43](), [tests/test_config.py:18-23](). 

Additionally, `Settings.load()` includes a migration mechanism for legacy configurations: if legacy reserved ports (`port == 8745` and `base_port == 8750`) are detected, they are automatically migrated to the updated defaults (`13339` and `14400`) [pocket_disasm/config.py:46-49](), [tests/test_config.py:24-31]().

The `Settings.save()` method serializes the dataclass fields to JSON using `dataclasses.asdict()` with an indentation of 2 spaces, ensuring parent directories exist before writing [pocket_disasm/config.py:51-55](), [tests/test_config.py:10-17]().

```mermaid
graph TD
    Start["Settings.load(path)"] --> CheckFile["Path exists?"]
    CheckFile -- No --> Default["Return cls() defaults"]
    CheckFile -- Yes --> ReadFile["path.read_text(encoding='utf-8')"]
    ReadFile --> ParseJSON["json.loads()"]
    ParseJSON -- "OSError / ValueError" --> Default
    ParseJSON -- Success --> FilterFields["Filter allowed keys from asdict(cls())"]
    FilterFields --> Inst["Settings(**allowed)"]
    Inst --> CheckLegacy{"port == 8745 and base_port == 8750?"}
    CheckLegacy -- Yes --> Migrate["Rewrite port=13339, base_port=13400"]
    CheckLegacy -- No --> Return["Return Settings instance"]
    Migrate --> Return
```
*Figure 1: Settings Loading & Migration Flow*

Sources: `pocket_disasm/config.py:27-56](), [tests/test_config.py:10-31]()

---

## Runtime & Configuration Directory Layout

Pocket Disasm isolates its state, logs, and configuration files into platform-specific runtime and configuration directories.

### Directory Resolution Functions
* `user_config_dir()` [pocket_disasm/config.py:11-17](): Returns the path for storing user configuration files (`config.json`).
  * **Windows**: `%LOCALAPPDATA%\PocketDisasm` (falling back to `~\AppData\Local\PocketDisasm`) [pocket_disasm/config.py:12-14]().
  * **Unix/macOS**: `$XDG_CONFIG_HOME/pocket-disasm` (falling back to `~/.config/pocket-disasm`) [pocket_disasm/config.py:15-16]().
* `runtime_dir()` [pocket_disasm/config.py:19-25](): Returns the path for transient cache, logs, and PID files.
  * **Windows**: `%LOCALAPPDATA%\PocketDisasm` [pocket_disasm/config.py:20-22]().
  * **Unix/macOS**: `$XDG_RUNTIME_DIR/pocket-disasm` (falling back to `~/.cache/pocket-disasm`) [pocket_disasm/config.py:23-24]().

| Path Helper | Windows Target | Unix/macOS Target | Primary Purpose |
| :--- | :--- | :--- | :--- |
| `user_config_dir()` | `%LOCALAPPDATA%\PocketDisasm` | `~/.config/pocket-disasm` | Persisting `config.json` [pocket_disasm/config.py:37]() |
| `runtime_dir()` | `%LOCALAPPDATA%\PocketDisasm` | `~/.cache/pocket-disasm` | Daemon PIDs, event logs, temporary files |

Sources: `pocket_disasm/config.py:11-25]()

---

## IDA Pro Installation Discovery

Because IDALib requires an active installation of IDA Pro, Pocket Disasm includes a discovery cascade (`discover_ida_dir()`) to locate the IDA directory across different operating systems [pocket_disasm/config.py:160-179]().

### Discovery Strategy Pipeline
1. **Explicit Argument**: An explicitly provided path passed to `discover_ida_dir(explicit=...)` [pocket_disasm/config.py:162]().
2. **Environment Variable**: The `IDADIR` environment variable [pocket_disasm/config.py:163](), [tests/test_config.py:32-38]().
3. **Settings Field**: The `ida_dir` attribute stored in `config.json` [pocket_disasm/config.py:164]().
4. **Hex-Rays Configuration**: Parsing `%APPDATA%\Hex-Rays\IDA Pro\ida-config.json` to extract `Paths.ida-install-dir` [pocket_disasm/config.py:58-75, 165]().
5. **Windows Registry Scan**: Inspecting registry keys under `HKEY_LOCAL_MACHINE` and `HKEY_CURRENT_USER` for uninstall entries containing `"IDA"` (excluding `AIDA64`) [pocket_disasm/config.py:77-110, 167]().
6. **Filesystem Fallbacks**: Probing common installation paths (e.g., `C:\Program Files\IDA Professional 9.x`, `/Applications/IDA Professional X.app/Contents/MacOS`, `/opt/ida-X`) [pocket_disasm/config.py:112-135, 168]().

### Validation (`is_ida_dir`)
A candidate path is validated via `is_ida_dir(path)` [pocket_disasm/config.py:144-158](), [tests/test_config.py:39-42](). It verifies that:
* The path exists and is a directory [pocket_disasm/config.py:147-148]().
* Platform-specific library files (`idalib.dll`, `libidalib.dylib`, or `libidalib.so` returned by `idalib_filename()` [pocket_disasm/config.py:137-142]()) exist either directly in the candidate directory, under an `idalib/` subdirectory, or within a wildcard sub-glob pattern [pocket_disasm/config.py:150-157]().

```mermaid
graph TD
    Start["discover_ida_dir(explicit, settings)"] --> Cand1["Check explicit argument"]
    Cand1 --> Cand2["Check os.environ['IDADIR']"]
    Cand2 --> Cand3["Check settings.ida_dir"]
    Cand3 --> Cand4["Check Hex-Rays config.json"]
    Cand4 --> Cand5["Check Windows Registry Uninstall keys"]
    Cand5 --> Cand6["Check common filesystem roots"]
    Cand6 --> Validate{"is_ida_dir(candidate)?"}
    Validate -- No --> Next["Try next candidate"]
    Validate -- Yes --> Resolve["Return candidate.resolve()"]
    Next --> Cand1
```
*Figure 2: IDA Directory Discovery Candidate Pipeline*

Sources: `pocket_disasm/config.py:58-180](), [tests/test_config.py:32-42]()

---

# Page: Diagnostics & Event Logging

# Diagnostics & Event Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/diagnostics.py](pocket_disasm/diagnostics.py)
- [tests/test_diagnostics.py](tests/test_diagnostics.py)

</details>



## Purpose & Scope
The diagnostics and event logging subsystem provides structured, thread-safe event tracking, exception capture with full tracebacks, and log tailing utilities for Pocket Disasm. Implemented in `pocket_disasm/diagnostics.py`, this module standardizes how internal operations, worker states, and runtime errors are persisted to disk in JSON lines format, enabling easy retrieval by the Command Line Interface (CLI) and the Terminal User Interface (TUI).

Sources: `[pocket_disasm/diagnostics.py:1-53]()`

---

## Event Logging Core
Events are recorded as structured JSON objects containing ISO-8601 timestamps with local timezone offsets, log levels (`INFO`, `ERROR`, etc.), event names, and arbitrary keyword arguments (`**fields`).

* `event_log_path()`: Returns the `Path` object pointing to `events.log` inside the runtime directory.
* `append_event()`: Serializes event payloads into JSON lines, ensures parent directories exist, and appends them atomically under a re-entrant lock (`_LOCK`).
* `append_exception()`: Wraps `append_event()` to automatically parse exception types, error strings, and formatted tracebacks.

```python
def append_event(level: str, event: str, **fields: Any) -> None:
    path = event_log_path()
    payload = {
        "time": datetime.now(timezone.utc).astimezone().isoformat(timespec="milliseconds"),
        "level": level.upper(),
        "event": event,
        **fields,
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(payload, ensure_ascii=False, default=str)
        with _LOCK, path.open("a", encoding="utf-8") as stream:
            stream.write(line + "\n")
            stream.flush()
    except OSError:
        return
```

Sources: `[pocket_disasm/diagnostics.py:13-46]()`

### Diagram: Diagnostics Event Data Flow
The following diagram maps high-level event logging concepts to their concrete code implementations in `pocket_disasm/diagnostics.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RecordAppEvent"] --> B["LogStructuredPayload"]
        C["CaptureException"] --> D["FormatTraceback"]
    end
    subgraph "CodeEntitySpace"
        B --> E["pocket_disasm/diagnostics.py:append_event"]
        D --> F["pocket_disasm/diagnostics.py:append_exception"]
        E --> G["pocket_disasm/diagnostics.py:event_log_path"]
        F --> G
        G --> H["events.log"]
    end
```
Sources: `[pocket_disasm/diagnostics.py:16-46]()`

---

## Concurrency & File Handling
Because multiple threads (such as the FastAPI router, background daemons, and worker sessions) may attempt to write diagnostic logs simultaneously, `pocket_disasm/diagnostics.py` employs a module-level threading re-entrant lock (`_LOCK`) to prevent interleaved file writes.

* `_LOCK`: A `threading.RLock()` instance protecting concurrent calls to `append_event()`.
* Robustness: File I/O operations are wrapped in `try...except OSError` blocks to ensure that logging failures never crash the host application or worker processes.

### Diagram: Concurrency and Thread Safety
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        I["pocket_disasm/diagnostics.py:append_event"] --> J["pocket_disasm/diagnostics.py:_LOCK"]
        J --> K["Path.open"]
        K --> L["events.log"]
        M["pocket_disasm/diagnostics.py:tail_file"] --> N["Path.read_text"]
        N --> L
    end
```
Sources: `[pocket_disasm/diagnostics.py:13-53]()`

---

## Log Retrieval & TUI/CLI Integration
To support log inspection commands in the CLI and live log viewing within the TUI, the module provides a file-tailing utility.

* `tail_file(path: Path, lines: int = 40)`: Reads a text file with UTF-8 encoding (replacing decoding errors), splits it into lines, and returns the last `n` lines. If an `OSError` occurs (e.g. file does not exist yet), it returns an empty list.

```python
def tail_file(path: Path, lines: int = 40) -> list[str]:
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]
    except OSError:
        return []
```

Consumers such as the TUI view and `pocket logs` command call `tail_file()` against `events.log`, daemon stdout/stderr files, and worker-specific log outputs to render real-time diagnostics.

Sources: `[pocket_disasm/diagnostics.py:49-53]()`, `[tests/test_diagnostics.py:1-27]()`

---

# Page: Self-Update Mechanism

# Self-Update Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/updates.py](pocket_disasm/updates.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



## Purpose and Scope

The self-update mechanism encapsulated in `pocket_disasm/updates.py` provides programmatic version inspection against the upstream GitHub repository and handles in-place package upgrades. It operates by querying the raw source version file, evaluating semantic version increments using numeric component extraction, and invoking `pip` to pull and install the latest archive from the main branch. Diagnostic output, including standard output and error streams from the upgrade process, is persisted to the local runtime directory for diagnostics and TUI review.

Sources: `pocket_disasm/updates.py:1-65`

---

## Core Data Structures and Version Parsing

The update system relies on a frozen dataclass, `UpdateInfo`, to encapsulate state regarding the current deployment and available upstream releases [pocket_disasm/updates.py:17-22](). Version comparisons are handled via `_version_key()`, which extracts integer sequences from version strings to ensure robust semantic comparison [pocket_disasm/updates.py:24-26]().

```
+-------------------------------------------------------------+
| class UpdateInfo                                            |
|-------------------------------------------------------------|
| + current: str                                              |
| + latest: str                                               |
| + available: bool                                           |
+-------------------------------------------------------------+
```

### Key Components

* `UpdateInfo`: Immutable dataclass storing `current`, `latest`, and a boolean flag `available` indicating whether an upgrade is recommended [pocket_disasm/updates.py:17-22]().
* `_version_key(value: str)`: Parses all continuous digit groups from a version string into a tuple of integers (e.g., `"1.4.0"` becomes `(1, 4, 0)`) to safely evaluate version precedence [pocket_disasm/updates.py:24-26]().

Sources: `pocket_disasm/updates.py:17-26`

---

## GitHub Version Checking Workflow

Version checking is performed synchronously through `check_for_update()`, which issues an HTTP GET request to the remote version file hosted on GitHub, parses out the `__version__` assignment using regular expressions, and compares it against the locally running version [pocket_disasm/updates.py:29-37]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["User/TUI Check Trigger"] --> B["check_for_update(current)"]
        B --> C["VERSION_URL Request"]
        C --> D["urlopen(request, timeout)"]
        D --> E["Regex Search __version__"]
        E --> F["_version_key(latest) > _version_key(current)"]
        F --> G["Return UpdateInfo"]
    end
```
*Diagram 1: Version check flow mapping natural invocation to `check_for_update` functions.*

Sources: `pocket_disasm/updates.py:13-13`, `pocket_disasm/updates.py:29-37`

---

## In-Place Reinstallation and Log Persistence

When an update is initiated, `install_update()` executes a subprocess upgrade command via `pip`, targeting the zip archive reference on the main branch [pocket_disasm/updates.py:40-49](). The stdout and stderr streams are captured, sanitized, and written out to `update.log` inside the runtime directory [pocket_disasm/updates.py:58-61]().

```mermaid
graph TD
    subgraph "Execution and Persistence Flow"
        H["install_update(timeout)"] --> I["subprocess.run(sys.executable -m pip install SOURCE_URL)"]
        I --> J["Capture stdout/stderr"]
        J --> K["runtime_dir() / update.log"]
        K --> L{"result.returncode != 0?"}
        L -- Yes --> M["Raise RuntimeError with Log Path"]
        L -- No --> N["Return update.log Path"]
    end
```
*Diagram 2: Upgrade execution flow mapping installation actions to `install_update` and runtime log storage.*

Sources: `pocket_disasm/updates.py:10-10`, `pocket_disasm/updates.py:14-14`, `pocket_disasm/updates.py:40-64`

---

## Configuration Preservation and Lifecycle Management

The self-update mechanism leaves local configuration files and daemon states intact during package reinstallation because package upgrades via `pip` replace Python site-packages assets without modifying the isolated runtime state stored under `%LOCALAPPDATA%\PocketDisasm` (or equivalent platform runtime directories) [pocket_disasm/updates.py:59-61](). 

Following a successful upgrade execution (indicated by `install_update()` returning the path to `update.log`), managing entities such as the Terminal Control Center (TUI) or background daemon must be restarted externally to load the newly installed package code into memory.

Sources: `pocket_disasm/updates.py:40-64`, `tests/test_updates.py:25-35`

---

# Page: Terminal Control Center (TUI)

# Terminal Control Center (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/ui.py](pocket_disasm/ui.py)

</details>



The Terminal Control Center (TUI) provides an interactive Textual-based dashboard and control interface for managing Pocket Disasm daemons, viewing live logs, managing session capacity, and configuring coding agent integrations. It bridges underlying system processes and user interactions through a rich terminal environment. 

For detailed information, refer to the child pages:
- [App Structure & Workflows](#4.1) — Widgets, bindings, actions, and status polling workers.
- [ASCII Art Rendering & Console Setup](#4.2) — HTML parsing, half-block art rendering, and asset management.
- [Coding Agent Integrations](#4.3) — MCP endpoint configuration for external coding assistants.

```mermaid
graph TD
    sub5["TerminalControlCenter"] --> sub6["PocketDisasmApp"]
    sub5 --> sub7["ColoredAsciiParser"]
    sub5 --> sub8["render_halfblock_art"]
    sub6 --> sub9["WidgetsAndWorkers"]
    sub7 --> sub10["parse_colored_ascii_html"]
```
Sources: [pocket_disasm/ui.py:41-84](), [pocket_disasm/ui.py:164-184]()

---

## 4.1. App Structure & Workflows

The control center application is driven by Textual widgets, keybindings, and reactive states. It executes periodic status polling workers to query daemon health, active session counts, and port configurations, while allowing users to execute lifecycle commands like starting, stopping, restarting, and reconfiguring the backend daemon.

For complete implementation details, see [App Structure & Workflows](#4.1).

Sources: [pocket_disasm/ui.py:1-30]()

---

## 4.2. ASCII Art Rendering & Console Setup

The UI module features advanced text rendering utilities to display rich IDA Pro wordmarks and graphics inside terminal constraints. HTML-formatted color art is parsed using `ColoredAsciiParser` to map inline CSS `rgb()` definitions into `rich.text.Text` spans, and downsampled via `render_halfblock_art()` for compact display.

```mermaid
graph TD
    HTMLInput["HTMLInput"] --> CapParser["ColoredAsciiParser"]
    CapParser --> TextOutput["rich.text.Text"]
    TextOutput --> CropFunc["crop_text"]
    CropFunc --> HalfBlock["render_halfblock_art"]
```
Sources: [pocket_disasm/ui.py:41-184]()

---

## 4.3. Coding Agent Integrations

Pocket Disasm automatically detects and configures coding agents such as Codex, Claude Code, Cursor, VS Code, and Windsurf. The integration subsystem writes unified MCP endpoint configurations, tracks target states in `integrations.json`, and applies port rewrites so that coding assistants can seamlessly communicate with the multiplexed MCP router.

For complete details, see [Coding Agent Integrations](#4.3).

Sources: [pocket_disasm/ui.py:27]()

---

# Page: App Structure & Workflows

# App Structure & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/ui.py](pocket_disasm/ui.py)
- [tests/test_ui.py](tests/test_ui.py)

</details>



## Purpose and Scope
This page documents the internal architecture and operational workflows of `PocketDisasmApp`, the Textual-based terminal user interface (TUI) control center for Pocket Disasm defined in `pocket_disasm/ui.py`. It details the widget layout, key bindings, action dispatch mechanics (such as start, stop, restart, configure, port, capacity, integrate, and logs), and asynchronous status polling workers that keep the terminal dashboard synchronized with the background daemon.

---

## 1. PocketDisasmApp Widget Layout & Architecture
`PocketDisasmApp` inherits from Textual's core application class and serves as the primary interactive frontend. It coordinates multiple stateful display components:
- `#command-input`: A Textual `Input` widget used for interactive prompts, path configurations, and command execution [tests/test_ui.py:125]().
- `#action-menu`: A `Static` widget rendering the interactive command selection list or state banners [tests/test_ui.py:62]().
- `#activity-line`: A status and feedback line providing real-time operational feedback (e.g., configuring IDA paths, active port status) [tests/test_ui.py:130]().
- `#output`: A dynamic text container used to display background daemon logs, tool results, and inspection views [tests/test_ui.py:80]().

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    
    PocketDisasmApp["PocketDisasmApp\n(pocket_disasm/ui.py)"] --> CommandInput["Input Widget\n(#command-input)"]
    PocketDisasmApp --> ActionMenu["Static Widget\n(#action-menu)"]
    PocketDisasmApp --> ActivityLine["Static Widget\n(#activity-line)"]
    PocketDisasmApp --> OutputView["Static Widget\n(#output)"]

    CommandInput -->|User Entry| ActionHandler["Action Dispatcher\n(_launch_command)"]
    ActionMenu -->|Renders Menu| UserChoice["Interactive Selection"]
    ActivityLine -->|Status Feedback| SystemState["Daemon & Router Status"]
    OutputView -->|Log Streaming| LogView["Log View / Output Mode"]

    subCode1["Sources: pocket_disasm/ui.py, tests/test_ui.py"]
```
*Sources: pocket_disasm/ui.py, tests/test_ui.py*

---

## 2. Key Bindings & Navigation Model
The TUI relies on predictable keyboard navigation patterns to switch between the action menu, input prompts, and log views.
- Navigation keys (`up`, `down`) traverse the active action list or sub-selection prompts [tests/test_ui.py:110]().
- `enter` executes the currently highlighted action or submits the active `#command-input` value [tests/test_ui.py:110]().
- `escape` cancels active prompts, exits input modes, or closes the log view to return to the dashboard [tests/test_ui.py:81]() [tests/test_ui.py:133]().
- `ctrl+q` triggers an immediate clean shutdown of the TUI session (`app.is_running = False`) [tests/test_ui.py:64]().

```mermaid
graph LR
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    Dashboard["Dashboard View\n(Action Menu Focused)"] -->|Press Down/Up| NavList["Navigate Actions"]
    NavList -->|Press Enter| ActionTrigger["Trigger Action / Prompt"]
    ActionTrigger -->|Input Required| InputMode["Command Input Mode\n(#command-input)"]
    InputMode -->|Press Escape| Dashboard
    ActionTrigger -->|Log Display| LogMode["Log View Mode\n(#output)"]
    LogMode -->|Press Escape| Dashboard
    Dashboard -->|Press Ctrl+Q| ExitApp["Clean Shutdown"]

    subCode2["Sources: pocket_disasm/ui.py, tests/test_ui.py"]
```
*Sources: pocket_disasm/ui.py, tests/test_ui.py*

---

## 3. Core Control Actions & Workflows
The TUI maps user selections and CLI shortcuts to discrete control actions. These actions interface directly with core modules like `daemon`, `config`, `integrations`, and `transport`.

### Action Registry & Handlers
| Action Name | Workflow Description | Associated Code / Subsystem |
| :--- | :--- | :--- |
| `start` | Spawns the background MCP router daemon and polls until online. | `start_daemon()`, `inspect_daemon()` [tests/test_ui.py:21-25]() |
| `stop` | Terminates the active background daemon process. | `stop_daemon()` [pocket_disasm/ui.py:25]() |
| `restart` | Stops and restarts the background daemon. | Combined stop/start sequence |
| `configure` | Prompts for or validates the local IDA Pro installation path. | `discover_ida_dir()`, `Settings` [tests/test_ui.py:120-124]() |
| `port` | Configures or inspects the active MCP HTTP/SSE network port. | `Settings` network configuration |
| `capacity` | Manages worker pool capacity (`max_workers`) for IDALib workers. | `MultiSessionSupervisor` settings |
| `integrate` | Instantiates or updates coding agent configuration files. | `integrate_targets()`, `remember_integrations()` [tests/test_ui.py:104]() |
| `logs` | Switches the main interface to stream real-vessel logs or events. | `_show_output()`, `event_log_path` [tests/test_ui.py:76]() |

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    UserAction["User Action Selected\n(_launch_command)"] --> CheckType{Action Type}
    
    CheckType -->|start/stop/restart| DaemonGroup["Daemon Control\n(pocket_disasm/daemon.py)"]
    CheckType -->|configure| ConfigGroup["IDA Path Setup\n(pocket_disasm/config.py)"]
    CheckType -->|integrate| AgentGroup["Coding Agent Integration\n(pocket_disasm/integrations.py)"]
    CheckType -->|logs| LogGroup["Log Viewer\n(pocket_disasm/diagnostics.py)"]

    DaemonGroup --> StatusPoll["Status Polling Worker"]
    ConfigGroup --> InputPrompt["Command Input Prompt"]
    AgentGroup --> SelectionList["Agent Selection List"]
    LogGroup --> OutputScreen["Output Screen Toggle"]

    subCode3["Sources: pocket_disasm/ui.py, tests/test_ui.py"]
```
*Sources: pocket_disasm/ui.py, tests/test_ui.py*

---

## 4. Status Polling Workers & Background Tasks
`PocketDisasmApp` runs asynchronous Textual worker routines that execute independently of user input:
- **Daemon Status Polling**: Periodically probes the background process health, updating connection indicators, process IDs, and endpoint URLs.
- **Update Checks**: Background worker tasks query GitHub release endpoints via `check_for_update()` to surface upgrade options directly in the action menu [tests/test_ui.py:59]().
- **Event Logging**: Dispatches operational metrics and startup tracing events via `append_event()` to maintain consistency across CLI and TUI sessions [tests/test_ui.py:23]().

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    AppInit["PocketDisasmApp.on_mount"] --> StartWorkers["Initialize Background Workers"]

    StartWorkers --> PollDaemon["Poll Daemon Status\n(inspect_daemon)"]
    StartWorkers --> CheckUpdates["Check For Updates\n(check_for_update)"]

    PollDaemon --> UpdateUIState["Refresh UI Status Indicator"]
    CheckUpdates --> UpdateAvailable{Update Exists?}

    UpdateAvailable -->|Yes| InjectUpdateAction["Inject 'update' Action\n(_show_update)"]
    UpdateAvailable -->|No| ContinuePoll["Continue Polling Loop"]

    subCode4["Sources: pocket_disasm/ui.py, tests/test_ui.py"]
```
*Sources: pocket_disasm/ui.py, tests/test_ui.py*

---

# Page: ASCII Art Rendering & Console Setup

# ASCII Art Rendering & Console Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/pocket-disasm-hero.png](docs/assets/pocket-disasm-hero.png)
- [docs/assets/tui-preview.png](docs/assets/tui-preview.png)
- [pocket_disasm/assets/ida_colored.html](pocket_disasm/assets/ida_colored.html)
- [pocket_disasm/assets/ida_compact.html](pocket_disasm/assets/ida_compact.html)

</details>



## Purpose and Scope
This page details the implementation of ASCII art rendering, color parsing, half-block transformations, and terminal/console optimizations within Pocket Disasm. Specifically, it covers `ColoredAsciiParser`, `parse_colored_ascii_html`, `render_halfblock_art`, the bundled HTML visual assets (`ida_colored.html`, `ida_compact.html`), and documentation hero/preview images (`pocket-disasm-hero.png`, `tui-preview.png`), along with Windows font and console size adjustments.

---

## 1. Colored ASCII Parsing & HTML Ingestion
Pocket Disasm includes utilities to ingest colored ASCII artwork originally exported as HTML (e.g., from web-based ANSI/ASCII generators or IDA Pro styling exports) and translate them into terminal-compatible markup using Rich and Textual.

`ColoredAsciiParser` and the helper function `parse_colored_ascii_html` process HTML structures containing `<span style="color:rgb(r,g,b)">` tags. They parse the RGB color values and structural characters to reconstruct styled text lines suitable for console buffers.

```mermaid
graph TD
    A["HTMLAsset" --> B[parse_colored_ascii_html]
    B --> C[ColoredAsciiParser]
    C --> D["RichTextMarkup"]
    
    sub5["Sources"]
    style sub5 fill:#f9f,stroke:#333,stroke-width:1px
```
Sources: `pocket_disasm/assets/ida_colored.html`, `pocket_disasm/assets/ida_compact.html`

---

## 2. Half-Block Art Rendering (`render_halfblock_art`)
To achieve high-resolution visual fidelity in standard text terminals where character cells are taller than they are wide, Pocket Disasm uses `render_halfblock_art`. 

This technique exploits Unicode half-block characters (such as `▀` U+2580 UPPER HALF BLOCK). By packing two vertical pixel rows into a single character cell—using the foreground color for the top half and the background color for the bottom half—vertical resolution is doubled.

```mermaid
graph TD
    A["PixelGridInput" --> B[render_halfblock_art]
    B --> C["UpperPixelRow"]
    B --> D["LowerPixelRow"]
    C --> E["UnicodeHalfBlockSymbol"]
    D --> E
    E --> F["TerminalCellBuffer"]
    
    sub6["Sources"]
    style sub6 fill:#f9f,stroke:#333,stroke-width:1px
```
Sources: `docs/assets/pocket-disasm-hero.png`, `docs/assets/tui-preview.png`

---

## 3. Bundled Assets & Documentation Previews
The package bundles raw HTML assets and high-resolution preview images to render banners and UI layouts inside the TUI dashboard and documentation files:

* `pocket_disasm/assets/ida_colored.html`: Full-color HTML export of the IDA-themed ASCII graphic (`[pocket_disasm/assets/ida_colored.html:1-53]()`).
* `pocket_disasm/assets/ida_compact.html`: Compact variant optimized for smaller console widths (`[pocket_disasm/assets/ida_compact.html:1-4]()`).
* `docs/assets/pocket-disasm-hero.png`: Hero banner image showcasing the Pocket Disasm architecture and interface (`[docs/assets/pocket-disasm-hero.png:1-1]()`).
* `docs/assets/tui-preview.png`: Terminal User Interface preview showing split-pane layouts and real-time worker logs (`[docs/assets/tui-preview.png:1-1]`).

---

## 4. Windows Console & Terminal Tweaks
Windows terminals (conhost and modern Windows Terminal) often default to code pages or font configurations that clip box-drawing characters and half-blocks. Pocket Disasm applies initialization routines to configure console sizes, enable UTF-8 output streams, and adjust font fallback hints where applicable to ensure cross-platform rendering consistency.

---

# Page: Coding Agent Integrations

# Coding Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/integrations.py](pocket_disasm/integrations.py)
- [tests/test_integrations.py](tests/test_integrations.py)

</details>



## Purpose and Scope

The `pocket_disasm/integrations.py` module manages automatic configuration generation for various AI coding assistants and agents (such as Claude Code, Cursor, VS Code, Windsurf, and Codex) [pocket_disasm/integrations.py:1-12](). It bridges the pocket disasm HTTP/MCP endpoint with external development environments, tracking active integrations via a registry (`integrations.json`) and enabling dynamic port rewrites when the daemon restarts on a new port [tests/test_integrations.py:35-55]().

Sources: [pocket_disasm/integrations.py:1-12](), [tests/test_integrations.py:35-55]()

---

## Supported Coding Agents and Configuration Formats

Pocket Disasm supports both project-local and global user-profile scopes for popular coding agents. Each target maps to a specific file location and JSON/TOML configuration structure.

### Supported Targets and Paths

| Agent | Project Scope Path | Global Scope Path | Server Key / Format |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `.mcp.json` [pocket_disasm/integrations.py:78]() | `~/.claude.json` [pocket_disasm/integrations.py:84]() | `mcpServers.pocket-disasm` (JSON) [pocket_disasm/integrations.py:68-69]() |
| **Cursor** | `.cursor/mcp.json` [pocket_disasm/integrations.py:94]() | `~/.cursor/mcp.json` [pocket_disasm/integrations.py:100]() | `mcpServers.pocket-disasm` (JSON) [pocket_disasm/integrations.py:68-69]() |
| **VS Code** | `.vscode/mcp.json` [pocket_disasm/integrations.py:106]() | OS-specific User `mcp.json` [pocket_disasm/integrations.py:114-120]() | `servers.pocket-disasm` (JSON) [pocket_disasm/integrations.py:108-109]() |
| **Windsurf** | N/A (User only) | `~/.codeium/windsurf/mcp_config.json` [pocket_disasm/integrations.py:135]() | `mcpServers.pocket-disasm` (JSON with `serverUrl`) [pocket_disasm/integrations.py:140]() |
| **Codex** | N/A (Global only) | `~/.codex/config.toml` [pocket_disasm/integrations.py:145]() | `[mcp_servers.pocket-disasm]` (TOML) [pocket_disasm/integrations.py:150]() |

### Integration Data Structures

Each integration operation returns an `IntegrationResult` dataclass instance detailing the target name, target file path, whether any content changed, and a human-readable description [pocket_disasm/integrations.py:34-40]():

```python
@dataclass(slots=True)
class IntegrationResult:
    target: str
    path: Path | None
    changed: bool
    message: str
```

Sources: [pocket_disasm/integrations.py:34-142]()

---

## Codex Integration & Tool Approvals

Unlike JSON-based configuration targets, Codex uses a TOML format located at `~/.codex/config.toml` [pocket_disasm/integrations.py:145](). Furthermore, Codex requires explicit tool pre-approvals for safe automated binary analysis [pocket_disasm/integrations.py:14-31]().

The `APPROVED_CODEX_TOOLS` tuple defines the set of tools assigned an `approval_mode = "approve"` block [pocket_disasm/integrations.py:14-31]()]:

```python
APPROVED_CODEX_TOOLS = (
    "idb_open",
    "idb_list",
    "idb_select",
    "idb_health",
    "idb_wait",
    "idb_close",
    "idb_logs",
    "idb_save",
    "server_health",
    "survey_binary",
    "lookup_funcs",
    "func_query",
    "entity_query",
    "find_bytes",
    "find_regex",
    "decompile",
)
```

The helper function `_replace_codex_block` uses regular expressions to replace existing `[mcp_servers.pocket-disasm]` blocks without disturbing other custom MCP servers configured by the user [pocket_disasm/integrations.py:165-171]().

Sources: [pocket_disasm/integrations.py:14-31](), [pocket_disasm/integrations.py:144-182]()

---

## Tracking and Port Rewrites

When integrations are applied, tracking registries allow pocket disasm to update endpoint URLs automatically if the daemon port changes.

### Architecture Map: Agent Integration to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Claude Code Config"] -->|"Project Scope"| B[.mcp.json]
        C["Cursor Workspace"] -->|"Project Scope"| D[.cursor/mcp.json]
        E["VS Code Extension"] -->|"Workspace Scope"| F[.vscode/mcp.json]
        G["Codex Global CLI"] -->|"TOML Config"| H[config.toml]
    end

    subgraph "Code Entity Space"
        B & D --> I["integrate_claude / integrate_cursor\n[pocket_disasm/integrations.py:77-96]()"]
        F --> J["integrate_vscode\n[pocket_disasm/integrations.py:105-111]()"]
        H --> K["integrate_codex\n[pocket_disasm/integrations.py:173-182]()"]
        I & J & K --> L["endpoint()\n[pocket_disasm/integrations.py:42-44]()"]
        L --> M["integrations.json Registry\n[tests/test_integrations.py:38]()"]
    end
```

Sources: [pocket_disasm/integrations.py:42-182](), [tests/test_integrations.py:35-55]()

### Port Update Flow

When the daemon starts on a new port, registered configuration files are scanned and updated in place [tests/test_integrations.py:35-55]().

```mermaid
sequenceDiagram
    participant CLI as "pocket integrate CLI"
    participant Mod as "integrations.py"
    participant Reg as "integrations.json"
    participant CFG as "Agent Config Files"

    CLI->>Mod: update_integration_endpoints(old, new)
    Mod->>Reg: Read registered target paths
    Reg-->>Mod: Return list of modified files
    loop For each target path
        Mod->>CFG: Read file text
        Note over Mod,CFG: Replace old port with new port string
        Mod->>CFG: Save updated JSON/TOML
    end
    Mod-->>CLI: Return changed file paths
```

Sources: [tests/test_integrations.py:35-55]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_ui.py](tests/test_ui.py)

</details>



This page provides an overview of the unit test suite layout, test drivers, and verification patterns used across `pocket_disasm`. The testing infrastructure is divided into asynchronous Textual pilot tests and asset verifications for the terminal interface, alongside core module tests covering the MCP router, supervisors, backends, transport layers, daemon lifecycle, and agent integrations.

For detailed breakdowns of specific test suites, refer to the child pages:
- [TUI & Installer Tests](#5.1) — Covers Textual `run_test` pilots, HTML-colored asset parsing, and installation script assertions.
- [Core Module Tests](#5.2) — Covers router sessions, multi-session supervisors, backend process spawning, HTTP transport, diagnostics, configuration, and agent integration writers.

---

## Test Suite Architecture

The test suite leverages Python's built-in `unittest` and `unittest.IsolatedAsyncioTestCase` frameworks. Textual applications are driven programmatically via asynchronous test pilots (`run_test`), allowing simulated user navigation, keyboard input, and state inspection without manual intervention [tests/test_ui.py:54-93]().

```mermaid
graph TD
    TestRunner["unittest Suite"] --> UiTestModule["tests/test_ui.py"]
    TestRunner --> CoreTestModules["Core Modules (Router, Supervisor, Backend, Daemon)"]
    
    UiTestModule --> UiTestClass["UiTests & TuiTests"]
    UiTestClass --> App["pocket_disasm.ui:PocketDisasmApp"]
    UiTestClass --> Pilot["textual.pilot:Pilot"]
    
    CoreTestModules --> MockStrategies["Mocking Strategies & Isolated Workers"]

    sub51["TUI & Installer Tests (#5.1)"] -.-> UiTestModule
    sub52["Core Module Tests (#5.2)"] -.-> CoreTestModules

    style TestRunner fill:#none
    style UiTestModule fill:#none
    style CoreTestModules fill:#none
```
*Figure 5.1: High-level test suite layout bridging test runner classes to application modules.*

**Sources:**
- `tests/test_ui.py:1-147`

---

## 5.1 TUI & Installer Tests

The terminal user interface (TUI) tests validate that `PocketDisasmApp` properly mounts action menus, processes keyboard commands, updates logs, handles agent integration selections, and reacts to configuration prompts [tests/test_ui.py:54-147](). Additionally, asset verification tests ensure that bundled ASCII art assets (`ida_colored.html`, `ida_compact.html`) are correctly packaged and parsed into Rich text structures [tests/test_ui.py:44-52](). 

For full details on Textual `run_test` pilots, key-press simulations, and static script assertions for installation scripts, see [TUI & Installer Tests](#5.1).

**Sources:**
- `tests/test_ui.py:44-147`

---

## 5.2 Core Module Tests

Core module tests verify the foundational components that drive background execution. These include the `UnifiedMcpRouter`, `MultiSessionSupervisor`, `BackendProcess`, JSON-RPC 2.0 HTTP transport framing, daemon state machines, configuration persistence, and agent integration file generation [tests/test_ui.py:1-147](). Mocking strategies are heavily utilized to simulate process lifetimes and subprocess IO without requiring real IDA Pro installations during continuous integration runs.

For deep technical details on mock implementations, transport protocols, and backend process tests, see [Core Module Tests](#5.2).

**Sources:**
- `tests/test_ui.py:1-147`

---

# Page: TUI & Installer Tests

# TUI & Installer Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_installer.py](tests/test_installer.py)
- [tests/test_ui.py](tests/test_ui.py)

</details>



## Purpose and Scope
This page details the testing infrastructure and assertions used to validate the Textual-based Terminal Control Center (TUI) and the Windows installation and packaging configuration. The suite is divided between asynchronous TUI pilot tests [tests/test_ui.py:54-147]() and static asset/installer content assertions [tests/test_installer.py:1-32]().

---

## Textual Run_Test Pilots (`tests/test_ui.py`)

The TUI test suite relies heavily on Textual's `IsolatedAsyncioTestCase` and the `run_test()` pilot API to drive `PocketDisasmApp` instances inside a virtual terminal context [tests/test_ui.py:54-147](). Pilots programmatically simulate user interactions—such as pressing keys (`pilot.press`), checking widget states, and verifying screen stack transformations.

### Key Test Workflows
* **Update Notifications**: Validates that calling `app._show_update()` dynamically appends an update action to the menu and updates action names [tests/test_ui.py:55-63]().
* **Lifecycle Controls**: Asserts that sending `ctrl+q` cleanly halts the application loop [tests/test_ui.py:64-71]().
* **Log View Switching**: Confirms that output logs replace the action menu and that pressing `escape` restores the menu state [tests/test_ui.py:72-85]().
* **Agent Integration Dialogs**: Tests multi-step navigation selecting target coding agents (e.g., Claude Code) and deployment scopes [tests/test_ui.py:94-118]().
* **Configuration Modes**: Verifies that invoking configuration actions populates input fields, focuses command inputs, and alters activity banners [tests/test_ui.py:119-145]().

```mermaid
graph TD
    A["TuiTests"] --> B["PocketDisasmApp"]
    B --> C["run_test(size=(100, 32))"]
    C --> D["PilotInstance"]
    D --> E["pilot.press('ctrl+q')"]
    D --> F["pilot.press('down', 'enter')"]
    D --> G["app._show_update()"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
```
Sources: [tests/test_ui.py:54-147]()

---

## Asset Parsing & Bundling Assertions (`tests/test_ui.py`)

Static parsing logic and asset bundling are verified in `UiTests` [tests/test_ui.py:14-53](). These tests guarantee that colored ASCII art assets render reliably across varying console dimensions without breaking styling spans.

### Asset Parsing Functions
* `parse_colored_ascii_html`: Parses HTML-formatted ASCII art strings containing inline CSS color declarations, preserving exact RGB span attributes (`rgb(r,g,b)`) [tests/test_ui.py:29-37]() and successfully enforcing cropping parameters (`max_width`, `max_lines`) [tests/test_ui.py:38-43]().
* `load_art`: Verifies that bundled asset files (`ida_colored.html` and `ida_compact.html`) exist within the package distribution resources [tests/test_ui.py:44-52]() and load valid Rich `Text` renderables with populated style spans [tests/test_ui.py:44-52]().

```mermaid
graph TD
    A["UiTests"] --> B["parse_colored_ascii_html"]
    A --> C["load_art"]
    B --> D["HTML / CSS Spans"]
    C --> E["pocket_disasm/assets"]
    E --> F["ida_colored.html"]
    E --> G["ida_compact.html"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
```
Sources: [tests/test_ui.py:14-53]()

---

## Static Installer & Project Assertions (`tests/test_installer.py`)

The installer test suite (`InstallerTests`) runs static checks against Windows bootstrap scripts and project configuration metadata [tests/test_installer.py:1-32]().

### Verification Targets
* **Bootstrap Scripts**: Asserts the physical presence of `install.cmd` and `install.ps1` at the repository root [tests/test_installer.py:9-12]().
* **Global Launchers**: Verifies that `install.ps1` correctly references `Join-Path $BinRoot "pocket.cmd"`, configures virtual environment python executables under `%LOCALAPP_DATA%\PocketDisasm\venv\Scripts\python.exe`, and updates the user `PATH` environment variable [tests/test_installer.py:13-18]().
* **Execution Flags & Logging**: Ensures support for headless/switch arguments such as `-NoLaunch`, `-Uninstall`, and explicit `-IdaDir` overrides, alongside transcript logging mechanisms (`Start-Transcript` directed to `installer.log`) [tests/test_installer.py:19-26]().
* **Dependency Pins**: Asserts that `pyproject.toml` correctly pins the unpublished upstream archive zip for `ida-pro-mcp` rather than relying on unreleased package indexes [tests/test_installer.py:27-31]().

```mermaid
graph TD
    A["InstallerTests"] --> B["install.ps1"]
    A --> C["install.cmd"]
    A --> D["pyproject.toml"]
    B --> E["Update-UserPath"]
    B --> F["Start-Transcript"]
    D --> G["ida-pro-mcp archive pin"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
```
Sources: [tests/test_installer.py:1-32]()

---

# Page: Core Module Tests

# Core Module Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_config.py](tests/test_config.py)
- [tests/test_diagnostics.py](tests/test_diagnostics.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_supervisor.py](tests/test_supervisor.py)
- [tests/test_transport.py](tests/test_transport.py)

</details>



## Purpose and Scope
This section details the unit test suite verifying the core backend modules of `pocket_disasm`, including the multi-session supervisor, unified MCP router, configuration management, diagnostics event logging, and MCP transport serialization. These tests utilize Python's built-in `unittest` framework combined with `unittest.mock` for process isolation and I/O mocking.

Sources: [tests/test_supervisor.py:1-68](), [tests/test_router.py:1-112](), [tests/test_config.py:1-45](), [tests/test_diagnostics.py:1-27](), [tests/test_transport.py:1-27]()

---

## Multi-Session Supervisor Testing
The supervisor test suite validates lifecycle orchestration, concurrency bounds, and directory isolation across worker instances. `SupervisorTests` ([tests/test_supervisor.py:9-66]()) tests three primary behaviors using `MultiSessionSupervisor` ([pocket_disasm/supervisor.py]()):

1. **Independent Worker Spawning**: `test_starts_eight_independent_workers` [tests/test_supervisor.py:10-30]() instantiates 8 concurrent worker sessions against mock binaries, verifying that unique ports are assigned, distinct `BackendProcess` instances are tracked, unique workspace directories are provisioned (`worker.log`), and all sessions transition to the `"ready"` state [tests/test_supervisor.py:24-28]().
2. **Capacity Enforcement**: `test_enforces_worker_capacity` [tests/test_supervisor.py:31-44]() configures `max_workers=2` [tests/test_supervisor.py:37]() and asserts that opening a third concurrent session throws a `RuntimeError` matching `"Worker limit"` [tests/test_supervisor.py:41]().
3. **Workspace Isolation**: `test_same_source_uses_isolated_worker_copies` [tests/test_supervisor.py:46-65]() checks that loading identical binary files into separate sessions duplicates them into isolated workspaces with independent process handles.

To avoid launching real IDA Pro instances during testing, `BackendProcess.start` is intercepted via `unittest.mock.patch` [tests/test_supervisor.py:20,38,57]().

```mermaid
graph TD
    subcode[SupervisorTests Code Space]
    TS[SupervisorTests.test_starts_eight_independent_workers] --> MSS[MultiSessionSupervisor]
    MSS --> BP[BackendProcess.start patched]
    BP --> WS[WorkerSession Workspace Creation]
    WS --> WL["worker.log Path Verification"]
    
    TS2[SupervisorTests.test_enforces_worker_capacity] --> MSS2[MultiSessionSupervisor max_workers=2]
    MSS2 -->|Exceeds limit| RE[RuntimeError Worker limit]

    style TS fill:#fff,stroke:#000,stroke-width:1px
    style MSS fill:#fff,stroke:#000,stroke-width:1px
    style BP fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Supervisor Mocking and Lifecycle Control Flow*

Sources: [tests/test_supervisor.py:1-68]()

---

## Unified Router and Session Scoping Tests
`RouterTests` ([tests/test_router.py:62-108]()) validates how `UnifiedMcpRouter` ([pocket_disasm/router.py]()) merges worker capabilities into a single MCP tool catalog and associates client connections with specific active databases.

- **Tool Catalog Transformation**: `test_exposes_one_catalog_with_database_routing` [tests/test_router.py:63-86]() mocks an underlying transport server (`FakeServer` [tests/test_router.py:11-51]()) and worker client (`FakeWorkerClient` [tests/test_router.py:53-60]()). It verifies that worker tool definitions receive an injected `database` parameter in their `inputSchema` [tests/test_router.py:75-76] and that raw initialization tools (`idalib_open`) are hidden in favor of `idb_open` [tests/test_router.py:77-78]().
- **Per-Client Binding**: `test_selected_database_is_scoped_to_mcp_client` [tests/test_router.py:87-108]() uses `FakeServer.context_id` [tests/test_router.py:16,101-107]() to simulate concurrent MCP clients (`http:agent-a` and `http:agent-b`) binding distinct databases (`first` and `second`) simultaneously, verifying isolated session context retrieval via `router.selected_current()` [tests/test_router.py:105,107]().

```mermaid
graph TD
    subcode2[RouterTests Code Space]
    RT[RouterTests.test_exposes_one_catalog_with_database_routing] --> FS[FakeServer]
    FS --> UMR[UnifiedMcpRouter]
    UMR --> FWC[FakeWorkerClient]
    FWC -->|Tool Call Routing| TC[Injected database Parameter]

    RT2[RouterTests.test_selected_database_is_scoped_to_mcp_client] --> FS2[FakeServer context_id]
    FS2 -->|Client A| BindA[router.bind_current first]
    FS2 -->|Client B| BindB[router.bind_current second]
    BindA --> SelA[router.selected_current first]
    BindB --> SelB[router.selected_current second]

    style RT fill:#fff,stroke:#000,stroke-width:1px
    style UMR fill:#fff,stroke:#000,stroke-width:1px
    style FWC fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Router Session Binding and Context Isolation Architecture*

Sources: [tests/test_router.py:1-112]()

---

## Configuration and Environment Discovery Tests
`ConfigTests` ([tests/test_config.py:10-42]()) targets configuration serialization and IDA Pro directory resolution logic within `pocket_disasm.config` ([pocket_disasm/config.py]()):

- **Round-Trip Serialization**: `test_settings_round_trip` [tests/test_config.py:11-17]() serializes a custom `Settings` instance to a temporary JSON file and asserts equality upon reloading [tests/test_config.py:15-16]().
- **Fallback Recovery**: `test_invalid_settings_fall_back` [tests/test_config.py:18-22]() feeds malformed text into `config.json` and asserts that `Settings.load()` gracefully falls back to default settings [tests/test_config.py:21-22]().
- **Legacy Port Migration**: `test_migrates_reserved_legacy_ports` [tests/test_config.py:24-30]() checks that legacy port configurations (e.g., port `8745`) are automatically translated to current ranges (port `13339`) [tests/test_config.py:29-30]().
- **Environment Discovery**: `test_discovers_idadir_environment` [tests/test_config.py:32-37]() patches `os.environ` with `IDADIR` pointing to a mock directory containing `idalib_filename()` [tests/test_config.py:35-36]() and verifies successful discovery [tests/test_config.py:37]().
- **Validation**: `test_rejects_directory_without_idalib` [tests/test_config.py:39-42]() confirms `is_ida_dir()` returns `False` for empty directories [tests/test_config.py:41]().

Sources: [tests/test_config.py:1-45]()

---

## Diagnostics and Event Logging Tests
`DiagnosticsTests` ([tests/test_diagnostics.py:10-24]()) verifies structured logging routines defined in `pocket_disasm.diagnostics` ([pocket_disasm/diagnostics.py]()):

- **Event and Exception Persistence**: `test_events_and_exceptions_are_persisted` [tests/test_diagnostics.py:11-23]() redirects `event_log_path` to a temporary file via `unittest.mock.patch` [tests/test_diagnostics.py:14](). It records an event using `append_event` [tests/test_diagnostics.py:15]() and captures a raised `RuntimeError` traceback using `append_exception` [tests/test_diagnostics.py:16-19]().
- **Tail Retrieval**: It reads back the log file using `tail_file` [tests/test_diagnostics.py:20](), parsing each line as JSON to verify event payload contents and exception stack trace strings [tests/test_diagnostics.py:21-23]().

Sources: [tests/test_diagnostics.py:1-27]()

---

## Transport and Protocol Parsing Tests
`TransportTests` ([tests/test_transport.py:7-24]()) checks JSON-RPC framing, Server-Sent Events (SSE) stream parsing, and error encapsulation in `pocket_disasm.transport` ([pocket_disasm/transport.py]()):

- **Multi-Format Parsing**: `test_parses_json_and_sse` [tests/test_transport.py:8-11]() ensures `parse_mcp_response()` correctly handles raw JSON payloads as well as `text/event-stream` payloads containing `event: message` prefixes [tests/test_transport.py:9-11]().
- **Result Extraction**: `test_extracts_structured_tool_result` [tests/test_transport.py:13-19]() verifies structured dictionary extraction from valid MCP tool call responses [tests/test_transport.py:14-19]().
- **Error Propagation**: `test_raises_worker_tool_error` [tests/test_transport.py:21-23]() asserts that tool execution flags marked with `"isError": True` trigger an immediate `McpTransportError` [tests/test_transport.py:22-23]().

Sources: [tests/test_transport.py:1-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_disasm/daemon.py](pocket_disasm/daemon.py)
- [pocket_disasm/router.py](pocket_disasm/router.py)
- [pocket_disasm/transport.py](pocket_disasm/transport.py)
- [pocket_disasm/ui.py](pocket_disasm/ui.py)
- [tests/test_daemon.py](tests/test_daemon.py)

</details>



## Purpose and Scope

This page provides formal technical definitions, implementation details, symbol pointers, and architectural roles for key terms, classes, functions, and transport protocols used across the `pocket_disasm` codebase. Each entry maps high-level natural language concepts to their exact code implementations.

---

## Technical Definitions & Code References

### Activity Line
A real-time status reporting mechanism within the Terminal Control Center (TUI) and diagnostic event stream that logs asynchronous worker tasks, startup states, and lifecycle transitions.
- **Symbol / File Pointers**: `pocket_disasm/ui.py` [pocket_disasm/ui.py:1-1053](), `pocket_disasm/diagnostics.py` [pocket_disasm/diagnostics.py:1-53]()

### BackendProcess
The process manager class responsible for spawning, monitoring, and terminating individual `ida-pro-mcp` worker instances configured against `idalib`. It manages per-worker temporary directories, local ports, standard output/error stream capture, and health probes.
- **Symbol / File Pointers**: `BackendProcess` in `pocket_disasm/backend.py` [pocket_disasm/backend.py:1-167]()

### BinRoot / ProductRoot
Refers to the installation directory of IDA Pro / IDALib (`ida_dir`), containing binaries, plugins, and specifically `idalib.dll` or shared library equivalents required to initialize headles IDA analysis sessions.
- **Symbol / File Pointers**: `discover_ida_dir`, `is_ida_dir` in `pocket_disasm/config.py` [pocket_disasm/config.py:1-179]()

### Control Center
The interactive Textual-based Terminal User Interface (TUI) providing dashboard visualization, worker telemetry, log inspection, configuration editing, agent integration management, and daemon lifecycle controls.
- **Symbol / File Pointers**: `PocketDisasmApp` in `pocket_disasm/ui.py` [pocket_disasm/ui.py:1-1053]()

### DaemonState
A dataclass capturing the current operating state of the background Pocket Disasm router daemon, including its OS process ID (`pid`), HTTP MCP endpoint URL (`endpoint`), running status boolean (`running`), and the probing mechanism used to detect it (`source`).
- **Symbol / File Pointers**: `DaemonState` in `pocket_disasm/daemon.py:16-22` [pocket_disasm/daemon.py:16-22]()

### Doctor
A diagnostic validation subsystem that verifies Python environment integrity, IDA directory presence, `idalib` loadability, and MCP transport connectivity.
- **Symbol / File Pointers**: `pocket_disasm/diagnostics.py` [pocket_disasm/diagnostics.py:1-53]()

### Half-Block Art
An ASCII/Unicode rendering utility that downsamples full-color HTML-formatted character art canvases into high-density half-block terminal character grids using RGB ANSI color sequences.
- **Symbol / File Pointers**: `render_halfblock_art` in `pocket_disasm/ui.py:164-184` [pocket_disasm/ui.py:164-184]()

### idb_* Tools
A suite of session-management MCP tools (`idb_open`, `idb_list`, `idb_select`, `idb_health`, `idb_wait`, `idb_save`, `idb_logs`, `idb_close`) exposed by the unified router to allow coding agents to control independent binary analysis sessions.
- **Symbol / File Pointers**: `idb_open`, `idb_list`, `idb_select`, `idb_close`, `idb_health`, `idb_wait`, `idb_save`, `idb_logs` in `pocket_disasm/router.py:21-108` [pocket_disasm/router.py:21-108]()

### IDALib
Hex-Rays' library mode API for IDA Pro, allowing headless programmatic interaction with IDA databases, decompilers, and analysis pipelines without launching the interactive Qt GUI.
- **Symbol / File Pointers**: `idalib` imported/used via `ida-pro-mcp` and `pocket_disasm/backend.py` [pocket_disasm/backend.py:1-167]()

### integrations.json / Integrations
The configuration management subsystem that injects the Pocket Disasm MCP endpoint into AI coding assistant configuration files (e.g., Claude Code, Cursor, VS Code, Windsurf, Codex) across global or project scopes.
- **Symbol / File Pointers**: `integrate_targets`, `integration_status` in `pocket_disasm/integrations.py` [pocket_disasm/integrations.py:1-200]()

### JSON-RPC
The lightweight remote procedure call protocol used for framing MCP method calls (`tools/call`, `resources/read`, `initialize`) over HTTP POST requests.
- **Symbol / File Pointers**: `McpHttpClient.request` in `pocket_disasm/transport.py:89-100` [pocket_disasm/transport.py:89-100]()

### MCP (Model Context Protocol)
An open standard protocol developed for securely connecting AI models to external data sources and tools, forming the communication layer between coding agents and Pocket Disasm.
- **Symbol / File Pointers**: `UnifiedMcpRouter` in `pocket_disasm/router.py:110-322` [pocket_disasm/router.py:110-321]()

### Pidfile
A runtime file storing the process ID (`pid`) of the active background router daemon, enabling reliable process probing, signaling, and stale process cleanup.
- **Symbol / File Pointers**: `pidfile_path`, `read_pidfile`, `write_pidfile` in `pocket_disasm/daemon.py:24-40` [pocket_disasm/daemon.py:24-40]()

### Router (`UnifiedMcpRouter`)
The core HTTP and MCP request multiplexer that exposes a single public endpoint (`/mcp`), binds transport sessions to individual binary databases, and routes tool calls to the appropriate worker backend.
- **Symbol / File Pointers**: `UnifiedMcpRouter` in `pocket_disasm/router.py:110-322` [pocket_disasm/router.py:110-321]()

### Session Capacity (`max_workers`)
The upper concurrency limit bounding the number of active `BackendProcess` worker instances that can run simultaneously. Configurable from 1 to 128 (default: 8).
- **Symbol / File Pointers**: `Settings.max_workers` in `pocket_disasm/config.py` [pocket_disasm/config.py:1-179](), `MultiSessionSupervisor` in `pocket_disasm/supervisor.py` [pocket_disasm/supervisor.py:1-200]()

### SSE (Server-Sent Events)
A unidirectional transport protocol over HTTP used by MCP streams to push asynchronous notifications and event streams back to clients, parsed via utility functions in the transport layer.
- **Symbol / File Pointers**: `parse_mcp_response` in `pocket_disasm/transport.py:14-28` [pocket_disasm/transport.py:14-28]()

### Supervisor (`MultiSessionSupervisor`)
The orchestration layer responsible for pooling, port allocation, background worker spawning, idle eviction, and lifecycle management across all active `WorkerSession` instances.
- **Symbol / File Pointers**: `MultiSessionSupervisor` in `pocket_disasm/supervisor.py` [pocket_disasm/supervisor.py:1-200]()

### WorkerSession
A domain object representing an active binary session, encapsulating its unique name/identifier, underlying `BackendProcess`, current state (`starting`, `ready`, `failed`, `closed`), and temporary workspace path.
- **Symbol / File Pointers**: `WorkerSession` in `pocket_disasm/supervisor.py` [pocket_disasm/supervisor.py:1-200]()

---

## Concept-to-Code Entity Mapping

The following diagram bridges natural language architectural concepts to their precise classes and functions in the codebase.

```mermaid
graph TD
    ConceptRouter[""Concept: Unified Router""] --> CodeRouter[""pocket_disasm/router.py:UnifiedMcpRouter""]
    ConceptSupervisor[""Concept: Supervisor""] --> CodeSupervisor[""pocket_disasm/supervisor.py:MultiSessionSupervisor""]
    ConceptSession[""Concept: WorkerSession""] --> CodeSession[""pocket_disasm/supervisor.py:WorkerSession""]
    ConceptBackend[""Concept: BackendProcess""] --> CodeBackend[""pocket_disasm/backend.py:BackendProcess""]
    ConceptDaemon[""Concept: DaemonState""] --> CodeDaemon[""pocket_disasm/daemon.py:DaemonState""]
    ConceptTransport[""Concept: MCP HTTP Transport""] --> CodeTransport[""pocket_disasm/transport.py:McpHttpClient""]

    classDef concept fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef code fill:#f1f1f1,stroke:#333,stroke-width:1px;
    class ConceptRouter,ConceptSupervisor,ConceptSession,ConceptBackend,ConceptDaemon,ConceptTransport concept;
    class CodeRouter,CodeSupervisor,CodeSession,CodeBackend,CodeDaemon,CodeTransport code;
```

Sources: `pocket_disasm/router.py`, `pocket_disasm/supervisor.py`, `pocket_disasm/backend.py`, `pocket_disasm/daemon.py`, `pocket_disasm/transport.py`