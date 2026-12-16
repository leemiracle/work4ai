# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logo/logo.png](logo/logo.png)
- [main.cpp](main.cpp)

</details>



`mal_unpack` is a specialized dynamic malware unpacking engine built on top of [PE-sieve] [README.md:17](). Its primary purpose is to execute packed or protected binaries in a controlled virtualized environment, monitor them for payload injection, dump the unpacked implants or shellcode to disk, and terminate the original process [README.md:17-19](). 

## Dynamic Unpacking Workflow

The core workflow orchestrates process creation, continuous memory and structural scanning, detection handling, and cleanup. The engine initializes parameters from command-line inputs [main.cpp:138-144](), elevates privileges [main.cpp:141](), spawns the target executable in a suspended or monitored state [main.cpp:181](), and iterates through a scanning loop managed by `UnpackScanner` [main.cpp:199-201]() until an implant is detected, a timeout occurs, or the process exits.

```mermaid
graph TD
    subgraph "Execution Lifecycle"
    A["MainEntry(argc,argv)"] --> B["UnpackParams::parse"]
    B --> C["set_debug_privilege"]
    C --> D["make_new_process"]
    D --> E["UnpackScanner::ScanLoop"]
    end

    subgraph "Detection & Output"
    E --> F{"Implant Detected?"}
    F -->|Yes| G["Dump Payload to Disk"]
    F -->|No| H{"Timeout / Exit?"}
    H -->|No| E
    H -->|Yes| I["Log Results (unpack.log)"]
    G --> I
    end

    subgraph "Cleanup & Termination"
    I --> J["Terminate Suspicious Process"]
    J --> K["delete_or_move_files"]
    end
```
*Figure 1: High-level dynamic unpacking workflow mapping orchestration steps to code entry points.*

Sources: [main.cpp:126-201](), [README.md:17-19]()

## Repository Layout

The codebase is organized into core execution logic, helper utilities, build configurations, and external submodules:
* **Root (`/`)**: Contains entry point logic (`main.cpp`), parameter definitions (`params.h`), version macros (`mal_unpack_ver.h`), and project configuration files.
* **`util/`**: Low-level helper libraries handling process management (`process_util`), path resolution (`path_util`), file operations (`file_util`), and Windows Restart Manager sessions (`rm_util`).
* **Submodules**: Integrates external dependencies such as `pe-sieve` and `paramkit` for scanning mechanics and argument parsing [README.md:17]().

Sources: [main.cpp:1-21](), [README.md:17]()

## Child Pages

For detailed technical breakdowns of specific subsystems, refer to the following child pages:

- **1.1. Getting Started and CLI Usage** — Building and running `mal_unpack`, virtual machine safety guidelines, command-line flags, and batch script automation (`unpack_dir.bat`).
- **1.2. Dependencies and Submodules** — Overview of `pe-sieve` and `paramkit` submodules, consumption patterns, and integration requirements for the `MalUnpackCompanion` kernel driver.

Sources: [README.md:1-56]()

---

# Page: Getting Started and CLI Usage

# Getting Started and CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [params.h](params.h)
- [unpack_dir.bat](unpack_dir.bat)

</details>



## Purpose and Scope

This page covers the operational prerequisites, cloning requirements, Virtual Machine safety protocols, command-line interface (CLI) options, parameter definitions, and batch automation scripts for `mal_unpack`. It details how user-supplied inputs are structured into configuration structs via `paramkit` [params.h:3-4] and how automated bulk analysis is performed.

---

## Virtual Machine Safety Warnings

`mal_unpack` operates by dynamically executing packed malware samples, monitoring their execution, waiting for payloads to unpack, dumping those payloads to disk, and subsequently terminating the malicious process [README.md:17-19]. 

> [!CAUTION]  
> Because `mal_unpack` deploys and runs the original malware specimen live, it must **never** be executed on a production host machine. All analysis must be sandboxed inside a secure Virtual Machine [README.md:21-23].

For optimal performance and advanced process monitoring, pairing `mal_unpack` with the companion kernel driver (`MalUnpackCompanion`) is recommended [README.md:40-42].

**Sources:**
- `README.md:17-23`, `README.md:40-42`

---

## Cloning and Building

To compile and run `mal_unpack`, the repository must be cloned with its submodule dependencies initialized. A standard clone will omit required submodules (such as `pe-sieve` and `paramkit`).

Use recursive clone to retrieve the repository and all required submodules [README.md:46-52]:

```console
git clone --recursive https://github.com/hasherezade/mal_unpack.git
```

Pre-compiled production binaries are also available via the GitHub releases page [README.md:54-57].

**Sources:**
- `README.md:46-57`

---

## Command-Line Interface (CLI) Architecture

The CLI argument parser is implemented in `params.h` via the `UnpackParams` class, which extends `paramkit::Params` [params.h:181-185]. Command-line switches are mapped to internal configuration parameters stored in `t_params_struct` [params.h:49-58].

```mermaid
graph TD
    A["CLI Arguments"] --> B["UnpackParams::UnpackParams params.h:184"]
    B --> C["paramkit::Params Parser"]
    C --> D["t_params_struct params.h:49"]
    D --> E["UnpackScanner::t_unp_params params.h:57"]
```

### Key Command-Line Flags

| Macro / Flag | CLI Option | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `PARAM_EXE` | `/exe` | Input executable path to be run | `[params.h:12-188]()` |
| `PARAM_IMG` | `/img` | Path to the parent image/DLL/EXE from which the malware was run | `[params.h:13-190]()` |
| `PARAM_CMD` | `/cmd` | Command-line arguments passed to the input executable | `[params.h:14-194]()` |
| `PARAM_TIMEOUT` | `/timeout` | Execution timeout in milliseconds (0 for infinity) | `[params.h:15-197]()` |
| `PARAM_OUT_DIR` | `/dir` | Root directory for output dumps (default: current directory) | `[params.h:16-200]()` |
| `PARAM_REFLECTION`| `/refl` | Perform process reflection before scanning (forces reading inaccessible pages) | `[params.h:29-204]()` |
| `PARAM_SHELLCODE` | `/shellc` | Enable shellcode detection mode | `[params.h:20]()` |
| `PARAM_HOOKS` | `/hooks` | Scan for modified, hooked, or patched PEs | `[params.h:24()`] |
| `PARAM_TRIGGER` | `/trigger` | Termination trigger criteria (`TRIG_TIMEOUT` vs `TRIG_ANY`) | `[params.h:28-37()`] |
| `PARAM_NORESPAWN` | `/noresp` | Respawn protection restrictions level (`t_noresp`) | `[params.h:27-43()`] |

### Parameter Translation Helpers
`params.h` includes utility functions that map raw numeric modes into human-readable descriptions or identifiers:
- `translate_data_mode()`: Translates `pesieve::t_data_scan_mode` [params.h:74-91].
- `translate_imprec_mode()`: Translates import recovery configurations `pesieve::t_imprec_mode` [params.h:93-110].
- `translate_dump_mode()`: Translates output dump formats (`PE_DUMP_AUTO`, `PE_DUMP_VIRTUAL`, `PE_DUMP_UNMAP`, `PE_DUMP_REALIGN`) [params.h:112-125].
- `translate_obfusc_mode()`: Translates obfuscation/encryption detection levels [params.h:143-156].

**Sources:**
- `params.h:12-207`, `README.md:28-36`

---

## Batch Unpacking (`unpack_dir.bat`)

For processing multiple malware samples in bulk, the `unpack_dir.bat` script automates directory traversal. It iterates over all files in a target directory and launches `mal_unpack.exe` against each specimen sequentially [unpack_dir.bat:1-9].

```mermaid
graph TD
    A["unpack_dir.bat unpack_dir.bat:1"] --> B["For Loop File Iteration unpack_dir.bat:3"]
    B --> C["mal_unpack.exe Execution unpack_dir.bat:5"]
    C --> D["Payload Dumped to %%f.out unpack_dir.bat:5"]
```

### Batch Script Implementation Analysis
The batch file accepts a target directory path as its first argument (`%1%`), loops through each file contained within it, and executes `mal_unpack` with a zero timeout and a dedicated output subdirectory (`%%f.out`) [unpack_dir.bat:1-6]:

```bat
@echo off
set MY_DIR=%1%
for %%f in ( %MY_DIR%\*) do (
	echo "unpacking: %%f"
	mal_unpack.exe /exe %%f /timeout 0 /dir %%f.out
)
echo "unpacking completed"
pause
```[unpack_dir.bat:1-9]

**Sources:**
- `unpack_dir.bat:1-9`

---

# Page: Dependencies and Submodules

# Dependencies and Submodules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [driver_comm.h](driver_comm.h)

</details>



## Purpose and Scope

The `mal_unpack` engine relies on two primary Git submodules for core functionality—`pe-sieve` (for memory scanning, process analysis, and PE dumping) and `paramkit` (for structured parameter management)—alongside an external kernel driver dependency, `MalUnpackCompanion`, integrated via `driver_comm`. This page details the architectural role of these dependencies, how they are integrated via git submodules, and the programmatic interface used to communicate with the kernel companion driver.

---

## 1. Git Submodules (`pe-sieve` and `paramkit`)

The project uses Git submodules to pull in specialized libraries maintained separately by the author. These dependencies are tracked at the repository root via `.gitmodules` [.gitmodules:1-6]().

```
[submodule "pe-sieve"]
	path = pe-sieve
	url = https://github.com/hasherezade/pe-sieve.git
[submodule "paramkit"]
	path = paramkit
	url = https://github.com/hasherezade/paramkit.git
```

### `pe-sieve` Submodule
Located in the `pe-sieve/` directory, this submodule provides the core in-memory scanner used by `UnpackScanner`. It is responsible for:
* Detecting hollowed, injected, or modified PE regions within target processes.
* Extracting and dumping suspicious implants, shellcode, and hooked modules to disk.
* Providing programmatic APIs consumed by the unpacking engine to inspect process memory spaces.

### `paramkit` Submodule
Located in the `paramkit/` directory, this submodule provides parameter parsing and configuration structuring helpers (`UnpackParams`, `t_params_struct`). It simplifies the translation between command-line arguments and `pesieve::t_params` configurations.

### Diagram: Submodule Integration Architecture

```mermaid
graph TD
    Repo["mal_unpack Root"] --> GitModules[".gitmodules"]
    GitModules --> PeSieve["pe-sieve submodule"]
    GitModules --> ParamKit["paramkit submodule"]
    PeSieve --> UnpackScanner["UnpackScanner (Engine)"]
    ParamKit --> UnpackParams["UnpackParams (Config)"]

    subgraph "Code Entities"
        UnpackScanner
        UnpackParams
    end

    subgraph "Submodules"
        PeSieve
        ParamKit
    end
```
*Sources: [.gitmodules:1-6]()*

---

## 2. Kernel Driver Dependency (`MalUnpackCompanion`)

To support advanced monitoring, respawn protection, and privileged file deletion, `mal_unpack` interfaces with a companion kernel driver (`MalUnpackCompanion`) through an IOCTL wrapper layer defined in `driver_comm.h`.

### `driver` Namespace Interface
The driver communication layer exposes a synchronous C++ interface under the `driver` namespace [driver_comm.h:10-35]():

* **`DriverStatus` Enum**: Defines the communication states [driver_comm.h:12-18]():
  * `DRIVER_UNKNOWN`
  * `DRIVER_MALFORMED_REQUEST`
  * `DRIVER_UNAVAILABLE`
  * `DRIVER_NOT_RESPONDING`
  * `DRIVER_OK`
* **Core Functions**:
  * `driver::is_ready()` [driver_comm.h:20-20](): Verifies whether the driver communication channel is open and operational.
  * `driver::get_version(char* buf, size_t buf_len, ULONGLONG* nodesCount)` [driver_comm.h:22-22](): Queries the running driver version string and active tracking nodes count.
  * `driver::watch_pid(DWORD pid, ULONGLONG fileId, DWORD noresp)` [driver_comm.h:24-24](): Registers a process PID for kernel-level monitoring, file locking, and optional respawn protection (`noresp`).
  * `driver::kill_watched_pid(DWORD pid)` [driver_comm.h:26-26](): Instructs the kernel driver to terminate a monitored process.
  * `driver::delete_watched_file(DWORD pid, const std::wstring& filename)` [driver_comm.h:28-28](): Requests driver-assisted file deletion for locked or protected files.
  * `driver::delete_dropped_files_by_driver(std::map<LONGLONG, std::wstring>& nt_names, DWORD ownerPid)` [driver_comm.h:30-30](): Batch deletes dropped files associated with a specific owner PID via kernel handles.
  * `driver::fetch_watched_processes(DWORD startPID, DWORD out_buffer[], size_t out_count)` [driver_comm.h:32-32](): Enumerates child or watched processes currently tracked by the driver.
  * `driver::fetch_watched_files(DWORD startPID, LONGLONG out_buffer[], size_t out_count)` [driver_comm.h:34-34](): Retrieves file identifiers tracked under watched process scopes.

### Diagram: Driver Communication Flow

```mermaid
graph TD
    Main["main.cpp / UnpackScanner"] --> DriverComm["driver namespace (driver_comm.h)"]
    DriverComm --> IsReady["driver::is_ready"]
    DriverComm --> WatchPID["driver::watch_pid"]
    DriverComm --> KillPID["driver::kill_watched_pid"]
    DriverComm --> DelFile["driver::delete_watched_file"]
    
    subgraph "driver_comm.h Interface"
        IsReady
        WatchPID
        KillPID
        DelFile
    end

    DriverComm --> KernelDriver["MalUnpackCompanion (Kernel Driver)"]
```
*Sources: [driver_comm.h:10-35]*

---

# Page: Core Unpacking Engine

# Core Unpacking Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.cpp](main.cpp)
- [unpack_scanner.h](unpack_scanner.h)

</details>



## Purpose and Scope

The Core Unpacking Engine of `mal_unpack` coordinates the dynamic execution, monitoring, heuristic scanning, and cleanup of packed binaries. It integrates command-line parameter parsing, process lifecycle management, periodic inspection via PE-sieve, and kernel-assisted tracking into a cohesive workflow. 

This page provides a high-level overview of the core subsystems. For deep technical implementation details, refer to the following child pages:
- [Main Execution Loop and Reporting](#2.1)
- [UnpackScanner](#2.2)
- [Parameters and Configuration](#2.3)

---

## 2.1. Main Execution Loop and Lifecycle

The entry point and primary control flow reside in `main.cpp`. The engine begins by parsing inputs using `UnpackParams`, configuring privileges via `set_debug_privilege()`, and spawning the target process [main.cpp:128-181](). It then enters a periodic execution loop driven by `UnpackScanner`, evaluating termination triggers, handling timeouts, recording scan statistics, and generating final log reports (`unpack.log`).

```mermaid
graph TD
title="Main Execution Flow and Lifecycle"
subgraph CodeSpace["Code Entities"]
    M["main() [main.cpp:126]"] --> P["UnpackParams::parse() [main.cpp:138]"]
    M --> S["make_new_process() [main.cpp:181]"]
    M --> U["UnpackScanner::scan() [unpack_scanner.h:48]"]
    U --> R["save_unpack_report() [main.cpp:44]"]
end
```

For detailed coverage of process creation flags, scan intervals, timeout triggers, and exit codes, see [Main Execution Loop and Reporting](#2.1).

Sources: `main.cpp:126-201`, `unpack_scanner.h:48-54`

---

## 2.2. UnpackScanner Subsystem

The `UnpackScanner` class encapsulates target discovery, process tree mapping, PE-sieve integration, and dropped file management [unpack_scanner.h:29-85](). During each iteration of the scan loop, it discovers primary and secondary process targets, executes memory scans using the PE-sieve API, terminates confirmed malicious processes, and cleans up artifacts.

```mermaid
graph TD
title="UnpackScanner Subsystem Architecture"
subgraph ScannerSpace["Code Entities"]
    US["UnpackScanner::_scan() [unpack_scanner.h:65]"] --> CT["UnpackScanner::collectTargets() [unpack_scanner.h:67]"]
    US --> SP["UnpackScanner::scanProcesses() [unpack_scanner.h:74]"]
    SP --> PE["pe_sieve_api.h [unpack_scanner.h:8]"]
    US --> KF["UnpackScanner::killRemaining() [unpack_scanner.h:56]"]
    US --> DF["UnpackScanner::deleteDroppedFiles() [unpack_scanner.h:59]"]
end
```

For deep dives into target enumeration and file cleanup, refer to the child pages:
- [UnpackScanner](#2.2)
- [Process Tree Target Collection](#2.2.1)
- [Dropped File Tracking and Deletion](#2.2.2)

Sources: `unpack_scanner.h:29-85`

---

## 2.3. Parameters and Configuration

Configuration management bridges command-line arguments to internal unpacking structures and PE-sieve options. The configuration subsystem relies on `UnpackParams`, `t_params_struct`, and `paramkit` groups to parse user inputs, set default caching behavior [main.cpp:80-87](), and map options cleanly into `pesieve::t_params` [unpack_scanner.h:38]().

For detailed breakdowns of parameter structures, group mappings, and mode translation helpers, see [Parameters and Configuration](#2.3).

Sources: `main.cpp:80-87`, `unpack_scanner.h:32-40`

---

# Page: Main Execution Loop and Reporting

# Main Execution Loop and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.cpp](main.cpp)

</details>



## Purpose and Scope
This page details the core lifecycle implemented in `main.cpp`. It covers the initialization phase, parameter and default configurations, process spawning via usermode/driver helpers, the main dynamic scanning loop, trigger evaluations, timeout handling, and reporting via `unpack.log`.

---

## Initialization and Configuration Phase
Upon execution, `main()` initializes the `UnpackParams` configuration parser and applies default settings via `init_defaults()` `[main.cpp:128-130]`. 

If insufficient arguments are provided, it prints the banner and brief usage info, returning `PESIEVE_INFO` `[main.cpp:132-137]`. Otherwise, it attempts to acquire debugging privileges using `set_debug_privilege()` `[main.cpp:141-143]` to allow interaction with target processes.

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|       (Initialization & Default Configuration)        |
+---------------------------+---------------------------+
                            |
                            v
+---------------------------+---------------------------+
|                   Code Entity Space                   |
|  - UnpackParams uParams [main.cpp:128]()              |
|  - init_defaults(params) [main.cpp:83-87]()           |
|  - set_debug_privilege() [main.cpp:141-143]()         |
|  - UnpackScanner::args_init() [main.cpp:82]()         |
+-------------------------------------------------------+
```
Sources: `main.cpp:80-150`

Post-parsing adjustments enforce safety and operational constraints:
* **Cache Configuration**: Explicitly logs whether caching is enabled or disabled `[main.cpp:145-150]`.
* **Suspicious Process Termination**: `kill_suspicious` defaults to `true`, but is disabled if the termination trigger is explicitly set to `TRIG_TIMEOUT` to avoid premature termination before analysis completes `[main.cpp:151-155]`.
* **Reflection Mode**: If scanning of inaccessible pages (`PE_DATA_SCAN_INACCESSIBLE` or `PE_DATA_SCAN_INACCESSIBLE_ONLY`) is requested, reflection mode (`make_reflection`) is automatically enabled `[main.cpp:156-162]`.

Sources: `main.cpp:80-162`

---

## Process Spawn and Watched Targets
Before spawning, the engine determines the root output directory path based on the executable name and an optional output directory parameter `[main.cpp:166-174]`. It then resolves the file ID of the target using `get_watched_file_id()` to monitor respawns and track modifications `[main.cpp:179-180]`.

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|             (Process Spawn & File Watching)           |
+---------------------------+---------------------------+
                            |
                            v
+---------------------------+---------------------------+
|                   Code Entity Space                   |
|  - get_watched_file_id() [main.cpp:89-111]()          |
|  - make_new_process() [main.cpp:181]()                |
|  - set_output_dir() [main.cpp:193]()                  |
+-------------------------------------------------------+
```
Sources: `main.cpp:89-194`

The target process is launched via `make_new_process()` utilizing flags `DETACHED_PROCESS | CREATE_NO_WINDOW` `[main.cpp:177-181]`. If the process fails to start, the program outputs an error and returns `PESIEVE_ERROR` `[main.cpp:182-185]`. Once active, the primary process ID (`start_pid`), module paths, and timestamped output directories (`scan_...`) are configured into the scanning parameter structures `[main.cpp:186-194]`.

Sources: `main.cpp:166-194`

---

## Reporting and Log Management
Session results and leftover artifact trackers are appended to `unpack.log` (`LOG_FILE_NAME`) via dedicated file-stream handlers.

* **Log Header (`print_log_hdr`)**: Formats timestamps, executable names, and image names for each entry `[main.cpp:27-42]`.
* **Unpack Report (`save_unpack_report`)**: Records whether the unpacking succeeded or failed, along with total scan duration in milliseconds `[main.cpp:44-58]`.
* **Remaining Files Report (`save_remaing_files_report`)**: Queries `UnpackScanner::listExistingDroppedFiles` to log any files that could not be automatically deleted during cleanup `[main.cpp:60-78]`.

```mermaid
graph TD
    A["main()"] --> B["save_unpack_report()"]
    A --> C["save_remaing_files_report()"]
    B --> D["print_log_hdr()"]
    C --> D
    D --> E["unpack.log"]
```
Sources: `main.cpp:27-78`

---

# Page: UnpackScanner

# UnpackScanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unpack_scanner.cpp](unpack_scanner.cpp)
- [unpack_scanner.h](unpack_scanner.h)

</details>



The `UnpackScanner` class serves as the core orchestration engine responsible for target process discovery, invocation of the PE-sieve scanning engine, process lifecycle management (including termination of suspicious processes), and dropped file tracking and cleanup. 

Sources: `unpack_scanner.h:29-84`, `unpack_scanner.cpp:1-201`

## Scanner Class Design and Configuration

The `UnpackScanner` class is instantiated with a configuration structure (`UnpackScanner::t_unp_params`) that defines parameters such as the initial process PID, target module path, loop scanning flags, and PE-sieve specific options.

```mermaid
graph TD
    subcode["Code Entity Space"]
    US["UnpackScanner\n(unpack_scanner.h:29-84)"] --> AI["args_init()\n(unpack_scanner.cpp:16-30)"]
    US --> SC["scan()\n(unpack_scanner.h:48-54)"]
    SC --> SS["_scan()\n(unpack_scanner.h:65)"]
    SS --> SP["scanProcesses()\n(unpack_scanner.h:74)"]
    SP --> PS["pesieve_scan()\n(unpack_scanner.cpp:42-52)"]
```

The configuration structure `t_unp_params` is initialized via `UnpackScanner::args_init()`, setting default values such as quiet mode, disabled hooks, automated import reconstruction (`pesieve::PE_IMPREC_AUTO`), and .NET scan features (`pesieve::PE_DATA_SCAN_DOTNET`) [unpack_scanner.cpp:16-30]().

Sources: `unpack_scanner.h:29-84`, `unpack_scanner.cpp:16-30`

## Scan Statistics and PE-sieve Invocation

Scan metrics are accumulated within the `ScanStats` class, which tracks the total number of scanned elements, detected suspicious entities, and elapsed scan duration [unpack_scanner.h:15-27]().

The helper function `pesieve_scan()` wraps the external `PESieve_scan()` API call, incrementing scan counters and reporting suspicious findings if identified by the underlying scanner [unpack_scanner.cpp:42-52](). When `UnpackScanner::scanProcesses()` processes a set of PIDs, any flagged process is optionally terminated if `kill_suspicious` is enabled [unpack_scanner.cpp:54-79](). PIDs that fail termination are retained in `unkilled_pids` for subsequent cleanup [unpack_scanner.cpp:73-75]().

Sources: `unpack_scanner.h:15-27`, `unpack_scanner.cpp:34-79`

## Subsystems and Child Pages

`UnpackScanner` delegates specialized responsibilities to dedicated sub-modules, detailed in the following child pages:

- **Process Tree Target Collection**: For details on primary and secondary target discovery, parent-child process mapping, matching by module name, and driver-assisted enumeration, see [Process Tree Target Collection](#2.2.1).
- **Dropped File Tracking and Deletion**: For details on collecting dropped file IDs via kernel callbacks, Restart Manager intercession (`RmSessionManager`), usermode deletion/relocation, and driver fallback routines, see [Dropped File Tracking and Deletion](#2.2.2).

```mermaid
graph TD
    subcode["Code Entity Space"]
    US2["UnpackScanner\n(unpack_scanner.h:29)"] --> CT["collectTargets()\n(unpack_scanner.h:67)"]
    CT --> CBN["collectByTheSameName()\n(unpack_scanner.cpp:81-115)"]
    US2 --> CDF["collectDroppedFiles()\n(unpack_scanner.cpp:127-140)"]
    US2 --> DDF["deleteDroppedFiles()\n(unpack_scanner.cpp:152-201)"]
    DDF --> RMS["RmSessionManager\n(unpack_scanner.cpp:172)"]
```

Sources: `unpack_scanner.h:58-72`, `unpack_scanner.cpp:81-201`

---

# Page: Process Tree Target Collection

# Process Tree Target Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unpack_scanner.cpp](unpack_scanner.cpp)
- [util/process_util.cpp](util/process_util.cpp)
- [util/process_util.h](util/process_util.h)

</details>



## Purpose and Scope

The Process Tree Target Collection subsystem is responsible for discovering, tracking, and expanding the set of target processes under analysis within `mal_unpack`. As malware spawns child processes, injects code, or drops companion executables, the scanner must dynamically map parent-child relationships, filter processes by module names or loaded paths, and optionally leverage the `MalUnpackCompanion` kernel driver for deep enumeration and process lifecycle control.

Sources: `unpack_scanner.cpp:81-115`, `util/process_util.cpp:75-146`, `util/process_util.h:1-28`

---

## Target Discovery and Module Matching

Primary target discovery begins by evaluating a set of active process IDs (`pids`) against criteria configured in `UnpackScanner::t_unp_params`. The core function responsible for collection by module name is `UnpackScanner::collectByTheSameName`.

```
                  +-----------------------------------+
                  |          UnpackScanner            |
                  |     - scanProcesses()             |
                  |     - collectByTheSameName()      |
                  +-----------------------------------+
                                    |
            +-----------------------+-----------------------+
            v                                               v
+-----------------------+                       +-----------------------+
|  Process Module Path  |                       |   Secondary Targets   |
|get_process_module_path|                       |collectSecondaryTargets|
+-----------------------+                       +-----------------------+
            |                                               |
            v                                               v
+-----------------------+                       +-----------------------+
|    Module Matching    |                       |  Parent-Child Map     |
|   is_wanted_module()  |                       |_map_processes_parent_|
+-----------------------+                       +-----------------------+
```

Sources: `unpack_scanner.cpp:81-115`, `util/process_util.cpp:1-109`

### Module Name Filtering Implementation

`UnpackScanner::collectByTheSameName` iterates through all candidate process IDs (`allPids`). Depending on whether `unp_args.is_main_module` is set, it checks either the main executable path using `get_process_module_path` or verifies if a DLL is loaded via `is_module_in_process`:

* **Main Module Check**: Retrieves the process module path and compares it using `is_wanted_module`.
* **DLL / Sub-module Check**: Confirms whether the target DLL resides inside the process address space.

Once primary matching PIDs are identified, the engine recursively collects secondary targets (descendant processes) up to a tree depth limit of 100 iterations.

Sources: `unpack_scanner.cpp:81-115`, `util/process_util.h:21-27`

---

## Parent-Child Mapping

Process lineage is established by mapping parent PIDs to sets of child PIDs using `_map_processes_parent_to_children`. 

To resolve a parent PID, `get_parent_pid` queries the target process via `NtQueryInformationProcess` using the `ProcessBasicInformation` class (`PROCESS_BASIC_INFORMATION`), extracting `InheritedFromUniqueProcessId`.

```
+---------------------------------------------------------------------------------+
|                         Parent-Child Mapping Workflow                           |
+---------------------------------------------------------------------------------+

       [allPids Set] ---> For each PID ---> OpenProcess(PROCESS_QUERY_INFORMATION)
                                                        |
                                                        v
                                        NtQueryInformationProcess(ProcessBasicInfo)
                                                        |
                                                        v
                                        Extract InheritedFromUniqueProcessId
                                                        |
                                                        v
                                      Populate parentToChildrenMap Lookup
```

Sources: `util/process_util.cpp:75-109`, `util/process_util.h:21`

---

## Driver-Assisted Enumeration and Process Control

When the `MalUnpackCompanion` kernel driver is active (`driver::is_ready()`), process creation and termination routines interface directly with kernel-level tracking facilities.

### Key Driver Interactions

* **Process Creation & Watching**: When `create_new_process` spawns a target, if the driver is ready, the process is created suspended (`CREATE_SUSPENDED`), and immediately registered with the driver via `driver::watch_pid`.
* **Process Termination**: `kill_pid` checks if the driver is available. If so, it invokes `driver::kill_watched_pid` to delegate termination safely through the kernel component. If the driver is absent, it falls back to standard usermode APIs (`OpenProcess` with `PROCESS_TERMINATE`, optionally removing critical process status via `NtSetInformationProcess`).

Sources: `util/process_util.cpp:9-60`, `util/process_util.cpp:111-146`

---

## Architectural Data Flow

The following diagram bridges the abstract target collection concept to the concrete code entities and functions implemented across `unpack_scanner.cpp` and `util/process_util.cpp`.

```
+---------------------------------------------------------------------------------+
|                    Target Collection & Process Tree Architecture                |
+---------------------------------------------------------------------------------+

   [User / CLI]
         |
         v
   [UnpackScanner::scanProcesses()]
         |
         +---> [UnpackScanner::collectByTheSameName()]
         |           |
         |           +---> [get_process_module_path()] (util/process_util.cpp)
         |           +---> [is_wanted_module()]         (util/process_util.cpp)
         |           +---> [is_module_in_process()]     (util/process_util.cpp)
         |           +---> [collectSecondaryTargets()]  (unpack_scanner.cpp)
         |
         +---> [get_parent_pid()]                      (util/process_util.cpp)
         |           |
         |           +---> [NtQueryInformationProcess]   (Ntdll API)
         |
         +---> [kill_pid()]                            (util/process_util.cpp)
                     |
                     +---> [driver::is_ready()]        (driver_comm.h)
                     +---> [driver::kill_watched_pid()](driver_comm.h)
                     +---> [TerminateProcess()]        (Win32 API)
```

Sources: `unpack_scanner.cpp:54-125`, `util/process_util.cpp:9-146`, `util/process_util.h:1-28`

---

# Page: Dropped File Tracking and Deletion

# Dropped File Tracking and Deletion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unpack_scanner.cpp](unpack_scanner.cpp)
- [util/file_util.cpp](util/file_util.cpp)
- [util/rm_util.cpp](util/rm_util.cpp)
- [util/rm_util.h](util/rm_util.h)

</details>



## Purpose and Scope

During dynamic analysis and unpacking, malware samples often drop secondary payloads, configuration files, or temporary artifacts onto the filesystem. The `mal_unpack` engine tracks these files through kernel-level monitoring (`MalUnpackCompanion` driver) and handles their cleanup post-execution. 

This page details the mechanisms used to collect dropped file identifiers, intercede with the Windows Restart Manager (`RmSessionManager`) to release file locks held by active processes, perform robust usermode file movement and deletion (`file_util`), and execute driver-assisted fallbacks when standard Win32 APIs fail.

Sources:
- `unpack_scanner.cpp:127-201`
- `util/rm_util.h:1-100`
- `util/rm_util.cpp:1-90`
- `util/file_util.cpp:1-212`

---

## Dropped File Identification and Collection

Dropped files are initially tracked in the kernel by the companion driver. The scanner retrieves these references using file IDs (NTFS File reference numbers) rather than paths, avoiding race conditions or evasion via path manipulation.

The collection process is implemented in `UnpackScanner::collectDroppedFiles`:

```cpp
size_t UnpackScanner::collectDroppedFiles(ULONGLONG skipId)
{
    const size_t out_size = MAX_ELEMENTS;
    LONGLONG out_buffer[out_size + 1] = { 0 };
    bool isOK = driver::fetch_watched_files(this->unp_args.start_pid, out_buffer, out_size);
    if (isOK) {
        for (size_t i = 0; i < out_size; i++) {
            if (out_buffer[i] == 0) break;
            if (out_buffer[i] == skipId) continue;
            allDroppedFiles.insert(out_buffer[i]);
        }
    }
    return allDroppedFiles.size();
}
```

- **`driver::fetch_watched_files`**: Queries the kernel driver for file IDs created or modified under the process tree starting from `start_pid` (`unpack_scanner.cpp:131`).
- **`skipId`**: Allows filtering out the original sample binary so it is not inadvertently cleaned up prematurely (`unpack_scanner.cpp:135`).
- **`allDroppedFiles`**: A `std::set<LONGLONG>` storing unique file IDs (`unpack_scanner.cpp:136`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["UnpackScanner::collectDroppedFiles"] --> B["driver::fetch_watched_files"]
        B --> C["allDroppedFiles.insert"]
    end
    subnl ["Natural Language Space"]
        D["Query Kernel Driver"] --> E["Filter Sample ID"]
        E --> F["Store Unique File IDs"]
    end
    A --- D
    B --- E
    C --- F
```
*Figure 1: Dropped file ID collection mapping between natural language concepts and code entities.*

Sources:
- `unpack_scanner.cpp:127-140`

---

## Restart Manager Intercession (`RmSessionManager`)

Once file IDs are collected, they must be resolved to DOS path strings to interact with standard Win32 APIs and the Windows Restart Manager. This translation is performed by `file_util::file_ids_to_names`:

```cpp
file_util::file_ids_to_names(allDroppedFiles, dos_names, VOLUME_NAME_DOS);
```

When files are locked by running applications, `RmSessionManager` interfaces with the Windows Restart Manager API to identify blocking processes, terminate them if necessary, and release the locks.

```mermaid
graph TD
    RM_Init["RmSessionManager::init"] --> RM_Pop["RmSessionManager::populate"]
    RM_Pop --> RM_List["RmSessionManager::countAffectedApps"]
    RM_List -->|Count > 0| RM_Shut["RmSessionManager::shutdownApps"]
    RM_Shut -->|API Fail| RM_Kill["RmSessionManager::killAllApps"]
    RM_Kill --> RM_Rest["RmSessionManager::restartApps"]
```
*Figure 2: Restart Manager workflow for discovering and terminating blocking applications.*

### Key Restart Manager Methods
- **`RmSessionManager::init()`**: Starts a Restart Manager session via `RmStartSession` (`util/rm_util.h:28`).
- **`RmSessionManager::populate()`**: Registers target file paths using `RmRegisterResources` and retrieves the list of affected processes using `RmGetList` (`util/rm_util.cpp:17-42`).
- **`RmSessionManager::shutdownApps()`**: Attempts a graceful shutdown via `RmShutdown`. If it fails, it falls back to `killAllApps()` which forcefully terminates the blocking processes (`util/rm_util.h:47-62`, `util/rm_util.cpp:79-89`).

Sources:
- `unpack_scanner.cpp:152-184`
- `util/rm_util.h:1-100`
- `util/rm_util.cpp:1-90`
- `util/file_util.cpp:131-160`

---

## Usermode Delete and Move Strategy (`file_util`)

To prevent file locking issues during deletion and to ensure persistence mechanisms or active handles do not block cleanup, `mal_unpack` uses a two-step move-then-delete strategy implemented in `file_util::delete_or_move_files`:

```cpp
file_util::delete_results file_util::delete_or_move_files(IN OUT std::map<LONGLONG, std::wstring>& names, IN time_t timestamp, IN const std::wstring &suffix)
{
    // ...
    const std::wstring new_name = ss.str();
    if (MoveFileExW(file_name.c_str(), new_name.c_str(), MOVEFILE_WRITE_THROUGH | MOVEFILE_REPLACE_EXISTING)) {
        isMoved = true;
    }
    if (DeleteFileW(new_name.c_str())) {
        isDeleted = true;
        results.deleted_count++;
    }
    // ...
}
```

1. **Renaming / Moving**: `MoveFileExW` renames the file by appending the session timestamp and `RENAMED_EXTENSION` (`util/file_util.cpp:183`). This breaks active file locks and active associations.
2. **Deletion**: `DeleteFileW` removes the renamed file (`util/file_util.cpp:186`).
3. **Retry Logic**: `UnpackScanner::deleteDroppedFiles` executes up to `MAX_ATTEMPTS` (10 attempts) with increasing backoff delays if files remain locked (`unpack_scanner.cpp:14-192`).

Sources:
- `unpack_scanner.cpp:152-201`
- `util/file_util.cpp:162-211`

---

## Driver-Assisted Fallback Deletion

When usermode mechanisms (including Restart Manager and retry loops) fail to delete stubborn dropped files due to kernel-level hooks, persistent handles, or driver protections, `mal_unpack` relies on the kernel driver (`MalUnpackCompanion`) to execute fallback deletions directly from kernel space where standard usermode access control lists (ACLs) and handle locks can be bypassed.

Sources:
- `unpack_scanner.cpp:152-201`
- `driver_comm.h`

---

# Page: Parameters and Configuration

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [params.h](params.h)

</details>



## Purpose and Scope

The Parameters and Configuration subsystem of `mal_unpack` handles command-line argument parsing, option validation, configuration state maintenance, and translation of user-facing options into internal data structures. It acts as the bridge between the Command Line Interface (CLI) and the core unpacking engine (`UnpackScanner`), leveraging the external `paramkit` library for parameter definition and parsing [params.h:3-4]().

---

## Core Configuration Structures (`UnpackParams` and `t_params_struct`)

Configuration management is centered around two primary entities defined in `params.h`:

1. `UnpackParams`: A class inheriting from `paramkit::Params` that defines and registers all accepted command-line arguments, their types, and descriptive metadata [params.h:181-186]().
2. `t_params_struct`: A plain-old-data (POD) structure that holds the parsed configuration state used throughout the execution lifecycle of `mal_unpack` [params.h:49-58]().

### Parameter Definitions

The CLI parameters are defined via preprocessor macros in `params.h` and registered during the construction of `UnpackParams`:

* **Execution Targets**: `PARAM_EXE` (`exe`) specifies the target executable to run [params.h:12, 187-188](); `PARAM_IMG` (`img`) specifies the base image path [params.h:13, 190-192](); `PARAM_CMD` (`cmd`) specifies command-line arguments for the target [params.h:14, 194-195]().
* **Execution Control**: `PARAM_TIMEOUT` (`timeout`) sets the runtime duration before termination [params.h:15, 197-198](); `PARAM_OUT_DIR` (`dir`) defines the root output directory for dumps [params.h:16, 200-201]().
* **Scanning & Dumps**: Options include `PARAM_DATA` (`data`), `PARAM_MINDUMP` (`minidmp`), `PARAM_SHELLCODE` (`shellc`), `PARAM_OBFUSCATED` (`obfusc`), `PARAM_IMP` (`imp`), `PARAM_REBASE` (`rebase`), and `PARAM_DUMP_MODE` (`dmode`) [params.h:18-35]().
* **Protection & Termination**: `PARAM_NORESPAWN` (`noresp`), `PARAM_TRIGGER` (`trigger`), and `PARAM_REFLECTION` (`refl`) control process respawn protection and scanning triggers [params.h:27-29]().

### `t_params_struct` Layout

The parsed results from `UnpackParams` are aggregated into `t_params_struct`:

```cpp
typedef struct {
    char exe_path[MAX_PATH];
    char exe_cmd[MAX_PATH];
    char out_dir[MAX_PATH];
    char img_path[MAX_PATH];
    DWORD timeout;
    t_term_trigger trigger;
    t_noresp noresp;
    UnpackScanner::t_unp_params hh_args;
} t_params_struct;
```
*(Source: [params.h:49-58]())*

- `trigger`: Dictates termination behavior via `t_term_trigger`, supporting timeout-based (`TRIG_TIMEOUT`) or immediate (`TRIG_ANY`) termination [params.h:36-40]().
- `noresp`: Governs respawn restriction modes via `t_noresp` (`NORESP_NO_RESTRICTION`, `NORESP_DROPPED_FILES`, `NORESP_ALL_FILES`) [params.h:42-47]().
- `hh_args`: Encapsulates scanner-specific parameters for PE-sieve [params.h:57]().

```mermaid
graph TD
    CLI["Command Line Arguments"] --> UnpackParams["UnpackParams (paramkit::Params)"]
    UnpackParams --> TParamsStruct["t_params_struct"]
    TParamsStruct --> HhArgs["UnpackScanner::t_unp_params"]
    TParamsStruct --> Trigger["t_term_trigger"]
    TParamsStruct --> NoResp["t_noresp"]

    subcode1["Sources: params.h:3-58, params.h:181-186"]
```
*Sources: [params.h:3-58](), [params.h:181-186]()*

---

## Mode Translation Helpers

To support user-friendly logging, status reporting, and diagnostic output, `params.h` provides several translation helper functions that convert PE-sieve and internal enumeration values into descriptive strings or short identifiers.

### Data Scan Mode Translation
`translate_data_mode` converts `pesieve::t_data_scan_mode` values into descriptive descriptions indicating how non-executable pages are scanned [params.h:74-91](). `addDataMode` registers these enum values with `paramkit` [params.h:172-179]().

### Import Recovery (Imprec) Translation
`translate_imprec_mode` maps `pesieve::t_imprec_mode` to human-readable strategies for import address table (IAT) reconstruction, ranging from `PE_IMPREC_NONE` to aggressive rebuild modes (`PE_IMPREC_REBUILD2`) [params.h:93-110]().

### Dump Mode Translation
`translate_dump_mode` and `dump_mode_to_id` map raw dump configuration values (`pesieve::t_dump_mode`) to descriptive strings and single-character identifiers (`A`, `V`, `U`, `R`) used in output directory naming and logging [params.h:112-140]().

### Obfuscation Mode Translation
`translate_obfusc_mode` and `obfusc_mode_mode_to_id` translate encryption detection modes (`pesieve::t_obfusc_mode`) into descriptions and IDs (`S`, `W`, `A`) [params.h:143-170]().

```mermaid
graph TD
    EnumInput["Enum Value (e.g. pesieve::t_data_scan_mode)"] --> Helper["Translation Helper (e.g. translate_data_mode)"]
    Helper --> StrOutput["Descriptive String / ID"]

    subcode2["Sources: params.h:74-170"]
```
*Sources: [params.h:74-170]()*

---

## Mapping to PE-sieve Parameters

`mal_unpack` integrates directly with PE-sieve by nesting PE-sieve configuration structures inside `UnpackScanner::t_unp_params`, which is referenced by `t_params_struct::hh_args` [params.h:57](). Parameters parsed through `paramkit` instances in `UnpackParams` are mapped directly to corresponding fields in PE-sieve's parameter blocks, allowing command-line options like `/minidmp`, `/shellc`, `/hooks`, and `/threads` to configure the underlying scanner engine seamlessly.

*Sources: [params.h:18-35](), [params.h:57]() *

---

# Page: Kernel Driver Integration

# Kernel Driver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver_comm.cpp](driver_comm.cpp)
- [driver_comm.h](driver_comm.h)

</details>



The kernel driver integration layer provides the interface between `mal_unpack` and the optional companion kernel driver, `MalUnpackCompanion`. This layer facilitates low-level process monitoring, process tree tracking, respawn protection enforcement, and driver-assisted file deletion for locked or protected payloads. The entire communication interface is encapsulated within the `driver` namespace defined across `driver_comm.h` and `driver_comm.cpp`.

Sources: `driver_comm.h:1-35`, `driver_comm.cpp:52-53`

---

## 3.1. driver_comm IOCTL Layer

The usermode IOCTL communication layer establishes a handle to the driver via its device path `\\\\.\\MalUnpackCompanion` [driver_comm.cpp:27-79] and marshals requests using Windows `DeviceIoControl` [driver_comm.cpp:86]. It defines custom IOCTL control codes (such as `IOCTL_MUNPACK_COMPANION_VERSION`, `IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED`, and `IOCTL_MUNPACK_COMPANION_LIST_PROCESSES`) [driver_comm.cpp:30-49] and structured payloads like `ProcessDataBasic`, `ProcessDataEx_v2`, and `ProcessFileData` [driver_comm.cpp:5-25]. 

To prevent hanging the main unpacking engine when communicating with an unresponsive driver, the version query operation (`driver::get_version`) executes within a dedicated worker thread (`query_driver_version`) subject to a strict timeout via `WaitForSingleObject` [driver_comm.cpp:134-185].

For full technical details on IOCTL codes, buffer formatting, and wrapper functions, see [driver_comm IOCTL Layer](#3.1).

### Diagram: IOCTL Communication and Version Query Architecture

```mermaid
graph TD
    UserMode["Usermode Caller"] -->|Calls| GetVersion["driver::get_version"]
    GetVersion -->|Spawns Thread| QueryThread["query_driver_version"]
    QueryThread -->|DeviceIoControl| VersionIOCTL["IOCTL_MUNPACK_COMPANION_VERSION"]
    QueryThread -->|DeviceIoControl| CountIOCTL["IOCTL_MUNPACK_COMPANION_COUNT_NODES"]
    UserMode -->|Calls| RequestAction["driver::request_action"]
    RequestAction -->|Opens Device| DevicePath["\\\\.\\MalUnpackCompanion"]
    RequestAction -->|DeviceIoControl| IOCTLDispatch["IOCTL Dispatcher"]
```

Sources: `driver_comm.cpp:27-185`

---

## 3.2. Watched Processes, Files and Respawn Protection

The driver integration layer manages process tracking and respawn deterrence through functions like `driver::watch_pid`, `driver::fetch_watched_processes`, and `driver::fetch_watched_files` [driver_comm.h:24-34]. When a process is registered, usermode passes configuration data including PID, file identifiers (`fileId`), and respawn protection flags (`noresp` level via `ProcessDataEx_v2`) [driver_comm.cpp:14-17, 216-226]. 

Additionally, the layer handles termination of monitored processes via `driver::kill_watched_pid` [driver_comm.h:26] and coordinates driver-side file removal via `driver::delete_watched_file` and `driver::delete_dropped_files_by_driver` [driver_comm.h:28-30], bypassing standard usermode file lock restrictions.

For deep technical details on watch semantics, PID fetching, and `/noresp` configuration, see [Watched Processes, Files and Respawn Protection](#3.2).

### Diagram: Process Watch and Deletion Code Entities

```mermaid
graph TD
    Engine["Unpacking Engine"] -->|Registers PID| WatchPid["driver::watch_pid"]
    WatchPid -->|Populates| ProcessDataEx["ProcessDataEx"]
    ProcessDataEx -->|Sends IOCTL| AddWatched["IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED"]
    
    Engine -->|Terminates PID| KillPid["driver::kill_watched_pid"]
    KillPid -->|Populates| ProcessDataBasic["ProcessDataBasic"]
    ProcessDataBasic -->|Sends IOCTL| TerminateWatched["IOCTL_MUNPACK_COMPANION_TERMINATE_WATCHED"]

    Engine -->|Removes File| DeleteFile["driver::delete_watched_file"]
    DeleteFile -->|Populates| ProcessFileData["ProcessFileData"]
    ProcessFileData -->|Sends IOCTL| DeleteWatchedFile["IOCTL_MUNPACK_COMPANION_DELETE_WATCHED_FILE"]
```

Sources: `driver_comm.cpp:5-50, 216-230`, `driver_comm.h:24-28`

---

# Page: driver_comm IOCTL Layer

# driver_comm IOCTL Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver_comm.cpp](driver_comm.cpp)
- [ntddk.h](ntddk.h)

</details>



### Purpose and Scope
This page details the usermode IOCTL communication layer implemented in `driver_comm.cpp`. This layer acts as the bridge between the `mal_unpack` usermode engine and the `MalUnpackCompanion` kernel-mode driver. It defines the device symlink path, control codes (`IOCTL_*`), payload structures, thread-safe or timeout-guarded wrapper functions, and query helpers required to monitor processes, manage watched elements, and retrieve driver health metrics.

Sources: [driver_comm.cpp:1-288]()

---

### Device Path and IOCTL Codes
The communication channel relies on a named device exposed by the kernel driver. Usermode components open a handle to this device using `CreateFileW` with the defined device path string.

| Definition Name | Value / Macro | Description |
|-----------------|---------------|-------------|
| `DRIVER_PATH` | `L"\\\\.\\MalUnpackCompanion"` | NT device namespace path used in `CreateFileW` [driver_comm.cpp:27]() |
| `MUNPACK_COMPANION_DEVICE` | `0x8000` | Custom device type base for control codes [driver_comm.cpp:28]() |
| `IOCTL_MUNPACK_COMPANION_VERSION` | `CTL_CODE(0x8000, 0x800, ...)` | Queries the driver version string [driver_comm.cpp:30-31]() |
| `IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED` | `CTL_CODE(0x8000, 0x801, ...)` | Registers a target PID, associated file ID, and respawn protection flag [driver_comm.cpp:33-34]() |
| `IOCTL_MUNPACK_COMPANION_TERMINATE_WATCHED` | `CTL_CODE(0x8000, 0x802, ...)` | Requests termination of a watched process [driver_comm.cpp:36-37]() |
| `IOCTL_MUNPACK_COMPANION_LIST_PROCESSES` | `CTL_CODE(0x8000, 0x803, ...)` | Enumerates tracked process IDs from the driver [driver_comm.cpp:39-40]() |
| `IOCTL_MUNPACK_COMPANION_LIST_FILES` | `CTL_CODE(0x8000, 0x804, ...)` | Enumerates tracked file IDs from the driver [driver_comm.cpp:42-43]() |
| `IOCTL_MUNPACK_COMPANION_COUNT_NODES` | `CTL_CODE(0x8000, 0x806, ...)` | Retrieves internal driver node/tracking counts [driver_comm.cpp:45-46]() |
| `IOCTL_MUNPACK_COMPANION_DELETE_WATCHED_FILE` | `CTL_CODE(0x8000, 0x807, ...)` | Triggers driver-side file deletion logic [driver_comm.cpp:48-49]() |

Sources: [driver_comm.cpp:27-51]()

---

### Data Structures
Communication payloads sent via `DeviceIoControl` are mapped to compact C-style structures matching the kernel-side expectations.

```cpp
struct ProcessDataBasic {
    DWORD Pid;
};

struct ProcessDataEx_v1 {
    ULONG Pid;
    LONGLONG fileId;
};

struct ProcessDataEx_v2 {
    ULONG Pid;
    LONGLONG fileId;
    ULONG noresp; // respawn protection level
};

typedef ProcessDataEx_v2 ProcessDataEx;
```

- `ProcessDataBasic`: Used for basic targeting actions like `IOCTL_MUNPACK_COMPANION_TERMINATE_WATCHED` [driver_comm.cpp:5-7]().
- `ProcessDataEx`: The current extended version (`v2`) containing the target process ID (`Pid`), the dropped file identifier (`fileId`), and respawn protection flags (`noresp`) [driver_comm.cpp:14-25]().
- `ProcessFileData`: Variable-length structure accommodating a target PID and a dynamic wide-character file name string [driver_comm.cpp:20-23]().

Sources: [driver_comm.cpp:5-26]()

---

### DeviceIoControl Wrappers and Code Entities
The usermode API abstracts direct `DeviceIoControl` interactions into robust template functions and helpers inside the `driver` namespace.

```mermaid
graph TD
    UsermodeMain["mal_unpack Engine"] --> IsReady["driver::is_ready()"]
    UsermodeMain --> ReqAction["driver::request_action()"]
    UsermodeMain --> FetchElms["driver::fetch_watched_elements()"]
    
    ReqAction --> DevIoCtrl1["DeviceIoControl()"]
    FetchElms --> DevIoCtrl2["DeviceIoControl()"]
    
    DevIoCtrl1 --> KernelDriver["MalUnpackCompanion Kernel Driver"]
    DevIoCtrl2 --> KernelDriver
    
    subgraph "driver_comm.cpp Code Space"
    IsReady
    ReqAction
    FetchElms
    end
```
*Figure 1: Natural language to code entity mapping for general IOCTL request flows.*

#### Key Wrapper Implementations
- `driver::is_ready()`: Checks whether `\\\\.\\MalUnpackCompanion` is accessible by attempting to open a handle with `CreateFileW` [driver_comm.cpp:115-123]().
- `driver::request_action()`: Opens the device handle, executes `DeviceIoControl` with arbitrary input buffers, and manages handle cleanup [driver_comm.cpp:91-101]().
- `driver::fetch_watched_elements()`: Generic template helper that allocates buffer space for bulk data requests (such as process lists or file IDs) and populates caller-supplied arrays [driver_comm.cpp:73-89]().
- `driver::watch_pid()`: Wraps `IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED` using `ProcessDataEx` [driver_comm.cpp:215-226]().

Sources: [driver_comm.cpp:73-123](), [driver_comm.cpp:215-226]()

---

### Version Query and Timeout Handling
Querying the driver version and node count involves a dedicated worker thread pattern to prevent hangs if the kernel driver becomes unresponsive or locks up during heavy I/O operations.

```mermaid
graph TD
    GetVer["driver::get_version()"] --> CreateTh["CreateThread(query_driver_version)"]
    CreateTh --> WaitObj["WaitForSingleObject(hThread, 1000ms)"]
    
    WaitObj -->|WAIT_OBJECT_0| CheckSuccess["Evaluate args.success"]
    WaitObj -->|WAIT_TIMEOUT| TermTh["TerminateThread(hThread)"]
    
    TermTh --> StatusTimeout["Return DriverStatus::DRIVER_NOT_RESPONDING"]
    CheckSuccess -->|OK| StatusOk["Return DriverStatus::DRIVER_OK"]
    CheckSuccess -->|Fail| StatusErr["Return DriverStatus::DRIVER_UNKNOWN"]

    subgraph "driver_comm.cpp Code Space"
    GetVer
    CreateTh
    WaitObj
    TermTh
    end
```
*Figure 2: Version query timeout handling workflow in `driver::get_version()`.*

#### Implementation Details
- `t_driver_version_args`: Context structure passed to the worker thread containing the device handle, output buffer pointers, and node count pointers [driver_comm.cpp:125-132]().
- `query_driver_version()`: Executes `IOCTL_MUNPACK_COMPANION_VERSION` and subsequently `IOCTL_MUNPACK_COMPANION_COUNT_NODES` inside a worker thread [driver_comm.cpp:134-153]().
- Timeout Mechanism: `driver::get_version()` enforces a strict 1000ms threshold (`max_wait`) via `WaitForSingleObject`. If exceeded, the thread is forcefully terminated (`TerminateThread`), and `DriverStatus::DRIVER_NOT_RESPONDING` is returned [driver_comm.cpp:155-185]().

Sources: [driver_comm.cpp:125-185]()

---

# Page: Watched Processes, Files and Respawn Protection

# Watched Processes, Files and Respawn Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver_comm.cpp](driver_comm.cpp)
- [params.h](params.h)

</details>



## Purpose and Scope
This page documents the mechanism by which `mal_unpack` interacts with the `MalUnpackCompanion` kernel driver to track watched processes, manage file associations, enforce respawn protection policies (`/noresp`), and execute driver-assisted process and file operations. 

---

## 1. Data Structures and IOCTL Interface

The communication layer relies on IOCTL codes defined in `driver_comm.cpp` [driver_comm.cpp:27-50] to exchange process and file tracking data with the kernel driver. 

### Core Structures
- `ProcessDataBasic`: Contains only a process identifier (`Pid`) used for basic targeting such as termination [driver_comm.cpp:5-7].
- `ProcessDataEx_v1`: Extended structure containing a process ID and an associated file identifier (`fileId`) [driver_comm.cpp:9-12].
- `ProcessDataEx_v2` (aliased as `ProcessDataEx`): Modern extended structure adding the respawn protection level (`noresp`) [driver_comm.cpp:14-25].

```
+-------------------------------------------------------+
|                 ProcessDataEx_v2                      |
|-------------------------------------------------------|
| ULONG Pid      (Process ID)                           |
| LONGLONG fileId (Associated File ID/Handle reference) |
| ULONG noresp   (Respawn protection configuration)     |
+-------------------------------------------------------+
```

### IOCTL Codes
The driver exposes several control codes under the device path `\\.\MalUnpackCompanion` (`DRIVER_PATH`) [driver_comm.cpp:27-50]:
- `IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED` (`0x801`): Registers a PID, file ID, and respawn level for monitoring.
- `IOCTL_MUNPACK_COMPANION_TERMINATE_WATCHED` (`0x802`): Requests termination of a watched process.
- `IOCTL_MUNPACK_COMPANION_LIST_PROCESSES` (`0x803`): Fetches a list of watched PIDs from the driver.
- `IOCTL_MUNPACK_COMPANION_LIST_FILES` (`0x804`): Fetches a list of watched file IDs from the driver.
- `IOCTL_MUNPACK_COMPANION_DELETE_WATCHED_FILE` (`0x807`): Triggers driver-side deletion of a watched file.

Sources: [driver_comm.cpp:5-50]()

---

## 2. Watched Process and File Management Functions

The usermode wrappers in `driver_comm.cpp` handle device communication, buffer serialization, and error handling for process tracking.

### `watch_pid`
The `driver::watch_pid` function constructs a `ProcessDataEx` structure containing the target process ID, file ID, and respawn protection level, then issues `IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED` via `driver::request_action_on_pid` [driver_comm.cpp:216-226].

### Fetching Watched Elements (`fetch_watched_processes` and `fetch_watched_files`)
Both functions rely on the template helper `driver::fetch_watched_elements`, which opens a handle to `\\\\.\\MalUnpackCompanion`, sends the start PID, and populates the provided buffer with active watched PIDs or file IDs [driver_comm.cpp:73-89, 187-213].

### Terminating Watched Processes (`kill_watched_pid`)
`driver::kill_watched_pid` packs a `ProcessDataBasic` structure with the target PID and sends `IOCTL_MUNPACK_COMPANION_TERMINATE_WATCHED` [driver_comm.cpp:228-230].

```mermaid
graph TD
    subgraph "Usermode (driver_comm.cpp)"
        A["driver::watch_pid"] -->|Invokes| B["driver::request_action_on_pid"]
        C["driver::fetch_watched_processes"] -->|Invokes| D["driver::fetch_watched_elements"]
        E["driver::kill_watched_pid"] -->|Invokes| B
    end
    subgraph "Kernel Driver (MalUnpackCompanion)"
        B -->|IOCTL_ADD_ / IOCTL_TERMINATE_| F["DriverRoutine"]
        D -->|IOCTL_MUNPACK_COMPANION_LIST_PROCESSES| F
    end
    B -->|DeviceIoControl| G["\\\\.\\MalUnpackCompanion"]
    D -->|DeviceIoControl| G
```

Sources: [driver_comm.cpp:73-113, 187-230]()

---

## 3. Driver-Side File Deletion

When dealing with unpacked artifacts or dropped files, `mal_unpack` can delegate file deletion tasks to the kernel driver through `IOCTL_MUNPACK_COMPANION_DELETE_WATCHED_FILE` (`0x807`) [driver_comm.cpp:48-49]. This bypasses user-mode file locks or handle restrictions imposed by running malware samples.

Sources: [driver_comm.cpp:48-49]()

---

## 4. Respawn Protection (`/noresp` Semantics)

Respawn protection controls how strictly the kernel driver restricts child process creation and file dropping originating from watched processes. 

### Semantics Definition (`t_noresp`)
The `t_noresp` enumeration defines the restriction levels available via the `/noresp` command-line parameter (`PARAM_NORESPAWN`) [params.h:27, 42-47]:

| Enum Value | Mode Name | Description |
| :--- | :--- | :--- |
| `0` | `NORESP_NO_RESTRICTION` | No respawn restriction enforced by the driver. |
| `1` | `NORESP_DROPPED_FILES` | Restricts or monitors processes spawned from dropped files. |
| `2` | `NORESP_ALL_FILES` | Restricts arbitrary process respawn globally for watched trees. |

```mermaid
graph TD
    A["User Input /noresp"] -->|Mapped to| B["t_noresp enum"]
    B --> C["NORESP_NO_RESTRICTION (0)"]
    B --> D["NORESP_DROPPED_FILES (1)"]
    B --> E["NORESP_ALL_FILES (2)"]
    C --> F["driver::watch_pid"]
    D --> F
    E --> F
    F -->|Passed in ProcessDataEx.noresp| G["MalUnpackCompanion Driver"]
```

Sources: [params.h:27-47](), [driver_comm.cpp:14-25, 216-226]()

---

# Page: Utility Layer (util/)

# Utility Layer (util/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/file_util.h](util/file_util.h)
- [util/process_util.cpp](util/process_util.cpp)
- [util/process_util.h](util/process_util.h)

</details>



The `util/` directory provides essential low-level helper modules used across the `mal_unpack` engine. These helpers abstract away Win32 API complexities related to process spawning, thread suspension, privilege adjustment, parent-child process topology mapping, NT/DOS path normalization, file identifier resolution, and Restart Manager interactions.

```mermaid
graph TD
    A["Utility Layer util/"] --> B["Process & Path util/process_util.cpp"]
    A --> C["File & RM util/file_util.h"]
    B --> D["create_new_process() util/process_util.cpp:9-60"]
    B --> C_KILL["kill_pid() util/process_util.cpp:111-146"]
    C --> C_RES["delete_or_move_files() util/file_util.h:22"]
```
*Sources: [util/process_util.cpp:9-60](), [util/process_util.cpp:111-146](), [util/file_util.h:22]()*

---

## 4.1 Process and Path Utilities

The process and path utility modules handle OS-level process lifecycles, security tokens, module enumeration, and file path manipulation. `process_util` implements routines to safely launch target binaries under driver supervision (`create_new_process`), query process ancestry (`get_parent_pid`), terminate non-critical or protected processes (`kill_pid`), elevate privileges (`set_debug_privilege`), and map parent-to-child hierarchies (`_map_processes_parent_to_children`) [util/process_util.cpp:9-214, util/process_util.h:11-27]. 

Concurrently, path utilities handle string transformations between DOS, NT, and Win32 path namespaces, ensuring consistent target matching and file tracking throughout the scanner and driver subsystems.

For deep technical details, implementations, and API breakdowns, see [Process and Path Utilities](#4.1).

*Sources: [util/process_util.cpp:9-214](), [util/process_util.h:11-27]*

---

## 4.2 File and Restart Manager Utilities

The file and Restart Manager utilities handle tracking, identification, and cleanup of artifacts generated or locked during unpacking. `file_util` provides helpers to retrieve unique file identifiers via `get_file_id`, translate file IDs back to names via `file_ids_to_names`, and orchestrate deletion or fallback renaming via `delete_or_move_files` [util/file_util.h:16-22]. 

Additionally, `rm_util` interfaces with the Windows Restart Manager API (`RmSessionManager`) to automatically release file locks held by third-party processes, allowing `mal_unpack` to purge or archive unpacked implants and dropped payloads successfully.

For deep technical details, see [File and Restart Manager Utilities](#4.2).

*Sources: [util/file_util.h:16-22]*

---

# Page: Process and Path Utilities

# Process and Path Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/path_util.cpp](util/path_util.cpp)
- [util/path_util.h](util/path_util.h)
- [util/process_util.cpp](util/process_util.cpp)
- [util/process_util.h](util/process_util.h)

</details>



The purpose of this page is to document the utility layer components responsible for process lifecycle management (`process_util`) and path/string manipulation (`path_util`) within `mal_unpack`. These modules encapsulate Windows API interactions for spawning monitored processes, safely terminating malicious or non-responsive trees, elevating thread privileges (such as `SeDebugPrivilege`), enumerating process relationships, and formatting filesystem paths.

---

## Process Utilities (`process_util`)

The process utility module (`util/process_util.cpp`, `util/process_util.h`) provides wrappers around Windows process creation, termination, token adjustment, and process hierarchy traversal. It integrates closely with the kernel driver layer via `driver_comm.h` when respawn protection or driver-assisted monitoring is active.

### Process Spawning and Driver Integration

Processes are spawned using `create_new_process()` and `make_new_process()`. These functions handle command-line construction, creation flags (such as `CREATE_SUSPENDED`), and optional kernel driver registration (`driver::watch_pid`) for respawn protection.

```
+-----------------------------------------------------------------+
|                     Natural Language Space                      |
|                  "Spawn Monitored Target Process"               |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      Code Entity Space                          |
|  - create_new_process() [util/process_util.cpp:9-60]()          |
|  - make_new_process()   [util/process_util.cpp:62-73]()         |
|  - driver::watch_pid()  [driver_comm.h]                         |
+-----------------------------------------------------------------+
```

Sources: `util/process_util.cpp`, `util/process_util.h`

Key behaviors of `create_new_process()`:
1. Checks whether the kernel driver is ready via `driver::is_ready()` [util/process_util.cpp:11]().
2. If the driver is active, `CREATE_SUSPENDED` is automatically enforced to intercept execution before the payload runs [util/process_util.cpp:15-17]().
3. Invokes `CreateProcessA()` with the combined executable path and argument string [util/process_util.cpp:27-38]().
4. If the driver is active, registers the new process ID via `driver::watch_pid(pi.dwProcessId, file_id, noresp)` [util/process_util.cpp:46](). If registration fails, the process is immediately terminated via `kill_pid()` [util/process_util.cpp:50-52]().
5. Resumes the thread if `CREATE_SUSPENDED` was forced by the driver but not originally requested [util/process_util.cpp:56-58]().

### Process Termination and Critical Break-On-Termination

Process termination is managed by `kill_pid()`, which supports both standard usermode termination and kernel-backed termination when the driver is present [util/process_util.cpp:111-146]().

```
+-----------------------------------------------------------------+
|                     Natural Language Space                      |
|                "Terminate Process or Tree (Kill)"               |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      Code Entity Space                          |
|  - kill_pid()             [util/process_util.cpp:111-146]()     |
|  - driver::kill_watched_pid() [driver_comm.h]                   |
|  - TerminateProcess()     [WinAPI]                              |
+-----------------------------------------------------------------+
```

Sources: `util/process_util.cpp`

Implementation details of `kill_pid()`:
- If the driver is active, it delegates termination to `driver::kill_watched_pid(pid)` [util/process_util.cpp:114]().
- Otherwise, opens the target process with `PROCESS_TERMINATE | PROCESS_SET_INFORMATION` (falling back to `PROCESS_TERMINATE`) [util/process_util.cpp:121-124]().
- If `force_non_critical` is set, it attempts to strip critical process status using `NtSetInformationProcess` with `ProcessBreakOnTermination` (`IsCritical = 0`) to prevent bluescreens when killing protected processes [util/process_util.cpp:133-139]().
- Calls `TerminateProcess()` and closes the process handle [util/process_util.cpp:141-144]().

### Privilege Elevation (`SeDebugPrivilege`)

To inspect, open, and manipulate protected processes or system-level handles, `mal_unpack` elevates its thread/process token privileges.

- `set_privilege()`: Modifies a specific privilege state (`SE_PRIVILEGE_ENABLED`) on a provided token handle using `AdjustTokenPrivileges()` [util/process_util.cpp:152-207]().
- `set_debug_privilege()`: Opens the current thread or process token, impersonates self if necessary, and enables `SE_DEBUG_NAME` [util/process_util.cpp:209-214]().

Sources: `util/process_util.cpp`

### Process Relationships and Module Enumeration

The utility layer also offers helpers for querying process ancestry and loaded modules:
- `get_parent_pid()`: Queries `NtQueryInformationProcess` with `ProcessBasicInformation` to extract `InheritedFromUniqueProcessId` for a given PID [util/process_util.cpp:75-109]().
- `_map_processes_parent_to_children()`: Builds parent-child mapping sets across a collection of PIDs [util/process_util.h:21]().
- `get_process_module_path()`, `is_module_in_process()`, and `is_wanted_module()`: Inspect loaded DLLs within target processes using standard PSAPI/Toolhelp routines [util/process_util.h:23-27]().

Sources: `util/process_util.cpp`, `util/process_util.h`

---

## Path Utilities (`path_util`)

The path utility module (`util/path_util.cpp`, `util/path_util.h`) provides lightweight string and path formatting functions used for constructing output directories and extracting filenames from full paths.

```
+-----------------------------------------------------------------+
|                     Natural Language Space                      |
|            "Path Normalization and Directory Creation"          |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      Code Entity Space                          |
|  - make_dir_name()    [util/path_util.cpp:3-13]()               |
|  - get_file_name()    [util/path_util.cpp:15-29]()              |
+-----------------------------------------------------------------+
```

Sources: `util/path_util.cpp`, `util/path_util.h`

### Key Functions

- `make_dir_name()`: Constructs a timestamped directory path string combining a base directory, a prefix string, and a `time_t` timestamp [util/path_util.cpp:3-13]().
- `get_file_name()`: Scans a null-terminated file path string from right to left, locating the final backslash or forward slash and returning a pointer to the base filename component [util/path_util.cpp:15-29]().

Sources: `util/path_util.cpp`, `util/path_util.h`

---

# Page: File and Restart Manager Utilities

# File and Restart Manager Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/file_util.cpp](util/file_util.cpp)
- [util/file_util.h](util/file_util.h)
- [util/rm_util.cpp](util/rm_util.cpp)
- [util/rm_util.h](util/rm_util.h)

</details>



## Purpose and Scope

This page details the file and Restart Manager utility layer implemented in `util/file_util.cpp`, `util/file_util.h`, `util/rm_util.cpp`, and `util/rm_util.h`. These utilities bridge native Windows file system structures (such as NTFS File IDs and volume handles) with high-level unpacking workflows. They enable `mal_unpack` to track dropped files, resolve unique file identifiers back to full device/DOS paths, manage file locks via the Windows Restart Manager API, and safely clean up or move locked samples.

---

## 1. File Utilities (`file_util`)

The `file_util` namespace contains low-level and high-level file manipulation routines built around Windows NT APIs and standard Win32 APIs [util/file_util.h:9-23](). 

### Volume and NT Object Resolution
To translate internal NTFS File IDs back to human-readable paths, the engine requires a volume handle. 
* `get_system_drive()` retrieves the drive letter of the Windows system directory via `GetWindowsDirectoryA` [util/file_util.cpp:12-18]().
* `fetch_volume_handle()` opens a direct handle to a target volume root (e.g., `\??\C:\`) using `NtOpenFile` with `SYNCHRONIZE | FILE_READ_ATTRIBUTES` and case-insensitive object attributes [util/file_util.cpp:20-37]().
* `FetchFileId()` queries `FileInternalInformation` on an open file handle using `ZwQueryInformationFile` to extract the underlying 64-bit NTFS file reference index number (`IndexNumber.QuadPart`) [util/file_util.cpp:59-88]().

### Path and ID Resolution Functions
| Function | Parameters | Description |
| :--- | :--- | :--- |
| `file_util::get_file_path` | `IN const char* file_name` | Opens a file via `CreateFileA` and retrieves its normalized DOS path using `GetFinalPathNameByHandleW`, stripping `\\?\` prefixes if present [util/file_util.cpp:91-114](). |
| `file_util::get_file_id` | `IN const char* img_path` | Opens an image path and wraps `FetchFileId` to return its `ULONGLONG` file ID [util/file_util.cpp:116-129](). |
| `file_util::get_file_path_by_id` | `HANDLE volumeHndl, LONGLONG file_id, LPWSTR file_name_buf, ...` | Uses `OpenFileById` with a `FILE_ID_DESCRIPTOR` structure to open the file via its ID on the volume handle, then resolves its path [util/file_util.cpp:39-57](). |
| `file_util::file_ids_to_names` | `std::set<LONGLONG>& filesIds, std::map<LONGLONG, std::wstring>& names, DWORD name_type` | Iterates a set of file IDs, fetches the system drive volume handle, and populates a map matching file IDs to their resolved wide-string paths [util/file_util.cpp:131-160](). |

Sources: [util/file_util.h:1-23](), [util/file_util.cpp:1-160]()

### File Deletion and Moving (`delete_or_move_files`)
When unpackers encounter files locked by active processes or payloads, standard deletion can fail. `delete_or_move_files` attempts a robust rename-then-delete strategy:
1. It iterates through the provided `names` map containing file IDs and their paths [util/file_util.cpp:171-173]().
2. It constructs a unique destination path by appending a timestamp and a user-supplied suffix using `std::wstringstream` [util/file_util.cpp:177-182]().
3. It calls `MoveFileExW` with `MOVEFILE_WRITE_THROUGH | MOVEFILE_REPLACE_EXISTING` [util/file_util.cpp:183-185]().
4. It immediately attempts `DeleteFileW` on the newly moved path [util/file_util.cpp:186-189]().
5. If deletion or moving succeeds, statistics (`deleted_count`, `moved_count`) are incremented, and successfully deleted entries are pruned from the map [util/file_util.cpp:188-207]().

```cpp
// Example structure returned by delete_or_move_files
typedef struct _delete_results {
    size_t deleted_count;
    size_t moved_count;
} delete_results;
```
[util/file_util.h:11-14]()

Sources: [util/file_util.h:11-23](), [util/file_util.cpp:162-211]()

---

## 2. Restart Manager Utilities (`rm_util`)

The `RmSessionManager` structure encapsulates the Windows Restart Manager API (`rstrtmgr.lib`), which allows `mal_unpack` to query which processes have locks on specific files, gracefully or forcefully shut them down, and optionally restart them [util/rm_util.h:11-99]().

### `RmSessionManager` Lifecycle and Methods

```mermaid
graph TD
    Start["RmSessionManager Instance"] --> Init["init() RmStartSession"]
    Init --> Populate["populate() RmRegisterResources & RmGetList"]
    Populate --> CheckApps{"Affected Apps Found?"}
    CheckApps -- Yes --> Print["printList()"]
    Print --> Shutdown["shutdownApps() RmShutdown / killAllApps"]
    Shutdown --> ModifyFiles["File Deletion / Unpacking Work"]
    ModifyFiles --> Restart["restartApps() RmRestart"]
    CheckApps -- No --> ModifyFiles
    Restart --> Destroy["destroy() RmEndSession"]
    Shutdown --> Destroy
    
    subgraph "Sources"
        S1["util/rm_util.h:11-84"]
        S2["util/rm_util.cpp:7-89"]
    end
```
Sources: [util/rm_util.h:11-84](), [util/rm_util.cpp:7-89]()

* `init()`: Initializes a Restart Manager session via `RmStartSession`, storing the session handle and session key [util/rm_util.h:23-33]().
* `populate()`: Registers target file paths with `RmRegisterResources` and retrieves the list of affected applications via `RmGetList`, dynamically resizing the `RM_PROCESS_INFO` buffer if `ERROR_MORE_DATA` is returned [util/rm_util.cpp:7-76]().
* `shutdownApps()`: Invokes `RmShutdown` with `RmForceShutdown`. If the API fails, it falls back to `killAllApps()` which iterates through affected application PIDs and terminates them using `kill_pid()` [util/rm_util.h:47-62](), [util/rm_util.cpp:79-89]().
* `restartApps()`: Calls `RmRestart` to attempt restarting applications that were shut down by the session [util/rm_util.h:66-73]().
* `destroy()`: Frees allocated `rgAffectedApps` arrays and ends the session via `RmEndSession` [util/rm_util.h:75-84]().

Sources: [util/rm_util.h:11-99](), [util/rm_util.cpp:1-89]()

---

## 3. Architectural Interaction

The following diagram bridges the natural language concepts of file identification and lock resolution to the exact classes and functions in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["NTFS File ID"] --> B["System Volume Handle"]
        B --> C["Locked File Path"]
        C --> D["Blocking Process"]
    end

    subgraph "Code Entity Space"
        A2["LONGLONG file_id"] -->|file_util::file_ids_to_names| B2["fetch_volume_handle()"]
        B2 -->|OpenFileById / GetFinalPathNameByHandleW| C2["std::wstring file_name"]
        C2 -->|RmSessionManager::populate| D2["RM_PROCESS_INFO / RmGetList"]
        D2 -->|RmSessionManager::shutdownApps| E2["kill_pid() / RmForceShutdown"]
    end

    subgraph "Sources"
        S3["util/file_util.cpp:20-160"]
        S4["util/rm_util.cpp:7-89"]
    end
```
Sources: [util/file_util.cpp:20-160](), [util/rm_util.cpp:7-89]()

---

# Page: Build, Packaging and CI

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [logo/favicon.ico](logo/favicon.ico)
- [mal_unpack_res.rc](mal_unpack_res.rc)

</details>



## Overview and Scope

This page provides a high-level overview of the build system, continuous integration (CI), packaging configurations, application manifests, and resource definitions for `mal_unpack`. The project uses CMake as its cross-platform build configuration system and integrates multiple Git submodules (such as PE-sieve and ParamKit) to construct the final dynamic unpacking executable [CMakeLists.txt:1-122](). Automated building, matrix testing, and artifact packaging are managed via AppVeyor CI [.appveyor.yml:1-49]().

As a parent page, this section outlines the broad architecture of the build and packaging pipelines. For granular details regarding compiler-specific flags, CTest integration, static vs. dynamic PE-sieve linking options, `.gitignore` rules, or version macro definitions and resource script compilation, please consult the child pages:
- [CMake Build and AppVeyor CI](#5.1)
- [Versioning, Resources and Manifest](#5.2)

Sources: [CMakeLists.txt:1-122](), [.appveyor.yml:1-49]()

---

## Build System and Continuous Integration Overview

The build pipeline relies on `CMakeLists.txt` to configure target executables, manage third-party libraries via submodules, apply appropriate compiler flags (such as static runtime `/MT` for MSVC), and register testing via CTest [CMakeLists.txt:5-130](). The repository uses Git submodules for `pe-sieve` and `paramkit`, which are embedded and built alongside the primary `mal_unpack` binary [CMakeLists.txt:10-18]().

Continuous integration is handled by AppVeyor, which builds matrix configurations across different architectures (`x64` and `x86`) and build configurations (`Release` and `Debug`) [.appveyor.yml:1-27](). The CI script initializes submodules, executes CMake generation, compiles the targets, runs regression testing via CTest, and publishes packaged artifacts [.appveyor.yml:11-48]().

For detailed coverage of build targets, PE-sieve link modes (`STATIC` vs `DLL`), compiler definitions, and AppVeyor matrix setups, see [CMake Build and AppVeyor CI](#5.1).

```mermaid
graph TD
    subgraph "Build System Space"
        CMake["CMakeLists.txt"] --> SubModules["Submodules: pe-sieve & paramkit"]
        CMake --> Executable["Target: mal_unpack"]
        CMake --> Testing["CTest TestRuns"]
    end

    subgraph "CI Pipeline Space"
        AppVeyor[".appveyor.yml"] --> Matrix["Matrix: x64/x86, Release/Debug"]
        Matrix --> BuildStep["cmake --build --target install"]
        BuildStep --> TestStep["ctest -V"]
    end

    Executable -. compiled by .-> BuildStep
    Testing -. validated by .-> TestStep
```
*Diagram 1: Relationship between the CMake build architecture and the AppVeyor CI pipeline execution.*

Sources: [CMakeLists.txt:1-130](), [.appveyor.yml:1-48]()

---

## Versioning, Resources and Application Manifests

Metadata, application icons, and execution privilege requirements are embedded into `mal_unpack` via Windows resource scripts and manifests [mal_unpack_res.rc:1-46](). The resource file `mal_unpack_res.rc` aggregates version strings and copyright notices defined in header macros, attaches the primary icon asset (`favicon.ico`), and binds the application manifest [mal_unpack_res.rc:1-45]().

The application manifest (`mal_unpack.manifest`) specifies process execution requirements (such as administrator execution levels needed for kernel driver communication or process manipulation), while version blocks ensure binaries are properly stamped for distribution and telemetry.

For detailed breakdowns of version macros, resource compiler setups, icon embedding, and manifest privilege levels, see [Versioning, Resources and Manifest](#5.2).

```mermaid
graph TD
    subgraph "Resource Definition Space"
        VerHeader["mal_unpack_ver.h"] --> RCFile["mal_unpack_res.rc"]
        Manifest["mal_unpack.manifest"] --> RCFile
        Icon["logo/favicon.ico"] --> RCFile
    end

    subgraph "Target Packaging Space"
        RCFile --> Binary["mal_unpack.exe"]
    end

    RCFile -. compiled into .-> Binary
```
*Diagram 2: Integration flow of resource headers, manifests, and icons into the final executable resource structure.*

Sources: [mal_unpack_res.rc:1-46]()

---

## Child Pages

- [CMake Build and AppVeyor CI](#5.1) — Covers CMake targets, PE-sieve link modes, MSVC/GNU compiler flags, CTest configurations, and AppVeyor CI matrix jobs.
- [Versioning, Resources and Manifest](#5.2) — Covers version macros (`mal_unpack_ver.h`), resource blocks (`mal_unpack_res.rc`), icon assets, and application manifest privileges.

---

# Page: CMake Build and AppVeyor CI

# CMake Build and AppVeyor CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)

</details>



### Purpose and Scope
This page documents the build system configuration, compilation workflows, test automation via CTest, and continuous integration (CI) pipelines used for `mal_unpack`. It details the CMake targets, submodule linkages (`pe-sieve` and `paramkit`), MSVC and GNU compiler toolchain flags, AppVeyor build matrices, and artifact generation rules.

---

## 1. CMake Build Configuration and Targets

The project is governed by `CMakeLists.txt`, requiring a minimum CMake version of `3.12.4` [CMakeLists.txt:1-1]. It defines the primary project target `mal_unpack` [CMakeLists.txt:4-4] as an executable [CMakeLists.txt:85-86] and configures submodules as local library dependencies [CMakeLists.txt:56-74].

### Submodule Integration and Link Modes
`mal_unpack` integrates two core submodules located in the repository root:
1. `pe-sieve`: Handles memory scanning, PE header analysis, and process dumping.
2. `paramkit`: Manages command-line parameter parsing and configuration structures.

The build system supports configurable linkage for `pe-sieve` via the `MU_PESIEVE_LINK_MODE` cache variable, which accepts either `STATIC` or `DLL` [CMakeLists.txt:59-72]:

| Parameter / Variable | Values / Default | Description |
| :--- | :--- | :--- |
| `MU_BUILD_TESTING` | `ON` (default) [CMakeLists.txt:5-5] | Enables CTest integration and automated smoke tests. |
| `MU_PESIEVE_LINK_MODE` | `STATIC` (default), `DLL` [CMakeLists.txt:59-60] | Controls whether `pe-sieve` is linked statically or dynamically. |
| `PESIEVE_BUILD_MODE` | Internal (`STATIC` / `DLL`) [CMakeLists.txt:69-71] | Propagates link mode decisions down to the `pe-sieve` subdirectory build script. |

### Linked System Libraries
The executable links against several standard Windows libraries required for process enumeration, image processing, NT internal API resolution, and file recovery [CMakeLists.txt:77-83]:
* `psapi.lib`: Process Status API helpers.
* `ntdll.lib`: Low-level NT system service dispatching.
* `shlwapi`: Shell Lightweight Utility APIs.
* `imagehlp`: Image Help Library for PE verification.
* `rstrtmgr`: Restart Manager API for unlocking files held by other processes during cleanup.

```mermaid
graph TD
    subgraph "Code Entity Space: CMake Build Architecture"
        A["CMakeLists.txt"] --> B["add_executable(mal_unpack)"]
        B --> C["pe-sieve (submodule)"]
        B --> D["paramkit (submodule)"]
        B --> E["System Libraries (psapi, ntdll, shlwapi, imagehlp, rstrtmgr)"]
        
        style A fill:#fff,stroke:#333,stroke-width:2px
        style B fill:#fff,stroke:#333,stroke-width:2px
        style C fill:#fff,stroke:#333,stroke-width:2px
        style D fill:#fff,stroke:#333,stroke-width:2px
        style E fill:#fff,stroke:#333,stroke-width:2px
    end
```
*Sources: [CMakeLists.txt:1-131]*

---

## 2. Compiler-Specific Flags and Toolchains

`mal_unpack` defines toolchain-specific configurations depending on whether it is compiled using Microsoft Visual Studio (MSVC) or GNU/MinGW.

### MSVC Toolchain Configurations
When compiling under MSVC, Release builds append the static runtime flag `/MT` to `CMAKE_CXX_FLAGS_RELEASE` [CMakeLists.txt:7-7] to ensure the executable does not depend on external Visual C++ redistributable DLLs (`VCRUNTIME*.DLL`). Additionally, default manifest generation is disabled via target link options [CMakeLists.txt:88-90]:
```cmake
if(CMAKE_CXX_COMPILER_ID MATCHES "MSVC")
	target_link_options( ${PROJECT_NAME} PRIVATE "/MANIFEST:NO")
endif()
```

### GNU/MinGW Toolchain Configurations
When cross-compiling or building under GNU, the build script configures resource compilation rules for `.rc` files using windres, enforces permissive C++ parsing, targets Windows Vista (`_WIN32_WINNT=1536`), and provides an option for fully static linking [CMakeLists.txt:92-115]:
* `-fpermissive`: Downgrades certain strict compliance errors to warnings.
* `_WIN32_WINNT=1536` (`0x600`): Sets minimum OS support to Windows Vista [CMakeLists.txt:104-106].
* `-static`, `-static-libgcc`, `-static-libstdc++`: Applied when `LINK_STATICALLY` is enabled [CMakeLists.txt:108-114].

*Sources: [CMakeLists.txt:7-115]*

---

## 3. Testing and CTest Integration

If `MU_BUILD_TESTING` is set to `ON`, CMake enables testing capabilities via `enable_testing()` and registers a smoke test named `TestRuns` [CMakeLists.txt:124-130]:

```cmake
if(MU_BUILD_TESTING)
	enable_testing()

	# 0) does the application run?
	add_test ( TestRuns ${CMAKE_INSTALL_PREFIX}\\${PROJECT_NAME} --help )
	set_tests_properties(TestRuns PROPERTIES PASS_REGULAR_EXPRESSION "PE-sieve")
endif()
```
This test invokes the compiled binary with the `--help` flag and asserts that the output contains the string `"PE-sieve"`, confirming that the executable launches correctly and links properly with its dependencies [CMakeLists.txt:127-130].

*Sources: [CMakeLists.txt:124-130]*

---

## 4. AppVeyor CI Matrix, Build Steps, and Artifacts

Continuous integration is managed through `.appveyor.yml`. The configuration specifies a Visual Studio 2015 environment on an `x64` host platform, limited to the `master` branch [.appveyor.yml:1-9].

### Build Matrix and Environment Variables
The CI pipeline defines an environment matrix alternating between 64-bit (`env_arch: "x64"`) and 32-bit (`env_arch: "x86"`) targets, across both `Release` and `Debug` configurations [.appveyor.yml:18-26]:

```yaml
configuration:
  - Release
  - Debug
  
environment:
  artifactName: $(APPVEYOR_PROJECT_NAME)-$(APPVEYOR_REPO_COMMIT)
  matrix:
    - env_arch: "x64"
    - env_arch: "x86"
```

### CI Pipeline Workflow
The AppVeyor build pipeline executes through discrete lifecycle stages:

1. **`install`**: Initializes and updates Git submodules recursively and adds CMake to the system `PATH` [.appveyor.yml:11-13].
2. **`before_build`**: Creates a `build` directory, invokes CMake with architecture-specific flags (`-A x64` for 64-bit builds or default generator for x86), and sets `CMAKE_INSTALL_PREFIX` to point to the commit-specific workspace path [.appveyor.yml:28-35].
3. **`build_script`**: Builds the installation target using `cmake --build . --config %CONFIGURATION% --target install` [.appveyor.yml:37-39].
4. **`after_build`**: Collects built binaries and resources into a dedicated artifact directory named after the project and commit hash [.appveyor.yml:40-43].
5. **`test_script`**: Executes the test suite verbosely using `ctest -V` [.appveyor.yml:44-45].
6. **`artifacts`**: Publishes the contents of `build\%artifactName%` as downloadable CI build artifacts [.appveyor.yml:47-49].

```mermaid
graph TD
    subgraph "Code Entity Space: AppVeyor CI Workflow"
        I[".appveyor.yml install"] --> BB[".appveyor.yml before_build"]
        BB --> BS[".appveyor.yml build_script"]
        BS --> AB[".appveyor.yml after_build"]
        AB --> TS[".appveyor.yml test_script"]
        TS --> ART[".appveyor.yml artifacts"]
        
        style I fill:#fff,stroke:#333,stroke-width:2px
        style BB fill:#fff,stroke:#333,stroke-width:2px
        style BS fill:#fff,stroke:#333,stroke-width:2px
        style AB fill:#fff,stroke:#333,stroke-width:2px
        style TS fill:#fff,stroke:#333,stroke-width:2px
        style ART fill:#fff,stroke:#333,stroke-width:2px
    end
```
*Sources: [.appveyor.yml:1-49]*

---

## 5. Repository Hygiene (.gitignore)

The repository `.gitignore` file prevents temporary build products, resource compiler outputs, and editor backup files from being tracked by Git [.gitignore:1-4]:

| Pattern | Description |
| :--- | :--- |
| `RC*` | Temporary resource compiler scratch files [.gitignore:1-1]. |
| `*.aps` | Visual Studio Binary Resource file cache [.gitignore:2-2]. |
| `*.bak` | Backup files generated by editors or build scripts [.gitignore:3-3]. |

*Sources: [.gitignore:1-4]*

---

# Page: Versioning, Resources and Manifest

# Versioning, Resources and Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [logo/favicon.ico](logo/favicon.ico)
- [logo/logo.png](logo/logo.png)
- [mal_unpack.manifest](mal_unpack.manifest)
- [mal_unpack_res.rc](mal_unpack_res.rc)
- [mal_unpack_ver.h](mal_unpack_ver.h)

</details>



This page details the metadata, version definitions, runtime manifest configurations, and binary resources embedded within `mal_unpack.exe`. It covers the version macro definitions in `mal_unpack_ver.h`, the security and DLL binding parameters in `mal_unpack.manifest`, and the resource script `mal_unpack_res.rc` which bundles application metadata, the icon assets, and the manifest into the final portable executable.

---

## 1. Version Macros (`mal_unpack_ver.h`)

The versioning schema for `mal_unpack` is centrally maintained through preprocessor definitions in `mal_unpack_ver.h`. These macros define the major, minor, micro, and patch version numbers, alongside a unified version string representation [mal_unpack_ver.h:1-8]().

```cpp
#define MALUNP_MAJOR_VERSION 1
#define MALUNP_MINOR_VERSION 0
#define MALUNP_MICRO_VERSION 0
#define MALUNP_PATCH_VERSION 1

#define MALUNP_VERSION_STR	"1.0.0.1"
```

These macros are consumed directly by the Windows resource compilation script (`mal_unpack_res.rc`) to populate the file version and product version resource blocks [mal_unpack_res.rc:1-27]().

Sources: `mal_unpack_ver.h` [mal_unpack_ver.h:1-8]()

---

## 2. Application Manifest and Privileges (`mal_unpack.manifest`)

The application manifest (`mal_unpack.manifest`) is an XML document that declares assembly identity, dependent common controls, explicit system DLL load paths, and the required execution privilege level [mal_unpack.manifest:1-26]().

### Security and Execution Level
The manifest explicitly specifies that the executable runs under the invoking user's privilege level (`asInvoker`) without requesting automatic UI elevation (`uiAccess="false"`) [mal_unpack.manifest:19-25](). This ensures that `mal_unpack` inherits the access token of the shell or user running it, relying on explicit user-controlled elevation or pre-configured debugging privileges rather than forcing a UAC prompt.

```xml
<trustInfo xmlns="urn:schemas-microsoft-com:asm.v3">
    <security>
        <requestedPrivileges>
            <requestedExecutionLevel level="asInvoker" uiAccess="false"></requestedExecutionLevel>
        </requestedPrivileges>
    </security>
</trustInfo>
```

### Explicit System DLL Bindings
To ensure reliable resolution of dependent OS libraries and debugging utilities, the manifest enforces that system DLLs are loaded directly from `%SystemRoot%\System32\` [mal_unpack.manifest:10-18](). This mitigates DLL hijacking vectors and guarantees deterministic behavior when loading tracing, image helper, restart manager, and cryptography APIs:

* `tdh.dll` [mal_unpack.manifest:10]()
* `imagehlp.dll` [mal_unpack.manifest:11]()
* `dbghelp.dll` [mal_unpack.manifest:12]()
* `USERENV.dll` [mal_unpack.manifest:13]()
* `VERSION.dll` [mal_unpack.manifest:14]()
* `oleaut32.dll` [mal_unpack.manifest:15]()
* `bcrypt.dll` [mal_unpack.manifest:16]()
* `bcryptprimitives.dll` [mal_unpack.manifest:17]()
* `RstrtMgr.dll` [mal_unpack.manifest:18]()

Sources: `mal_unpack.manifest` [mal_unpack.manifest:1-26]()

---

## 3. Resource Script and Asset Bundling (`mal_unpack_res.rc`)

The resource script `mal_unpack_res.rc` aggregates the version definitions, application manifest, and icon graphics into compiled binary resources [mal_unpack_res.rc:1-53]().

```mermaid
graph TD
  subgraph "Source Entity Space"
    A["mal_unpack_ver.h"] -->|Defines Version Integers| C["mal_unpack_res.rc"]
    B["mal_unpack.manifest"] -->|Embeds via RT_MANIFEST| C
    D["logo/favicon.ico"] -->|Embeds via ICON| C
  end
  subgraph "Build System Space"
    C -->|RC Compiler| E["mal_unpack.res"]
    E -->|MSVC Linker| F["mal_unpack.exe"]
  end
```
*Sources: `mal_unpack_res.rc` [mal_unpack_res.rc:1-53](), `mal_unpack_ver.h` [mal_unpack_ver.h:1-8](), `mal_unpack.manifest` [mal_unpack.manifest:1-26]()*

### Resource Components

1. **Application Manifest Binding**:
   The manifest file is linked as a side-by-side assembly resource using the standard resource identifier `CREATEPROCESS_MANIFEST_RESOURCE_ID` [mal_unpack_res.rc:9]():
   ```rc
   CREATEPROCESS_MANIFEST_RESOURCE_ID RT_MANIFEST "mal_unpack.manifest"
   ```

2. **Version Information Block**:
   Metadata such as company name, internal file description, legal copyright, and product version strings are mapped using `MALUNP_MAJOR_VERSION`, `MALUNP_MINOR_VERSION`, `MALUNP_MICRO_VERSION`, and `MALUNP_PATCH_VERSION` [mal_unpack_res.rc:16-27](). Debug/Prerelease flags (`VER_FILEFLAGSMASK`, `VER_FILEFLAGS`) are conditionally compiled depending on the `DEBUG` preprocessor state [mal_unpack_res.rc:29-34]():
   ```rc
   #define VER_FILEVERSION MALUNP_MAJOR_VERSION,MALUNP_MINOR_VERSION,MALUNP_MICRO_VERSION,MALUNP_PATCH_VERSION
   #define VER_PRODUCTVERSION_STR MALUNP_VERSION_STR
   #include "common.ver"
   ```

3. **Application Icon**:
   The low-ID icon asset `IDI_ICON1` is bound to the favicon source file `logo/favicon.ico` [mal_unpack_res.rc:43-45]() to ensure consistent branding across Windows Explorer and taskbar views:
   ```rc
   IDI_ICON1 ICON "logo/favicon.ico"
   ```

---

## 4. Loader and Privilege Architecture

```mermaid
graph TD
  subgraph "mal_unpack.manifest Space"
    A["requestedExecutionLevel level=asInvoker"] -->|Inherits Token| B["Parent Process Token"]
    C["loadFrom=%SystemRoot%\\System32\\"] -->|Validates Paths for| D["RstrtMgr.dll dbghelp.dll bcrypt.dll"]
  end
  subgraph "mal_unpack_res.rc Space"
    E["IDI_ICON1 ICON"] -->|Bundles Asset| F["mal_unpack.exe Visual Identity"]
    G["RT_MANIFEST"] -->|Embeds Config| F
  end
```
*Sources: `mal_unpack.manifest` [mal_unpack.manifest:10-25](), `mal_unpack_res.rc` [mal_unpack_res.rc:9-45]()*

Sources: `mal_unpack_res.rc` [mal_unpack_res.rc:1-53](), `mal_unpack.manifest` [mal_unpack.manifest:1-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [driver_comm.cpp](driver_comm.cpp)
- [params.h](params.h)
- [unpack_scanner.cpp](unpack_scanner.cpp)

</details>



## Purpose and Scope
This page provides precise technical definitions for key domain concepts, command-line parameters, configuration options, data structures, and kernel driver interactions implemented across the `mal_unpack` codebase. Each entry details its role in the dynamic unpacking workflow and points directly to the relevant code entities and configuration switches.

---

## Term Definitions

### PE-sieve
The core inspection engine integrated into `mal_unpack` as a dependency. It performs memory analysis on target processes to detect anomalies such as hollowed processes, injected PEs, inline hooks, and shellcodes. Within `mal_unpack`, PE-sieve is invoked iteratively via `PESieve_scan()` inside `unpack_scanner.cpp` [unpack_scanner.cpp:42-52]().

Sources: `[unpack_scanner.cpp:42-52]()`, `[README.md:17-17]()`

### Implants
Malicious payloads (PE files or DLLs) injected, unpacked, or mapped into target process memory space by the packed sample. When `pesieve_scan()` identifies a suspicious process state (`report.suspicious`), `mal_unpack` records an unpacked detection and optionally terminates the process [unpack_scanner.cpp:45-77]().

Sources: `[unpack_scanner.cpp:45-77]()`, `[README.md:19-19]()`

### Shellcode Scan Modes
Scanning configurations designed to detect raw shellcode execution patterns within memory regions rather than standard PE headers. Activated via the `/shellc` command-line flag (`PARAM_SHELLCODE`), it maps to PE-sieve's shellcode detection routines [params.h:20-20]().

Sources: `[params.h:20-20]()`, `[README.md:33-33]()`

### Reflection
A mechanism that creates a process clone/reflection (`PARAM_REFLECTION`, `[params.h:204-206]()`) prior to scanning (`unp_args.pesieve_args.make_reflection`, `[unpack_scanner.cpp:22-22]()`). Process reflection allows inspection tools to read otherwise inaccessible memory pages or analyze high-contention memory spaces safely without locking the live malware execution threads.

Sources: `[params.h:204-206]()`, `[unpack_scanner.cpp:22-22]()`, `[params.h:86-88]()`

### imprec (Import Reconstruction)
Import Table reconstruction configuration (`PARAM_IMP`, `[params.h:32-32]()`). It determines how `mal_unpack` and PE-sieve recover damaged, erased, or partially obfuscated Import Address Tables (IATs) of dumped payloads. Modes range from automatic detection (`PE_IMPREC_AUTO`) to aggressive block rebuilding (`PE_IMPREC_REBUILD2`) [params.h:93-110]().

Sources: `[params.h:32-32]`, `[params.h:93-110]()`

### Trigger
Termination trigger rules defined by `t_term_trigger` (`[params.h:36-40]()`). It dictates whether the unpacker engine terminates immediately upon the first discovered implant (`TRIG_ANY`, value `1`) or runs until the specified timeout expires (`TRIG_TIMEOUT`, value `0`) [params.h:36-40](), [README.md:35-35]().

Sources: `[params.h:36-40]`, `[README.md:35-35]()`

### Dropped Files
Files created, modified, or written to disk by monitored processes during the malware execution lifecycle. `mal_unpack` collects dropped file IDs (`allDroppedFiles`) via kernel driver notifications (`driver::fetch_watched_files`) and cleans them up using Restart Manager (`RmSessionManager`) and usermode deletion logic [unpack_scanner.cpp:127-140](), [unpack_scanner.cpp:172-184]().

Sources: `[unpack_scanner.cpp:127-140]`, `[unpack_scanner.cpp:172-184]`, `[driver_comm.cpp:201-213]()`

### MalUnpackCompanion
The companion kernel driver (`DRIVER_PATH` defined as `\\.\MalUnpackCompanion`, `[driver_comm.cpp:27-27]`) that assists `mal_unpack` in monitoring child processes, tracking file creations, and enforcing respawn protections [README.md:42-42](), [driver_comm.cpp:27-51]().

Sources: `[driver_comm.cpp:27-51]`, `[README.md:42-42]()`

### Respawn Protection
A security feature implemented via the `/noresp` parameter (`PARAM_NORESPAWN`, `[params.h:27-27]()`) and `t_noresp` enumeration (`[params.h:43-47]()`). It instructs the `MalUnpackCompanion` driver to restrict or terminate respawned child processes and file modifications across different strictness levels: `NORESP_NO_RESTRICTION` (`0`), `NORESP_DROPPED_FILES` (`1`), and `NORESP_ALL_FILES` (`2`) [params.h:43-47](), [driver_comm.cpp:14-18]().

Sources: `[params.h:27-27]`, `[params.h:43-47]`, `[driver_comm.cpp:14-18]()`

---

## Architecture-to-Code Mapping Diagrams

### Concept to Code Mapping: Scanning and Reflection

```mermaid
graph TD
    A["UserCommand"] -->|"/refl"| B["UnpackParams::UnpackParams"]
    B -->|Sets flag| C["UnpackScanner::t_unp_params"]
    C -->|Passes args| D["pesieve_scan"]
    D -->|Calls| E["PESieve_scan"]
    E -->|Reports| F["ScanStats"]

    subgraph "Code Entities"
        B
        C
        D
        E
        F
    end
```
Sources: `[params.h:181-206]()`, `[unpack_scanner.cpp:16-30]`, `[unpack_scanner.cpp:42-52]()`

### Driver IOCTL Interaction and Respawn Protection Flow

```mermaid
graph TD
    A["PARAM_NORESPAWN"] -->|Configures| B["t_noresp"]
    B -->|Passed to| C["driver::watch_pid"]
    C -->|Populates struct| D["ProcessDataEx_v2"]
    D -->|DeviceIoControl| E["IOCTL_MUNPACK_COMPANION_ADD_TO_WATCHED"]
    E -->|Enforces in kernel| F["MalUnpackCompanion"]

    subgraph "Code Entities"
        B
        C
        D
        E
    end
```
Sources: `[params.h:43-47]()`, `[driver_comm.cpp:216-226]()`, `[driver_comm.cpp:14-18]()`, `[driver_comm.cpp:33-35]()`