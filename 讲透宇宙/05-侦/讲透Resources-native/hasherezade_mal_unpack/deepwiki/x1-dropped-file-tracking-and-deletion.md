<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · extra page Dropped File Tracking and Deletion · fetched 2026-11-16 -->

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

