<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · page 1 Overview · fetched 2026-11-16 -->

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

