<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · page 4 Utility Layer (util/) · fetched 2026-11-16 -->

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

