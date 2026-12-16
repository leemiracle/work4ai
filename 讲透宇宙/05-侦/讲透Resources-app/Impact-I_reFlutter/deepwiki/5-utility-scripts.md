<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 5 Utility Scripts · fetched 2026-11-16 -->

# Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/REFLUTTER](scripts/REFLUTTER)
- [scripts/build-engine](scripts/build-engine)
- [scripts/gen_enginehash.py](scripts/gen_enginehash.py)
- [scripts/requirements.txt](scripts/requirements.txt)

</details>



This page provides an overview of the collection of helper scripts located in the `scripts/` directory. These tools automate the complex processes of Flutter engine hash resolution, artifact downloading, and the full compilation lifecycle of modified engines.

The scripts serve as the bridge between the high-level reFlutter Python package and the low-level Flutter/Dart source code modifications required for reverse engineering.

## Overview of Script Collection

The `scripts/` directory contains both shell and Python utilities categorized into two primary functional areas:

| Script | Category | Primary Function |
|:-------|:---------|:-----------------|
| `gen_enginehash.py` | [Engine Hash Management Scripts](#5.1) | Scrapes Flutter releases to map versions to engine commits and snapshot hashes. |
| `gen_enginehash.sh` | [Engine Hash Management Scripts](#5.1) | Resolves engine commits using local git history. |
| `get_snapshot_hash.py` | [Engine Hash Management Scripts](#5.1) | Standalone tool to extract snapshot hashes from `gen_snapshot` or `libapp.so`. |
| `get_flutter_engine.py` | [Engine Hash Management Scripts](#5.1) | Downloads specific engine artifacts from Google storage. |
| `build-engine` | [Build Scripts](#5.2) | Orchestrates the full compilation of patched engines on macOS. |

Sources: [scripts/gen_enginehash.py:1-23](), [scripts/build-engine:1-5]()

## System Context Diagram

The following diagram illustrates how these scripts interact with external Flutter infrastructure and internal reFlutter data files to enable engine patching.

**Script Data Flow and Infrastructure Interaction**
```mermaid
graph TD
    subgraph "External Infrastructure"
        GS["Google Storage (Flutter Infra)"]
        GH["GitHub (Flutter Engine Repo)"]
    end

    subgraph "scripts/ Utility Space"
        GEH["gen_enginehash.py"]
        GSH["get_snapshot_hash.py"]
        BE["build-engine (Bash)"]
    end

    subgraph "Data & Configuration"
        EH_CSV["enginehash.csv"]
        SNAP_H["SNAPSHOT_HASH (file)"]
    end

    GS -->|"Fetch release JSON"| GEH
    GEH -->|"Extract via ELFF"| GSH
    GSH -->|"Update"| EH_CSV
    
    SNAP_H -->|"Read Version"| BE
    EH_CSV -->|"Lookup Commit"| BE
    GH -->|"Clone/Patch Source"| BE
    BE -->|"Output"| BIN["libflutter.so / Flutter.framework"]
```
Sources: [scripts/gen_enginehash.py:17-22](), [scripts/build-engine:3-44](), [scripts/gen_enginehash.py:36-48]()

## Engine Hash Management

The framework relies on a precise mapping between Flutter SDK versions, their underlying Engine Git commits, and the `Snapshot_Hash` (a unique identifier in the Dart VM). The scripts in this category automate the maintenance of `scripts/enginehash.csv`.

*   **`gen_enginehash.py`**: This script fetches the global Flutter release manifest [scripts/gen_enginehash.py:17-19](), iterates through versions, and uses the `elff` utility [scripts/gen_enginehash.py:14-15]() to extract hashes from downloaded artifacts.
*   **`get_snapshot_hash.py`**: A specialized utility that targets the `gen_snapshot` binary or `libapp.so` to retrieve the four-byte snapshot magic number.

For detailed implementation logic and data schemas, see **[Engine Hash Management Scripts](#5.1)**.

## Build Orchestration

Building a modified Flutter engine is a resource-intensive process requiring specific environment configurations. The `scripts/build-engine` script automates this for macOS runners.

**Build Script Logic Flow**
```mermaid
flowchart TD
    Start["scripts/build-engine"] --> Deps["Install brew deps (ninja, openssl, etc)"]
    Deps --> Refl["Install reFlutter via pip"]
    Refl --> Clone["Clone depot_tools & engine"]
    Clone --> Patch["reflutter -b HASH -p (Apply Patches)"]
    Patch --> Sync["gclient sync"]
    Sync --> GN["gn --android / --ios"]
    GN --> Ninja["ninja -C out/"]
    Ninja --> Extract["Copy .so / .framework artifacts"]
```
Sources: [scripts/build-engine:7-14](), [scripts/build-engine:33-42](), [scripts/build-engine:52-71]()

The build script manages:
1.  **Environment Setup**: Installing `depot_tools` and system libraries [scripts/build-engine:7-10]().
2.  **Source Patching**: Using the `reflutter -b <hash> -p` command to inject reverse engineering hooks into the engine source code [scripts/build-engine:42-42]().
3.  **Compilation**: Invoking `gn` and `ninja` for multiple architectures including `arm64`, `arm`, and `x64` [scripts/build-engine:60-66]().

For details on the patching files like `ssl_x509.cc` and the compilation flags used, see **[Build Scripts](#5.2)**.

## Supporting Files
*   **`scripts/requirements.txt`**: Lists Python dependencies (e.g., `requests`) required for the utility scripts [scripts/requirements.txt:1-1]().
*   **`scripts/REFLUTTER`**: A marker file used during the build process to identify patched engine directories [scripts/REFLUTTER:1-1]().

Sources: [scripts/requirements.txt:1-1](), [scripts/REFLUTTER:1-1]()

---

