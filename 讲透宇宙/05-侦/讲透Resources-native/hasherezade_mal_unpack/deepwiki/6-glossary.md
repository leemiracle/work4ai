<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · page 6 Glossary · fetched 2026-11-16 -->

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