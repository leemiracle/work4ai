<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · page 3 Kernel Driver Integration · fetched 2026-11-16 -->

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

