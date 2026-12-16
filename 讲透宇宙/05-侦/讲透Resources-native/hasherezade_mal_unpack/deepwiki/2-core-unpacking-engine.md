<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · page 2 Core Unpacking Engine · fetched 2026-11-16 -->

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

