<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 3 Technical Architecture · fetched 2026-11-16 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)

</details>



This document provides a high-level overview of reFlutter's internal design. reFlutter operates by identifying the specific Flutter engine version used by a target application, fetching or building a matching engine library patched with security analysis features, and repackaging the application with these modified components.

The system is divided into three primary functional areas: version tracking, network redirection, and metadata extraction.

## System Design Overview

reFlutter is structured as a Python package that orchestrates the extraction, modification, and repackaging of mobile application binaries (APK/IPA).

```mermaid
graph TD
    subgraph "reflutter/__init__.py"
        Main["main() Entry Point"]
        PatchFile["_patch_file()"]
        BuildEngine["_build_engine()"]
    end

    subgraph "reflutter/utils.py"
        ELFF["elff(): Hash Extraction"]
        CheckHash["check_libapp_hash()"]
        PatchSource["patch_source(): Engine Patching"]
        GetNetLib["get_network_lib(): Artifact Download"]
    end

    subgraph "Data & Storage"
        CSV["enginehash.csv: Version Map"]
        GH["GitHub Releases: Patched Binaries"]
    end

    Main -->|"-b flag"| BuildEngine
    Main -->|"target.apk/ipa"| PatchFile
    PatchFile --> ELFF
    ELFF --> CheckHash
    CheckHash --> CSV
    PatchFile --> GetNetLib
    GetNetLib --> GH
    BuildEngine --> PatchSource
```

**Sources:** [reflutter/__init__.py:112-143](), [reflutter/utils.py:71-118](), [reflutter/utils.py:187-292]()

---

## Core Architectural Pillars

### 1. Engine Version Management
reFlutter relies on a precise mapping between the Flutter Engine's git commit hash and the `Snapshot_Hash` found within the compiled `libapp.so` or `App` binary. This mapping is maintained in `enginehash.csv`. The `elff()` function performs a regex-based scan of the binary to find the 32-character hex string representing the snapshot hash.

For details, see [Engine Version Management](#3.1).

**Sources:** [reflutter/utils.py:102-118](), [reflutter/__init__.py:77-110]()

### 2. Network Traffic Interception
The framework automates the bypass of Flutter's custom SSL stack by patching `socket.cc`. Depending on the engine version, reFlutter either injects a hardcoded proxy IP (for older versions) or prepares the environment for external proxy tools like TunProxy or Potatso. The `OLD_SOCKET_PATCH_LAST_VERSION` constant acts as a logic gate between legacy direct-IP patching and modern proxy configurations.

For details, see [Network Traffic Interception](#3.2).

**Sources:** [reflutter/utils.py:12-13](), [reflutter/utils.py:128-184]()

### 3. Code Dumping and Analysis
When invoked with the `-p` or `--patch-dump` flag, reFlutter utilizes a specialized set of engine patches. These modifications hook into the Dart VM's class table and snapshot deserialization logic (within `dart.cc` and `class_table.cc`) to print internal metadata to a `dump.dart` file at runtime. This file includes class names, function signatures, and memory offsets relative to the `_kDartIsolateSnapshotInstructions` symbol.

For details, see [Code Dumping and Analysis](#3.3).

**Sources:** [reflutter/__init__.py:121-126](), [reflutter/utils.py:195-200]()

---

## Component Interaction Map

The following diagram bridges the high-level Python logic to the low-level C++ engine entities modified during the build process.

```mermaid
flowchart LR
    subgraph "Python Logic (reflutter/utils.py)"
        PS["patch_source()"]
        VIndex["Version Index Calculation"]
    end

    subgraph "Dart VM C++ Entities"
        DCC["dart.cc: VM Entry Point"]
        CT["class_table.cc: Metadata"]
        SOC["socket.cc: Network Logic"]
        AS["app_snapshot.cc: Instruction Offsets"]
    end

    PS -->|"Applies version-specific diffs"| DCC
    PS -->|"Injects dump logic"| CT
    PS -->|"Bypasses SSL/Injects Proxy"| SOC
    PS -->|"Exposes code offsets"| AS
    VIndex -->|"Selects patch strategy"| PS
```

**Sources:** [reflutter/utils.py:419-613](), [reflutter/utils.py:71-99]()

## Repository Structure Summary

| File / Directory | Architectural Role |
| :--- | :--- |
| `reflutter/__init__.py` | CLI handling and high-level patching flow [reflutter/__init__.py:1-143]() |
| `reflutter/utils.py` | Implementation of binary patching, hash checking, and source modification [reflutter/utils.py:1-614]() |
| `enginehash.csv` | Database of Engine Commits and Snapshot Hashes [reflutter/__init__.py:85-98]() |
| `Dockerfile` | Environment for reproducible custom engine builds [README.md:153-188]() |
| `frida.js` | Template for dynamic analysis using reFlutter's dumped offsets [README.md:109-129]() |

**Sources:** [reflutter/__init__.py:1-143](), [reflutter/utils.py:1-614](), [README.md:1-190]()

---

