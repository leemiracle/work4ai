<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SNAPSHOT_HASH](SNAPSHOT_HASH)
- [setup.py](setup.py)

</details>



reFlutter is a comprehensive framework for reverse engineering Flutter applications through dynamic analysis. It provides specialized tools and patched Flutter libraries that enable security researchers, developers, and testers to intercept network traffic, dump class information, and analyze Flutter applications at runtime.

For detailed installation instructions, see [Installation and Setup](#1.1). For a deeper technical explanation of the features, see [Key Features](#1.2).

## Architecture Overview

reFlutter operates by modifying Flutter applications to use custom-built, patched Flutter engines that expose internal functionality and traffic. The framework consists of the following main components:

```mermaid
flowchart TD
    A["reflutter CLI"] --> B["_patch_file"]
    A --> C["_build_engine"]
    B --> D["enginehash.csv"]
    C --> D
    B --> E["Patched APK/IPA"]
    E --> F["socket.cc (Traffic)"]
    E --> G["dart.cc (Class Dump)"]
    E --> H["Code Offsets"]
    
    subgraph "Analysis Capabilities"
        F
        G
        H
    end
```

**Core Components:**
- **CLI Interface**: Defined as the `reflutter` entry point in `setup.py`, mapping to `reflutter.__init__:main` [setup.py:39-43]().
- **Patching System**: The `_patch_file` logic handles the extraction and replacement of `libapp.so` (Android) or `App` (iOS) frameworks [README.md:136-137]().
- **Engine Building System**: Facilitated via `Dockerfile` and GitHub Actions to compile modified versions of the Flutter engine [README.md:138-151](), [README.md:153-160]().
- **Version Management**: Uses `enginehash.csv` and a `SNAPSHOT_HASH` file to map application libraries to compatible patched engines [SNAPSHOT_HASH:1](), [README.md:140-141]().

Sources: [setup.py:39-43](), [README.md:6-16](), [SNAPSHOT_HASH:1]()

## Workflow

The reFlutter workflow typically involves the following steps:

```mermaid
flowchart LR
    A["Input APK/IPA"] --> B["Extract libapp.so/App"]
    B --> C["Check Snapshot Hash"]
    C --> D["Download Patched libflutter.so"]
    D --> E["Patch Proxy IP"]
    E --> F["Repackage & Sign"]
    F --> G["Run on Device"]
    G --> H["Burp Suite Intercept"]
    G --> I["dump.dart Generation"]
```

1. **Input**: You provide a Flutter application (APK or IPA) [README.md:33-41]().
2. **Identification**: reFlutter identifies the `SnapshotHash` from the binary [README.md:37]().
3. **Replacement**: The original engine library is replaced with a version where `socket.cc` and `dart.cc` are patched [README.md:11-12]().
4. **Configuration**: For older versions, you specify a Burp Suite IP for hardcoded interception [README.md:35](). For versions >= 3.24.0, manual device proxying is used [README.md:56-63]().
5. **Output**: A `release.RE.apk` or modified IPA is produced [README.md:38]().
6. **Execution**: When run, the app generates a `dump.dart` file in the app's data directory [README.md:80-83]().

Sources: [README.md:30-48](), [README.md:56-63](), [README.md:80-83]()

## Key Features

reFlutter provides the following key capabilities:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Traffic Monitoring** | Intercepts network traffic, bypassing some SSL pinning | Patched `socket.cc` [README.md:11]() |
| **Class & Function Dumping** | Prints classes, functions, and signatures to `dump.dart` | Modified `dart.cc` [README.md:12]() |
| **Code Offset Display** | Shows absolute code offsets for functions | DartVM patches [README.md:13]() |
| **Frida Support** | Facilitates hooking using provided offsets | `frida.js` template [README.md:116-120]() |

These capabilities enable researchers to monitor all network communication without root/jailbreak (on Android) and understand the internal structure of the Dart code [README.md:54]().

Sources: [README.md:9-15](), [README.md:116-120]()

## Supported Platforms and Versions

reFlutter supports multiple platforms and architectures:

| Platform | Architectures | Release Channels |
|----------|---------------|------------------|
| **Android** | arm64, arm32 | Stable, Beta |
| **iOS** | arm64 | Stable, Beta |

The framework targets specific snapshot hashes. For example, the current snapshot hash reference is `1ce86630892e2dca9a8543fdb8ed8e22` [SNAPSHOT_HASH:1]().

Sources: [README.md:17-21](), [SNAPSHOT_HASH:1]()

## Engine Building System

For versions not currently hosted, reFlutter supports manual engine builds:

```mermaid
flowchart TD
    A["HASH_PATCH"] --> B["Docker Container"]
    C["COMMIT"] --> B
    B --> D["gclient sync"]
    D --> E["Apply reFlutter Patches"]
    E --> F["ninja build"]
    F --> G["Artifacts in /t/"]
```

The system uses environment variables like `HASH_PATCH` and `COMMIT` to target specific Flutter versions [README.md:165](). It supports disabling specific architectures (e.g., `-e x64=0`) to speed up the build process [README.md:182]().

Sources: [README.md:153-188]()

## Usage and Analysis

Once a file is patched, analysis involves two main streams:

1. **Static/Dynamic Metadata**: Retrieving `dump.dart` via `adb` or Xcode logs to see class structures and function offsets [README.md:83](), [README.md:102]().
2. **Runtime Hooking**: Using `readelf -Ws libapp.so` to find the base `_kDartIsolateSnapshotInstructions` and applying the offsets found in the dump to a Frida script [README.md:122-128]().

Sources: [README.md:80-105](), [README.md:122-128]()

---

