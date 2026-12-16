<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mobdevim/TODOs](mobdevim/TODOs)
- [mobdevim/main.m](mobdevim/main.m)

</details>



`mobdevim` (Mobile Device Improved) is a command-line interface (CLI) wrapper built on top of Apple's private `MobileDevice` framework [README.md:1-3]. It provides developers and security researchers with utilities to interact with iOS devices connected over USB or Wi-Fi, handling operations ranging from application lifecycle management and sandbox file transfer to process inspection, debugging, and diagnostics.

```mermaid
graph TD
    User["User CLI Input"] --> Main["mobdevim/main.m"]
    Main --> Discovery["AMDCreateDeviceList / AMDeviceConnect"]
    Discovery --> Session["AMDeviceStartSession / AMDeviceValidatePairing"]
    Session --> Dispatch["actionFunc (Callback Table)"]
    Dispatch --> Services["MobileDevice Services & Instruments"]

    style User fill:none,stroke:#000,stroke-width:2px
    style Main fill:none,stroke:#000,stroke-width:2px
    style Discovery fill:none,stroke:#000,stroke-width:2px
    style Session fill:none,stroke:#000,stroke-width:2px
    style Dispatch fill:none,stroke:#000,stroke-width:2px
    style Services fill:none,stroke:#000,stroke-width:2px
```
Sources: [mobdevim/main.m:48-138](), [README.md:1-3]()

## Repository Layout and Core Concepts

The codebase is organized as a monolithic Objective-C command-line tool. Execution begins in `mobdevim/main.m`, which parses command-line arguments using standard option structures, queries attached hardware, establishes secure sessions, and dispatches specific tasks via function pointers (`actionFunc`) [mobdevim/main.m:48-138]. 

Key functional domains include:
* **Device Connection & Lifecycle**: Enumerating devices using `AMDCreateDeviceList`, managing USB and Wi-Fi interface preferences, pairing validation, and teardown via destructor hooks [mobdevim/main.m:148-212].
* **Application & Process Management**: Installing, uninstalling, listing apps, launching executables, and communicating with the `com.apple.instruments.remoteserver` subsystem [README.md:50-120].
* **Diagnostics & Filesystem**: Retrieving crash logs, mounting Developer Disk Images (DDI), simulating locations, and traversing application sandboxes (`yoink`/`send`) [README.md:42-114].

Sources: [mobdevim/main.m:48-212](), [README.md:22-133]()

## Child Pages

This wiki is partitioned into detailed child pages covering specific subsystems of the codebase:

- **[Getting Started and CLI Usage](#1.1)** — Covers building the project with Xcode, installing the binary to `/usr/local/bin`, a full reference of CLI flags (`-F`, `-f`, `-g`, `-l`, `-i`, `-o`, etc.), supported environment variables (`DSCOLOR`, `DSDEBUG`, `DSPLIST`, `OS_ACTIVITY_DT_MODE`), and man page output generation.
- **[Build System and Project Configuration](#1.2)** — Details the Xcode project structure, build schemes (`mobdevim`, `distribute`), code signing entitlements, build scripts, process/makefile configurations, and `.gitignore` rules.

Sources: [README.md:10-17](), [README.md:125-132]()

---

