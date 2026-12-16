<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · extra page Process Tree Target Collection · fetched 2026-11-16 -->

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

