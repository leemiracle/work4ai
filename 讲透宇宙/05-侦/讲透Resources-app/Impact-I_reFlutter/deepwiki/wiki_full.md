# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)
- [setup.py](setup.py)

</details>



This document provides technical details for installing and configuring `reFlutter`, a framework designed to facilitate the reverse engineering of Flutter applications. It covers the installation via `pip`, the Python package structure, and the configuration required for traffic interception.

## Package Structure and Installation

`reFlutter` is distributed as a Python package. The installation process is managed by `setup.py`, which defines the package metadata, dependencies, and executable entry points.

### Python Environment Requirements
- **Python Version**: Requires `python > 3.9` [setup.py:44]().
- **Dependencies**: The package utilizes standard libraries such as `setuptools`, `argparse`, `urllib`, and `zipfile` [setup.py:3](), [reflutter/__init__.py:3-15]().

### Package Definition (`setup.py`)
The `setup.py` file configures the following key attributes:
- **Version**: Current stable version is `0.8.6` [setup.py:27]().
- **Entry Points**: Defines a console script named `reflutter` which maps to the `main` function in `reflutter/__init__.py` [setup.py:39-43]().
- **Packages**: Automatically finds sub-packages using `setuptools.find_packages()` [setup.py:34]().

### Installation via pip
Users can install the framework directly from PyPI or the repository:

```bash
pip3 install reflutter
```

This command triggers the `setup.py` logic, installing the `reflutter` package and placing the `reflutter` executable in the system's PATH [setup.py:41]().

Sources: [setup.py:1-46](), [reflutter/__init__.py:112-114]()

## System Architecture: Code to CLI Mapping

The following diagram bridges the "Natural Language Space" (CLI commands) to the "Code Entity Space" (Python functions and files).

**CLI Entry Point Mapping**
```mermaid
graph TD
    subgraph "User Interface (CLI)"
        CLI["reflutter [target]"]
        FLAG_B["-b / --build-engine"]
        FLAG_P["-p / --patch-dump"]
    end

    subgraph "Code Entities (reflutter/__init__.py)"
        MAIN["main()"]
        PATCH_FILE["_patch_file(file_name)"]
        BUILD_ENGINE["_build_engine(libapp_hash)"]
    end

    subgraph "Utility Layer (reflutter/utils.py)"
        ELFF["elff(fname)"]
        REPLACE_LIB["replace_flutter_lib(...)"]
    end

    CLI --> MAIN
    FLAG_B --> MAIN
    FLAG_P --> MAIN
    
    MAIN -->|target provided| PATCH_FILE
    MAIN -->|--build-engine| BUILD_ENGINE
    
    PATCH_FILE -->|Extracts Hash| ELFF
    PATCH_FILE -->|Downloads & Patches| REPLACE_LIB
```
Sources: [reflutter/__init__.py:112-143](), [reflutter/__init__.py:22-75](), [reflutter/utils.py:102-118]()

## First-Use Configuration

Upon the first execution, `reFlutter` performs several environment setup tasks and requires specific network configurations to function as a transparent proxy.

### Data Flow: Engine Hash Initialization
When a user attempts to patch a file or build an engine, the tool ensures it has the latest engine mapping data.

```mermaid
sequenceDiagram
    participant U as User
    participant M as reflutter/__init__.py
    participant CSV as enginehash.csv
    participant R as GitHub Remote

    U->>M: Executes reflutter <app.apk>
    M->>M: check if enginehash.csv exists
    alt File Missing
        M->>R: urlretrieve(".../enginehash.csv")
        R-->>M: Save to local directory
    end
    M->>CSV: Open and read Snapshot_Hash
```
Sources: [reflutter/__init__.py:79-85](), [reflutter/__init__.py:91-98]()

### Network Proxy Configuration (Burp Suite)
For traffic interception to work, the user must provide an IP address that `reFlutter` will hardcode into the patched Flutter engine. 

1. **IP Input**: The function `input_burp_ip()` prompts the user for the Burp Suite listener IP [reflutter/utils.py:179-184]().
2. **IP Encoding**: The IP is processed by `convert_ip_fix()` to ensure it bypasses certain Flutter internal checks or fits specific buffer requirements [reflutter/utils.py:128-176]().
3. **Burp Setup**: The listener must be set to port `8083` with "Support Invisible Proxying" enabled to handle the patched `socket.cc` redirection logic [reflutter/utils.py:12-13]().

## Technical Implementation Details

### CLI Arguments (`argparse`)
The `main()` function in `reflutter/__init__.py` uses `argparse` to handle three primary inputs:
| Argument | Flag | Action | Source |
| :--- | :--- | :--- | :--- |
| `target` | Positional | Path to APK or IPA file for patching | [reflutter/__init__.py:127]() |
| `--build-engine` | `-b` | Triggers custom engine compilation for a specific hash | [reflutter/__init__.py:116-119]() |
| `--patch-dump` | `-p` | Enables the code dumping feature in the engine | [reflutter/__init__.py:121-126]() |

### Internal Initialization
- **Global Flags**: The variables `patch_dump` and `build_engine` are initialized as `False` and toggled based on CLI input [reflutter/__init__.py:18-19]().
- **Snapshot Extraction**: The tool uses `utils.elff()` to scan the `libapp.so` (Android) or `App` (iOS) binary for a 32-character hex string representing the Flutter Snapshot Hash [reflutter/utils.py:102-118](), [reflutter/__init__.py:40-62]().

Sources: [reflutter/__init__.py:17-143](), [reflutter/utils.py:102-118]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida.js](frida.js)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)

</details>



This document describes the main capabilities of reFlutter, a Flutter reverse engineering framework. These features enable security researchers and developers to analyze, monitor, and interact with Flutter applications at a deep level by providing a patched Flutter engine that facilitates dynamic analysis.

## Core Feature Set

reFlutter provides several powerful capabilities that allow for comprehensive analysis of Flutter applications:

```mermaid
flowchart TD
    subgraph "reFlutter Key Features"
        A["Traffic Interception"] -->|"Socket Patching"| B["Burp Suite Proxy"]
        C["Metadata Dumping"] -->|"Modified dart.cc"| D["dump.dart file"]
        E["Offset Extraction"] -->|"Relative to Isolate"| F["Frida Hooking"]
        G["SSL Pinning Bypass"] -->|"ssl_x509.cc patch"| A
        H["Architecture Support"] -->|"ARM64/ARM32"| I["Android/iOS"]
    end
```

Sources: [README.md:9-15](), [README.md:19-21]()

## Network Traffic Interception

reFlutter patches the `socket.cc` implementation in the Flutter engine to redirect network traffic through a proxy, allowing for inspection and manipulation of communications even when the application does not respect system proxy settings.

### Traffic Redirection Flow

```mermaid
flowchart TD
    APP["Flutter Application"] -->|"Socket Connect"| PATCH["Patched socket.cc"]
    PATCH -->|"Injected Proxy IP"| BURP["Burp Suite (Port 8083)"]
    BURP -->|"Invisible Proxying"| SRV["Remote API Server"]
    
    subgraph "Code Entities"
        PATCH_FUNC["socket.cc: convert_ip_fix()"]
        INPUT_FUNC["reflutter: input_burp_ip()"]
    end
    
    INPUT_FUNC -.->|"Sets IP in"| PATCH_FUNC
```

The traffic interception works as follows:
1. **Engine Patching**: The `socket.cc` file is modified to intercept socket connections. [README.md:11-11]()
2. **IP Injection**: During the patching process, the user is prompted for a Burp Suite IP address. [README.md:35-35]()
3. **Proxy Configuration**: The traffic is redirected to port `8083`. Users must configure Burp Suite with a listener on all interfaces and enable "Support invisible proxying". [README.md:48-50]()
4. **Version Variance**: For Flutter versions >= `3.24.0` (Snapshot Hash `80a49c7111088100a233b2ae788e1f48`), hardcoded proxy logic is replaced by standard device proxy configuration. [README.md:56-57]()

Sources: [README.md:11-11](), [README.md:35-37](), [README.md:46-57]()

## Class and Method Dumping

reFlutter modifies the Dart VM (specifically `dart.cc`) to print internal metadata about classes, functions, and fields during the snapshot deserialization process.

### Metadata Extraction Mechanism

```mermaid
flowchart TD
    START["App Startup"] --> LOAD["Load libapp.so / App"]
    LOAD --> DESERIAL["Snapshot Deserialization"]
    DESERIAL --> DART_CC["Modified dart.cc / class_table.cc"]
    DART_CC --> DUMP["Write dump.dart"]
    
    subgraph "Extracted Data"
        D1["Library Names"]
        D2["Class Definitions"]
        D3["Function Signatures"]
        D4["Code Offsets"]
    end
    
    DUMP --> D1 & D2 & D3 & D4
```

The dumping feature provides:
- **Structural Overview**: Prints classes, functions, and specific fields. [README.md:12-12]()
- **Output Location**: On Android, the file is written to `/data/data/<PACKAGE_NAME>/dump.dart`. [README.md:80-83]() On iOS, the path is printed to the Xcode console. [README.md:102-102]()
- **Permission Handling**: The framework sets `777` permissions on the dump file to ensure it can be retrieved via `adb`. [README.md:80-80]()

Sources: [README.md:12-12](), [README.md:80-83](), [README.md:99-103]()

## Code Offset Extraction for Frida

reFlutter calculates and displays the absolute code offset for functions, which is the primary requirement for performing runtime instrumentation.

### Hooking Workflow

```mermaid
flowchart LR
    DUMP["dump.dart"] -->|"Get Offset"| OFF["0x20801C"]
    SO["libapp.so"] -->|"readelf -Ws"| BASE["_kDartIsolateSnapshotInstructions"]
    
    OFF & BASE --> FRIDA["frida.js"]
    FRIDA -->|"Interceptor.attach"| RUNTIME["Live Process"]
```

- **Offset Calculation**: The modified engine calculates function locations relative to the start of the instructions snapshot. [README.md:13-13]()
- **Symbol Resolution**: Users find the base address of `_kDartIsolateSnapshotInstructions` using `readelf -Ws libapp.so`. [README.md:122-128]()
- **Frida Integration**: The provided `frida.js` script uses `Module.findBaseAddress("libapp.so")` and adds the `dumpOffset` to target specific logic. [frida.js:3-26]()

Sources: [README.md:13-13](), [README.md:122-128](), [frida.js:3-26]()

## SSL Certificate Pinning Bypass

reFlutter includes patches to bypass common SSL certificate pinning implementations within the Flutter framework. This is often achieved through modifications to the underlying BoringSSL library (e.g., `ssl_x509.cc`).

- **Transparency**: No manual certificate installation or root access is required for Android traffic interception. [README.md:54-54]()
- **Implementation**: The framework applies minor changes for successful compilation and SSL bypass during the engine build process. [README.md:14-15]()

Sources: [README.md:54-54](), [scripts/README.md:9-9]()

## Platform and Architecture Support

reFlutter supports the most common production environments for Flutter applications.

| Platform | Architectures | Engine Modes |
| :--- | :--- | :--- |
| **Android** | `arm64`, `arm32` | Stable, Beta |
| **iOS** | `arm64` | Stable, Beta |

Sources: [README.md:17-21]()

## Custom Engine Building

For researchers who need to implement their own patches, reFlutter provides a `Dockerfile` and helper scripts to automate the complex process of building the Flutter engine.

- **Reproducibility**: The `Dockerfile` ensures a consistent build environment (Ubuntu 22.04). [README.md:155-160]()
- **Flexibility**: Users can specify the `HASH_PATCH` (Snapshot Hash) and `COMMIT` (Engine Commit) to target specific Flutter versions. [README.md:165-171]()
- **Automation**: Scripts like `build-engine` and `gen_enginehash.py` assist in managing the build lifecycle and version mapping. [scripts/README.md:3-4]()

Sources: [README.md:155-160](), [README.md:165-171](), [scripts/README.md:3-4]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)

</details>



This page provides a high-level technical overview of reFlutter's primary operations. reFlutter is a framework designed to facilitate the reverse engineering of Flutter applications by patching them to enable traffic interception, SSL bypassing, and metadata extraction.

## Overview of Core System

reFlutter's core functionality is divided into two execution paths controlled by the CLI entry point:

1.  **Application Patching**: The default flow which modifies an existing APK or IPA by replacing its internal Flutter engine with a pre-patched version.
2.  **Engine Building**: A specialized flow (triggered by `-b`) used to generate new patched engine binaries from source for specific Flutter versions.

The system relies on a mapping between Flutter Engine commits and Snapshot Hashes to ensure compatibility between the patched engine and the application's ahead-of-time (AOT) compiled Dart code.

### High-Level Execution Flow
The following diagram illustrates how the `main()` function in `reflutter/__init__.py` routes execution based on user input.

```mermaid
flowchart TD
    Start["main()"] --> CheckBuild{"args.build_engine?"}
    CheckBuild -- "Yes (-b)" --> CallBuild["_build_engine()"]
    CheckBuild -- "No" --> CheckTarget{"args.target?"}
    CheckTarget -- "APK/IPA" --> CallPatch["_patch_file()"]
    CheckTarget -- "None" --> ShowUsage["print_usage()"]

    subgraph "Engine Space"
    CallBuild --> PatchSource["utils.patch_source()"]
    end

    subgraph "Application Space"
    CallPatch --> Extract["Extract libapp.so/App"]
    Extract --> GetHash["utils.elff()"]
    GetHash --> Replace["utils.replace_flutter_lib()"]
    end
```
Sources: [reflutter/__init__.py:112-143](), [reflutter/__init__.py:22-74](), [reflutter/__init__.py:77-109]()

## Patching Flutter Applications

The patching process is the most common use case. It automates the extraction of a Flutter app, identifies its version, and injects a modified `libflutter.so` (Android) or `Flutter.framework` (iOS).

### The Patching Workflow
1.  **Extraction**: The `_patch_file` function extracts the contents of the target archive into a `release` directory [reflutter/__init__.py:32-34]().
2.  **Version Detection**: It searches for the Dart AOT snapshot (e.g., `libapp.so`) and uses `utils.elff()` to extract the 32-character Snapshot Hash [reflutter/__init__.py:35-63]().
3.  **Library Replacement**: `utils.replace_flutter_lib()` is called to download the matching patched engine from GitHub Releases and overwrite the original engine files in the extracted folder [reflutter/utils.py:187-210]().
4.  **Repackaging**: The modified files are zipped back into a new archive using `utils.zip_dir()`, preserving compression settings where necessary (e.g., `ZIP_STORED` for certain Android configurations) [reflutter/utils.py:34-69]().

For a deep dive into the extraction logic and proxy injection, see [Patching Flutter Applications](#2.1).

Sources: [reflutter/__init__.py:22-74](), [reflutter/utils.py:102-118](), [reflutter/utils.py:187-210]()

## Building Custom Flutter Engines

When a specific Flutter version is not yet supported or a custom patch is required, reFlutter can build the engine from source. This process is managed by the `_build_engine` function.

### Engine Building Logic
1.  **Commit Resolution**: The tool looks up the `Engine_commit` associated with the provided snapshot hash in `enginehash.csv` [reflutter/__init__.py:85-99]().
2.  **Source Patching**: `utils.patch_source()` modifies the Flutter engine source code. It targets files like `dart.cc` for class dumping and `socket.cc` for traffic redirection [reflutter/utils.py:419-425]().
3.  **Compilation**: The engine is compiled using the standard Flutter `gn` and `ninja` build system, often within a controlled environment like the provided `Dockerfile` [README.md:153-188]().

For details on the specific code transformations applied during the build, see [Building Custom Flutter Engines](#2.2).

Sources: [reflutter/__init__.py:77-109](), [reflutter/utils.py:419-567]()

## Command Line Interface

The CLI serves as the primary interface for users. It supports flags for enabling the "dump" mode (which outputs class metadata to `dump.dart` at runtime) and for specifying whether to patch an existing file or build a new engine.

### CLI Mapping to Code Entities
The following diagram maps CLI arguments to the internal variables and functions they control.

```mermaid
flowchart LR
    subgraph "CLI Inputs"
    ARG_B["-b / --build-engine"]
    ARG_P["-p / --patch-dump"]
    ARG_T["target (pos. arg)"]
    end

    subgraph "Internal State (reflutter/__init__.py)"
    VAR_BE["build_engine (bool)"]
    VAR_PD["patch_dump (bool)"]
    end

    subgraph "Core Functions"
    FN_BE["_build_engine()"]
    FN_PF["_patch_file()"]
    end

    ARG_B --> VAR_BE
    ARG_P --> VAR_PD
    ARG_T --> FN_PF
    VAR_BE -- "True" --> FN_BE
    VAR_PD -- "Passed to" --> FN_BE
    VAR_PD -- "Passed to" --> FN_PF
```
Sources: [reflutter/__init__.py:17-19](), [reflutter/__init__.py:112-143]()

For a complete list of commands and environment variables used in Docker builds, see [Command Line Interface](#2.3).

## Key Capabilities

Through the core processes described above, reFlutter enables:
*   **Traffic Monitoring**: Redirecting internal Flutter `HttpClient` traffic to a proxy like Burp Suite by patching `socket.cc` [README.md:11-12](), [reflutter/utils.py:12-13]().
*   **Metadata Extraction**: Printing classes, functions, and fields to a `dump.dart` file [README.md:12-13](), [reflutter/utils.py:454-536]().
*   **Offset Identification**: Calculating absolute code offsets for functions to facilitate Frida hooking [README.md:13]().
*   **SSL Pinning Bypass**: Modifying the engine's verification logic to ignore certificate errors [README.md:54]().

Sources: [reflutter/utils.py:419-567](), [README.md:9-15]()

---

# Page: Patching Flutter Applications

# Patching Flutter Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)

</details>



This page details the technical implementation of how reFlutter modifies Flutter applications (APK/IPA) to enable reverse engineering capabilities. It covers the end-to-end flow from library extraction and version detection to engine replacement and repackaging.

## 1. Patching Process Flow

The patching logic is primarily orchestrated by the `_patch_file` function in `reflutter/__init__.py`. This function manages the extraction of the application package, identifies the Flutter engine version, and triggers the library replacement process.

```mermaid
graph TD
    subgraph "reflutter/__init__.py"
        A["_patch_file(file_name)"] --> B["ZipFile.extractall('release')"]
        B --> C["Identify Architecture & Extract libapp.so/App"]
        C --> D["utils.elff(extracted_binary)"]
    end

    subgraph "reflutter/utils.py"
        D --> E["check_libapp_hash(libapp_hash)"]
        E --> F["replace_flutter_lib(...)"]
        F --> G["get_network_lib(...)"]
        G --> H["Download Patched libflutter.so/Flutter"]
        H --> I["input_burp_ip() & convert_ip_fix()"]
        I --> J["patch_library(lib_path, ip)"]
        J --> K["zip_dir('release', ... )"]
    end

    K --> L["Result: release.RE.apk / .ipa"]
```

**Sources:** [reflutter/__init__.py:22-74](), [reflutter/utils.py:187-205]()

## 2. Engine Version Identification

reFlutter must identify the exact Flutter engine version to ensure the patched replacement library is compatible with the application's `libapp.so` (snapshot).

### 2.1 Snapshot Hash Extraction (`elff`)
The `elff()` function in `reflutter/utils.py` scans the binary for a 32-character hexadecimal string. This string represents the `Snapshot_Hash` which is unique to specific Flutter engine builds.

*   **Implementation:** It reads the file, filters for printable characters, and uses the regex `([a-f\d]{32})` to find the hash.
*   **Target Files:** On Android, it targets `libapp.so` for various ABIs (arm64-v8a, armeabi-v7a, x86_64). On iOS, it targets the `App` binary within `App.framework`.

**Sources:** [reflutter/utils.py:102-118](), [reflutter/__init__.py:35-63]()

### 2.2 Version Validation (`check_libapp_hash`)
Once the hash is extracted, `check_libapp_hash()` performs the following:
1.  Fetches the latest `enginehash.csv` from the reFlutter GitHub repository.
2.  Verifies if the extracted hash exists in the `Snapshot_Hash` column.
3.  Returns a version index (relative position in the CSV) which determines the patching strategy (e.g., whether to use the old socket patch).

**Sources:** [reflutter/utils.py:71-99]()

## 3. Library Replacement and IP Patching

After identification, reFlutter replaces the original engine library (`libflutter.so` on Android or `Flutter` framework on iOS) with a pre-compiled, patched version.

### 3.1 Downloading Patched Engines
The function `get_network_lib` constructs a URL to the reFlutter GitHub Releases. It selects between two major patch versions:
*   **v2:** Standard patches (Traffic interception).
*   **v3 (patch_dump):** Enhanced patches including class/function dumping and code offsets.

**Sources:** [reflutter/utils.py:195-205](), [reflutter/__init__.py:18-19]()

### 3.2 Proxy IP Injection
For versions where the index is less than or equal to `OLD_SOCKET_PATCH_LAST_VERSION` (58), reFlutter injects a Burp Suite proxy IP directly into the binary.

*   **`input_burp_ip()`**: Prompts the user for an IP address and validates it.
*   **`convert_ip_fix()`**: Transforms the IP address into a specific format (handling octal conversions and padding) required by the `socket.cc` patch in the engine.
*   **`patch_library()`**: Performs a binary search-and-replace to overwrite the placeholder IP in the downloaded library.

**Sources:** [reflutter/utils.py:12-13](), [reflutter/utils.py:128-176](), [reflutter/utils.py:179-184]()

## 4. Repackaging Implementation

The final step involves bundling the modified libraries back into the APK/IPA container.

### 4.1 Handling Compression (`zip_stored`)
reFlutter pays special attention to the compression method of the original libraries.
*   If the original `libapp.so` was stored without compression (`ZIP_STORED`), reFlutter ensures the patched libraries are also added to the new ZIP archive using `zipfile.ZIP_STORED`.
*   This is critical for Android apps that use `extractNativeLibs="false"` in their manifest, where the OS expects uncompressed libraries for memory mapping.

**Sources:** [reflutter/__init__.py:42-59](), [reflutter/utils.py:34-69]()

### 4.2 File Structure Mapping
The `zip_dir` function recursively adds files from the `release` directory back into a new ZIP file, ensuring the internal paths match the original application structure.

| Platform | Target Library | Destination Path in Package |
| :--- | :--- | :--- |
| Android | `libflutter.so` | `lib/<arch>/libflutter.so` |
| iOS | `Flutter` | `Frameworks/Flutter.framework/Flutter` |

**Sources:** [reflutter/utils.py:34-50](), [reflutter/__init__.py:35-41]()

## 5. Technical Summary Table

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Main Orchestrator** | `_patch_file` | Handles the high-level ZIP extraction and library replacement flow. |
| **Hash Extractor** | `elff` | Scans ELF/Mach-O binaries for the 32-char snapshot hash. |
| **IP Formatter** | `convert_ip_fix` | Prepares the proxy IP string for binary injection. |
| **Repackager** | `zip_dir` | Rebuilds the APK/IPA while preserving compression flags. |
| **Version Registry** | `enginehash.csv` | Maps snapshot hashes to engine commits and version indices. |

**Sources:** [reflutter/__init__.py:22-31](), [reflutter/utils.py:102-105](), [reflutter/utils.py:128-132](), [reflutter/utils.py:34-36]()

---

# Page: Building Custom Flutter Engines

# Building Custom Flutter Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [enginehash.csv](enginehash.csv)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)

</details>



## Purpose and Scope

This page documents the technical implementation of building modified Flutter engines within reFlutter. Custom engines are the backbone of reFlutter's reverse engineering capabilities; they are patched versions of the official Flutter engine source code that allow for traffic interception, SSL pinning bypass, and metadata dumping. The build process leverages a specific engine commit hash system to ensure binary compatibility with the target application.

## Engine Building Flow

The engine building process is triggered by the `_build_engine` function in `reflutter/__init__.py`. This flow maps a provided Snapshot Hash to a specific Flutter Engine commit and applies source-level patches before compilation.

```mermaid
graph TD
    subgraph "CLI Entry"
        A["main()"] -- "-b [hash]" --> B["_build_engine(libapp_hash)"]
    end

    subgraph "Version Resolution"
        B --> C{"enginehash.csv exists?"}
        C -- "No" --> D["urlretrieve(enginehash.csv)"]
        C -- "Yes" --> E["csv.DictReader"]
        E --> F["Find row matching libapp_hash"]
        F --> G["Extract Engine_commit"]
    end

    subgraph "Source Patching"
        G --> H["Verify source paths (dart.cc, etc.)"]
        H --> I["utils.patch_source(hash, index, patch_dump)"]
    end

    subgraph "Compilation (External)"
        I --> J["GN / Ninja Build"]
    end
```

Sources: [reflutter/__init__.py:77-110](), [reflutter/__init__.py:112-143]()

## Engine Hash Mapping

The mapping between a Flutter app and its required engine source is maintained in `enginehash.csv`. Each entry contains the Flutter version, the specific Git commit of the engine, and the Snapshot Hash (a unique identifier found in the `libapp.so` or `App` binary).

| Field | Description |
| :--- | :--- |
| `version` | The semantic version of the Flutter SDK (e.g., 3.16.0). |
| `Engine_commit` | The 40-character Git hash used to check out the engine source. |
| `Snapshot_Hash` | The 32-character MD5-like hash extracted from the binary via `utils.elff()`. |

Sources: [enginehash.csv:1-65](), [reflutter/utils.py:102-118]()

## Source Patching Implementation

The core logic for modifying the engine resides in `utils.patch_source()`. This function implements a two-phase patching strategy based on the version index (calculated as the reverse position in `enginehash.csv`).

### Two-Phase Patching Strategy (v2 vs v3)
reFlutter distinguishes between older engine versions (v2) and newer ones (v3/patch_dump) to handle architectural changes in the Flutter engine over time.

1.  **V2 Strategy**: Primarily focuses on socket-level interception.
2.  **V3 / Patch Dump Strategy**: Introduced for newer versions, adding logic to `dart.cc`, `clustered_snapshot.cc`, and `app_snapshot.cc` to facilitate class and offset dumping.

### Key Files Patched
The `utils.replace_file_text` function is used to inject code into the following C++ files within the engine source tree:

*   **`runtime/vm/dart.cc`**: Modified to initialize dumping logic.
*   **`runtime/vm/clustered_snapshot.cc`**: Patched to intercept object deserialization.
*   **`runtime/vm/app_snapshot.cc`**: Modified to extract function offsets and symbols.
*   **`bin/socket.cc`**: Patched to redirect traffic to the reFlutter proxy (Burp Suite).

```mermaid
graph LR
    subgraph "utils.patch_source()"
        direction TB
        P1["Patch dart.cc"]
        P2["Patch clustered_snapshot.cc"]
        P3["Patch app_snapshot.cc"]
        P4["Patch socket.cc"]
    end

    subgraph "Source Tree Resolution"
        R1["src/third_party/..."]
        R2["src/flutter/third_party/..."]
        R3["engine/src/flutter/..."]
    end

    P1 & P2 & P3 & P4 --> R1
    R1 -- "Path not found?" --> R2
    R2 -- "Path not found?" --> R3
```

Sources: [reflutter/utils.py:15-32](), [reflutter/__init__.py:100-109]()

## Build Environment and Path Resolution

Because Flutter's internal directory structure has evolved, reFlutter uses a robust path resolution helper in `replace_file_text`. It checks multiple possible locations for the engine source files to ensure compatibility with different `gclient` sync layouts.

*   **Legacy Path**: `src/third_party/dart/runtime/vm/...`
*   **Intermediate Path**: `src/flutter/third_party/dart/runtime/vm/...`
*   **Modern Path**: `engine/src/flutter/third_party/dart/runtime/vm/...`

Sources: [reflutter/utils.py:16-23](), [reflutter/__init__.py:100-108]()

## Automated Engine Generation

While the Python package provides the `_build_engine` logic, the actual compilation is typically handled by external scripts or Docker containers to manage the complex Flutter build toolchain (depot_tools).

1.  **Snapshot Detection**: The tool uses `utils.elff()` to find the 32-character snapshot hash in the target `libapp.so` [reflutter/utils.py:102-118]().
2.  **Commit Matching**: `_build_engine` finds the corresponding `Engine_commit` from `enginehash.csv` [reflutter/__init__.py:96-99]().
3.  **Patch Application**: If the `-p` (patch dump) flag is set, additional dumping logic is injected into the snapshot handling code of the engine [reflutter/__init__.py:133-137]().

Sources: [reflutter/__init__.py:77-110](), [reflutter/utils.py:71-100]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)
- [setup.py](setup.py)

</details>



This document provides a technical reference for the reFlutter command line interface (CLI). It documents the available commands, options, and the internal data flow from the entry point to the core processing functions.

## Overview

The reFlutter CLI is the primary entry point for users to interact with the framework. It is implemented as a Python console script that handles two main workflows: patching existing Flutter applications (APK/IPA) and preparing the environment for building custom Flutter engines.

### CLI Architecture and Data Flow

The CLI is defined as an entry point in `setup.py` [setup.py:39-43](), mapping the `reflutter` command to the `main()` function in `reflutter/__init__.py` [reflutter/__init__.py:112-143]().

```mermaid
flowchart TD
    subgraph "CLI Entry"
        START["reflutter command"] --> MAIN["reflutter.__init__.main()"]
    end

    subgraph "Argument Parsing"
        MAIN --> PARSE["argparse.ArgumentParser"]
        PARSE --> ARGS{"Check Arguments"}
    end

    subgraph "Execution Paths"
        ARGS -- "-b / --build-engine" --> BUILD["_build_engine(hash)"]
        ARGS -- "target (APK/IPA)" --> PATCH["_patch_file(target)"]
        ARGS -- "no args" --> USAGE["parser.print_usage()"]
    end

    subgraph "Global State"
        ARGS -- "-p / --patch-dump" --> SET_DUMP["patch_dump = True"]
    end

    PATCH --> REPL_LIB["utils.replace_flutter_lib()"]
    BUILD --> PATCH_SRC["utils.patch_source()"]
```
Sources: [reflutter/__init__.py:112-143](), [setup.py:39-43]()

## Command Reference

The CLI uses `argparse` to manage its interface [reflutter/__init__.py:114]().

### Positional Arguments

| Argument | Description | Implementation |
| :--- | :--- | :--- |
| `target` | The path to the APK or IPA file to be patched. | [reflutter/__init__.py:127]() |

### Optional Flags

| Flag | Long Form | Description |
| :--- | :--- | :--- |
| `-b` | `--build-engine` | Accepts a Snapshot Hash string. Triggers the engine source patching logic instead of application patching. |
| `-p` | `--patch-dump` | Boolean flag. When present, sets the global `patch_dump` variable to `True`, enabling code/class dumping logic in subsequent operations. |

Sources: [reflutter/__init__.py:115-127]()

## Implementation Details

### The `main()` Entry Point
The `main()` function initializes the `argparse` parser and evaluates the provided flags to set global state variables `patch_dump` and `build_engine` [reflutter/__init__.py:113-134](). 

- If `args.build_engine` is provided, it calls `_build_engine(args.build_engine)` [reflutter/__init__.py:137]().
- If a `target` positional argument is provided (and `-b` is not), it calls `_patch_file(args.target)` [reflutter/__init__.py:140]().

### Application Patching Flow (`_patch_file`)
This function handles the extraction of the target archive and identification of the Flutter engine version via snapshot hashes.

1. **Extraction**: The archive is extracted into a `release` directory [reflutter/__init__.py:34]().
2. **Identification**: It iterates through the `namelist()` to find architecture-specific binaries:
    - Android: `libapp.so` in `v8a`, `v7a`, `64`, or `86` directories [reflutter/__init__.py:42-63]().
    - iOS: `App` or `FlutterApp` binaries [reflutter/__init__.py:36-41]().
3. **Hashing**: For each found library, it calls `utils.elff()` to extract the Snapshot Hash [reflutter/__init__.py:40-62]().
4. **Replacement**: Finally, it invokes `utils.replace_flutter_lib()` to download and swap the original libraries with patched versions [reflutter/__init__.py:65-74]().

### Engine Building Flow (`_build_engine`)
This function prepares a local engine source tree for compilation with reFlutter modifications.

1. **Metadata Acquisition**: If `enginehash.csv` is missing, it is downloaded from the reFlutter GitHub repository [reflutter/__init__.py:79-83]().
2. **Commit Resolution**: It reads the CSV to find the `Engine_commit` associated with the provided `libapp_hash` [reflutter/__init__.py:91-99]().
3. **Source Patching**: If the expected Flutter engine source files (like `dart.cc`) exist in the current directory or standard paths, it calls `utils.patch_source()` [reflutter/__init__.py:100-109]().

```mermaid
sequenceDiagram
    participant CLI as reflutter.__init__.main
    participant BE as _build_engine
    participant UT as reflutter.utils
    participant CSV as enginehash.csv

    CLI->>BE: call with hash
    BE->>CSV: Search Snapshot_Hash
    CSV-->>BE: Return Engine_commit & Index
    BE->>UT: patch_source(hash, index, patch_dump)
    UT->>UT: Apply version-specific C++ patches
```
Sources: [reflutter/__init__.py:77-110](), [reflutter/utils.py:15-32]()

## CLI Usage Examples

### Patching an APK for Traffic Interception
```bash
reflutter my_app.apk
```
This triggers `_patch_file("my_app.apk")` with `patch_dump = False` [reflutter/__init__.py:139-140]().

### Patching an IPA for Class Dumping
```bash
reflutter -p my_app.ipa
```
This sets `patch_dump = True` [reflutter/__init__.py:133-134]() before calling `_patch_file` [reflutter/__init__.py:140]().

### Preparing Engine Source for a Specific Version
```bash
reflutter -b 1441d6b13b8623fa7fbf61433abebd31
```
This triggers `_build_engine` for the version associated with the provided hash [reflutter/__init__.py:137](). The hash `1441d6b13b8623fa7fbf61433abebd31` corresponds to Engine commit `d1b9a6938ad77326ac3a94d92bbc77933ed829ed` [reflutter/Enginer.info:14-16]().

Sources: [reflutter/__init__.py:112-143](), [reflutter/Enginer.info:14-16]()

---

# Page: Technical Architecture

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

# Page: Engine Version Management

# Engine Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SNAPSHOT_HASH](SNAPSHOT_HASH)
- [enginehash.csv](enginehash.csv)
- [scripts/enginehash.tmp.csv](scripts/enginehash.tmp.csv)

</details>



## Purpose and Scope

This document describes the Engine Version Management system in reFlutter, which tracks and maps between different Flutter engine versions and their corresponding hashes. The system enables reFlutter to identify the correct engine version for any Flutter application being analyzed, ensuring compatibility between the patched engine and the target application. This involves extracting snapshot hashes from ELF binaries, validating them against a database, and selecting the appropriate patching strategy based on the version index.

## Core Concepts

The Engine Version Management system revolves around three key pieces of data stored in the engine hash database:

| Data Element | Description | Source File |
|--------------|-------------|-------------|
| **Flutter Version** | Human-readable version (e.g., "3.38.4") | `enginehash.csv` |
| **Engine Commit** | The specific git commit hash of the Flutter engine source | `enginehash.csv` |
| **Snapshot Hash** | A 32-character hex string (MD5) identifying the Dart VM snapshot format | `enginehash.csv` |

The system maintains a mapping between these elements, allowing reFlutter to identify the correct engine source for a given Flutter application binary.

## Architecture

### Version Detection and Validation Flow

The following diagram illustrates how reFlutter maps a physical binary to its architectural metadata.

```mermaid
flowchart TD
    subgraph "Binary Analysis"
        A["libapp.so / App Binary"] -->|"elff()"| B["Snapshot Hash Extraction"]
        B -->|"32-char Hex"| C["Computed Hash"]
    end

    subgraph "Database Lookup"
        C -->|"check_libapp_hash()"| D{"enginehash.csv"}
        D -->|"Match Found"| E["Retrieve Engine_commit"]
        D -->|"No Match"| F["Error / Manual Override"]
    end

    subgraph "Execution Strategy"
        E --> G["Select Patching Strategy"]
        G -->|"v2 Strategy"| H["Socket Patching (Old)"]
        G -->|"v3 Strategy"| I["Advanced Dumping (New)"]
    end

    classDef default stroke-width:2px;
```

Sources: `enginehash.csv:1-66`(), `reflutter/__init__.py` (contextual)

## Core Components

### The Engine Hash Database (`enginehash.csv`)

The primary component is the engine hash database, stored in `enginehash.csv`. This file maintains a comprehensive mapping between Flutter versions, engine commits, and snapshot hashes.

```csv
version,Engine_commit,Snapshot_Hash
3.41.1,3452d735bd38224ef2db85ca763d862d6326b17f,78da37fed6bf1489361a312568249f3f
3.38.4,a5cb96369ef86c7e85abf5d662a1ca5d89775053,1ce86630892e2dca9a8543fdb8ed8e22
3.35.1,1e9a811bf8e70466596bcf0ea3a8b5adb5f17f7f,97ff04a728735e6b6b098bdf983faaba
```

The database supports a wide range of versions, from modern 3.x releases down to v1.0.0 [enginehash.csv:2-65]().

### Default Snapshot Hash

The system maintains a default snapshot hash in the `SNAPSHOT_HASH` file. This hash is used as a fallback or reference point for the current stable target supported by the reFlutter build pipeline.

Current Default: `1ce86630892e2dca9a8543fdb8ed8e22` (corresponds to Flutter 3.38.4) [SNAPSHOT_HASH:1-1](), [enginehash.csv:3-3]().

## Implementation Details

### Snapshot Hash Extraction: `elff()`

The `elff()` function is responsible for parsing the Flutter application binary (typically `libapp.so` on Android or the `App` framework on iOS) to find the Snapshot Hash. This hash is embedded within the Dart snapshot data inside the ELF/Mach-O binary.

1.  **Search**: It scans the binary for the specific magic numbers or sections associated with the Dart VM snapshot.
2.  **Extraction**: It extracts the 32-character string that represents the snapshot versioning hash.
3.  **Validation**: This hash is then passed to `check_libapp_hash()` to ensure it exists in the reFlutter database.

### Version Validation: `check_libapp_hash()`

This function validates the extracted hash against `enginehash.csv`.
- If the hash is found, it retrieves the `Engine_commit`.
- The `Engine_commit` is used to determine the download URL for pre-compiled patched engines from the reFlutter GitHub releases.
- It also determines the version index, which dictates whether to use "v2" patching (older socket-based interception) or "v3" patching (modern code dumping and proxy logic).

Sources: `enginehash.csv:1-66`(), `SNAPSHOT_HASH:1-1]()`

## Engine Building Integration

When building a custom engine using the `-b` or `--build-engine` flag, the version management system ensures the correct source code is patched.

```mermaid
sequenceDiagram
    participant CLI as "reflutter CLI"
    participant CSV as "enginehash.csv"
    participant Git as "Flutter Engine Git"
    participant Patch as "Patching Engine"

    CLI->>CLI: Identify Target Snapshot Hash
    CLI->>CSV: Lookup Hash
    CSV-->>CLI: Return Engine_commit (e.g. 3452d73...)
    CLI->>Git: Fetch/Checkout Engine_commit
    CLI->>Patch: Apply reFlutter source patches
    Patch-->>CLI: Build libflutter.so / Flutter.framework
```

Sources: `enginehash.csv:1-66`(), `scripts/enginehash.tmp.csv:1-90]()`

## Data Structure: `enginehash.tmp.csv`

For development and internal tracking of pre-release or beta versions, reFlutter utilizes `scripts/enginehash.tmp.csv`. This file contains a much larger dataset (over 50,000 characters of data) covering edge-case versions, including `pre`, `beta`, and `dev` channels [scripts/enginehash.tmp.csv:1-90]().

Example entries from the extended database:
- `3.42.0-0.0.pre`: `3543c00c801c49c78a0d4e7ceafbe278c9c26f1e` [scripts/enginehash.tmp.csv:3-3]()
- `3.40.0-0.2.pre`: `9828a8bf3fe26ba43a8aecf7e8eb1033ac285808` [scripts/enginehash.tmp.csv:14-14]()

## Conclusion

The Engine Version Management system is the backbone of reFlutter's compatibility layer. By strictly mapping `Snapshot_Hash` to `Engine_commit`, reFlutter can reliably automate the process of replacing a production Flutter engine with a modified one without causing runtime crashes due to snapshot version mismatches.

---

# Page: Network Traffic Interception

# Network Traffic Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)
- [scripts/ssl_x509.cc](scripts/ssl_x509.cc)

</details>



This page documents how reFlutter modifies Flutter applications to enable network traffic interception. The framework patches the Flutter engine to redirect network requests through a proxy (typically Burp Suite), allowing security researchers to monitor and analyze communications.

## Overview of Traffic Interception

reFlutter implements network traffic interception by modifying the Flutter engine's native layer. The key modifications involve:

1.  **Socket Layer Patching**: Modifying `socket.cc` to redirect traffic. [README.md:11-11]().
2.  **SSL Certificate Bypass**: Modifying `ssl_x509.cc` to disable certificate chain validation. [scripts/ssl_x509.cc:1-141]().
3.  **Proxy Redirection**: Encoding a user-provided IP into the engine binary. [reflutter/utils.py:179-184]().

```mermaid
flowchart LR
    subgraph "Flutter Application"
        A["Patched libflutter.so / Flutter.framework"]
    end
    
    subgraph "Engine Patches"
        B["socket.cc (Redirection)"]
        C["ssl_x509.cc (Pinning Bypass)"]
    end
    
    subgraph "Interception Layer"
        D["Burp Suite (Invisible Proxy)"]
        E["Android: global http_proxy"]
        F["iOS: Potatso / VPN"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    E --> D
    F --> D
```

Sources: [README.md:11-11](), [README.md:44-57](), [reflutter/utils.py:179-184]()

## Implementation Mechanisms

### Direct Socket Patching (Legacy/v2)

For engine versions prior to the `OLD_SOCKET_PATCH_LAST_VERSION` threshold (Index 58 in `enginehash.csv`), reFlutter uses a direct patching method. The `socket.cc` file is modified to force connections to a specific IP and port (8083). [reflutter/utils.py:12-12]().

The function `input_burp_ip()` prompts the user for the Burp Suite IP address. [reflutter/utils.py:179-184](). This IP is then processed by `convert_ip_fix()` to ensure it fits the expected binary format for replacement within the pre-compiled engine libraries. [reflutter/utils.py:128-176]().

### Version Thresholds and URL Schemes

reFlutter distinguishes between two main patching generations (v2 and v3) which affects how patched libraries are fetched:

| Feature | v2 (Legacy) | v3 (Modern) |
| :--- | :--- | :--- |
| **Version Index** | $\le$ `OLD_SOCKET_PATCH_LAST_VERSION` | > `OLD_SOCKET_PATCH_LAST_VERSION` |
| **URL Path** | `/reFlutter/releases/download/res/` | `/reFlutter/releases/download/<Hash>/` |
| **Patch Type** | Socket Redirection | Dump + Traffic |

Sources: [reflutter/utils.py:12-12](), [reflutter/utils.py:236-258]()

### Modern Engine Interception (Flutter 3.24.0+)

Starting from Flutter version **3.24.0** (Snapshot Hash: `80a49c7111088100a233b2ae788e1f48`), reFlutter has moved away from hardcoded proxy IPs in the engine. [README.md:56-57](). Users must now configure the proxy at the OS level:

*   **Android**: Use ADB to set `global http_proxy`. [README.md:60-63]().
*   **iOS**: Use tools like Potatso to route traffic. [README.md:68-70]().

## IP Encoding and Fixup

The `convert_ip_fix()` function is a critical utility that prepares the IP string for injection into the Flutter engine. It handles various octal and decimal padding scenarios to maintain string length constraints required for binary patching. [reflutter/utils.py:128-176]().

```mermaid
%% IP Encoding Logic Flow
flowchart TD
    Start["User Inputs IP (e.g., 192.168.1.1)"] --> Input["input_burp_ip()"]
    Input --> Validate{"Regex Match [0-9.]+"}
    Validate -- No --> Input
    Validate -- Yes --> Convert["convert_ip_fix()"]
    
    subgraph "Encoding Logic (reflutter/utils.py)"
        Convert --> Octal{"Is Octal Conversion Needed?"}
        Octal --> Pad["Zfill / Padding Logic"]
        Pad --> FinalStr["Final Encoded IP String"]
    end
    
    FinalStr --> Patch["replace_flutter_lib()"]
```

Sources: [reflutter/utils.py:128-176](), [reflutter/utils.py:179-184]()

## Burp Suite Configuration

To successfully intercept traffic, Burp Suite must be configured as an **Invisible Proxy**. This is because the patched Flutter engine sends raw socket traffic to the proxy without standard HTTP proxy headers. [README.md:44-52]().

| Parameter | Required Value |
| :--- | :--- |
| **Port** | 8083 |
| **Bind to Address** | All interfaces |
| **Invisible Proxying** | Enabled (True) |

Sources: [README.md:48-52]()

## Code Entity Map

The following diagram associates the functional requirements of traffic interception with the specific code entities responsible for them.

```mermaid
classDiagram
    class TrafficInterception {
        +input_burp_ip()
        +convert_ip_fix()
    }
    class EngineManagement {
        +OLD_SOCKET_PATCH_LAST_VERSION
        +check_libapp_hash()
    }
    class PatchingLogic {
        +replace_flutter_lib()
        +_patch_file()
    }

    TrafficInterception --|> PatchingLogic : Provides encoded IP
    EngineManagement --|> PatchingLogic : Determines URL/Method
    
    note for TrafficInterception "Defined in reflutter/utils.py"
    note for PatchingLogic "Defined in reflutter/__init__.py"
```

Sources: [reflutter/utils.py:12-12](), [reflutter/utils.py:128-184](), [reflutter/__init__.py:22-74]()

## SSL Pinning Bypass

reFlutter includes a modified SSL implementation (`scripts/ssl_x509.cc`) that effectively disables certificate validation. This allows Burp Suite's CA certificate to be accepted by the Flutter application without requiring the user to install the certificate into the system trust store (especially useful for Android 7+). [README.md:54-54]().

The patching involves modifying the verification logic in the BoringSSL/OpenSSL components integrated into the Flutter engine. [scripts/ssl_x509.cc:1-141]().

Sources: [README.md:54-54](), [scripts/ssl_x509.cc:1-141]()

---

# Page: Code Dumping and Analysis

# Code Dumping and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)
- [scripts/.gitignore](scripts/.gitignore)

</details>



This document explains how reFlutter extracts and exposes Dart code and class information from Flutter applications. The code dumping mechanism provides insights into classes, functions, fields, and their code offsets, which are essential for dynamic analysis and function hooking.

## Overview of Code Dumping

reFlutter's code dumping functionality is triggered by the `-p` or `--patch-dump` CLI flag [reflutter/__init__.py:121-126](). When enabled, reFlutter modifies the Flutter engine source code to inject logic that serializes the Dart Isolate's class table and function metadata to a file named `dump.dart` during application execution [README.md:12-13]().

```mermaid
flowchart TD
    subgraph "CLI Space"
        A["reflutter -p target.apk"] --> B["patch_dump = True"]
    end

    subgraph "Engine Patching Space"
        B --> C["utils.patch_source(..., patch_dump)"]
        C --> D["Modify dart.cc"]
        C --> E["Modify class_table.cc"]
        C --> F["Modify app_snapshot.cc"]
    end

    subgraph "Runtime Space"
        G["Flutter App Execution"] --> H["Dart VM Initialization"]
        H --> I["ClassTable::Print() Hooked"]
        I --> J["Write dump.dart to Disk"]
    end

    D & E & F -.-> G
```
Sources: [reflutter/__init__.py:133-134](), [reflutter/utils.py:417-537](), [README.md:9-13]()

## Implementation Details

The code dumping mechanism relies on patching several core files within the Dart runtime inside the Flutter engine.

### Key File Modifications

1.  **`dart.cc`**: The patch forces the `FLAG_print_class_table` to `true` [README.md:12](). This ensures that the Dart VM attempts to print the class table information during the isolate startup or shutdown sequence.
2.  **`class_table.cc`**: This is the primary engine for the dump. reFlutter patches the `ClassTable::Print()` method to redirect class metadata (names, libraries, fields) into the `dump.dart` file instead of standard output [reflutter/utils.py:454-486]().
3.  **`app_snapshot.cc` / `clustered_snapshot.cc`**: These files are modified to capture the `monomorphic_unchecked_entry_point` of functions during snapshot deserialization. This allows reFlutter to calculate the absolute code offset relative to the base symbol `_kDartIsolateSnapshotInstructions` [reflutter/utils.py:454-486]().

### The `patch_dump` Logic Flow

The `utils.patch_source` function handles the version-specific injection of dumping code. For modern engines (Version Index > 38), it utilizes a `JSONWriter` approach or direct file stream writes to generate the formatted Dart-like output [reflutter/utils.py:417-450]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        direction TB
        C1["ClassTable::Print()"]
        C2["JSONWriter"]
        C3["_kDartIsolateSnapshotInstructions"]
        C4["monomorphic_unchecked_entry_point_"]
    end

    subgraph "Logic Flow"
        direction TB
        L1["Iterate Classes"] --> L2["Extract Library URL"]
        L2 --> L3["Iterate Functions"]
        L3 --> L4["Calculate Offset"]
        L4 --> L5["Write to dump.dart"]
    end

    C1 --- L1
    C2 --- L5
    C3 & C4 --- L4
```
Sources: [reflutter/utils.py:454-486](), [README.md:122-128]()

## Output Format (`dump.dart`)

The resulting `dump.dart` file contains a pseudo-Dart representation of the application's internal structure. It includes:
*   **Library URLs**: The package or internal dart URI.
*   **Class Names**: Including inheritance (e.g., `Class: Navigation extends Object`).
*   **Field Metadata**: Names and sometimes static values.
*   **Function Signatures**: Method names and parameter types.
*   **Code Offsets**: The hex offset relative to the start of the isolate instructions.

**Example Output:**
```dart
Library:'package:anyapp/navigation/DeepLinkImpl.dart' Class: Navigation extends Object {
  String* DeepUrl = anyapp://evil.com/ ;
  Function 'initDeepLinkHandle':. (dynamic) => Future<void>* {
    Code Offset: _kDartIsolateSnapshotInstructions + 0x0000000000412fe8
  }
}
```
Sources: [README.md:89-93](), [reflutter/utils.py:478-486]()

## Platform-Specific Output Paths

Once the patched app runs, it writes `dump.dart` to the local filesystem. The path depends on the OS and the engine's environment.

| Platform | Typical Output Path | Retrieval Method |
| :--- | :--- | :--- |
| **Android** | `/data/data/<PACKAGE_NAME>/dump.dart` | `adb shell "cat /data/data/<PKG>/dump.dart" > dump.dart` |
| **iOS** | `/private/var/mobile/Containers/Data/Application/<UUID>/dump.dart` | View path in Xcode console logs |

reFlutter sets `777` permissions on the dump file on Android to ensure it can be read via ADB without root in some configurations [README.md:80-84](). On iOS, the path is explicitly printed to the console for the developer to locate within the container [README.md:99-103]().

Sources: [README.md:80-84](), [README.md:99-105]()

## Usage in Analysis

The primary purpose of the dump is to provide offsets for **Frida** hooking.

1.  **Find the Offset**: Search `dump.dart` for a specific function name and copy the hex value (e.g., `0x412fe8`) [README.md:116-117]().
2.  **Locate Base Address**: Use `readelf -Ws libapp.so` to find the value of `_kDartIsolateSnapshotInstructions` [README.md:122-128]().
3.  **Calculate Absolute Address**: In Frida, the target address is `Module.findBaseAddress('libapp.so') + kDartIsolateSnapshotInstructions_Offset + Function_Offset` [frida.js:15-20]().

Sources: [README.md:109-128](), [frida.js:1-30]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)

</details>



This page documents the automated build system used in reFlutter to compile modified Flutter engines. The system ensures that patched binaries for multiple platforms (Android, iOS) and architectures (arm64, armv7, x64) are consistently produced and distributed.

## Purpose and Overview

The CI system provides a reproducible environment for applying reFlutter's custom patches to the Google Flutter engine source code. It handles the complex dependency management required by the Chromium `depot_tools` and `gclient` workflow.

The automation is split into two primary environments:
1.  **GitHub Actions**: Orchestrates the high-level build and release process, specifically handling macOS runners required for iOS framework compilation. For details, see [GitHub Actions Workflow](#4.1).
2.  **Docker**: Provides a Linux-based (Ubuntu 22.04) containerized environment for building Android engines, ensuring toolchain consistency across different developer machines. For details, see [Docker-based Building](#4.2).

### System Entity Mapping
The following diagram bridges the high-level CI concepts to the specific files and commands used in the codebase.

```mermaid
graph LD
    subgraph "CI Orchestration"
        GH_WORKFLOW[".github/workflows/main.yml"]
        DOCKERFILE["Dockerfile"]
    end

    subgraph "Core Logic"
        REFL_CLI["reflutter -b <HASH>"]
        DEPOT["depot_tools / gclient"]
        NINJA["ninja / gn"]
    end

    subgraph "Artifacts"
        SO_FILE["libflutter.so (Android)"]
        FRAMEWORK["Flutter.framework (iOS)"]
    end

    GH_WORKFLOW -- "invokes" --> REFL_CLI
    DOCKERFILE -- "installs" --> DEPOT
    REFL_CLI -- "modifies" --> ENGINE_SRC["Engine Source"]
    ENGINE_SRC -- "compiled by" --> NINJA
    NINJA -- "produces" --> SO_FILE
    NINJA -- "produces" --> FRAMEWORK
```
*Diagram: Relationship between CI configuration and build tools.*

Sources: [.github/workflows/main.yml:1-130](), [Dockerfile:1-28]()

## GitHub Actions Workflow

The primary CI pipeline is defined in `.github/workflows/main.yml`. It uses `macos-14-large` runners to support both Android and iOS engine builds. The workflow is triggered on pull requests to any branch [.github/workflows/main.yml:3-10]().

The workflow manages two distinct build strategies:
*   **Build-v2**: Standard engine patching for traffic interception [.github/workflows/main.yml:9-69]().
*   **Build-v3**: Enhanced patching including the "patch-dump" (`-p`) feature for extracting class information and function offsets [.github/workflows/main.yml:70-130]().

Both jobs utilize the `SNAPSHOT_HASH` file to determine the target Flutter version and use `softprops/action-gh-release` to upload the resulting `.so` and `Flutter` binaries to GitHub Releases [.github/workflows/main.yml:18-21, 57-68]().

For details, see [GitHub Actions Workflow](#4.1).

Sources: [.github/workflows/main.yml:9-130]()

## Docker-based Building

For Android-specific builds, reFlutter provides a `Dockerfile` based on `ubuntu:22.04`. This environment encapsulates all necessary Linux dependencies, including `python3`, `openjdk`, and `depot_tools` [Dockerfile:1, 21]().

The Docker build process is highly parameterized via `ARG` and `ENV` variables:
*   `HASH_PATCH`: The snapshot hash used to identify the engine version [Dockerfile:3]().
*   `COMMIT`: The specific git commit of the Flutter engine to sync [Dockerfile:4]().
*   `arm64/arm/x64`: Boolean flags to toggle specific architecture builds [Dockerfile:5-7]().

The container's `ENTRYPOINT` automates the entire lifecycle: cloning the engine, applying `reflutter -b` patches, running `gclient sync`, and executing `ninja` for the selected ABIs [Dockerfile:24]().

For details, see [Docker-based Building](#4.2).

Sources: [Dockerfile:1-28]()

## Build Lifecycle Integration

The CI system bridges the "Natural Language" requirement of "building an engine" to the "Code Entity" space of specific build commands and targets.

| Phase | Code Entity / Command | Description |
| :--- | :--- | :--- |
| **Setup** | `git clone .../depot_tools.git` | Fetches Chromium build tools [.github/workflows/main.yml:27]() |
| **Sync** | `gclient sync` | Downloads engine dependencies based on `DEPS` file [Dockerfile:24]() |
| **Patch** | `reflutter -b <HASH> -p` | Applies reFlutter modifications to engine C++ source [.github/workflows/main.yml:98]() |
| **Configure** | `gn --no-goma --android-cpu=arm64` | Generates Ninja build files for specific architectures [.github/workflows/main.yml:49]() |
| **Compile** | `ninja -C out/android_release_arm64` | Executes the high-speed C++ compilation [Dockerfile:24]() |

Sources: [.github/workflows/main.yml:27-112](), [Dockerfile:24]()

---

# Page: GitHub Actions Workflow

# GitHub Actions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [SNAPSHOT_HASH](SNAPSHOT_HASH)

</details>



## Purpose and Scope

This document details the CI/CD pipeline implementation for reFlutter using GitHub Actions. The workflow, defined in `.github/workflows/main.yml`, automates the compilation of modified Flutter engines for Android and iOS. It handles environment setup, source patching via the `reflutter` CLI, multi-platform compilation using `gn` and `ninja`, and the automated upload of binaries to GitHub Releases tagged by snapshot hashes.

## Workflow Architecture

The workflow consists of two primary jobs, `build-v2` and `build-v3`, which run on macOS runners to support iOS compilation targets.

```mermaid
graph TD
    subgraph "GitHub Actions Runner (macos-14-large)"
        A["Checkout Repository"] --> B["Set SNAPSHOT_HASH Env"]
        B --> C["Install Dependencies (brew/pip)"]
        C --> D["Clone depot_tools & flutter/engine"]
        D --> E{Job Type}
        
        E -- "build-v2" --> F["reflutter -b ${HASH}"]
        E -- "build-v3" --> G["reflutter -b ${HASH} -p"]
        
        F --> H["gclient sync"]
        G --> H
        
        H --> I["GN/Ninja: iOS Release"]
        H --> J["GN/Ninja: Android arm64"]
        H --> K["GN/Ninja: Android arm"]
        
        I --> L["Artifact Extraction"]
        J --> L
        K --> L
        
        L --> M["GitHub Release Upload"]
    end
```
**CI/CD Data Flow Diagram**

Sources: [.github/workflows/main.yml:1-130]()

## Environment and Variable Initialization

The workflow triggers on any pull request [ .github/workflows/main.yml:3-6](). It utilizes a high-performance runner `macos-14-large` [ .github/workflows/main.yml:10]().

### Snapshot Hash Resolution
The workflow reads the target engine's snapshot hash from a local file named `SNAPSHOT_HASH` and exports it to the `$GITHUB_ENV` for use in subsequent steps.
*   **File**: `SNAPSHOT_HASH` contains the 32-character hex string representing the Flutter engine version [ SNAPSHOT_HASH:1-1]().
*   **Implementation**: The value is read using `cat` and assigned to `SNAPSHOT_HASH` [ .github/workflows/main.yml:20-21]().

### Tooling Setup
The runner environment is prepared with specific versions of development tools:
*   **Xcode**: Set to `latest-stable` via `maxim-lobanov/setup-xcode` [ .github/workflows/main.yml:15-17]().
*   **Homebrew Packages**: Installs `ninja`, `libusbmuxd`, `ideviceinstaller`, `ios-deploy`, and `python@3.13` [ .github/workflows/main.yml:24]().
*   **Python Environment**: Installs the current `reflutter` package in editable mode with `--break-system-packages` to allow global installation on macOS [ .github/workflows/main.yml:26]().

Sources: [.github/workflows/main.yml:10-28](), [SNAPSHOT_HASH:1-1]()

## Build Job Implementation

The workflow defines two parallel jobs to produce different engine "flavors".

### build-v2 vs build-v3
The primary difference lies in the arguments passed to the `reflutter` CLI during the patching phase.

| Job ID | CLI Command | Patch Strategy |
| :--- | :--- | :--- |
| `build-v2` | `reflutter -b ${{env.SNAPSHOT_HASH}}` | Standard engine patching (Traffic interception) [ .github/workflows/main.yml:37]() |
| `build-v3` | `reflutter -b ${{env.SNAPSHOT_HASH}} -p` | Advanced patching (Traffic + Object/Class Dumping) [ .github/workflows/main.yml:98]() |

### The `gclient` Sync Workflow
Because Flutter engines require a specific directory structure and dependencies (managed by Chromium's `depot_tools`), the workflow performs a complex sync:
1.  **Fetch Engine**: Uses `reflutter -b` to identify the correct engine commit hash and fetches it [ .github/workflows/main.yml:35]().
2.  **Initial Patch**: Applies `reflutter` patches to the local engine clone [ .github/workflows/main.yml:37]().
3.  **Local Solution**: Creates a `.gclient` file pointing to the local patched engine directory to prevent `gclient` from overwriting custom changes during dependency resolution [ .github/workflows/main.yml:43]().
4.  **Final Sync**: Executes `gclient sync` to fetch third-party dependencies like Dart SDK and Skia [ .github/workflows/main.yml:44]().

Sources: [.github/workflows/main.yml:29-45](), [.github/workflows/main.yml:90-106]()

## Compilation Targets

Compilation is performed using `gn` (Generate Ninja) followed by `ninja`.

### iOS Framework
*   **Command**: `gn --no-goma --ios --runtime-mode=release` [ .github/workflows/main.yml:47]().
*   **Output**: The compiled binary is extracted from `Flutter.framework/Flutter` [ .github/workflows/main.yml:54]().

### Android Shared Libraries
The workflow builds for two major architectures:
*   **ARM64**: Target `--android-cpu=arm64`. Output: `libflutter.so` (stripped) [ .github/workflows/main.yml:49-55]().
*   **ARM (v7)**: Target `--android-cpu=arm`. Output: `libflutter.so` (stripped) [ .github/workflows/main.yml:51-56]().

Sources: [.github/workflows/main.yml:47-51](), [.github/workflows/main.yml:108-112]()

## Artifact Release and Tagging

The final stage uses `softprops/action-gh-release` to upload the binaries. The release tags are structured to allow the `reflutter` client to programmatically locate the correct engine.

```mermaid
graph LR
    subgraph "Release Tags"
        V2_IOS["ios-v2-${HASH}"]
        V2_AND["android-v2-${HASH}"]
        V3_IOS["ios-v3-${HASH}"]
        V3_AND["android-v3-${HASH}"]
    end

    V2_IOS --> F1["Flutter (iOS Binary)"]
    V2_AND --> S1["libflutter_arm64.so"]
    V2_AND --> S2["libflutter_arm.so"]
    
    V3_IOS --> F2["Flutter (iOS Binary)"]
    V3_AND --> S3["libflutter_arm64.so"]
    V3_AND --> S4["libflutter_arm.so"]
```
**Artifact Tagging and Mapping Diagram**

### Tagging Convention
*   **iOS v2**: `ios-v2-${{env.SNAPSHOT_HASH}}` [ .github/workflows/main.yml:60]().
*   **Android v2**: `android-v2-${{env.SNAPSHOT_HASH}}` [ .github/workflows/main.yml:66]().
*   **iOS v3**: `ios-v3-${{env.SNAPSHOT_HASH}}` [ .github/workflows/main.yml:121]().
*   **Android v3**: `android-v3-${{env.SNAPSHOT_HASH}}` [ .github/workflows/main.yml:127]().

The `files` glob `./*.so` ensures all Android architectures are included in a single release entry [ .github/workflows/main.yml:68]().

Sources: [.github/workflows/main.yml:57-68](), [.github/workflows/main.yml:118-129]()

---

# Page: Docker-based Building

# Docker-based Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [scripts/build-engine](scripts/build-engine)

</details>



## Purpose and Scope

This document explains how reFlutter uses Docker to create reproducible and isolated environments for building custom patched Flutter engines. Docker provides consistency across different development environments and enables users to implement their own custom patches to the Flutter engine without manually configuring complex build dependencies like `depot_tools`. This is particularly useful for generating Android `libflutter.so` artifacts for specific Engine commits and Snapshot hashes.

Sources: [Dockerfile:1-24](), [scripts/build-engine:1-72]()

## Docker Environment Overview

The reFlutter Docker environment is a containerized build system based on `ubuntu:22.04` [Dockerfile:1](). It encapsulates the entire toolchain required for Flutter engine compilation, including `depot_tools`, `ninja`, and the `reflutter` CLI itself.

```mermaid
flowchart TD
    subgraph "Docker Container (ubuntu:22.04)"
        A["Environment Variables"] -- "Configures" --> B["ENTRYPOINT Script"]
        B -- "Installs" --> C["reflutter CLI"]
        B -- "Clones" --> D["depot_tools"]
        B -- "Clones" --> E["flutter/engine"]
        
        subgraph "Build Arguments (ARG)"
            F["HASH_PATCH"]
            G["COMMIT"]
            H["arm/arm64/x64 flags"]
        end
        
        F & G & H --> A
    end
    
    I["Host Volume (/t)"] <--> B
```
Sources: [Dockerfile:1-24]()

### Docker Container Configuration

The container is configured via `ARG` and `ENV` instructions to handle specific engine versions and target architectures.

| Variable | Type | Description | File Reference |
| :--- | :--- | :--- | :--- |
| `HASH_PATCH` | ARG/ENV | The Snapshot Hash used for patching logic. | [Dockerfile:3,17]() |
| `COMMIT` | ARG/ENV | The specific Flutter engine git commit hash. | [Dockerfile:4,18]() |
| `DEPOT_TOOLS_PATH` | ENV | Location of Chromium `depot_tools` (`/depot_tools`). | [Dockerfile:9]() |
| `ENGINE_PATH` | ENV | Working directory for the custom engine build (`/customEngine`). | [Dockerfile:11]() |
| `WAIT` | ENV | Seconds to pause for manual source edits (default: 4). | [Dockerfile:13]() |
| `arm64/arm/x64` | ARG/ENV | Architecture toggles (set to "0" to skip). | [Dockerfile:5-7,14-16]() |

Sources: [Dockerfile:1-19]()

## Build Process Workflow

The build logic is contained within a single complex `ENTRYPOINT` command string that orchestrates the lifecycle from source fetching to artifact extraction.

```mermaid
sequenceDiagram
    participant V as Volume (/t)
    participant C as Container
    participant G as Google/GitHub
    participant R as reflutter CLI

    C->>V: pip3 install . (Install reFlutter)
    C->>G: git clone depot_tools
    C->>G: git clone flutter/engine (to /engine)
    C->>C: git fetch/reset to $COMMIT
    C->>R: reflutter -b $HASH_PATCH -p (Phase 1 Patch)
    C->>C: git commit -am "reflutter"
    C->>C: gclient sync (Fetch dependencies)
    C->>R: reflutter -b $HASH_PATCH -p (Phase 2 Patch)
    Note over C: sleep $WAIT (Optional Manual Edit)
    C->>C: gn --android --android-cpu=...
    C->>C: ninja -C out/android_release_...
    C->>V: cp *.so /t/ (Extract Artifacts)
```

### The Two-Phase Patching Strategy
Inside the `ENTRYPOINT`, `reflutter` is called twice with the `-b` (build) and `-p` (patch dump) flags:
1.  **Phase 1**: Occurs immediately after checking out the engine commit [Dockerfile:24](). This applies initial modifications to the engine source before `gclient sync` is run.
2.  **Phase 2**: Occurs after `gclient sync` [Dockerfile:24](). This ensures that any files managed or overwritten by `gclient` are correctly re-patched before the final compilation begins.

Sources: [Dockerfile:24](), [scripts/build-engine:42-53]()

## Compilation and Artifact Extraction

The container uses `gn` (Generate Ninja) and `ninja` to compile the engine for Android ABIs.

### Supported Build Targets
The build script checks the architecture environment variables before starting a build. If a variable is not "0", it executes the corresponding `gn` and `ninja` commands:

*   **ARM64**: Uses `--android-cpu=arm64`. Output: `libflutter_arm64.so`. [Dockerfile:24](), [scripts/build-engine:60]()
*   **ARM**: Uses `--android-cpu=arm`. Output: `libflutter_arm.so`. [Dockerfile:24](), [scripts/build-engine:63]()
*   **x64**: Uses `--android-cpu=x64`. Output: `libflutter_x64.so`. [Dockerfile:24](), [scripts/build-engine:66]()

### Artifact Extraction
Once compilation is complete, the stripped libraries are copied from the internal build directories (e.g., `engine/src/out/android_release_arm64/lib.stripped/libflutter.so`) to the root of the container and finally to the `/t/` volume mount [Dockerfile:24](). This makes the custom `.so` files available on the host machine.

Sources: [Dockerfile:24](), [scripts/build-engine:69-71]()

## Custom Source Modification (WAIT)

The `WAIT` environment variable (defaulting to 4 seconds) provides a critical window for developers to manually modify the engine source code [Dockerfile:13](). 

Since the host directory is mounted to `/t`, and the build process happens inside the container, an engineer can:
1.  Start the container with a high `WAIT` value (e.g., `-e WAIT=300`).
2.  Wait for the "Wait... Change the source code..." message [Dockerfile:24]().
3.  The container environment is accessible, allowing for the injection of custom C++ logic into the Flutter engine (e.g., additional logging or security bypasses) before the heavy `ninja` compilation starts.

Sources: [Dockerfile:13,24]()

## Comparison: Docker vs. Local Script

While `scripts/build-engine` provides a similar workflow for macOS (including iOS support) [scripts/build-engine:1-72](), the `Dockerfile` is optimized for Linux/Android builds.

| Feature | `scripts/build-engine` | `Dockerfile` |
| :--- | :--- | :--- |
| **OS** | macOS [scripts/build-engine:6]() | Ubuntu 22.04 [Dockerfile:1]() |
| **Android Build** | Yes [scripts/build-engine:60-66]() | Yes [Dockerfile:24]() |
| **iOS Build** | Yes [scripts/build-engine:56-57]() | No |
| **Isolation** | None (uses local `brew`) | Full (Containerized) |
| **Reproducibility** | Depends on local environment | High (Locked dependencies) |

Sources: [scripts/build-engine:1-72](), [Dockerfile:1-24]()

---

# Page: Utility Scripts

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

# Page: Engine Hash Management Scripts

# Engine Hash Management Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/REFLUTTER](scripts/REFLUTTER)
- [scripts/enginehash.tmp.csv](scripts/enginehash.tmp.csv)
- [scripts/gen_enginehash.py](scripts/gen_enginehash.py)
- [scripts/gen_enginehash.sh](scripts/gen_enginehash.sh)
- [scripts/get_flutter_engine.py](scripts/get_flutter_engine.py)
- [scripts/get_snapshot_hash.py](scripts/get_snapshot_hash.py)
- [scripts/requirements.txt](scripts/requirements.txt)

</details>



## Purpose and Scope

The Engine Hash Management Scripts are crucial utilities within the reFlutter framework that handle the identification, extraction, and mapping of Flutter engine hashes. These scripts enable reFlutter to determine the correct engine version for a given Flutter application and match it with the appropriate patched engine for reverse engineering purposes.

These scripts focus specifically on hash identification and management. For information about the broader engine version management system, see [Engine Version Management](). For details on using these hashes to build custom Flutter engines, see [Building Custom Flutter Engines]().

## Overview of Hash Management Scripts

The reFlutter repository includes several primary hash-related utility scripts located in the `scripts/` directory:

1.  **gen_enginehash.py**: Generates the foundational `enginehash.tmp.csv` mapping file that connects Flutter versions, engine commits, and snapshot hashes.
2.  **gen_enginehash.sh**: A shell helper used by the Python generator to resolve engine commits via git.
3.  **get_snapshot_hash.py**: A standalone tool to extract snapshot hashes from `libapp.so` files.
4.  **get_flutter_engine.py**: A standalone tool to extract engine commit hashes from `libflutter.so` files.

These scripts work together to create and maintain the hash mapping system that enables reFlutter to identify and process Flutter applications built with different engine versions.

Title: Hash Script Interaction
```mermaid
flowchart TD
    subgraph "Data Generation"
        GEH["gen_enginehash.py"] -->|"calls"| GSH_SH["gen_enginehash.sh"]
        GEH -->|"imports"| ELFF["reflutter.utils.elff"]
        GEH -->|"writes"| CSV_TMP["enginehash.tmp.csv"]
    end

    subgraph "Standalone Extraction"
        GSH_PY["get_snapshot_hash.py"] -->|"scans"| LIBAPP["libapp.so"]
        GFE_PY["get_flutter_engine.py"] -->|"scans"| LIBFLUTTER["libflutter.so"]
    end

    CSV_TMP -.->|"renamed to"| CSV_FINAL["enginehash.csv"]
    LIBAPP -.->|"contains"| SNAP_HASH["Snapshot Hash (32 chars)"]
    LIBFLUTTER -.->|"contains"| ENG_HASH["Engine Commit (40 chars)"]
```
Sources: [scripts/gen_enginehash.py:1-80](), [scripts/get_snapshot_hash.py:1-39](), [scripts/get_flutter_engine.py:1-60]()

## Hash Types and Their Significance

reFlutter works with two primary types of hashes:

1.  **Snapshot Hash**: A 32-character hexadecimal string that uniquely identifies a Flutter application's compiled Dart code (found in `libapp.so`).
2.  **Engine Commit Hash**: A 40-character hexadecimal string that identifies a specific commit in the Flutter engine repository.

The mapping between these hashes and Flutter versions is essential for:
*   Identifying an application's Flutter version.
*   Selecting the correct patched engine for reverse engineering.
*   Ensuring compatibility between the application and reFlutter tools.

## The gen_enginehash.py Script

The `gen_enginehash.py` script creates the `enginehash.tmp.csv` file by orchestrating several steps:

1.  **Repository Setup**: It clones the official Flutter repository into `./flutter` [scripts/gen_enginehash.py:59-62]().
2.  **Metadata Retrieval**: It fetches the release JSON from `storage.googleapis.com` [scripts/gen_enginehash.py:17-19]().
3.  **Engine Resolution**: For each release, it calls `gen_enginehash.sh` to resolve the internal engine version [scripts/gen_enginehash.py:67-68]().
4.  **Snapshot Extraction**: It downloads the corresponding `gen_snapshot` artifact, extracts it, and uses the `elff()` utility to read the snapshot hash [scripts/gen_enginehash.py:36-52]().
5.  **Output**: It writes the results to `enginehash.tmp.csv` [scripts/gen_enginehash.py:72-75]().

Title: gen_enginehash.py Execution Logic
```mermaid
sequenceDiagram
    participant Script as "gen_enginehash.py"
    participant Git as "Git (flutter/flutter)"
    participant Web as "Flutter Infra (GCS)"
    participant SH as "gen_enginehash.sh"
    participant ELFF as "utils.elff"

    Script->>Git: git clone https://github.com/flutter/flutter.git
    Script->>Web: GET releases_linux.json
    loop For each release in JSON
        Script->>SH: ./gen_enginehash.sh <release_hash>
        SH-->>Script: engine_commit
        Script->>Web: Download gen_snapshot (zip)
        Script->>ELFF: elff(gen_snapshot_path)
        ELFF-->>Script: snapshot_hash
        Script->>Script: log_file(version, engine, snapshot)
    end
    Script->>Script: mv enginehash.tmp enginehash.tmp.csv
```
Sources: [scripts/gen_enginehash.py:56-80](), [scripts/gen_enginehash.sh:1-4]()

### Key Functions and Variables

*   **`release_url`**: Points to the Flutter Linux release metadata [scripts/gen_enginehash.py:17-19]().
*   **`snapshot_url`**: Template for downloading the `android-arm64-release` engine artifacts [scripts/gen_enginehash.py:20]().
*   **`get_snapshot_hash(engine_hash)`**: Downloads the engine zip, extracts `gen_snapshot`, and invokes `ELFF()` to extract the hash [scripts/gen_enginehash.py:36-52]().
*   **`cli(command)`**: Helper function to execute shell commands and return decoded stdout [scripts/gen_enginehash.py:31-33]().

## The gen_enginehash.sh Script

This is a minimal bash script used by the Python generator to query the cloned Flutter repository. It uses `git cat-file` to read the `bin/internal/engine.version` file at a specific git ref [scripts/gen_enginehash.sh:3]().

Sources: [scripts/gen_enginehash.sh:1-4]()

## The get_snapshot_hash.py Script

This utility script extracts the snapshot hash from a Flutter application's `libapp.so` file. The snapshot hash is a 32-character hexadecimal string that identifies the compiled Dart code.

### Functionality

The script:
1.  Reads the target file (e.g., `libapp.so`) with `errors="ignore"` [scripts/get_snapshot_hash.py:22]().
2.  Iterates through characters, accumulating strings of `string.printable` characters [scripts/get_snapshot_hash.py:26-29]().
3.  When a string reaches `min_hash_length` (32), it applies a regex: `([a-f\d]{32})` [scripts/get_snapshot_hash.py:31]().
4.  Outputs the first match found [scripts/get_snapshot_hash.py:33-38]().

Sources: [scripts/get_snapshot_hash.py:20-39]()

## The get_flutter_engine.py Script

This script extracts the Flutter engine commit hash from a `libflutter.so` file. The engine hash is a 40-character hexadecimal string.

### Functionality

The script:
1.  Scans the file for 40-character hexadecimal strings [scripts/get_flutter_engine.py:49-50]().
2.  Filters out `excluded_hashes`, which are known placeholder values like `000000...` or `aaaaaa...` [scripts/get_flutter_engine.py:35-42](), [scripts/get_flutter_engine.py:52-53]().
3.  **`is_hash_valid(string_hash)`**: Validates the hash by performing an HTTP GET request to `https://github.com/flutter/flutter/commit/{string_hash}` and checking for a `200` status code [scripts/get_flutter_engine.py:23-27]().
4.  Prints valid hashes to stdout [scripts/get_flutter_engine.py:58-59]().

Sources: [scripts/get_flutter_engine.py:23-60]()

## CSV Format and Structure

The `enginehash.tmp.csv` file (and the production `enginehash.csv`) follows a strict schema:

| Column | Description | Example |
| :--- | :--- | :--- |
| `version` | Flutter SDK version | `3.41.1` |
| `Engine_commit` | 40-char engine commit hash | `3452d735bd38224ef2db85ca763d862d6326b17f` |
| `Snapshot_Hash` | 32-char snapshot hash | `78da37fed6bf1489361a312568249f3f` |

Sources: [scripts/enginehash.tmp.csv:1-2](), [scripts/gen_enginehash.py:57]()

## Usage Examples

### Generating the Engine Hash CSV

To update the local hash database:
```bash
python3 scripts/gen_enginehash.py
```
This script requires the `requests` library [scripts/requirements.txt:1]() and expects to be run from the root of the repository.

### Extracting a Snapshot Hash Standalone

To manually check a `libapp.so`:
```bash
python3 scripts/get_snapshot_hash.py path/to/libapp.so
```
Sources: [scripts/get_snapshot_hash.py:12-15]()

### Extracting an Engine Hash Standalone

To manually check a `libflutter.so`:
```bash
python3 scripts/get_flutter_engine.py path/to/libflutter.so
```
Sources: [scripts/get_flutter_engine.py:14-16]()

---

# Page: Build Scripts

# Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/.gitignore](scripts/.gitignore)
- [scripts/REFLUTTER](scripts/REFLUTTER)
- [scripts/build-engine](scripts/build-engine)
- [scripts/requirements.txt](scripts/requirements.txt)
- [scripts/ssl_x509.cc](scripts/ssl_x509.cc)

</details>



This document details the utility and build scripts within the reFlutter repository responsible for the full lifecycle of custom Flutter engine compilation. These scripts automate dependency management, source patching, and multi-platform compilation (iOS/Android).

## Overview

The primary build orchestration is handled by `scripts/build-engine`, a macOS-specific shell script. It manages the environment setup, retrieves the correct engine source based on a snapshot hash, applies reFlutter-specific patches, and invokes the Google `gn` and `ninja` build systems.

```mermaid
flowchart TD
    subgraph "Preparation Phase"
    A["scripts/build-engine"] --> B["Install Brew Deps"]
    B --> C["Install reFlutter (pip)"]
    C --> D["Clone depot_tools"]
    end

    subgraph "Source Phase"
    D --> E["Clone flutter/flutter"]
    E --> F["reflutter -b HASH (Patching)"]
    F --> G["gclient sync"]
    end

    subgraph "Compilation Phase"
    G --> H["GN (iOS/Android)"]
    H --> I["Ninja Build"]
    I --> J["Artifact Extraction"]
    end
```

Sources: [scripts/build-engine:1-72]()

## The build-engine Script Implementation

The `scripts/build-engine` script follows a strict sequence to ensure the build environment matches the requirements of the Chromium/Flutter build tools.

### 1. Environment and Dependency Initialization
The script begins by reading the target `SNAPSHOT_HASH` from a local file [scripts/build-engine:3-3]() and installing macOS system dependencies via Homebrew, including `ninja`, `python@3.13`, and various libraries for iOS deployment [scripts/build-engine:7-14](). It then installs the local `reflutter` package to ensure the CLI is available for patching [scripts/build-engine:17-19]().

### 2. Source Acquisition and Patching
The script manages three critical directories: `depot_tools` (Chromium build utilities), `engine` (the Flutter source), and `customEngine` (the build workspace).

*   **Commit Resolution**: It uses `reflutter -b "$SNAPSHOT_HASH"` to resolve the correct engine commit and fetches it [scripts/build-engine:40-41]().
*   **Patching**: It invokes `reflutter -b "$SNAPSHOT_HASH" -p` to apply source-level patches (such as `dart.cc` modifications) directly to the engine tree [scripts/build-engine:42-42]().
*   **Marker**: A `REFLUTTER` file is created in the engine root as a reference [scripts/REFLUTTER:1-1](), [scripts/build-engine:43-43]().

### 3. Build Orchestration (GN & Ninja)
The script configures and runs builds for four distinct targets. It explicitly sets the `PATH` to include `depot_tools` for each command.

| Target | GN Flags | Output Artifact |
| :--- | :--- | :--- |
| **iOS** | `--ios --runtime-mode=release` | `Flutter.framework/Flutter` |
| **Android arm64** | `--android --android-cpu=arm64 --runtime-mode=release` | `libflutter_arm64.so` |
| **Android arm** | `--android --android-cpu=arm --runtime-mode=release` | `libflutter_arm.so` |
| **Android x64** | `--android --android-cpu=x64 --runtime-mode=release` | `libflutter_x64.so` |

Sources: [scripts/build-engine:51-71]()

## Supplemental Source Files

The `scripts/` directory contains C++ source files that are used as templates or references for patching the engine's security and logic.

### SSL Verification Bypass (`scripts/ssl_x509.cc`)
This file contains a complete implementation of X509 certificate handling logic. In the context of reFlutter, it serves as a reference for patching BoringSSL/OpenSSL within the Flutter engine to bypass SSL pinning or modify certificate validation behavior [scripts/ssl_x509.cc:1-141]().

### The REFLUTTER Reference
The file `scripts/REFLUTTER` contains the single string `reflutter`. It is used by the build script to tag the engine source tree, allowing the build system or subsequent scripts to verify that the source has been processed by the reFlutter tooling [scripts/REFLUTTER:1-2](), [scripts/build-engine:43-44]().

## Data Flow: From Hash to Artifact

The following diagram illustrates how the `reflutter` CLI interacts with the shell script to drive the build process.

```mermaid
sequenceDiagram
    participant S as scripts/build-engine
    participant R as reflutter CLI
    participant G as Git/GClient
    participant N as Ninja

    S->>R: reflutter -b HASH (get commit)
    R-->>S: Engine Commit Hash
    S->>G: git fetch & reset
    S->>R: reflutter -b HASH -p (apply patches)
    Note over R: Modifies dart.cc, etc.
    S->>G: gclient sync
    S->>N: ninja -C out/ios_release
    N-->>S: Compiled Binary
    S->>S: cp artifact to scripts/
```

Sources: [scripts/build-engine:38-71]()

## Build Requirements Summary

*   **OS**: macOS (required for `xcrun` and iOS framework bundling) [scripts/build-engine:12-12]().
*   **Tools**: `depot_tools` must be in the `PATH` [scripts/build-engine:38-38]().
*   **Python**: Version 3.13 is explicitly requested via brew [scripts/build-engine:8-8]().
*   **Disk Space**: Significant (Engine source and multiple build outputs).

Sources: [scripts/build-engine:1-15]()

---

# Page: Dynamic Analysis with Frida

# Dynamic Analysis with Frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida.js](frida.js)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)

</details>



This document explains how to use Frida, a dynamic instrumentation toolkit, with reFlutter for runtime analysis of Flutter applications. Frida enables you to inspect and modify application behavior at runtime, complementing the static analysis capabilities provided by reFlutter's patching system. For information about the patching process itself, see [Patching Flutter Applications](#2.1).

## Understanding Frida Integration in reFlutter

When a Flutter application is patched with reFlutter, it generates a `dump.dart` file containing class definitions, functions, and crucially, code offsets. These offsets allow Frida to hook into specific functions at runtime to monitor their behavior, inspect arguments, and even modify return values.

### System Mapping: From Code to Dynamic Analysis

The following diagram bridges the "Natural Language Space" of analysis tasks to the "Code Entity Space" of the reFlutter/Frida integration.

**Frida Integration Flow**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
    Task1["Hook Dart Function"]
    Task2["Inspect Arguments"]
    Task3["Trace Execution"]
    end

    subgraph "Code Entity Space"
    DumpFile["dump.dart"]
    FridaScript["frida.js"]
    HookFunc["hookFunc()"]
    DumpArgs["dumpArgs()"]
    BaseSym["_kDartIsolateSnapshotInstructions"]
    end

    Task1 -->|"Uses offset from"| DumpFile
    DumpFile -->|"Input to"| FridaScript
    FridaScript -->|"Calls"| HookFunc
    HookFunc -->|"Uses"| BaseSym
    Task2 -->|"Implemented by"| DumpArgs
    Task3 -->|"Invokes"| FridaScript
```

Sources: [README.md:7-14](), [README.md:109-122](), [frida.js:3-52]()

## The dump.dart File and Code Offsets

The `dump.dart` file is the key link between reFlutter's static patching and Frida's dynamic analysis. It contains offset information that allows Frida to locate functions in memory.

### Structure of dump.dart

The `dump.dart` output provides the relative location of Dart functions:

```dart
Library:'package:anyapp/navigation/DeepLinkImpl.dart' Class: Navigation extends Object {
  Function 'Navigation.': constructor. (dynamic, dynamic, dynamic, dynamic) => NavigationInteractor {
    Code Offset: _kDartIsolateSnapshotInstructions + 0x0000000000009270
  }
}
```

Each function entry contains the library path, class name, function signature, and the code offset relative to the symbol `_kDartIsolateSnapshotInstructions`.

### Finding the Base Address

To use the code offsets with Frida, you must determine the absolute memory address of the `_kDartIsolateSnapshotInstructions` symbol. On Android, this is found within `libapp.so`.

```bash
readelf -Ws libapp.so
```

The `Value` field for this symbol provides the base address to which the `dump.dart` offset is added.

Sources: [README.md:89-95](), [README.md:122-128](), [frida.js:4-26]()

## Using the Included Frida Script

reFlutter includes a `frida.js` script template designed to work with the data produced during the patching process.

### High-Level Script Logic

The script identifies the base address of the Flutter application module (`libapp.so` on Android or `App` on iOS) and attaches an interceptor to the calculated offset.

**Address Resolution Logic**
```mermaid
flowchart TD
    Start["hookFunc()"] --> GetBase["Module.findBaseAddress('libapp.so')"]
    GetBase -->|"Success"| Calc["address.add(dumpOffset)"]
    GetBase -->|"Failure"| TryName["Process.findModuleByName('libapp.so')"]
    TryName -->|"Found"| Calc
    Calc --> Attach["Interceptor.attach(codeOffset, ...)"]
    Attach --> OnEnter["onEnter: dumpArgs()"]
    Attach --> OnLeave["onLeave: log retval"]
```

For detailed instructions on configuring `dumpOffset` and executing the script, see [Using the Frida Script](#6.1).

Sources: [frida.js:3-52](), [README.md:116-120]()

## Creating Custom Frida Scripts

While the provided script serves as a robust helper, complex reverse engineering often requires custom logic. Users can extend the `frida.js` template to implement:

- **Argument Manipulation**: Changing values before they reach the Dart function.
- **Return Value Forging**: Forcing specific results (e.g., bypassing boolean checks).
- **Conditional Hooking**: Only logging data when specific criteria are met.

For a guide on calculating absolute addresses and extending the template for Android and iOS, see [Creating Custom Frida Scripts](#6.2).

Sources: [frida.js:31-51](), [README.md:130-136]()

## Practical Workflow for Dynamic Analysis

1.  **Patch**: Use `reflutter <app>` to generate a patched binary.
2.  **Run**: Execute the app to trigger the creation of `dump.dart` on the device.
3.  **Extract**: Pull `dump.dart` via `adb` (Android) or view Xcode logs (iOS).
4.  **Locate**: Find the target function offset in `dump.dart`.
5.  **Identify**: Find the symbol value of `_kDartIsolateSnapshotInstructions` using `readelf`.
6.  **Execute**: Run `frida -U -f <package> -l frida.js` with the updated `dumpOffset`.

Sources: [README.md:32-42](), [README.md:80-84](), [README.md:97-105](), [frida.js:1-4]()

---

# Page: Using the Frida Script

# Using the Frida Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida.js](frida.js)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)

</details>



This page provides technical instructions on using the included `frida.js` script to perform runtime function hooking and argument inspection in Flutter applications patched by reFlutter.

## Overview

The `frida.js` script is designed to work in tandem with the `dump.dart` file generated by reFlutter's patched engine. It allows researchers to hook Dart functions using the code offsets provided in the dump, providing visibility into function arguments and return values.

```mermaid
graph TD
    subgraph "Preparation Phase"
    A["reflutter <app>"] --> B["Sign & Install App"]
    B --> C["Run App to generate dump.dart"]
    C --> D["Extract dump.dart via ADB/Files"]
    end

    subgraph "Configuration Phase"
    D --> E["Identify Function & Offset in dump.dart"]
    F["readelf -Ws libapp.so"] --> G["Get _kDartIsolateSnapshotInstructions Value"]
    E & G --> H["Calculate dumpOffset (Base + Offset)"]
    H --> I["Update frida.js: var dumpOffset"]
    end

    subgraph "Execution Phase"
    I --> J["frida -U -f <pkg> -l frida.js"]
    J --> K["Interceptor.attach()"]
    K --> L["onEnter: dumpArgs()"]
    K --> M["onLeave: log retval"]
    end
```
Sources: [README.md:72-84](), [README.md:111-128](), [frida.js:1-51]()

## Key Helper Functions

The script utilizes two primary functions to facilitate hooking and memory inspection.

### `hookFunc()`
This is the main entry point called after a 1-second timeout [frida.js:79](). It handles:
*   **Module Resolution**: It attempts to find the base address of the Flutter code. On Android, it looks for `libapp.so`; on iOS, it looks for the `App` module [frida.js:10]().
*   **Address Calculation**: It adds the user-defined `dumpOffset` to the module's base address to find the absolute memory location of the target function [frida.js:25]().
*   **Instrumentation**: It uses `Interceptor.attach` to define `onEnter` and `onLeave` callbacks [frida.js:30-51]().

### `dumpArgs(step, address, bufSize)`
A utility function used to read and display memory contents [frida.js:54-77]().
*   **Implementation**: It uses `Memory.readByteArray` to pull raw bytes from the specified address [frida.js:55]().
*   **Output**: It formats the data using Frida's `hexdump` utility, printing the argument index, memory address, and a hex/ASCII representation [frida.js:57-71]().

Sources: [frida.js:3-77]()

## Implementation and Data Flow

The following diagram maps the JavaScript entities in `frida.js` to the system components they interact with.

```mermaid
contents
graph LR
    subgraph "Frida Script (frida.js)"
    HF["hookFunc()"]
    DA["dumpArgs()"]
    DO["var dumpOffset"]
    AS["var argBufferSize"]
    end

    subgraph "Process Memory"
    LIB["libapp.so / App Module"]
    FUNC["Target Function Address"]
    STK["Stack / Registers (args)"]
    end

    HF -- "Module.findBaseAddress()" --> LIB
    HF -- "DO + LIB.base" --> FUNC
    HF -- "Interceptor.attach()" --> FUNC
    FUNC -- "onEnter(args)" --> DA
    DA -- "Memory.readByteArray()" --> STK
    AS -- "defines length" --> DA
```
Sources: [frida.js:4-10](), [frida.js:25-31](), [frida.js:41](), [frida.js:55]()

## Usage Instructions

### 1. Identify the Offset
Locate the target function in the `dump.dart` file. The file contains function signatures and their relative offsets from the isolate instructions start.
*   **Android**: Retrieve via `adb -d shell "cat /data/data/<PACKAGE_NAME>/dump.dart" > dump.dart` [README.md:83]().
*   **iOS**: Path is printed to Xcode console logs [README.md:99-103]().

### 2. Find the Base Symbol
On Android, use `readelf` to find the value of `_kDartIsolateSnapshotInstructions` within `libapp.so` [README.md:122-128]().
```bash
readelf -Ws libapp.so | grep _kDartIsolateSnapshotInstructions
```

### 3. Configure `frida.js`
Calculate the `dumpOffset` by adding the symbol value from `readelf` to the function offset found in `dump.dart`. Update the variable in the script:
```javascript
// frida.js
var dumpOffset = "0x<CALCULATED_OFFSET>"; // [frida.js:4]
```

### 4. Invocation
Execute Frida using the following pattern to spawn the application and load the script:
```bash
frida -U -f <package_name> -l frida.js
```
Sources: [README.md:116-128](), [frida.js:1-4]()

## Technical Detail: Interceptor Logic

The script automates the inspection of the first 50 potential arguments by wrapping the `dumpArgs` call in a `try-catch` block within `onEnter`. This is necessary because the number of actual arguments for a Dart function varies, and attempting to read invalid memory addresses would otherwise crash the script [frida.js:39-45]().

| Event | Action | Code Reference |
| :--- | :--- | :--- |
| `onEnter` | Iterates 0-49, calling `dumpArgs` for each `args[i]` | [frida.js:31-46]() |
| `onLeave` | Logs the `retval` and performs a `dumpArgs` on the return address | [frida.js:47-50]() |

Sources: [frida.js:30-51]()

---

# Page: Creating Custom Frida Scripts

# Creating Custom Frida Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida.js](frida.js)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)

</details>



## Purpose and Scope

This document provides a technical guide on authoring custom Frida scripts for dynamic analysis of Flutter applications patched via reFlutter. It covers the methodology for extracting function offsets from `dump.dart`, locating the necessary base symbols in the binary, and implementing advanced hooking logic to inspect or modify application behavior at runtime.

Sources: [README.md:109-120](), [frida.js:1-10]()

## Analysis Workflow: From Dump to Hook

The integration between reFlutter's static dumping and Frida's dynamic instrumentation relies on a specific data flow. reFlutter patches the Flutter engine to emit a `dump.dart` file containing the memory layout of the Dart isolate.

### Data Flow and Entity Mapping

The following diagram illustrates how symbols from the codebase and generated artifacts map to the Frida instrumentation process.

**Diagram: Mapping Static Offsets to Runtime Hooks**
```mermaid
graph TD
    subgraph "Static Analysis (reFlutter Engine)"
        A["dump.dart"] -->|"Contains"| B["Function Offset"]
        C["libapp.so / App.framework"] -->|"Contains"| D["_kDartIsolateSnapshotInstructions"]
    end

    subgraph "Dynamic Analysis (Frida)"
        E["Module.findBaseAddress()"] -->|"Locates"| F["libapp.so Base"]
        G["readelf -Ws"] -->|"Finds Value of"| D
        H["Custom Script"] -->|"Calculates"| I["Absolute Address"]
        I -->|"Interceptor.attach()"| J["onEnter / onLeave"]
    end

    B -->|"Added to"| I
    F -->|"Added to"| I
    D -->|"Used as relative base"| B
```
Sources: [README.md:122-128](), [frida.js:3-30]()

## Calculating Target Addresses

### 1. Extracting Offsets from dump.dart
reFlutter modifies `dart.cc` and `app_snapshot.cc` to print class and function signatures along with their code offsets. In the generated `dump.dart`, functions are listed with an offset relative to the start of the Dart instructions snapshot.

Example entry:
`Code Offset: _kDartIsolateSnapshotInstructions + 0x20801C`

Sources: [README.md:12-13](), [README.md:89-93](), [frida.js:4-4]()

### 2. Locating the Base Symbol
The symbol `_kDartIsolateSnapshotInstructions` marks the beginning of the executable code in the Dart snapshot. On Android, this is located within `libapp.so`.

To find the symbol's value:
```bash
readelf -Ws libapp.so | grep _kDartIsolateSnapshotInstructions
```
The `Value` field provides the offset of the instructions snapshot from the start of the ELF file.

Sources: [README.md:122-128]()

### 3. Absolute Address Calculation
The absolute memory address for hooking is calculated as:
`Absolute Address = Module Base Address + Symbol Offset + Function Offset`

In the provided `frida.js` template, `dumpOffset` typically represents the sum of the symbol offset and the function's relative offset.

Sources: [frida.js:4-25]()

## Implementation Details

### Module Resolution
The script must dynamically resolve the base address of the Flutter application logic. This differs by platform:
*   **Android:** `libapp.so` [frida.js:10-14]()
*   **iOS:** `App` (within App.framework) [frida.js:10-10]()

The template uses `Module.findBaseAddress()` or `Process.findModuleByName()` to handle different Frida versions and environments.

Sources: [frida.js:8-22]()

### Argument Inspection (`dumpArgs`)
Because Dart uses a custom calling convention and object representation, standard Frida argument parsing may return raw pointers. The `dumpArgs` function facilitates analysis by performing a memory read at the argument's address.

**Function: dumpArgs(step, address, bufSize)**
*   **Input:** The argument index (`step`), the pointer (`address`), and the number of bytes to read (`bufSize`).
*   **Operation:** Uses `Memory.readByteArray()` to extract raw data. [frida.js:55-55]()
*   **Output:** Formats the data using `hexdump()` for console logging. [frida.js:66-71]()

Sources: [frida.js:54-77]()

### Hooking Lifecycle
The script utilizes `Interceptor.attach` to define logic for two states:
1.  **onEnter:** Triggered before function execution. It iterates through potential arguments (up to 50 in the template) and attempts to dump their memory contents. [frida.js:31-46]()
2.  **onLeave:** Triggered after execution. It captures the return value (`retval`) and performs a memory dump of the resulting object. [frida.js:47-50]()

Sources: [frida.js:30-51]()

## Customizing the Script Template

To extend the script for specific reverse engineering scenarios, researchers can modify the following components:

| Component | Variable/Function | Purpose |
| :--- | :--- | :--- |
| **Target Function** | `dumpOffset` | Update this with the specific offset found in `dump.dart`. [frida.js:4-4]() |
| **Data Depth** | `argBufferSize` | Increase this to capture larger Dart objects or strings. [frida.js:6-6]() |
| **Execution Delay** | `setTimeout` | Adjust the 1000ms delay if the app loads `libapp.so` slowly. [frida.js:79-79]() |

### Advanced: String and Field Extraction
While the base template provides a raw hex dump, custom scripts can be extended to parse Dart's internal `String` or `Smi` (Small Integer) representations by navigating the pointer offsets identified in `dump.dart`.

Sources: [README.md:132-133](), [frida.js:54-72]()

## Execution
Once customized, the script is executed using the Frida CLI:
```bash
frida -U -f <package_name> -l custom_script.js
```
The `-f` flag ensures the script is injected during the spawning of the process, which is critical for hooking early initialization functions.

Sources: [README.md:119-120](), [frida.js:1-1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [SNAPSHOT_HASH](SNAPSHOT_HASH)
- [enginehash.csv](enginehash.csv)
- [frida.js](frida.js)
- [reflutter/Enginer.info](reflutter/Enginer.info)
- [reflutter/__init__.py](reflutter/__init__.py)
- [reflutter/utils.py](reflutter/utils.py)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)
- [scripts/enginehash.tmp.csv](scripts/enginehash.tmp.csv)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the **reFlutter** framework. It serves as a technical reference for engineers onboarding to the project to understand how Flutter's internal structures are mapped and modified.

## Core Concepts

### Snapshot Hash
A unique 32-character hexadecimal identifier extracted from the Flutter application binary (`libapp.so` or `App`). It represents the specific version of the Dart VM snapshot used by the application. reFlutter uses this hash to identify the correct engine version and matching patches.
*   **Implementation**: The `elff()` function in `reflutter/utils.py` performs a regex search `([a-f\d]{32})` on the binary to find this hash.
*   **Code Pointers**: 
    *   [reflutter/utils.py:102-118]() (Extraction logic)
    *   [enginehash.csv:1-66]() (Mapping of hashes to engine commits)

### Engine Commit
The specific Git commit hash of the Flutter engine source code. This is required to synchronize the engine source to the exact state used by a target application before applying reFlutter patches.
*   **Implementation**: Mapped in `enginehash.csv` against the `Snapshot_Hash`.
*   **Code Pointers**:
    *   [reflutter/__init__.py:96-99]() (Usage in `_build_engine`)
    *   [enginehash.csv:1-5]() (Data definition)

### libapp.so / App
The compiled Dart application code. On Android, this is typically `libapp.so` (found in `lib/arm64-v8a/` or `lib/armeabi-v7a/`). On iOS, it is a Mach-O binary named `App` inside the `App.framework`.
*   **Implementation**: reFlutter extracts these from APK/IPA files to determine the snapshot hash.
*   **Code Pointers**:
    *   [reflutter/__init__.py:36-63]() (Extraction logic in `_patch_file`)
    *   [frida.js:10-22]() (Module resolution in Frida)

### _kDartIsolateSnapshotInstructions
A symbol in the `libapp.so` or `App` binary that marks the start of the Dart isolate's executable instructions. Code offsets found in `dump.dart` are relative to this address.
*   **Usage**: Used in Frida scripts to calculate the absolute memory address of a function for hooking.
*   **Code Pointers**:
    *   [README.md:122-128]() (Instructions for finding via `readelf`)
    *   [frida.js:4-4]() (Reference in `dumpOffset` comment)

## Technical Terms & Jargon

### Patch Dump (-p)
A specific build mode that modifies the Flutter engine to output class information, function signatures, and code offsets to a file named `dump.dart` upon application execution.
*   **Implementation**: Triggered by the `-p` flag in the CLI, which passes `patch_dump=True` to `utils.patch_source()`.
*   **Code Pointers**:
    *   [reflutter/__init__.py:120-126]() (CLI Argument definition)
    *   [reflutter/__init__.py:109-109]() (Passing to `patch_source`)

### Invisible Proxying
A Burp Suite configuration required for reFlutter network interception. Since reFlutter patches the socket layer to redirect traffic to a specific IP/Port (default `8083`), Burp must handle the requests without standard proxy headers.
*   **Implementation**: Patched in `socket.cc`.
*   **Code Pointers**:
    *   [README.md:44-52]() (Configuration instructions)
    *   [reflutter/utils.py:128-176]() (IP encoding logic via `convert_ip_fix`)

### Gclient Sync
A tool from Google's `depot_tools` used to manage dependencies for the Flutter engine build. reFlutter uses it to ensure the environment is ready for a custom engine compilation.
*   **Implementation**: Executed during the Docker build or GitHub Actions workflow after resetting the engine to a specific commit.
*   **Code Pointers**:
    *   [.github/workflows/main.yml:43-44]() (CI implementation)
    *   [Dockerfile:24-24]() (Docker implementation)

## System Architecture Mapping

The following diagram bridges the high-level reverse engineering workflow with the specific code entities responsible for each stage.

### Workflow to Code Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Extract Hash"]
        B["Download Patched Engine"]
        C["Repackage App"]
        D["Runtime Analysis"]
    end

    subgraph "Code Entity Space"
        A1["utils.elff()"]
        A2["reflutter.utils.check_libapp_hash()"]
        
        B1["reflutter.utils.replace_flutter_lib()"]
        B2["GitHub Releases (ios-v2-HASH)"]
        
        C1["reflutter.utils.zip_dir()"]
        C2["uber-apk-signer.jar"]
        
        D1["frida.js"]
        D2["dump.dart"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 -- "Downloads from" --> B2
    C --> C1
    C1 -- "Requires" --> C2
    D --> D1
    D1 -- "Uses offsets from" --> D2
```
**Sources:** 
*   [reflutter/utils.py:102-118]()
*   [reflutter/utils.py:71-99]()
*   [reflutter/utils.py:34-69]()
*   [.github/workflows/main.yml:60-68]()
*   [frida.js:1-80]()

### Engine Build Data Flow

This diagram illustrates how a Snapshot Hash is transformed into a custom-built engine artifact.

```mermaid
graph LR
    subgraph "Input"
        SH["Snapshot Hash"]
        EC["Engine_commit"]
    end

    subgraph "Processing (reflutter/__init__.py)"
        BE["_build_engine()"]
        PS["utils.patch_source()"]
    end

    subgraph "Compilation (Dockerfile / CI)"
        GN["gn --android-cpu=arm64"]
        NJ["ninja -C out/android_release_arm64"]
    end

    subgraph "Output"
        SO["libflutter.so"]
        FR["Flutter.framework"]
    end

    SH --> BE
    EC --> BE
    BE --> PS
    PS -- "Modify C++ source" --> GN
    GN --> NJ
    NJ --> SO
    NJ --> FR
```
**Sources:**
*   [reflutter/__init__.py:77-111]()
*   [Dockerfile:24-24]()
*   [.github/workflows/main.yml:46-51]()

## Abbreviations Table

| Abbreviation | Full Name | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **ABI** | Application Binary Interface | Refers to target architectures like `arm64-v8a` or `armeabi-v7a`. | [Dockerfile:14-16]() |
| **ELF** | Executable and Linkable Format | The binary format for `libapp.so`. | [reflutter/utils.py:102]() |
| **IPA** | iOS App Store Package | The target file format for iOS patching. | [reflutter/__init__.py:127]() |
| **APK** | Android Package Kit | The target file format for Android patching. | [reflutter/__init__.py:127]() |
| **GN** | Generate Ninja | Meta-build system used by the Flutter engine. | [Dockerfile:24-24]() |

**Sources:**
*   [reflutter/utils.py:102-118]()
*   [reflutter/__init__.py:120-143]()
*   [Dockerfile:1-28]()