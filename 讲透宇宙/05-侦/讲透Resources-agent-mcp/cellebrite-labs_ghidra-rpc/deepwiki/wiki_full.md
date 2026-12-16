# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



`ghidra-rpc` is a CLI-driven reverse engineering skill and background daemon developed at **Cellebrite Labs** `[README.md:1-13]`. It wraps the [Ghidra](https://ghidra-sre.org/) software reverse engineering suite, enabling automated, programmatic binary analysis via structured JSON-RPC over local IPC transports `[README.md:8-11], [AGENTS.md:5-9]`. By keeping an embedded Ghidra JVM warm in a background process, `ghidra-rpc` avoids the heavy startup latency of launching Ghidra repeatedly while preserving all project annotations, renames, and type definitions across sessions `[README.md:73-78]`.

## High-Level Architecture

The system operates across a client-daemon-JVM boundary `[README.md:66-71]`. A command-line client invoked by an LLM agent or human operator communicates via newline-delimited JSON messages `[README.md:67-71]`. On POSIX systems, transport is handled via Unix domain sockets `[AGENTS.md:40-47]`. On Windows, where `AF_UNIX` is unavailable in standard CPython, communication relies on a token-authenticated loopback TCP descriptor `[AGENTS.md:47-51]`. The daemon hosts an in-process Java Virtual Machine running PyGhidra `[AGENTS.md:53-63]`, executing requests against a persistent Ghidra project and database `[README.md:73-78]`.

```mermaid
graph TD
    Client["ghidra_rpc/cli.py"] -->|"JSON / Newline"| Transport["ghidra_rpc/transport.py"]
    Transport -->|"Unix Socket / TCP"| Daemon["ghidra_rpc/daemon.py"]
    Daemon -->|"PyGhidra JVM"| Server["ghidra_rpc/server/main.py"]
    Server -->|"Context & Tools"| GhidraEngine["ghidra_rpc/server/context.py"]
```
Sources: `[AGENTS.md:32-63]`, `[README.md:64-78]`

Repository layout partitions functionality into client-side CLI orchestration, session routing, and an embedded server component containing tool modules `[AGENTS.md:10-109]`.

```mermaid
graph TD
    Repo["ghidra-rpc"] --> ClientPkg["ghidra_rpc/"]
    ClientPkg --> CLI["cli.py"]
    ClientPkg --> Client["client.py"]
    ClientPkg --> Daemon["daemon.py"]
    ClientPkg --> Session["session.py"]
    ClientPkg --> Transport["transport.py"]
    ClientPkg --> ServerPkg["server/"]
    ServerPkg --> ServerMain["main.py"]
    ServerPkg --> Launcher["launcher.py"]
    ServerPkg --> Context["context.py"]
    ServerPkg --> Tools["tools/"]
```
Sources: `[AGENTS.md:32-109]`

## 1.1. Installation & Setup

Setting up `ghidra-rpc` requires matching runtime prerequisites, configuring environment variables, and installing the package `[README.md:29-32]`. The system depends on Ghidra 11+, Java 17+, and Python 3.11+ `[README.md:29]`. The installation environment must define `GHIDRA_INSTALL_DIR` to point to the root directory of the Ghidra installation `[README.md:30]`. The package provides two main entrypoints, `ghidra-rpc` for client commands and `ghidra-rpcd` for daemon execution, managed via project metadata in `pyproject.toml` `[AGENTS.md:16]`.

For detailed prerequisites, `GHIDRA_INSTALL_DIR` configuration, `uv` installation steps, and packaging notes, see [Installation & Setup](#1.1).

Sources: `[README.md:29-32]`, `[AGENTS.md:16-21]`

## 1.2. Quickstart & Workflows

Typical usage sessions start with initializing a daemon against a Ghidra project `[README.md:41-49]`. Operators or automated agents can load binaries, decompile functions, search memory, resolve cross-references, and perform modifications that persist back to project databases `[README.md:15-25, 41-49]`. Structured workflows are documented for specialised reverse engineering scenarios, including analyzing Android APKs and DEX bytecode, executing vulnerability research passes, conducting binary audits, and performing patch analyses `[AGENTS.md:26-30]`.

For step-by-step walkthroughs and domain-specific workflow flows, see [Quickstart & Workflows](#1.2).

Sources: `[README.md:15-49]`, `[AGENTS.md:22-30]`

## 1.3. Troubleshooting

Interacting with an embedded JVM and local IPC layer can occasionally introduce failures such as Java heap exhaustion, orphaned stale sockets, GUI timeouts, display server issues under Wayland, or visibility discrepancies between headless and GUI program analysis states `[AGENTS.md:23]`. Understanding the lifecycle of daemon instances and session lock files helps diagnose and recover from abrupt terminations or environment mismatches.

For common failure modes, JVM heap adjustments, stale socket cleanup, and GUI headless visibility solutions, see [Troubleshooting](#1.3).

Sources: `[AGENTS.md:23]`

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install.md](docs/install.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [ghidra_rpc/__init__.py](ghidra_rpc/__init__.py)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page details the prerequisites, environment configuration, package specifications, and installation workflows for `ghidra-rpc`. It covers system requirements (Ghidra 11+, Java 17+, Python 3.11+), environment variable configuration (`GHIDRA_INSTALL_DIR`), package installation via `uv`, entrypoint mappings defined in `pyproject.toml`, and platform-specific transport variations (Unix domain sockets versus Windows TCP loopback descriptors).

Sources: [docs/install.md:1-91](), [pyproject.toml:1-37]()

---

## System Prerequisites

The daemon runtime bridges Python and Java via `jpype1` [pyproject.toml:10]() and `pyghidra` [pyproject.toml:8](), interacting directly with the Ghidra reverse engineering suite. Consequently, strict dependency versions must be present on the host system:

| Component | Minimum Version | Purpose / Validation |
| :--- | :--- | :--- |
| **Python** | `>=3.11` | Host language for the CLI client and daemon runtime [pyproject.toml:6](). Validated via `python3 --version` [docs/install.md:6](). |
| **Java (JDK)** | `17+` | Required by the underlying Ghidra JVM runtime [docs/install.md:8](). Validated via `java --version` [docs/install.md:8](). |
| **Ghidra** | `11.0+` | Core analysis engine (SRE suite) [docs/install.md:5](). Must be unpacked locally [docs/install.md:5](). |
| **uv** | Latest | Fast Python package and tool manager used for installation [docs/install.md:7](). |

Sources: [docs/install.md:3-9](), [pyproject.toml:6-11]()

---

## Environment Configuration: `GHIDRA_INSTALL_DIR`

The background daemon relies on the `GHIDRA_INSTALL_DIR` environment variable to locate Ghidra's installation path (specifically the directory containing `ghidraRun` or `ghidraRun.bat`) [docs/install.md:10-23](). Without this variable, the daemon refuses to start [docs/install.md:25]().

### Unix / macOS Configuration
Add the export to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.) [docs/install.md:15-17]():
```bash
export GHIDRA_INSTALL_DIR=/opt/ghidra_11.3
```

### Windows PowerShell Configuration
Set the session or user environment variable [docs/install.md:21-23]():
```powershell
$env:GHIDRA_INSTALL_DIR = 'C:\Tools\ghidra_11.3'
```

Sources: [docs/install.md:10-26](), [docs/install.md:64-70]()

---

## Package Structure & Entrypoints

Packaging is defined via `pyproject.toml` using the `hatchling` build backend [pyproject.toml:24-26](). Dependencies include `pyghidra`, `click`, and `jpype1` [pyproject.toml:7-11]().

The CLI client (`ghidra-rpc`) and background daemon (`ghidra-rpcd`) are exposed as executable script entry points mapped directly to Python functions inside the `ghidra_rpc` package [pyproject.toml:20-23]():

```mermaid
graph TD
    sub5["User CLI Command"] -->|Invokes| ep1["ghidra-rpc"]
    sub6["Daemon Manager"] -->|Invokes| ep2["ghidra-rpcd"]
    
    sub1["pyproject.toml"] -->|Defines Script| ep1
    sub1 -->|Defines Script| ep2
    
    ep1 -->|Maps to| fn1["ghidra_rpc.cli:main"]
    ep2 -->|Maps to| fn2["ghidra_rpc.daemon:main"]
    
    fn1 -->|Parses via| clk["click>=8.1.0"]
    fn2 -->|Boots| jvm["Embedded JVM via jpype1 & pyghidra"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class ep1,ep2,fn1,fn2,clk,jvm,sub1 default;
```
*Figure 1.1: Natural Language Space to Code Entity Space mapping for project entrypoints and dependency linkage.*

Sources: [pyproject.toml:1-30](), [docs/install.md:79-84]()

---

## Installation via `uv`

Installation is managed using `uv tool install` for isolated command-line execution or `uv pip install -e` for developer workflows [docs/install.md:30-34]().

```bash
# Production tool installation from source directory
uv tool install /path/to/ghidra-rpc

# Development editable installation
uv pip install -e /path/to/ghidra-rpc
```

### Verification
Once installed, verify the installation version using the primary CLI entrypoint [docs/install.md:74-77]():
```bash
ghidra-rpc --version
# Should print: ghidra-rpc, version 0.2.0
```

Sources: [docs/install.md:27-38](), [docs/install.md:72-77](), [ghidra_rpc/__init__.py:1-3]()

---

## Platform-Specific Transport Setup

The installation handling adapts its local transport depending on the host operating system architecture:

```mermaid
graph TD
    sub1["Operating System Detection"] -->|Linux / macOS| sub2["Unix Domain Socket"]
    sub1 -->|Windows| sub3["Loopback TCP + Token"]
    
    sub2 -->|Creates| path1["/tmp/ghidra-rpc-XXXXXXXX.sock"]
    sub3 -->|Creates| path2["%LOCALAPPDATA%\\ghidra-rpc\\ghidra-rpc-<hash>.sock"]
    
    path1 -->|Direct IPC| daemon["ghidra-rpcd Daemon"]
    path2 -->|Authenticated TCP| daemon

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class sub1,sub2,sub3,path1,path2,daemon default;
```
*Figure 1.2: Cross-platform transport instantiation mapping code paths for IPC bindings.*

### Windows Transport Details
CPython on Windows does not support `AF_UNIX` sockets [docs/install.md:55-56](). Consequently, `ghidra-rpcd` binds to a local TCP socket on `127.0.0.1` [docs/install.md:56-57](). To secure the loopback port against arbitrary local processes, the daemon generates a random authentication token at startup [docs/install.md:57-58](). Both the assigned port and token are written to a credential descriptor file located at `%LOCALAPPDATA%\ghidra-rpc\ghidra-rpc-<hash>.sock` [docs/install.md:58-60]().

Sources: [docs/install.md:39-62]()

---

# Page: Quickstart & Workflows

# Quickstart & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/flows/android-apk.md](docs/flows/android-apk.md)
- [docs/flows/binary-audit.md](docs/flows/binary-audit.md)
- [docs/flows/patch-analysis.md](docs/flows/patch-analysis.md)
- [docs/flows/vulnerability-research.md](docs/flows/vulnerability-research.md)
- [docs/quickstart.md](docs/quickstart.md)

</details>



## Purpose and Scope
This page details typical usage sessions and documented analytical workflows supported by `ghidra-rpc`. It bridges command-line user actions with underlying execution routines across four core analysis domains: Android APK/DEX binaries, vulnerability research, patch analysis, and general binary audits.

---

## 1. Quickstart Session
A standard analytical session involves starting the RPC daemon, loading a target binary into a project, executing queries, annotating findings, and shutting down cleanly [docs/quickstart.md:1-108]().

```bash
# Start daemon in background with headless mode
ghidra-rpc start --project /tmp/my-project.gpr --headless --detach

# Load target binary
export GHIDRA_RPC_PROJECT=/tmp/my-project.gpr
ghidra-rpc load /usr/bin/ls

# Explore metadata and functions
ghidra-rpc metadata ls
ghidra-rpc functions ls --limit 50 --offset 0
ghidra-rpc decompile ls main

# Annotate findings
ghidra-rpc rename-function ls FUN_00401234 parse_arguments
ghidra-rpc set-comment ls 0x00401234 --comment "Parses CLI arguments" --type pre

# Shutdown daemon
ghidra-rpc stop
```[docs/quickstart.md:5-84]()

### Diagram: Quickstart Lifecycle & Execution Flow
The following diagram maps high-level user workflow commands to the underlying Python CLI handling (`ghidra_rpc/cli.py`) and server socket dispatch (`ghidra_rpc/server/main.py`).

```mermaid
graph TD
    UserCmd["User CLI Command"] -->|Invokes Click Group| CliModule["ghidra_rpc/cli.py"]
    CliModule -->|Sends JSON-RPC over Socket| Transport["ghidra_rpc/transport.py"]
    Transport -->|Unix Socket / TCP| ServerMain["ghidra_rpc/server/main.py"]
    ServerMain -->|Dispatches Handler| ToolModule["ghidra_rpc/server/tools/*"]
    ToolModule -->|Interacts with JVM| GhidraAPI["Ghidra Headless/GUI API"]

    style UserCmd fill:#none,stroke:#333,stroke-width:2px
    style CliModule fill:#none,stroke:#333,stroke-width:2px
    style Transport fill:#none,stroke:#333,stroke-width:2px
    style ServerMain fill:#none,stroke:#333,stroke-width:2px
    style ToolModule fill:#none,stroke:#333,stroke-width:2px
    style GhidraAPI fill:#none,stroke:#333,stroke-width:2px
```
Sources: `docs/quickstart.md:1-109`

---

## 2. Android APK / DEX Analysis Workflow
Ghidra provides native APK and DEX support through its built-in **Dalvik** processor and FileFormats loaders (`Android APK`, `DEX`, `CDEX`) without requiring external extensions [docs/flows/android-apk.md:3-6]().

### DEX Loading Rules
* `classes.dex` (raw DEX): Loaded as a single program via the `DEX` loader [docs/flows/android-apk.md:13-15]().
* Single-dex `*.apk`: Loaded via `Android APK` loader [docs/flows/android-apk.md:13-16]().
* Multi-dex `*.apk`: Only the primary `classes.dex` is loaded by default; additional DEX files must be extracted manually [docs/flows/android-apk.md:17-46]().

```bash
# Extract and load multi-dex APK parts
unzip -l app.apk | grep '\.dex$'
mkdir -p /tmp/app-dex && cd /tmp/app-dex
unzip -o /path/to/app.apk 'classes*.dex'
for d in classes*.dex; do mv "$d" "app-$d"; done

ghidra-rpc load /tmp/app-dex/app-classes.dex
ghidra-rpc load /tmp/app-dex/app-classes2.dex
ghidra-rpc list-binaries
```[docs/flows/android-apk.md:40-52]()

### Symbol Naming & Addressing Considerations
* **Class Qualification**: Symbols use `::` separators (e.g., `com::example::MainActivity::onCreate`) [docs/flows/android-apk.md:58-62]().
* **DEX Strings vs. `string_data_item`**: `strings` returns the content address (no symbol), while `symbols` returns the enclosing `string_data_item` address labeled with `strings::...` which functions as a valid reference target [docs/flows/android-apk.md:88-103]().
* **Cross-Binary References**: To resolve cross-dex calls (`classes3.dex` calling `classes5.dex`), load all related dex programs and pass `--all-binaries` to `xrefs-to` [docs/flows/android-apk.md:115-140]().

### Diagram: Multi-DEX Extraction & Cross-Binary Resolution
```mermaid
graph TD
    MultiDexAPK["Multi-DEX APK Archive"] -->|Unzip / Extract| DexFiles["classes*.dex Files"]
    DexFiles -->|ghidra-rpc load| ProgramRegistry["Independent Ghidra Programs"]
    ProgramRegistry -->|ghidra-rpc xrefs-to --all-binaries| CrossResolution["Resolved Cross-DEX Call Sites"]

    style MultiDexAPK fill:#none,stroke:#333,stroke-width:2px
    style DexFiles fill:#none,stroke:#333,stroke-width:2px
    style ProgramRegistry fill:#none,stroke:#333,stroke-width:2px
    style CrossResolution fill:#none,stroke:#333,stroke-width:2px
```
Sources: `docs/flows/android-apk.md:1-155`

---

## 3. Vulnerability Research Workflow
Vulnerability analysis targets high-risk API imports and traces data flows from sources to sinks [docs/flows/vulnerability-research.md:1-14]().

### Risky Import Patterns
* **Buffer Overflows**: `strcpy`, `strcat`, `gets`, `sprintf`, `vsprintf`, unbounded `scanf`/`sscanf` [%s], unchecked `memcpy`/`memmove` [docs/flows/vulnerability-research.md:7-10]().
* **Command Injection**: `system`, `popen`, `exec*` interacting with user input [docs/flows/vulnerability-research.md:11]().
* **Memory Corruption**: Unchecked integer expressions in `malloc`, improper `free` handling [docs/flows/vulnerability-research.md:12-13]().

### Investigation Sequence
1. Locate import references: `ghidra-rpc xrefs-to binary strcpy` [docs/flows/vulnerability-research.md:17-20]()
2. Decompose callers: `ghidra-rpc decompile binary <caller> --timeout 120` [docs/flows/vulnerability-research.md:22-25]()
3. Trace backwards with stack noise suppression: `ghidra-rpc xrefs-to binary <caller> --no-stack` [docs/flows/vulnerability-research.md:27-32]()
4. Apply annotations: `ghidra-rpc set-comment` and `ghidra-rpc rename-function` [docs/flows/vulnerability-research.md:34-39]()

Sources: `docs/flows/vulnerability-research.md:1-40`

---

## 4. Patch Analysis Workflow
Patch analysis compares old and new binary versions to identify modified functions, security fixes, or added capabilities [docs/flows/patch-analysis.md:1-5]().

```bash
# Load both binary versions
ghidra-rpc load /path/to/binary_v1
ghidra-rpc load /path/to/binary_v2

# Run version tracking filtering out unchanged functions
ghidra-rpc version-track binary_v1 binary_v2 --changed-only

# Diff specific modified functions
ghidra-rpc function-diff binary_v1 <func_name> binary_v2 <func_name>
```[docs/flows/patch-analysis.md:9-62]()

### Version Tracking Metrics & Correlators
* **Auto Correlators**: Combines exact bytes, exact instructions, symbol names, references, and BSim feature vectors [docs/flows/patch-analysis.md:21-25]().
* **Deduplication**: Automatically retains only the highest-scoring destination match per source function [docs/flows/patch-analysis.md:49-53]().
* **Function Diffing**: `function-diff` normalizes auto-generated variable names to yield a clean unified diff [docs/flows/patch-analysis.md:57-68]().

Sources: `docs/flows/patch-analysis.md:1-142`

---

## 5. Binary Audit Workflow
Binary audits systematically enumerate binary structure, imports, exports, string constants, and control flow graphs [docs/flows/binary-audit.md:1-13]().

```bash
ghidra-rpc load /path/to/binary
ghidra-rpc metadata binary
ghidra-rpc imports binary
ghidra-rpc exports binary
ghidra-rpc strings binary "password" --limit 20
ghidra-rpc functions binary --limit 100 --offset 0
ghidra-rpc xrefs-from binary main --no-stack
```[docs/flows/binary-audit.md:5-13]()

### Audit Best Practices
* **Pagination**: Use `--limit` and `--offset` on `functions` queries, tracking progress via the returned `total` and `count` parameters [docs/flows/binary-audit.md:17-22]().
* **Noise Reduction**: Use `--no-stack` with `xrefs-from` to suppress irrelevant `Stack[-0x...]` frame references [docs/flows/binary-audit.md:24-28]().
* **Incremental Renaming**: Rename functions during traversal; rename propagation immediately updates callers' decompiled code representations [docs/flows/binary-audit.md:30-31]().

Sources: `docs/flows/binary-audit.md:1-32`

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/install.md](docs/install.md)
- [docs/internals.md](docs/internals.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)

</details>



The purpose of this page is to document common runtime failures, environmental constraints, and diagnostic strategies for `ghidra-rpc`. It covers JVM memory limits, IPC transport discrepancies across operating systems, GUI launch timeouts, Wayland/display integration quirks, and state persistence discrepancies between headless and GUI execution contexts.

Sources: `docs/troubleshooting.md:1-176()`, `docs/internals.md:1-125()`, `docs/install.md:1-92()`

---

## Environment and Initialization Failures

### Missing Installation Directory
The background daemon refuses to start if the Ghidra installation path is not provided [docs/install.md:25-25()]. 

* **Symptom**: Daemon initialization halts with the error: `"GHIDRA_INSTALL_DIR environment variable is not set"`.
* **Fix**: Export the variable pointing to the root Ghidra directory before running daemon commands [docs/troubleshooting.md:7-10()].

Sources: `docs/install.md:10-26()`, `docs/troubleshooting.md:3-11()`

### JVM Out of Memory Constraints
Analysis workloads involving large binaries can exceed the default Java Virtual Machine heap allocation.

* **Symptom**: Analysis hangs indefinitely or crashes with explicit Java heap space errors [docs/troubleshooting.md:15-15()].
* **Fix**: Configure `_JAVA_OPTIONS` prior to launching the daemon instance [docs/troubleshooting.md:17-21()]:
  ```bash
  export _JAVA_OPTIONS="-Xmx8g"
  ghidra-rpc start --project /tmp/project.gpr --headless
  ```

Sources: `docs/troubleshooting.md:13-22()`

### macOS Framework Python Restrictions
Ghidra's GUI integration relies heavily on macOS framework Python bindings to properly manage AWT and Swing event loops.

* **Symptom**: GUI mode terminates immediately on macOS with AWT or Swing initialization failures [docs/troubleshooting.md:53-53()].
* **Cause**: Non-standard Python environments lack the required framework hooks [docs/troubleshooting.md:54-57()].
* **Fix**: Execute via the system framework Python binary or default to headless execution [docs/troubleshooting.md:59-67()].

Sources: `docs/troubleshooting.md:50-68()`

---

## IPC Transport and Session Persistence Failures

### Stale Sockets and Loopback Descriptors
Clients communicate with the daemon via platform-specific local endpoints. If a daemon process is forcefully terminated (e.g., via `SIGKILL` or system reboot), cleanup routines may be bypassed.

* **Symptom**: CLI commands fail with "Address already in use" or status checks report the daemon as inactive while binding attempts fail [docs/troubleshooting.md:26-26()].
* **Unix Resolution**: Remove the stale domain socket file located in the temporary state directory [docs/troubleshooting.md:28-36()]:
  ```bash
  rm /tmp/ghidra-rpc-XXXXXXXX.sock
  ```
* **Windows Resolution**: Windows builds use a loopback TCP descriptor file containing the assigned port and authentication token under `%LOCALAPPDATA%\ghidra-rpc\ghidra-rpc-XXXXXXXX.sock` [docs/install.md:55-60(), docs/troubleshooting.md:40-43()]. While persistent across reboots, subsequent commands will normally detect a dead port, automatically purge old descriptors, and bind a new port/token pair [docs/troubleshooting.md:44-48()].

Sources: `docs/troubleshooting.md:24-49()`, `docs/install.md:55-62()`, `docs/internals.md:86-92()`

### Missing Session Context on Restart
The `restart` command relies on persistent JSON session metadata to reconstruct the active daemon configuration [docs/internals.md:6-18()].

* **Symptom**: Executing `ghidra-rpc restart` fails with `"No saved session for /path. Use 'ghidra-rpc start' first."` [docs/troubleshooting.md:152-153()].
* **Fix**: Supply explicit mode flags (such as `--headless`) to initialize a fresh session file [docs/troubleshooting.md:158-161()].

Sources: `docs/troubleshooting.md:150-162()`, `docs/internals.md:6-18()`

---

## GUI Timeouts and Display Contexts

### GUI Startup and Polling Timeouts
Cold initialization of the Ghidra GUI (JVM boot, window creation, project loading) frequently exceeds default short timeouts.

* **Symptom**: `ghidra-rpc restart` or `start` in GUI mode returns a response with a `warning` field, or exits with a `RestartTimeout` exception [docs/troubleshooting.md:69-73()].
* **Implementation Details**: `GuiContext._wait_for_project()` polls `AppInfo.getActiveProject()` at 0.5-second intervals with a 240-second ceiling to verify that the target workspace is loaded [docs/internals.md:64-69()]. On Windows, path normalization logic in `GuiContext._normalize_project_location()` strips leading slashes from URL-derived `ProjectLocator.getLocation()` outputs to ensure successful string matching against local filesystem paths [docs/internals.md:71-84()].
* **Fix**: Increase the timeout threshold explicitly [docs/troubleshooting.md:86-89()]:
  ```bash
  ghidra-rpc restart --project /tmp/re.gpr --timeout 300
  ```

Sources: `docs/troubleshooting.md:69-94()`, `docs/internals.md:64-84()`

### Wayland and Headless Display Rendering
Running GUI operations over remote SSH connections or modern Wayland compositors can cause rendering hangs or window propagation failures.

* **Symptom**: `ghidra-rpc start` without `--headless` hangs indefinitely with no visible application window [docs/troubleshooting.md:95-98()].
* **Fix**: Force non-reparenting window manager compatibility for Java Swing bindings [docs/troubleshooting.md:101-104()]:
  ```bash
  export _JAVA_AWT_WM_NONREPARENTING=1
  ```
  Alternatively, fallback to headless operation if graphical interaction is unnecessary [docs/troubleshooting.md:100-100()].

Sources: `docs/troubleshooting.md:95-107()`

```mermaid
title "Daemon Startup and Project Polling Lifecycle"
graph TD
    A["ghidra_rpc.cli.py"] -->|"start_background()"| B["ghidra_rpc.daemon.py"]
    B -->|"Spawns Process & Saves"| C["session.py Session File"]
    B -->|"Waits for Endpoint"| D["GuiContext._wait_for_project()"]
    D -->|"Polls Active Project"| E["AppInfo.getActiveProject()"]
    E -->|"Normalizes Location"| F["GuiContext._normalize_project_location()"]
    F -->|"Matches Target GPR"| G["Active RPC Server Ready"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: `docs/internals.md:19-54()`, `docs/internals.md:64-84()`

---

## Program Visibility and Data Persistence Discrepancies

### Headless Re-Import Volatility
Headless instances isolate execution cycles around explicit project imports.

* **Symptom**: Commands fail with "Binary not found" following a daemon restart [docs/troubleshooting.md:118-120()].
* **Cause**: Headless workflows re-import binaries into dynamically allocated project spaces on restart, altering internal binary keys [docs/troubleshooting.md:121-123()].
* **Fix**: Re-instantiate the target binary via `ghidra-rpc load <path>` or inspect project contents using `ghidra-rpc list-project-programs` [docs/troubleshooting.md:125-127()].

Sources: `docs/troubleshooting.md:118-128()`

### GUI Mode `list-binaries` Scope Restrictions
The list of active programs depends heavily on whether the execution context operates in headless mode or attaches to a live interactive tool window.

* **Symptom**: `list-binaries` yields an empty list `{"binaries": []}` despite successful file imports [docs/troubleshooting.md:138-141()].
* **Cause**: In GUI mode, `list-binaries` queries programs actively open inside an interactive Ghidra tool container (such as CodeBrowser) rather than scanning inactive repository files [docs/troubleshooting.md:142-145()].
* **Fix**: Use `ghidra-rpc list-project-programs` to view project database contents, or open the target program within the CodeBrowser tool window [docs/troubleshooting.md:147-148()].

Sources: `docs/troubleshooting.md:138-149()`

### Database Persistence vs. Raw File Access
Modifications applied through RPC endpoints are committed directly to project database structures.

* **Symptom**: Applied renames, comments, and datatype updates are missing when reviewing files in the Ghidra GUI [docs/troubleshooting.md:165-167()].
* **Cause**: Opening raw binary files directly from disk (via File -> Open File) instead of loading the managed project copy bypasses database changes [docs/troubleshooting.md:169-174()].
* **Fix**: Always open the managed project copy from Ghidra's Project browser window rather than referencing raw disk binaries [docs/troubleshooting.md:173-174()].

Sources: `docs/troubleshooting.md:164-176()`

```mermaid
title "Failure Mode to Code Entity Mapping"
graph TD
    SF["Stale Socket / Auth Token Error"] -->|"Involves"| TS["transport.py & session.py"]
    GTIM["GUI Startup Timeout"] -->|"Involves"| GC["GuiContext._wait_for_project()"]
    JVM["Java Heap Space Out of Memory"] -->|"Involves"| JVMOPT["_JAVA_OPTIONS configuration"]
    VIS["GUI list-binaries Empty"] -->|"Involves"| CB["GuiContext CodeBrowser Tool"]

    style SF fill:none,stroke:#000,stroke-width:2px
    style TS fill:none,stroke:#000,stroke-width:2px
    style GTIM fill:none,stroke:#000,stroke-width:2px
    style GC fill:none,stroke:#000,stroke-width:2px
    style JVM fill:none,stroke:#000,stroke-width:2px
    style JVMOPT fill:none,stroke:#000,stroke-width:2px
    style VIS fill:none,stroke:#000,stroke-width:2px
    style CB fill:none,stroke:#000,stroke-width:2px
```
Sources: `docs/troubleshooting.md:24-49()`, `docs/internals.md:64-84()`, `docs/troubleshooting.md:138-149()`

---

# Page: Client & Transport Layer

# Client & Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/cli.py](ghidra_rpc/cli.py)
- [ghidra_rpc/client.py](ghidra_rpc/client.py)

</details>



## Purpose & Scope

The client and transport layer provides the user-facing and programmatic entry points into the `ghidra-rpc` ecosystem. It bridges external user commands and API calls with the background Ghidra daemon through a robust local IPC mechanism, structured JSON-RPC messaging, and persistent session registries. 

This page serves as a high-level parent overview of the client architecture. For comprehensive implementation details, consult the child pages linked below:
- CLI Command Surface: See [CLI Command Surface](#2.1)
- Wire Protocol & Client Requests: See [Wire Protocol & Client Requests](#2.2)
- IPC Transport (Unix sockets & Windows TCP): See [IPC Transport (Unix sockets & Windows TCP)](#2.3)
- Sessions & Instance Registry: See [Sessions & Instance Registry](#2.4)

---

## 2.1. CLI Command Surface

The Command Line Interface (CLI) is defined using the `click` library in `ghidra_rpc/cli.py` [ghidra_rpc/cli.py:1-153] and acts as the primary operator-facing tool. It processes user input, validates parameters using custom types like `HexInt` [ghidra_rpc/cli.py:18-35], resolves project paths via `_resolve_project` [ghidra_rpc/cli.py:49-60], and standardizes output formatting into JSON streams using `_json_output` and `_json_error` [ghidra_rpc/cli.py:63-71]. 

Daemons and sessions are discovered dynamically by combining registry lookups with local socket file scanning under `_SOCKET_SCAN_DIR` [ghidra_rpc/cli.py:74-146]. For details on group commands, option parameters, and the complete subcommand catalog, see [CLI Command Surface](#2.1).

```mermaid
graph TD
    User["User CLI Input"] --> ClickGroup["cli() [ghidra_rpc/cli.py:149]"]
    ClickGroup --> ResolveProj["_resolve_project() [ghidra_rpc/cli.py:49]"]
    ClickGroup --> CommandRouting["Subcommand (e.g. start, decompile, analyze)"]
    CommandRouting --> OutputHandler["_json_output() / _json_error() [ghidra_rpc/cli.py:63]"]
    
    subgraph "Discovery & Registry"
        ScanDir["_SOCKET_SCAN_DIR [ghidra_rpc/cli.py:46]"] --> Discover["_discover_instances() [ghidra_rpc/cli.py:74]"]
    end
```
*Sources: ghidra_rpc/cli.py:1-149*

---

## 2.2. Wire Protocol & Client Requests

Communication between the client (or CLI) and the running daemon occurs over newline-delimited JSON request and response envelopes implemented in `ghidra_rpc/client.py` [ghidra_rpc/client.py:1-181]. The core request function, `send_request`, serializes commands alongside unique identifiers (`uuid.uuid4()`), handles operation-specific timeout derivation via `_derive_socket_timeout`, and raises explicit exceptions like `DaemonNotRunning` or `DaemonError` when faults occur [ghidra_rpc/client.py:13-134].

To streamline long-running operations or recover from stale states, `send_request_with_auto_restart` transparently attempts background daemon recovery using stored session metadata before retrying the payload [ghidra_rpc/client.py:137-181]. For detailed envelope schemas, network read buffers, and error recovery policies, see [Wire Protocol & Client Requests](#2.2).

```mermaid
graph TD
    ClientReq["Client Request Call"] --> DeriveTimeout["_derive_socket_timeout() [ghidra_rpc/client.py:40]"]
    DeriveTimeout --> TransportConn["transport.connect() [ghidra_rpc/client.py:96]"]
    TransportConn --> SendPayload["send_request() [ghidra_rpc/client.py:64]"]
    SendPayload --> CheckResp{"Response ok?"}
    CheckResp -- "Yes" --> ReturnData["Return Response Dict"]
    CheckResp -- "No" --> RaiseErr["Raise DaemonError [ghidra_rpc/client.py:18]"]
    
    subgraph "Auto-Restart Fallback"
        SendPayload -- "DaemonNotRunning" --> LoadSession["session_mod.load() [ghidra_rpc/client.py:164]"]
        LoadSession --> RestartDaemon["daemon_mod.start_background() [ghidra_rpc/client.py:171]"]
        RestartDaemon --> RetryReq["Retry send_request() [ghidra_rpc/client.py:178]"]
    end
```
*Sources: ghidra_rpc/client.py:1-181*

---

## 2.3. IPC Transport (Unix sockets & Windows TCP)

The transport layer abstracts operating system differences to establish a reliable, secure local communication channel between clients and the daemon runtime. On POSIX-compliant systems, it leverages local `AF_UNIX` domain sockets, while on Windows environments it utilizes token-authenticated loopback TCP socket descriptors. 

This abstraction is encapsulated behind helper utilities that handle connection handshakes and authentication tokens [ghidra_rpc/client.py:96]. For further information on socket descriptor creation, permission tightening, and platform-specific quirks, see [IPC Transport (Unix sockets & Windows TCP)](#2.3).

```mermaid
graph TD
    ConnectCall["transport.connect()"] --> PlatformCheck{"Operating System"}
    PlatformCheck -- "POSIX / Linux / macOS" --> UnixSocket["AF_UNIX Socket File"]
    PlatformCheck -- "Windows" --> WinTCP["Loopback TCP + Auth Token"]
    UnixSocket --> Established["Connected Socket Object"]
    WinTCP --> Established
```
*Sources: ghidra_rpc/client.py:96-106*

---

## 2.4. Sessions & Instance Registry

Managing active Ghidra projects requires tracking state across disparate CLI invocations. The session management system (`ghidra_rpc/session.py`) maintains persistence files, maps socket paths via deterministic hashing of project `.gpr` file locations, and coordinates instance discovery via `session_mod.load_all()`, registry registration, and unregistration hooks [ghidra_rpc/cli.py:101-144]. 

Orphaned daemons are swept up through dynamic scanning of `_SOCKET_SCAN_DIR` [ghidra_rpc/cli.py:46]. For more information on session file formats and registry lifecycle rules, see [Sessions & Instance Registry](#2.4).

```mermaid
graph TD
    LoadAll["session_mod.load_all() [ghidra_rpc/cli.py:101]"] --> RegistryEntries["Active Registry Entries"]
    ScanGlob["_SOCKET_SCAN_DIR.glob() [ghidra_rpc/cli.py:104]"] --> DiscoveredSockets["Raw Socket Files"]
    RegistryEntries --> MergeCandidates["Merge & Deduplicate Candidates"]
    DiscoveredSockets --> MergeCandidates
    MergeCandidates --> ProbeLive["_probe() / ping [ghidra_rpc/cli.py:88]"]
    ProbeLive --> PruneStale["session_mod.unregister() if stale [ghidra_rpc/cli.py:144]"]
```
*Sources: ghidra_rpc/cli.py:38-146*

---

# Page: CLI Command Surface

# CLI Command Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [ghidra_rpc/cli.py](ghidra_rpc/cli.py)
- [ghidra_rpc/server/tools/search.py](ghidra_rpc/server/tools/search.py)

</details>



## Purpose and Scope
This page details the implementation of the command-line interface for `ghidra-rpc` defined in `ghidra_rpc/cli.py` [ghidra_rpc/cli.py:1-2199](). It covers the Click application structure, parameter conversion primitives (`HexInt`), output formatting helpers (`_json_output`, `_json_error`), project resolution logic (`_resolve_project`), instance discovery routines (`_discover_instances`), and the complete catalog of commands grouped by functional category.

---

## 1. Core CLI Infrastructure & Helpers

The CLI layer acts as the primary translation boundary between the user's terminal commands and the JSON-RPC daemon transport layer. It relies heavily on the `click` library to construct a nested command tree.

### Parameter Types and Conversion
To seamlessly support both standard decimal integers and hexadecimal offsets commonly used in reverse engineering (e.g., memory addresses and limits), the CLI defines the `HexInt` parameter type [ghidra_rpc/cli.py:18-35]().

```python
class HexInt(click.ParamType):
    name = "integer"
    def convert(self, value, param, ctx): ...
```

`HexInt.convert` inspects the input value. If it is already an integer, it returns it directly. Otherwise, it uses `int(value, 0)` [ghidra_rpc/cli.py:27](), which automatically correctly parses standard Python prefixes (`0x`, `0o`, `0b`) as well as plain base-10 strings, failing gracefully via `self.fail()` [ghidra_rpc/cli.py:29-34]() if parsing fails.

### Output and Error Serialization
All command outputs must adhere to a strict machine-readable contract. Standard output is reserved strictly for JSON payloads, while user-facing diagnostics or error prompts are directed to stderr.
- `_json_output(data: dict)`: Serializes dictionaries using `json.dumps(data, indent=2)` and prints to stdout with a zero exit status [ghidra_rpc/cli.py:63-65]().
- `_json_error(error: str, message: str)`: Emits a standardized error envelope `{"ok": False, "error": error, "message": message}` to stdout and terminates execution with exit code `1` [ghidra_rpc/cli.py:68-71]().
- `_resolve_project(project: str | None)`: Resolves the target Ghidra project file (`.gpr`). It checks the explicit `--project` argument, falls back to the `GHIDRA_RPC_PROJECT` environment variable, or aborts via `sys.exit(1)` if neither is provided [ghidra_rpc/cli.py:49-60]().

Sources: `ghidra_rpc/cli.py:1-189`

---

## 2. CLI Execution Flow & Dispatch

The following diagram illustrates how user-invoked CLI commands flow through Click parsing, argument resolution, and IPC request transmission, bridging the natural language command space to internal code entities.

```mermaid
graph TD
    User["User Bash Command"] -->|Invokes| ClickGroup["cli() (ghidra_rpc/cli.py:151)"]
    ClickGroup -->|Parses Options| SubCommand["Sub-command function (e.g., start, load, functions)"]
    SubCommand -->|Validates Path| ResolveProject["_resolve_project() (ghidra_rpc/cli.py:49)"]
    ResolveProject -->|Returns Path| ClientReq["send_request() / Daemon Client"]
    ClientReq -->|JSON-RPC over IPC| Daemon["ghidra-rpcd Server"]
    Daemon -->|Returns JSON Envelope| JsonPrinter["_json_output() (ghidra_rpc/cli.py:63)"]
    JsonPrinter -->|Stdout JSON| User
```
Sources: `ghidra_rpc/cli.py:49-153`, `SKILL.md:13-58`

---

## 3. Instance Discovery Architecture

When managing multiple background daemons or checking system status, `ghidra_rpc/cli.py` uses `_discover_instances()` to query active endpoints [ghidra_rpc/cli.py:74-146](). 

```mermaid
graph TD
    Discover["_discover_instances() (ghidra_rpc/cli.py:74)"] -->|Reads Registry| RegLoad["session_mod.load_all()"]
    Discover -->|Scans Sockets| SocketGlob["_SOCKET_SCAN_DIR.glob('ghidra-rpc-*.sock')"]
    RegLoad --> Candidates["Merged Candidates Dict"]
    SocketGlob --> Candidates
    Candidates -->|Probes Socket| ProbeFn["_probe(socket_path) (ghidra_rpc/cli.py:88)"]
    ProbeFn -->|Active?| AliveCheck{Alive?}
    AliveCheck -->|Yes| LiveEntry["Record Live Daemon Metadata"]
    AliveCheck -->|No| DeadCheck{Socket Exists?}
    DeadCheck -->|No & In Registry| Prune["session_mod.unregister() (ghidra_rpc/cli.py:144)"]
    DeadCheck -->|Include Dead?| DeadEntry["Record Dead/Session-only Metadata"]
```
Sources: `ghidra_rpc/cli.py:74-146`

---

## 4. Complete Command Catalog by Category

The `ghidra-rpc` command surface is organized into several functional categories exposed under the main `click.group()` named `cli()` [ghidra_rpc/cli.py:149-153](). Every command emits valid JSON and exits with `0` on success or `1` on failure [SKILL.md:55-58]().

### Project Management Commands
These commands manage the lifecycle of the daemon process and session bindings.

| Command | Description | Code / Reference |
| :--- | :--- | :--- |
| `ghidra-rpc start` | Starts the daemon in blocking or background (`--detach`) mode, accepting `--headless`, `--timeout`, and `--ghidra-install-dir`. | `ghidra_rpc/cli.py:156-176` [ghidra_rpc/cli.py:156-176]() |
| `ghidra-rpc stop` | Stops the running daemon associated with the project file. | `SKILL.md:65` [SKILL.md:65]() |
| `ghidra-rpc status` | Queries liveness, active socket path, execution mode (`gui` vs `headless`), and loaded binaries. | `SKILL.md:66` [SKILL.md:66]() |
| `ghidra-rpc restart` | Restarts the daemon background process using saved session parameters. | `SKILL.md:71` [SKILL.md:71]() |
| `ghidra-rpc list-binaries` | Lists binaries currently loaded in the active daemon instance. | `SKILL.md:72` [SKILL.md:72]() |
| `ghidra-rpc list-project-programs` | Lists all programs stored within the Ghidra project repository. | `SKILL.md:73` [SKILL.md:73]() |
| `ghidra-rpc save` | Forces program state to be written to disk. | `SKILL.md:74` [SKILL.md:74]() |

Sources: `SKILL.md:55-75`, `ghidra_rpc/cli.py:156-189`

### Loading & Analysis Commands
Commands for importing binaries into the project workspace and inspecting basic attributes.

| Command | Description | Code / Reference |
| :--- | :--- | :--- |
| `ghidra-rpc load` | Imports a binary file into the project, triggering auto-analysis unless `--no-analyze` is set. Accepts `--analysis-timeout`. | `SKILL.md:80` [SKILL.md:80]() |
| `ghidra-rpc metadata` | Retrieves binary architecture attributes (architecture, bits, endianness, format). | `SKILL.md:81` [SKILL.md:81]() |

Sources: `SKILL.md:76-88`

### Listing Commands
Paginated or filtered extraction of symbols, imports, exports, and tables.

| Command | Description | Code / Reference |
| :--- | :--- | :--- |
| `ghidra-rpc functions` | Lists program functions with optional offset, limit, address bounding (`--address-min`/`--address-max`), and body range flags (`--with-body`). | `SKILL.md:93` [SKILL.md:93]() |
| `ghidra-rpc imports` | Retrieves the binary's import symbol table. | `SKILL.md:94` [SKILL.md:94]() |
| `ghidra-rpc exports` | Retrieves exported symbols from the binary. | `SKILL.md:95` [SKILL.md:95]() |
| `ghidra-rpc relocations` | Lists relocation table entries, matching specific addresses or limits. | `SKILL.md:96` [SKILL.md:96]() |
| `ghidra-rpc list-calling-conventions` | Enumerates valid calling convention identifiers supported by the underlying processor specification. | `SKILL.md:97` [SKILL.md:97]() |

Sources: `SKILL.md:89-98`

### Decompilation & Analysis Commands
Exposes the Ghidra decompiler engine, intermediate representations (P-code), control flow graph blocks, and bulk regex searches across decompiled bodies.

| Command | Description | Code / Reference |
| :--- | :--- | :--- |
| `ghidra-rpc decompile` | Decompiles a specified function into pseudo-C text output. | `SKILL.md:103` [SKILL.md:103]() |
| `ghidra-rpc basic-blocks` | Retrieves control flow basic block descriptors, instructions, successors, and predecessors for a function. | `SKILL.md:104` [SKILL.md:104]() |
| `ghidra-rpc pcode` | Extracts Ghidra P-code operations (raw or high-level SSA form via `--high`). | `SKILL.md:105` [SKILL.md:105]() |
| `ghidra-rpc search-decompiled` | Performs bulk regex searches across decompiled functions server-side to avoid per-function round-trip overhead. | `SKILL.md:106` [SKILL.md:106]() |

Sources: `SKILL.md:99-107`, `ghidra_rpc/server/tools/search.py:1-185`

---

# Page: Wire Protocol & Client Requests

# Wire Protocol & Client Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ghidra_rpc/client.py](ghidra_rpc/client.py)
- [tests/test_protocol.py](tests/test_protocol.py)

</details>



## Purpose and Scope
This page details the wire protocol and client-side request infrastructure used by `ghidra-rpc`. It covers the newline-delimited JSON envelopes for requests and responses, client transport mechanics via `ghidra_rpc/client.py`, automatic daemon restart policies, and error handling for both transport and application-level failures.

Sources: [ghidra_rpc/client.py:1-180](), [tests/test_protocol.py:1-187]()

---

## 1. JSON Envelope Formats

Communication between the CLI client and the daemon runs over local transports (Unix domain sockets on POSIX, token-authenticated loopback TCP on Windows) using newline-delimited JSON (`NDJSON`). Each complete message is a single JSON object terminated by a newline character (`\n`).

### Request Envelope
A client request contains a unique operation identifier, the command name, optional arguments, and an optional authentication token (required on Windows).

```json
{
  "id": "c6183e98-208e-4a60-93bd-f98b6727284b",
  "cmd": "ping",
  "args": {},
  "auth": "optional-windows-token"
}
```

### Response Envelope
The daemon responds with a JSON object mirroring the request `id`, an `ok` boolean flag, and either a `result` payload or an `error` description.

```json
{
  "id": "c6183e98-208e-4a60-93bd-f98b6727284b",
  "ok": true,
  "result": {
    "status": "alive",
    "mode": "headless",
    "project_gpr": "/path/to/test.gpr",
    "pid": 12345
  }
}
```

If an error occurs, `ok` is `false`, and `error` contains a machine-readable category string while `message` contains human-readable details.

```json
{
  "id": "c6183e98-208e-4a60-93bd-f98b6727284b",
  "ok": false,
  "error": "UnknownCommand",
  "message": "Unknown command: nonexistent_cmd"
}
```

Sources: [ghidra_rpc/client.py:100-134](), [tests/test_protocol.py:28-46]()

---

## 2. Client Request Mechanics & Timeouts

The core client interface is implemented in `ghidra_rpc/client.py` via `send_request()`. It validates socket existence, computes dynamic operation timeouts, handles local socket connections, and parses the response envelope.

```mermaid
graph TD
    A["cli.py:_rpc_command"] --> B["client.py:send_request"]
    B --> C["transport.py:connect"]
    C --> D["Socket sendall JSON"]
    D --> E["Socket recv / buffer accum"]
    E --> F["client.py:json.loads"]
    F --> G{response ok?}
    G -- Yes --> H["Return response dict"]
    G -- No --> I["Raise DaemonError"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Request Data Flow & Transport Interaction*

### Dynamic Timeout Derivation
Certain commands like program loading (`load`) or bulk decompilation (`decompile`) require extended execution windows. `_derive_socket_timeout()` inspects request arguments for `timeout` or `analysis_timeout` keys, scaling the socket timeout dynamically [ghidra_rpc/client.py:40-61]:

$$\text{effective\_timeout} = \max(\text{timeout, analysis_timeout}) + \_SOCKET\_TIMEOUT\_BUFFER$$

If no timeout arguments are present, it falls back to a default of `120.0` seconds with a `30.0`-second buffer [ghidra_rpc/client.py:33-37].

Sources: [ghidra_rpc/client.py:40-134]()

---

## 3. Auto-Restart Logic

When interacting with a project whose daemon may have died or been shut down, CLI commands rely on `send_request_with_auto_restart()` [ghidra_rpc/client.py:137-180]. 

```mermaid
graph TD
    A["client.py:send_request_with_auto_restart"] --> B["client.py:send_request"]
    B --> C{Connection Successful?}
    C -- Yes --> D["Return result"]
    C -- No / DaemonNotRunning --> E["session.py:load"]
    E --> F{Session Found?}
    F -- No --> G["Raise DaemonNotRunning instructions"]
    F -- Yes --> H["daemon.py:start_background"]
    H --> I["client.py:send_request retry"]
    I --> J["Return result"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Auto-Restart Decision Flow*

### Execution Flow
1. **Direct Attempt**: Calls `send_request()` on the active project socket path [ghidra_rpc/client.py:157-160].
2. **Fallback Check**: If `DaemonNotRunning` is raised (socket missing or connection refused), it loads the associated session state using `session_mod.load(project_gpr)` [ghidra_rpc/client.py:163-168].
3. **Background Spawn**: If a valid session file exists, it invokes `daemon_mod.start_background(session)` to start a fresh daemon instance in the background [ghidra_rpc/client.py:170-175].
4. **Retry**: Retries the request once against the newly spawned daemon socket [ghidra_rpc/client.py:178-180].

Sources: [ghidra_rpc/client.py:137-180]()

---

## 4. Error Handling

The client architecture defines specific exception types to separate network/transport failures from application-level daemon errors [ghidra_rpc/client.py:13-25]:

| Exception Class | Base Class | Raised When |
| :--- | :--- | :--- |
| `DaemonNotRunning` | `Exception` | The socket path does not exist, connection is refused, or session recovery fails. |
| `DaemonError` | `Exception` | The daemon returns a response where `ok` is `false` (contains `.error`, `.message`, and `.full_response`). |

### Common Daemon-Side Error Codes
* `InvalidJSON`: The incoming byte stream could not be decoded as valid JSON [tests/test_protocol.py:170]().
* `UnknownCommand`: The requested `cmd` string is not registered in the server handler registry [tests/test_protocol.py:133]().
* `Unauthorized`: The request omitted or provided an invalid `auth` token (enforced on Windows TCP loopback transports) [tests/test_protocol.py:145]().
* `EmptyResponse`: The socket closed without returning any data [ghidra_rpc/client.py:122-123]().

Sources: [ghidra_rpc/client.py:13-25](), [tests/test_protocol.py:130-170]()

---

# Page: IPC Transport (Unix sockets & Windows TCP)

# IPC Transport (Unix sockets & Windows TCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals.md](docs/internals.md)
- [ghidra_rpc/session.py](ghidra_rpc/session.py)
- [ghidra_rpc/transport.py](ghidra_rpc/transport.py)

</details>



## Purpose and Scope

This page details the cross-platform Inter-Process Communication (IPC) transport layer implemented in `ghidra_rpc/transport.py`. The transport abstraction decouples the Ghidra RPC client and daemon layers from operating system differences, providing reliable local communication via POSIX `AF_UNIX` domain sockets on Linux and macOS, and token-authenticated loopback TCP sockets on Windows.

Sources: [ghidra_rpc/transport.py:1-125](), [docs/internals.md:86-92]()

---

## Platform Abstraction Strategy

The `ghidra-rpc` architecture requires a robust local IPC channel between the command-line interface / client processes and the daemon server hosting the embedded Ghidra JVM. Because standard Python builds on Windows do not reliably support `AF_UNIX` sockets, the codebase employs a dual-strategy implementation inside `ghidra_rpc/transport.py`:

1. **POSIX Environments (Linux / macOS)**: Uses native Unix domain sockets (`socket.AF_UNIX`), providing kernel-enforced access control through file system permissions on the socket path located in `/tmp`.
2. **Windows Environments**: Uses loopback TCP sockets (`socket.AF_INET`) bound exclusively to `127.0.0.1`. Because TCP ports do not have built-in file system permission controls, the server generates a cryptographically secure random token that clients must provide upon connection.

Sources: [ghidra_rpc/transport.py:1-50](), [docs/internals.md:86-92]()

Sources: [ghidra_rpc/transport.py:1-50](), [docs/internals.md:86-92]()

---

## Server-Side Transport Setup (`listen`)

The server initializes its communication channel via the `listen(endpoint_path, backlog)` function. The routine handles socket creation, binding, permission isolation, and token generation depending on the host operating system.

```mermaid
graph TD
    A["listen(endpoint_path, backlog)"] --> B{_IS_WINDOWS?}
    B -- Yes --> C["socket.socket(AF_INET, SOCK_STREAM)"]
    B -- No --> D["socket.socket(AF_UNIX, SOCK_STREAM)"]
    
    C --> E["server.setsockopt(SOL_SOCKET, SO_EXCLUSIVEADDRUSE, 1)"]
    E --> F["server.bind((_WINDOWS_HOST, 0))"]
    F --> G["server.listen(backlog)"]
    G --> H["secrets.token_urlsafe(32)"]
    H --> I["Write JSON {transport, host, port, token} to temp file"]
    I --> J["temp_path.replace(endpoint_path)"]
    J --> K["Return (server, token)"]
    
    D --> L["server.bind(str(endpoint_path))"]
    L --> M["server.listen(backlog)"]
    M --> N["Return (server, None)"]
```
*Figure 1: Server initialization data flow in `listen()`.*

### Key Implementation Details
* **Exclusive Binding on Windows**: To prevent local port hijacking on Windows where multiple processes might attempt binding via `SO_REUSEADDR`, `listen()` explicitly sets `socket.SO_EXCLUSIVEADDRUSE` before binding to `127.0.0.1` on an ephemeral port (`0`) [ghidra_rpc/transport.py:67-69]().
* **Atomic Endpoint Publication**: On Windows, connection metadata (port and token) is written to a temporary file (`<endpoint_path>.<pid>.tmp`) and atomically moved into place using `.replace(endpoint_path)` to ensure clients never read a partially written payload [ghidra_rpc/transport.py:73-83]().

Sources: [ghidra_rpc/transport.py:44-90]()

---

## Client-Side Connection (`connect`)

Clients establish communication with the running daemon using the `connect(endpoint_path, timeout)` function. This function reads the endpoint descriptor file, parses connection parameters, and returns an active socket handle alongside an optional authentication token.

```mermaid
graph TD
    A["connect(endpoint_path, timeout)"] --> B{_IS_WINDOWS?}
    B -- Yes --> C["endpoint_path.read_text() -> JSON"]
    C --> D["Validate host, port, token, transport"]
    D --> E["socket.socket(AF_INET, SOCK_STREAM)"]
    E --> F["client.settimeout(timeout)"]
    F --> G["client.connect((host, port))"]
    G --> H["Return (client, token)"]
    
    B -- No --> I["socket.socket(AF_UNIX, SOCK_STREAM)"]
    I --> J["client.settimeout(timeout)"]
    J --> K["client.connect(str(endpoint_path))"]
    K --> L["Return (client, None)"]
```
*Figure 2: Client connection data flow in `connect()`.*

### Key Implementation Details
* **Validation**: The Windows connection parser strictly validates the schema of the JSON payload read from the endpoint file, raising an `OSError` wrapping any `KeyError`, `ValueError`, or `json.JSONDecodeError` if corruption or tampering is detected [ghidra_rpc/transport.py:101-112]().
* **Timeouts**: Both socket implementations enforce connection and operation timeouts via `client.settimeout(timeout)` [ghidra_rpc/transport.py:96](), [ghidra_rpc/transport.py:115]().

Sources: [ghidra_rpc/transport.py:92-118]()

---

## Endpoint Lifecycle & Directory Management

Endpoint files and daemon sockets are isolated per user to prevent unauthorized access or collision between multiple Ghidra projects running concurrently.

* **`endpoint_directory()`**: Returns the directory path where daemon endpoint files are stored. On POSIX systems, this is `/tmp`. On Windows, because endpoint files contain plaintext authentication tokens, it resolves to `windows_state_dir()` (`%LOCALAPPDATA%\ghidra-rpc`) rather than public temp directories [ghidra_rpc/transport.py:16-41]().
* **`remove_endpoint(endpoint_path)`**: Safely unlinks stale socket files or endpoint descriptors when shutting down or initializing new listeners [ghidra_rpc/transport.py:52](), [ghidra_rpc/transport.py:120-125]().

Sources: [ghidra_rpc/transport.py:16-41](), [ghidra_rpc/transport.py:120-125]()

---

# Page: Sessions & Instance Registry

# Sessions & Instance Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/session.py](ghidra_rpc/session.py)
- [ghidra_rpc/transport.py](ghidra_rpc/transport.py)
- [tests/test_session_registry.py](tests/test_session_registry.py)

</details>



This page documents the session persistence, socket path derivation, and global instance registry mechanisms implemented in `ghidra_rpc/session.py` and `ghidra_rpc/transport.py`. These components ensure that daemon states are reliably saved, restartable, discoverable across processes, and cleaned up when projects close.

---

## 1. Session Persistence (`Session` Data Class)

The `Session` data class in `ghidra_rpc/session.py` stores the operational state of a running Ghidra RPC daemon instance. This allows the CLI client or daemon supervisor to reconstruct or re-attach to an instance after restarts [ghidra_rpc/session.py:21-35]().

```
+-------------------------------------------------------+
|                    Session Class                      |
|-------------------------------------------------------|
| - mode: str ("gui" or "headless")                     |
| - project_gpr: Path (.gpr project file path)          |
| - socket_path: Path (Unix socket or TCP pointer path) |
| - ghidra_install_dir: Path | None                     |
+-------------------------------------------------------+
```

### Key Attributes
* **`mode`**: Specifies whether the daemon runs in `"headless"` or `"gui"` mode [ghidra_rpc/session.py:25]().
* **`project_gpr`**: The absolute path to the Ghidra project file (`.gpr`) [ghidra_rpc/session.py:26]().
* **`socket_path`**: The file path where the transport endpoint (or connection file) is published [ghidra_rpc/session.py:27]().
* **`ghidra_install_dir`**: The optional, explicitly defined path to the Ghidra installation directory, persisted across restarts [ghidra_rpc/session.py:28]().

Sources: [ghidra_rpc/session.py:21-35]()

---

## 2. Socket Path Hashing & File Persistence

To avoid path length restrictions on Unix domain sockets and to prevent filename collisions, `ghidra-rpc` derives deterministic paths using SHA-256 hashing [ghidra_rpc/session.py:37-61]().

### Socket Path Derivation
`socket_path_for_project(gpr: Path)` takes the absolute path of the `.gpr` project file, computes a SHA-256 hash, and truncates it to 8 hex characters [ghidra_rpc/session.py:37-44](). It combines this hash with the endpoint directory provided by `endpoint_directory()` [ghidra_rpc/transport.py:29-41]() to yield paths like `/tmp/ghidra-rpc-<hash>.sock` on Unix or `%LOCALAPPDATA%\ghidra-rpc\ghidra-rpc-<hash>.sock` on Windows.

```
+-----------------------------------+
|     Project File (.gpr) Path      |
+-----------------------------------+
                  |
                  v
+-----------------------------------+
|      SHA-256 Hash (8 chars)       |
+-----------------------------------+
                  |
                  v
+-----------------------------------+
| endpoint_directory() /            |
| "ghidra-rpc-<digest>.sock"        |
+-----------------------------------+
```

### Session File Resolution
Session metadata files are stored alongside the project or within a centralized state directory via `session_file_path(gpr: Path)` [ghidra_rpc/session.py:47-60]():
1. **Explicit Override**: If `GHIDRA_RPC_STATE_DIR` environment variable is set, files are written to `$GHIDRA_RPC_STATE_DIR/<hash>.json` [ghidra_rpc/session.py:50-58]().
2. **Default**: Placed next to the project file as `<gpr-parent>/.ghidra-rpc-<hash>.json`, keeping ephemeral and sandboxed analyses self-contained [ghidra_rpc/session.py:59-60]().

Sources: [ghidra_rpc/session.py:37-60](), [ghidra_rpc/transport.py:29-41]()

---

## 3. Global Instance Registry

The global instance registry indexes all active daemon sessions into a single JSON file (`sessions.json`). This allows commands like `list-instances` to discover running daemons without requiring upfront knowledge of their project paths [ghidra_rpc/session.py:101-114]().

### Registry Location Priority
The registry file location is resolved by `_registry_path()` using the following precedence [ghidra_rpc/session.py:140-152]():
1. **`$GHIDRA_RPC_STATE_DIR/sessions.json`** (if environment variable is set) [ghidra_rpc/session.py:142-144]().
2. **`~/Library/Application Support/ghidra-rpc/sessions.json`** on macOS [ghidra_rpc/session.py:145-146]().
3. **`%LOCALAPPDATA%\ghidra-rpc\sessions.json`** on Windows [ghidra_rpc/session.py:147-148]().
4. **`$XDG_STATE_HOME/ghidra-rpc/sessions.json`** (if `XDG_STATE_HOME` is set on Linux) [ghidra_rpc/session.py:150-151]().
5. **`~/.local/state/ghidra-rpc/sessions.json`** (Linux default) [ghidra_rpc/session.py:151]().

### Concurrency and Thread Safety
Registry operations (`load_all`, `register`, `unregister`) are protected by an exclusive cross-platform file lock managed by `_registry_lock(path)` [ghidra_rpc/session.py:116-138](). 
* On Unix, it uses `fcntl.flock(lock_file, fcntl.LOCK_EX)` [ghidra_rpc/session.py:129]().
* On Windows, it uses `msvcrt.locking(..., msvcrt.LK_LOCK, 1)` [ghidra_rpc/session.py:127]().

All registry failures are designed to be **non-fatal**: if the registry cannot be read or written, callers degrade gracefully to endpoint-directory globbing [ghidra_rpc/session.py:111-113, 179-180]().

```
+-------------------------------------------------------+
|                Global Registry Flow                   |
|-------------------------------------------------------|
| register(session) ---> _registry_lock() ---> Upsert   |
| unregister(gpr)   ---> _registry_lock() ---> Remove   |
| load_all()        ---> _registry_lock() ---> Parse    |
+-------------------------------------------------------+
```

Sources: [ghidra_rpc/session.py:101-183](), [tests/test_session_registry.py:70-185]()

---

## 4. Instance Discovery & Lifecycle Integration

Discovery of running instances operates by combining registry data with filesystem sweeps across the endpoint directory [ghidra_rpc/session.py:183-230]().

### Key Functions
* **`load_all()`**: Reads and parses `sessions.json`, returning a list of active `Session` objects. Corrupted files or missing entries result in an empty list [ghidra_rpc/session.py:140-182]().
* **`register(session: Session)`**: Upserts session details into the registry indexed by project hash [ghidra_rpc/session.py:155-181]().
* **`unregister(gpr: Path)`**: Removes the corresponding project entry from the registry [ghidra_rpc/session.py:183-197]().
* **`_discover_instances()`**: Scans the endpoint directory (`_SOCKET_SCAN_DIR`) and cross-references active socket/transport files to report live daemon instances.

Sources: [ghidra_rpc/session.py:183-230](), [tests/test_session_registry.py:1-67]()

---

# Page: Daemon & Server Runtime

# Daemon & Server Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/daemon.py](ghidra_rpc/daemon.py)
- [ghidra_rpc/server/main.py](ghidra_rpc/server/main.py)

</details>



The daemon and server runtime components manage the lifecycle of the embedded Ghidra JVM process, expose an IPC transport endpoint, serialize client JSON-RPC requests, and dispatch them to specific tool handlers under an execution context [ghidra_rpc/daemon.py:1-32, ghidra_rpc/server/main.py:1-40](). 

This page serves as a high-level parent overview of the runtime architecture. For low-level implementation details, consult the following child pages:
- **Daemon Lifecycle**: Lifecycle flags, detachment, process startup polling, and logging (`ghidra_rpc/daemon.py`) [ghidra_rpc/daemon.py:1-208]().
- **Server Dispatch & Handler Registry**: Socket server, threading model, command registration, and `_HANDLER_LOCK` serialization (`ghidra_rpc/server/main.py`) [ghidra_rpc/server/main.py:1-183]().
- **Execution Contexts (Headless & GUI)**: `HeadlessContext`, `GuiContext`, PyGhidra initialization, and transaction management (`ghidra_rpc/server/launcher.py`) [ghidra_rpc/daemon.py:39-44]().

---

## 3.1 Daemon Lifecycle

The daemon management layer handles starting, checking, and stopping the background process hosting the Ghidra JVM [ghidra_rpc/daemon.py:1-180](). The entry point function `is_running` verifies daemon responsiveness via a ping request [ghidra_rpc/daemon.py:14-24](). Foreground sessions run via `start_blocking`, while background daemons are spawned using `start_background` with platform-specific detachment flags [ghidra_rpc/daemon.py:27-144]().

Title: Daemon Lifecycle and Process Management
```mermaid
graph TD
    A["CLI Command"] --> B["ghidra_rpc.daemon:start_background"]
    B --> C["ghidra_rpc.daemon:start_blocking"]
    C --> D["ghidra_rpc.server.launcher:create_headless_context"]
    C --> E["ghidra_rpc.server.launcher:create_gui_context"]
    C --> F["ghidra_rpc.server.main:run_server"]
    F --> G["ghidra_rpc.transport:listen"]
```
For deep technical details on process detachment, environment forwarding, and startup timeout polling, see [Daemon Lifecycle](#3.1).

Sources: `ghidra_rpc/daemon.py`

---

## 3.2 Server Dispatch & Handler Registry

The server runtime coordinates client connections through local IPC sockets, parsing newline-delimited JSON envelopes and invoking registered tool handlers [ghidra_rpc/server/main.py:1-41](). Each incoming client connection is dispatched to a dedicated daemon thread (`_handle_connection`), ensuring the server remains responsive to concurrent status checks [ghidra_rpc/server/main.py:42-179](). To prevent concurrent write conflicts within Ghidra's transaction subsystem, all tool handlers are serialized under a global threading lock (`_HANDLER_LOCK`) [ghidra_rpc/server/main.py:28-35, ghidra_rpc/server/main.py:111-112]().

Title: Server Dispatch and Handler Flow
```mermaid
graph TD
    A["Socket Connection"] --> B["ghidra_rpc.server.main:_handle_connection"]
    B --> C{"Command Type"}
    C -->|ping| D["Return Alive Status"]
    C -->|stop| E["Set shutdown_event"]
    C -->|Registered Tool| F["ghidra_rpc.server.main:_HANDLER_LOCK"]
    F --> G["ghidra_rpc.server.tools:register_all_tools"]
    G --> H["Execute Handler & Return JSON Response"]
```
For complete details on socket binding, authentication tokens, thread-per-connection handling, and tool registration, see [Server Dispatch & Handler Registry](#3.2).

Sources: `ghidra_rpc/server/main.py`

---

## 3.3 Execution Contexts (Headless & GUI)

Execution contexts provide the bridge between the Python RPC layer and Ghidra's internal APIs. Depending on whether the session runs in headless mode or interactive GUI mode, the daemon initializes either a headless project context or attaches to the Swing Event Dispatch Thread (`EDT`) [ghidra_rpc/daemon.py:39-44](). These contexts manage project loading, binary analysis, and program state access across tool modules [ghidra_rpc/daemon.py:39-44]().

Title: Execution Context Initialization
```mermaid
graph TD
    A["ghidra_rpc.daemon:start_blocking"] --> B{"Session Mode"}
    B -->|headless| C["ghidra_rpc.server.launcher:create_headless_context"]
    B -->|gui| D["ghidra_rpc.server.launcher:create_gui_context"]
    C --> E["HeadlessContext"]
    D --> F["GuiContext"]
```
For comprehensive information on `ProgramInfo`, decompiler pools, GUI thread safety, and transaction boundaries, see [Execution Contexts (Headless & GUI)](#3.3).

Sources: `ghidra_rpc/daemon.py`, `ghidra_rpc/server/main.py`

---

# Page: Daemon Lifecycle

# Daemon Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals.md](docs/internals.md)
- [ghidra_rpc/daemon.py](ghidra_rpc/daemon.py)

</details>



## Purpose and Scope

This page covers the lifecycle management of the `ghidra-rpc` daemon process, implemented in `ghidra_rpc/daemon.py` and supported by session persistence layers in `docs/internals.md`. It details process health monitoring via `is_running()`, foreground execution through `start_blocking()`, background daemonization via `start_background()`, platform-specific detachment flags (POSIX `setsid` versus Windows process groups and job objects), log file management, startup polling, and termination through `stop_daemon()`.

Sources: `ghidra_rpc/daemon.py:1-209`, `docs/internals.md:1-125`

---

## Core Lifecycle Functions & Architecture

The daemon runtime orchestrates the initialization of either a headless or GUI Ghidra environment, binds an IPC socket or loopback TCP listener, and dispatches incoming JSON-RPC requests. 

The lifecycle revolves around several key operations defined in `ghidra_rpc/daemon.py`:
- `is_running(socket_path: Path) -> bool`: Verifies daemon responsiveness by sending a `"ping"` request with a 5-second timeout [ghidra_rpc/daemon.py:14-25]().
- `start_blocking(session: Session) -> None`: Initializes session persistence, registers the instance, instantiates the execution context (`HeadlessContext` or `GuiContext`), and starts the server in the foreground [ghidra_rpc/daemon.py:27-56]().
- `start_background(session: Session, timeout: float = 60.0) -> None`: Spawns the daemon as a detached subprocess via `ghidra-rpcd`, forwarding environment variables and polling until it accepts connections [ghidra_rpc/daemon.py:57-168]().
- `stop_daemon(socket_path: Path) -> bool`: Transmits a `"stop"` RPC request to gracefully terminate the remote daemon instance [ghidra_rpc/daemon.py:171-180]().

```mermaid
graph TD
    ClientCLI["Client CLI Command"] -->|Calls| StartBack["start_background() ghidra_rpc/daemon.py"]
    StartBack -->|Spawns Subprocess| DaemonProcess["ghidra-rpcd Process ghidra_rpc/daemon.py"]
    DaemonProcess -->|Invokes| StartBlock["start_blocking() ghidra_rpc/daemon.py"]
    StartBlock -->|Loads Context| LaunchContext["create_headless_context / create_gui_context"]
    StartBlock -->|Runs Server| RunServer["run_server() ghidra_rpc/server/main.py"]
    
    subcol["Health Check"]
    CheckRun["is_running() ghidra_rpc/daemon.py"] -->|Sends ping| UnixSocket["Unix Domain Socket / TCP Loopback"]
```
*Figure 1: Natural Language to Code Entity Mapping for Daemon Startup Flow.*

Sources: `ghidra_rpc/daemon.py:14-180`, `docs/internals.md:34-60`

---

## Foreground vs. Background Startup

### Blocking Startup (`start_blocking`)
When executing `ghidra-rpc start` or running via `start_blocking()`, the daemon runs in the foreground of the current terminal session [ghidra_rpc/daemon.py:27-32](). 
1. The session is saved and registered using `session_mod.save(session)` and `session_mod.register(session)` [ghidra_rpc/daemon.py:36-37]().
2. Depending on `session.mode`, `create_headless_context(session)` or `create_gui_context(session)` is loaded [ghidra_rpc/daemon.py:39-44]().
3. `run_server(session, ctx)` takes over execution [ghidra_rpc/daemon.py:47]().
4. A `KeyboardInterrupt` or shutdown signal triggers cleanup in a `finally` block, closing the context, unregistering the session, and removing temporary registry files [ghidra_rpc/daemon.py:48-54]().

### Background Startup (`start_background`)
For detached execution, `start_background()` spawns `python -m ghidra_rpc.daemon` as an independent subprocess [ghidra_rpc/daemon.py:57-89](). 
- **Environment Propagation**: `GHIDRA_INSTALL_DIR` is explicitly extracted from the session or `os.environ` and injected into the subprocess environment dictionary (`env`) [ghidr_rpc/daemon.py:75-82](). This ensures daemon operation when launched from environments like `cron`, `nohup`, or `sshd` that strip non-standard environment variables [docs/internals.md:19-22]().
- **Argument Threading**: `--ghidra-install-dir` is passed via `argv` so the child process can reconstruct its `Session` accurately during `start_blocking()` without clobbering persistent fields with `None` [ghidra_rpc/daemon.py:90-97]().

Sources: `ghidra_rpc/daemon.py:27-144`, `docs/internals.md:19-33`

---

## Process Detachment & Platform-Specific Flags

To ensure the daemon survives the termination of its parent shell or launching client, `start_background()` applies platform-specific detachment flags in `subprocess.Popen()` [ghidra_rpc/daemon.py:98-144]().

```mermaid
graph TD
    PlatformCheck{"sys.platform"} -->|POSIX| PosixBranch["start_new_session = True (setsid)"]
    PlatformCheck -->|Windows win32| WinBranch["DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB"]
    WinBranch -->|OSError (Job Policy Check)| FallbackWin["Retry without CREATE_BREAKAWAY_FROM_JOB"]
```
*Figure 2: Platform-Specific Detachment Strategy in Code Entities.*

- **POSIX Systems**: `start_new_session=True` calls `setsid()` under the hood, creating a new session and process group [ghidra_rpc/daemon.py:121-122]().
- **Windows Systems**: Uses `subprocess.DETACHED_PROCESS` (drops the console) and `subprocess.CREATE_NEW_PROCESS_GROUP` [ghidra_rpc/daemon.py:115-119](). 
- **OpenSSH Job Object Handling**: Windows OpenSSH `sshd` wraps spawned processes inside a Windows Job Object. When the SSH session closes, the job object terminates all child processes unless `subprocess.CREATE_BREAKAWAY_FROM_JOB` is specified [docs/internals.md:42-47](). If a strict job object policy disallows breakaway (`JOB_OBJECT_LIMIT_BREAKAWAY_OK` unset), `CreateProcess` raises an `OSError`; `start_background()` catches this and retries once without the breakaway flag [ghidra_rpc/daemon.py:133-143]().

Sources: `ghidra_rpc/daemon.py:98-144`, `docs/internals.md:34-54`

---

## Startup Polling, Logging, and Early Failure Detection

Once the background process is spawned, `start_background()` enters a polling loop to verify readiness before returning [ghidra_rpc/daemon.py:145-168]().

- **Log Redirection**: Standard output and standard error are redirected to a log file located alongside the socket file, named after the session hash (`/tmp/ghidra-rpc-<hash>.log` on Unix or `%LOCALAPPDATA%\ghidra-rpc\ghidra-rpc-<hash>.log` on Windows) [docs/internals.md:55-60]().
- **Polling Loop**: Every 0.5 seconds, the parent process calls `is_running(session.socket_path)` [ghidra_rpc/daemon.py:149-163]().
- **Early Exit Handling**: If the subprocess crashes immediately due to missing dependencies, Python path issues, or configuration errors, `proc.poll()` catches the non-null exit code, extracts the last 2000 characters from the log file, and raises a descriptive `RuntimeError` rather than waiting for the full timeout [ghidra_rpc/daemon.py:152-162]().
- **Timeout**: If the timeout expires (default 60 seconds) without a successful ping response, a `TimeoutError` is raised referencing the log path [ghidra_rpc/daemon.py:165-168]().

Sources: `ghidra_rpc/daemon.py:145-168`, `docs/internals.md:34-61`

---

## Daemon Shutdown (`stop_daemon`)

Terminating a running daemon is initiated via `stop_daemon(socket_path: Path)` [ghidra_rpc/daemon.py:171-180]().
- It invokes `send_request(socket_path, "stop")` via the client transport layer [ghidra_rpc/daemon.py:176]().
- If `DaemonNotRunning` is raised, it returns `False` [ghidra_rpc/daemon.py:178-179](). Otherwise, upon receiving the `"stop"` command, the server dispatches a shutdown sequence, closes open database handles, removes temporary socket files, and exits the runtime loop.

Sources: `ghidra_rpc/daemon.py:171-180`

---

# Page: Server Dispatch & Handler Registry

# Server Dispatch & Handler Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/__init__.py](ghidra_rpc/server/__init__.py)
- [ghidra_rpc/server/main.py](ghidra_rpc/server/main.py)
- [ghidra_rpc/server/tools/__init__.py](ghidra_rpc/server/tools/__init__.py)

</details>



This page details the implementation of the `ghidra-rpc` server runtime located in `ghidra_rpc/server/main.py` and the tool registration subsystem in `ghidra_rpc/server/tools/__init__.py`. The server runs embedded inside the Ghidra JVM process, exposing a local transport endpoint that accepts newline-delimited JSON RPC requests, authenticates them, serializes handler execution to prevent transaction corruption, and dispatches them to domain-specific tool handlers.

---

## Server Initialization & Lifecycle (`run_server`)

The server initialization routine is anchored by `run_server(session, ctx)` [ghidra_rpc/server/main.py:139]. It configures error streams, imports and invokes tool registration modules, binds to the local transport endpoint, and manages the main connection-accepting event loop.

### Key Implementation Steps
1. **Logging Configuration**: Configures root logging to write structured debug messages to `sys.stderr` [ghidra_rpc/server/main.py:145-149].
2. **Tool Registration**: Invokes `register_all_tools()` to import and register all RPC tool modules into the dispatcher [ghidra_rpc/server/main.py:151-153].
3. **Transport Binding**: Calls `transport.listen(sock_path)` to establish a platform-appropriate local socket (Unix domain socket or loopback TCP with an auth token) [ghidra_rpc/server/main.py:157].
4. **Timeout Configuration**: Sets a 1.0-second socket timeout (`server_sock.settimeout(1.0)`) on the server socket so that the background event loop can periodically inspect the shutdown flag without blocking indefinitely on `accept()` [ghidra_rpc/server/main.py:158].
5. **Connection Threading**: Enters a loop checking `shutdown_event.is_set()`. Incoming client connections are accepted and handed off to individual daemon threads running `_handle_connection` [ghidra_rpc/server/main.py:165-179].
6. **Cleanup**: Ensures the socket is closed and the filesystem endpoint file is removed upon exit [ghidra_rpc/server/main.py:180-182].

```
Sources: ghidra_rpc/server/main.py:139-183
```

---

## Connection Handling & Wire Dispatch (`_handle_connection`)

Each client connection is processed concurrently in a dedicated daemon thread executing `_handle_connection(...)` [ghidra_rpc/server/main.py:42-136].

### Request Processing Flow
1. **Buffer Read**: Reads raw bytes from the connection socket `conn.recv(65536)` until a newline character `\n` is encountered, forming a complete newline-delimited JSON envelope [ghidra_rpc/server/main.py:51-56].
2. **JSON Decoding**: Decodes the line into a Python dictionary. Malformed JSON returns an `InvalidJSON` error response [ghidra_rpc/server/main.py:58-72].
3. **Authentication**: Validates the request-supplied `auth` token against the server's generated `auth_token` using constant-time comparison `secrets.compare_digest` [ghidra_rpc/server/main.py:78-81]. Unauthorized requests receive an `Unauthorized` error response [ghidra_rpc/server/main.py:83-90].
4. **Built-in Command Handling**:
   - `ping`: Returns server status, project path, mode, and process ID (`os.getpid()`) [ghidra_rpc/server/main.py:93-103].
   - `stop`: Triggers the `shutdown_event` to shut down the server loop [ghidra_rpc/server/main.py:104-108].
5. **Tool Command Dispatch**: Looks up the command in `_HANDLERS`. If found, the execution is wrapped in `_HANDLER_LOCK` and passed `(ctx, args)` [ghidra_rpc/server/main.py:109-112]. Exceptions raised during execution are caught, logged, and returned as structured error objects [ghidra_rpc/server/main.py:114-122]. If the command is unknown, an `UnknownCommand` error listing available handlers is returned [ghidra_rpc/server/main.py:123-129].
6. **Response Transmission**: Serializes the response dictionary to JSON, appends a newline character (`\n`), and transmits it back via `conn.sendall()` [ghidra_rpc/server/main.py:131].

```
Sources: ghidra_rpc/server/main.py:42-136
```

---

## Command Handler Registry & Thread Serialization

The server maintains a global command registry and a serialization lock to ensure thread safety across concurrent operations [ghidra_rpc/server/main.py:25-34].

### Data Structures & Synchronization
- `_HANDLERS`: A dictionary mapping string command identifiers to handler callables `dict[str, Any]` [ghidra_rpc/server/main.py:25-26].
- `register_handler(cmd, handler)`: Registers a command handler function into `_HANDLERS` [ghidra_rpc/server/main.py:37-40].
- `_HANDLER_LOCK`: A global `threading.Lock()` instance [ghidra_rpc/server/main.py:34].

```python
# Conceptual signature of registered handlers
def sample_handler(ctx: Any, args: dict[str, Any]) -> dict[str, Any]:
    ...
```

### Why Thread Serialization Is Necessary
Ghidra's internal transaction machinery (`startTransaction` / `endTransaction`) is not thread-safe for concurrent writes from multiple threads. Overlapping transaction boundaries on the same program instance trigger fatal JVM errors such as `"No transaction is open"` or `"Transaction not found"` [ghidra_rpc/server/main.py:28-31]. Because the Python daemon is primarily I/O-bound and waiting on external RPC clients, serializing handler execution via `_HANDLER_LOCK` eliminates these race conditions entirely while maintaining high throughput [ghidra_rpc/server/main.py:32-33].

```
Sources: ghidra_rpc/server/main.py:25-40
```

---

## Tool Submodule Registration (`tools/__init__.py`)

Tool modules populate the server's command registry when the server starts up. The module `ghidra_rpc/server/tools/__init__.py` defines `register_all_tools()`, which imports all domain-specific tool submodules [ghidra_rpc/server/tools/__init__.py:9-26].

### Registered Tool Families
When `register_all_tools()` executes, it imports each submodule [ghidra_rpc/server/tools/__init__.py:11-25], causing their module-level code to call `register_handler()` [ghidra_rpc/server/main.py:37] for each supported RPC command.

| Tool Submodule | Domain Area | File Path |
| -------------- | ----------- | --------- |
| `analysis` | Program metadata, functions, imports/exports | `ghidra_rpc/server/tools/analysis.py` |
| `decompiler` | Decompilation output and search | `ghidra_rpc/server/tools/decompiler.py` |
| `search` | Byte, string, and symbol search helpers | `ghidra_rpc/server/tools/search.py` |
| `xrefs` | Cross-reference resolution | `ghidra_rpc/server/tools/xrefs.py` |
| `navigation` | Program cursor navigation and `goto` | `ghidra_rpc/server/tools/navigation.py` |
| `modifications` | Renames, signatures, comments, edits | `ghidra_rpc/server/tools/modifications.py` |
| `memory` | Memory reads/writes and memory map | `ghidra_rpc/server/tools/memory.py` |
| `disassembly` | Disassembly listings | `ghidra_rpc/server/tools/disassembly.py` |
| `data_types` | Structs, unions, enums, equates | `ghidra_rpc/server/tools/data_types.py` |
| `bookmarks` | Bookmarks management | `ghidra_rpc/server/tools/bookmarks.py` |
| `cfg` | Control Flow Graph and P-code | `ghidra_rpc/server/tools/cfg.py` |
| `tags` | Function tags | `ghidra_rpc/server/tools/tags.py` |
| `version_tracking` | VTSessionDB, BSim, matchers | `ghidra_rpc/server/tools/version_tracking.py` |
| `processor_context` | TMode and register context | `ghidra_rpc/server/tools/processor_context.py` |
| `cpp` | C++ vtables and analysis | `ghidra_rpc/server/tools/cpp.py` |

```
Sources: ghidra_rpc/server/tools/__init__.py:1-26
```

---

## Architectural Diagrams

### Diagram 1: Request Dispatch & Execution Flow
This diagram maps natural language request handling concepts to concrete code entities in `ghidra_rpc/server/main.py`.

```mermaid
graph TD
    Client["Client Socket"] -->| "JSON request over newline" | Accept["server_sock.accept()"]
    Accept --> Thread["threading.Thread target=_handle_connection"]
    Thread --> Read["conn.recv(65536)" ]
    Read --> Parse["json.loads(line)"]
    Parse --> Auth{"secrets.compare_digest"}
    Auth -- "Invalid" --> ErrAuth["Return Unauthorized error"]
    Auth -- "Valid" --> CmdCheck{"Command Type"}
    
    CmdCheck -- "ping" --> Ping["Return alive status & pid"]
    CmdCheck -- "stop" --> Stop["shutdown_event.set()"]
    CmdCheck -- "Registered Cmd" --> Lock["with _HANDLER_LOCK:"]
    
    Lock --> Handler["_HANDLERS[cmd](ctx, args)"]
    Handler --> Resp["json.dumps(response) + '\n'"]
    Resp --> Send["conn.sendall()"]

    sub: "ghidra_rpc/server/main.py"
    classDef file fill:none,stroke:#000,stroke-width:2px;
```

```
Sources: ghidra_rpc/server/main.py:42-136
```

### Diagram 2: Tool Registry Initialization
This diagram illustrates how tool submodules register their capabilities into the global dispatcher.

```mermaid
graph TD
    RunServer["run_server()"] --> RegTools["register_all_tools()"]
    
    RegTools --> ImpAnalysis["import analysis"]
    RegTools --> ImpDecomp["import decompiler"]
    RegTools --> ImpMod["import modifications"]
    RegTools --> ImpRest["import other tool modules..."]

    ImpAnalysis --> RegH1["register_handler('analysis.*')"]
    ImpDecomp --> RegH2["register_handler('decompile.*')"]
    ImpMod --> RegH3["register_handler('modify.*')"]

    RegH1 --> Store["_HANDLERS dict"]
    RegH2 --> Store
    RegH3 --> Store

    sub: "ghidra_rpc/server/tools/__init__.py & ghidra_rpc/server/main.py"
```

```
Sources: ghidra_rpc/server/main.py:37-40, ghidra_rpc/server/tools/__init__.py:9-26
```

---

# Page: Execution Contexts (Headless & GUI)

# Execution Contexts (Headless & GUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/context.py](ghidra_rpc/server/context.py)
- [ghidra_rpc/server/tools/version_tracking.py](ghidra_rpc/server/tools/version_tracking.py)
- [tests/test_gui_context.py](tests/test_gui_context.py)

</details>



## Purpose and Scope

This page covers execution contexts within the `ghidra-rpc` daemon server runtime. Execution contexts manage the Ghidra project, load and track binaries (`ProgramInfo`), provide concurrent decompilation (`DecompilerPool`), and handle execution environments across headless and GUI modes.

For details on JVM startup and launcher architecture, see [PyGhidra & GUI Launchers](#3.3.1).
For details on transaction management, saving, and thread safety, see [Transactions, Saving & Thread Safety](#3.3.2).

---

## 1. Context Architecture

The daemon relies on context classes defined in `ghidra_rpc/server/context.py` to isolate project state and interact with Ghidra's API. 

```mermaid
graph TD
    A["Session"] --> B["HeadlessContext / GuiContext"]
    B --> C["ProgramInfo"]
    C --> D["FlatProgramAPI"]
    C --> E["DecompilerPool"]
    E --> F["DecompInterface instances"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram: Context Composition Hierarchy*

Sources: `ghidra_rpc/server/context.py`

---

## 2. Headless and GUI Execution Contexts

### HeadlessContext

`HeadlessContext` manages a headless Ghidra project via `GhidraProject`. It opens or creates project files on disk (`.gpr` files) and loads binaries into memory without spawning the Swing user interface.

- **Program Loading & Ownership**: Loads binaries into the project space, handles consumer tokens (`ghidra_rpc`), and manages active handles [ghidra_rpc/server/context.py]().
- **Analysis Execution**: Runs `analyzeAll` through `_run_analysis()` with optional wall-clock timeouts and background thread monitoring [ghidra_rpc/server/context.py:102-150]().

### GuiContext

`GuiContext` interacts with running Ghidra GUI instances via the Swing Event Dispatch Thread (EDT).
- **Project Matching**: Uses robust path normalization to handle Windows drive letter URL artifacts returned by `ProjectLocator.getLocation()` (e.g., converting `/C:/` to `C:/`) [tests/test_gui_context.py:17-41]().
- **UI Operations**: Handles `refresh_programs` and navigation requests (`goto`) inside the active CodeBrowser tool window.

---

## 3. ProgramInfo & DecompilerPool

- **`ProgramInfo`**: A dataclass holding handles to a loaded binary, including its name, raw program object (`ghidra.program.model.listing.Program`), `FlatProgramAPI` instance, metadata dictionary, and its associated `DecompilerPool` [ghidra_rpc/server/context.py:26-38]().
- **`DecompilerPool`**: A thread-safe pool of `DecompInterface` instances utilizing a `LifoQueue` to safely serve concurrent worker threads during batch decompilation tasks [ghidra_rpc/server/context.py:39-100]().

```mermaid
classDiagram
    class ProgramInfo {
        +str name
        +Any program
        +Any flat_api
        +DecompilerPool decompiler_pool
        +dict metadata
        +bool analysis_complete
        +Path file_path
    }

    class DecompilerPool {
        -_factory factory
        -_size int
        -_queue LifoQueue
        -_lock Lock
        +acquire()
        +invalidate_all()
        +dispose()
    }

    ProgramInfo --> DecompilerPool : "manages"
```
*Diagram: Core Context Data Structures*

Sources: `ghidra_rpc/server/context.py`

---

## 4. Child Pages

- [PyGhidra & GUI Launchers](#3.3.1) — launcher.py and _gui_launcher.py: starting the JVM, GuiRpcLauncher, import-order constraints.
- [Transactions, Saving & Thread Safety](#3.3.2) — ghidra_transaction usage, save_program, saveAs/reopen on fresh imports, decompiler pool locking, JVM gotchas.

Sources: `ghidra_rpc/server/context.py`, `tests/test_gui_context.py`

---

# Page: PyGhidra & GUI Launchers

# PyGhidra & GUI Launchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [ghidra_rpc/server/_gui_launcher.py](ghidra_rpc/server/_gui_launcher.py)
- [ghidra_rpc/server/context.py](ghidra_rpc/server/context.py)
- [ghidra_rpc/server/launcher.py](ghidra_rpc/server/launcher.py)
- [ghidra_rpc/server/tools/version_tracking.py](ghidra_rpc/server/tools/version_tracking.py)

</details>



## Purpose and Scope

This page documents the server-side launcher architecture in `ghidra-rpc`, specifically covering `ghidra_rpc/server/launcher.py` and `ghidra_rpc/server/_gui_launcher.py`. It details how the Java Virtual Machine (JVM) is initialized via `pyghidra`, how headless and GUI execution contexts are instantiated, platform-specific re-execution constraints (such as macOS framework Python), and project pre-creation requirements for GUI mode.

Sources:
- `ghidra_rpc/server/launcher.py:1-141`
- `ghidra_rpc/server/_gui_launcher.py:1-83`

---

## Environment Validation

Before any interaction with PyGhidra or Ghidra internals occurs, the launcher verifies the host environment configuration. The core validation function `_validate_ghidra_install()` checks the presence and validity of the `GHIDRA_INSTALL_DIR` environment variable [ghidra_rpc/server/launcher.py:15-31]().

```python
def _validate_ghidra_install() -> str:
    ghidra_dir = os.environ.get("GHIDRA_INSTALL_DIR")
    if not ghidra_dir:
        raise RuntimeError("GHIDRA_INSTALL_DIR environment variable is not set...")
    ...
```

If unset or pointing to an invalid directory, a `RuntimeError` is raised with configuration instructions.

Sources:
- `ghidra_rpc/server/launcher.py:15-31`

---

## Headless Initialization

Headless context creation relies on `create_headless_context(session)`, which validates the installation, initializes the global PyGhidra runtime, and instantiates the `HeadlessContext` container [ghidra_rpc/server/launcher.py:33-42]() [ghidra_rpc/server/context.py:175-201]().

```mermaid
graph TD
    A["create_headless_context"] --> B["_validate_ghidra_install"]
    B --> C["pyghidra.start"]
    C --> D["HeadlessContext(session)"]
    D --> E["GhidraProject.openProject / createProject"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Headless Context Initialization Flow*

Sources:
- `ghidra_rpc/server/launcher.py:33-42`
- `ghidra_rpc/server/context.py:175-201`

---

## GUI Launch Sequence & `GuiRpcLauncher`

GUI mode requires a specialized lifecycle manager because Ghidra's Swing User Interface (GUI) must run concurrently on its own event thread while interacting with daemon control structures. 

### GUI Context Creation Flow

`create_gui_context(session)` orchestrates several prerequisite steps before handing off control to `GuiRpcLauncher`:
1. Validates the Ghidra installation path [ghidra_rpc/server/launcher.py:52]().
2. Invokes macOS framework Python re-execution if applicable [ghidra_rpc/server/launcher.py:55]().
3. Ensures the target `.gpr` project exists on disk using a short-lived headless subprocess (`_ensure_project_exists`) [ghidra_rpc/server/launcher.py:69,93-113]().
4. Instantiates and starts `GuiRpcLauncher` [ghidra_rpc/server/launcher.py:71-72]().

```mermaid
graph TD
    A["create_gui_context"] --> B["_validate_ghidra_install"]
    B --> C["_ensure_macos_framework_python"]
    C --> D["_ensure_project_exists"]
    D --> E["GuiRpcLauncher(session.project_gpr)"]
    E --> F["GuiRpcLauncher.start"]
    F --> G["GuiContext(session, launcher)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: GUI Context Initialization Data Flow*

Sources:
- `ghidra_rpc/server/launcher.py:44-76`

---

## `GuiRpcLauncher` Implementation

`GuiRpcLauncher` subclasses `PyGhidraLauncher` from the `pyghidra` package [ghidra_rpc/server/_gui_launcher.py:12-15](). It handles process arguments, application model IDs on Windows, shutdown hooks, and Swing EDT dispatching.

```mermaid
graph TD
    A["GuiRpcLauncher._launch"] --> B["Runtime.getRuntime.addShutdownHook"]
    B --> C["Ghidra.main"]
    C --> D["GuiRpcLauncher.run_gui_event_loop"]
    D --> E["_is_exiting.wait"]
    
    F["GuiRpcLauncher.request_shutdown"] --> G["Swing.runLater(do_close)"]
    G --> H["front_end_tool.close"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 3: GUI Event Loop and Shutdown Lifecycle*

### Key Methods in `GuiRpcLauncher`

- `_launch(self)`: Disables auto-restoration behavior by passing the `.gpr` path directly to `ghidra.GhidraRun`. Registers a JVM shutdown hook (`_is_exiting.set`) and executes `Ghidra.main` on a worker thread with redirected standard streams [ghidra_rpc/server/_gui_launcher.py:26-52]().
- `run_gui_event_loop(self)`: Blocks the calling thread until a JVM exit or shutdown event is triggered (`self._is_exiting.wait()`), handling macOS application loops if necessary [ghidra_rpc/server/_gui_launcher.py:53-59]().
- `request_shutdown(self)`: Requests a clean close by scheduling `front_end_tool.close()` on the Swing Event Dispatch Thread (EDT) via `Swing.runLater()` [ghidra_rpc/server/_gui_launcher.py:60-74]().
- `wait_for_shutdown(self, timeout)`: Polls the exit event flag up to the specified timeout duration [ghidra_rpc/server/_gui_launcher.py:76-82]().

Sources:
- `ghidra_rpc/server/_gui_launcher.py:15-83`

---

## Platform-Specific Constraints & Import-Order Rules

### macOS Framework Python Re-Execution
On macOS, starting the JVM via PyGhidra requires the Python interpreter to run inside a framework application bundle (`Python.app`). If `sys.executable` does not point to the framework Python, `_ensure_macos_framework_python()` intercepts startup, sets the `GHIDRA_RPC_REEXEC` environment flag, and re-executes the process via `os.execve()` [ghidra_rpc/server/launcher.py:115-140]().

### Project Pre-Creation Rationale
Ghidra's `GhidraRun` runner accepts an existing project path as a command-line parameter to open it directly on startup [ghidra_rpc/server/_gui_launcher.py:27-34](). However, `GhidraRun` cannot *create* non-existent projects. Because initializing the full GUI launcher process prevents subsequent headless initialization in the same process, `_ensure_project_exists()` runs a short-lived headless subprocess (`_CREATE_PROJECT_SNIPPET`) to guarantee the `.gpr` file and directory structure exist before `GuiRpcLauncher` starts [ghidra_rpc/server/launcher.py:63-70,78-113]().

Sources:
- `ghidra_rpc/server/launcher.py:63-140`
- `ghidra_rpc/server/_gui_launcher.py:26-52`

---

# Page: Transactions, Saving & Thread Safety

# Transactions, Saving & Thread Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/internals.md](docs/internals.md)

</details>



## Purpose and Scope
This page covers the technical mechanisms governing data modifications, persistence, and concurrency within the `ghidra-rpc` server runtime. It details how Ghidra transactions are managed during write operations, how program states are saved to disk, the workflow for handling fresh binary imports using `saveAs` and reopening, how the decompiler pool ensures thread-safe analysis, and the critical JVM and PyGhidra concurrency gotchas encountered when bridging Python's async/threading model with Ghidra's Java-based architecture.

---

## 1. Ghidra Transaction Management (`ghidra_transaction`)

In Ghidra, any modification to a `Program` object (such as renaming a function, applying a data type, writing memory bytes, or setting a comment) must be performed inside an active transaction. Failing to open a transaction results in a runtime exception thrown by Ghidra's domain object layer.

The daemon's modification tools wrap these operations using transaction helper contexts (typically a `ghidra_transaction` context manager or equivalent block structure) that acquire a transaction ID from `Program.startTransaction(String description)` and guarantee that `Program.endTransaction(int transactionId, boolean commit)` is called even if exceptions occur during execution.

```mermaid
graph TD
    ClientRequest["Client Request (e.g. rename/patch)"] --> ModTool["Modifications Tool (ghidra_rpc/server/tools/modifications.py)"]
    ModTool --> TxManager["ghidra_transaction Context Manager"]
    TxManager --> StartTx["Program.startTransaction()"]
    StartTx --> ApplyChanges["Execute Ghidra API Calls (e.g. SymbolTable, Listing)"]
    ApplyChanges --> EndTx["Program.endTransaction(txId, true)"]
    EndTx --> Success["Return JSON Response"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Transaction lifecycle for program modification tools.*

**Sources:**
- `[AGENTS.md:64-103]()`
- `[docs/internals.md:1-125]()`

---

## 2. Saving Programs (`save_program`)

Once modifications are committed within transactions, changes reside in memory within Ghidra's open domain object. Persistence back to the underlying project database or `.gpr` file is handled explicitly via save commands.

The persistence logic in `analysis.py` (`[AGENTS.md:66-70]`) interacts with Ghidra's domain file and domain object interfaces to flush memory state to storage:
- **Project-backed programs**: Calling save serializes the current in-memory edits back into the open project container.
- **Background flushing**: The server ensures that changes made via remote RPC commands do not remain purely transient unless explicitly requested, preventing data loss when sessions terminate.

```mermaid
graph TD
    SaveCommand["RPC Save Request"] --> AnalysisTool["analysis.py save Handler"]
    AnalysisTool --> DomainObj["Program Domain Object (In-Memory)"]
    DomainObj --> DomainFile["DomainFile.save() / saveAs()"]
    DomainFile --> DiskStorage["Project Database / Storage"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Data persistence flow during program saves.*

**Sources:**
- `[AGENTS.md:66-70]()`
- `[docs/internals.md:1-125]()`

---

## 3. Fresh Imports, `saveAs` & Reopening

When dealing with fresh imports (such as raw binaries, ELF/PE executables, or Android APK/DEX containers as detailed in `[AGENTS.md:30]()`), the binary is initially loaded into an ephemeral workspace or headless context. 

To persist a fresh import into a managed Ghidra project:
1. The binary is imported via Ghidra's import loaders.
2. If no project file was specified at startup, the program must be saved using a `saveAs` operation into a newly created project locator or database path.
3. Depending on the execution mode (Headless vs. GUI via `GuiContext`), the project is either kept open in-memory or closed and reopened to synchronize workspace references with the project database.

**Sources:**
- `[AGENTS.md:27-30]()`
- `[docs/internals.md:1-125]()`

---

## 4. Decompiler Pool Locking (`DecompilerPool`)

Decompilation is a CPU-intensive and stateful operation in Ghidra. To support concurrent RPC requests without corrupting decompiler state or causing deadlocks in the JVM, `ghidra_rpc` utilizes a `DecompilerPool` managed within `context.py` (`[AGENTS.md:58-60]()`).

The `DecompilerPool` maintains a pool of `DecompInterface` instances. When a decompiler request arrives:
1. A worker thread requests a free `DecompInterface` instance from the pool.
2. If all instances are busy, the thread blocks or waits according to pool leasing rules.
3. Once acquired, the interface decompiles the target function, and the instance is immediately released back to the pool.

```mermaid
graph TD
    DecompileReq["Decompilation Request (_handle_decompile)"] --> PoolAcquire["DecompilerPool.acquire()"]
    PoolAcquire --> CheckPool{"Instance Available?"}
    CheckPool -- Yes --> LeaseInst["Lease DecompInterface"]
    CheckPool -- No --> WaitQueue["Wait for Released Instance"]
    WaitQueue --> LeaseInst
    LeaseInst --> RunDecomp["DecompInterface.decompileFunction()"]
    RunDecomp --> PoolRelease["DecompilerPool.release()"]
    PoolRelease --> ReturnResult["Return C Code to Client"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Decompiler pool acquisition and release lifecycle.*

**Sources:**
- `[AGENTS.md:58-60]()`
- `[docs/internals.md:1-125]()`

---

## 5. JVM & PyGhidra Thread Safety Gotchas

Running Ghidra inside a Python daemon via `pyghidra` introduces unique multi-threading and runtime challenges:

- **GUI Mode & Swing EDT**: In GUI mode, Ghidra's user interface runs on the Swing Event Dispatch Thread (EDT). Operations that interact with GUI components, navigation (`navigation.py`), or active project state (`GuiContext` in `[AGENTS.md:58]`) must coordinate with the EDT to avoid thread-safety violations in Swing.
- **Headless Background Threads**: Analysis tasks (such as `_run_analysis()` in `context.py` supporting timeouts and best-effort cancellation) run in dedicated daemon threads to prevent blocking the main RPC request dispatch loop (`[AGENTS.md:58-60]()`).
- **JVM Thread Attachment**: Python worker threads handling incoming socket connections (`server/main.py`) must be properly attached to the JVM runtime when invoking Java/Ghidra APIs. PyGhidra handles this transparently, but long-running background loops require careful handling of native thread lifecycles.
- **GIL and Java Interop**: While Java threads execute concurrently, heavy JNI boundary crossings can experience contention if multiple Python threads attempt massive batch modifications simultaneously without proper transaction scoping.

**Sources:**
- `[AGENTS.md:53-64]()`
- `[docs/internals.md:1-125]()`

---

# Page: RPC Tool Modules

# RPC Tool Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [ghidra_rpc/server/tools/__init__.py](ghidra_rpc/server/tools/__init__.py)
- [ghidra_rpc/server/tools/search.py](ghidra_rpc/server/tools/search.py)

</details>



The `ghidra_rpc/server/tools/` package contains the domain-specific handler families that expose Ghidra's programmatic APIs over the JSON-RPC wire protocol. Each tool module registers its command handlers during daemon startup via `ghidra_rpc/server/tools/__init__.py:9-26` (`register_all_tools`), mapping RPC method names directly to internal Python handler functions backed by PyGhidra and Ghidra's Flat API.

```mermaid
graph TD
    sub5[""Server Initialization""]
    sub5 -->|Calls| reg[""register_all_tools()""]
    reg -->|Imports| mod1[""ghidra_rpc/server/tools/analysis.py""]
    reg -->|Imports| mod2[""ghidra_rpc/server/tools/decompiler.py""]
    reg -->|Imports| mod3[""ghidra_rpc/server/tools/search.py""]
    reg -->|Imports| mod4[""ghidra_rpc/server/tools/xrefs.py""]
    reg -->|Imports| mod5[""ghidra_rpc/server/tools/modifications.py""]
    reg -->|Imports| mod6[""ghidra_rpc/server/tools/memory.py""]
    reg -->|Imports| mod7[""ghidra_rpc/server/tools/disassembly.py""]
    reg -->|Imports| mod8[""ghidra_rpc/server/tools/version_tracking.py""]
    mod1 -->|Registers| h1[""register_handler()""]
    mod2 -->|Registers| h2[""register_handler()""]
    mod3 -->|Registers| h3[""register_handler()""]
    mod4 -->|Registers| h4[""register_handler()""]
    mod5 -->|Registers| h5[""register_handler()""]
    mod6 -->|Registers| h6[""register_handler()""]
    mod7 -->|Registers| h7[""register_handler()""]
    mod8 -->|Registers| h8[""register_handler()""]
```
*Figure 4.1: Tool Module Registration Architecture bridging system initialization to individual handler modules.*

Sources: `ghidra_rpc/server/tools/__init__.py:9-26`

---

## 4.1 Analysis & Program Queries

The analysis module (`analysis.py`) handles foundational program inspection tasks. It implements loading binaries into active projects, querying binary metadata (architecture, bitness, executable format), listing functions with address boundaries, scanning import and export tables, listing relocation entries, and inspecting valid calling conventions for the target architecture.

For details, see [Analysis & Program Queries](#4.1).

Sources: `ghidra_rpc/server/tools/__init__.py:9-12`

---

## 4.2 Decompilation & Search

The decompiler module (`decompiler.py`) wraps Ghidra's DecompInterface to translate machine instructions into pseudo-C code, supporting advanced options such as timeout bounding, class filters, pagination, and regex scanning across multiple functions (`_handle_search_decompiled`). Complementing it, the search module (`search.py`) implements pattern-matching utilities for memory bytes (`_handle_find_bytes` in `ghidra_rpc/server/tools/search.py:87-170`), string literals, and symbol normalization (`_normalize_symbol_query` in `ghidra_rpc/server/tools/search.py:13-24`).

```mermaid
graph TD
    sub6[""Client Search Request""] -->|Payload| dispatcher[""server/main.py Dispatcher""]
    dispatcher -->|Routes to| searchMod[""ghidra_rpc/server/tools/search.py""]
    searchMod -->|Normalizes Pattern| norm[""_normalize_byte_pattern()""]
    norm -->|Executes Regex| findBytes[""FlatProgramAPI.findBytes()""]
    findBytes -->|Reads Context| getBytes[""FlatProgramAPI.getBytes()""]
    getBytes -->|Returns Matches| clientResp[""JSON Response Envelope""]
```
*Figure 4.2: Byte Search Execution Path showing how search requests route through the dispatcher to `search.py` helper routines.*

Sources: `ghidra_rpc/server/tools/search.py:87-170`, `ghidra_rpc/server/tools/__init__.py:12-13`

For details, see [Decompilation & Search](#4.2).

---

## 4.3 Disassembly, CFG & Memory

Modules in this group give direct insight into raw machine code and program memory structures. The `disassembly.py` module queries instruction listings, `cfg.py` constructs basic block graphs and extracts high/low P-code representations, `memory.py` enables reading and writing raw byte buffers and inspecting the program memory map, and `cpp.py` targets C++ object layouts by parsing virtual function tables (vtables).

For details, see [Disassembly, CFG & Memory](#4.3).

Sources: `ghidra_rpc/server/tools/__init__.py:17-19`, `ghidra_rpc/server/tools/__init__.py:21`, `ghidra_rpc/server/tools/__init__.py:25`

---

## 4.4 Cross-References & Navigation

The cross-reference subsystem (`xrefs.py`) tracks data and code references (`xrefs_to`, `xrefs_from`), including multi-binary cross-program resolution via the `--all-binaries` flag. The navigation module (`navigation.py`) manages program counter location and cursor redirection (`goto`).

For details, see [Cross-References & Navigation](#4.4).

Sources: `ghidra_rpc/server/tools/__init__.py:14-15`

---

## 4.5 Program Modifications & Data Types

The modifications module (`modifications.py`) provides write operations for reversing workflows: symbol renaming, function signature updates, label assignment, comment modification, variable retyping, and batch editing. The data types module (`data_types.py`) manages complex composite types including structures, unions, enumerations, and equates.

For details, see [Program Modifications & Data Types](#4.5).

Sources: `ghidra_rpc/server/tools/__init__.py:16`, `ghidra_rpc/server/tools/__init__.py:19`

---

## 4.6 Annotations: Bookmarks, Tags, Processor Context

This family deals with analyst metadata and processor-specific states. `bookmarks.py` handles setting, listing, and removing analyst bookmarks; `tags.py` organizes functions via custom tags; and `processor_context.py` manages execution state context flags like ARM/Thumb (`TMode`) switches and register-context modifications.

For details, see [Annotations: Bookmarks, Tags, Processor Context](#4.6).

Sources: `ghidra_rpc/server/tools/__init__.py:20`, `ghidra_rpc/server/tools/__init__.py:22`, `ghidra_rpc/server/tools/__init__.py:24`

---

## 4.7 Version Tracking & Diffing

The version tracking module (`version_tracking.py`) exposes Ghidra's Version Tracking and BSim capabilities. It uses `VTSessionDB` to manage matching sessions, apply built-in correlators, match individual functions, decompile binary pairs, and compute granular function diffs.

For details, see [Version Tracking & Diffing](#4.7).

Sources: `ghidra_rpc/server/tools/__init__.py:23`

---

# Page: Analysis & Program Queries

# Analysis & Program Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/tools/analysis.py](ghidra_rpc/server/tools/analysis.py)

</details>



## Overview & Scope

The `analysis.py` module (`[ghidra_rpc/server/tools/analysis.py:1-184]()`) implements the core server-side RPC handlers responsible for binary ingestion, runtime binary tracking, project-level repository listings, function enumeration with pagination and range filters, and symbol/import resolution. These handlers expose the fundamental inspection surfaces required by clients to query binary metadata and discover code structures within a Ghidra project.

Sources: `[ghidra_rpc/server/tools/analysis.py:1-184]()`

---

## Binary Loading & Runtime Management

Binaries are introduced into the daemon execution context via `_handle_load` (`[ghidra_rpc/server/tools/analysis.py:9-30]`). This function accepts a filesystem path, an optional analysis toggle, and an analysis timeout, delegating execution to the daemon context's internal loader.

```mermaid
graph TD
    Client["Client Request"] -->|"_handle_load(path, analyze)"| LoadFn["_handle_load(ctx, args)"]
    LoadFn -->|"ctx.load_binary()"| Context["ServerContext"]
    Context -->|"ctx.get_program(key)"| ProgramInfo["ProgramInfo Object"]
    LoadFn -->|"Extract short_name"| Result["Return dict: binary, short_name, analysis_complete"]
```
*Figure 1: Binary load execution data flow.*

Sources: `[ghidra_rpc/server/tools/analysis.py:9-43]()`

### Key Handlers for Binary Management

| Handler Name | Function Reference | Description |
| :--- | :--- | :--- |
| `load` | `_handle_load` `[ghidra_rpc/server/tools/analysis.py:9-30]()` | Loads a binary into the project, runs optional analysis, and returns the program key, short name, and completion status. |
| `list_binaries` | `_handle_list_binaries` `[ghidra_rpc/server/tools/analysis.py:33-43]()` | Queries currently opened or attached binaries in the daemon thread-safely via `ctx._programs_lock`. |

Sources: `[ghidra_rpc/server/tools/analysis.py:9-43]()`

---

## Project Program Listings & GUI Context Synchronization

The `_handle_list_project_programs` function (`[ghidra_rpc/server/tools/analysis.py:46-111]()`) enumerates all programs stored within the Ghidra project repository on disk, independent of whether they are currently loaded into memory or open in the GUI.

In GUI mode (`GuiContext`), the handler queries `AppInfo.getActiveProject()` (`[ghidra_rpc/server/tools/analysis.py:64-66]()`) to ensure listings reflect the user's active GUI state. It validates the active project against the daemon's expected project using `GuiContext._project_matches` (`[ghidra_rpc/server/tools/analysis.py:68]`), issuing warnings if there is a mismatch.

```mermaid
graph TD
    Query["_handle_list_project_programs"] -->|"Check GUI Mode"| HasSwing{hasattr(ctx, "run_on_swing")}
    HasSwing -->|Yes| CheckActive["AppInfo.getActiveProject()"]
    CheckActive --> MatchTest["GuiContext._project_matches(active, ctx.session)"]
    MatchTest -->|Mismatch| Warn["Attach warning message"]
    MatchTest -->|Match / Headless| Walk["project.getProjectData().getRootFolder()"]
    HasSwing -->|No| Walk
    Walk --> Recurse["_walk(folder, prefix)"]
    Recurse --> CheckLoaded["Check ctx.programs thread-lock"]
    CheckLoaded --> Output["Return list of programs & content types"]
```
*Figure 2: Project enumeration and GUI synchronization workflow.*

Sources: `[ghidra_rpc/server/tools/analysis.py:46-111]()`

---

## Symbol & Function Querying

Functions and imports are inspected using range-based iterators and symbol table lookups.

### Function Listing (`_handle_list_functions`)
`_handle_list_functions` (`[ghidra_rpc/server/tools/analysis.py:114-166]()`) iterates through functions using `_iter_functions_in_range` (`[ghidra_rpc/server/tools/analysis.py:122]`), supporting address bounds (`address_min`, `address_max`), offset-based pagination (`offset`, `limit`), external/thunk filtering (`include_externals`), and body metrics (`with_body`).

### Import Listing (`_handle_list_imports`)
`_handle_list_imports` (`[ghidra_rpc/server/tools/analysis.py:169-183]()`) extracts external symbols from the program's symbol table via `pi.program.getSymbolTable().getExternalSymbols()` (`[ghidra_rpc/server/tools/analysis.py:173-176]()`) and maps each import to its name, address, and parent namespace library.

```mermaid
graph TD
    FuncQuery["_handle_list_functions"] --> Iter["_iter_functions_in_range()"]
    Iter --> Filter{"include_externals or isThunk?"}
    Filter -->|Skip| Iter
    Filter -->|Keep| Format["Format entry: name, address, signature"]
    Format --> BodyCheck{with_body?}
    BodyCheck -->|True| AddBody["Append body_min, body_max, body_size"]
    BodyCheck -->|False| Slice["Apply offset and limit slice"]
    AddBody --> Slice
    Slice --> Return["Return paginated function list"]

    ImportQuery["_handle_list_imports"] --> St["pi.program.getSymbolTable()"]
    St --> Ext["getExternalSymbols()"]
    Ext --> Map["Map name, address, library"]
    Map --> ReturnImports["Return imports list"]
```
*Figure 3: Function and import query data flow.*

Sources: `[ghidra_rpc/server/tools/analysis.py:114-183]()`

---

# Page: Decompilation & Search

# Decompilation & Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [ghidra_rpc/server/tools/decompiler.py](ghidra_rpc/server/tools/decompiler.py)
- [ghidra_rpc/server/tools/search.py](ghidra_rpc/server/tools/search.py)
- [tests/test_search_decompiled.py](tests/test_search_decompiled.py)

</details>



## Purpose & Scope
This page documents the implementation of function decompilation and binary search capabilities in `ghidra-rpc`. It covers server-side tool handlers in `ghidra_rpc/server/tools/decompiler.py` and `ghidra_rpc/server/tools/search.py`, detailing how functions are resolved, how pseudo-C code is generated via pooled decompilers, how regex searches across decompiled source operate efficiently, and how low-level byte and string searches interact with Ghidra's `FlatProgramAPI`.

Sources: [ghidra_rpc/server/tools/decompiler.py:1-161](), [ghidra_rpc/server/tools/search.py:1-185]()

---

## 1. Function Resolution & Decompilation

Before a function can be decompiled or analyzed, the RPC server must resolve a user-supplied name or address string to a Ghidra `Function` object via `_find_function`.

### Function Resolution Logic (`_find_function`)
The helper `_find_function` handles two distinct input formats:
1. **Addresses**: If `_looks_like_address` matches a `0x`-prefixed hex string, the server parses the address using `_parse_address` and looks up the function via `fm.getFunctionAt()` or `fm.getFunctionContaining()` [ghidra_rpc/server/tools/decompiler.py:22-27]().
2. **Names**: If the input is a name query, it performs exact matching first. If no exact match is found, it attempts a case-insensitive substring search. To prevent noise on large binaries, bare hex queries never partial-match auto-generated default symbols (e.g., `FUN_00101139`) [ghidra_rpc/server/tools/decompiler.py:31-62]().

### Decompilation Flow (`_handle_decompile`)
Once the function is resolved, `_handle_decompile` acquires a decompiler instance from the program's pooled decompiler resource manager, executes `decompileFunction()`, and parses the resulting pseudo-C structure [ghidra_rpc/server/tools/decompiler.py:65-100]().

```mermaid
graph TD
    Client["Client Request: decompile"] --> Server["_handle_decompile"]
    Server --> FindFunc["_find_function"]
    FindFunc --> ResolveAddr{{"_looks_like_address"}}
    ResolveAddr -->|Yes| ParseAddr["_parse_address & getFunctionAt"]
    ResolveAddr -->|No| MatchName["Exact/Partial Name Match"]
    ParseAddr --> Pool["pi.decompiler_pool.acquire"]
    MatchName --> Pool
    Pool --> Decompile["decompiler.decompileFunction"]
    Decompile --> Format["Format c_code, signature, address"]
    Format --> Resp["JSON Response"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Decompilation execution flow bridging client requests to Ghidra API entities.*

Sources: [ghidra_rpc/server/tools/decompiler.py:11-100]()

---

## 2. Bulk Decompiled Code Search

To avoid the performance penalty of round-tripping a `decompile` call for every single function in a binary during pattern searches, `ghidra-rpc` provides `_handle_search_decompiled` [ghidra_rpc/server/tools/decompiler.py:102-161].

### Key Features
- **Server-Side Sweep**: Iterates through program functions, de-compiling each on the fly while respecting optional class filters (`class_filter`) and address boundaries (`address_min`, `address_max`) [ghidra_rpc/server/tools/decompiler.py:102-161]().
- **Safety Caps & Truncation**: Enforces a `max_functions` ceiling (default 5000) and a result match limit (`limit`, default 50) to prevent UI or RPC lockups on large binaries like DEX files [ghidra_rpc/server/tools/decompiler.py:117-121]().
- **Cursor Pagination**: Returns `next_unscanned_address`, allowing callers to resume interrupted or truncated scans by feeding the address back into `address_min` [ghidra_rpc/server/tools/decompiler.py:143-145]().

Sources: [ghidra_rpc/server/tools/decompiler.py:102-161](), [tests/test_search_decompiled.py:104-176]()

---

## 3. Byte Pattern Search

Low-level memory pattern matching is handled by `_handle_find_bytes` in `search.py`, which leverages Ghidra's `FlatProgramAPI.findBytes()` [ghidra_rpc/server/tools/search.py:87-170].

### Normalization and Regex Translation
User patterns may contain mixed spacing, uppercase/lowercase hex values, and wildcards (`??`, `.`, `**`, `xx`) [ghidra_rpc/server/tools/search.py:26-62](). Because `findBytes` interprets its string argument as a regular expression over raw byte ASCII values, normalization converts hex tokens into explicit `\xNN` escape sequences while preserving `.` for wildcards [ghidra_rpc/server/tools/search.py:68-84]().

```mermaid
graph TD
    ClientReq["Client: find-bytes pattern='55 8b ??'"] --> Normalize["_normalize_byte_pattern"]
    Normalize --> Validate["Validate hex range & wildcards"]
    Validate --> ToRegex["_pattern_to_ghidra_regex"]
    ToRegex --> Escape["Generate '\\x55\\x8b.'"]
    Escape --> FindBytes["pi.flat_api.findBytes"]
    FindBytes --> Context["Read surrounding bytes (_FIND_BYTES_CONTEXT)"]
    Context --> Result["JSON matches with context_hex"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Byte search pipeline from raw query strings to raw memory matches via Ghidra API.*

Sources: [ghidra_rpc/server/tools/search.py:26-170]()

---

## 4. String and Symbol Search

String and symbol discovery helpers standardize query formatting to bridge the gap between human input and Ghidra's internal naming conventions [ghidra_rpc/server/tools/search.py:13-24].

- **Symbol Normalization (`_normalize_symbol_query`)**: Ghidra's `SymbolUtilities.replaceInvalidChars` replaces literal ASCII spaces with underscores when auto-generating labels from string contents (common in DEX files). `_normalize_symbol_query` collapses spaces and underscores into a canonical form so queries copied directly from string outputs match target symbols [ghidra_rpc/server/tools/search.py:13-24]().
- **String Searching (`_handle_search_strings`)**: Iterates over defined string iterators within the program memory space to return address, length, type, and string content matching a substring query [ghidra_rpc/server/tools/search.py:172-185]().

Sources: [ghidra_rpc/server/tools/search.py:1-185]()

---

# Page: Disassembly, CFG & Memory

# Disassembly, CFG & Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/tools/bookmarks.py](ghidra_rpc/server/tools/bookmarks.py)
- [ghidra_rpc/server/tools/cfg.py](ghidra_rpc/server/tools/cfg.py)
- [ghidra_rpc/server/tools/cpp.py](ghidra_rpc/server/tools/cpp.py)
- [ghidra_rpc/server/tools/data_types.py](ghidra_rpc/server/tools/data_types.py)
- [ghidra_rpc/server/tools/disassembly.py](ghidra_rpc/server/tools/disassembly.py)
- [ghidra_rpc/server/tools/memory.py](ghidra_rpc/server/tools/memory.py)

</details>



This page documents the RPC tool modules responsible for low-level program analysis: instruction disassembly (`disassembly.py`), control-flow graphs and intermediate representation P-code (`cfg.py`), raw memory inspection and pointer reading (`memory.py`), and C++ virtual function table recovery (`cpp.py`).

---

## 1. Disassembly (`disassembly.py`)

The disassembly module provides mechanisms to generate raw instruction listings, parse operands with equate resolution, and handle edge cases when an address points to mid-instructions or data sections.

The entry point function `_handle_disassemble` is defined in `ghidra_rpc/server/tools/disassembly.py` [ghidra_rpc/server/tools/disassembly.py:16-148](). It accepts parameters such as `binary`, `address`, `count` (constrained between 1 and 1,000 via `_MAX_COUNT`), and `with_instructions`.

```mermaid
graph TD
    A["ClientRequest"] --> B["_handle_disassemble"]
    B --> C["pi.program.getListing()"]
    C --> D{"listing.getInstructionAt(addr)"}
    D -- "Found" --> E["Iterate instructions up to count"]
    D -- "None" --> F["listing.getInstructionAfter(addr)"]
    F -- "Fallback Found" --> E
    F -- "None" --> G["Check data section via listing.getDataAt"]
    E --> H["Extract bytes, mnemonic, operands, EOL comment"]
    H --> I["Return listing and structured array"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Disassembly resolution and fallback logic flow.*

Sources: `ghidra_rpc/server/tools/disassembly.py:1-178`

---

## 2. Control-Flow Graphs & P-code (`cfg.py`)

The `cfg.py` module exposes capabilities for extracting basic blocks (CFG) and Ghidra intermediate representation (P-code) without necessarily requiring full decompilation passes.

### Basic Blocks
`_handle_basic_blocks` utilizes Ghidra's `BasicBlockModel` to partition a function into code blocks [ghidra_rpc/server/tools/cfg.py:16-123](). Each returned block contains its start/end addresses, byte size, instruction count, and forward/backward edges (`successors` and `predecessors`).

### P-code Inspection
`_handle_pcode` supports two modes [ghidra_rpc/server/tools/cfg.py:124-170]():
1. **Raw P-code** (`high=False`): Extracts listing-level P-code operations directly from each instruction using `_get_raw_pcode`. This bypasses the decompiler for fast semantic tracing.
2. **High P-code** (`high=True`): Extracts SSA-form P-code via `_get_high_pcode`, exposing optimized data-flow variables and resolved scopes.

Sources: `ghidra_rpc/server/tools/cfg.py:1-184`

---

## 3. Memory Inspection & Pointers (`memory.py`)

Memory management and reading utilities allow clients to query arbitrary address spaces and parse pointer arrays (such as import tables, jump tables, and RTTI structures).

### Reading Raw Bytes
`_handle_read_bytes` reads raw blocks of memory up to a hard cap of 64 KB (`_MAX_READ_BYTES`) [ghidra_rpc/server/tools/memory.py:1-60](). It interfaces with Ghidra's `FlatProgramAPI.getBytes()`, handling Java signed byte conversion into unsigned Python bytes and generating compact hex strings alongside formatted hexdumps.

### Pointer Tables & Symbol Resolution
`_handle_read_pointers` reads a sequence of pointer-sized words (`pointer_size` in `1, 2, 4, 8`, defaulting to the program's pointer size) [ghidra_rpc/server/tools/memory.py:91-186](). Each pointer value is resolved via `resolve_target_name()`, which inspects function managers and symbol tables to categorize targets into functions, function interiors, or symbols [ghidra_rpc/server/tools/memory.py:66-88]().

```mermaid
graph TD
    A["_handle_read_pointers"] --> B["pi.flat_api.getBytes(addr, total)"]
    B --> C["Unpack bytes via int.from_bytes"]
    C --> D{"value != 0?"}
    D -- "Yes" --> E["resolve_target_name(program, tgt)"]
    E --> F["Classify target_kind: function / interior / symbol"]
    D -- "No" --> G["Set target_address = null"]
    F --> H["Append slot dict to pointers array"]
    G --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Pointer table iteration and target resolution process.*

Sources: `ghidra_rpc/server/tools/memory.py:1-188`

---

## 4. C++ Virtual Function Tables (`cpp.py`)

The `cpp.py` module mechanizes C++ object-oriented reverse engineering by providing `_handle_list_vtable` [ghidra_rpc/server/tools/cpp.py:28-151](). It builds upon the pointer-reading primitives in `memory.py` and symbol resolution functions in `xrefs.py` to walk virtual function tables.

### Vtable Auto-Termination Rules
When a fixed `count` is omitted, the vtable walk automatically terminates based on a strict hierarchy of boundary conditions [ghidra_rpc/server/tools/cpp.py:35-44]():
1. **Next Vtable Symbol**: Encounters a subsequent slot carrying a `vftable` or `vtable` symbol (`_has_vtable_symbol`) [ghidra_rpc/server/tools/cpp.py:19-25]().
2. **Non-Function Pointer**: The target address does not point to a valid function (`fm.getFunctionAt(tgt)` is `None`) [ghidra_rpc/server/tools/cpp.py:122-125]().
3. **Unreadable Memory**: An exception occurs when attempting to read the slot bytes [ghidra_rpc/server/tools/cpp.py:104-108]().
4. **Hard Cap**: Reaches `_VTABLE_HARD_CAP` (4,096 slots) [ghidra_rpc/server/tools/cpp.py:16]().

Sources: `ghidra_rpc/server/tools/cpp.py:1-154`

---

# Page: Cross-References & Navigation

# Cross-References & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/tools/navigation.py](ghidra_rpc/server/tools/navigation.py)
- [ghidra_rpc/server/tools/xrefs.py](ghidra_rpc/server/tools/xrefs.py)

</details>



## Purpose & Scope

This page documents the cross-reference analysis and UI navigation tooling implemented in `ghidra_rpc/server/tools/xrefs.py` [ghidra_rpc/server/tools/xrefs.py:1-176]() and `ghidra_rpc/server/tools/navigation.py` [ghidra_rpc/server/tools/navigation.py:1-27](). It details how the daemon resolves addresses across single and multiple binaries (such as multi-dex Android APKs), collects incoming and outgoing references, and drives GUI navigation when running inside an interactive Ghidra session.

---

## 1. Address and Symbol Resolution

Before computing cross-references, target specifications (which may be provided as hex address strings, function names, or symbol names) must be resolved to a concrete Ghidra `Address` object via `_resolve_address` [ghidra_rpc/server/tools/xrefs.py:10-41]().

The resolution sequence handles three distinct target forms:
1. **Raw Addresses**: If `_looks_like_address(target)` evaluates to true, `_parse_address` parses the string into an `Address` [ghidra_rpc/server/tools/xrefs.py:14-15]().
2. **Function Names**: The function manager looks up the function by name using `_find_function`, returning its entry point address [ghidra_rpc/server/tools/xrefs.py:18-20]().
3. **Symbols & PLT Thunks**: The symbol table is scanned. Non-external symbols (such as PLT stubs or IAT entries) are prioritized over entries in the synthetic `EXTERNAL` memory space so that reference lookups find real call sites rather than abstract external declarations [ghidra_rpc/server/tools/xrefs.py:24-39]().

```mermaid
graph TD
    Start["_resolve_address(pi, target)"] --> CheckAddr{_looks_like_address?}
    CheckAddr -- Yes --> Parse["_parse_address(prog, target)"]
    CheckAddr -- No --> TryFunc["_find_function(pi, target)"]
    TryFunc -->|Found| ReturnFunc["func.getEntryPoint()"]
    TryFunc -->|ValueError| ScanSym["prog.getSymbolTable().getAllSymbols()"]
    ScanSym --> FilterExternal{IsExternalSpace?}
    FilterExternal -- No --> ReturnNonExt["sym.getAddress()"]
    FilterExternal -- Yes --> SaveFallback["Store external_fallback"]
    SaveFallback --> FallbackCheck{Finished scan?}
    FallbackCheck -- Yes --> ReturnFallback["Return external_fallback"]
```
*Sources: [ghidra_rpc/server/tools/xrefs.py:10-41]()*

---

## 2. Cross-References To (`_handle_xrefs_to`)

The `_handle_xrefs_to` function finds all references targeting a given address or function [ghidra_rpc/server/tools/xrefs.py:94-153](). 

### Single-Program Collection & Thunk Unwrapping
Within a single program, `_collect_xrefs_at` retrieves references using Ghidra's `ReferenceManager` [ghidra_rpc/server/tools/xrefs.py:44-82](). When a target address lies within the `EXTERNAL` memory space, callers do not reference that synthetic address directly; instead, they route through PLT thunks or stubs. `_collect_xrefs_at` automatically inspects thunk functions and follows them to locate actual callers [ghidra_rpc/server/tools/xrefs.py:59-67]().

### Cross-Binary Resolution (`--all-binaries`)
Ghidra's `ReferenceManager` is scoped strictly to a single `Program` instance. Consequently, inter-binary calls (commonly encountered in multi-dex Android APKs where a method in `classes2.dex` calls a method defined in `classes.dex`) are invisible to single-program lookups. 

When `all_binaries=True` is requested, `_handle_xrefs_to` performs the following steps:
1. Collects xrefs within the primary target binary [ghidra_rpc/server/tools/xrefs.py:115-117]().
2. Retrieves the primary symbol's fully qualified name [ghidra_rpc/server/tools/xrefs.py:127-131]().
3. Iterates over all other loaded programs in the daemon context (`ctx.programs`) [ghidra_rpc/server/tools/xrefs.py:134-137]().
4. Searches for symbols matching the leaf name and matches their fully qualified names to ensure exact programmatic equivalence [ghidra_rpc/server/tools/xrefs.py:141-146]().
5. Merges matching cross-program references into the response array, tagging each with its respective `binary` key [ghidra_rpc/server/tools/xrefs.py:147-149]().

```mermaid
graph TD
    A["_handle_xrefs_to(ctx, args)"] --> B["pi = ctx.get_program(binary)"]
    B --> C["addr = _resolve_address(pi, target)"]
    C --> D["xrefs = _collect_xrefs_at(pi, addr, limit)"]
    D --> E{all_binaries?}
    E -- No --> F["Return xrefs & count"]
    E -- Yes --> G["Get primary symbol & qualified_name"]
    G --> H["Iterate ctx.programs (other_pi)"]
    H --> I["Match leaf_name and qualified_name in other_pi"]
    I --> J["_collect_xrefs_at(other_pi, cand.getAddress())"]
    J --> K["Tag with binary key & append"]
    K --> L["Return merged xrefs & count"]
```
*Sources: [ghidra_rpc/server/tools/xrefs.py:94-153]()*

---

## 3. Cross-References From (`_handle_xrefs_from`)

The `_handle_xrefs_from` handler discovers outgoing references originating from a specified target function or address [ghidra_rpc/server/tools/xrefs.py:165-176+](). If the target is a function, it iterates through all instructions across the function body to collect references. When `no_stack=True` is specified, stack-relative references (detected via `_is_stack_ref`) are filtered out to reduce noise from local variable spills and frame pointer operations [ghidra_rpc/server/tools/xrefs.py:156-163]().

*Sources: [ghidra_rpc/server/tools/xrefs.py:156-176+]()*

---

## 4. GUI Navigation (`_handle_goto`)

The `navigation.py` module exposes the `goto` command, allowing remote clients to drive the interactive Ghidra GUI cursor and decompiler view [ghidra_rpc/server/tools/navigation.py:1-27]().

### Execution Constraints
Because UI navigation requires an active Swing Event Dispatch Thread (EDT) and CodeBrowser window, `_handle_goto` verifies that the server execution context implements a `.goto()` method [ghidra_rpc/server/tools/navigation.py:17-22](). If the daemon was launched in headless mode, it raises a `RuntimeError`:

```python
if not hasattr(ctx, "goto"):
    raise RuntimeError(
        "The 'goto' command is only available in GUI mode. "
        "Start the daemon without --headless to use it."
    )
```
*Sources: [ghidra_rpc/server/tools/navigation.py:17-22]()*

```mermaid
graph TD
    Client["Client RPC Request: goto"] --> Handler["_handle_goto(ctx, args)"]
    Handler --> CheckHasAttr{hasattr(ctx, 'goto')}
    CheckHasAttr -- No --> RaiseErr["Raise RuntimeError (Headless Mode)"]
    CheckHasAttr -- Yes --> CallCtx["ctx.goto(binary, target, target_type)"]
    CallCtx --> EDT["Ghidra Swing EDT / CodeBrowser"]
```
*Sources: [ghidra_rpc/server/tools/navigation.py:8-25]()*

---

## Summary of Handlers

| Handler Name | Module | Description | Key Arguments |
| :--- | :--- | :--- | :--- |
| `xrefs_to` | `ghidra_rpc/server/tools/xrefs.py` | Finds references pointing to a target address/function | `binary`, `target`, `limit`, `all_binaries` |
| `xrefs_from` | `ghidra_rpc/server/tools/xrefs.py` | Finds references originating from a target address/function | `binary`, `target`, `limit`, `no_stack` |
| `goto` | `ghidra_rpc/server/tools/navigation.py` | Navigates the interactive Ghidra GUI to a target | `binary`, `target`, `target_type` |

*Sources: [ghidra_rpc/server/tools/xrefs.py:94-176](), [ghidra_rpc/server/tools/navigation.py:8-27]()*

---

# Page: Program Modifications & Data Types

# Program Modifications & Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/tools/bookmarks.py](ghidra_rpc/server/tools/bookmarks.py)
- [ghidra_rpc/server/tools/cfg.py](ghidra_rpc/server/tools/cfg.py)
- [ghidra_rpc/server/tools/data_types.py](ghidra_rpc/server/tools/data_types.py)
- [ghidra_rpc/server/tools/modifications.py](ghidra_rpc/server/tools/modifications.py)

</details>



### Purpose & Scope

This leaf page details the implementation of program write operations and composite data type authoring within `ghidra-rpc`, powered by `ghidra_rpc/server/tools/modifications.py` and `ghidra_rpc/server/tools/data_types.py`. It covers transactional concurrency control, Swing thread-safety dispatching, string-to-datatype parsing (`_resolve_data_type`), label/symbol management, and advanced structure construction (sequential vs. explicit-offset layouts and self-referential types).

---

### 1. Transactional Write Infrastructure & Thread Safety

Ghidra requires all program modifications to be performed inside an active transaction and guarantees thread safety in GUI mode by executing UI-bound database queries on the Swing Event Dispatch Thread (EDT). The modification tools abstract these guarantees using `ghidra_transaction` and `_maybe_swing`.

The `ghidra_transaction` context manager wraps program modifications, managing transaction startup, commits, rollbacks, and a crucial post-commit delay (`[ghidra_rpc/server/tools/modifications.py:17-38]()`). This 50-millisecond sleep prevents rapid back-to-back write commands from racing with Ghidra's asynchronous commit notifications, which otherwise triggers `IllegalStateException: No transaction is open` (`[ghidra_rpc/server/tools/modifications.py:20-25]()`).

The `_maybe_swing` helper checks whether the active execution context provides a Swing runner method and dispatches modifications accordingly (`[ghidra_rpc/server/tools/modifications.py:40-44]`).

```mermaid
graph TD
    ClientReq["Client Write Request"] --> MaybeSwing["_maybe_swing(ctx, fn)"]
    MaybeSwing --> IsGui{Is GUI Mode?}
    IsGui -- Yes --> SwingEDT["ctx.run_on_swing(fn)"]
    IsGui -- No --> Direct["Execute Directly"]
    SwingEDT --> Tx["ghidra_transaction(program, desc)"]
    Direct --> Tx
    Tx --> Start["program.startTransaction(description)"]
    Start --> Yield["yield block"]
    Yield --> End["program.endTransaction(tx_id, committed)"]
    End --> Sleep["_time.sleep(0.05) [Avoids Race]"]
```
*Diagram 1: Transactional Execution and Thread-Safety Flow*

Sources:
- `ghidra_rpc/server/tools/modifications.py:17-44`

---

### 2. Data Type Resolution Engine

Ghidra's built-in `DataTypeParser` requires a GUI `DataTypeQueryService`, making it unusable in headless environments. To bridge this limitation across both headless and GUI modes, `_resolve_data_type` implements a custom recursive parser over the Ghidra data-model API (`[ghidra_rpc/server/tools/modifications.py:49-150]`).

| Type Category | Syntax Example | Resolution Strategy |
| :--- | :--- | :--- |
| **Pointers** | `char *`, `int **` | Strips trailing `*`, recursively resolves base type, wraps in `PointerDataType` (`[ghidra_rpc/server/tools/modifications.py:67-71]()`). |
| **Arrays** | `char[11]`, `int[4]` | Matches regex `(.+?)\s*\[(\d+)\]`, resolves base type, constructs `ArrayDataType` (`[ghidra_rpc/server/tools/modifications.py:73-79]()`). |
| **Strings / Unicode** | `string`, `wstring` | Maps aliases to `TerminatedCStringDataType`, `StringDataType`, or `TerminatedUnicodeDataType` (`[ghidra_rpc/server/tools/modifications.py:81-98]()`). |
| **Built-ins** | `int`, `byte`, `float` | Looks up fixed-length primitive classes via `_BUILTINS` dictionary (`[ghidra_rpc/server/tools/modifications.py:100-127]()`). |
| **Named / Paths** | `/MyStruct`, `size_t` | Queries `DataTypeManager` (`dtm`) by exact path or substring search, raising `ValueError` on ambiguity (`[ghidra_rpc/server/tools/modifications.py:129-150]()`). |

```mermaid
graph TD
    InputStr["_resolve_data_type(program, type_str)"] --> CheckPtr{Ends with '*'?}
    CheckPtr -- Yes --> RecursePtr["_resolve_data_type(base) -> PointerDataType"]
    CheckPtr -- No --> CheckArr{Matches array regex?}
    CheckArr -- Yes --> RecurseArr["_resolve_data_type(base) + ArrayDataType"]
    CheckArr -- No --> CheckAlias{String / Unicode alias?}
    CheckAlias -- Yes --> BuiltinAlias["TerminatedCStringDataType / StringDataType"]
    CheckAlias -- No --> CheckPrimitive{Built-in primitive?}
    CheckPrimitive -- Yes --> PrimitiveDT["IntegerDataType / ByteDataType / etc"]
    CheckPrimitive -- No --> CheckDTM["dtm.getDataType() or dtm.findDataTypes()"]
```
*Diagram 2: Natural Language Space to Code Entity Space for Type Resolution (`_resolve_data_type`)*

Sources:
- `ghidra_rpc/server/tools/modifications.py:49-150`

---

### 3. Program Modifications Surface

The modification tools handle labels, renames, signatures, and comments. For instance, `_handle_create_label` creates or renames symbols at specific addresses (`[ghidra_rpc/server/tools/modifications.py:153-170]()`). 

When a user places a label via `_handle_create_label`:
1. It targets a parsed address (`[ghidra_rpc/server/tools/modifications.py:153-166]()`).
2. It assigns a `USER_DEFINED` symbol type.
3. If an auto-analysis symbol (e.g., `DAT_...`) exists at that address, it demotes the default symbol to secondary and elevates the new label to primary, ensuring the decompiler prioritizes the user-defined name (`[ghidra_rpc/server/tools/modifications.py:156-160]()`).

Sources:
- `ghidra_rpc/server/tools/modifications.py:153-170`

---

### 4. Data Type Authoring (`data_types.py`)

Composite data types (structs, unions, enums) are authored via `data_types.py`. The primary entry point, `_handle_create_struct`, constructs `StructureDataType` instances within the program's data type manager (`[ghidra_rpc/server/tools/data_types.py:30-161]()`).

#### Layout Modes & Idempotency
- **Sequential Layout (Default)**: Fields are packed end-to-end in list order (`[ghidra_rpc/server/tools/data_types.py:37-38]`).
- **Explicit Offsets**: If fields specify an `"offset"`, the struct is mapped at those byte offsets. Unspecified gaps are auto-padded with undefined bytes without requiring explicit padding fields (`[ghidra_rpc/server/tools/data_types.py:39-43]`).
- **Idempotency Flags**: 
  - `if_not_exists`: Returns existing structure definitions without modification (`[ghidra_rpc/server/tools/data_types.py:50-51, 98-107]()`).
  - `or_replace`: Deletes existing structures from the DTM before creating fresh definitions (`[ghidra_rpc/server/tools/data_types.py:53-54, 108-113]()`).

#### Self-Referential Struct Handling
To support recursive structures (e.g., linked list nodes containing pointers to themselves), `_handle_create_struct` implements a two-step resolution strategy inside a single transaction:
1. Registers an empty struct placeholder in the DTM (`[ghidra_rpc/server/tools/data_types.py:148-150]()`).
2. Adds fields to the DTM-managed mutable instance, allowing self-referential pointer lookups (e.g., `MyStruct *`) to resolve successfully because `MyStruct` is already present in the registry (`[ghidra_rpc/server/tools/data_types.py:122-129, 151-156]()`).

Sources:
- `ghidra_rpc/server/tools/data_types.py:23-161`

---

# Page: Annotations: Bookmarks, Tags, Processor Context

# Annotations: Bookmarks, Tags, Processor Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/tools/bookmarks.py](ghidra_rpc/server/tools/bookmarks.py)
- [ghidra_rpc/server/tools/cfg.py](ghidra_rpc/server/tools/cfg.py)
- [ghidra_rpc/server/tools/data_types.py](ghidra_rpc/server/tools/data_types.py)
- [ghidra_rpc/server/tools/processor_context.py](ghidra_rpc/server/tools/processor_context.py)
- [ghidra_rpc/server/tools/tags.py](ghidra_rpc/server/tools/tags.py)

</details>



## Purpose and Scope
This section details the RPC tool modules responsible for managing annotations within a Ghidra program via `ghidra-rpc`. These tools allow automated scripts and remote clients to query and mutate first-class Ghidra annotations, including analysis bookmarks, function-level tags, and ISA processor context register values (such as the ARM `TMode` state).

---

## 1. Bookmarks (`bookmarks.py`)

Bookmarks in Ghidra are persistent annotations tied to specific addresses, categorized by a type, a free-form category string, and a comment [ghidra_rpc/server/tools/bookmarks.py:1-5](). The server exposes three primary handlers in `ghidra_rpc/server/tools/bookmarks.py`:

* `_handle_set_bookmark`: Creates or updates a bookmark of a validated type (`Note`, `Warning`, `Error`, `Info`, `Analysis`) at a given address [ghidra_rpc/server/tools/bookmarks.py:20-90]().
* `_handle_list_bookmarks`: Enumerates and filters bookmarks by type, category substring, or address [ghidra_rpc/server/tools/bookmarks.py:93-173]().
* `_handle_remove_bookmark`: Deletes a matching bookmark at an address [ghidra_rpc/server/tools/bookmarks.py:176-190]().

### Implementation & Data Flow
When setting a bookmark, `_handle_set_bookmark` parses the target address using `_parse_address`, acquires the `BookmarkManager` via `pi.program.getBookmarkManager()`, and wraps the mutation inside a `ghidra_transaction` [ghidra_rpc/server/tools/bookmarks.py:64-79](). It also invokes `_maybe_swing` to ensure thread safety when executing under GUI mode, and finally commits changes via `ctx.save_program(pi)` [ghidra_rpc/server/tools/bookmarks.py:88-90]().

```mermaid
graph TD
    ClientReq["Client Request: set-bookmark"] --> HandleSet["_handle_set_bookmark()"]
    HandleSet --> ParseAddr["_parse_address()"]
    ParseAddr --> GetMgr["pi.program.getBookmarkManager()"]
    GetMgr --> Tx["ghidra_transaction()"]
    Tx --> SetBm["bm_mgr.setBookmark()"]
    SetBm --> Save["ctx.save_program()"]
    Save --> ClientResp["JSON Response"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [ghidra_rpc/server/tools/bookmarks.py:20-90]()*

Sources: [ghidra_rpc/server/tools/bookmarks.py:1-190]()

---

## 2. Function Tags (`tags.py`)

Function tags provide a mechanism to classify and track functions (e.g., `"crypto"`, `"vuln-sink"`, `"needs-review"`) which appear in Ghidra's Function Tags window [ghidra_rpc/server/tools/tags.py:21-26](). The implementation resides in `ghidra_rpc/server/tools/tags.py`.

### Key Handlers
* `_handle_tag_function`: Adds a tag to a target function (resolved by name or address via `_find_function`), creating the tag object through the `FunctionTagManager` if it does not already exist [ghidra_rpc/server/tools/tags.py:21-78]().
* `_handle_untag_function`: Removes a specified tag from a function if present [ghidra_rpc/server/tools/tags.py:81-131]().
* `_handle_list_tags`: Enumerate all defined function tags along with their global usage counts across all functions [ghidra_rpc/server/tools/tags.py:134-172]().
* `_handle_functions_by_tag`: Filters and returns all functions associated with a given tag [ghidra_rpc/server/tools/tags.py:175-210]().

### Architecture: Function Tagging Space
```mermaid
graph TD
    UserCmd["CLI Command: tag-function"] --> Handler["_handle_tag_function()"]
    Handler --> FindFunc["_find_function(pi, target)"]
    FindFunc --> GetMgr["fm.getFunctionTagManager()"]
    GetMgr --> Transacting["ghidra_transaction()"]
    Transacting --> CreateTag["tag_mgr.createFunctionTag()"]
    CreateTag --> AddTag["func.addTag()"]
    AddTag --> SaveProg["ctx.save_program(pi)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [ghidra_rpc/server/tools/tags.py:21-78]()*

Sources: [ghidra_rpc/server/tools/tags.py:1-210]()

---

## 3. Processor Context (`processor_context.py`)

Processor context tools (`processor_context.py`) read and write ISA register values across specific address ranges [ghidra_rpc/server/tools/processor_context.py:1-13](). A primary use-case is fixing Ghidra's instruction stream mis-classifications, such as forcing `TMode=1` on ARM Thumb code regions that auto-analysis failed to identify [ghidra_rpc/server/tools/processor_context.py:1-12]().

### Handlers
* `_handle_get_processor_context`: Inspects context register values at a given address, querying both the standard `ProgramContext.getValue()` and falling back to the combined `getDisassemblyContext()` map for registers set by auto-analysis [ghidra_rpc/server/tools/processor_context.py:21-102]().
* `_handle_set_processor_context`: Sets a context register (e.g., `TMode`) over an address range (`address` to `end`) using Java's `BigInteger` representation inside a transaction [ghidra_rpc/server/tools/processor_context.py:105-176]().

### Data Flow for ARM Thumb Resolution
```mermaid
graph TD
    Client["Client: set-processor-context"] --> Parse["_handle_set_processor_context()"]
    Parse --> ParseAddr["_parse_address(address, end)"]
    ParseAddr --> ResolveReg["language.getRegister('TMode')"]
    ResolveReg --> Tx["ghidra_transaction()"]
    Tx --> SetVal["program_context.setValue(reg, addr, end_addr, bi_val)"]
    SetVal --> Flush["Flush Context Cache"]
    Flush --> Resp["Return Verification Status"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [ghidra_rpc/server/tools/processor_context.py:105-176]()*

Sources: [ghidra_rpc/server/tools/processor_context.py:1-176]()

---

# Page: Version Tracking & Diffing

# Version Tracking & Diffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/server/context.py](ghidra_rpc/server/context.py)
- [ghidra_rpc/server/tools/version_tracking.py](ghidra_rpc/server/tools/version_tracking.py)

</details>



## Purpose and Scope
This section covers the implementation of binary version tracking, function matching, and differential analysis exposed by `ghidra_rpc/server/tools/version_tracking.py` [ghidra_rpc/server/tools/version_tracking.py:1-174](). It bridges Ghidra's native `VTSessionDB`, program correlators (including exact match, instructions, mnemonics, and BSim), bulk decompilation, and function differential inspection.

---

## 1. VT Session Management & Exclusive Lock Interop

`VTSessionDB` requires writable access to both source and destination programs, which creates an exclusive lock conflict with the daemon's running `GhidraProject` handles. To resolve this, `version_tracking.py` provides temporary handle release and restoration routines: `_open_vt_programs` and `_restore_daemon_programs` [ghidra_rpc/server/tools/version_tracking.py:18-111]().

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|       "Run Version Tracking between two binaries"     |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  _handle_version_track(ctx, args)                     |
|    -> _open_vt_programs(ctx, binary1, binary2, ...)   |
|         -> ctx.save_program(pi_src)                   |
|         -> pi_src.decompiler_pool.dispose()           |
|         -> ctx.project.close(pi_src.program)          |
|         -> VTSessionDB.createVTSession(...)           |
+-------------------------------------------------------+
```
*Sources: [ghidra_rpc/server/tools/version_tracking.py:18-164](), [ghidra_rpc/server/context.py:39-100]()*

- **`_open_vt_programs`**: Flushes state, saves modified programs via `ctx.save_program`, disposes of decompiler pools, closes existing project references, and opens fresh domain objects with a dedicated consumer token (`ghidra-rpc-vt`) [ghidra_rpc/server/tools/version_tracking.py:18-74]().
- **`_restore_daemon_programs`**: Re-opens programs under the standard daemon context and rebuilds their associated `DecompilerPool` instances [ghidra_rpc/server/tools/version_tracking.py:77-111](), [ghidra_rpc/server/context.py:39-100]().

---

## 2. Correlators and BSim Integration

Ghidra provides an extensible list of correlator factory classes (`_CORRELATOR_FACTORIES`) [ghidra_rpc/server/tools/version_tracking.py:117-126]() that evaluate structural, mnemonic, byte, and symbolic similarities between two programs.

### Correlator Pipeline
```
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  _CORRELATOR_FACTORIES                                |
|    - ExactMatchBytesProgramCorrelatorFactory          |
|    - ExactMatchInstructionsProgramCorrelatorFactory   |
|    - ExactMatchMnemonicsProgramCorrelatorFactory      |
|    - SymbolNameProgramCorrelatorFactory               |
|    - ExactDataMatchProgramCorrelatorFactory           |
|    - DuplicateFunctionMatchProgramCorrelatorFactory   |
|    - FunctionReferenceProgramCorrelatorFactory        |
|    - CombinedFunctionAndDataReferenceProgramCorrelator|
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|  VTSessionDB Execution & Apply Matches                |
|    -> vt_session.applyCorrelator(...)                 |
|    -> vt_session.getCorrelations()                    |
+-------------------------------------------------------+
```
*Sources: [ghidra_rpc/server/tools/version_tracking.py:117-174]()*

- **Factory Iteration**: `_handle_version_track` steps through each registered factory in `_CORRELATOR_FACTORIES`, instantiating and applying them sequentially to the `VTSessionDB` instance [ghidra_rpc/server/tools/version_tracking.py:129-174]().
- **Threshold Filters**: Results are filtered using arguments such as `min_similarity`, `limit`, and `changed_only` [ghidra_rpc/server/tools/version_tracking.py:147-150]().

---

## 3. Match Functions, Bulk Decompilation & Diffing

Once a version tracking session is established or specific targets are selected, `version_tracking.py` exposes operations for individual function matching, bulk decompilation (`decompile_all`), and function-level diffing (`function_diff`).

- **`match_function`**: Computes or retrieves explicit version tracking associations between a specific source function address and a destination address.
- **`decompile_all`**: Bulk-decompiles functions across a binary or matched subset using the thread-safe `DecompilerPool` [ghidra_rpc/server/context.py:39-100]() to accelerate signature and AST comparison.
- **`function_diff`**: Compares the token or p-code streams of a matched pair of functions to highlight structural changes, constant alterations, or control flow divergence.

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|       "Diff matched functions and decompile all"      |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  _handle_decompile_all(...)                           |
|    -> DecompilerPool.acquire()                        |
|  _handle_function_diff(...)                           |
|    -> VTSessionDB associations                        |
+-------------------------------------------------------+
```
*Sources: [ghidra_rpc/server/tools/version_tracking.py:1-174](), [ghidra_rpc/server/context.py:39-100]()*

---

Sources:
- [ghidra_rpc/server/tools/version_tracking.py:1-174]()
- [ghidra_rpc/server/context.py:25-100]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_integration.py](tests/test_integration.py)

</details>



## Purpose and Scope

This page provides an overview of the test strategy used in `ghidra-rpc`. The test suite balances fast, isolated unit tests using mocks with comprehensive integration tests running against a real, live Ghidra headless daemon. Continuous integration (CI) workflows automate running unit tests across multiple operating systems and Python versions, as well as validating real dependency installs and CLI entrypoints.

For technical details, see the child pages:
- [Unit Tests](#5.1) — covers `test_cli.py`, `test_client.py`, `test_protocol.py`, `test_session_registry.py`, `test_address_format.py`, `test_search_decompiled.py`, `test_gui_context.py`, and `conftest` fixtures.
- [Integration Test Suite](#5.2) — covers the module-scoped daemon fixture, RPC surface coverage, write-op cleanup, and transaction wedge regressions in `tests/test_integration.py` [tests/test_integration.py:1-41]().
- [CI Workflows & Release Notes](#5.3) — covers GitHub Actions workflows (`tests.yml`, `integration.yml`), changelog conventions, and contributor documentation (`AGENTS.md`/`CLAUDE.md`).

---

## High-Level Test Strategy

The testing architecture is split into two primary layers:
1. **Unit Tests**: Run instantly without a Ghidra installation or JVM runtime. They rely on standard mocking and check wire protocol serialization, client CLI commands, address formatting, and session registries.
2. **Integration Tests**: Execute against a background headless Ghidra daemon instance loading a real compiled test binary (`tests/fixtures/testapp`) [tests/test_integration.py:1-41]().

```mermaid
graph TD
    subgraph "Unit Test Suite (No JVM)"
        UT[pytest tests/ --ignore=tests/test_integration.py]
        UT --> TC[test_cli.py]
        UT --> TClient[test_client.py]
        UT --> TP[test_protocol.py]
        UT --> TSR[test_session_registry.py]
        UT --> TAF[test_address_format.py]
    end

    subgraph "Integration Test Suite (Live JVM)"
        IT[GHIDRA_INSTALL_DIR=/path/to/ghidra pytest tests/test_integration.py]
        IT --> Daemon[Headless Ghidra Daemon]
        Daemon --> Bin[tests/fixtures/testapp]
        Daemon --> RPC[Full RPC Surface Coverage]
    end

    Sources: [.github/workflows/tests.yml:38-60(), tests/test_integration.py:1-41()]
```

---

## Unit Tests vs. Integration Tests

| Dimension | Unit Tests | Integration Tests |
| :--- | :--- | :--- |
| **Dependencies** | Python, `click`, `pytest` | Full Ghidra 11+ suite, `pyghidra`, `jpype1` |
| **Environment** | Any OS / Python version (`ubuntu`, `macos`, `windows`, Py 3.11-3.13) | Requires `GHIDRA_INSTALL_DIR` set [tests/test_integration.py:54-70()] |
| **Execution Speed** | Seconds (`--ignore=tests/test_integration.py`) [.github/workflows/tests.yml:60()] | Several minutes (JVM startup & analysis) [tests/test_integration.py:74-76()] |
| **Scope** | CLI parsing, protocol framing, client state, mocks | Real analysis, decompilation, memory reads/writes, transactions |

Sources: [.github/workflows/tests.yml:19-61(), tests/test_integration.py:52-79()]

---

## Continuous Integration Workflows

CI is managed through GitHub Actions workflows under `.github/workflows/` [.github/workflows/tests.yml:1-91()]. 

1. **Unit Job**: Runs across `ubuntu-latest`, `macos-latest`, and `windows-latest` for Python 3.11, 3.12, and 3.13 [.github/workflows/tests.yml:19-28()]. Explicitly avoids installing `pyghidra` and `jpype1` to mechanically enforce that no tool modules import JVM libraries at the top-level scope [.github/workflows/tests.yml:36-43()].
2. **Install Job**: Uses `astral-sh/setup-uv` to verify that real package dependencies (`pyghidra`, `jpype1`) install cleanly, console scripts resolve, and instance discovery operates correctly on clean state directories [.github/workflows/tests.yml:62-91()].

For further details on CI pipelines, see [CI Workflows & Release Notes](#5.3).

Sources: [.github/workflows/tests.yml:1-91()]

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_address_format.py](tests/test_address_format.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_protocol.py](tests/test_protocol.py)

</details>



## Purpose and Scope

The unit test suite validates isolated component logic across `ghidra_rpc` without requiring a full Ghidra installation or a live JVM runtime. By employing function mocking, Click test runners, background socket server threads, and fake address spaces, these tests execute rapidly in continuous integration environments. 

This page covers the architectural design and implementation details of key unit test files: `tests/test_cli.py`, `tests/test_protocol.py`, `tests/test_client.py`, `tests/test_address_format.py`, alongside supporting fixtures and auxiliary test modules.

Sources: `tests/test_cli.py:1-182](), [tests/test_protocol.py:1-187](), [tests/test_client.py:1-180](), [tests/test_address_format.py:1-151]()`

---

## 1. CLI Error Handling and Argument Parsing

`tests/test_cli.py` validates the CLI entry point's contract that all application errors—including Click usage violations—are serialized into JSON response envelopes (`{"ok": false, ...}`) rather than printing plain-text usage strings [tests/test_cli.py:27-30]().

### Key Test Classes & Functions

*   `_run_main(monkeypatch, argv)`: Patches `sys.argv` and captures `SystemExit` status codes raised by `ghidra_rpc.cli.main()` [tests/test_cli.py:19-24]().
*   `TestUsageErrorsAsJson`: Verifies that invalid command choices or unknown flags yield exit code `2` and emit JSON output containing `"ok": false` [tests/test_cli.py:32-65]().
*   `TestSetCommentUsesCommentOption`: Confirms that `set-comment` arguments parse option-based `--comment` flags correctly rather than relying on positional text [tests/test_cli.py:67-96]().
*   `TestListBookmarksCategoryFilter`, `TestSearchDecompiledOptions`, `TestDisassembleWithInstructions`: Mock `_rpc_command` to inspect whether option flags (like `--category`, `--address-min`, `--address-max`, and `--with-instructions`) map accurately into the RPC argument dictionary sent to the server [tests/test_cli.py:98-181]().

```mermaid
graph TD
    A["CliRunner.invoke"] --> B["ghidra_rpc.cli:cli"]
    B --> C["Click Argument Parser"]
    C -->|Unknown Option / Invalid Choice| D["Click Usage Error Handler"]
    D -->|Intercepts & Serializes| E["JSON Envelope: {'ok': false, 'error': ...}"]
    C -->|Valid Arguments| F["ghidra_rpc.cli:_rpc_command"]
    F --> G["Unix Socket / TCP Transport"]

    sub: "Natural Language to Code Space"
    class A,B,C,D,E,F,G codeEntity;
```
*Diagram: CLI Error-Handling Flow linking invocation to JSON serialization.*

Sources: `tests/test_cli.py:1-182]()`

---

## 2. Wire Protocol and Daemon Server Dispatch

`tests/test_protocol.py` tests the local IPC wire protocol, request dispatching, and server-side thread management without invoking Ghidra [tests/test_protocol.py:1-50]().

### Implementation Details

*   **Mock Context**: `_make_mock_context()` builds a lightweight mock context with thread-reentrant locks (`threading.RLock`) and an empty `programs` dictionary [tests/test_protocol.py:18-23]().
*   **Server Fixture**: The `setup_server` fixture clears module-global handlers in `ghidra_rpc.server.main._HANDLERS`, registers an `echo` handler, and spawns `server_main.run_server` inside a daemon thread pointing to a temporary socket [tests/test_protocol.py:52-85]().
*   **Readiness Confirmation**: Server readiness is confirmed by executing a real `ping` round-trip within a polling deadline loop, avoiding race conditions where the socket file exists before `listen()` is invoked [tests/test_protocol.py:86-97]().
*   **Authentication Validation**: Tests platform-specific security constraints, such as Windows TCP transport rejecting requests lacking valid authentication tokens (`Unauthorized` error) [tests/test_protocol.py:135-146]().

```mermaid
graph TD
    A["TestProtocol:setup_server"] --> B["ghidra_rpc.server.main:_HANDLERS"]
    A --> C["ghidra_rpc.server.main:run_server"]
    C --> D["Background Daemon Thread"]
    E["_send_request"] -->|JSON Envelope over Socket| D
    D --> F["ghidra_rpc.server.main:register_handler"]
    D --> G["Command Dispatcher"]

    sub: "Server Runtime Space"
    class A,B,C,D,E,F,G codeEntity;
```
*Diagram: Protocol Test Server Lifecycle and Dispatch.*

Sources: `tests/test_protocol.py:1-188]()`

---

## 3. Client Send Request and Session Persistence

`tests/test_client.py` verifies client-side socket communication, socket timeout calculations, and session metadata persistence.

### Timeout Derivation Logic (`TestDeriveSocketTimeout`)

The client derives operation-specific timeouts by inspecting argument payloads:
*   `_derive_socket_timeout(args)` falls back to `_DEFAULT_SOCKET_TIMEOUT` (guaranteed to be $\ge 120$ seconds) when no timeout arguments are specified [tests/test_client.py:94-97]().
*   Explicit `timeout` or `analysis_timeout` parameters add a buffer duration (`_SOCKET_TIMEOUT_BUFFER`) [tests/test_client.py:99-105]().
*   When both parameters are supplied, it evaluates the maximum value [tests/test_client.py:107-109]().

### Session Persistence (`TestSession`)

Tests verify deterministic socket path generation via `socket_path_for_project()` and ensure `save()` and `load()` correctly serialize `Session` objects (tracking mode, `.gpr` paths, and Ghidra installation directories) alongside target projects or within custom state directories specified by `GHIDRA_RPC_STATE_DIR` [tests/test_client.py:124-180]().

Sources: `tests/test_client.py:1-181]()`

---

## 4. Address Formatting and Function Lookup

`tests/test_address_format.py` tests address string parsing, space formatting, and function symbol resolution using stubbed Ghidra classes (`_FakeSpace` and `_FakeAddress`) [tests/test_address_format.py:1-42]().

### Key Components

*   `_fmt_address`: Correctly normalizes default, overlay, and register address spaces into hex-formatted representations while leaving stack expressions (e.g., `Stack[-0x10]`) unmodified [tests/test_address_format.py:43-61]().
*   `_looks_like_address`: Validates regex heuristics matching hex offsets and space-qualified addresses [tests/test_address_format.py:63-77]().
*   `_find_function`: Tests resolution behavior inside `ghidra_rpc.server.tools.decompiler`. It ensures that `0x`-prefixed inputs resolve strictly via `AddressFactory`, bare hex strings do not partial-match default Ghidra symbols, and ambiguity errors correctly report address annotations [tests/test_address_format.py:120-151]().

Sources: `tests/test_address_format.py:1-152]()`

---

## 5. Auxiliary Fixtures and Specialized Test Suites

Other unit test modules operate alongside the core tests to ensure complete surface coverage:

*   **`test_session_registry.py`**: Validates instance registration, registry loading/unloading, and socket path scanning across multi-project environments.
*   **`test_search_decompiled.py`**: Tests pagination, truncation, and class-filtering parameters for the decompiler search tool.
*   **`test_gui_context.py`**: Mocks the Swing Event Dispatch Thread (EDT) and GUI transaction contexts to test headless-to-GUI synchronization behaviors.
*   **`conftest.py`**: Provides shared pytest fixtures such as `short_tmp_path`, which generates short socket-path strings to prevent path length limits on Unix domain sockets.

Sources: `tests/test_cli.py:1-182](), tests/test_protocol.py:1-188]()`

---

# Page: Integration Test Suite

# Integration Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/README.md](tests/fixtures/README.md)
- [tests/fixtures/dex/detectresolution-classes.dex](tests/fixtures/dex/detectresolution-classes.dex)
- [tests/fixtures/dex/wifi-seeker-classes.dex](tests/fixtures/dex/wifi-seeker-classes.dex)
- [tests/fixtures/testapp](tests/fixtures/testapp)
- [tests/fixtures/testapp.c](tests/fixtures/testapp.c)
- [tests/test_integration.py](tests/test_integration.py)

</details>



## Purpose and Scope
This page details the implementation and architecture of the integration test suite for `ghidra-rpc`, located in `[tests/test_integration.py:1-2660]()`. The integration test suite provides end-to-end verification of the RPC client-daemon protocol against a live, headless Ghidra JVM instance. 

Key architectural components covered include:
- A module-scoped daemon fixture that starts and stops the Ghidra JVM process exactly once per test run [tests/test_integration.py:82-164]().
- Full coverage of the RPC surface area (analysis, decompilation, memory, cross-references, modifications, annotations, and version tracking).
- Write-operation isolation and cleanup strategies to prevent database pollution across tests.
- Regression tests for transaction locking, database wedges, and project reopening [tests/test_integration.py:185-186]().

---

## 1. Module-Scoped Daemon Fixture Architecture

To avoid the massive overhead of initializing the Ghidra JVM, launching a headless server, and running binary auto-analysis for every individual test function, the integration test suite uses a single, module-scoped `daemon` pytest fixture [tests/test_integration.py:82-164]().

When pytest runs `tests/test_integration.py`, the `daemon` fixture executes the following lifecycle:
1. **Directory Setup**: Creates a temporary directory using `tmp_path_factory` and provisions a fresh temporary Ghidra project path (`test_project.gpr`) [tests/test_integration.py:101-102]().
2. **Socket Resolution**: Computes the Unix socket path using `socket_path_for_project` [tests/test_integration.py:103]().
3. **Daemon Initialization**: Instantiates a headless `Session` and spawns the background daemon process via `start_background` with an extended timeout (`_DAEMON_START_TIMEOUT = 300` seconds) [tests/test_integration.py:105-113]().
4. **Binary Ingestion**: Loads the reference test binary `tests/fixtures/testapp` with `analyze=True` using `send_request` [tests/test_integration.py:116-121]().
5. **Entrypoint Discovery**: Queries the function catalog via the `functions` RPC command to locate `main` or fallback entrypoints (`_start`, `entry`) [tests/test_integration.py:126-146]().
6. **Yield Context**: Yields a shared dictionary context (`sock`, `binary`, `short_name`, `gpr`, `main_addr`, `main_name`, `all_funcs`) to all test functions [tests/test_integration.py:147-157]().
7. **Teardown**: Gracefully terminates the background daemon via `stop_daemon` when the test module exits [tests/test_integration.py:160-164]().

```mermaid
graph TD
    A[pytest_invocation] --> B[daemon_fixture]
    B --> C["tmp_path_factory.mktemp('ghidra_int')"]
    C --> D["Session(mode='headless', project_gpr=gpr_path)"]
    D --> E["start_background(session, timeout=300)"]
    E --> F["send_request(sock, 'load', {'path': _TEST_BINARY, 'analyze': True})"]
    F --> G["send_request(sock, 'functions', {'binary': short_name})"]
    G --> H["Yield ctx dict to test functions"]
    H --> I[Test Execution]
    I --> J["stop_daemon(sock)"]

    style B fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.2.1: Lifecycle and data flow of the module-scoped `daemon` fixture.*

Sources: `[tests/test_integration.py:82-164]()`

---

## 2. Test Artifacts & Binaries

The integration tests rely on static, committed artifacts located in `tests/fixtures/` to ensure full reproducibility without requiring a C compiler or external SDK downloads on the test runner machine [tests/fixtures/README.md:1-4]().

### The `testapp` ELF Binary
`tests/fixtures/testapp` is a purpose-built x86-64 ELF dynamically linked executable compiled from `tests/fixtures/testapp.c` [tests/fixtures/README.md:6-10](). It exercises:
- Standard library imports (`malloc`, `free`, `printf`, `strlen`, `strcmp`) [tests/fixtures/testapp.c:11-13]()
- Custom heap structures and linked-list operations (`node_alloc`, `stack_push`, `stack_pop`) [tests/fixtures/testapp.c:17-58]()
- Arithmetic and array operations (`factorial`, `sum_array`) [tests/fixtures/testapp.c:60-74]()
- String transformation helpers (`str_dup_upper`, `count_char`) [tests/fixtures/testapp.c:76-95]()

### Android DEX Binaries
To test Android/Dalvik-specific loaders and class-hierarchy namespacing (which standard ELF binaries cannot exercise), the suite includes raw `classes.dex` fixtures extracted from open-source APKs [tests/fixtures/README.md:18-24]().

| Artifact Path | Source Project | Purpose |
| :--- | :--- | :--- |
| `tests/fixtures/dex/detectresolution-classes.dex` | `Septillion/Detect-Resolution-Android` v1.1.2 [tests/fixtures/README.md:28]() | Unminified Java/AndroidX class namespacing and method resolution |
| `tests/fixtures/dex/wifi-seeker-classes.dex` | `atomofiron/android-wifi-seeker` v2.2.1 [tests/fixtures/README.md:29]() | R8-minified Kotlin binary structure and descriptor cross-references |

Sources: `[tests/fixtures/README.md:1-41]()`, `[tests/fixtures/testapp.c:1-151]()`

---

## 3. RPC Surface Coverage & Test Helper Architecture

To streamline test writing and convert low-level JSON-RPC protocol exceptions into clear test failures, `tests/test_integration.py` defines a centralized `rpc()` helper function [tests/test_integration.py:168-182]().

```mermaid
graph TD
    A["TestFunction()"] -->|call rpc sock, cmd, args| B["rpc(sock: Path, cmd: str, args: dict)"]
    B --> C["send_request(sock, cmd, args, socket_timeout)"]
    C -->|Success Response| D["Return dict result"]
    C -->|DaemonError Raised| E["pytest.fail(f\"RPC command '{cmd}' failed...\")"]

    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.2.2: The `rpc()` wrapper pattern mapping test assertions to `send_request` [tests/test_integration.py:168-182]().*

### Write-Operation Cleanup
Because all test cases share the same `daemon` instance and loaded program state, write operations (such as renaming functions, modifying data types, adding bookmarks, or setting comments) must strictly clean up after themselves. Tests that perform database mutations execute cleanup hooks in `try...finally` blocks or restore original database property values to ensure read-only assertions in subsequent tests remain valid.

Sources: `[tests/test_integration.py:30-31](), [tests/test_integration.py:168-182]()`

---

## 4. Transaction Wedge Regressions

A critical category of integration tests validates server-side thread safety, transaction nesting, and database recoverability under error conditions. Ghidra projects can easily become "wedged" if Swing EDT or background analysis threads hold exclusive database write locks when exceptions occur.

The integration suite explicitly tests recovery branches such as `test_reopen_from_saved_project_survives_abort_then_write` [tests/test_integration.py:185-186](). These regression tests verify that:
1. Active write transactions encountering protocol or dispatch exceptions are correctly aborted and rolled back.
2. The server releases internal transaction locks (`ghidra_transaction`) without corrupting the underlying project database.
3. Subsequent project saves and re-opens succeed without deadlocking the decompiler pool or JVM runtime.

Sources: `[tests/test_integration.py:185-186]()`

---

# Page: CI Workflows & Release Notes

# CI Workflows & Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.gitignore](.gitignore)
- [.pi/prompts/process-feedback.md](.pi/prompts/process-feedback.md)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This page details the Continuous Integration (CI) infrastructure, GitHub Actions workflows (`tests.yml` and `integration.yml`), changelog conventions, and contributor documentation standards (`AGENTS.md`, `CLAUdes.md`) used across the `ghidra-rpc` codebase.

---

## 1. GitHub Actions Workflows

The repository uses two primary workflow definitions inside `.github/workflows/` to validate code correctness, protocol serialization, client-daemon transport, and deep Ghidra API integration.

### Unit Tests Workflow (`tests.yml`)
The unit test suite validates client-side CLI parsing, IPC abstraction layers, session management, address formatting, protocol envelopes, and mock-based tool handlers without requiring a heavy Ghidra installation. It runs on push and pull requests across Ubuntu, macOS, and Windows runners.

### Integration Tests Workflow (`integration.yml`)
The integration test suite ([.github/workflows/integration.yml:1-152]()) downloads the Ghidra release archive (~543 MB), unpacks it, installs JDK 21 and Python via `uv`, and executes `tests/test_integration.py` against a live background daemon.

```
+-----------------------------------------------------------------+
|               GitHub Actions workflow: integration.yml          |
+-----------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
| actions/setup-java@v4 (Eclipse Temurin JDK 21)                  |
+-----------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
| actions/setup-python@v5 & astral-sh/setup-uv@v5                 |
+-----------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
| Download & Verify ghidra.zip (NSA Ghidra Releases API)          |
+-----------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
| Platform Extraction:                                            |
|   - Unix: unzip -q ghidra.zip -d ghidra-install                 |
|   - Windows: 7z x -y ghidra.zip -oghidra-install                |
+-----------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
| Resolve GHIDRA_INSTALL_DIR & Export to GITHUB_ENV               |
+-----------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
| uv sync & pytest tests/test_integration.py -v --tb=short        |
+-----------------------------------------------------------------+
```

Sources: [.github/workflows/integration.yml:1-152]()

---

## 2. Changelog Conventions (`CHANGELOG.md`)

Releases and unreleased changes are recorded in `CHANGELOG.md` following standard keep-a-changelog headings: `### Added`, `### Changed`, and `### Fixed`.

```
+------------------------------------------------------------+
|                       CHANGELOG.md                         |
+------------------------------------------------------------+
| ## [Unreleased]                                            |
|   - ### Added: New tools, platform support                 |
|   - ### Changed: Breaking changes, address formatting      |
|   - ### Fixed: Bugfixes, socket paths, transaction wedges  |
|                                                            |
| ## [0.2.0] - 2026-07-06                                    |
|   - ### Fixed: Symbol normalization, CLI non-standalone    |
|   - ### Added: search-decompiled command                   |
+------------------------------------------------------------+
```

Key versioning conventions enforced in the codebase and changelog include:
- **Breaking changes** to output contracts (such as `0x`-prefixed addresses or structural changes to `disassemble`) are explicitly highlighted [CHANGELOG.md:33-55]().
- **Platform-specific IPC/daemon adjustments** (such as token-authenticated TCP descriptors on Windows versus `AF_UNIX` sockets on Unix) are documented per release [CHANGELOG.md:12-30]().

Sources: [CHANGELOG.md:1-122]()

---

## 3. Contributor Guidelines & Developer Documentation

Contributor docs guide agentic workflows and human developer tasks. These files live in the repository root and provide architectural maps and rule sets.

### `AGENTS.md` and Prompting Guide
Developer guidelines specify rules for working with transactions, imports, and server tools:
- **Transactions**: All Ghidra state mutations must be wrapped within a `ghidra_transaction` context manager [.pi/prompts/process-feedback.md:55]().
- **Module Imports**: Never import `ghidra.*` packages at the top-level (module level); imports must occur dynamically inside handler functions to permit lightweight testing [.pi/prompts/process-feedback.md:56]().
- **Verification Flags**: Write responses must include a `verified` boolean, and the CLI emits a stderr warning when verification fails [.pi/prompts/process-feedback.md:57-58]().

Sources: [.pi/prompts/process-feedback.md:1-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [SKILL.md](SKILL.md)
- [docs/internals.md](docs/internals.md)
- [ghidra_rpc/server/tools/search.py](ghidra_rpc/server/tools/search.py)

</details>



## Purpose and Scope

This page provides exact definitions and code pointers for core domain terms, architecture classes, and Ghidra API concepts used throughout the `ghidra-rpc` codebase. It serves as a technical reference linking high-level reverse engineering terminology to concrete classes, functions, and modules within `ghidra_rpc/`.

---

## 1. Core Architectural & JVM Terms

### PyGhidra
The Python-to-Java bridge package (`pyghidra`) that initializes a Ghidra JVM instance inside a CPython process, enabling direct interaction with Ghidra's API via Jython/JPype-like bindings.
- **Code Pointer**: Initialized in `ghidra_rpc/server/launcher.py` [ghidra_rpc/server/launcher.py:1-60]().

### GPR
Ghidra Project Repository file extension (`.gpr`). Represents a persistent multi-binary workspace managed by Ghidra's project system.
- **Code Pointer**: Referenced as `project_gpr` in session persistence config `ghidra_rpc/session.py:1-50]().

### ProgramInfo
A server-side wrapper container holding a loaded Ghidra `Program` instance alongside its associated `FlatProgramAPI` handle and metadata.
- **Code Pointer**: Defined in `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:20-65]().

### DecompilerPool
A managed pool of decompiler client instances (`DecompInterface`) used to service parallel or reentrant decompilation queries safely across connection threads.
- **Code Pointer**: Defined in `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:120-180]().

### CodeBrowser
Ghidra's primary GUI tool plugin interface. In GUI execution mode, the daemon discovers open programs by querying the active `CodeBrowser` tool instance.
- **Code Pointer**: Managed via `GuiContext` in `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:200-280]().

### EDT (Swing Event Dispatch Thread)
Java's single-threaded execution context for UI operations. `GuiContext` dispatches navigation and tool commands onto the EDT using `SwingUtilities`.
- **Code Pointer**: Used in GUI invocation routines within `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:220-250]() and `ghidra_rpc/server/_gui_launcher.py` [ghidra_rpc/server/_gui_launcher.py:1-40]().

Diagram: Natural Language Space to Code Entity Space - Server Context Architecture

```mermaid
graph TD
    UserConcept[""User Analysis Request""] --> Dispatcher[""server/main.py:handle_request""]
    Dispatcher --> Context[""context.py:HeadlessContext / GuiContext""]
    Context --> ProgramHolder[""context.py:ProgramInfo""]
    Context --> DecompPool[""context.py:DecompilerPool""]
    ProgramHolder --> ProgramAPI[""FlatProgramAPI""]
    ProgramHolder --> GhidraProgram[""ghidra.program.model.listing.Program""]
```
Sources: [ghidra_rpc/server/main.py:1-80](), [ghidra_rpc/server/context.py:20-280]()

---

## 2. Transport & State Terms

### Session
A persistent record tracking active daemon configurations, project paths, socket endpoints, and installation directories.
- **Code Pointer**: Defined in `ghidra_rpc/session.py` [ghidra_rpc/session.py:1-75]().

### Socket Descriptor / Endpoint
The local IPC communication channel. On POSIX systems, this is a Unix domain socket (`/tmp/ghidra-rpc-<hash>.sock`). On Windows, where `AF_UNIX` is unreliable in standard Python builds, it is a token-authenticated loopback TCP port descriptor.
- **Code Pointer**: Managed in `ghidra_rpc/transport.py` [ghidra_rpc/transport.py:1-90]().

### Short Name / Storage Identifier
The canonical key or filename assigned to an open program within the project or session registry (e.g., the base filename of the loaded binary).
- **Code Pointer**: Used in binary lookup methods across `ghidra_rpc/server/tools/analysis.py` [ghidra_rpc/server/tools/analysis.py:15-50]().

Diagram: Natural Language Space to Code Entity Space - Transport and Session Registry

```mermaid
graph TD
    ClientCLI[""cli.py:Click Commands""] --> ClientTransport[""client.py:send_request""]
    ClientTransport --> SocketFile[""transport.py:endpoint_directory""]
    SocketFile -->|POSIX| UnixSocket[""AF_UNIX Socket File""]
    SocketFile -->|Windows| TCPToken[""127.0.0.1 TCP + Auth Token""]
    UnixSocket --> DaemonServer[""server/main.py:SocketServer""]
    TCPToken --> DaemonServer
    DaemonServer --> SessionManager[""session.py:Session""]
```
Sources: [ghidra_rpc/transport.py:1-95](), [ghidra_rpc/session.py:1-75](), [ghidra_rpc/server/main.py:1-60]()

---

## 3. Analysis & RE Domain Terms

### P-code / High P-code
Ghidra's intermediate representation (IR) language. Low P-code models machine instructions in fine-grained register/memory micro-operations, while high P-code represents SSA (Static Single Assignment) form utilized by the decompiler.
- **Code Pointer**: Handled in `ghidra_rpc/server/tools/cfg.py` [ghidra_rpc/server/tools/cfg.py:40-110]().

### TMode (Processor Context)
Processor-specific execution state flags (e.g., ARM Thumb vs. ARM mode transition bits) tracked via Ghidra's register context database.
- **Code Pointer**: Retrieved/modified via `ghidra_rpc/server/tools/processor_context.py` [ghidra_rpc/server/tools/processor_context.py:1-60]().

### DTM (DataTypeManager)
Ghidra's Data Type Manager, responsible for organizing and persisting structs, unions, enums, and primitive data types within a project or program archive.
- **Code Pointer**: Implemented in `ghidra_rpc/server/tools/data_types.py` [ghidra_rpc/server/tools/data_types.py:1-90]().

### Correlator & BSim
Binary similarity matching and function correlation engines used in Version Tracking to align functions across different binary builds or compiler versions.
- **Code Pointer**: Wrapped in `ghidra_rpc/server/tools/version_tracking.py` [ghidra_rpc/server/tools/version_tracking.py:20-120]().

### Thunk
A wrapper function whose sole purpose is to forward execution to another target function (often seen in import address table trampolines or redirected calls).
- **Code Pointer**: Queried via function property iterators in `ghidra_rpc/server/tools/analysis.py` [ghidra_rpc/server/tools/analysis.py:60-110]().

### DEX (Dalvik Executable)
Android application bytecode format. Special handling is required when loading multi-dex APK packages to correctly resolve namespace and string symbol structures.
- **Code Pointer**: Documented in workflow guides (`docs/flows/android-apk.md`) and handled through Ghidra's built-in DEX loader framework via `ghidra_rpc/server/tools/analysis.py` [ghidra_rpc/server/tools/analysis.py:20-45]().

Sources: [ghidra_rpc/server/tools/cfg.py:40-110](), [ghidra_rpc/server/tools/processor_context.py:1-60](), [ghidra_rpc/server/tools/data_types.py:1-90](), [ghidra_rpc/server/tools/version_tracking.py:20-120](), [ghidra_rpc/server/tools/analysis.py:20-110]()