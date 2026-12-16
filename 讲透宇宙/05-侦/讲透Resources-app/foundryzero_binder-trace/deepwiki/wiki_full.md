# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [binder-trace.gif](binder-trace.gif)
- [binder-trace.png](binder-trace.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to binder-trace, a dynamic instrumentation tool for intercepting and parsing Android Binder IPC transactions. It explains what problems binder-trace solves, summarizes its core capabilities, and introduces the major architectural components and their interactions.

For detailed installation instructions, see [Installation and Setup](#2). For usage examples and command-line arguments, see [Usage Guide](#3). For in-depth architectural details, see [Architecture Overview](#4).

---

## What is binder-trace?

binder-trace is a Frida-based tracing tool that intercepts Android Binder IPC messages and deserializes them into human-readable structured data. It functions as "Wireshark for Binder" - providing real-time visibility into inter-process communication on Android devices.

The tool addresses a critical challenge in Android security research and debugging: Binder IPC is the primary mechanism for inter-process communication on Android, but its binary wire format is opaque and difficult to inspect. binder-trace bridges this gap by:

- **Intercepting** Binder transactions at the native layer using Frida hooks
- **Capturing** raw Parcel byte streams and transaction metadata
- **Parsing** the binary data using Android version-specific structure definitions
- **Displaying** parsed transactions in a terminal UI with filtering capabilities

The system consists of two main components: a Python host application that runs on the developer's machine, and a JavaScript hook (`interceptbinder.js`) that runs inside the target Android process via Frida.

**Sources:** [README.md:1-154]()

---

## Core Capabilities

| Capability | Description |
|------------|-------------|
| **Real-time Interception** | Hooks `IPCThreadState::transact` to capture Binder calls as they occur |
| **Bidirectional Tracing** | Captures both `TRANSACT` (calls) and `REPLY` (responses) messages |
| **Parcel Deserialization** | Parses binary Parcel data into structured fields using type information |
| **Version-Specific Parsing** | Supports Android 9-14 with version-specific AIDL interface definitions |
| **Interactive Filtering** | Real-time filtering by interface, method, and transaction type via config files |
| **Terminal UI** | Text-based interface with frequency analysis, transaction history, and field inspection |
| **Custom Type Support** | Override system for complex Parcelable types requiring specialized parsing logic |

**Sources:** [README.md:1-154](), Diagram 1, Diagram 2

---

## System Architecture

The following diagram shows the end-to-end architecture spanning the host machine and Android device:

```mermaid
graph TB
    subgraph Host["Host Machine (Python Application)"]
        __main__["__main__.py<br/>CLI Entry Point"]
        FridaInjector["generator.py<br/>FridaInjector class"]
        on_message["parsing.py<br/>on_message handler"]
        ParcelParser["parcel.py<br/>ParcelParser class"]
        StructureStore["Structure Store<br/>structs/android-X.X.X_rXX/"]
        TUI["TUI<br/>Display Interface"]
        config["config.json<br/>Filter Configuration"]
    end
    
    subgraph Device["Android Device/Emulator"]
        frida_server["frida-server<br/>(root process)"]
        interceptbinder["js/interceptbinder.js<br/>Hook Script"]
        TargetProcess["Target Process<br/>(e.g. com.android.messaging)"]
        BinderDriver["Binder Driver<br/>/dev/binder"]
    end
    
    __main__ -->|"initialize"| FridaInjector
    __main__ -->|"display"| TUI
    config -.->|"filters"| TUI
    
    FridaInjector <-->|"Frida Protocol (TCP)"| frida_server
    frida_server -->|"inject"| interceptbinder
    interceptbinder -->|"attach to process"| TargetProcess
    TargetProcess <-->|"ioctl calls"| BinderDriver
    
    interceptbinder -->|"raw parcel bytes + metadata"| frida_server
    frida_server -->|"message events"| FridaInjector
    FridaInjector -->|"raw data"| on_message
    on_message -->|"deserialize"| ParcelParser
    ParcelParser <-->|"lookup definitions"| StructureStore
    ParcelParser -->|"Block objects"| TUI
```

**Key Data Flow:**

1. **Injection Phase:** `FridaInjector` connects to `frida-server` and injects `interceptbinder.js` into the target process
2. **Interception Phase:** The JavaScript hook intercepts calls to `IPCThreadState::transact` and extracts raw Parcel data
3. **Transport Phase:** Raw bytes and metadata flow from device to host via Frida's message channel
4. **Parsing Phase:** `on_message` receives data, `ParcelParser` deserializes it using `StructureStore` definitions
5. **Display Phase:** Parsed `Block` objects are queued and displayed through the TUI

**Sources:** [README.md:1-154](), Diagram 1, Diagram 2

---

## Component Mapping to Code Entities

This diagram maps the conceptual components to their actual implementations in the codebase:

```mermaid
graph LR
    subgraph Runtime["Runtime Orchestration"]
        CLI["Command Line<br/>__main__.py<br/>main()"]
        Injector["Frida Manager<br/>generator.py<br/>FridaInjector"]
        UI["User Interface<br/>TUI Module"]
    end
    
    subgraph Interception["Device-Side Interception"]
        JSHook["JavaScript Hook<br/>js/interceptbinder.js<br/>Interceptor.attach()"]
    end
    
    subgraph Parsing["Host-Side Parsing"]
        MessageHandler["Message Router<br/>parsing.py<br/>on_message()"]
        Deserializer["Parcel Parser<br/>parcel.py<br/>ParcelParser.parse_element()"]
        DataStructs["Data Model<br/>parsedParcel.py<br/>Field, Block, Direction"]
    end
    
    subgraph Definitions["Structure Definitions"]
        StructFiles["Android Structures<br/>structs/android-X.X.X_rXX/*.struct"]
        Overrides["Custom Parsers<br/>overrides.py<br/>override_IBulkCursor.py<br/>override_IContentProvider.py"]
    end
    
    subgraph Support["Supporting Systems"]
        Constants["Binder Constants<br/>constants.py<br/>VAL_*, FIRST_CALL_TRANSACTION"]
        Errors["Error Handling<br/>parseerror.py<br/>ParseError"]
        Loggers["Logging<br/>loggers.py"]
    end
    
    CLI --> Injector
    CLI --> UI
    Injector --> JSHook
    JSHook --> MessageHandler
    MessageHandler --> Deserializer
    Deserializer --> DataStructs
    Deserializer --> StructFiles
    Deserializer --> Overrides
    Deserializer --> Constants
    Deserializer --> Errors
    CLI --> Loggers
```

**Key Classes and Functions:**

| Component | Code Entity | Primary Responsibility |
|-----------|-------------|----------------------|
| Entry Point | `__main__.py::main()` | Parse arguments, initialize components, start event loop |
| Frida Injector | `generator.py::FridaInjector` | Attach to process, load JavaScript, route messages |
| JavaScript Hook | `js/interceptbinder.js` | Hook native functions, extract Parcel data |
| Message Handler | `parsing.py::on_message()` | Dispatch to TRANSACT/REPLY handlers |
| Parcel Parser | `parcel.py::ParcelParser` | Read typed data from byte streams |
| Data Model | `parsedParcel.py::Block` | Represent parsed transactions as field trees |
| Structure Store | `structs/android-X.X.X_rXX/` | Provide version-specific type definitions |
| Override System | `overrides.py` | Handle complex Parcelable types |

**Sources:** [README.md:1-154](), Diagram 3, Diagram 4

---

## Parsing Pipeline

The following diagram illustrates the complete data transformation pipeline from raw Binder transaction to structured output:

```mermaid
flowchart TD
    A["Binder Transaction<br/>in Target Process"]
    B["interceptbinder.js<br/>Interceptor.attach()"]
    C["Extract Metadata<br/>(interface, code, flags)"]
    D["Read Parcel Memory<br/>Parcel.data()"]
    E["send() to Host<br/>via Frida"]
    
    F["FridaInjector.on_message()<br/>(host-side callback)"]
    G["parsing.on_message()<br/>(dispatch)"]
    H{"Transaction<br/>Type?"}
    I["parse_transact()<br/>(call parsing)"]
    J["parse_reply()<br/>(reply parsing)"]
    
    K["ParcelParser.parse_element()<br/>(recursive deserialization)"]
    L["StructureStore<br/>(lookup type info)"]
    M["Read VAL_* types<br/>(int, string, etc)"]
    N["Read custom Parcelables<br/>(overrides)"]
    
    O["Build Field Tree<br/>(Field objects)"]
    P["Create Block Object<br/>(Block class)"]
    Q["Queue for Display<br/>(to TUI)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|"TRANSACT"| I
    H -->|"REPLY"| J
    I --> K
    J --> K
    K --> L
    K --> M
    K --> N
    M --> O
    N --> O
    O --> P
    P --> Q
```

**Parsing Flow Details:**

1. **Interception:** `Interceptor.attach()` hooks `IPCThreadState::transact` in the target process
2. **Extraction:** JavaScript reads interface descriptor, transaction code, and Parcel memory regions
3. **Transport:** Data sent to host via `send()` message to Python callback
4. **Dispatch:** `on_message()` determines if this is a TRANSACT (call) or REPLY (response)
5. **Type Resolution:** `StructureStore` provides AIDL definitions for the interface/method
6. **Deserialization:** `ParcelParser.parse_element()` recursively reads typed fields according to definitions
7. **Tree Construction:** Individual `Field` objects assembled into hierarchical structure
8. **Output:** `Block` object representing complete transaction queued for TUI display

**Sources:** Diagram 2, Diagram 3

---

## Android Version Compatibility

binder-trace requires Android version-specific structure definitions because Binder interfaces can change between Android releases. The structure system is organized as follows:

```mermaid
graph TD
    UserDevice["User's Android Device<br/>(e.g. Android 11)"]
    CLIArg["-a 11 argument<br/>(version selection)"]
    
    subgraph StructStore["Structure Store Directory"]
        V9["structs/android-9.0.0_r61/"]
        V10["structs/android-10.0.0_r47/"]
        V11["structs/android-11.0.0_r48/"]
        V12["structs/android-12.0.0_r34/"]
        V13["structs/android-13.0.0_r83/"]
        V14["structs/android-14.0.0_r67/"]
    end
    
    SelectedStructs["Selected Structure Set<br/>(android-11.0.0_r48)"]
    Parser["ParcelParser<br/>(uses selected definitions)"]
    
    Success["Correct Parsing<br/>(fields match device)"]
    Failure["Parse Errors<br/>(structure mismatch)"]
    
    UserDevice --> CLIArg
    CLIArg --> V11
    V11 --> SelectedStructs
    SelectedStructs --> Parser
    Parser --> Success
    
    CLIArg -.->|"wrong version"| V12
    V12 -.-> Parser
    Parser -.-> Failure
```

Each structure directory contains `.struct` files defining AIDL interfaces and Parcelable types for that Android version. Mismatches between device version and selected structures can cause parsing failures or incorrect field interpretation.

For details on structure compatibility challenges, see [Android Version Compatibility](#3.2). For adding new structure sets, see [Adding Structure Support](#6.4).

**Sources:** [README.md:149-154](), Diagram 5

---

## Use Cases

binder-trace is designed for the following use cases:

**Security Research:**
- Analyze IPC attack surface of Android applications
- Identify sensitive data transmitted via Binder
- Discover undocumented interfaces and capabilities
- Reverse engineer proprietary service implementations

**Debugging:**
- Trace inter-process communication failures
- Inspect Parcel serialization errors
- Monitor transaction frequency and patterns
- Validate AIDL interface implementations

**Development:**
- Understand system service behavior
- Debug custom Binder services
- Verify transaction ordering and timing
- Test IPC performance characteristics

**Sources:** [README.md:1-10]()

---

## System Requirements

| Requirement | Details |
|-------------|---------|
| **Host Machine** | Python 3.9 or higher |
| **Android Device** | Rooted device or emulator |
| **Frida** | Matching version of `frida` Python package and `frida-server` binary |
| **Optional (Linux)** | `xclip` or `xsel` for clipboard functionality |
| **Android Version** | Supported: Android 9, 10, 11, 12, 13, 14 |

The tool is distributed via PyPI (`pip install binder-trace`) and published under the MIT License.

For detailed setup instructions including frida-server configuration, see [Installation and Setup](#2).

**Sources:** [README.md:14-44](), [LICENSE:1-22]()

---

## Related Documentation

- **[Installation and Setup](#2)** - Complete installation guide including frida-server setup
- **[Usage Guide](#3)** - Command-line arguments and basic usage examples  
- **[Architecture Overview](#4)** - Detailed architectural diagrams and component interactions
- **[Core Components](#5)** - In-depth documentation of each major subsystem
- **[Structure Definition System](#6)** - How version-specific parsing works
- **[Development Guide](#8)** - For contributors and developers extending binder-trace

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)

</details>



This page guides you through the complete installation and setup process for binder-trace, including installing the Python package on your host machine and configuring frida-server on your Android device. For information on running binder-trace after installation, see [Usage Guide](#3). For details on Android version compatibility and structure files, see [Android Version Compatibility](#3.2).

---

## Prerequisites

The following components must be available before installing binder-trace:

| Component | Requirement | Verification Command |
|-----------|-------------|---------------------|
| **Python** | Version ≥ 3.9 | `python --version` |
| **Android Device** | Rooted device or emulator | `adb root` |
| **ADB** | Android Debug Bridge | `adb devices` |
| **Network Access** | For PyPI package download | - |

**Sources:** [README.md:14-21]()

---

## Installation Architecture

The following diagram shows what gets installed where during the setup process:

```mermaid
graph TB
    subgraph HostMachine["Host Machine"]
        PyPI["PyPI Registry<br/>pypi.org"]
        PipInstall["pip install<br/>binder-trace"]
        PythonPkg["Python Package<br/>binder_trace/"]
        
        subgraph InstalledComponents["Installed Components"]
            MainModule["__main__.py<br/>CLI entry point"]
            Generator["generator.py<br/>FridaInjector"]
            Parser["parsing.py<br/>Parsing engine"]
            JSHook["js/interceptbinder.js<br/>Binder hook"]
            Structs["structs/<br/>android-X.X.X_rXX/"]
            Config["config.json<br/>Filter configuration"]
        end
        
        FridaRelease["GitHub<br/>frida/frida/releases"]
        FridaBinary["frida-server<br/>binary download"]
    end
    
    subgraph AndroidDevice["Android Device / Emulator"]
        ADB["ADB Connection"]
        TmpDir["/data/local/tmp/"]
        FridaServer["frida-server<br/>running process"]
        RootAccess["Root Access<br/>Required"]
    end
    
    PyPI --> PipInstall
    PipInstall --> PythonPkg
    PythonPkg --> InstalledComponents
    
    FridaRelease --> FridaBinary
    FridaBinary --> ADB
    ADB --> TmpDir
    TmpDir --> FridaServer
    RootAccess -.->|enables| ADB
    RootAccess -.->|enables| FridaServer
    
    Generator -.->|communicates with| FridaServer
    JSHook -.->|injected by| FridaServer
```

**Diagram: Installation Component Distribution**

**Sources:** [README.md:19-43](), [.github/workflows/publish.yml:1-58]()

---

## Host Machine Installation

### Step 1: Install Optional Dependencies (Linux Only)

For clipboard functionality on Linux systems, install either `xclip` or `xsel`:

```bash
sudo apt-get install xclip
# OR
sudo apt-get install xsel
```

These packages enable the copy-to-clipboard feature (Ctrl+C) within the binder-trace TUI. They are not required for core functionality.

**Sources:** [README.md:23-26]()

### Step 2: Install binder-trace from PyPI

Install the latest version of binder-trace using pip:

```bash
pip install binder-trace
```

This command downloads and installs the binder-trace package along with its Python dependencies, including the frida client library. The package is built and published automatically via the GitHub Actions workflow defined in [.github/workflows/publish.yml:6-58]().

The installation provides the `binder-trace` command-line interface, which serves as the entry point defined in [binder_trace/__main__.py]().

**Sources:** [README.md:28-29](), [.github/workflows/publish.yml:32-38]()

### Step 3: Verify Frida Client Version

Check which version of the frida Python package was installed:

```bash
pip list | grep frida
```

Example output:
```
frida                16.1.4
frida-tools          12.2.1
```

Note the **exact version number** of the `frida` package (e.g., `16.1.4`). This version must match the frida-server binary installed on your Android device.

**Sources:** [README.md:31-32]()

---

## Android Device Setup

### Step 4: Download Matching frida-server Binary

The frida-server version **must exactly match** the frida Python client version:

1. Navigate to the [frida releases page](https://github.com/frida/frida/releases)
2. Locate the release matching your frida version (e.g., `16.1.4`)
3. Download the appropriate binary for your device architecture:
   - `frida-server-VERSION-android-arm64` for 64-bit ARM devices (most modern devices)
   - `frida-server-VERSION-android-arm` for 32-bit ARM devices
   - `frida-server-VERSION-android-x86_64` for x86_64 emulators
   - `frida-server-VERSION-android-x86` for x86 emulators

**Sources:** [README.md:33-33]()

### Step 5: Deploy frida-server to Device

The following sequence diagram illustrates the deployment process:

```mermaid
sequenceDiagram
    participant User
    participant ADB["adb"]
    participant Device["Android Device<br/>/data/local/tmp/"]
    participant Frida["frida-server<br/>process"]
    
    User->>ADB: adb root
    ADB->>Device: Restart adbd as root
    Device-->>ADB: Root access granted
    
    User->>ADB: adb push frida-server /data/local/tmp
    ADB->>Device: Transfer binary
    Device-->>ADB: Transfer complete
    
    User->>ADB: adb shell
    ADB->>Device: Open shell session
    
    User->>Device: chmod u+x /data/local/tmp/frida-server
    Device->>Device: Set execute permission
    
    User->>Device: /data/local/tmp/frida-server
    Device->>Frida: Start frida-server
    Frida-->>Device: Listening on TCP port 27042
    
    Note over Frida: frida-server running<br/>Ready for connections
```

**Diagram: frida-server Deployment Sequence**

Execute the following commands on your host machine:

```bash
# Enable root access for adb
adb root

# Push frida-server to device
adb push frida-server /data/local/tmp

# Open shell on device
adb shell

# Inside the device shell:
chmod u+x /data/local/tmp/frida-server
/data/local/tmp/frida-server
```

After executing the final command, frida-server will start and display:
```
Frida server running on 0.0.0.0:27042
```

Leave this terminal running. The frida-server process must remain active for binder-trace to function. The server listens on TCP port 27042 and accepts connections from the frida client library used by [generator.py]().

**Sources:** [README.md:34-43]()

---

## Verification

### Verify binder-trace Installation

Check that the binder-trace command is available:

```bash
binder-trace -h
```

This should display the help message showing all available command-line arguments. The entry point is defined in [binder_trace/__main__.py]().

### Verify Device Connection

List connected Android devices:

```bash
adb devices
```

Expected output:
```
List of devices attached
emulator-5554   device
```

If your device shows "unauthorized", accept the USB debugging prompt on the device.

### Verify Root Access

Confirm ADB has root access:

```bash
adb root
adb shell id
```

Expected output should include `uid=0(root)`.

### Verify frida-server is Running

From your host machine, list processes using frida-ps:

```bash
frida-ps -U
```

If this command returns a list of processes, frida-server is running correctly and accepting connections. The `-U` flag targets the USB-connected device.

**Sources:** [README.md:46-58](), [README.md:64-78]()

---

## Installation Workflow

The complete installation workflow, from package build to runtime execution:

```mermaid
flowchart TD
    Start["Developer pushes Git tag"]
    
    subgraph CI["GitHub Actions Workflow<br/>.github/workflows/publish.yml"]
        Checkout["Checkout repository"]
        SetupPy["Setup Python 3.10"]
        InstallWheel["Install wheel package"]
        UpdateVer["Update version in setup.py<br/>Replace VERSION_PLACEHOLDER"]
        Build["python setup.py bdist_wheel"]
        Publish["Publish to PyPI<br/>Trusted Publishing"]
        Release["Create GitHub Release<br/>Upload .whl artifact"]
    end
    
    subgraph UserInstall["End User Installation"]
        PipInstall["pip install binder-trace"]
        DownloadPyPI["Download from PyPI"]
        InstallPkg["Install to site-packages"]
        CLIAvailable["binder-trace command available"]
    end
    
    subgraph Runtime["Runtime Execution"]
        UserRun["binder-trace -d device -n proc -a 11"]
        MainEntry["__main__.py<br/>parse arguments"]
        LoadStructs["Load structs/android-11.0.0_r48/"]
        InitFrida["generator.py<br/>FridaInjector.__init__"]
        InjectJS["Inject js/interceptbinder.js"]
        StartParsing["parsing.on_message<br/>Process transactions"]
    end
    
    Start --> Checkout
    Checkout --> SetupPy
    SetupPy --> InstallWheel
    InstallWheel --> UpdateVer
    UpdateVer --> Build
    Build --> Publish
    Build --> Release
    
    Publish --> PipInstall
    PipInstall --> DownloadPyPI
    DownloadPyPI --> InstallPkg
    InstallPkg --> CLIAvailable
    
    CLIAvailable --> UserRun
    UserRun --> MainEntry
    MainEntry --> LoadStructs
    MainEntry --> InitFrida
    InitFrida --> InjectJS
    InjectJS --> StartParsing
```

**Diagram: Complete Installation and Execution Workflow**

This diagram traces the path from source code to running application:

1. **CI Stage**: When a Git tag is pushed, [.github/workflows/publish.yml]() builds a wheel distribution using [setup.py]() and publishes to PyPI
2. **User Install Stage**: Users run `pip install binder-trace`, which downloads from PyPI and makes the CLI available
3. **Runtime Stage**: When users execute `binder-trace`, the flow proceeds through [\_\_main\_\_.py]() → [generator.py]() → [js/interceptbinder.js]() → [parsing.py]()

**Sources:** [.github/workflows/publish.yml:1-58](), [README.md:28-43](), [README.md:59-78]()

---

## Troubleshooting

### frida-server Version Mismatch

**Symptom:** Error when running binder-trace: `Failed to spawn: unable to communicate with remote frida-server`

**Solution:** Ensure frida client and server versions match exactly:
```bash
pip list | grep frida  # Check client version
```
Download the matching frida-server binary from the releases page.

### ADB Connection Issues

**Symptom:** `adb devices` shows device as "offline" or "unauthorized"

**Solution:**
1. Accept the USB debugging prompt on the device
2. Run `adb kill-server && adb start-server`
3. For emulators, ensure the emulator is fully booted

### Root Access Denied

**Symptom:** `adb root` returns `adbd cannot run as root in production builds`

**Solution:** The device must be rooted or use an emulator with root access. Production devices typically cannot be rooted without unlocking the bootloader.

### frida-server Permission Denied

**Symptom:** `/data/local/tmp/frida-server: Permission denied`

**Solution:** Ensure the execute permission was set:
```bash
adb shell chmod u+x /data/local/tmp/frida-server
```

### Missing Python Dependencies

**Symptom:** `ModuleNotFoundError: No module named 'frida'`

**Solution:** Reinstall binder-trace, which includes all dependencies:
```bash
pip install --force-reinstall binder-trace
```

**Sources:** [README.md:34-43]()

---

## Next Steps

After successful installation:

1. **Learn basic usage**: See [Usage Guide](#3) for command-line arguments and starting your first trace
2. **Configure filtering**: See [Configuration and Filtering](#3.1) to customize which Binder transactions are displayed
3. **Understand version requirements**: See [Android Version Compatibility](#3.2) to learn about structure file matching

**Sources:** [README.md:46-153]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [STRUCTURES.md](STRUCTURES.md)
- [binder-trace-after-config.png](binder-trace-after-config.png)
- [binder-trace-before-config.png](binder-trace-before-config.png)
- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)

</details>



## Purpose and Scope

This page explains how to use binder-trace from the command line, including all available arguments, practical examples, and how to interact with the text user interface (TUI). For detailed information about filtering Binder transactions using `config.json`, see [Configuration and Filtering](#3.1). For in-depth discussion of Android version compatibility challenges, see [Android Version Compatibility](#3.2).

---

## Prerequisites

Before running binder-trace, ensure you have:

1. **Python 3.9 or higher** installed
2. **binder-trace installed** via `pip install binder-trace`
3. **A rooted Android device or emulator** with USB debugging enabled
4. **frida-server running** on the target device (see [Installation and Setup](#2))
5. **ADB running as root** (`adb root`)

**Optional (Linux only):** Install `xclip` or `xsel` for clipboard functionality:
```bash
sudo apt-get install xclip
# or
sudo apt-get install xsel
```

Sources: [README.md:14-44]()

---

## Command Structure

The basic command structure for binder-trace is:

```bash
binder-trace [OPTIONS] -a ANDROID_VERSION (-p PID | -n NAME)
```

At minimum, you must specify:
- **Target process:** Either `-p PID` or `-n NAME` (mutually exclusive)
- **Android version:** `-a VERSION` (required for structure compatibility)

Sources: [binder_trace/binder_trace/__main__.py:20-65]()

---

## Command-Line Arguments

The following table describes all available command-line arguments:

| Argument | Required | Description | Example |
|----------|----------|-------------|---------|
| `-p`, `--pid` | Yes* | Process ID to attach to | `-p 8334` |
| `-n`, `--name` | Yes* | Process name to attach to | `-n Messaging` |
| `-a`, `--android-version` | Yes | Android version (9, 10, 11, 12, 13, 14) | `-a 11` |
| `-d`, `--device` | No | Device identifier (defaults to USB device) | `-d emulator-5554` |
| `-s`, `--structpath` | No | Custom path to structure directory | `-s /path/to/structs/android11` |
| `-c`, `--config` | No | Path to configuration file for filtering | `-c config.json` |
| `--spawn` | No | Spawn process before attaching (requires `-n`) | `--spawn -n com.example.app` |
| `-h`, `--help` | No | Display help message | `-h` |

\* Either `-p` or `-n` must be specified, but not both.

### Argument Details

**Process Selection (`-p` or `-n`):**
- Use `-p` when you know the exact process ID
- Use `-n` for process name matching (e.g., "Messaging", "Phone", "Settings")
- Only one of these options can be specified at a time

**Android Version (`-a`):**
- **Critical:** Must match your device's Android version for accurate parsing
- Supported versions: 9, 10, 11, 12, 13, 14
- Loads version-specific structure definitions from the embedded structs directory
- See [Android Version Compatibility](#3.2) for why exact matching matters

**Device Selection (`-d`):**
- Optional; defaults to USB-connected device if only one is present
- Use `adb devices` to list available device identifiers
- Example identifiers: `emulator-5554`, `192.168.1.100:5555`

**Structure Path (`-s`):**
- Optional; overrides default structure directory
- Default path: `binder_trace/structs/{android_version}/`
- Useful for custom structure definitions or testing

**Configuration File (`-c`):**
- Optional; specifies a JSON file with filtering rules
- See [Configuration and Filtering](#3.1) for detailed syntax
- Can be reloaded at runtime with the `r` key

**Spawn Mode (`--spawn`):**
- Spawns the target process before attaching the hook
- **Requires** `-n` option with a valid process identifier
- Useful for capturing startup transactions

Sources: [binder_trace/binder_trace/__main__.py:32-63](), [README.md:46-57]()

---

## Identifying Target Process and Device

### Step 1: List Available Devices

```bash
adb devices
```

Example output:
```
List of devices attached
emulator-5554   device
192.168.1.100:5555  device
```

### Step 2: List Running Processes

Use `frida-ps` to list processes on the target device:

```bash
frida-ps -Ua  # List applications
```

Example output:
```
 PID  Name           Identifier
----  -------------  ----------------------------
8334  Messaging      com.android.messaging
7941  Phone          com.android.dialer
9607  Settings       com.android.settings
```

Or use `adb shell ps` for a full process list.

Sources: [README.md:64-77]()

---

## Running binder-trace

### Basic Example: Attach by Process Name

```bash
binder-trace -d emulator-5554 -n Messaging -a 11
```

This command:
1. Connects to device `emulator-5554`
2. Attaches to the process named "Messaging"
3. Uses Android 11 structure definitions

### Example: Attach by Process ID

```bash
binder-trace -d emulator-5554 -p 8334 -a 13
```

### Example: Using Custom Structure Path

```bash
binder-trace -n Phone -a 12 -s /custom/structs/android-12.1.0_r27
```

### Example: With Configuration File

```bash
binder-trace -n Contacts -a 13 -c ./config.json
```

### Example: Spawn Mode

```bash
binder-trace -n com.android.messaging -a 11 --spawn
```

This spawns the Messaging app and immediately attaches before it starts executing.

### Execution Flow

The following diagram shows how command-line arguments flow through the initialization process:

```mermaid
flowchart TD
    CLI["CLI Invocation<br/>binder-trace -n Messaging -a 11"] --> ArgParse["setupArgParser()<br/>__main__.py:20"]
    ArgParse --> Validate["Argument Validation<br/>__main__.py:68-92"]
    
    Validate --> StructMap["Struct Path Resolution<br/>structs_dict mapping<br/>__main__.py:73-84"]
    StructMap --> StructPath["struct_path<br/>'structs/android11'"]
    
    Validate --> ProcessTarget["Process Target<br/>args.pid or args.name"]
    
    StructPath --> Injector["FridaInjector(target,<br/>struct_path, version, device)<br/>generator.py"]
    ProcessTarget --> Injector
    
    Injector --> Start["injector.start()<br/>Begins interception"]
    Start --> TUI["start_ui(block_queue,<br/>pause_unpause, config)<br/>tui/interface.py"]
    
    TUI --> Display["TUI Display Loop<br/>Renders transactions"]
    
    style CLI fill:#e1f5ff
    style Injector fill:#fff4e1
    style TUI fill:#e1ffe1
```

**Diagram: Command-Line to Runtime Flow** - Shows how CLI arguments are processed through `setupArgParser()` and `FridaInjector` initialization to start the TUI.

Sources: [binder_trace/binder_trace/__main__.py:68-111]()

---

## Understanding the TUI Output

Once binder-trace starts, you'll see a text-based user interface divided into three main panes:

```mermaid
graph TB
    subgraph TUI["Text User Interface"]
        FreqPane["Frequency Pane<br/>(Top)<br/>Shows transaction<br/>frequency by interface/method"]
        TransPane["Transaction Pane<br/>(Middle)<br/>Lists individual<br/>transactions chronologically"]
        DetailPane["Detail Pane<br/>(Bottom)<br/>Shows parsed fields<br/>of selected transaction"]
    end
    
    FreqPane -->|"Select interface"| TransPane
    TransPane -->|"Select transaction"| DetailPane
    
    BlockQueue["block_queue<br/>(from FridaInjector)"] -->|"Supplies<br/>Block objects"| TUI
```

**Diagram: TUI Structure** - The three-pane interface showing the relationship between frequency view, transaction list, and transaction details.

### Pane Descriptions

**Frequency Pane (Top):**
- Groups transactions by interface and method
- Shows call counts for each interface/method combination
- Use `w`/`s` to jump between interfaces
- Press `Enter` to toggle filtering

**Transaction Pane (Middle):**
- Lists individual Binder transactions in chronological order
- Each line shows: timestamp, interface, method, direction (→ or ←)
- Direction indicators:
  - `→` : TRANSACT (call)
  - `←` : REPLY (response)

**Detail Pane (Bottom):**
- Shows the parsed Parcel fields for the selected transaction
- Displays hierarchical structure of data
- Shows data types and values

### Example Output Interpretation

```
android.content.IContentProvider                              Count: 150
  └─ query (Code: 1)                                          Count: 75

Transaction: 2023-10-15 14:32:15.123
→ android.content.IContentProvider::query
  ├─ uri: content://contacts/people/1
  ├─ projection: ["name", "phone"]
  └─ selection: null
```

This shows a `query` call to the Content Provider interface with parsed arguments.

Sources: [README.md:80-148]()

---

## TUI Controls

### Global Controls

These controls work in any pane:

| Key | Action |
|-----|--------|
| `↑` | Move cursor up |
| `↓` | Move cursor down |
| `Shift+↑` | Page up |
| `Shift+↓` | Page down |
| `Home` | Go to top of pane |
| `End` | Go to bottom of pane |
| `Tab` | Switch to next pane |
| `Shift+Tab` | Switch to previous pane |
| `Ctrl+C` | Copy current pane contents to clipboard |
| `Space` | Pause/unpause transaction recording |
| `c` | Clear all transactions |
| `h` | Open help dialog |
| `r` | Reload configuration file (if `-c` was specified) |
| `q` | Quit binder-trace |

### Frequency Pane Controls

Additional controls when the frequency pane is focused:

| Key | Action |
|-----|--------|
| `p` | Toggle sort order (ascending/descending) |
| `w` | Jump to next interface |
| `s` | Jump to previous interface |
| `a` | Enable all filters |
| `n` | Disable all filters |
| `Enter` | Toggle filter for selected interface/method |

Sources: [README.md:80-109]()

---

## Android Version Selection

### Version Mapping

The `-a` flag maps to specific structure directories:

| Flag Value | Structure Directory | AOSP Tag |
|------------|-------------------|----------|
| `9` | `android9` | Android 9 |
| `10` | `android10` | Android 10 |
| `11` | `android11` | Android 11 |
| `12` | `android-12.1.0_r27` | Android 12.1.0 r27 |
| `13` | `android13.0.0-r_49` | Android 13.0.0 r49 |
| `14` | `android-14.0.0_r28` | Android 14.0.0 r28 |

### Why Version Matters

The Android version flag (`-a`) is **critical** because:

1. **Interface method numbering varies** between Android versions
2. **Parcelable structures change** when fields are added/removed
3. **No runtime versioning information** exists in Binder protocol
4. **Incorrect version causes misinterpretation** of transaction data

The following diagram illustrates how version selection affects parsing:

```mermaid
flowchart LR
    Device["Device Running<br/>Android 11"] --> RawData["Raw Parcel Bytes<br/>+ Metadata"]
    
    RawData --> Parser["ParcelParser"]
    
    UserChoice["-a 11 flag"] --> StructLoader["Structure Loader<br/>__main__.py:73-84"]
    StructLoader --> Structs11["structs/android11/"]
    
    Structs11 --> Parser
    Parser --> Correct["✓ Correct Parsing<br/>Method names match<br/>Fields align"]
    
    WrongChoice["-a 12 flag"] -.-> StructLoader2["Structure Loader"]
    StructLoader2 -.-> Structs12["structs/android-12.1.0_r27/"]
    Structs12 -.-> Parser
    Parser -.-> Wrong["✗ Incorrect Parsing<br/>Method names wrong<br/>Fields misaligned"]
    
    style Correct fill:#e1ffe1
    style Wrong fill:#ffe1e1
```

**Diagram: Android Version Impact on Parsing** - Shows how choosing the correct Android version leads to accurate parsing, while version mismatch causes errors.

**Key Points:**
- Always match the `-a` flag to your device's actual Android version
- Check device version with: `adb shell getprop ro.build.version.release`
- Minor version differences (e.g., 11.0 vs 11.1) may work but aren't guaranteed
- For custom ROMs or OEM variants, you may need custom structure files

For detailed information about structure compatibility and how to request custom structure sets, see [Android Version Compatibility](#3.2).

Sources: [binder_trace/binder_trace/__main__.py:73-88](), [README.md:149-154](), [STRUCTURES.md:1-35]()

---

## Typical Workflow

1. **Start frida-server** on the target device
2. **Identify the target** device and process using `adb devices` and `frida-ps`
3. **Launch binder-trace** with appropriate flags
4. **Interact with the target app** to generate Binder transactions
5. **Navigate the TUI** to explore transactions
6. **Apply filters** using the frequency pane or config file (see [Configuration and Filtering](#3.1))
7. **Copy interesting data** using `Ctrl+C`
8. **Quit** with `q` when done

---

## Common Issues

### "Struct path not found"

**Problem:** The structure directory for the specified Android version doesn't exist.

**Solution:** 
- Verify the Android version is one of: 9, 10, 11, 12, 13, 14
- If using `-s`, ensure the custom path exists and contains `.struct` files
- Check that binder-trace was installed correctly

### "Failed to spawn: unable to find process with name '...'"

**Problem:** Using `--spawn` with an invalid process identifier.

**Solution:**
- Ensure the identifier is a valid package name (e.g., `com.android.messaging`)
- Don't use display names like "Messaging" with `--spawn`
- Use `pm list packages` to find valid package names

### No transactions appearing

**Problem:** The TUI is blank or no new transactions are captured.

**Solution:**
- Verify the target process is actually using Binder (system services do)
- Interact with the target app to trigger IPC calls
- Check if the hook attached successfully in the logs
- Verify frida-server is running and accessible

### Incorrect method names or garbled data

**Problem:** Method names don't match expected interface methods, or parsed data is nonsensical.

**Solution:**
- **Most likely cause:** Wrong Android version specified with `-a`
- Verify your device's exact Android version
- See [Android Version Compatibility](#3.2) for detailed troubleshooting

Sources: [binder_trace/binder_trace/__main__.py:86-92](), [README.md:59-77]()

---

## Next Steps

- **To filter transactions**: See [Configuration and Filtering](#3.1) for details on creating `config.json` files
- **Version compatibility issues**: See [Android Version Compatibility](#3.2) for in-depth explanation of structure challenges
- **Architecture overview**: See [Architecture Overview](#4) to understand how the components work together

---

**Sources:**
- [README.md:1-154]()
- [binder_trace/binder_trace/__main__.py:1-115]()
- [STRUCTURES.md:1-35]()

---

# Page: Configuration and Filtering

# Configuration and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binder-trace-after-config.png](binder-trace-after-config.png)
- [binder-trace-before-config.png](binder-trace-before-config.png)
- [binder_trace/binder_trace/config.json](binder_trace/binder_trace/config.json)

</details>



This page describes how to configure binder-trace's filtering system to reduce noise and focus on relevant Binder IPC transactions. Filtering is controlled through a JSON configuration file that can be specified at startup or reloaded during runtime.

For information about the overall usage and command-line arguments, see [Usage Guide](#3). For details on the TUI controls and display, see the README controls section.

---

## Overview

Binder-trace generates large volumes of transaction data as applications communicate via Binder IPC. The filtering system allows you to exclude or include specific transactions based on:

- **Interface name**: The AIDL interface being called (e.g., `android.gui.IDisplayEventConnection`)
- **Method name**: The specific method within the interface (e.g., `requestNextVsync`)
- **Transaction type**: Either `call` (TRANSACT) or `reply` (REPLY)
- **Inclusion mode**: Whether to include or exclude matching transactions

Filters are defined in a JSON configuration file and can be toggled or reloaded without restarting binder-trace.

---

## Configuration File Structure

The configuration file uses JSON format with a single top-level `filters` array. Each filter object specifies matching criteria and whether matches should be included or excluded.

### Basic Structure

```json
{
    "filters": [
        {
            "interface": "android.gui.IDisplayEventConnection",
            "method": "requestNextVsync",
            "type": "",
            "inclusive": false
        }
    ]
}
```

**Sources:** [config.json:1-16]()

### Filter Fields

| Field | Type | Description | Special Values |
|-------|------|-------------|----------------|
| `interface` | string | Full AIDL interface name | `""` matches any interface |
| `method` | string | Method name within interface | `""` matches any method |
| `type` | string | Transaction direction | `""` matches both, `"call"` for TRANSACT, `"reply"` for REPLY |
| `inclusive` | boolean | Filter behavior | `false` excludes matches, `true` includes only matches |

**Sources:** [config.json:2-15](), [README.md:111-112]()

---

## Filter Matching Logic

Filters are evaluated in the order they appear in the configuration file. Each transaction is tested against all filters according to the following logic:

```mermaid
flowchart TD
    Start["Transaction Event"]
    LoadFilters["Load Filters from config.json"]
    CheckInterface{"Does interface<br/>match or ''?"}
    CheckMethod{"Does method<br/>match or ''?"}
    CheckType{"Does type<br/>match or ''?"}
    CheckInclusive{"inclusive == false?"}
    Exclude["Exclude Transaction<br/>(filtered out)"]
    Include["Include Transaction<br/>(displayed)"]
    NextFilter["Check Next Filter"]
    Display["Display Transaction"]
    
    Start --> LoadFilters
    LoadFilters --> CheckInterface
    CheckInterface -->|No| NextFilter
    CheckInterface -->|Yes| CheckMethod
    CheckMethod -->|No| NextFilter
    CheckMethod -->|Yes| CheckType
    CheckType -->|No| NextFilter
    CheckType -->|Yes| CheckInclusive
    CheckInclusive -->|Yes| Exclude
    CheckInclusive -->|No| Include
    NextFilter --> CheckInterface
    Exclude --> Start
    Include --> Display
```

**Sources:** [README.md:111-147](), [config.json:1-16]()

### Matching Rules

1. **Empty String Wildcard**: An empty string `""` in any field acts as a wildcard, matching all values
2. **Exact Matching**: Non-empty strings must match exactly (case-sensitive)
3. **Conjunction**: All non-empty fields must match for the filter to apply
4. **First Match Wins**: The first filter that matches determines the outcome

### Field Behavior

```mermaid
graph LR
    subgraph "Filter Specification"
        F1["interface: 'android.gui.IDisplayEventConnection'"]
        F2["method: 'requestNextVsync'"]
        F3["type: ''"]
        F4["inclusive: false"]
    end
    
    subgraph "Matching Logic"
        M1["Interface must be exactly<br/>'android.gui.IDisplayEventConnection'"]
        M2["Method must be exactly<br/>'requestNextVsync'"]
        M3["Type can be 'call' or 'reply'<br/>(wildcard)"]
        M4["Exclude if all match"]
    end
    
    F1 --> M1
    F2 --> M2
    F3 --> M3
    F4 --> M4
```

**Sources:** [config.json:3-8](), [README.md:111-112]()

---

## Example Configurations

### Example 1: Filter High-Frequency VSync Events

VSync events can dominate the transaction log. This filter excludes them:

```json
{
    "filters": [
        {
            "interface": "android.gui.IDisplayEventConnection",
            "method": "requestNextVsync",
            "type": "",
            "inclusive": false
        }
    ]
}
```

**Behavior**: Excludes all `requestNextVsync` calls on `IDisplayEventConnection`, regardless of whether they are TRANSACT or REPLY.

**Sources:** [config.json:3-8](), [README.md:126-128]()

### Example 2: Filter All Calls to an Interface

To exclude all TRANSACT operations on a noisy interface while keeping REPLYs:

```json
{
    "filters": [
        {
            "interface": "android.content.IContentProvider",
            "method": "",
            "type": "call",
            "inclusive": false
        }
    ]
}
```

**Behavior**: Excludes all methods on `IContentProvider` when they are TRANSACT (call) operations, but shows REPLY operations.

**Sources:** [config.json:9-14](), [README.md:132-135]()

### Example 3: Multiple Filters

Filters are processed sequentially. Combine multiple patterns:

```json
{
    "filters": [
        {
            "interface": "android.gui.IDisplayEventConnection",
            "method": "requestNextVsync",
            "type": "",
            "inclusive": false
        },
        {
            "interface": "android.content.IContentProvider",
            "method": "",
            "type": "call",
            "inclusive": false
        },
        {
            "interface": "android.os.IPowerManager",
            "method": "acquireWakeLock",
            "type": "",
            "inclusive": false
        }
    ]
}
```

**Behavior**: Applies all three exclusion rules, filtering out VSync events, ContentProvider calls, and WakeLock acquisitions.

**Sources:** [config.json:1-16]()

---

## Runtime Controls

The TUI provides keyboard controls for manipulating filters without editing the configuration file:

```mermaid
graph TD
    subgraph "Filter Control Keys"
        R["'r' key<br/>Reload Config"]
        A["'a' key<br/>Enable All Filters"]
        N["'n' key<br/>Disable All Filters"]
        Enter["'enter' key<br/>Toggle Selected Filter"]
    end
    
    subgraph "Frequency Pane"
        List["Interface/Method List"]
        Selected["Selected Item"]
    end
    
    subgraph "Effect"
        ReloadFile["Re-read config.json<br/>Apply new filters"]
        AllOn["Activate all filters<br/>Maximum filtering"]
        AllOff["Deactivate all filters<br/>Show everything"]
        ToggleOne["Enable/disable filter<br/>for selected item"]
    end
    
    R --> ReloadFile
    A --> AllOn
    N --> AllOff
    Enter --> ToggleOne
    List --> Selected
    Selected --> Enter
```

### Interactive Filter Control

| Key | Action | Scope |
|-----|--------|-------|
| `r` | Reload configuration file | Global - re-reads `config.json` |
| `a` | Enable all filters | Frequency pane only |
| `n` | Disable all filters | Frequency pane only |
| `enter` | Toggle filter for selected item | Frequency pane - current selection |

**Sources:** [README.md:97](), [README.md:103-108]()

---

## Configuration File Location

### Specifying Config at Startup

Use the `-c` argument to specify a custom configuration file:

```bash
binder-trace -d emulator-5554 -n Messaging -a 11 -c /path/to/custom_config.json
```

### Default Configuration

If no `-c` argument is provided, binder-trace uses the default configuration:
- **Location**: [binder_trace/binder_trace/config.json:1-16]()
- **Default Filters**: Two example filters (VSync and ContentProvider)

**Sources:** [README.md:56](), [README.md:142]()

---

## Filter Application Flow

The following diagram shows how configuration flows from file to display:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Entry<br/>(__main__.py)"
    participant Config as "config.json"
    participant TUI as "TUI Display"
    participant FilterEngine as "Filter Engine"
    participant Blocks as "Block Queue"
    
    User->>CLI: Start with -c config.json
    CLI->>Config: Load filters
    Config-->>CLI: Return filter list
    CLI->>TUI: Initialize with filters
    
    loop For Each Transaction
        Blocks->>FilterEngine: New Block
        FilterEngine->>FilterEngine: Test against filters
        alt Matches exclusion filter
            FilterEngine->>FilterEngine: Discard Block
        else No match or inclusion filter
            FilterEngine->>TUI: Pass Block to display
        end
    end
    
    User->>TUI: Press 'r' to reload
    TUI->>Config: Re-read filters
    Config-->>TUI: Updated filter list
    TUI->>FilterEngine: Apply new filters
```

**Sources:** [README.md:56](), [README.md:97]()

---

## Best Practices

### 1. Start Broad, Then Narrow

Begin with no filters to see all traffic, then add exclusions for high-frequency, low-interest interfaces:

```json
{
    "filters": [
        {
            "interface": "android.gui.IDisplayEventConnection",
            "method": "",
            "type": "",
            "inclusive": false
        }
    ]
}
```

### 2. Use Type-Specific Filters

Separate TRANSACT and REPLY filtering to maintain visibility into responses:

```json
{
    "filters": [
        {
            "interface": "android.content.IContentProvider",
            "method": "",
            "type": "call",
            "inclusive": false
        }
    ]
}
```

This excludes outgoing calls but shows incoming replies, useful for understanding data flow.

### 3. Method-Specific Filtering for Noisy Interfaces

Instead of filtering entire interfaces, target specific noisy methods:

```json
{
    "filters": [
        {
            "interface": "android.os.IServiceManager",
            "method": "checkService",
            "type": "",
            "inclusive": false
        }
    ]
}
```

### 4. Leverage Runtime Reload

Keep the configuration file open in an editor while running binder-trace. Make changes and press `r` to reload without restarting the tool.

### 5. Comment Strategy

JSON doesn't support comments, so maintain a separate documentation file or use descriptive filenames:

- `config_minimal.json` - Few filters, maximum visibility
- `config_focused_ui.json` - Filters for UI/graphics debugging
- `config_network_only.json` - Shows network-related interfaces

**Sources:** [README.md:111-147]()

---

## Common Filtering Scenarios

### Scenario 1: Graphics/Display Debugging

Focus on SurfaceFlinger and graphics interfaces:

```json
{
    "filters": [
        {
            "interface": "android.gui.IDisplayEventConnection",
            "method": "requestNextVsync",
            "type": "",
            "inclusive": false
        },
        {
            "interface": "android.content.IContentProvider",
            "method": "",
            "type": "",
            "inclusive": false
        },
        {
            "interface": "android.os.IPowerManager",
            "method": "",
            "type": "",
            "inclusive": false
        }
    ]
}
```

### Scenario 2: ContentProvider Analysis

Show only ContentProvider traffic:

```json
{
    "filters": [
        {
            "interface": "android.content.IContentProvider",
            "method": "",
            "type": "",
            "inclusive": true
        }
    ]
}
```

**Note**: When `inclusive: true`, only matching transactions are shown (whitelist mode).

### Scenario 3: Excluding High-Volume Services

Filter out system services that generate excessive traffic:

```json
{
    "filters": [
        {
            "interface": "android.app.IActivityManager",
            "method": "",
            "type": "call",
            "inclusive": false
        },
        {
            "interface": "android.view.IWindowManager",
            "method": "",
            "type": "call",
            "inclusive": false
        }
    ]
}
```

**Sources:** [README.md:115-147]()

---

## Troubleshooting

### Filters Not Applied

**Problem**: Changes to `config.json` don't affect displayed transactions.

**Solution**: 
1. Ensure you've reloaded the config with the `r` key
2. Verify the file path specified with `-c` is correct
3. Check JSON syntax is valid (no trailing commas, proper quotes)

### All Transactions Filtered Out

**Problem**: No transactions appear in the TUI.

**Solution**:
1. Press `n` to disable all filters temporarily
2. Check `inclusive: true` filters - these act as whitelists
3. Verify interface/method names match exactly (case-sensitive)

### Unknown Interface Names

**Problem**: Not sure what interface names to filter.

**Solution**:
1. Run binder-trace without filters initially
2. Observe the Frequency pane to see common interface names
3. Use the frequency counts to identify high-volume interfaces
4. Add filters incrementally

**Sources:** [README.md:97](), [README.md:103-108]()

---

## Related Configuration

### Command-Line Integration

Filtering works in conjunction with other command-line options:

```bash
# Specify device, process, Android version, and config
binder-trace -d emulator-5554 \
             -n Messaging \
             -a 11 \
             -c ./my_filters.json
```

### TUI Panes Affected

Filters affect what appears in:
- **Transaction List**: Filtered transactions don't appear
- **Frequency Pane**: Counts reflect only visible (unfiltered) transactions
- **Detail Panes**: Only unfiltered transactions can be inspected

**Sources:** [README.md:46-58](), [README.md:77-78]()

---

## Summary

The configuration and filtering system provides flexible control over which Binder transactions are displayed:

1. **JSON Configuration**: Define persistent filter rules in `config.json`
2. **Four-Field Matching**: Combine interface, method, type, and inclusion mode
3. **Runtime Control**: Toggle and reload filters without restarting
4. **Flexible Strategies**: Use exclusion (blacklist) or inclusion (whitelist) approaches

Effective filtering is essential for productive use of binder-trace on real-world applications with high transaction volumes.

**Sources:** [README.md:110-154](), [config.json:1-16]()

---

# Page: Android Version Compatibility

# Android Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [STRUCTURES.md](STRUCTURES.md)

</details>



## Purpose and Scope

This page explains the critical challenge of Android version compatibility in binder-trace and why exact version matching is essential for accurate Binder transaction parsing. It covers the technical reasons why Binder interfaces lack cross-version compatibility, how to select the appropriate Android version when running binder-trace, and strategies for obtaining structure definitions when your device version is not supported.

For information about filtering transactions once they are parsed, see [Configuration and Filtering](#3.1). For details on the structure definition system architecture, see [Structure Definition System](#6).

*Sources: [README.md:149-153](), [STRUCTURES.md:1-35]()*

---

## The Core Compatibility Problem

Android Binder interfaces do not provide runtime version information or maintain backward/forward compatibility between builds. Unlike network protocols or file formats that use version headers, Binder transactions are simply byte streams interpreted according to compile-time structure definitions that can change arbitrarily between Android releases.

The problem manifests in two primary areas:

| **Component** | **Issue** | **Impact** |
|---------------|-----------|------------|
| **AIDL Interfaces** | Method numbers assigned by definition order | Adding/removing/reordering methods invalidates all transaction codes |
| **Parcelable Structures** | Field layout determined by write order | Adding/removing/reordering fields corrupts deserialization |

This means that structure definitions extracted from Android 11 source code will **not** correctly parse Binder transactions from an Android 12 device, even if the interfaces appear similar.

*Sources: [STRUCTURES.md:3-7](), [README.md:151-152]()*

---

## AIDL Method Numbering Example

AIDL interfaces assign integer transaction codes to methods based on their definition order in the source file. Consider this evolution across two Android releases:

```mermaid
graph LR
    subgraph "Android Release N"
        A1["IRemoteService<br/>interface definition"]
        A2["getPid()<br/>Transaction Code: 0"]
        A3["getName()<br/>Transaction Code: 1"]
        A1 --> A2
        A1 --> A3
    end
    
    subgraph "Android Release N+1"
        B1["IRemoteService<br/>interface definition"]
        B2["getId()<br/>Transaction Code: 0<br/>(NEW)"]
        B3["getPid()<br/>Transaction Code: 1<br/>(SHIFTED)"]
        B4["getName()<br/>Transaction Code: 2<br/>(SHIFTED)"]
        B1 --> B2
        B1 --> B3
        B1 --> B4
    end
    
    subgraph "binder-trace Parsing"
        C1["Device running<br/>Release N+1"]
        C2["Structures from<br/>Release N"]
        C3["Transaction Code 1<br/>received"]
        C4["Incorrectly parsed<br/>as getName()"]
        C5["Actually is<br/>getPid()"]
        
        C1 --> C3
        C2 --> C3
        C3 --> C4
        C3 -.->|"correct parsing"| C5
    end
```

**Version N Interface:**
```java
interface IRemoteService {
    int getPid();      // Code 0
    String getName();  // Code 1
}
```

**Version N+1 Interface:**
```java
interface IRemoteService {
    int getId();       // Code 0 (NEW - inserted at top)
    int getPid();      // Code 1 (shifted from 0)
    String getName();  // Code 2 (shifted from 1)
}
```

If binder-trace uses structures from Version N to parse transactions from a Version N+1 device, transaction code 1 will be misidentified as `getName()` when it is actually `getPid()`. All subsequent parsing of arguments and return values will fail or produce garbage data.

*Sources: [STRUCTURES.md:5-24]()*

---

## Implications for binder-trace

The structure definition system in binder-trace maintains separate structure sets for each major Android version (9 through 14). These are located in version-specific directories and loaded at runtime based on user specification:

```mermaid
graph TD
    subgraph "User Specification"
        U1["binder-trace CLI<br/>-a flag"]
        U2["Android version<br/>selection"]
    end
    
    subgraph "Structure Storage"
        S9["structs/android-9"]
        S10["structs/android-10"]
        S11["structs/android-11"]
        S12["structs/android-12"]
        S13["structs/android-13"]
        S14["structs/android-14"]
    end
    
    subgraph "Runtime Loading"
        L1["parsing.on_message<br/>function"]
        L2["ParcelParser<br/>instance"]
        L3["StructureStore<br/>version-specific"]
    end
    
    subgraph "Parsing Outcome"
        O1["Correct version<br/>match"]
        O2["Accurate parsing<br/>of transactions"]
        O3["Version mismatch"]
        O4["ParseError or<br/>incorrect data"]
    end
    
    U1 --> U2
    U2 --> S11
    S9 -.->|"available"| L3
    S10 -.->|"available"| L3
    S11 -->|"loaded"| L3
    S12 -.->|"available"| L3
    S13 -.->|"available"| L3
    S14 -.->|"available"| L3
    
    L3 --> L1
    L1 --> L2
    L2 --> O1
    L2 --> O3
    O1 --> O2
    O3 --> O4
```

The tool **cannot** automatically detect the Android version from the device. Users must explicitly specify the version using the `-a` flag, and selecting the wrong version will result in parsing failures or misleading output.

*Sources: [README.md:54](), [STRUCTURES.md:26-28]()*

---

## Specifying Android Version with -a Flag

The `-a` command-line argument accepts integer values corresponding to Android major versions:

| **Flag Value** | **Android Version** | **Structure Path** |
|----------------|---------------------|-------------------|
| `9` | Android 9 (Pie) | Default structures for Android 9 |
| `10` | Android 10 (Q) | Default structures for Android 10 |
| `11` | Android 11 (R) | Default structures for Android 11 |
| `12` | Android 12 (S) | Default structures for Android 12 |
| `13` | Android 13 (T) | Default structures for Android 13 |
| `14` | Android 14 (U) | Default structures for Android 14 |

**Example usage:**

```bash
# Attach to Messaging app on Android 11 emulator
binder-trace -d emulator-5554 -n Messaging -a 11

# Attach to Settings app on Android 13 device
binder-trace -d emulator-5554 -n Settings -a 13
```

The `-a` flag is **mandatory** unless a custom structure path is provided via `-s`. Without version specification, binder-trace cannot load the appropriate structure definitions.

*Sources: [README.md:54](), [README.md:77](), [README.md:142]()*

---

## Structure Loading Process

When binder-trace starts, the structure loading sequence proceeds as follows:

```mermaid
sequenceDiagram
    participant CLI as "__main__.py<br/>CLI entry"
    participant Gen as "generator.py<br/>FridaInjector"
    participant Parse as "parsing.py<br/>on_message"
    participant Store as "StructureStore<br/>version-specific"
    participant Files as "structs/<br/>android-X.X.X_rXX"
    
    CLI->>Gen: initialize with -a flag
    Gen->>Parse: pass Android version
    Parse->>Store: load_structures(version)
    Store->>Files: read .struct files
    Files-->>Store: structure definitions
    Store-->>Parse: StructureStore instance
    
    Note over Parse,Store: Ready to parse with<br/>version-specific definitions
    
    Parse->>Parse: receive Binder transaction
    Parse->>Store: lookup interface by name
    Store-->>Parse: method definitions
    Parse->>Parse: deserialize Parcel data
```

The `StructureStore` (referenced in the parsing pipeline) maintains mappings from interface names to method definitions and from Parcelable type names to field layouts. When a Binder transaction arrives, the parser queries this store to determine how to interpret the raw byte stream.

**Key files involved:**
- Structure files: `structs/android-X.X.X_rXX/*.struct`
- Loading logic: structure store initialization (referenced in parsing engine)
- Usage: [parsing.py]() (on_message function orchestrates structure lookups)

*Sources: [README.md:54-56](), Diagram 5 from high-level architecture*

---

## Version Mismatch Scenarios

When the selected Android version does not match the target device, parsing failures manifest in several ways:

### Scenario 1: Method Misidentification

```mermaid
graph TD
    T1["Binder transaction<br/>Transaction Code: 5"]
    S1["Structure definition<br/>Method 5: getStatus()"]
    D1["Device reality<br/>Method 5: clearCache()"]
    R1["Parser reads arguments<br/>for getStatus()"]
    R2["Actual Parcel contains<br/>clearCache() arguments"]
    E1["ParseError:<br/>type mismatch or<br/>unexpected bytes"]
    
    T1 --> S1
    T1 -.->|"actual"| D1
    S1 --> R1
    D1 -.-> R2
    R1 --> E1
    R2 -.-> E1
```

### Scenario 2: Field Layout Corruption

For Parcelable structures, mismatched field ordering causes incorrect data extraction:

| **Structure Field Order** | **Device Field Order** | **Result** |
|---------------------------|------------------------|------------|
| 1. String name | 1. int id | String parser reads int bytes → garbage |
| 2. int id | 2. String name | Int parser reads string length → wrong value |
| 3. boolean active | 3. boolean active | May parse correctly by chance |

### Scenario 3: Unknown Interfaces

If the device uses Binder interfaces not present in the selected structure set, the parser will display the raw interface name but cannot deserialize method arguments:

```
Interface: com.vendor.custom.IPrivateService
Method: <unknown transaction code 7>
Data: [raw hex bytes - unparsed]
```

*Sources: [STRUCTURES.md:24-26](), Diagram 5 from high-level architecture*

---

## Obtaining Compatible Structures

When the default structure sets do not match your device, you have three options:

### Option 1: Wait for Official Updates

The binder-trace maintainers periodically generate new structure sets when:
- A new major Android version is released
- Significant changes are detected in core Binder interfaces
- Multiple users report compatibility issues

Check the [GitHub releases page](https://github.com/foundryzero/binder-trace/releases) for announcements of new structure sets.

### Option 2: Request Custom Structure Generation

If you know the specific AOSP build tag your device is based on, you can request structure generation:

```mermaid
graph LR
    U1["User identifies<br/>AOSP tag"]
    U2["Create GitHub issue<br/>with tag information"]
    U3["Maintainers verify<br/>AOSP tag availability"]
    U4["Structure generation<br/>from AOSP source"]
    U5["Structures added<br/>to repository"]
    U6["User updates<br/>binder-trace"]
    
    U1 --> U2
    U2 --> U3
    U3 --> U4
    U4 --> U5
    U5 --> U6
```

**Required information:**
- AOSP tag from [official builds list](https://source.android.com/docs/setup/about/build-numbers#source-code-tags-and-builds)
- Device model and manufacturer
- Any custom ROM information if applicable

**Note:** Maintainer response time is not guaranteed. The recommendation is to "respond well to politeness and flattery."

### Option 3: Manual Structure Modification

For minor version mismatches (e.g., point releases within the same major version), you may be able to manually adjust structure files:

**Use case:** One or two methods were added/removed from an interface you care about.

**Approach:**
1. Identify the affected `.struct` file in `structs/android-X.X.X_rXX/`
2. Locate the interface definition
3. Adjust method transaction codes to match observed behavior
4. Use `-s` flag to point to your modified structure directory

**Warning:** This approach requires deep understanding of the structure file format and is error-prone. It is **not recommended** for comprehensive version mismatches.

*Sources: [STRUCTURES.md:26-33](), [README.md:55](), [README.md:62]()*

---

## Best Practices for Version Selection

### Determining Your Device's Android Version

**Method 1: ADB Command**
```bash
adb shell getprop ro.build.version.release
# Output: 11
```

**Method 2: Device Settings**
- Navigate to: Settings → About Phone → Android Version
- Note the major version number (ignore point releases)

**Method 3: Build Fingerprint**
```bash
adb shell getprop ro.build.fingerprint
# Output: google/redfin/redfin:11/RQ3A.210805.001.A1/7474174:user/release-keys
#                             ^^
#                        major version
```

### Selecting the Closest Match

| **Device Version** | **Recommended -a Flag** | **Rationale** |
|--------------------|-------------------------|---------------|
| Android 11 (exact) | `-a 11` | Exact match - best accuracy |
| Android 11.0.1 | `-a 11` | Point releases rarely change Binder structures |
| Android 10 (custom ROM) | `-a 10` | Try official version first |
| Android 14 QPR1 | `-a 14` | Quarterly releases use same base structures |
| Android 15 (preview) | Try `-a 14` first | May work if interfaces unchanged |

### Validation Strategy

After starting binder-trace with a selected version:

1. **Check for parse errors**: Monitor the error rate in initial transactions
2. **Verify known interfaces**: Look for familiar interfaces (e.g., `android.content.IContentProvider`)
3. **Test method names**: Ensure method names align with expected app behavior
4. **Compare transaction counts**: Unusual frequency patterns may indicate misidentification

If you observe high error rates or nonsensical method names, try an adjacent Android version or request custom structures.

*Sources: [README.md:62](), [STRUCTURES.md:26-35]()*

---

## Limitations and Expectations

The binder-trace documentation explicitly states that **"100% accuracy probably isn't achievable"** across Android's fragmented ecosystem. This is a fundamental limitation, not a bug.

**Why perfect accuracy is impossible:**

1. **Device fragmentation**: Thousands of device models with custom modifications
2. **Vendor customization**: OEMs add proprietary Binder interfaces
3. **ROM variations**: Custom ROMs may backport or modify interfaces
4. **Security patches**: Monthly patches sometimes alter interface behavior
5. **Regional builds**: Same Android version may differ by market

**Realistic expectations:**

- **Core AOSP interfaces**: High accuracy (90%+) for standard Android services
- **Vendor interfaces**: Unknown without custom structure generation
- **Deprecated interfaces**: May not be present in newer structure sets
- **Experimental features**: Preview/beta Android versions have limited support

The majority of interfaces and data types remain stable across minor releases, so even imperfect structure matching typically provides sufficient accuracy for security research and reverse engineering tasks.

*Sources: [STRUCTURES.md:34-35](), [README.md:151-152]()*

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)
- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)
- [binder_trace/binder_trace/js/interceptbinder.js](binder_trace/binder_trace/js/interceptbinder.js)
- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of binder-trace's architecture, explaining how components are organized, how they interact, and how data flows through the system from Binder interception on an Android device to parsed output in the terminal UI.

For detailed information about specific components, see:
- CLI argument parsing and initialization: [#5.1](#5.1)
- Frida injection mechanics: [#5.2](#5.2)
- JavaScript hooking implementation: [#5.3](#5.3)
- Parsing engine details: [#5.4](#5.4)
- Parcel deserialization logic: [#5.5](#5.5)
- Structure definition system: [#6](#6)

## System Boundaries

binder-trace operates across two distinct environments connected via Frida's client-server architecture:

| Environment | Components | Runtime |
|-------------|------------|---------|
| **Host Machine** | Python application, Frida client library | CPython 3.9-3.13 |
| **Android Device** | frida-server, JavaScript hook, target process | Android 9-14 |

The host machine runs the complete Python application including the CLI, parsing engine, structure store, and terminal UI. The Android device runs frida-server as a root process, which injects the JavaScript hook into the target process to intercept Binder IPC calls.

**Sources:** [binder_trace/binder_trace/__main__.py:1-115](), [binder_trace/binder_trace/generator.py:1-121]()

## High-Level Architecture

```mermaid
graph TB
    subgraph HostMachine["Host Machine"]
        MainPy["__main__.py<br/>setupArgParser()<br/>main()"]
        GeneratorPy["generator.py<br/>FridaInjector"]
        ParsingPy["parsing.py<br/>on_message()"]
        ParcelPy["parcel.py<br/>ParcelParser"]
        StructureStore["StructureStore<br/>get_interface()<br/>get_struct()"]
        BlockQueue["queue.Queue[Block]"]
        TUI["TUI Interface"]
    end
    
    subgraph AndroidDevice["Android Device"]
        FridaServer["frida-server<br/>(root process)"]
        JSHook["interceptbinder.js<br/>Interceptor.attach()"]
        TargetProc["Target Process<br/>(attached/spawned)"]
        BinderIPC["Binder IPC<br/>IPCThreadState::transact()"]
    end
    
    MainPy -->|"instantiates"| GeneratorPy
    MainPy -->|"passes block_queue"| TUI
    GeneratorPy -->|"frida.attach()/spawn()"| FridaServer
    FridaServer -->|"injects"| JSHook
    JSHook -->|"hooks"| BinderIPC
    BinderIPC <-->|"transactions"| TargetProc
    JSHook -->|"send(message, data)"| FridaServer
    FridaServer -->|"TCP"| GeneratorPy
    GeneratorPy -->|"_message_handler()"| ParsingPy
    ParsingPy -->|"ParcelParser(data)"| ParcelPy
    ParcelPy -->|"get_interface()"| StructureStore
    ParsingPy -->|"Block objects"| BlockQueue
    BlockQueue -->|"consumed by"| TUI
```

**Diagram: Overall System Architecture with Code Entity Mapping**

The architecture follows a pipeline pattern where raw Binder transaction data flows from device-side interception through Frida's transport layer to host-side parsing and ultimately to the terminal UI. The `FridaInjector` class orchestrates the entire process, managing both the Frida session lifecycle and the parsing pipeline.

**Sources:** [binder_trace/binder_trace/__main__.py:96-99](), [binder_trace/binder_trace/generator.py:21-121](), [binder_trace/binder_trace/parsing.py:26-66]()

## Component Responsibilities

### Host-Side Components

#### `__main__.py` - Application Entry Point
- Defines `setupArgParser()` to configure CLI arguments [binder_trace/binder_trace/__main__.py:20-65]()
- Maps Android version strings to struct directory names [binder_trace/binder_trace/__main__.py:73-84]()
- Instantiates `FridaInjector` with process identifier and struct path [binder_trace/binder_trace/__main__.py:97]()
- Launches TUI via `binder_trace.tui.interface.start_ui()` [binder_trace/binder_trace/__main__.py:99]()

#### `generator.py` - Frida Orchestration
- `FridaInjector` class manages the complete Frida lifecycle
- Maintains two queues: `message_queue` (unused) and `block_queue` for parsed blocks [binder_trace/binder_trace/generator.py:43-44]()
- Loads JavaScript from `js/interceptbinder.js` [binder_trace/binder_trace/generator.py:24]()
- Implements `_message_handler()` to receive raw messages and invoke `parsing.on_message()` [binder_trace/binder_trace/generator.py:95-103]()
- Supports both attach and spawn modes for process targeting [binder_trace/binder_trace/generator.py:62-70]()

#### `parsing.py` - Message Orchestration
- `on_message()` is the entry point for all intercepted messages [binder_trace/binder_trace/parsing.py:26-65]()
- Routes to `on_message_in()` for TRANSACT or `on_message_out()` for REPLY [binder_trace/binder_trace/parsing.py:55-60]()
- Instantiates `ParcelParser` for each message [binder_trace/binder_trace/parsing.py:50]()
- Creates `Block` objects containing parsed field trees [binder_trace/binder_trace/parsing.py:80-88]()
- Implements `parse()` function to recursively parse structure definitions [binder_trace/binder_trace/parsing.py:276-306]()

#### `parcel.py` - Binary Deserialization
- `ParcelParser` class reads typed data from raw byte buffers
- Maintains read position with `pos` field and provides `add()`, `align4()`, `align8()` methods [binder_trace/binder_trace/parcel.py:36-89]()
- Implements readers for primitives: `readInt32()`, `readString16()`, `readBool()`, etc. [binder_trace/binder_trace/parcel.py:96-255]()
- Implements complex readers: `readParcelable()`, `readBundle()`, `readArrayMap()` [binder_trace/binder_trace/parcel.py:427-713]()
- Depends on `StructureStore` via `self.struct_store` for type definitions [binder_trace/binder_trace/parcel.py:34]()

#### `StructureStore` - Type Definition Repository
- Loads Android version-specific structure files from disk
- Provides `get_interface()` to retrieve AIDL interface definitions
- Provides `get_struct()` to retrieve Parcelable structure definitions
- Integrates with override system for complex types

**Sources:** [binder_trace/binder_trace/__main__.py:1-115](), [binder_trace/binder_trace/generator.py:21-121](), [binder_trace/binder_trace/parsing.py:1-349](), [binder_trace/binder_trace/parcel.py:24-757]()

### Device-Side Components

#### `interceptbinder.js` - Native Interception
- Hooks `IPCThreadState::transact()` in `libbinder.so` [binder_trace/binder_trace/js/interceptbinder.js:205]()
- Defines native structure accessors: `binder_write_read()`, `interface_token()`, `parcel()` [binder_trace/binder_trace/js/interceptbinder.js:103-170]()
- Extracts transaction code from arguments [binder_trace/binder_trace/js/interceptbinder.js:210-224]()
- Sends raw parcel bytes via `send()` with metadata [binder_trace/binder_trace/js/interceptbinder.js:177]()
- Handles architecture differences (32-bit vs 64-bit) in parcel structure [binder_trace/binder_trace/js/interceptbinder.js:139-169]()

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:1-249]()

## Data Flow Pipeline

```mermaid
flowchart TD
    A1["Binder Transaction<br/>IPCThreadState::transact()"]
    A2["Interceptor.attach()<br/>onEnter/onLeave"]
    A3["parcel(args[3])<br/>interface_token()"]
    A4["send(metadata, data)"]
    
    B1["frida-server<br/>message transport"]
    
    C1["FridaInjector<br/>._message_handler()"]
    C2["parsing.on_message()<br/>(struct_store, message, data)"]
    C3["on_message_in() or<br/>on_message_out()"]
    C4["ParcelParser(struct_store, data)"]
    C5["parse_field()<br/>readInt32(), readString16(), etc."]
    C6["StructureStore<br/>.get_interface()"]
    C7["Block(interface, method, fields)"]
    
    D1["block_queue.put(block)"]
    D2["TUI.start_ui()"]
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C5
    C5 --> C7
    C7 --> D1
    D1 --> D2
```

**Diagram: Data Flow Through Code Entities**

The pipeline operates in five stages:

1. **Interception**: JavaScript hook captures native Binder calls
2. **Transport**: Frida server transmits raw bytes to host
3. **Orchestration**: `parsing.on_message()` routes messages by type
4. **Deserialization**: `ParcelParser` reads typed fields using `StructureStore`
5. **Output**: `Block` objects placed in queue for TUI consumption

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:205-248](), [binder_trace/binder_trace/generator.py:95-103](), [binder_trace/binder_trace/parsing.py:26-66]()

## Message Flow: TRANSACT vs REPLY

binder-trace handles two distinct message types with different parsing paths:

### TRANSACT Messages (Device → Service)

```mermaid
flowchart LR
    JS["interceptbinder.js<br/>onEnter"]
    Meta["metadata = {<br/>type: 'TRANSACT',<br/>code: args[2]<br/>}"]
    Data["data = p.data<br/>(raw parcel bytes)"]
    OMI["parsing.on_message_in()"]
    Token["parse_field()<br/>'interface-token'"]
    Desc["extract descriptor<br/>from token"]
    GetInt["struct_store<br/>.get_interface(descriptor)"]
    Parse["read_interface_input()"]
    
    JS --> Meta
    JS --> Data
    Meta --> OMI
    Data --> OMI
    OMI --> Token
    Token --> Desc
    Desc --> GetInt
    GetInt --> Parse
```

**Diagram: TRANSACT Message Processing**

TRANSACT messages begin with an interface token that identifies the target service [binder_trace/binder_trace/parcel.py:256-268](). The token contains the interface descriptor string, which `parsing.on_message_in()` uses to look up the interface definition and determine how to parse subsequent fields [binder_trace/binder_trace/parsing.py:124-129]().

**Sources:** [binder_trace/binder_trace/parsing.py:112-156](), [binder_trace/binder_trace/parcel.py:256-268]()

### REPLY Messages (Service → Device)

```mermaid
flowchart LR
    JS["interceptbinder.js<br/>onLeave"]
    Meta["metadata = {<br/>type: 'REPLY',<br/>code: this.code,<br/>descriptor: this.descriptor<br/>}"]
    Data["data = this.reply.data"]
    OMO["parsing.on_message_out()"]
    GetInt["struct_store<br/>.get_interface(descriptor)"]
    GetCall["get_call(interface, code)"]
    Parse["read_interface_output()"]
    
    JS --> Meta
    JS --> Data
    Meta --> OMO
    Data --> OMO
    OMO --> GetInt
    GetInt --> GetCall
    GetCall --> Parse
```

**Diagram: REPLY Message Processing**

REPLY messages do not contain an interface token. The JavaScript hook captures the descriptor from the original TRANSACT and passes it in the metadata [binder_trace/binder_trace/js/interceptbinder.js:230-242](). The parsing engine uses both descriptor and code to locate the correct method definition [binder_trace/binder_trace/parsing.py:76-78]().

**Sources:** [binder_trace/binder_trace/parsing.py:68-109](), [binder_trace/binder_trace/js/interceptbinder.js:236-243]()

## Component Interaction Patterns

### Structure Store Integration

```mermaid
graph TB
    subgraph Initialization["Initialization Phase"]
        Main["__main__.main()"]
        StructPath["struct_path =<br/>structs/android-X.X.X_rXX"]
        Injector["FridaInjector(struct_path)"]
        Store["StructureStore(struct_path)"]
    end
    
    subgraph Runtime["Runtime Phase"]
        Parser["ParcelParser(struct_store)"]
        GetInt["struct_store.get_interface()<br/>returns interface definition"]
        GetStruct["struct_store.get_struct()<br/>returns parcelable definition"]
        ReadParc["readParcelable()<br/>uses definition"]
    end
    
    Main --> StructPath
    StructPath --> Injector
    Injector --> Store
    Store --> Parser
    Parser --> GetInt
    Parser --> GetStruct
    GetInt --> ReadParc
    GetStruct --> ReadParc
```

**Diagram: StructureStore Lifecycle and Usage**

The `StructureStore` is instantiated once during `FridaInjector` initialization with the Android version-specific struct path [binder_trace/binder_trace/generator.py:46](). It is then passed to each `ParcelParser` instance, which queries it repeatedly during parsing to resolve type definitions [binder_trace/binder_trace/parcel.py:27-34](), [binder_trace/binder_trace/parcel.py:446]().

**Sources:** [binder_trace/binder_trace/__main__.py:82-97](), [binder_trace/binder_trace/generator.py:46](), [binder_trace/binder_trace/parcel.py:27-37]()

### Field Tree Construction

The parsing process builds a hierarchical tree of `Field` objects:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Block` | Root container for one transaction/reply | `interface`, `method`, `code`, `direction`, `root_field` |
| `Field` | Single parsed value or container | `name`, `content`, `type_name`, `position`, `parent` |
| `FieldData` | Byte offset tracking | `start_offset`, `end_offset` |

The `ParcelParser.parse_field()` method creates `Field` objects and automatically links them to their parent [binder_trace/binder_trace/parcel.py:39-64]():

```python
def parse_field(self, name, type_name, read_func, parent=None):
    field = Field(name, [], type_name, None, parent)
    if parent:
        parent.content.append(field)
    start = self.pos
    read_func(field)
    end = self.pos
    field.position = FieldData(start, end)
    return field
```

**Sources:** [binder_trace/binder_trace/parcel.py:39-64](), [binder_trace/binder_trace/parsedParcel.py]()

### Override System Integration

The override system provides escape hatches for complex Parcelable types:

```mermaid
flowchart TD
    ReadParc["ParcelParser<br/>.readParcelable(name)"]
    CheckOvr["overrides<br/>.parcelableHasOverride(name)"]
    DoOvr["overrides<br/>.parcelableOverride(parser, name)"]
    GetStruct["struct_store<br/>.get_struct(name)"]
    ReadDef["_read_parcelable()<br/>(use definition)"]
    
    ReadParc --> CheckOvr
    CheckOvr -->|"True"| DoOvr
    CheckOvr -->|"False"| GetStruct
    DoOvr --> GetStruct
    GetStruct --> ReadDef
```

**Diagram: Override System Decision Flow**

Before parsing a Parcelable using structure definitions, the system checks if an override exists [binder_trace/binder_trace/parcel.py:442-443](). If present, the override function executes custom parsing logic. Overrides may partially parse and then delegate back to the structure definition system.

**Sources:** [binder_trace/binder_trace/parcel.py:427-447](), [binder_trace/binder_trace/parsing.py:172-179]()

## Threading Model

| Thread | Created By | Purpose | Key Methods |
|--------|----------|---------|-------------|
| Main Thread | Python runtime | CLI, TUI, initialization | `main()`, `start_ui()` |
| Frida Handler | `FridaInjector.start()` | Frida session management | `_start()`, waits on `_stop_event` |
| Frida Message Thread | Frida library | Receives messages from device | `_message_handler()` |

The `FridaInjector` spawns a handler thread that loads the script and waits for a stop event [binder_trace/binder_trace/generator.py:76-86](), [binder_trace/binder_trace/generator.py:105-120](). Messages from the device are delivered on a separate thread managed by the Frida library, invoking `_message_handler()` which parses and enqueues blocks [binder_trace/binder_trace/generator.py:95-103](). The main thread consumes blocks from `block_queue` in the TUI.

**Sources:** [binder_trace/binder_trace/generator.py:58-120]()

## Android Version Handling

The system maintains version-specific behavior in two places:

1. **Structure Definitions**: Separate directory per Android version
   - `structs/android9/`, `structs/android-12.1.0_r27/`, etc.
   - Selected via `-a` CLI argument [binder_trace/binder_trace/__main__.py:44-51]()

2. **Runtime Parsing Logic**: Version-aware code branches
   - Interface token parsing differs by version [binder_trace/binder_trace/parcel.py:262-267]()
   - JavaScript hook adjusts token structure [binder_trace/binder_trace/js/interceptbinder.js:122-134]()
   - Strong binder status field added in Android 10+ [binder_trace/binder_trace/parcel.py:569-570]()

The `android_version` parameter flows from CLI → `FridaInjector` → `ParcelParser` → conditional logic [binder_trace/binder_trace/__main__.py:97](), [binder_trace/binder_trace/generator.py:27](), [binder_trace/binder_trace/parcel.py:27]().

**Sources:** [binder_trace/binder_trace/__main__.py:44-51](), [binder_trace/binder_trace/parcel.py:262-267](), [binder_trace/binder_trace/js/interceptbinder.js:79-81]()

## Error Handling Strategy

The system employs layered error handling:

1. **JavaScript Layer**: Silent failures, sends partial data
   - Checks for null pointers [binder_trace/binder_trace/js/interceptbinder.js:217-221]()
   - Gracefully handles missing replies [binder_trace/binder_trace/js/interceptbinder.js:225-233]()

2. **Parsing Layer**: Catch and log exceptions, create error blocks
   - `on_message()` catches all exceptions [binder_trace/binder_trace/generator.py:101-103]()
   - Parse errors logged to `PARSING_LOG` [binder_trace/binder_trace/parsing.py:97-98]()
   - Blocks marked with `errors` and `unsupported_call` flags [binder_trace/binder_trace/parsing.py:93-94]()

3. **Deserialization Layer**: Raise `ParseError` for unrecoverable failures
   - Bounds checking prevents buffer overruns [binder_trace/binder_trace/parcel.py:211-213]()
   - Type validation on parsed fields [binder_trace/binder_trace/parcel.py:220-221]()

Errors do not halt the system; each message is processed independently. Failed parses result in incomplete `Block` objects that may still display partial data in the TUI.

**Sources:** [binder_trace/binder_trace/generator.py:101-103](), [binder_trace/binder_trace/parsing.py:92-98](), [binder_trace/binder_trace/parcel.py:211-221]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)
- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This document provides an overview of the core functional components that comprise the binder-trace tracing pipeline. These components work together to intercept, transmit, parse, and display Android Binder IPC transactions.

The components covered here include:
- CLI Entry Point: command-line interface and initialization
- Frida Injection System: process attachment and JavaScript hook management
- Binder Interception Hook: device-side native hooking
- Parsing Engine: high-level parsing orchestration
- Parcel Deserialization: low-level binary parcel reading
- Data Structures: in-memory representation of parsed transactions

For information about structure definitions and Android version compatibility, see [Structure Definition System](#6). For TUI display and filtering, see [Configuration and Filtering](#3.1). For development setup and code organization, see [Development Guide](#8).

## Component Overview

The following table summarizes the core components and their primary responsibilities:

| Component | Primary Class/Module | Key Responsibility | Output |
|-----------|---------------------|-------------------|--------|
| CLI Entry Point | `__main__.py::main()` | Parse arguments, initialize components, orchestrate startup | `FridaInjector` instance |
| Frida Injection System | `FridaInjector` | Attach to process, inject JavaScript, route messages | Message queue, block queue |
| Binder Interception Hook | `interceptbinder.js` | Hook native Binder functions, extract raw parcel bytes | Frida messages with raw data |
| Parsing Engine | `parsing.py::on_message()` | Orchestrate parcel parsing, handle TRANSACT/REPLY | `Block` objects |
| Parcel Deserialization | `ParcelParser` | Read typed data from raw bytes, handle alignment | `Field` objects |
| Data Structures | `parsedParcel.py` | Represent parsed transactions in memory | `Block`, `Field`, `FieldData` |

## Component Architecture

### System Component Interaction

```mermaid
graph TB
    subgraph "CLI Layer [__main__.py]"
        main["main()"]
        setupArgParser["setupArgParser()"]
        args["Parsed Arguments"]
    end
    
    subgraph "Injection Layer [generator.py]"
        FridaInjector["FridaInjector"]
        start["FridaInjector.start()"]
        message_handler["_message_handler()"]
        message_queue["message_queue: Queue[str]"]
        block_queue["block_queue: Queue[Block]"]
        script["frida.Script"]
    end
    
    subgraph "Device Layer [js/interceptbinder.js]"
        init["init()"]
        transact_hook["IPCThreadState::transact hook"]
        send_message["send() with raw data"]
    end
    
    subgraph "Parsing Layer [parsing.py]"
        on_message["on_message()"]
        on_message_in["on_message_in()"]
        on_message_out["on_message_out()"]
        parse["parse()"]
    end
    
    subgraph "Deserialization Layer [parcel.py]"
        ParcelParser["ParcelParser"]
        read_methods["read_*() methods"]
        parse_field["parse_field()"]
    end
    
    subgraph "Structure Layer [structure.py]"
        StructureStore["StructureStore"]
        get_interface["get_interface()"]
    end
    
    subgraph "Data Layer [parsedParcel.py]"
        Block["Block"]
        Field["Field"]
        Direction["Direction enum"]
        FieldData["FieldData"]
    end
    
    main --> setupArgParser
    setupArgParser --> args
    args --> FridaInjector
    FridaInjector --> start
    start --> script
    script --> init
    script --> message_handler
    init --> transact_hook
    transact_hook --> send_message
    send_message --> message_handler
    message_handler --> on_message
    on_message --> on_message_in
    on_message --> on_message_out
    on_message_in --> ParcelParser
    on_message_out --> ParcelParser
    on_message_in --> parse
    on_message_out --> parse
    parse --> parse_field
    parse_field --> read_methods
    ParcelParser --> StructureStore
    parse --> StructureStore
    StructureStore --> get_interface
    on_message --> Block
    parse_field --> Field
    Block --> block_queue
    Block --> Direction
    Field --> FieldData
```

**Diagram: Core Component Interaction and Call Flow**

This diagram maps the actual code entities involved in the tracing pipeline. Solid arrows represent direct function calls or object creation; the flow proceeds top-to-bottom from CLI initialization through to Block creation.

Sources: [binder_trace/binder_trace/__main__.py:1-115](), [binder_trace/binder_trace/generator.py:1-121](), [binder_trace/binder_trace/parsing.py:1-349]()

### Data Transformation Pipeline

```mermaid
flowchart LR
    subgraph Device["Android Device"]
        A1["Binder Transaction<br/>(Native Code)"]
        A2["IPCThreadState::transact<br/>Hooked"]
        A3["Parcel* object<br/>(C++ struct)"]
        A4["Raw bytes extracted"]
    end
    
    subgraph Transport["Frida Channel"]
        B1["message payload<br/>+ data buffer"]
        B2["FridaInjector._message_handler"]
    end
    
    subgraph Orchestration["parsing.py"]
        C1["on_message()"]
        C2["ParcelParser(struct_store, data)"]
        C3["on_message_in() or<br/>on_message_out()"]
        C4["parse() recursion"]
    end
    
    subgraph Deserialization["parcel.py"]
        D1["ParcelParser instance"]
        D2["read_interface_token()"]
        D3["readParcelable()"]
        D4["read_*() primitives"]
        D5["parse_field()"]
    end
    
    subgraph Output["parsedParcel.py"]
        E1["Field objects"]
        E2["Block object"]
        E3["block_queue.put()"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C2
    C2 --> D1
    C1 --> C3
    C3 --> C4
    C4 --> D5
    D5 --> D2
    D5 --> D3
    D5 --> D4
    D5 --> E1
    C3 --> E2
    E1 --> E2
    E2 --> E3
```

**Diagram: Data Transformation Through the Pipeline**

This diagram shows how raw Binder transaction data is progressively transformed from native C++ structures into Python `Block` objects. Each stage corresponds to a specific module or class that performs the transformation.

Sources: [binder_trace/binder_trace/generator.py:95-104](), [binder_trace/binder_trace/parsing.py:26-66]()

## Component Responsibilities

### CLI Entry Point

The CLI entry point in [binder_trace/binder_trace/__main__.py]() serves as the application bootstrap. It performs the following functions:

1. **Argument Parsing** ([__main__.py:20-65]()):
   - Defines mutually exclusive `-p/--pid` and `-n/--name` options
   - Requires Android version selection via `-a/--android-version`
   - Supports optional structure path override via `-s/--structpath`
   - Handles optional configuration file via `-c/--config`
   - Manages spawn mode via `--spawn` flag

2. **Structure Path Resolution** ([__main__.py:73-88]()):
   - Maps Android version strings to struct directory names
   - Constructs default path: `binder_trace/structs/android-X.X.X_rXX/`
   - Validates structure path existence

3. **Component Initialization** ([__main__.py:96-99]()):
   - Instantiates `FridaInjector` with validated parameters
   - Starts injection thread
   - Launches TUI with block queue reference

4. **Lifecycle Management** ([__main__.py:101-110]()):
   - Catches exceptions and logs errors
   - Handles keyboard interrupts gracefully
   - Ensures `FridaInjector.stop()` is called in finally block

Sources: [binder_trace/binder_trace/__main__.py:1-115]()

### Frida Injection System

The `FridaInjector` class in [binder_trace/binder_trace/generator.py]() manages the Frida instrumentation lifecycle:

1. **Initialization** ([generator.py:26-56]()):
   - Loads JavaScript hook from `SCRIPT_FILE = "js/interceptbinder.js"`
   - Connects to device via `frida.get_usb_device()` or `frida.get_device(device_name)`
   - Initializes `StructureStore` with provided struct path
   - Creates `message_queue: Queue[str]` and `block_queue: Queue[Block]`

2. **Process Attachment** ([generator.py:58-70]()):
   - Attempts `self.device.attach(process_identifier)` first
   - Falls back to `self.device.spawn()` if `spawn_process=True` and process not found
   - Raises `ProcessNotFoundError` if neither succeeds

3. **Script Injection** ([generator.py:72-78]()):
   - Creates script via `self.session.create_script(script_content)`
   - Registers `_message_handler` callback via `script.on("message", ...)`
   - Loads script in separate thread via `_start()`
   - Calls `script.exports.init()` with Android version

4. **Message Routing** ([generator.py:95-103]()):
   - Receives messages from JavaScript via `_message_handler(message, data)`
   - Checks `self.recording` flag for pause/unpause functionality
   - Invokes `parsing.on_message(self.struct_store, message, data, self.android_version)`
   - Enqueues resulting `Block` objects to `block_queue`

5. **Lifecycle Control** ([generator.py:80-93]()):
   - `stop()` sets `_stop_event` and joins handler thread
   - `pause_unpause()` toggles `self.recording` flag
   - Detaches session and unloads script on cleanup

Sources: [binder_trace/binder_trace/generator.py:1-121]()

### Binder Interception Hook

The JavaScript component `js/interceptbinder.js` (referenced but not shown in provided files) performs device-side interception:

1. **Native Function Hooking**:
   - Locates `IPCThreadState::transact` symbol in `libbinder.so`
   - Intercepts calls to capture Parcel objects before transmission

2. **Data Extraction**:
   - Reads raw bytes from native Parcel C++ structure
   - Extracts metadata (transaction code, interface descriptor)
   - Distinguishes TRANSACT vs REPLY messages

3. **Host Communication**:
   - Sends messages via `send(payload, data)` where:
     - `payload` contains metadata dict with `type`, `code`, `descriptor`
     - `data` contains raw parcel bytes as ArrayBuffer

The JavaScript hook is loaded via `FridaInjector.script.load()` and initialized via `script.exports.init()` with Android version information.

Sources: [binder_trace/binder_trace/generator.py:24](), [binder_trace/binder_trace/generator.py:111]()

### Parsing Engine

The parsing engine in [binder_trace/binder_trace/parsing.py]() orchestrates high-level parcel interpretation:

1. **Message Dispatching** ([parsing.py:26-65]()):
   - `on_message(struct_store, message, data, android_version)` entry point
   - Increments global `frameNumber` counter
   - Routes to `on_message_in()` for TRANSACT messages
   - Routes to `on_message_out()` for REPLY messages
   - Returns `Block` object or `None`

2. **TRANSACT Parsing** ([parsing.py:112-156]()):
   - Reads interface token via `parcel.read_interface_token()`
   - Extracts descriptor string from token
   - Looks up interface via `struct_store.get_interface(descriptor)`
   - Retrieves call definition via `get_call(interface, code)`
   - Invokes `read_interface_input(call, parcel, root_field)`
   - Constructs `Block` with `Direction.IN`

3. **REPLY Parsing** ([parsing.py:68-109]()):
   - Receives descriptor from message metadata
   - Looks up interface and call definition
   - Invokes `read_interface_output(call, parcel, root_field)`
   - Constructs `Block` with `Direction.OUT`

4. **Recursive Field Parsing** ([parsing.py:276-307]()):
   - `parse(definition, parcel, parent)` recursively processes field definitions
   - Handles special definition types:
     - `__parcelType`: Parcelable or ParcelableVector
     - `__type`: Generic List<T>
     - `__repeated`: Loop based on backreference count
     - `__conditional`: Parse only if backreference is truthy
     - Otherwise: Simple value definition
   - Delegates to appropriate parsing helper functions

5. **Field Type Handlers**:
   - `parse_parcel_type()` ([parsing.py:159-179]()): Parcelable objects
   - `parse_generic_type()` ([parsing.py:182-193]()): Generic lists
   - `parse_repeated_value()` ([parsing.py:247-273]()): Repeated fields
   - `parse_conditional()` ([parsing.py:214-244]()): Conditional fields
   - `parse_value_from_definition()` ([parsing.py:196-211]()): Primitive values

6. **Error Handling**:
   - Catches `FileNotFoundError` for missing structure definitions
   - Sets `block.unsupported_call = True` for unsupported interfaces
   - Catches generic exceptions and logs to `parsing_log`
   - Stores errors in `block.errors` field

Sources: [binder_trace/binder_trace/parsing.py:1-349]()

### Parcel Deserialization

The `ParcelParser` class (imported from `parcel.py`, not shown in provided files) handles low-level binary deserialization:

1. **Initialization**:
   - Constructed with `ParcelParser(struct_store, data, android_version)`
   - Maintains position cursor `pos` for sequential reading
   - References `StructureStore` for type lookups

2. **Primitive Readers**:
   - Methods like `readInt32()`, `readFloat()`, `readString()`, etc.
   - Handle data alignment requirements
   - Advance `pos` cursor appropriately

3. **Complex Type Readers**:
   - `read_interface_token()`: Reads Binder interface token structure
   - `readParcelable(parcelType)`: Deserializes Parcelable by type name
   - `readParcelableVector(parcelType)`: Deserializes arrays of Parcelables
   - `readList()`: Deserializes generic lists

4. **Field Construction**:
   - `parse_field(name, type_hint, reader, parent)`: Creates `Field` objects
   - Executes reader function and captures result
   - Records byte position range in `FieldData`
   - Adds field to parent's content list

5. **Structure Store Integration**:
   - Queries structure definitions during parcelable parsing
   - Looks up field types and nested structures
   - Handles version-specific type variations

The `ParcelParser` is instantiated per message in `on_message()` at [parsing.py:50]().

Sources: [binder_trace/binder_trace/parsing.py:50](), [binder_trace/binder_trace/parsing.py:125](), [binder_trace/binder_trace/parsing.py:176-178]()

### Data Structures

The data structures in `parsedParcel.py` (imported but not shown) represent parsed transactions:

1. **`Block` Class**:
   - Represents a complete Binder transaction (TRANSACT or REPLY)
   - Constructor signature: `Block(data, interface, method, code, oneway, direction, root_field)`
   - Fields include:
     - `data`: Raw parcel bytes
     - `interface`: Interface descriptor string
     - `method`: Method name from structure definition
     - `code`: Numeric transaction code
     - `oneway`: Boolean indicating one-way call
     - `direction`: `Direction.IN` or `Direction.OUT`
     - `root_field`: Root `Field` containing parsed tree
     - `errors`: Exception object if parsing failed
     - `unsupported_call`: Boolean for missing structure support

2. **`Field` Class**:
   - Represents a single parsed field or field group
   - Contains:
     - `name`: Field name string
     - `content`: Parsed value (primitive, list of Fields, or special object)
     - `type_hint`: Optional type information string
     - `position`: `FieldData` with byte range
     - `parent`: Reference to parent Field
   - Methods:
     - `walk_back_to(name)`: Search ancestors for named field
     - `empty()`: Factory for empty placeholder fields

3. **`Direction` Enum**:
   - `Direction.IN`: TRANSACT message (input to interface method)
   - `Direction.OUT`: REPLY message (output from interface method)

4. **`FieldData` Class**:
   - Stores byte position information
   - Fields: `start` and `end` byte offsets

These structures are created during parsing and enqueued to `FridaInjector.block_queue` for consumption by the TUI.

Sources: [binder_trace/binder_trace/parsing.py:11](), [binder_trace/binder_trace/parsing.py:79-88](), [binder_trace/binder_trace/parsing.py:131-139](), [binder_trace/binder_trace/generator.py:44]()

## Component Lifecycle

The following diagram illustrates the temporal lifecycle of core components from application startup to shutdown:

```mermaid
sequenceDiagram
    participant User
    participant main as __main__.main()
    participant Injector as FridaInjector
    participant Script as frida.Script
    participant JSHook as interceptbinder.js
    participant Parser as parsing.on_message()
    participant Queue as block_queue
    participant TUI as tui.interface
    
    User->>main: binder-trace -p 1234 -a 11
    main->>main: setupArgParser()
    main->>main: Resolve struct_path
    main->>Injector: FridaInjector(args)
    Injector->>Injector: Load StructureStore
    Injector->>Injector: Load interceptbinder.js
    main->>Injector: start()
    Injector->>Script: session.create_script()
    Injector->>Script: script.on("message", handler)
    Injector->>Script: script.load()
    Script->>JSHook: Initialize in target process
    Injector->>Script: exports.init(version=11)
    JSHook->>JSHook: Hook IPCThreadState::transact
    main->>TUI: start_ui(block_queue)
    
    loop Binder Transactions
        JSHook->>Script: send(payload, data)
        Script->>Injector: _message_handler(message, data)
        Injector->>Parser: on_message(struct_store, msg, data)
        Parser->>Parser: Dispatch to on_message_in/out
        Parser->>Parser: Recursive parse()
        Parser-->>Injector: Return Block
        Injector->>Queue: block_queue.put(block)
        Queue->>TUI: Display Block
    end
    
    User->>TUI: Quit
    TUI-->>main: Return from start_ui()
    main->>Injector: stop()
    Injector->>Script: session.detach()
    Injector->>Injector: Join handler thread
    main->>main: Exit
```

**Diagram: Component Lifecycle and Message Flow**

This sequence diagram shows the temporal ordering of component initialization, the message processing loop, and cleanup. The `block_queue` acts as the producer-consumer boundary between the parsing thread and the TUI thread.

Sources: [binder_trace/binder_trace/__main__.py:96-110](), [binder_trace/binder_trace/generator.py:58-121](), [binder_trace/binder_trace/generator.py:95-103]()

## Key Design Patterns

### Producer-Consumer Pattern

The system uses queues to decouple components:

| Queue | Producer | Consumer | Data Type |
|-------|----------|----------|-----------|
| `message_queue` | `FridaInjector` | (Unused in provided code) | `str` |
| `block_queue` | `parsing.on_message()` | TUI display | `Block` |

The `block_queue` is created in `FridaInjector.__init__()` at [generator.py:44]() and passed to the TUI at [__main__.py:99]().

### Recursive Descent Parsing

The `parse()` function implements recursive descent parsing:
- Each structure definition is recursively decomposed
- Special cases (`__parcelType`, `__repeated`, `__conditional`) dispatch to specialized handlers
- The recursion builds a tree of `Field` objects rooted at `block.root_field`

See [parsing.py:276-307]() for the main dispatch logic.

### Callback-Based Message Handling

Frida uses callback-based message delivery:
- JavaScript calls `send(payload, data)` on device
- Python callback `_message_handler(message, data)` receives messages
- Synchronous callback invokes parsing immediately
- Parsed blocks are enqueued for asynchronous TUI consumption

The callback is registered at [generator.py:73]() and implemented at [generator.py:95-103]().

### Error Isolation

Errors are isolated to individual message processing:
- `try/except` wrapper in `_message_handler()` at [generator.py:95-103]()
- Errors logged but don't crash the injection thread
- Malformed blocks can be enqueued with `errors` field set
- TUI can display partial/failed parses

## Thread Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        CLI["CLI Initialization"]
        TUI["TUI Event Loop<br/>(blocks on user input)"]
    end
    
    subgraph "Injector Thread (_handler_process)"
        ScriptLoad["script.load()"]
        StopWait["_stop_event.wait()"]
        Detach["session.detach()"]
    end
    
    subgraph "Frida Internal Threads"
        MessageDispatch["Message Dispatch Thread"]
        CallbackExec["_message_handler() Execution"]
        ParsingExec["parsing.on_message() Execution"]
    end
    
    CLI --> TUI
    CLI --> ScriptLoad
    ScriptLoad --> StopWait
    StopWait --> Detach
    TUI -.->|"pause_unpause()"| CallbackExec
    MessageDispatch --> CallbackExec
    CallbackExec --> ParsingExec
    ParsingExec -.->|"block_queue.put()"| TUI
```

**Diagram: Thread Architecture**

The system uses multiple threads:
- **Main thread**: Runs TUI event loop, blocks on user input
- **Injector thread**: Manages Frida script lifecycle, waits on stop event
- **Frida internal threads**: Dispatch messages from device, execute Python callbacks

Thread synchronization occurs via:
- `threading.Event` for `_stop_event` at [generator.py:39]()
- `queue.Queue` for `block_queue` (thread-safe) at [generator.py:44]()
- `self.recording` flag for pause control (no explicit locking, simple boolean toggle)

Sources: [binder_trace/binder_trace/generator.py:39-48](), [binder_trace/binder_trace/generator.py:76-77](), [binder_trace/binder_trace/generator.py:114-115]()

---

For detailed information about each component, see the respective subsections:
- [CLI Entry Point](#5.1) - Command-line interface and argument parsing
- [Frida Injection System](#5.2) - Process attachment and hook management
- [Binder Interception Hook](#5.3) - JavaScript hooking implementation
- [Parsing Engine](#5.4) - Message parsing orchestration
- [Parcel Deserialization](#5.5) - Binary data reading
- [Data Structures](#5.6) - Block and Field classes

---

# Page: CLI Entry Point

# CLI Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)

</details>



## Purpose and Scope

This document describes the command-line interface entry point for binder-trace, including argument parsing, initialization sequence, and component coordination. The CLI is implemented in [`binder_trace/binder_trace/__main__.py`](binder_trace/binder_trace/__main__.py:1-115)() and serves as the orchestration layer that brings together the Frida injection system, parsing engine, and TUI.

For information about the Frida injection system initialized by the CLI, see [Frida Injection System](#5.2). For details on the TUI started by the CLI, see [Core Components](#5).

## Entry Point Function

The `main()` function at [binder_trace/binder_trace/__main__.py:68-111]() serves as the application entry point. It orchestrates the following sequence:

1. Parse command-line arguments
2. Resolve structure file paths based on Android version
3. Validate required paths and argument combinations
4. Initialize the `FridaInjector`
5. Start the injector to begin Binder interception
6. Launch the TUI with the injector's block queue
7. Handle cleanup on exit

**Sources:** [binder_trace/binder_trace/__main__.py:68-111]()

## Initialization Flow

```mermaid
flowchart TD
    Start["main() entry"] --> ArgParse["setupArgParser()"]
    ArgParse --> ParseArgs["parser.parse_args()"]
    ParseArgs --> ValidateSpawn{"args.spawn AND\nnot args.name?"}
    ValidateSpawn -->|Yes| ExitSpawn["Exit with error"]
    ValidateSpawn -->|No| ResolveStruct["Resolve struct_path"]
    
    ResolveStruct --> CheckStruct{"path.exists(struct_path)?"}
    CheckStruct -->|No| ExitPath["Exit with error"]
    CheckStruct -->|Yes| CreateInjector["FridaInjector(pid/name, struct_path,\nandroid_version, device, spawn)"]
    
    CreateInjector --> StartInjector["injector.start()"]
    StartInjector --> StartUI["start_ui(block_queue,\npause_unpause, config, config_path)"]
    StartUI --> UIRun["TUI running"]
    UIRun --> Cleanup["Finally block"]
    Cleanup --> StopInjector["injector.stop()"]
    StopInjector --> End["Exit"]
    
    UIRun -->|Exception| LogError["Log error + traceback"]
    LogError --> Cleanup
    UIRun -->|KeyboardInterrupt| Cleanup
```

**Initialization Flow Diagram**: Shows the sequence from program start to TUI launch, including validation gates and error paths.

**Sources:** [binder_trace/binder_trace/__main__.py:68-111]()

## Argument Parser Configuration

The `setupArgParser()` function at [binder_trace/binder_trace/__main__.py:20-65]() configures the `argparse.ArgumentParser` with all CLI arguments. The parser enforces mutual exclusivity between `-p` and `-n` options through an `add_mutually_exclusive_group`.

### Required Arguments

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `-p, --pid` | `int` | Process ID to attach to | None |
| `-n, --name` | `str` | Process name to attach to | None |
| `-a, --android-version` | Choice | Android version (9, 10, 11, 12, 13, 14) | Required |

**Note:** Exactly one of `-p` or `-n` must be provided (mutually exclusive group).

### Optional Arguments

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `-d, --device` | `str` | Android device identifier (e.g., "emulator-5554") | USB device |
| `-s, --structpath` | `str` | Custom path to struct directory | Auto-resolved |
| `-c, --config` | `str` | Path to configuration file for filtering | None |
| `--spawn` | `bool` | Spawn process before attaching | `False` |

**Sources:** [binder_trace/binder_trace/__main__.py:20-65](), [README.md:46-57]()

## Structure Path Resolution

The CLI implements a version-to-directory mapping system at [binder_trace/binder_trace/__main__.py:73-88](). When the user specifies `-a 11`, the system resolves this to the corresponding structure directory.

```mermaid
flowchart LR
    UserInput["-a 11"] --> Lookup["structs_dict lookup"]
    Lookup --> DirName["'android11'"]
    DirName --> BuildPath["path.join(base_dir, 'structs', 'android11')"]
    BuildPath --> FinalPath["base_dir/structs/android11"]
    
    CustomPath["-s /custom/path"] --> Override["Skip lookup"]
    Override --> FinalPath
    
    FinalPath --> Validate{"path.exists?"}
    Validate -->|No| Error["Print error, exit(-1)"]
    Validate -->|Yes| UseStruct["Pass to FridaInjector"]
```

**Structure Path Resolution Diagram**: Shows how Android version arguments map to structure directories.

### Version-to-Directory Mapping

| Android Version | Directory Name |
|----------------|----------------|
| 9 | `android9` |
| 10 | `android10` |
| 11 | `android11` |
| 12 | `android-12.1.0_r27` |
| 13 | `android13.0.0-r_49` |
| 14 | `android-14.0.0_r28` |

**Sources:** [binder_trace/binder_trace/__main__.py:73-88]()

## Component Coordination

The CLI entry point coordinates three major subsystems:

```mermaid
graph TB
    MainEntry["main()"] --> LogConfig["loggers.configure()"]
    MainEntry --> ArgParser["setupArgParser()"]
    
    ArgParser --> StructPath["Structure path resolution"]
    StructPath --> Injector["FridaInjector"]
    
    Injector --> InjectorStart["injector.start()"]
    InjectorStart --> BlockQueue["injector.block_queue"]
    InjectorStart --> PauseFunc["injector.pause_unpause"]
    
    BlockQueue --> TUI["start_ui()"]
    PauseFunc --> TUI
    ConfigPath["args.config"] --> TUI
    
    TUI --> UILoop["TUI event loop"]
    UILoop -->|Exit| Cleanup["injector.stop()"]
```

**Component Coordination Diagram**: Shows how `main()` initializes and connects the core components.

### Key Component Interactions

| Component | Created By | Purpose | Passed To |
|-----------|-----------|---------|-----------|
| `FridaInjector` | `main()` at line 97 | Manages Frida hook lifecycle | N/A (owned by main) |
| `block_queue` | `FridaInjector` | Thread-safe queue of parsed Blocks | `start_ui()` |
| `pause_unpause` | `FridaInjector` | Callback to pause/resume capture | `start_ui()` |
| `config` | `main()` | Configuration object (currently None) | `start_ui()` |
| `args.config` | Argument parser | Path to config file | `start_ui()` |

**Sources:** [binder_trace/binder_trace/__main__.py:94-99]()

## Argument Validation

The entry point performs two critical validations before proceeding:

### 1. Spawn-Name Validation

At [binder_trace/binder_trace/__main__.py:90-92](), the code validates that `--spawn` requires `-n/--name`:

```python
if args.spawn and not args.name:
    print("Name option is required to spawn process")
    exit(-1)
```

This enforces that spawning a process requires a process identifier name, not a PID.

### 2. Structure Path Existence

At [binder_trace/binder_trace/__main__.py:86-88](), the code validates that the resolved structure path exists:

```python
if not path.exists(struct_path):
    print(f'Struct path "{struct_path}" not found.')
    exit(-1)
```

**Sources:** [binder_trace/binder_trace/__main__.py:86-92]()

## Error Handling and Cleanup

The entry point implements a comprehensive error handling strategy using try-except-finally at [binder_trace/binder_trace/__main__.py:96-110]():

```mermaid
flowchart TD
    TryBlock["Try block"] --> CreateInj["injector = FridaInjector(...)"]
    CreateInj --> StartInj["injector.start()"]
    StartInj --> StartUI["start_ui(...)"]
    
    StartUI -->|Exception| CatchExc["Catch Exception"]
    StartUI -->|KeyboardInterrupt| CatchKB["Catch KeyboardInterrupt"]
    StartUI -->|Normal exit| Finally["Finally block"]
    
    CatchExc --> PrintErr["Print error"]
    CatchExc --> LogErr["Log error + traceback"]
    CatchExc --> Finally
    
    CatchKB --> Finally
    
    Finally --> CheckInj{"injector exists?"}
    CheckInj -->|Yes| StopInj["injector.stop()"]
    CheckInj -->|No| LogStop["Log 'Injector stopped'"]
    StopInj --> LogStop
    LogStop --> Exit["Exit program"]
```

**Error Handling Flow**: Shows the exception handling and cleanup sequence.

### Error Categories

| Error Type | Handler | Action |
|-----------|---------|--------|
| Generic `Exception` | Lines 101-104 | Print to console, log with traceback, proceed to cleanup |
| `KeyboardInterrupt` | Lines 105-106 | Silent catch, proceed to cleanup |
| Finally block | Lines 107-110 | Always execute `injector.stop()` if injector exists |

**Sources:** [binder_trace/binder_trace/__main__.py:96-110]()

## Logging Configuration

Before argument parsing begins, the entry point configures the logging system at [binder_trace/binder_trace/__main__.py:15-17]():

```python
loggers.configure()
log = logging.getLogger(loggers.LOG)
```

This initializes the logging infrastructure documented in [Logging System](#7.3). Key log messages emitted by the entry point:

- `"UI Stopped"` at line 100 - after TUI exits normally
- `"Error occurred in UI: {err}"` at line 103 - when exception occurs
- Traceback at line 104 - full exception details
- `"Injector stopped."` at line 110 - after cleanup

**Sources:** [binder_trace/binder_trace/__main__.py:15-17, 100-110]()

## Example Usage Patterns

Based on the argument definitions and README documentation, here are common invocation patterns:

### Attach to Running Process by PID

```bash
binder-trace -d emulator-5554 -p 8334 -a 11
```

### Attach to Running Process by Name

```bash
binder-trace -d emulator-5554 -n Messaging -a 11
```

### Spawn and Attach with Custom Structures

```bash
binder-trace -n com.android.messaging -a 12 -s /path/to/custom/structs --spawn
```

### With Configuration Filter

```bash
binder-trace -d emulator-5554 -n Contacts -a 13 -c ./config.json
```

**Sources:** [README.md:59-78](), [README.md:115-143]()

---

# Page: Frida Injection System

# Frida Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)

</details>



## Purpose and Scope

The Frida Injection System manages the connection between the host Python application and the Android device, handling the injection of JavaScript hooks into target processes and routing intercepted Binder messages back to the host for parsing. This system is implemented primarily in the `FridaInjector` class.

For details on the JavaScript hook that gets injected, see [Binder Interception Hook](#5.3). For information on how messages are processed after routing, see [Parsing Engine](#5.4). For how the injection system is initialized from the command line, see [CLI Entry Point](#5.1).

**Sources:** [binder_trace/binder_trace/generator.py:1-121]()

---

## System Position

The `FridaInjector` serves as the bridge between the host Python application and the target Android process. It manages the Frida client-server communication, script injection, and bidirectional message flow.

```mermaid
graph TB
    subgraph "Host Machine"
        CLI["CLI Entry Point<br/>__main__.py"]
        FridaInjector["FridaInjector<br/>generator.py"]
        ParsingEngine["Parsing Engine<br/>parsing.on_message"]
        BlockQueue["block_queue<br/>Queue[Block]"]
        StructStore["StructureStore"]
    end
    
    subgraph "Transport Layer"
        FridaClient["Frida Python Client<br/>frida library"]
        FridaServer["frida-server<br/>Android device"]
    end
    
    subgraph "Android Device"
        TargetProcess["Target Process"]
        JSScript["interceptbinder.js<br/>Loaded Script"]
    end
    
    CLI --> FridaInjector
    FridaInjector --> StructStore
    FridaInjector --> FridaClient
    FridaClient <-->|"TCP/USB"| FridaServer
    FridaServer --> TargetProcess
    FridaServer --> JSScript
    JSScript -->|"message events"| FridaServer
    FridaServer -->|"message callbacks"| FridaClient
    FridaClient -->|"_message_handler"| FridaInjector
    FridaInjector -->|"parsing.on_message"| ParsingEngine
    ParsingEngine -->|"Block objects"| BlockQueue
    FridaInjector --> BlockQueue
```

**Sources:** [binder_trace/binder_trace/generator.py:21-121](), [README.md:31-43]()

---

## FridaInjector Class

The `FridaInjector` class encapsulates all Frida-related functionality for the host side of the system.

### Class Structure

```mermaid
classDiagram
    class FridaInjector {
        +str SCRIPT_FILE
        +str process_identifier
        +int android_version
        +bool spawn_process
        +bool recording
        +Device device
        +Session session
        +Script script
        +Queue~str~ message_queue
        +Queue~Block~ block_queue
        +StructureStore struct_store
        -Event _stop_event
        -Thread _handler_process
        +__init__(process_identifier, struct_path, android_version, device_name, spawn_process)
        +start()
        +stop()
        +pause_unpause()
        -_message_handler(message, data)
        -_start()
    }
    
    class Device {
        <<frida>>
    }
    
    class Session {
        <<frida>>
        +create_script(source)
        +detach()
    }
    
    class Script {
        <<frida>>
        +on(event, callback)
        +load()
        +exports
    }
    
    FridaInjector --> Device
    FridaInjector --> Session
    FridaInjector --> Script
```

**Sources:** [binder_trace/binder_trace/generator.py:21-121]()

---

## Initialization and Configuration

### Constructor Parameters

The `FridaInjector` is initialized with the following parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `process_identifier` | `str` | Process name or PID to attach to |
| `struct_path` | `str` | Path to Android version-specific structure files |
| `android_version` | `int` | Target device Android version (9-14) |
| `device_name` | `str` | Frida device identifier (e.g., "emulator-5554") |
| `spawn_process` | `bool` | Whether to spawn the process if not found |

**Sources:** [binder_trace/binder_trace/generator.py:26-36]()

### Device Connection

Device connection follows this priority:

1. If `device_name` is provided, connect to that specific device using `frida.get_device(device_name)`
2. Otherwise, default to USB device using `frida.get_usb_device()`

```mermaid
flowchart TD
    Init["FridaInjector.__init__"]
    CheckName{"device_name<br/>provided?"}
    GetNamed["frida.get_device(device_name)"]
    GetUSB["frida.get_usb_device()"]
    StoreDevice["self.device = device"]
    
    Init --> CheckName
    CheckName -->|"Yes"| GetNamed
    CheckName -->|"No"| GetUSB
    GetNamed --> StoreDevice
    GetUSB --> StoreDevice
```

**Sources:** [binder_trace/binder_trace/generator.py:53-56]()

### JavaScript Script Loading

The JavaScript hook is loaded from a static file location at initialization:

```python
SCRIPT_FILE = os.path.join(os.path.dirname(__file__), "js/interceptbinder.js")
```

The script content is read once during initialization and stored for injection:

**Sources:** [binder_trace/binder_trace/generator.py:24](), [binder_trace/binder_trace/generator.py:50-51]()

---

## Process Attachment and Spawning

The `start()` method implements a fallback mechanism for process attachment:

```mermaid
flowchart TD
    Start["start() called"]
    TryAttach["Try: device.attach(process_identifier)"]
    AttachSuccess{"Attach<br/>successful?"}
    CreateSession["session created"]
    CheckSpawn{"ProcessNotFoundError<br/>and spawn_process?"}
    Spawn["device.spawn([process_identifier])"]
    Recurse["Call start() recursively"]
    Raise["Raise ProcessNotFoundError"]
    
    Start --> TryAttach
    TryAttach --> AttachSuccess
    AttachSuccess -->|"Yes"| CreateSession
    AttachSuccess -->|"No"| CheckSpawn
    CheckSpawn -->|"Yes"| Spawn
    CheckSpawn -->|"No"| Raise
    Spawn --> Recurse
    Recurse --> TryAttach
```

**Key Implementation Details:**

- **Attach First:** Always attempts to attach to an existing process first [binder_trace/binder_trace/generator.py:63]()
- **Spawn on Failure:** If `ProcessNotFoundError` is raised and `spawn_process` is `True`, spawns the process [binder_trace/binder_trace/generator.py:65-66]()
- **Recursive Call:** After spawning, recursively calls `start()` to attach to the newly spawned process [binder_trace/binder_trace/generator.py:67]()
- **Error Propagation:** If spawning is disabled, re-raises the `ProcessNotFoundError` [binder_trace/binder_trace/generator.py:70]()

**Sources:** [binder_trace/binder_trace/generator.py:58-70]()

---

## Script Injection Lifecycle

The complete injection lifecycle from `start()` to `stop()` involves multiple stages:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant FI as FridaInjector
    participant Thread as Handler Thread
    participant Device as Frida Device
    participant Script as JS Script
    
    Main->>FI: start()
    FI->>Device: attach(process_identifier)
    Device-->>FI: session
    FI->>FI: session.create_script(script_content)
    FI->>FI: script.on("message", _message_handler)
    FI->>Thread: Start _handler_process thread
    Thread->>Script: script.load()
    
    alt spawn_process == True
        Thread->>Device: device.resume(process_identifier)
    end
    
    Thread->>Script: script.exports.init(...)
    Script-->>Thread: Initialization complete
    Thread->>FI: message_queue.put("Connected")
    Thread->>Thread: _stop_event.wait()
    
    Note over Thread: Thread blocks here<br/>until stop() is called
    
    Main->>FI: stop()
    FI->>Thread: _stop_event.set()
    Thread->>Thread: Wake from wait()
    Thread->>FI: session.detach()
    Thread-->>Main: Thread joins
```

**Sources:** [binder_trace/binder_trace/generator.py:58-120]()

### Thread Management

The injection runs in a separate thread managed by `_handler_process`:

- **Thread Creation:** [binder_trace/binder_trace/generator.py:76]()
- **Thread Start:** [binder_trace/binder_trace/generator.py:77]()
- **Thread Function:** `_start()` method [binder_trace/binder_trace/generator.py:105-120]()
- **Thread Synchronization:** Uses `_stop_event` (threading.Event) for clean shutdown [binder_trace/binder_trace/generator.py:84-86]()

**Sources:** [binder_trace/binder_trace/generator.py:76-77](), [binder_trace/binder_trace/generator.py:105-120]()

### Script Initialization

After loading, the script is initialized with configuration:

```python
self.script.exports.init(None, {"connected": "true", "version": self.android_version})
```

This passes the Android version to the JavaScript hook, which uses it for version-specific behavior.

**Sources:** [binder_trace/binder_trace/generator.py:111]()

---

## Message Handling and Routing

### Message Handler

The `_message_handler` method serves as the callback for all messages from the JavaScript hook:

```mermaid
flowchart TD
    JSMessage["JavaScript sends message<br/>(message, data)"]
    Handler["_message_handler(message, data)"]
    RecordCheck{"self.recording?"}
    CallParsing["parsing.on_message(...)"]
    ParseResult{"block returned?"}
    EnqueueBlock["block_queue.put(block)"]
    LogError["Log to parsing_log"]
    Done["Return"]
    
    JSMessage --> Handler
    Handler --> RecordCheck
    RecordCheck -->|"False"| Done
    RecordCheck -->|"True"| CallParsing
    CallParsing --> ParseResult
    ParseResult -->|"Yes"| EnqueueBlock
    ParseResult -->|"No"| Done
    EnqueueBlock --> Done
    
    CallParsing -.->|"Exception"| LogError
    LogError --> Done
```

**Error Handling:**

The message handler wraps parsing in a try-except block to prevent individual parsing failures from crashing the injection system:

**Sources:** [binder_trace/binder_trace/generator.py:95-103]()

### Message Handler Parameters

The handler receives two parameters from Frida:

| Parameter | Type | Content |
|-----------|------|---------|
| `message` | `Any` | Frida message object containing metadata and payload |
| `data` | `Any` | Raw binary data (Parcel bytes for Binder transactions) |

These are passed directly to `parsing.on_message()` along with:
- `self.struct_store` - Structure definitions for the target Android version
- `self.android_version` - Android version number for version-specific parsing

**Sources:** [binder_trace/binder_trace/generator.py:98]()

---

## Queue Management

The `FridaInjector` manages two queues for inter-thread communication:

### Queue Architecture

```mermaid
graph LR
    subgraph "Handler Thread"
        JSHook["JavaScript Hook"]
        MessageHandler["_message_handler"]
        Parsing["parsing.on_message"]
    end
    
    subgraph "Queues"
        MessageQueue["message_queue<br/>Queue[str]"]
        BlockQueue["block_queue<br/>Queue[Block]"]
    end
    
    subgraph "Main Thread"
        TUI["TUI Display"]
        Status["Status Messages"]
    end
    
    JSHook -->|"message events"| MessageHandler
    MessageHandler -->|"struct_store, message, data"| Parsing
    Parsing -->|"Block objects"| BlockQueue
    MessageHandler -->|"'Connected'"| MessageQueue
    BlockQueue --> TUI
    MessageQueue --> Status
```

### Queue Descriptions

| Queue | Type | Purpose | Producer | Consumer |
|-------|------|---------|----------|----------|
| `message_queue` | `Queue[str]` | Status messages (e.g., "Connected") | Handler thread | Main thread (TUI) |
| `block_queue` | `Queue[Block]` | Parsed Binder transaction blocks | Handler thread | Main thread (TUI) |

**Sources:** [binder_trace/binder_trace/generator.py:43-44]()

### Block Queue Flow

Parsed `Block` objects flow through the system as follows:

1. JavaScript hook intercepts Binder transaction
2. `_message_handler` receives message and data
3. `parsing.on_message` parses into `Block` object
4. Block is enqueued: `self.block_queue.put(block)` [binder_trace/binder_trace/generator.py:100]()
5. TUI consumes blocks from queue for display

**Sources:** [binder_trace/binder_trace/generator.py:98-100]()

---

## Recording Control

The injection system supports pausing and resuming transaction capture without stopping the hook:

### Recording State

```mermaid
stateDiagram-v2
    [*] --> Recording: FridaInjector.__init__
    Recording --> Paused: pause_unpause()
    Paused --> Recording: pause_unpause()
    
    note right of Recording
        self.recording = True
        Messages processed
    end note
    
    note right of Paused
        self.recording = False
        Messages discarded
    end note
```

### Implementation

The `pause_unpause()` method toggles the recording state:

```python
def pause_unpause(self):
    """Pause or unpause capture of binder messages from the injector."""
    self.recording = not self.recording
    return self.recording
```

When `self.recording` is `False`, the message handler immediately returns without processing:

**Sources:** [binder_trace/binder_trace/generator.py:90-93](), [binder_trace/binder_trace/generator.py:97]()

### Recording Behavior

| State | `self.recording` | Behavior |
|-------|------------------|----------|
| Recording | `True` | Messages parsed and enqueued to `block_queue` |
| Paused | `False` | Messages received but discarded without parsing |

This allows users to temporarily stop capturing transactions (e.g., to reduce noise) without disconnecting from the process.

**Sources:** [binder_trace/binder_trace/generator.py:97-100]()

---

## Shutdown Sequence

The clean shutdown process ensures proper resource cleanup:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant FI as FridaInjector
    participant Event as _stop_event
    participant Thread as Handler Thread
    participant Session as Frida Session
    
    Main->>FI: stop()
    FI->>Event: set()
    Note over Thread: Blocked on wait()
    Event-->>Thread: Wake up
    Thread->>Session: detach()
    Thread-->>FI: Thread function returns
    FI->>Thread: join()
    Thread-->>Main: Thread joined
    Main-->>Main: Cleanup complete
```

**Shutdown Steps:**

1. **Signal Stop:** Set the `_stop_event` [binder_trace/binder_trace/generator.py:84]()
2. **Wait for Thread:** Handler thread wakes from `wait()` [binder_trace/binder_trace/generator.py:115]()
3. **Detach Session:** Cleanly detach from the target process [binder_trace/binder_trace/generator.py:119]()
4. **Join Thread:** Main thread waits for handler thread to complete [binder_trace/binder_trace/generator.py:86]()

**Sources:** [binder_trace/binder_trace/generator.py:80-88](), [binder_trace/binder_trace/generator.py:114-120]()

---

## Integration Points

### With CLI Entry Point

The `FridaInjector` is created and managed by the CLI entry point:
- Initialized with command-line arguments
- `start()` called to begin injection
- `stop()` called on application exit

See [CLI Entry Point](#5.1) for details.

### With Parsing Engine

Messages are routed to the parsing engine via:
- Direct function call to `parsing.on_message()` [binder_trace/binder_trace/generator.py:98]()
- Passing `struct_store` for structure lookup
- Passing `android_version` for version-specific logic

See [Parsing Engine](#5.4) for message processing details.

### With JavaScript Hook

The JavaScript hook is loaded and controlled by the injector:
- Script loaded from `js/interceptbinder.js` [binder_trace/binder_trace/generator.py:24]()
- Initialized with Android version [binder_trace/binder_trace/generator.py:111]()
- Sends messages via Frida's message API

See [Binder Interception Hook](#5.3) for JavaScript implementation.

**Sources:** [binder_trace/binder_trace/generator.py:1-121]()

---

# Page: Binder Interception Hook

# Binder Interception Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)
- [binder_trace/binder_trace/js/interceptbinder.js](binder_trace/binder_trace/js/interceptbinder.js)

</details>



## Purpose and Scope

This page documents the JavaScript-based interception mechanism that runs inside the target Android process. The `interceptbinder.js` script uses Frida's `Interceptor` API to hook native Binder functions, parse Parcel structures at the native level, and transmit raw transaction data to the host for further processing.

For information about how this script is loaded and managed, see [Frida Injection System](#5.2). For details on how the transmitted data is parsed on the host side, see [Parsing Engine](#5.4).

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:1-249]()

---

## Script Initialization and Configuration

### Loading and Initialization Flow

```mermaid
sequenceDiagram
    participant FI as "FridaInjector"
    participant FS as "Frida Session"
    participant JS as "interceptbinder.js"
    participant Hook as "IPCThreadState Hook"
    
    FI->>FI: "Read SCRIPT_FILE"
    FI->>FS: "create_script()"
    FS->>JS: "Load script"
    JS->>JS: "Define RPC exports"
    FI->>JS: "exports.init(params)"
    JS->>JS: "Configure filters"
    JS->>JS: "Set android_version"
    JS->>Hook: "Attach interceptor"
    Hook-->>JS: "Hook active"
    JS-->>FI: "Initialization complete"
```

The script is loaded by `FridaInjector` from `SCRIPT_FILE` and initialized through the `rpc.exports.init()` function. The initialization process configures filtering rules and sets the Android version for version-specific parsing.

**Sources:** [binder_trace/binder_trace/generator.py:50-51](), [binder_trace/binder_trace/generator.py:111](), [binder_trace/binder_trace/js/interceptbinder.js:25-84]()

### Configuration Parameters

The `init()` function accepts a parameters object with the following fields:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `exclude` | Array | List of interface descriptors to exclude | `[]` |
| `exclude_re` | String | Regex pattern for exclusion | N/A |
| `include` | Array | List of interface descriptors to include | `[]` |
| `include_re` | String | Regex pattern for inclusion | N/A |
| `verbosity` | Integer | Logging verbosity (0-2) | `1` |
| `connected` | String | Enables silent mode when set | N/A |
| `version` | Integer | Android version number | `11` |

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:26-84]()

---

## Native Structure Definitions

The script defines JavaScript accessors for three critical Binder native structures. These structures are read directly from memory using Frida's pointer API.

### Structure Layout Diagram

```mermaid
classDiagram
    class binder_write_read {
        +uint64 write_size
        +uint64 write_consumed
        +pointer write_buffer
        +uint64 read_size
        +uint64 read_consumed
        +pointer read_buffer
    }
    
    class interface_token {
        +uint32 strict_mode_policy
        +uint32 work_source_uid
        +uint32 version_header
        +uint32 descriptor_length
        +string descriptor
    }
    
    class parcel_32bit {
        +uint32 error
        +pointer data
        +uint32 data_size
        +uint32 data_capacity
        +uint32 data_pos
        +pointer objects
        +uint32 objects_size
        +uint32 objects_capacity
        +uint32 next_object_hint
        +uint8 objects_sorted
    }
    
    class parcel_64bit {
        +uint64 error
        +pointer data
        +uint64 data_size
        +uint64 data_capacity
        +uint64 data_pos
        +pointer objects
        +uint64 objects_size
        +uint64 objects_capacity
        +uint64 next_object_hint
        +uint8 objects_sorted
    }
```

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:103-170]()

### binder_write_read Structure

This structure represents the Binder write-read transaction buffer passed to the kernel via `ioctl()`. The script defines accessors at specific offsets:

```javascript
function binder_write_read(ptr) {
    return {
        ptr: ptr,
        get write_size() { return this.ptr.readU64(); },
        get write_consumed() { return this.ptr.add(8).readU64(); },
        get write_buffer() { return this.ptr.add(16).readPointer(); },
        // ...
    }
}
```

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:103-113]()

### interface_token Structure

The interface token appears at the beginning of every Binder transaction Parcel and identifies the target interface. The structure layout varies by Android version:

| Field | Android 9 Offset | Android 10+ Offset |
|-------|-----------------|-------------------|
| `strict_mode_policy` | +0 | +0 |
| `work_source_uid` | +4 | +4 |
| `version_header` | N/A | +8 |
| `descriptor_length` | +4 | +12 |
| `descriptor` (UTF-16) | +8 | +16 |

The `interface_token()` function conditionally reads fields based on the `android_version` global variable.

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:115-136]()

### parcel Structure (Architecture-Specific)

The Parcel structure layout differs between 32-bit and 64-bit architectures. The script detects the architecture using `Process.arch` and returns the appropriate accessor:

**32-bit architectures (`ia32`, `arm`):**
- All integer fields are 32-bit (`readU32()`)
- Total structure size: ~37+ bytes

**64-bit architectures (`arm64`, `x86_64`):**
- Integer fields are 64-bit (`readU64()`)
- Total structure size: ~73+ bytes

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:138-170]()

---

## IPCThreadState::transact Interception

### Hook Attachment

The core interception occurs at the `IPCThreadState::transact()` function in `libbinder.so`. This function is responsible for all Binder transactions in the process.

```mermaid
graph TB
    subgraph "Target Process"
        App["Application Code"]
        Proxy["Binder Proxy"]
        IPCThread["IPCThreadState::transact"]
        Kernel["Binder Kernel Driver"]
    end
    
    subgraph "Frida Hook"
        Interceptor["Interceptor.attach"]
        OnEnter["onEnter Callback"]
        OnLeave["onLeave Callback"]
    end
    
    App --> Proxy
    Proxy --> IPCThread
    IPCThread --> Kernel
    Interceptor --> IPCThread
    IPCThread --> OnEnter
    OnEnter --> |"Extract TRANSACT"| SendTransact["send() TRANSACT"]
    Kernel --> OnLeave
    OnLeave --> |"Extract REPLY"| SendReply["send() REPLY"]
```

The mangled C++ function name is:
```
_ZN7android14IPCThreadState8transactEijRKNS_6ParcelEPS1_j
```

This corresponds to:
```cpp
android::IPCThreadState::transact(int, unsigned int, android::Parcel const&, android::Parcel*, unsigned int)
```

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:205-249]()

### Function Arguments

The `onEnter` callback receives the following arguments:

| Index | Type | Description |
|-------|------|-------------|
| `args[0]` | `this` pointer | IPCThreadState instance |
| `args[1]` | `int` | Binder handle |
| `args[2]` | `uint` | Transaction code |
| `args[3]` | `Parcel*` | Data Parcel (input) |
| `args[4]` | `Parcel*` | Reply Parcel (output) |
| `args[5]` | `uint` | Flags (e.g., `TF_ONE_WAY`) |

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:210-213]()

### onEnter: Transaction Data Extraction

```mermaid
flowchart TD
    Start["onEnter Called"]
    ParseParcel["Parse args[3] as Parcel"]
    CheckNull{"data.data<br/>isNull?"}
    CheckFilter{"check_printable_<br/>descriptor()?"}
    ExtractToken["Extract interface_token"]
    SendTransact["send() with type=TRANSACT"]
    CheckOneWay{"One-way<br/>transaction?"}
    StoreReply["Store reply Parcel<br/>in this.reply"]
    End["Return"]
    
    Start --> ParseParcel
    ParseParcel --> CheckNull
    CheckNull -->|Yes| End
    CheckNull -->|No| CheckFilter
    CheckFilter -->|No| End
    CheckFilter -->|Yes| ExtractToken
    ExtractToken --> SendTransact
    SendTransact --> CheckOneWay
    CheckOneWay -->|Yes| End
    CheckOneWay -->|No| StoreReply
    StoreReply --> End
```

The `onEnter` callback:
1. Parses the data Parcel from `args[3]`
2. Checks if the data pointer is null (skip if null)
3. Extracts the interface descriptor from the interface token
4. Checks filtering rules (note: currently unused, filtering happens host-side)
5. Calls `print_transaction()` which sends the transaction data
6. Stores the reply Parcel pointer if not a one-way transaction (flag `0x1`)

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:210-234]()

### onLeave: Reply Data Extraction

The `onLeave` callback executes after the kernel returns the reply:

1. Checks if `this.reply` is a valid Parcel (non-one-way transactions)
2. Reads the reply data from `this.reply.data`
3. Sends the reply data with type `"REPLY"`
4. Includes the original transaction code and descriptor for correlation
5. Clears `this.reply` to prevent duplicate processing

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:236-248]()

---

## Data Extraction and Transmission

### Transaction Message Format

When `send()` is called in silent mode, it transmits structured data to the host:

**TRANSACT Message:**
```javascript
send(
    {"type": "TRANSACT", "code": code.toInt32()},
    p.data.readByteArray(p.data_size)
)
```

**REPLY Message:**
```javascript
send(
    {"type": "REPLY", "code": this.code, "descriptor": this.descriptor},
    this.reply.data.readByteArray(this.reply.data_size)
)
```

The first argument is a JSON object containing metadata, and the second argument is the raw Parcel data as a byte array.

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:177](), [binder_trace/binder_trace/js/interceptbinder.js:242]()

### Message Reception on Host

```mermaid
sequenceDiagram
    participant Hook as "interceptbinder.js"
    participant Frida as "Frida Transport"
    participant MH as "_message_handler"
    participant Parser as "parsing.on_message"
    participant Queue as "block_queue"
    
    Hook->>Frida: "send(metadata, data)"
    Frida->>MH: "callback(message, data)"
    MH->>MH: "Check self.recording"
    MH->>Parser: "on_message(message, data)"
    Parser->>Parser: "Parse Parcel bytes"
    Parser-->>MH: "Return Block object"
    MH->>Queue: "put(block)"
```

The host-side `_message_handler()` in `FridaInjector` receives these messages and routes them to the parsing engine. The `message` parameter contains the metadata dictionary, and the `data` parameter contains the raw Parcel bytes.

**Sources:** [binder_trace/binder_trace/generator.py:95-103]()

### print_transaction Function

The `print_transaction()` function handles both verbose console output and silent data transmission:

| Mode | Behavior |
|------|----------|
| Silent (`silent=true`) | Call `send()` with raw data |
| Verbosity 0 | Print descriptor and code only |
| Verbosity 1 | Print JSON + hexdump |
| Verbosity 2 | Print with extra newlines + JSON + hexdump |

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:172-200]()

---

## Android Version Compatibility

### Version-Specific Parsing

The script adapts its parsing behavior based on the `android_version` global variable set during initialization. This is critical for correctly parsing the interface token structure, which changed between Android 9 and Android 10.

**Android 9 and earlier:**
```javascript
get descriptor_length() { return this.ptr.add(4).readU32(); }
get descriptor() { return this.ptr.add(8).readUtf16String(this.descriptor_length); }
```

**Android 10 and later:**
```javascript
get descriptor_length() { return this.ptr.add(12).readU32(); }
get descriptor() { return this.ptr.add(16).readUtf16String(this.descriptor_length); }
```

The additional 8 bytes in Android 10+ are due to the introduction of the `version_header` field.

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:121-134]()

### Version Parameter Flow

```mermaid
flowchart LR
    CLI["CLI --android-version X"]
    Injector["FridaInjector<br/>android_version"]
    Init["script.exports.init<br/>version: X"]
    Global["android_version<br/>global variable"]
    Token["interface_token()<br/>conditional offsets"]
    
    CLI --> Injector
    Injector --> Init
    Init --> Global
    Global --> Token
```

**Sources:** [binder_trace/binder_trace/generator.py:27-28](), [binder_trace/binder_trace/generator.py:111](), [binder_trace/binder_trace/js/interceptbinder.js:79-81]()

---

## Filtering Mechanism (Deprecated)

The script includes a filtering mechanism using `check_printable_descriptor()`, but this is no longer actively used. The comments indicate that filtering was moved to the host side:

> Note: this filtering mechanism here doesn't actually get used - I moved to filtering displayed parcels rather than filtering which parcels are captured.

The filtering logic still exists for backwards compatibility but is bypassed in normal operation. All transactions are captured and sent to the host, where filtering is applied during display.

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:7-10](), [binder_trace/binder_trace/js/interceptbinder.js:87-101]()

---

## Summary

The `interceptbinder.js` script provides low-level interception of Binder IPC transactions by:

1. **Hooking** the native `IPCThreadState::transact()` function in `libbinder.so`
2. **Parsing** native Parcel structures directly from memory using architecture-specific accessors
3. **Extracting** raw transaction and reply data as byte arrays
4. **Transmitting** metadata and raw bytes to the host via Frida's message channel
5. **Adapting** to different Android versions through conditional parsing logic

This design allows all Parcel parsing complexity to be handled on the host side (in Python), while the JavaScript hook remains lightweight and focused on data extraction.

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:1-249](), [binder_trace/binder_trace/generator.py:1-121]()

---

# Page: Parsing Engine

# Parsing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)
- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



The Parsing Engine is the central orchestration layer that transforms raw Binder transaction messages received from Frida into structured `Block` objects. It determines whether a message is a `TRANSACT` (method call) or `REPLY` (method return), retrieves the appropriate structure definitions, and coordinates the recursive deserialization of parcel data into a hierarchical field tree.

For low-level parcel data type reading, see [Parcel Deserialization](#5.5). For the Frida injection system that calls this engine, see [Frida Injection System](#5.2). For the data structures produced by this engine, see [Data Structures](#5.6).

## Purpose and Scope

The parsing engine in [binder_trace/binder_trace/parsing.py]() serves as the message routing and coordination layer. It receives raw messages from the Frida hook, determines the appropriate parsing strategy based on message type, looks up structure definitions, and orchestrates the recursive parsing process. The engine does not perform low-level byte reading (that's handled by `ParcelParser`), but rather coordinates which structure definitions to apply and in what order.

## Architecture Overview

```mermaid
flowchart TB
    subgraph "Frida Layer"
        FridaHandler["FridaInjector._message_handler<br/>(generator.py:95)"]
        Message["message dict<br/>{payload: {type, code, descriptor}}"]
        Data["data: bytes<br/>(raw parcel bytes)"]
    end
    
    subgraph "Parsing Engine"
        OnMessage["on_message()<br/>(parsing.py:26)"]
        TypeCheck{"message type?"}
        OnMessageIn["on_message_in()<br/>(parsing.py:112)<br/>TRANSACT handler"]
        OnMessageOut["on_message_out()<br/>(parsing.py:68)<br/>REPLY handler"]
    end
    
    subgraph "Structure Lookup"
        StructStore["StructureStore<br/>get_interface()<br/>get_struct()"]
        InterfaceDef["Interface Definition<br/>(calls, full_name)"]
        CallDef["Call Definition<br/>(in, out, oneWay)"]
    end
    
    subgraph "Recursive Parsing"
        ReadInput["read_interface_input()<br/>(parsing.py:337)"]
        ReadOutput["read_interface_output()<br/>(parsing.py:317)"]
        Parse["parse()<br/>(parsing.py:276)"]
        ParcelParser["ParcelParser<br/>(parcel.py)"]
    end
    
    subgraph "Output"
        BlockObj["Block object<br/>(parsedParcel.py)<br/>direction, interface, method, fields"]
        BlockQueue["block_queue<br/>(generator.py:44)"]
    end
    
    FridaHandler -->|"calls with message, data"| OnMessage
    Message --> OnMessage
    Data --> OnMessage
    OnMessage --> TypeCheck
    TypeCheck -->|"TRANSACT"| OnMessageIn
    TypeCheck -->|"REPLY"| OnMessageOut
    
    OnMessageIn --> StructStore
    OnMessageOut --> StructStore
    StructStore --> InterfaceDef
    InterfaceDef --> CallDef
    
    OnMessageIn -->|"creates ParcelParser"| ParcelParser
    OnMessageOut -->|"creates ParcelParser"| ParcelParser
    
    CallDef --> ReadInput
    CallDef --> ReadOutput
    OnMessageIn --> ReadInput
    OnMessageOut --> ReadOutput
    
    ReadInput --> Parse
    ReadOutput --> Parse
    Parse -->|"recursive calls"| Parse
    Parse --> ParcelParser
    
    OnMessageIn --> BlockObj
    OnMessageOut --> BlockObj
    BlockObj --> BlockQueue
    
    style OnMessage fill:#ffe1e1
    style Parse fill:#ffe1e1
    style TypeCheck fill:#fff4e1
```

**Sources:** [binder_trace/binder_trace/parsing.py:26-65](), [binder_trace/binder_trace/generator.py:95-104]()

## Entry Point: on_message

The `on_message` function [binder_trace/binder_trace/parsing.py:26-65]() is the entry point called by `FridaInjector._message_handler`. It receives three key pieces of information:

| Parameter | Type | Description |
|-----------|------|-------------|
| `struct_store` | `StructureStore` | Provides access to version-specific structure definitions |
| `message` | `dict` | Contains `payload` with `type`, `code`, and optionally `descriptor` |
| `data` | `bytes` | Raw parcel byte buffer |
| `android_version` | `int` | Android version number for version-specific parsing |

The function performs the following operations:

1. **Null Check**: Returns `None` if `data` is `None` [binder_trace/binder_trace/parsing.py:40-42]()
2. **Frame Numbering**: Increments global `frameNumber` for tracking [binder_trace/binder_trace/parsing.py:45-46]()
3. **Parser Creation**: Creates a `ParcelParser` instance [binder_trace/binder_trace/parsing.py:50]()
4. **Type Routing**: Dispatches to either `on_message_in` or `on_message_out` based on `message["payload"]["type"]` [binder_trace/binder_trace/parsing.py:55-60]()
5. **Block Return**: Returns the parsed `Block` object or `None`

**Sources:** [binder_trace/binder_trace/parsing.py:26-65]()

## TRANSACT vs REPLY Processing

The parsing engine uses fundamentally different strategies for `TRANSACT` (incoming call) and `REPLY` (return value) messages due to their structural differences:

```mermaid
flowchart LR
    subgraph TRANSACT["TRANSACT Processing"]
        T1["Read interface token<br/>(parse_field: read_interface_token)"]
        T2["Extract descriptor<br/>from token"]
        T3["Look up interface<br/>(struct_store.get_interface)"]
        T4["Get call definition<br/>(get_call)"]
        T5["Parse input fields<br/>(read_interface_input)"]
        T6["Create Block<br/>(Direction.IN)"]
        
        T1 --> T2 --> T3 --> T4 --> T5 --> T6
    end
    
    subgraph REPLY["REPLY Processing"]
        R1["descriptor provided<br/>in message payload"]
        R2["Look up interface<br/>(struct_store.get_interface)"]
        R3["Get call definition<br/>(get_call)"]
        R4["Parse output fields<br/>(read_interface_output)"]
        R5["Create Block<br/>(Direction.OUT)"]
        
        R1 --> R2 --> R3 --> R4 --> R5
    end
    
    style TRANSACT fill:#e1f5ff
    style REPLY fill:#ffe1e1
```

**Sources:** [binder_trace/binder_trace/parsing.py:68-156]()

### TRANSACT Processing (on_message_in)

When processing a `TRANSACT` message [binder_trace/binder_trace/parsing.py:112-156](), the engine:

1. **Short Parcel Check**: Returns `None` if parcel is ≤4 bytes [binder_trace/binder_trace/parsing.py:120-122]()
2. **Interface Token Parsing**: Calls `parcel.read_interface_token()` which reads the strict mode policy, work source UID, and interface descriptor [binder_trace/binder_trace/parsing.py:125]()
3. **Descriptor Extraction**: Extracts the descriptor from the "Token Descriptor" field [binder_trace/binder_trace/parsing.py:126]()
4. **Interface Lookup**: Retrieves interface definition using `struct_store.get_interface(descriptor)` [binder_trace/binder_trace/parsing.py:127]()
5. **Call Lookup**: Gets the specific call definition using `get_call(interface, code)` [binder_trace/binder_trace/parsing.py:129]()
6. **Block Creation**: Creates a `Block` with `Direction.IN`, including the interface token in the root field [binder_trace/binder_trace/parsing.py:131-139]()
7. **Input Parsing**: Calls `read_interface_input(call, parcel, root_field)` to parse method parameters [binder_trace/binder_trace/parsing.py:142]()

The interface token is critical for `TRANSACT` messages because it identifies which interface is being called. Without it, the parser cannot determine what structure definitions to use.

**Sources:** [binder_trace/binder_trace/parsing.py:112-156]()

### REPLY Processing (on_message_out)

When processing a `REPLY` message [binder_trace/binder_trace/parsing.py:68-109](), the engine:

1. **Direct Descriptor**: Uses the descriptor from `message["payload"]["descriptor"]` [binder_trace/binder_trace/parsing.py:74]()
2. **Interface Lookup**: Retrieves interface definition using `struct_store.get_interface(descriptor)` [binder_trace/binder_trace/parsing.py:77]()
3. **Call Lookup**: Gets the specific call definition using `get_call(interface, code)` [binder_trace/binder_trace/parsing.py:78]()
4. **Block Creation**: Creates a `Block` with `Direction.OUT`, without an interface token [binder_trace/binder_trace/parsing.py:80-88]()
5. **Output Parsing**: Calls `read_interface_output(call, parcel, root_field)` to parse return values [binder_trace/binder_trace/parsing.py:91]()

`REPLY` messages do not contain an interface token because the descriptor is tracked by the Frida hook and included in the message payload. This allows the parser to directly look up the interface without reading from the parcel.

**Sources:** [binder_trace/binder_trace/parsing.py:68-109]()

## Recursive Parse Function

The core of the parsing engine is the `parse` function [binder_trace/binder_trace/parsing.py:276-306](), which recursively processes structure definitions. It dispatches to specialized handlers based on the definition format:

```mermaid
flowchart TD
    ParseEntry["parse(definition, parcel, parent)"]
    
    CheckType{"Check definition keys"}
    
    ParcelType["__parcelType present?<br/>parse_parcel_type()"]
    GenericType["__type present?<br/>parse_generic_type()"]
    Repeated["__repeated present?<br/>parse_repeated_value()"]
    Conditional["__conditional present?<br/>parse_conditional()"]
    Simple["Simple value<br/>parse_value_from_definition()"]
    
    PTHandler["Parse Parcelable<br/>or ParcelableVector<br/>(check overrides)"]
    GTHandler["Parse List<T><br/>(readList)"]
    RPHandler["Loop N times<br/>(backreference count)"]
    CNHandler["Check backreference<br/>(only parse if truthy)"]
    SVHandler["Single field<br/>(getattr parcel reader)"]
    
    ParseEntry --> CheckType
    CheckType -->|"has __parcelType"| ParcelType
    CheckType -->|"has __type"| GenericType
    CheckType -->|"has __repeated"| Repeated
    CheckType -->|"has __conditional"| Conditional
    CheckType -->|"else"| Simple
    
    ParcelType --> PTHandler
    GenericType --> GTHandler
    Repeated --> RPHandler
    Conditional --> CNHandler
    Simple --> SVHandler
    
    RPHandler -->|"for each iteration"| ParseEntry
    CNHandler -->|"if true"| ParseEntry
    
    style ParseEntry fill:#ffe1e1
    style CheckType fill:#fff4e1
```

**Sources:** [binder_trace/binder_trace/parsing.py:276-306]()

### Parse Handler Types

| Handler Function | Definition Key | Purpose |
|-----------------|----------------|---------|
| `parse_parcel_type` | `__parcelType` | Parses a `Parcelable` or `ParcelableVector` with type specified |
| `parse_generic_type` | `__type` | Parses a `List<T>` with generic type |
| `parse_repeated_value` | `__repeated` | Loops parsing based on a backreference count field |
| `parse_conditional` | `__conditional` | Conditionally parses based on a backreference boolean |
| `parse_value_from_definition` | (simple dict) | Parses a single field using a reader function name |

**Sources:** [binder_trace/binder_trace/parsing.py:159-306]()

### Simple Value Parsing

For simple value definitions [binder_trace/binder_trace/parsing.py:196-211](), the function expects a single key-value pair like:

```
{"effectType": "readInt32"}
{"volume": "readFloat"}
```

The function:
1. Extracts the field name and reader function name [binder_trace/binder_trace/parsing.py:209]()
2. Uses `getattr(parcel, read_func)` to get the reader method [binder_trace/binder_trace/parsing.py:210]()
3. Calls `parcel.parse_field(name, "", reader, parent)` to parse and add to parent [binder_trace/binder_trace/parsing.py:211]()

This maps structure definition function names (like `"readInt32"`) directly to `ParcelParser` methods.

**Sources:** [binder_trace/binder_trace/parsing.py:196-211]()

### Conditional Parsing

Conditional parsing [binder_trace/binder_trace/parsing.py:214-244]() allows fields to be present only if a previous field has a truthy value:

```mermaid
flowchart TD
    Start["parse_conditional()<br/>(parsing.py:214)"]
    Extract["Extract __conditional<br/>and __backreference"]
    WalkBack["parent.walk_back_to(backreference)"]
    Check{"backreference<br/>field found?"}
    CheckValue{"field.content<br/>truthy?"}
    CreateField["Create 'Conditional On' field"]
    ParseLoop["for var in conditional:<br/>parse(var, parcel, field)"]
    SetPosition["Set field.position<br/>(start, end)"]
    Empty["Return Field.empty()"]
    
    Start --> Extract --> WalkBack --> Check
    Check -->|"No"| Error["Raise ParseError"]
    Check -->|"Yes"| CheckValue
    CheckValue -->|"False/0/None"| Empty
    CheckValue -->|"True/Non-zero"| CreateField
    CreateField --> ParseLoop
    ParseLoop --> SetPosition
    
    style Start fill:#ffe1e1
    style CheckValue fill:#fff4e1
```

This mechanism allows structure definitions to express optional fields without requiring complex conditional logic in the parser itself. The backreference field must have been previously parsed and accessible via `parent.walk_back_to()`.

**Sources:** [binder_trace/binder_trace/parsing.py:214-244]()

### Repeated Value Parsing

Repeated value parsing [binder_trace/binder_trace/parsing.py:247-273]() allows arrays/lists to be defined without explicit vector types:

1. **Extract Count**: Gets `__backreference` field name [binder_trace/binder_trace/parsing.py:256]()
2. **Walk Back**: Uses `parent_field.walk_back_to(backreference)` to find the count field [binder_trace/binder_trace/parsing.py:258]()
3. **Get Count**: Extracts integer count from the field content [binder_trace/binder_trace/parsing.py:269]()
4. **Loop Parse**: For each iteration, parses all elements in `__repeated` array [binder_trace/binder_trace/parsing.py:271-273]()

This allows structure definitions like:

```json
{"count": "readInt32"}
{"__repeated": [...fields...], "__backreference": "count"}
```

**Sources:** [binder_trace/binder_trace/parsing.py:247-273]()

## Interface Input/Output Reading

The `read_interface_input` and `read_interface_output` functions coordinate parsing of all parameters or return values for a given call:

```mermaid
flowchart LR
    subgraph Input["read_interface_input<br/>(parsing.py:337)"]
        I1["Iterate call['in'] array"]
        I2["For each definition:<br/>parse(definition, parcel, parent)"]
        I1 --> I2
    end
    
    subgraph Output["read_interface_output<br/>(parsing.py:317)"]
        O1["Iterate call['out'] array"]
        O2["For each definition:<br/>parse(definition, parcel, parent)"]
        O3["Check for exception:<br/>if readException in values"]
        O4{"Exception<br/>occurred?"}
        O5["Break loop<br/>(no further parsing)"]
        
        O1 --> O2 --> O3 --> O4
        O4 -->|"Yes"| O5
        O4 -->|"No"| O2
    end
    
    style Input fill:#e1f5ff
    style Output fill:#ffe1e1
```

**Sources:** [binder_trace/binder_trace/parsing.py:317-348]()

### Exception Handling in REPLY

The `read_interface_output` function [binder_trace/binder_trace/parsing.py:317-334]() contains special logic for exceptions. When parsing output fields, it checks if `"readException"` is in the current definition's values [binder_trace/binder_trace/parsing.py:332](). If an exception occurred (indicated by a non-zero exception code), the function breaks the loop [binder_trace/binder_trace/parsing.py:334]() because Binder does not serialize return values when an exception is thrown.

This is critical for avoiding parse errors: attempting to read return value fields when an exception occurred would read undefined bytes and cause parsing failures.

**Sources:** [binder_trace/binder_trace/parsing.py:317-334]()

## Call Lookup

The `get_call` function [binder_trace/binder_trace/parsing.py:309-314]() retrieves a specific call definition from an interface structure:

```python
call = next((c for c in struct["calls"] if c["code"] == code), None)
```

It searches the interface's `calls` array for a call with matching `code` (the Binder transaction code). If not found, it raises an exception. The returned call definition contains:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Method name |
| `code` | `int` | Binder transaction code |
| `oneWay` | `bool` | Whether this is a one-way call (no reply expected) |
| `in` | `list` | Array of input parameter definitions |
| `out` | `list` | Array of output/return value definitions |

**Sources:** [binder_trace/binder_trace/parsing.py:309-314]()

## Error Handling

The parsing engine implements multiple layers of error handling:

```mermaid
flowchart TD
    OnMessage["on_message"]
    TryCatch1["try-catch in on_message_in/out"]
    TryCatch2["try-catch in read_interface_input/output"]
    BlockError["block.errors = e<br/>block.unsupported_call = True"]
    LogError["parsing_log.error(e)<br/>parsing_log.error(traceback)"]
    ReturnNone["Return None<br/>(block not queued)"]
    
    OnMessage --> TryCatch1
    TryCatch1 -->|"FileNotFoundError<br/>(no struct file)"| BlockError
    TryCatch1 -->|"Other Exception"| LogError
    TryCatch1 -->|"FileNotFoundError<br/>(interface not found)"| ReturnNone
    
    TryCatch2 -->|"FileNotFoundError"| BlockError
    TryCatch2 -->|"Other Exception"| LogError
    
    BlockError --> LogError
    
    style TryCatch1 fill:#ffe1e1
    style ReturnNone fill:#ffcdd2
```

**Sources:** [binder_trace/binder_trace/parsing.py:90-106](), [binder_trace/binder_trace/parsing.py:141-156]()

### Error Categories

1. **FileNotFoundError**: Raised when an interface or parcelable structure definition is not found [binder_trace/binder_trace/parsing.py:92-94](), [binder_trace/binder_trace/parsing.py:101-105](). For calls, sets `block.unsupported_call = True`. For interfaces, returns `None`.

2. **ParseError**: Raised by `ParcelParser` when byte reading fails (bounds checks, unexpected values, etc.). Logged and stored in `block.errors` [binder_trace/binder_trace/parsing.py:95-98]().

3. **General Exceptions**: Any other exception is caught, logged with traceback, and stored in `block.errors` [binder_trace/binder_trace/parsing.py:95-98]().

Blocks with errors are still queued to the TUI, allowing users to see partial parsing results and error information.

**Sources:** [binder_trace/binder_trace/parsing.py:90-106](), [binder_trace/binder_trace/parsing.py:141-156]()

## Integration with Other Components

The parsing engine integrates with several other system components:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| `FridaInjector` | `_message_handler` calls `on_message` | Receives raw messages from device |
| `StructureStore` | `get_interface()`, `get_struct()` | Retrieves structure definitions |
| `ParcelParser` | Created in `on_message`, used by `parse` | Performs low-level byte reading |
| `overrides` module | Checked in `parse_parcel_type` | Handles special Parcelable types |
| `Block` class | Created in `on_message_in/out` | Stores parsed result |
| `Field` class | Created by `parse_field` | Represents individual fields |

**Sources:** [binder_trace/binder_trace/parsing.py:1-349](), [binder_trace/binder_trace/generator.py:95-104]()

## Message Flow Summary

```mermaid
sequenceDiagram
    participant JS as interceptbinder.js
    participant FS as frida-server
    participant FI as FridaInjector
    participant OM as on_message
    participant OMI as on_message_in/<br/>on_message_out
    participant SS as StructureStore
    participant P as parse()
    participant PP as ParcelParser
    participant BQ as block_queue

    JS->>FS: send({payload: {...}, data: bytes})
    FS->>FI: _message_handler(message, data)
    FI->>OM: on_message(struct_store, message, data, version)
    OM->>OM: frameNumber++
    OM->>PP: ParcelParser(struct_store, data, version)
    
    alt TRANSACT
        OM->>OMI: on_message_in(struct_store, parcel, code)
        OMI->>PP: read_interface_token()
        PP-->>OMI: token with descriptor
        OMI->>SS: get_interface(descriptor)
        SS-->>OMI: interface definition
        OMI->>OMI: get_call(interface, code)
        OMI->>P: read_interface_input(call, parcel, parent)
    else REPLY
        OM->>OMI: on_message_out(struct_store, parcel, code, descriptor)
        OMI->>SS: get_interface(descriptor)
        SS-->>OMI: interface definition
        OMI->>OMI: get_call(interface, code)
        OMI->>P: read_interface_output(call, parcel, parent)
    end
    
    loop For each field
        P->>P: parse(definition, parcel, parent)
        P->>PP: parcel.readXXX(parent)
        PP-->>P: field data
    end
    
    P-->>OMI: parsed fields in parent
    OMI->>OMI: Create Block
    OMI-->>OM: Block object
    OM-->>FI: Block object
    FI->>BQ: block_queue.put(block)
```

**Sources:** [binder_trace/binder_trace/parsing.py:26-156](), [binder_trace/binder_trace/generator.py:95-104]()

---

# Page: Parcel Deserialization

# Parcel Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/constants.py](binder_trace/binder_trace/constants.py)
- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This page provides a detailed technical reference for the `ParcelParser` class and the parcel deserialization system. It covers how raw Parcel bytes are read and converted into structured data, including primitive types, strings, complex objects, and Android-specific constructs.

For information about how the parsing engine orchestrates `ParcelParser` and routes messages, see [Parsing Engine](#5.4). For details about the `Field`, `Block`, and other output data structures created by the parser, see [Data Structures](#5.6).

**Sources:** [binder_trace/binder_trace/parcel.py:1-771]()

---

## ParcelParser Class

The `ParcelParser` class is the core deserialization engine that reads typed data from raw Parcel byte buffers. It maintains state about the current read position and provides methods for reading every Android Parcel type.

### Initialization and State

```python
ParcelParser(struct_store: StructureStore, data: Any, android_version: int)
```

The parser maintains three key pieces of state:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `struct_store` | `StructureStore` | Provides type definitions for Parcelables and interfaces |
| `data` | `bytes` | The raw Parcel byte buffer to read from |
| `pos` | `int` | Current read offset into the buffer |
| `android_version` | `int` | Android version for version-specific parsing logic |

The parser operates as a stateful cursor over the byte buffer. All read operations advance `pos` automatically and use Python's `struct.unpack_from()` to interpret bytes at the current position.

**Sources:** [binder_trace/binder_trace/parcel.py:24-37]()

---

## Core Parsing Infrastructure

### The parse_field Wrapper

All data reading operations are wrapped by `parse_field()`, which provides consistent field tracking and position recording:

```mermaid
graph LR
    A["parse_field()"] --> B["Create Field object"]
    B --> C["Record start position"]
    C --> D["Call read function"]
    D --> E["Record end position"]
    E --> F["Attach to parent"]
    F --> G["Return Field"]
```

**Signature:**
```python
parse_field(name: str, type_name: str, read_func: Callable, parent: Optional[Field]) -> Field
```

This method:
1. Creates a `Field` object with the given name and type
2. Records the starting byte position
3. Executes the read function (e.g., `readInt32`, `readString16`)
4. Records the ending byte position as `FieldData(start, end)`
5. Attaches the field to its parent's content list
6. Returns the field for potential further processing

**Sources:** [binder_trace/binder_trace/parcel.py:39-64]()

### Position Management

| Method | Purpose |
|--------|---------|
| `add(i: int)` | Move read cursor by `i` bytes (can be negative) |
| `align4()` | Align position to next 4-byte boundary |
| `align8()` | Align position to next 8-byte boundary |

Android Parcels store data with specific alignment requirements. Most types are 4-byte aligned, while 64-bit types require 8-byte alignment. The alignment methods ensure the cursor is positioned correctly before reading the next value.

**Example:** After reading a single byte (1 byte), `align4()` adds 3 bytes of padding to reach the next 4-byte boundary.

**Sources:** [binder_trace/binder_trace/parcel.py:66-89]()

---

## Primitive Type Readers

The parser provides readers for all primitive Android types. Each reader uses `struct.unpack_from()` with the appropriate format specifier:

| Method | Type Read | Format | Size | Alignment |
|--------|-----------|--------|------|-----------|
| `readByte()` | Signed byte | `<B` | 1 byte | 4-byte after |
| `readByteUnaligned()` | Byte (no align) | `<B` | 1 byte | None |
| `readInt32()` | Signed 32-bit int | `<i` | 4 bytes | 4-byte |
| `readUint32()` | Unsigned 32-bit int | `<I` | 4 bytes | 4-byte |
| `readInt64()` | Signed 64-bit int | `<q` | 8 bytes | 8-byte |
| `readUint64()` | Unsigned 64-bit int | `<Q` | 8 bytes | 8-byte |
| `readFloat()` | 32-bit float | `<f` | 4 bytes | 4-byte |
| `readDouble()` | 64-bit double | `<d` | 8 bytes | 8-byte |
| `readChar()` | UTF-16 character | UTF-16LE decode | 4 bytes | 4-byte |
| `readBool()` | Boolean | `<I` (as uint32) | 4 bytes | 4-byte |

**Note:** Booleans are stored as 4-byte unsigned integers where `0` is false and non-zero is true.

**Sources:** [binder_trace/binder_trace/parcel.py:91-195](), [binder_trace/binder_trace/parcel.py:352-357]()

---

## String and Text Types

### String Encodings

Android Parcels support multiple string encodings:

| Method | Encoding | Character Size | Null Terminated |
|--------|----------|----------------|-----------------|
| `readString16()` | UTF-16LE | 2 bytes | Yes |
| `readString8()` | UTF-8 | 1 byte | Yes |
| `readCString8()` | UTF-8 (C-style) | 1 byte | Yes |
| `readCharSequence()` | Via TextUtils Parcelable | Variable | N/A |

### String Format

Strings have a structured format:
1. **Length field** (int32): Number of characters (excluding null terminator)
2. **Character data**: `length * char_size` bytes
3. **Null terminator**: `char_size` bytes
4. **Padding**: Aligned to 4-byte boundary

The `_read_string()` internal method handles this format and creates two child fields:
- `Length` field containing the character count
- `Value` field containing the decoded string

**Sources:** [binder_trace/binder_trace/parcel.py:196-254]()

---

## Vector and Array Types

Vector types are arrays of homogeneous elements with a length prefix. All vector readers follow the same pattern:

```mermaid
graph TD
    A["Vector Reader"] --> B["Read length field (int32)"]
    B --> C["Loop for length iterations"]
    C --> D["Read element using element reader"]
    D --> C
    C --> E["Apply final alignment if needed"]
```

### Vector Readers

| Method | Element Type | Special Handling |
|--------|-------------|------------------|
| `readBoolVector()` | Boolean | None |
| `readByteVector()` | Byte (unaligned) | 4-byte align after all elements |
| `readInt32Vector()` | int32 | None |
| `readInt64Vector()` | int64 | None |
| `readFloatVector()` | float | None |
| `readDoubleVector()` | double | None |
| `readCharVector()` | char | None |
| `readString16Vector()` | UTF-16 string | None |
| `readString8Vector()` | UTF-8 string | None |

### Parcelable Vectors

Parcelable vectors have two variants:

1. **`readParcelableVector()`** - Each element has a null-check uint32 before it
2. **`readParcelableVectorWithoutNullChecks()`** - No null checks, directly reads elements

The null-check variant reads a uint32 for each element. If zero, the element is skipped; if non-zero, the parcelable is read.

**Sources:** [binder_trace/binder_trace/parcel.py:449-557]()

---

## Dynamic Type System: readValue

The `readValue()` method handles dynamically-typed values where the type is encoded in the data itself. This is used for generic collections like `Bundle`, `Map`, and `List`.

```mermaid
graph TD
    A["readValue()"] --> B["Read type code (int32)"]
    B --> C["Look up reader function"]
    C --> D{"Type supported?"}
    D -->|Yes| E["Call reader function"]
    D -->|No| F["Return empty field"]
    E --> G["Parse value"]
```

### Type Code Dispatch

The type code is an int32 constant from [binder_trace/binder_trace/constants.py:17-50](). The parser maintains a lookup table mapping these codes to reader functions:

| Constant | Value | Reader Function | Data Type |
|----------|-------|----------------|-----------|
| `VAL_NULL` | -1 | Returns empty | Null reference |
| `VAL_STRING` | 0 | `readString16` | UTF-16 string |
| `VAL_INTEGER` | 1 | `readInt32` | 32-bit integer |
| `VAL_LONG` | 6 | `readInt64` | 64-bit integer |
| `VAL_FLOAT` | 7 | `readFloat` | Float |
| `VAL_DOUBLE` | 8 | `readDouble` | Double |
| `VAL_BOOLEAN` | 9 | `readBool` | Boolean |
| `VAL_MAP` | 2 | `readArrayMap` | Key-value map |
| `VAL_BUNDLE` | 3 | `readBundle` | Bundle container |
| `VAL_LIST` | 11 | `readList` | Ordered list |
| `VAL_PARCELABLE` | 4 | `readDynamicParcelable` | Dynamic Parcelable |
| `VAL_IBINDER` | 15 | `readStrongBinder` | Binder reference |

**Note:** Some types like `VAL_PARCELABLEARRAY` (16) are not yet supported and return empty fields.

**Sources:** [binder_trace/binder_trace/parcel.py:572-625](), [binder_trace/binder_trace/constants.py:17-50]()

---

## Complex Container Types

### Bundle Structure

A Bundle is a typed key-value container commonly used in Android. Format:

1. **Length** (int32): Total byte length of bundle data
2. **Magic** (int32): `0x4C444E42` ("BNDL") or `0x4C444E44` ("BNDN")
3. **ArrayMap**: The actual key-value pairs

```mermaid
graph LR
    A["readBundle()"] --> B["Read length field"]
    B --> C{"Length > 0?"}
    C -->|No| D["Empty bundle"]
    C -->|Yes| E["Read magic number"]
    E --> F{"Valid magic?"}
    F -->|No| G["ParseError"]
    F -->|Yes| H["readArrayMap()"]
```

**Sources:** [binder_trace/binder_trace/parcel.py:663-683](), [binder_trace/binder_trace/constants.py:52-53]()

### ArrayMap / Map Structure

Both `readArrayMap()` and `readMap()` parse the same format:

1. **Size** (int32): Number of key-value pairs
2. For each pair:
   - **Key** (String16)
   - **Value** (via `readValue()` - dynamically typed)

**Sources:** [binder_trace/binder_trace/parcel.py:656-713]()

### List Structure

Lists are dynamically-typed ordered collections:

1. **Size** (int32): Number of elements
2. For each element:
   - **Value** (via `readValue()` - dynamically typed)

**Sources:** [binder_trace/binder_trace/parcel.py:643-654]()

### SparseArray Structure

A SparseArray is an int-keyed map optimized for sparse integer keys:

1. **Size** (int32): Number of entries
2. For each entry:
   - **Index** (int32): Integer key
   - **Value** (via `readValue()` - dynamically typed)

**Sources:** [binder_trace/binder_trace/parcel.py:715-727]()

---

## Parcelable Objects

Parcelables are Android's serializable objects. The parser handles both static and dynamic parcelables.

### Static Parcelables

When the type is known at parse time (from structure definitions):

```mermaid
graph TD
    A["readParcelable(name)"] --> B{"Has override?"}
    B -->|Yes| C["Call override handler"]
    B -->|No| D["Get struct from StructureStore"]
    D --> E["Call _read_parcelable()"]
    E --> F["Parse each component field"]
    F --> G["Use parsing.parse() recursively"]
```

The `_read_parcelable()` method:
1. Validates the structure type is "Parcelable"
2. Iterates through `struct["components"]`
3. Calls `parsing.parse()` for each component field

**Sources:** [binder_trace/binder_trace/parcel.py:406-447]()

### Dynamic Parcelables

Dynamic parcelables encode their type in the data:

1. **Type name** (String16): Fully-qualified class name
2. **Parcelable data**: Standard parcelable structure

The `readDynamicParcelable()` method reads the type name, then calls `readParcelable()` with that name.

**Sources:** [binder_trace/binder_trace/parcel.py:389-404]()

### StructureStore Integration

The parser depends on `StructureStore` to provide parcelable structure definitions. When parsing a parcelable:

1. Parser calls `struct_store.get_struct(parcelableName)`
2. StructureStore returns a structure definition dictionary
3. Parser iterates through the structure's components
4. Each component is parsed according to its type specification

This integration is critical for version-specific parsing - see [Structure Definition System](#6).

**Sources:** [binder_trace/binder_trace/parcel.py:27](), [binder_trace/binder_trace/parcel.py:446]()

---

## Android-Specific Types

### Interface Tokens

Interface tokens are headers on TRANSACT parcels that identify the target interface. They have version-dependent fields:

```mermaid
graph TD
    A["read_interface_token()"] --> B["Read Strict Mode Policy (uint32)"]
    B --> C{"Android >= 11?"}
    C -->|Yes| D["Read Work Source UID (uint32)"]
    C -->|No| E{"Android == 10?"}
    D --> F["Read Version Header (uint32)"]
    F --> G["Read Token Descriptor (String16)"]
    E -->|Yes| H["Read Work Source UID (uint32)"]
    E -->|No| G
    H --> G
    G --> I["align4()"]
```

**Fields by Android version:**

| Field | Android 9 | Android 10 | Android 11+ |
|-------|-----------|------------|-------------|
| Strict Mode Policy | ✓ | ✓ | ✓ |
| Work Source UID | ✗ | ✓ | ✓ |
| Version Header | ✗ | ✗ | ✓ |
| Token Descriptor | ✓ | ✓ | ✓ |

**Sources:** [binder_trace/binder_trace/parcel.py:256-268]()

### Strong Binders

Binder references are handles to remote objects. Format:

| Field | Type | Purpose |
|-------|------|---------|
| type | uint32 | Object type identifier |
| flags | uint32 | Binder flags |
| handle/ptr | uint64 | Handle (client) or pointer (server) |
| cookie | uint64 | Server-side cookie |
| status | uint32 | Status (Android 10+) |

The status field was added in Android 10.

**Sources:** [binder_trace/binder_trace/parcel.py:559-570]()

### Exceptions

Exceptions can be encoded in REPLY parcels. The format varies by exception type:

```mermaid
graph TD
    A["readException()"] --> B["Read exception code (int32)"]
    B --> C{"Code type?"}
    C -->|"EX_HAS_NOTED_APPOPS_REPLY_HEADER"| D["Read app ops header"]
    D --> E["Recursively read nested exception"]
    C -->|"EX_HAS_STRICTMODE_REPLY_HEADER"| F["Read header length"]
    F --> G["Read header bytes"]
    C -->|"Other non-zero"| H["Read message string"]
    H --> I["Read remote stack size"]
    I --> J{"Stack size > 0?"}
    J -->|Yes| K["Read remote stack string"]
    J -->|No| L{"Code == EX_SERVICE_SPECIFIC?"}
    K --> L
    L -->|Yes| M["Read exception code (uint32)"]
    L -->|No| N["Done"]
    M --> N
    C -->|"0 (no exception)"| N
```

**Exception codes** are defined in [binder_trace/binder_trace/constants.py:3-15]():

| Constant | Value | Meaning |
|----------|-------|---------|
| `EX_SECURITY` | -1 | Security exception |
| `EX_BAD_PARCELABLE` | -2 | Malformed parcelable |
| `EX_ILLEGAL_ARGUMENT` | -3 | Invalid argument |
| `EX_NULL_POINTER` | -4 | Null pointer |
| `EX_ILLEGAL_STATE` | -5 | Invalid state |
| `EX_NETWORK_MAIN_THREAD` | -6 | Network on main thread |
| `EX_UNSUPPORTED_OPERATION` | -7 | Unsupported operation |
| `EX_SERVICE_SPECIFIC` | -8 | Service-defined exception |
| `EX_PARCELABLE` | -9 | Parcelable exception |

**Sources:** [binder_trace/binder_trace/parcel.py:296-350](), [binder_trace/binder_trace/constants.py:3-15]()

### Blobs

Blobs are large binary data that may be stored in shared memory (ashmem). Format:

1. **Blob type** (int32): One of `BlobType` constants
2. **Data**:
   - If `BLOB_INPLACE`: Raw bytes inline
   - If `BLOB_ASHMEM_*`: File descriptor to ashmem region

Currently, only `BLOB_INPLACE` blobs are fully supported. ASHMEM blobs return only the file descriptor.

**Sources:** [binder_trace/binder_trace/parcel.py:359-385](), [binder_trace/binder_trace/constants.py:61-70]()

---

## Error Handling and Bounds Checking

### Bounds Validation

The parser includes bounds checking to prevent reading past the end of the buffer:

```python
def _bounds_check(self, length: int) -> None:
    if self.pos + length > len(self.data):
        raise ParseError(f"Runaway string started at {self.pos:#x}, length {length}")
```

This is particularly important for strings, which have length fields that could be corrupted or malicious.

### ParseError Exception

All parsing errors raise `ParseError` exceptions, which are caught by the higher-level parsing engine and attached to the Block object. This allows partial parsing results to be preserved even when errors occur.

**Sources:** [binder_trace/binder_trace/parcel.py:211-213](), [binder_trace/binder_trace/parseerror.py]()

---

## Method Naming Convention

The parser methods use camelCase naming (e.g., `readInt32`, `readString16`) to match Android's Parcel API. This is intentional for compatibility with structure files that reference these method names directly.

Structure definitions contain field specifications like:
```json
{"fieldName": "readInt32"}
```

The parsing engine uses `getattr(parcel, read_func)` to dynamically dispatch to the appropriate reader method.

**Sources:** [binder_trace/binder_trace/parcel.py:12-13](), [binder_trace/binder_trace/parsing.py:209-211]()

---

## Complete Method Reference

### Primitive Readers
`readByte()`, `readByteUnaligned()`, `readInt32()`, `readUint32()`, `readInt64()`, `readUint64()`, `readFloat()`, `readDouble()`, `readChar()`, `readBool()`

### String Readers  
`readString16()`, `readString8()`, `readCString8()`, `readCharSequence()`

### Vector Readers
`readBoolVector()`, `readByteVector()`, `readInt32Vector()`, `readInt64Vector()`, `readFloatVector()`, `readDoubleVector()`, `readCharVector()`, `readString16Vector()`, `readString8Vector()`

### Parcelable Readers
`readParcelable()`, `readDynamicParcelable()`, `readParcelableVector()`, `readParcelableVectorWithoutNullChecks()`

### Container Readers
`readValue()`, `readList()`, `readMap()`, `readArrayMap()`, `readBundle()`, `readArraySet()`, `readSparseArray()`

### Android-Specific Readers
`read_interface_token()`, `readException()`, `readStrongBinder()`, `readBlob()`, `readFileDescriptor()`, `readObject()`, `readSize()`, `readFloatSize()`

### Utility Methods
`parse_field()`, `add()`, `align4()`, `align8()`, `readBytes()`

**Sources:** [binder_trace/binder_trace/parcel.py:1-771]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parsedParcel.py](binder_trace/binder_trace/parsedParcel.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This document describes the in-memory data structures used to represent parsed Binder transactions. These classes provide a hierarchical tree representation of parcel data after deserialization.

For information about how these structures are populated during parsing, see [Parcel Deserialization](#5.5). For information about how they are consumed by the UI, see the TUI documentation.

## Overview

The binder-trace data structures form a tree-based representation of parsed Binder IPC data. At the root is a `Block` object representing a complete transaction or reply. Each `Block` contains a tree of `Field` objects representing the nested structure of the parcel's contents. Position tracking via `FieldData` maintains a mapping back to the original raw bytes.

**Sources:** [binder_trace/parsedParcel.py:1-145]()

## Core Classes

### FieldData

`FieldData` is a frozen dataclass that records the byte position of a field within the raw parcel data. It enables mapping from parsed structure back to the original bytes.

| Attribute | Type | Description |
|-----------|------|-------------|
| `start` | `int` | Starting byte offset in raw parcel |
| `end` | `int` | Ending byte offset in raw parcel |

The class is immutable (`frozen=True`) and hashable (`eq=True`), making it safe to use in sets and as dictionary keys.

**Sources:** [binder_trace/parsedParcel.py:41-50]()

### Field

`Field` is the primary data structure representing a single parsed element from a parcel. Fields form a tree structure where each field can contain child fields or primitive values.

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Field name (e.g., parameter name or index) |
| `content` | `Union[list[Field], str]` | Either a list of child Fields or a primitive value |
| `typename` | `Optional[str]` | Type descriptor (e.g., "int32", "string", "Parcelable") |
| `position` | `Optional[FieldData]` | Byte range in original parcel |
| `parent` | `Optional[Field]` | Reference to parent Field in tree |

#### Field Methods

```python
@classmethod
def empty(cls) -> Field
```
Creates an empty placeholder field used when parsing skips values.

```python
@classmethod
def error(cls, err) -> Field
```
Creates an error field to represent parsing failures.

```python
def walk_back_to(self, name: str) -> Field | str | None
```
Searches backward through the field tree for a field with the given name. This is used by conditional and repeated parsing logic to find backreferences. The search proceeds from the current field through siblings, then recursively to the parent.

**Sources:** [binder_trace/parsedParcel.py:53-115]()

### Direction

`Direction` is an enum indicating whether a parcel represents an incoming request or outgoing reply.

| Value | Integer | Meaning |
|-------|---------|---------|
| `Direction.IN` | 1 | TRANSACT - call from client to service |
| `Direction.OUT` | 2 | REPLY - response from service to client |

This distinction is critical because TRANSACT parcels include an interface token header, while REPLY parcels do not.

**Sources:** [binder_trace/parsedParcel.py:117-122]()

### Block

`Block` represents a complete parsed Binder transaction (TRANSACT or REPLY). It is the top-level container that holds all parsed data for a single IPC call.

| Attribute | Type | Description |
|-----------|------|-------------|
| `raw_data` | `bytes` | Original raw parcel bytes |
| `interface_name` | `str` | AIDL interface name (e.g., "android.os.IServiceManager") |
| `call_name` | `str` | Method name from AIDL definition |
| `code` | `int` | Binder transaction code |
| `oneway` | `bool` | True if the call is marked oneway (no reply expected) |
| `direction` | `Direction` | Whether this is IN (TRANSACT) or OUT (REPLY) |
| `root_field` | `Field` | Root of the parsed field tree |
| `unsupported_call` | `bool` | True if the structure definition is missing |
| `errors` | `Optional[Exception]` | Exception if parsing failed |

When parsing succeeds, `root_field` contains the complete tree of parsed data. When parsing fails, `errors` contains the exception and `unsupported_call` may be set if the failure was due to missing structure definitions.

**Sources:** [binder_trace/parsedParcel.py:124-145]()

## Class Relationships

```mermaid
classDiagram
    class Block {
        +bytes raw_data
        +str interface_name
        +str call_name
        +int code
        +bool oneway
        +Direction direction
        +Field root_field
        +bool unsupported_call
        +Exception errors
    }
    
    class Field {
        +str name
        +list~Field~ | str content
        +str typename
        +FieldData position
        +Field parent
        +empty() Field
        +error(err) Field
        +walk_back_to(name) Field
    }
    
    class FieldData {
        +int start
        +int end
    }
    
    class Direction {
        <<enumeration>>
        IN
        OUT
    }
    
    Block "1" --> "1" Field : root_field
    Block "1" --> "1" Direction : direction
    Field "1" --> "0..*" Field : content
    Field "1" --> "0..1" Field : parent
    Field "1" --> "0..1" FieldData : position
```

**Sources:** [binder_trace/parsedParcel.py:1-145]()

## Field Tree Structure

Fields form a hierarchical tree where each node can contain either primitive data or child fields. This mirrors the nested structure of Binder parcels.

```mermaid
graph TD
    RootField["root_field<br/>(Block.root_field)"]
    InterfaceToken["Field: interface-token"]
    StrictMode["Field: Strict Mode Policy<br/>content=0"]
    TokenDesc["Field: Token Descriptor"]
    TokenLen["Field: Length<br/>content=52"]
    TokenVal["Field: Value<br/>content='android.app.IActivityManager'"]
    Param1["Field: packageName"]
    Param1Len["Field: Length<br/>content=18"]
    Param1Val["Field: Value<br/>content='com.example.app'"]
    
    RootField --> InterfaceToken
    InterfaceToken --> StrictMode
    InterfaceToken --> TokenDesc
    TokenDesc --> TokenLen
    TokenDesc --> TokenVal
    RootField --> Param1
    Param1 --> Param1Len
    Param1 --> Param1Val
    
    style RootField fill:#f0f0f0
    style InterfaceToken fill:#e8e8e8
    style Param1 fill:#e8e8e8
```

Each `Field` with `content` of type `list[Field]` represents a composite structure. Leaf fields have `content` of type `str` (or other primitives represented as strings).

**Sources:** [binder_trace/parsedParcel.py:53-115](), [binder_trace/parcel.py:39-64]()

## Data Structure Construction

The data structures are constructed during parcel parsing. The parsing pipeline creates and populates these objects as follows:

```mermaid
sequenceDiagram
    participant P as parsing.on_message
    participant PP as ParcelParser
    participant B as Block
    participant F as Field
    participant FD as FieldData
    
    P->>PP: Create ParcelParser(data)
    P->>F: Create root_field
    P->>B: Create Block with root_field
    
    loop For each structure element
        P->>PP: parse_field(name, type, read_func)
        PP->>F: Create Field(name, [], type)
        PP->>F: Set parent reference
        activate PP
        PP->>PP: read_func(field)
        Note over PP: Reads bytes, updates pos
        deactivate PP
        PP->>FD: Create FieldData(start, end)
        PP->>F: Set field.position
        PP->>F: Add to parent.content
    end
    
    P->>B: Return complete Block
```

The key method `ParcelParser.parse_field()` orchestrates field creation:

1. Creates a `Field` with the specified name and type
2. Links it to its parent (adding to `parent.content`)
3. Calls the read function to parse the actual data
4. Records the byte position as `FieldData`
5. Returns the populated field

**Sources:** [binder_trace/parcel.py:39-64](), [binder_trace/parsing.py:26-66]()

## Usage in Parsing Pipeline

### Block Creation for TRANSACT

When parsing an incoming transaction (TRANSACT), the parsing engine creates a `Block` with `Direction.IN`:

[binder_trace/parsing.py:112-156]() shows the construction:

```python
token = parcel.parse_field("interface-token", "", parcel.read_interface_token)
descriptor = next(field.content[1].content for field in token.content 
                  if field.name == "Token Descriptor")
interface = struct_store.get_interface(descriptor)
call = get_call(interface, code)

root_field = Field("", [token])
block = Block(
    parcel.data,
    interface["full_name"],
    call["name"],
    code,
    call["oneWay"],
    direction=Direction.IN,
    root_field=root_field,
)
```

The interface token is parsed first and becomes the first child of `root_field`. Subsequent parameters are parsed and added as siblings.

**Sources:** [binder_trace/parsing.py:112-156]()

### Block Creation for REPLY

For outgoing replies (REPLY), the `Block` is created with `Direction.OUT` and no interface token:

[binder_trace/parsing.py:68-109]()

```python
interface = struct_store.get_interface(descriptor)
call = get_call(interface, code)
root_field = Field("", [])

block = Block(
    parcel.data,
    interface["full_name"],
    call["name"],
    code,
    oneway=False,
    direction=Direction.OUT,
    root_field=root_field,
)
```

The descriptor is provided by the JavaScript hook rather than being read from the parcel.

**Sources:** [binder_trace/parsing.py:68-109]()

## Field Content Types

The `Field.content` attribute can hold different types depending on the field's role:

| Content Type | Example | Used For |
|--------------|---------|----------|
| `list[Field]` | `[Field(...), Field(...)]` | Composite structures (parcelables, vectors, bundles) |
| `int` | `42` | Integer types (int32, int64, uint32, etc.) |
| `float` | `3.14` | Floating point types |
| `str` | `"android.app.IActivityManager"` | Strings, decoded from UTF-8 or UTF-16 |
| `bytes` | `b'\x00\x01...'` | Raw byte arrays |
| `bool` | `True` | Boolean values (encoded as uint32 in parcels) |

When `ParcelParser` methods like `readInt32()` or `readString16()` are called, they set the `content` attribute directly to the parsed value. For complex types, they create child `Field` objects.

**Sources:** [binder_trace/parcel.py:96-757]()

## Error Handling in Data Structures

The `Block` class includes error handling fields to capture parsing failures:

```python
block.unsupported_call = True  # Structure definition missing
block.errors = FileNotFoundError(...)  # Capture exception
```

This allows the system to:
1. Continue processing subsequent parcels even if one fails
2. Display partial results when possible
3. Provide diagnostic information about why parsing failed

When a `ParseError` or other exception occurs during field parsing, the exception is caught in [binder_trace/parsing.py:90-98]() or [binder_trace/parsing.py:142-149]() and stored in the `Block.errors` attribute.

**Sources:** [binder_trace/parsedParcel.py:124-145](), [binder_trace/parsing.py:90-149]()

## Position Tracking and Raw Data Correlation

Each `Field` maintains a reference to its byte position in the original parcel through `FieldData`. This enables:

1. **Debugging**: Correlate parsed values with raw hex bytes
2. **Validation**: Verify parsing consumed the expected number of bytes
3. **UI features**: Highlight raw bytes corresponding to selected fields

The position is captured by `ParcelParser.parse_field()` which records the parser position before and after calling the read function:

```python
start = self.pos
read_func(field)
end = self.pos
field.position = FieldData(start, end)
```

**Sources:** [binder_trace/parcel.py:39-64]()

## Backreference Resolution

The `Field.walk_back_to()` method enables structure definitions to reference previously parsed fields. This is used for:

- **Conditional parsing**: Parse fields only if a previous boolean is true
- **Repeated values**: Loop count determined by a previous length field

[binder_trace/parsedParcel.py:73-84]() implements the backreference search:

```python
def walk_back_to(self, name: str) -> Field | str | None:
    found_field = next(
        (field for field in reversed(self.content) if field.name == name), 
        None
    )
    if not found_field and self.parent:
        found_field = self.parent.walk_back_to(name)
    return found_field
```

The search proceeds backward through siblings, then recursively up the tree.

**Sources:** [binder_trace/parsedParcel.py:73-84](), [binder_trace/parsing.py:214-246]()

## Memory Representation Example

Here is an example showing how a simple TRANSACT parcel maps to the data structures:

```
Raw Parcel (bytes):
[00 00 00 00] - Strict Mode Policy (0)
[34 00 00 00] - Token Length (52)
[61 00 6e 00 64 00 72 00 6f 00 69 00 64 00 2e 00 ...] - Token Value
[12 00 00 00] - Parameter Length (18)
[63 00 6f 00 6d 00 2e 00 ...] - Parameter Value
```

Corresponding `Block` and `Field` tree:

```
Block(
  interface_name="android.app.IActivityManager",
  call_name="startActivity",
  code=3,
  direction=Direction.IN,
  root_field=Field(
    name="",
    content=[
      Field(name="interface-token", content=[
        Field(name="Strict Mode Policy", content=0, position=FieldData(0, 4)),
        Field(name="Token Descriptor", content=[
          Field(name="Length", content=52, position=FieldData(4, 8)),
          Field(name="Value", content="android.app.IActivityManager", 
                position=FieldData(8, 112))
        ])
      ]),
      Field(name="packageName", content=[
        Field(name="Length", content=18, position=FieldData(112, 116)),
        Field(name="Value", content="com.example.app", 
              position=FieldData(116, 152))
      ])
    ]
  )
)
```

Each field's `position` maps directly back to the raw byte offsets.

**Sources:** [binder_trace/parsedParcel.py:1-145](), [binder_trace/parcel.py:39-64]()

---

# Page: Structure Definition System

# Structure Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STRUCTURES.md](STRUCTURES.md)
- [binder_trace/binder_trace/overrides.py](binder_trace/binder_trace/overrides.py)
- [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct](binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct)

</details>



The Structure Definition System is the foundational mechanism that enables binder-trace to correctly interpret Android Binder IPC transactions across different Android versions. This system maintains version-specific definitions of AIDL interfaces and Parcelable structures, and provides the runtime logic to select and load the correct definitions based on the target device's Android version.

This page covers the architectural design of the structure system and how it integrates with the parsing pipeline. For details on the `.struct` file format and their contents, see [Structure Files](#6.1). For information about complex types that require custom parsing logic beyond structure definitions, see [Override System](#6.2).

## The Android Versioning Challenge

Android Binder interfaces lack backward and forward compatibility guarantees. Interface definitions are only required to be internally consistent within a single Android build, which creates fundamental challenges for a cross-version tracing tool.

### Method Numbering Instability

AIDL interface methods are assigned integer codes based on their declaration order. When Android source code changes, these assignments can shift:

```mermaid
graph LR
    subgraph V1["Android Version N"]
        M1V1["getPid() → 0"]
        M2V1["getName() → 1"]
    end
    
    subgraph V2["Android Version N+1"]
        M0V2["getId() → 0"]
        M1V2["getPid() → 1"]
        M2V2["getName() → 2"]
    end
    
    V1 -.->|"method added"| V2
    
    style M1V1 fill:#f9f9f9
    style M1V2 fill:#f9f9f9
```

In this example, when `getId()` is added to an interface, the method codes for `getPid()` and `getName()` shift. A structure definition created for Version N will incorrectly map method codes when used against Version N+1.

**Sources:** [STRUCTURES.md:3-24]()

### Structural Drift

Similar incompatibilities arise from:

- **Method removal**: Decrements subsequent method codes
- **Argument modification**: Changes parameter parsing sequences
- **Parcelable field changes**: Alters deserialization logic for complex types

This means structure definitions must precisely match the target Android build. The system cannot simply "update to the latest version" - it must maintain version-specific definition sets.

**Sources:** [STRUCTURES.md:24-27]()

## Architecture Overview

```mermaid
graph TB
    subgraph Sources["AOSP Source Code"]
        AIDL["AIDL Interface<br/>Definitions"]
        Parcelables["Parcelable<br/>Implementations"]
    end
    
    subgraph Generator["Structure Generator"]
        Extract["java-aidl-generator"]
    end
    
    subgraph Repository["binder_trace/structs/"]
        V9["android-9.0.0_r*/"]
        V10["android-10.0.0_r*/"]
        V11["android-11.0.0_r*/"]
        V12["android-12.0.0_r*/"]
        V13["android-13.0.0_r*/"]
        V14["android-14.0.0_r*/"]
    end
    
    subgraph Runtime["Runtime Components"]
        CLI["CLI -a flag"]
        StructStore["StructureStore"]
        Parser["ParcelParser"]
    end
    
    AIDL --> Extract
    Extract --> V9
    Extract --> V10
    Extract --> V11
    Extract --> V12
    Extract --> V13
    Extract --> V14
    
    CLI -->|"selects version"| StructStore
    V9 -.->|"loads"| StructStore
    V10 -.->|"loads"| StructStore
    V11 -.->|"loads"| StructStore
    V12 -.->|"loads"| StructStore
    V13 -.->|"loads"| StructStore
    V14 -.->|"loads"| StructStore
    
    StructStore -->|"provides definitions"| Parser
    
    Parcelables -.->|"complex types"| Overrides["overrides.py"]
    Overrides -->|"supplements"| Parser
```

The structure definition system spans from build-time generation to runtime parsing:

1. **Generation**: Structure files are generated from AOSP source code for specific Android releases
2. **Storage**: Version-specific directories contain `.struct` JSON files defining interfaces
3. **Selection**: User specifies Android version via CLI `-a` flag
4. **Loading**: `StructureStore` loads the appropriate structure set
5. **Usage**: `ParcelParser` queries structures during deserialization

**Sources:** Diagram 5 from high-level architecture

## Structure File Organization

Structure files are organized in a hierarchical directory structure mirroring Android's package namespace:

```mermaid
graph TD
    Root["structs/"]
    
    Root --> V10["android-10.0.0_r47/"]
    Root --> V11["android-11.0.0_r25/"]
    Root --> VN["android-X.X.X_rYY/"]
    
    V10 --> A10["android/"]
    V10 --> C10["com/"]
    
    A10 --> AF10["app/"]
    A10 --> AC10["content/"]
    A10 --> AO10["os/"]
    
    AF10 --> IF1["IActivityManager.struct"]
    AF10 --> IF2["IApplicationThread.struct"]
    
    AC10 --> IF3["IContentProvider.struct"]
    
    AO10 --> IF4["IServiceManager.struct"]
    
    C10 --> CG["google/"]
    CG --> CA["android/"]
    CA --> CM["media/"]
    CM --> IF5["IMediaPlayer.struct"]
```

Each Android version directory follows this pattern:
- **Root level**: `structs/android-{VERSION}_r{RELEASE}/`
- **Package structure**: Mirrors Java package hierarchy (`android.app.IActivityManager` → `android/app/IActivityManager.struct`)
- **File naming**: Interface or class name with `.struct` extension

**Sources:** [binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99]()

## Structure File Format

Structure files are JSON documents with a standardized schema:

```mermaid
graph TD
    Root["IGraphicBufferSource.struct"]
    
    Root --> Meta["Metadata"]
    Root --> Type["type: 'Interface'"]
    Root --> Calls["calls[]"]
    
    Meta --> Prod["produced_on"]
    Meta --> Src["source_location"]
    Meta --> Full["full_name"]
    Meta --> Producer["producer"]
    
    Calls --> C1["Call 1"]
    Calls --> C2["Call 2"]
    Calls --> CN["Call N"]
    
    C1 --> Code1["code: 1"]
    C1 --> Name1["name: 'configure'"]
    C1 --> In1["in: []"]
    C1 --> Out1["out: []"]
    C1 --> OneWay1["oneWay: false"]
    
    In1 --> InParam1["omxNode: 'readStrongBinder'"]
    In1 --> InParam2["dataSpace: 'readInt32'"]
    
    Out1 --> OutParam1["__exception: 'readException'"]
```

### Field Definitions

| Field | Type | Purpose |
|-------|------|---------|
| `produced_on` | ISO 8601 timestamp | Generation time for debugging |
| `source_location` | string | AOSP source path (often empty) |
| `full_name` | string | Fully qualified interface name |
| `producer` | string | Generator identifier (`java-aidl-generator`) |
| `type` | string | Always `"Interface"` for AIDL definitions |
| `name` | string | Short interface name |
| `calls` | array | Method definitions |

### Call Specification

Each call object defines a single interface method:

```json
{
    "code": 1,
    "in": [
        {"omxNode": "readStrongBinder"},
        {"dataSpace": "readInt32"}
    ],
    "name": "configure",
    "oneWay": false,
    "out": [
        {"__exception": "readException"}
    ]
}
```

| Field | Description |
|-------|-------------|
| `code` | Integer method identifier used in Binder transactions |
| `name` | Human-readable method name |
| `oneWay` | Boolean indicating asynchronous call (no reply expected) |
| `in` | Array of input parameter specifications |
| `out` | Array of output parameter specifications |

### Parameter Specifications

Parameters are represented as single-key objects where:
- **Key**: Parameter name (or `__exception` for error handling, `__return` for return values)
- **Value**: ParcelParser method name to deserialize this type

Common deserializer methods include:
- `readInt32`, `readInt64`, `readFloat`, `readDouble`, `readBool`
- `readString8`, `readString16`
- `readStrongBinder`, `readFileDescriptor`
- `readParcelable`, `readException`
- `readByteVector`, `readInt32Vector`

**Sources:** [binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99]()

## Runtime Structure Selection

```mermaid
sequenceDiagram
    participant User
    participant CLI as "__main__.py"
    participant Injector as "FridaInjector"
    participant Store as "StructureStore"
    participant FS as "File System"
    participant Parser as "ParcelParser"
    
    User->>CLI: "binder-trace -a 11 ..."
    CLI->>Injector: "android_version=11"
    Injector->>Store: "load_structures(11)"
    Store->>FS: "list(structs/android-11.0.0_r*/)"
    FS-->>Store: "android-11.0.0_r25/"
    Store->>FS: "read all .struct files"
    FS-->>Store: "JSON structure data"
    Store->>Store: "build lookup tables"
    Store-->>Injector: "structures loaded"
    
    Note over Parser: "During parsing..."
    Parser->>Store: "get_interface('android.app.IActivityManager')"
    Store-->>Parser: "interface definition"
    Parser->>Store: "get_method(interface, code=5)"
    Store-->>Parser: "method specification"
```

The structure selection process occurs during initialization:

1. **User specification**: User provides Android version via `-a` flag (e.g., `-a 11` for Android 11)
2. **Directory matching**: System locates `structs/android-11.0.0_r*/` directory
3. **Batch loading**: All `.struct` files in the version directory are loaded into memory
4. **Index building**: `StructureStore` builds lookup tables by interface name and method code
5. **Query interface**: `ParcelParser` queries structures during transaction parsing

### Version Matching Logic

The system supports partial version matching:
- `-a 11` matches any Android 11 release (`android-11.0.0_r*`)
- Multiple release directories may exist for the same major version
- The system selects the first matching directory (alphabetically)

**Sources:** [binder_trace/overrides.py:19-22]() (ANDROID_VERSION constant indicates version-specific loading)

## Integration with Parsing

The structure system integrates tightly with the Parcel deserialization pipeline:

```mermaid
graph LR
    subgraph Input["Raw Transaction"]
        InterfaceName["Interface Token"]
        MethodCode["Method Code"]
        ParcelData["Parcel Bytes"]
    end
    
    subgraph Lookup["Structure Resolution"]
        Query1["StructureStore.get_interface()"]
        Query2["interface.get_method(code)"]
        MethodDef["Method Definition"]
    end
    
    subgraph Parsing["Deserialization"]
        InParams["Parse 'in' params"]
        OutParams["Parse 'out' params"]
        ReadOps["readInt32(), readString16()..."]
    end
    
    subgraph Output["Structured Data"]
        Fields["Field objects"]
        Blocks["Block objects"]
    end
    
    InterfaceName --> Query1
    MethodCode --> Query2
    Query1 --> MethodDef
    Query2 --> MethodDef
    
    MethodDef --> InParams
    MethodDef --> OutParams
    ParcelData --> ReadOps
    
    InParams --> ReadOps
    OutParams --> ReadOps
    
    ReadOps --> Fields
    Fields --> Blocks
```

### Parsing Workflow

1. **Interface resolution**: Parser extracts interface token from Parcel header, queries `StructureStore` for interface definition
2. **Method lookup**: Parser uses method code to retrieve specific call specification from interface
3. **Parameter iteration**: For each parameter in `in` array (TRANSACT) or `out` array (REPLY):
   - Extract parameter name and deserializer method name
   - Invoke corresponding `ParcelParser.read*()` method
   - Wrap result in `Field` object
4. **Tree construction**: Fields are organized into a hierarchical `Block` structure

**Sources:** See [Parcel Deserialization](#5.5) for detailed parsing logic

## Relationship with Override System

The structure system handles standard AIDL interface definitions, but certain complex Parcelable types require custom parsing logic not expressible in `.struct` files. The override system complements structures:

```mermaid
graph TB
    subgraph StructSystem["Structure System"]
        StructFiles[".struct Files"]
        StdTypes["Standard Types:<br/>int32, string, bool, etc."]
    end
    
    subgraph OverrideSystem["Override System"]
        OverridePy["overrides.py"]
        ComplexTypes["Complex Types:<br/>Uri, IntentFilter,<br/>CharSequence, etc."]
    end
    
    subgraph Parser["ParcelParser"]
        CheckType["Determine type"]
        UsageDecision{{"Has override?"}}
        UseStruct["Use structure definition"]
        UseOverride["Use override handler"]
    end
    
    StructFiles --> StdTypes
    OverridePy --> ComplexTypes
    
    CheckType --> UsageDecision
    UsageDecision -->|"No"| UseStruct
    UsageDecision -->|"Yes"| UseOverride
    
    StdTypes -.-> UseStruct
    ComplexTypes -.-> UseOverride
```

### Division of Responsibility

| System | Handles | Example Types |
|--------|---------|---------------|
| **Structure System** | AIDL-defined interfaces and simple Parcelables | `IActivityManager`, `IContentProvider`, primitive types, standard collections |
| **Override System** | Complex runtime-constructed Parcelables | `android.net.Uri`, `android.content.IntentFilter`, `CharSequence` (with spans), `android.graphics.Bitmap` |

### Override Priority

When parsing a Parcelable:
1. `ParcelParser` calls `parcelableHasOverride(type)` to check for custom handler
2. If override exists, `parcelableOverride()` invokes type-specific parsing function
3. Otherwise, parser attempts to load structure from `.struct` files
4. If no structure found, parsing fails with `ParseError`

**Sources:** [binder_trace/overrides.py:25-101]()

## Limitations and Trade-offs

### Version Precision Requirement

The structure system's accuracy depends on exact version matching:

```mermaid
graph LR
    Device["Device:<br/>android-11.0.0_r25"]
    
    Exact["Structures:<br/>android-11.0.0_r25"]
    Close["Structures:<br/>android-11.0.0_r40"]
    Wrong["Structures:<br/>android-12.0.0_r1"]
    
    Device -->|"Perfect match"| Exact
    Device -->|"May have drift"| Close
    Device -->|"Likely incompatible"| Wrong
    
    Exact --> Result1["High accuracy"]
    Close --> Result2["Partial accuracy"]
    Wrong --> Result3["Parsing failures"]
    
    style Result1 fill:#f9f9f9
    style Result2 fill:#f9f9f9
    style Result3 fill:#f9f9f9
```

- **Perfect match**: Structures generated from same AOSP tag as device firmware
- **Minor version difference**: May work if no relevant interfaces changed between releases
- **Major version mismatch**: Likely to produce incorrect results or parse errors

### Coverage Constraints

Per [STRUCTURES.md:35](), achieving "100% accuracy across all devices" is acknowledged as impossible because:
- Android devices ship with vendor-modified frameworks
- Custom OEM interfaces are not in AOSP
- Minor firmware updates may alter interface definitions
- Not all AOSP release tags have generated structures

### Requesting New Structures

Users requiring structures for specific Android versions can request generation by providing an AOSP tag from the [official build list](https://source.android.com/docs/setup/about/build-numbers#source-code-tags-and-builds).

**Sources:** [STRUCTURES.md:28-35]()

## Version Metadata

Each override file contains a version marker indicating its target Android release:

```python
ANDROID_VERSION = "android-11.0.0_r25"
```

This serves as documentation but is not currently enforced at runtime. Future enhancements may validate consistency between loaded structures and override implementations.

**Sources:** [binder_trace/overrides.py:22]()

---

# Page: Structure Files

# Structure Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STRUCTURES.md](STRUCTURES.md)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)
- [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct](binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct)

</details>



This document explains the format and organization of `.struct` files, which define Android AIDL interfaces and Parcelable structures in a machine-readable JSON format. These files enable `binder-trace` to interpret raw Binder parcel data by providing metadata about interface method signatures, argument types, and return values.

For information about custom parsing logic for complex types, see [Override System](#6.2). For guidance on adding new structure definitions, see [Adding Structure Support](#6.4).

---

## Purpose and Importance

Structure files solve a critical challenge in Binder IPC tracing: Android Binder interfaces lack backward and forward compatibility guarantees. When AOSP is compiled, each method in an AIDL interface is assigned a numeric code based on its position in the source file. If methods are added, removed, or reordered between Android versions, the method codes change, making structure definitions version-specific.

The structure files map these numeric method codes back to human-readable method names and provide the parsing instructions needed to deserialize arguments and return values from raw parcel bytes.

**Sources:** [STRUCTURES.md:1-35]()

---

## File Organization

Structure files are organized hierarchically by Android version. Each Android release has its own directory containing structure definitions extracted from that specific AOSP build tag.

```mermaid
graph TD
    Root["binder_trace/structs/"]
    V9["android-9.0.0_r*/"]
    V10["android-10.0.0_r47/"]
    V11["android-11.0.0_r*/"]
    V12["android-12.0.0_r*/"]
    V13["android-13.0.0_r*/"]
    V14["android-14.0.0_r*/"]
    
    AndroidPkg10["android/"]
    ComAndroidPkg10["com/android/"]
    
    IGraphicBufferSource["IGraphicBufferSource.struct"]
    IActivityManager["IActivityManager.struct"]
    OtherStructs["... (other interfaces)"]
    
    Root --> V9
    Root --> V10
    Root --> V11
    Root --> V12
    Root --> V13
    Root --> V14
    
    V10 --> AndroidPkg10
    V10 --> ComAndroidPkg10
    
    AndroidPkg10 --> IGraphicBufferSource
    AndroidPkg10 --> IActivityManager
    AndroidPkg10 --> OtherStructs
    
    style Root fill:#f9f9f9
    style V10 fill:#e8f4f8
```

**Directory Structure:**

| Level | Description | Example |
|-------|-------------|---------|
| Root | Base structure directory | `binder_trace/structs/` |
| Version | Android version-specific directory | `android-10.0.0_r47/` |
| Package | Java package hierarchy | `android/`, `com/android/internal/` |
| Interface | Individual structure file | `IGraphicBufferSource.struct` |

The version directory name corresponds to an AOSP source code tag (e.g., `android-10.0.0_r47`). This exact versioning is critical because interface definitions can vary between minor releases.

**Sources:** [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-4](), [STRUCTURES.md:30-31]()

---

## Structure File Format

Each `.struct` file is a JSON document that defines a single AIDL interface. The file contains metadata about the interface and an array of method call definitions.

### Top-Level Schema

```mermaid
graph LR
    StructFile[".struct File"]
    Metadata["Metadata Fields"]
    CallsArray["calls Array"]
    
    Producer["producer"]
    ProducedOn["produced_on"]
    SourceLocation["source_location"]
    FullName["full_name"]
    Name["name"]
    Type["type"]
    
    Call1["Call Definition 1"]
    Call2["Call Definition 2"]
    CallN["Call Definition N"]
    
    StructFile --> Metadata
    StructFile --> CallsArray
    
    Metadata --> Producer
    Metadata --> ProducedOn
    Metadata --> SourceLocation
    Metadata --> FullName
    Metadata --> Name
    Metadata --> Type
    
    CallsArray --> Call1
    CallsArray --> Call2
    CallsArray --> CallN
    
    style StructFile fill:#f9f9f9
    style Metadata fill:#e8f4f8
    style CallsArray fill:#ffe8e8
```

**Top-Level Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `produced_on` | string (ISO 8601) | Timestamp when the structure was generated |
| `source_location` | string | AOSP source file location (often empty) |
| `full_name` | string | Fully qualified interface name (e.g., `android.IGraphicBufferSource`) |
| `name` | string | Simple interface name |
| `producer` | string | Tool that generated the structure (typically `java-aidl-generator`) |
| `type` | string | Always `"Interface"` for AIDL interfaces |
| `calls` | array | Array of method call definitions |

**Sources:** [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-7,96-98]()

### Call Definition Schema

Each element in the `calls` array defines a single method in the interface:

```mermaid
graph TD
    Call["Call Definition"]
    
    Code["code: int"]
    Name["name: string"]
    OneWay["oneWay: boolean"]
    In["in: array"]
    Out["out: array"]
    
    InArg1["Argument 1"]
    InArg2["Argument 2"]
    
    OutArg1["Return/Out Arg 1"]
    OutArg2["Return/Out Arg 2"]
    
    ArgName["field_name"]
    ArgReader["reader_function"]
    
    Call --> Code
    Call --> Name
    Call --> OneWay
    Call --> In
    Call --> Out
    
    In --> InArg1
    In --> InArg2
    
    Out --> OutArg1
    Out --> OutArg2
    
    InArg1 --> ArgName
    InArg1 --> ArgReader
    
    style Call fill:#f9f9f9
    style In fill:#e8f4f8
    style Out fill:#ffe8e8
```

**Call Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `code` | integer | Numeric method code assigned by AIDL compiler |
| `name` | string | Method name from the AIDL definition |
| `oneWay` | boolean | Whether the method is a one-way call (no reply expected) |
| `in` | array | Input argument definitions (parsed from TRANSACT parcel) |
| `out` | array | Output argument definitions (parsed from REPLY parcel) |

**Argument Definition Format:**

Each argument is a single-key JSON object where:
- The **key** is the argument/field name
- The **value** is the reader function name from `ParcelParser`

Example: `{"omxNode": "readStrongBinder"}` means "read a field named `omxNode` using `ParcelParser.readStrongBinder()`"

**Sources:** [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:6-14]()

### Reader Function Types

The reader function names correspond to methods in the `ParcelParser` class. Common reader functions include:

| Reader Function | Data Type | Description |
|-----------------|-----------|-------------|
| `readInt32` | int32 | 32-bit signed integer |
| `readInt64` | int64 | 64-bit signed integer |
| `readFloat` | float | 32-bit floating point |
| `readDouble` | double | 64-bit floating point |
| `readBool` | boolean | Boolean value |
| `readString16` | string | UTF-16 string |
| `readStrongBinder` | IBinder | Binder reference |
| `readParcelable` | Parcelable | Custom Parcelable type |
| `readException` | Exception | Exception status |

The `__exception` field (typically `{"__exception": "readException"}`) is a special marker that indicates an exception status should be read. If an exception is present, parsing of subsequent fields stops.

**Sources:** [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:9-10,14,24,70-71](), [binder_trace/binder_trace/parsing.py:332-334]()

---

## Complete Example

Here is a complete structure file for `android.IGraphicBufferSource` from Android 10:

```json
{
    "produced_on": "2023-08-22T14:52:34.208988289Z",
    "source_location": "",
    "full_name": "android.IGraphicBufferSource",
    "calls": [
        {
            "code": 1,
            "in": [
                {"omxNode": "readStrongBinder"},
                {"dataSpace": "readInt32"}
            ],
            "name": "configure",
            "oneWay": false,
            "out": [{"__exception": "readException"}]
        },
        {
            "code": 8,
            "in": [],
            "name": "getStopTimeOffsetUs",
            "oneWay": false,
            "out": [
                {"__exception": "readException"},
                {"__return": "readInt64"}
            ]
        }
    ],
    "name": "IGraphicBufferSource",
    "producer": "java-aidl-generator",
    "type": "Interface"
}
```

This defines an interface with methods like:
- `configure(IBinder omxNode, int32 dataSpace)` → exception status
- `getStopTimeOffsetUs()` → (exception status, int64 return value)

The `__return` field indicates the method's return value. The `__exception` field is always checked first in outputs.

**Sources:** [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99]()

---

## Runtime Loading

Structure files are loaded at runtime by the `StructureStore` class, which provides an interface for looking up interface definitions by descriptor name.

```mermaid
flowchart LR
    CLI["__main__.py<br/>CLI startup"]
    AndroidVersion["Android version<br/>flag (-a)"]
    StructStore["StructureStore<br/>initialization"]
    
    LoadStructs["Load .struct files<br/>from version directory"]
    IndexByDescriptor["Index by<br/>full_name"]
    
    ParseMsg["on_message()<br/>parse transaction"]
    GetInterface["struct_store.get_interface()<br/>lookup by descriptor"]
    GetCall["get_call()<br/>lookup by code"]
    ParseArgs["parse()<br/>deserialize arguments"]
    
    CLI --> AndroidVersion
    AndroidVersion --> StructStore
    StructStore --> LoadStructs
    LoadStructs --> IndexByDescriptor
    
    ParseMsg --> GetInterface
    GetInterface --> GetCall
    GetCall --> ParseArgs
    
    IndexByDescriptor -.->|"provides"| GetInterface
    
    style StructStore fill:#f9f9f9
    style GetInterface fill:#e8f4f8
```

**Loading Flow:**

1. User specifies Android version with `-a` flag (e.g., `-a 10`)
2. `StructureStore` is initialized with the corresponding version directory
3. All `.struct` files in that directory are loaded and parsed
4. Interface definitions are indexed by `full_name` for fast lookup
5. During parcel parsing, `get_interface(descriptor)` retrieves the definition
6. `get_call(interface, code)` finds the specific method by its code
7. The `parse()` function uses the `in`/`out` definitions to deserialize data

**Sources:** [binder_trace/binder_trace/parsing.py:26-65,77,127,309-314]()

---

## Usage in Parsing Pipeline

The structure file data flows through the parsing pipeline as follows:

```mermaid
sequenceDiagram
    participant JS as interceptbinder.js
    participant Frida as FridaInjector
    participant OnMsg as on_message()
    participant Store as StructureStore
    participant Parser as ParcelParser
    
    JS->>Frida: Raw parcel + metadata
    Frida->>OnMsg: message with code + descriptor
    OnMsg->>Store: get_interface(descriptor)
    Store-->>OnMsg: interface definition
    OnMsg->>OnMsg: get_call(interface, code)
    OnMsg->>Parser: parse arguments using call["in"]
    
    loop For each argument
        Parser->>Parser: Read using specified reader function
    end
    
    OnMsg-->>Frida: Structured Block object
```

**Key Integration Points:**

- **Line 127**: `interface = struct_store.get_interface(descriptor)` retrieves the interface definition
- **Line 129**: `call = get_call(interface, code)` gets the specific method definition
- **Line 142**: `read_interface_input(call, parcel, root_field)` processes `in` arguments
- **Line 328**: `for invar in call["in"]:` iterates through input argument definitions
- **Line 329**: `parse(invar, parcel, parent)` deserializes each argument using its reader function

The `parse()` function at [binder_trace/binder_trace/parsing.py:276-306]() extracts the reader function name from the argument definition and calls the corresponding `ParcelParser` method.

**Sources:** [binder_trace/binder_trace/parsing.py:26-27,50,77,127-142,276-348]()

---

## Special Field Types

Structure files support several special field types beyond simple values:

### Parcelable Types

```json
{
    "__parcelType": "android.content.AttributionSource",
    "attributionSource": "readParcelable"
}
```

The `__parcelType` field indicates this is a custom Parcelable that may have override logic. The parser checks [Override System](#6.2) for custom handlers before attempting generic deserialization.

### Conditional Fields

```json
{
    "__conditional": [
        {"data": "readByteVector"}
    ],
    "__backreference": "hasData"
}
```

Fields are only parsed if the referenced field (`hasData`) is truthy. This handles optional fields.

### Repeated Values

```json
{
    "__repeated": [
        {"packageName": "readString16"},
        {"uid": "readInt32"}
    ],
    "__backreference": "count"
}
```

The definitions in `__repeated` are parsed `count` times in a loop, handling arrays and lists.

### Generic Lists

```json
{
    "__type": "String",
    "packageNames": "readList"
}
```

The `__type` field specifies the generic type parameter for lists.

**Sources:** [binder_trace/binder_trace/parsing.py:159-307]()

---

## Version Specificity

Structure files are fundamentally version-specific. The same interface name (e.g., `android.IActivityManager`) can have completely different method codes and argument types between Android versions.

**Example Scenario from STRUCTURES.md:**

```
// Android Version A
interface IRemoteService {
    int getPid();      // code = 1
    String getName();  // code = 2
}

// Android Version B (method added)
interface IRemoteService {
    int getId();       // code = 1 (NEW)
    int getPid();      // code = 2 (changed!)
    String getName();  // code = 3 (changed!)
}
```

Using Version A structures to parse Version B traffic would result in:
- `getId()` calls being interpreted as `getPid()`
- `getPid()` calls being interpreted as `getName()`
- `getName()` calls failing to parse (unknown code 3)

This is why users must specify the exact Android version with the `-a` flag, and why achieving 100% accuracy across all devices is not possible - custom OEM builds may have modified interface definitions.

**Sources:** [STRUCTURES.md:3-35]()

---

## Summary

Structure files are the knowledge base that enables `binder-trace` to interpret Android Binder IPC transactions. Key characteristics:

- **JSON format** defining interface methods and their arguments
- **Version-specific** with separate directories for each Android release
- **Indexed by descriptor** for runtime lookup during parsing
- **Extensible** with support for conditionals, repetition, and custom types
- **Critical for accuracy** - version mismatches cause incorrect parsing

The structure system is complemented by the [Override System](#6.2) for complex types that require custom parsing logic beyond what structure files can express.

**Sources:** [STRUCTURES.md:1-35](), [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99](), [binder_trace/binder_trace/parsing.py:1-349]()

---

# Page: Override System

# Override System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/overrides.py](binder_trace/binder_trace/overrides.py)
- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

The Override System provides custom parsing logic for complex Parcelable types that cannot be parsed using generic structure definitions alone. This document explains when overrides are needed, how they are registered and dispatched, and how to implement custom override functions.

For information about structure files and Android version compatibility, see [Structure Files](#6.1). For concrete examples of interface-specific overrides, see [Interface Override Examples](#6.3).

**Sources:** [binder_trace/overrides.py:1-27]()

---

## Architecture Overview

### Override Dispatch Flow

```mermaid
flowchart TD
    ParseCall["parse()<br/>parsing.py"]
    ParseParcelType["parse_parcel_type()"]
    ParcelParser_readParcelable["ParcelParser.readParcelable()"]
    HasOverride{"parcelableHasOverride()"}
    ParcelableOverride["parcelableOverride()"]
    HandlerLookup{"Handler Lookup<br/>override_handlers dict"}
    SpecificParser["Specific Parser<br/>e.g., parseUri()"]
    GenericParser["Generic Parser<br/>_read_parcelable()"]
    StructStore["StructureStore.get_struct()"]
    
    ParseCall --> ParseParcelType
    ParseParcelType --> HasOverride
    HasOverride -->|"Yes"| ParcelableOverride
    HasOverride -->|"No"| ParcelParser_readParcelable
    ParcelParser_readParcelable --> HasOverride
    ParcelableOverride --> HandlerLookup
    HandlerLookup --> SpecificParser
    SpecificParser --> ParseField["parcel.parse_field()"]
    ParcelParser_readParcelable --> StructStore
    StructStore --> GenericParser
    
    style HasOverride fill:#f9f9f9
    style HandlerLookup fill:#f9f9f9
```

The override system intercepts parcelable parsing at two points: during `parse_parcel_type()` in the parsing orchestrator and within `ParcelParser.readParcelable()`. If an override exists, it bypasses generic structure-based parsing and invokes custom logic.

**Sources:** [binder_trace/parsing.py:159-179](), [binder_trace/parcel.py:427-447](), [binder_trace/overrides.py:25-100]()

---

## When Overrides Are Needed

Overrides are required when a Parcelable type exhibits one or more of the following characteristics:

| Scenario | Example Type | Reason |
|----------|--------------|--------|
| **Polymorphic Encoding** | `android.net.Uri` | Type discriminator determines structure at runtime |
| **Complex Conditionals** | `android.content.IntentFilter` | Multiple optional sections with null checks |
| **Calculated Sizes** | `android.graphics.Bitmap` | Blob size depends on width, height, row bytes, and color type |
| **Nested State Machines** | `CharSequence` | Contains variable-length span list with 30+ span types |
| **Version-Specific Logic** | `android.net.Uri$StringUri` | Encoding changed between Android 9 and 10 |
| **Dynamic Type Headers** | Many types | Contains dynamic parcelable type name before data |

Structure files (`.struct`) cannot express these patterns because they lack:
- Runtime conditional logic
- Arithmetic expressions
- Type polymorphism
- State machines

**Sources:** [binder_trace/overrides.py:31-52](), [binder_trace/overrides.py:103-727]()

---

## Override Registry

### Registration Mechanism

The override system uses two coordinating functions to register and dispatch overrides:

```mermaid
flowchart LR
    Registry["Override Registry"]
    HasOverride["parcelableHasOverride()"]
    Override["parcelableOverride()"]
    List["overrides list<br/>25 types"]
    Handlers["override_handlers dict<br/>18 handlers"]
    
    HasOverride --> List
    Override --> Handlers
    Registry --> HasOverride
    Registry --> Override
    
    List -->|"Contains"| URI["android.net.Uri"]
    List -->|"Contains"| IntentFilter["android.content.IntentFilter"]
    List -->|"Contains"| CharSeq["CharSequence"]
    
    Handlers -->|"Maps to"| ParseURI["parseUri()"]
    Handlers -->|"Maps to"| ParseIntentFilter["parseIntentFilter()"]
    Handlers -->|"Maps to"| ParseCharSeq["parseCharSequence()"]
```

**Sources:** [binder_trace/overrides.py:25-54](), [binder_trace/overrides.py:57-100]()

### Registered Override Types

The `parcelableHasOverride()` function maintains a list of types with custom parsing logic:

[binder_trace/overrides.py:31-52]()

```python
overrides = [
    "android.net.Uri",
    "android.net.Uri$StringUri",
    "android.net.Uri$OpaqueUri",
    "android.net.Uri$HierarchicalUri",
    "android.content.IntentFilter",
    "android.content.ComponentName",
    # ... 19 more types
]
```

### Handler Dispatch Table

The `parcelableOverride()` function uses a dictionary to dispatch to specific parsers:

[binder_trace/overrides.py:66-92]()

```python
override_handlers = {
    "android.net.Uri": parseUri,
    "android.net.Uri$StringUri": parseStringUri,
    "android.net.Uri$OpaqueUri": parseOpaqueUri,
    "android.net.Uri$HierarchicalUri": parseHierarchicalUri,
    # ... more handlers
}
```

The dispatcher wraps each handler in `functools.partial` and passes it to `parcel.parse_field()` for consistent field tree construction.

**Sources:** [binder_trace/overrides.py:66-92]()

---

## Override Function Patterns

### Standard Override Function Signature

All override functions follow this signature:

```python
def parseTypeName(parcel: ParcelParser, parent: Field) -> None:
    """Override parser for TypeName.
    
    :param parcel: The ParcelParser instance
    :param parent: The parent field to attach parsed data to
    """
```

The function must:
1. Read data from `parcel` using its reader methods
2. Create fields using `parcel.parse_field()`
3. Attach fields to `parent`
4. Not return a value (fields are attached as side effects)

**Sources:** [binder_trace/overrides.py:103-727]()

### Pattern 1: Polymorphic Types with Discriminator

Many Android types use a type code to determine structure. The override reads the discriminator and dispatches:

```mermaid
flowchart TD
    Start["parseUri()"]
    ReadCode["parcel.parse_field('code', 'uint32', ...)"]
    CheckCode{"code value"}
    ParseString["parseStringUri()"]
    ParseOpaque["parseOpaqueUri()"]
    ParseHier["parseHierarchicalUri()"]
    Null["NULL URI<br/>no additional data"]
    Error["raise ParseError"]
    
    Start --> ReadCode
    ReadCode --> CheckCode
    CheckCode -->|"URI_STRING_TYPE_ID"| ParseString
    CheckCode -->|"URI_OPAQUE_TYPE_ID"| ParseOpaque
    CheckCode -->|"URI_HIERARCHICAL_TYPE_ID"| ParseHier
    CheckCode -->|"URI_NULL_TYPE_ID"| Null
    CheckCode -->|"Unknown"| Error
```

**Implementation:** [binder_trace/overrides.py:103-116]()

The `parseUri()` function demonstrates this pattern by reading a type code and dispatching to variant-specific parsers. Constants like `URI_STRING_TYPE_ID` are defined in [binder_trace/constants.py]().

**Sources:** [binder_trace/overrides.py:103-144]()

### Pattern 2: Conditional Sections with Null Checks

Types with optional sections read a null check field before each section:

[binder_trace/overrides.py:146-193]()

```python
def parseIntentFilter(parcel: ParcelParser, parent: Field) -> None:
    # Always present
    parcel.parse_field("mActions", "", parcel.readString16Vector, parent)
    
    # Conditional section
    category_nullcheck = parcel.parse_field("mCategories-nullcheck", "", parcel.readInt32, parent)
    if category_nullcheck.content:
        parcel.parse_field("mCategories", "", parcel.readString16Vector, parent)
    
    # More conditional sections...
```

This pattern allows optional data to be omitted entirely from the parcel, saving space.

**Sources:** [binder_trace/overrides.py:146-193]()

### Pattern 3: Calculated Sizes

Some types require arithmetic to determine data sizes. The `parseBitmap()` function calculates blob size from image dimensions:

[binder_trace/overrides.py:537-578]()

```python
def parseBitmap(parcel: ParcelParser, parent: Field) -> None:
    # Helper functions
    def get_width_of_pixel_for_color_type(t) -> int:
        # Maps color type to bytes per pixel
        if t == 4 or t == 5 or t == 6 or t == 7 or t == 8:
            return 4
        # ... more cases
    
    def calc_byte_size(w, h, r, t) -> int:
        if h == 0:
            return 0
        return ((h - 1) * r) + (w * get_width_of_pixel_for_color_type(t))
    
    # Read metadata
    color_type_field = parcel.parse_field("colorType", "int32", parcel.readInt32, parent)
    width_field = parcel.parse_field("width", "int32", parcel.readInt32, parent)
    height_field = parcel.parse_field("height", "int32", parcel.readInt32, parent)
    row_bytes_field = parcel.parse_field("rowBytes", "int32", parcel.readInt32, parent)
    
    # Calculate and read blob
    blob_size = calc_byte_size(width_field.content, height_field.content, 
                                row_bytes_field.content, color_type_field.content)
    parcel.parse_field("blob", "byte[]", functools.partial(parcel.readBlob, blob_size), parent)
```

**Sources:** [binder_trace/overrides.py:537-578]()

### Pattern 4: State Machine Parsing

The `parseCharSequence()` function implements a state machine for parsing styled text:

```mermaid
stateDiagram-v2
    [*] --> ReadKind
    ReadKind --> ReadString
    ReadString --> CheckKind
    CheckKind --> ReadSpanKind: kind != 0
    CheckKind --> [*]: kind == 0
    ReadSpanKind --> ParseSpan
    ParseSpan --> ReadSpanData
    ReadSpanData --> ReadKind
```

[binder_trace/overrides.py:303-355]()

The function reads a loop of span types, dispatching to `parse_span()` for each type. The `parse_span()` function contains a large switch statement handling 30+ span types, each with unique fields.

**Sources:** [binder_trace/overrides.py:303-533]()

### Pattern 5: Version-Specific Parsing

Overrides can check `parcel.android_version` to handle version differences:

[binder_trace/overrides.py:139-143]()

```python
def parseStringUri(parcel: ParcelParser, parent: Field) -> None:
    if parcel.android_version > 9:
        parcel.parse_field("uriString", "string", parcel.readString8, parent)
    else:
        parcel.parse_field("uriString", "string", parcel.readString16, parent)
```

Android 10+ changed string URIs from UTF-16 to UTF-8 encoding. The override adapts at runtime.

**Sources:** [binder_trace/overrides.py:139-143]()

---

## Integration Points

### Integration with ParcelParser

The `ParcelParser.readParcelable()` method is the primary integration point:

```mermaid
sequenceDiagram
    participant Caller
    participant readParcelable
    participant overrides
    participant parcelableOverride
    participant StructStore
    participant _read_parcelable
    
    Caller->>readParcelable: readParcelable(name, parent)
    readParcelable->>readParcelable: Check if name == "__dynamic"
    alt Dynamic Parcelable
        readParcelable->>readParcelable: readDynamicParcelable()
    end
    readParcelable->>overrides: parcelableHasOverride(name)
    alt Has Override
        overrides-->>readParcelable: True
        readParcelable->>parcelableOverride: parcelableOverride(self, name, "", parent)
        parcelableOverride->>Caller: (fields attached to parent)
    else No Override
        overrides-->>readParcelable: False
        readParcelable->>StructStore: get_struct(name)
        StructStore-->>readParcelable: struct_definition
        readParcelable->>_read_parcelable: _read_parcelable(struct_definition, parent)
        _read_parcelable->>Caller: (fields attached to parent)
    end
```

**Sources:** [binder_trace/parcel.py:427-447]()

### Integration with Parsing Orchestrator

The `parse_parcel_type()` function also checks for overrides:

[binder_trace/parsing.py:159-179]()

```python
def parse_parcel_type(definition: Dict[Any, Any], parcel: ParcelParser, parent: Field) -> Optional[Field]:
    parcelType = definition["__parcelType"]
    name = next(n for n in definition.keys() if n == "__return" or not n.startswith("__"))
    
    if definition[name] == "readParcelable":
        if binder_trace.overrides.parcelableHasOverride(parcelType):
            binder_trace.overrides.parcelableOverride(parcel, parcelType, name, parent)
            return None
        retval = parcel.parse_field(name, "", functools.partial(parcel.readParcelable, parcelType), parent)
    else:
        retval = parcel.parse_field(name, "", functools.partial(parcel.readParcelableVector, parcelType), parent)
    return retval
```

This provides an early override check when parsing from structure definitions.

**Sources:** [binder_trace/parsing.py:159-179]()

---

## Android Version Specificity

Each `overrides.py` file is version-specific:

[binder_trace/overrides.py:19-22]()

```python
# This file is specific to an android version and should be updated for each one
# Eventually I'll check this ANDROID_VERSION against the one in the AOSP sources

ANDROID_VERSION = "android-11.0.0_r25"
```

The override implementations must match the Parcelable serialization logic in that specific Android release. Changes in Parcelable `writeToParcel()` methods between Android versions require corresponding override updates.

### Common Version Differences

| Type | Android 9 | Android 10+ |
|------|-----------|-------------|
| `Uri$StringUri` | UTF-16 encoding | UTF-8 encoding |
| `StrongBinder` | 4 fields | 5 fields (added `status`) |
| Interface Token | No work source UID | Work source UID header |

Overrides use `parcel.android_version` to handle these differences within a single implementation.

**Sources:** [binder_trace/overrides.py:19-22](), [binder_trace/overrides.py:139-143](), [binder_trace/parcel.py:256-268](), [binder_trace/parcel.py:569-570]()

---

## Override Function Reference

### Core Override Functions

| Function | Type Parsed | Complexity | Lines |
|----------|-------------|------------|-------|
| `parseUri()` | `android.net.Uri` | Polymorphic dispatcher | 103-116 |
| `parseStringUri()` | `android.net.Uri$StringUri` | Version-specific | 139-143 |
| `parseOpaqueUri()` | `android.net.Uri$OpaqueUri` | Simple sequence | 131-136 |
| `parseHierarchicalUri()` | `android.net.Uri$HierarchicalUri` | Simple sequence | 119-128 |
| `parseIntentFilter()` | `android.content.IntentFilter` | Multiple conditionals | 146-193 |
| `parseComponentName()` | `android.content.ComponentName` | Conditional | 196-199 |
| `parseCharSequence()` | `CharSequence` / `android.text.TextUtils` | State machine | 303-355 |
| `parse_span()` | Various span types | Large switch (30+ cases) | 363-533 |
| `parseBitmap()` | `android.graphics.Bitmap` | Calculated size | 537-578 |
| `parseInputChannel()` | `android.view.InputChannel` | Conditional | 581-586 |
| `parseResolveInfo()` | `android.content.pm.ResolveInfo` | Polymorphic | 589-643 |
| `parseParceledListSlice()` | `android.content.pm.ParceledListSlice` | Dynamic loop | 646-663 |
| `parseBulkCursorDescriptor()` | `android.database.BulkCursorDescriptor` | Conditional | 666-679 |
| `parseContentProviderOperation()` | `android.content.ContentProviderOperation` | Multiple conditionals | 682-718 |
| `parseBackReference()` | `android.content.ContentProviderOperation$BackReference` | Conditional | 721-726 |

### Helper Functions

| Function | Purpose | Called By |
|----------|---------|-----------|
| `readSpan()` | Parse span position fields | `parse_span()` |
| `parseAddressList()` | Parse list of network addresses | `parseLinkProperties()` |
| `readAddress()` | Parse single network address | `parseAddressList()` |

**Sources:** [binder_trace/overrides.py:103-727]()

---

## Writing New Overrides

### Step-by-Step Process

1. **Identify the Need**
   - Determine if generic structure parsing fails
   - Confirm the type has conditional logic, polymorphism, or calculated fields

2. **Add to Registry**
   - Add type name to `overrides` list in `parcelableHasOverride()` [binder_trace/overrides.py:31-52]()
   - Add handler mapping in `parcelableOverride()` [binder_trace/overrides.py:66-85]()

3. **Implement Parser Function**
   ```python
   def parseNewType(parcel: ParcelParser, parent: Field) -> None:
       """Parse NewType parcelable.
       
       :param parcel: ParcelParser instance
       :param parent: Parent field
       """
       # Use parcel.parse_field() to create fields
       # Use parcel.readX() methods to read data
       # Check parcel.android_version if version-specific
   ```

4. **Use ParcelParser Methods**
   - Basic types: `readInt32()`, `readString16()`, `readBool()`, etc.
   - Complex types: `readParcelable()`, `readList()`, `readBundle()`
   - Vectors: `readInt32Vector()`, `readString16Vector()`, etc.

5. **Create Fields Consistently**
   ```python
   field = parcel.parse_field(
       name="fieldName",
       type_name="int32",
       read_func=parcel.readInt32,
       parent=parent
   )
   # Access parsed value via field.content
   ```

6. **Handle Errors**
   - Raise `ParseError` for unrecoverable parsing failures
   - Log warnings with `parsing_log.warning()` for recoverable issues

**Sources:** [binder_trace/overrides.py:25-100](), [binder_trace/parcel.py:39-64]()

---

## Special Cases

### Dynamic Parcelables

Some overrides handle dynamic parcelables that encode their type name in the parcel:

[binder_trace/overrides.py:207-213]()

```python
def parseAbsSavedState(parcel: ParcelParser, name: str, parent: Field) -> None:
    parcel.parse_field(
        name,
        "AbsSavedState",
        functools.partial(parcel.readParcelable, "__dynamic"),
        parent,
    )
```

The `"__dynamic"` argument tells `readParcelable()` to first read a type name string, then dispatch to the appropriate parser.

### Recursive Overrides

Overrides can call other overrides or generic parsing:

[binder_trace/overrides.py:513-518]()

```python
elif kind == binder_trace.constants.SpanType.ACCESSIBILITY_REPLACEMENT_SPAN:
    parcel.parse_field(
        "contentDescription",
        "CharSequence",
        functools.partial(parseCharSequence, parcel),
        parent,
    )
```

The `parseCharSequence()` override is recursively invoked for nested styled text.

**Sources:** [binder_trace/overrides.py:207-213](), [binder_trace/overrides.py:513-518]()

---

## Limitations and Trade-offs

### Maintenance Burden

Each override must be maintained across Android versions. When Google changes Parcelable serialization, the corresponding override must be updated. This is why structure definitions are preferred when possible.

### No Compile-Time Validation

Unlike structure files, overrides are Python functions with no schema validation. Errors are only detected at runtime when parsing actual parcels.

### Version Coupling

The `ANDROID_VERSION` constant [binder_trace/overrides.py:22]() couples the entire override file to a specific Android release. Supporting multiple versions requires either:
- Multiple override files (one per version)
- Version branching logic within override functions

The current implementation uses a single override file with `parcel.android_version` checks for minor differences.

**Sources:** [binder_trace/overrides.py:19-22](), [binder_trace/overrides.py:139-143]()

---

# Page: Interface Override Examples

# Interface Override Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/override_IBulkCursor.py](binder_trace/binder_trace/override_IBulkCursor.py)
- [binder_trace/binder_trace/override_IContentProvider.py](binder_trace/binder_trace/override_IContentProvider.py)
- [binder_trace/binder_trace/overrides.py](binder_trace/binder_trace/overrides.py)

</details>



This page provides concrete examples of interface and parcelable overrides in binder-trace. It demonstrates the two main override categories: interface overrides that define complete AIDL interface structures, and parcelable overrides that provide custom parsing logic for complex Android types that cannot be automatically parsed from structure definitions.

For general information about the override system architecture, see [Override System](#6.2). For information on how structure definitions are organized, see [Structure Files](#6.1).

---

## Override Categories

The binder-trace override system has two distinct categories of overrides:

| Override Type | Purpose | Location | Returns |
|--------------|---------|----------|---------|
| Interface Overrides | Provide complete interface definitions for AIDL interfaces | `override_IBulkCursor.py`, `override_IContentProvider.py` | Dict representing interface structure |
| Parcelable Overrides | Provide custom parsing logic for complex Parcelable types | `overrides.py` | None (directly parses into `Field` tree) |

Interface overrides are used when the AIDL interface definition is too complex or version-specific to extract programmatically. Parcelable overrides handle types with non-standard serialization formats that require imperative parsing logic.

**Sources:** [binder_trace/binder_trace/override_IBulkCursor.py:1-95](), [binder_trace/binder_trace/override_IContentProvider.py:1-291](), [binder_trace/binder_trace/overrides.py:25-101]()

---

## Interface Override Structure

Interface overrides define the complete structure of an AIDL interface, including all transaction codes and their parameter layouts. Each override file exports a main function that returns a dictionary with the interface definition.

```mermaid
graph TB
    subgraph "Interface Override Module"
        MainFunc["getIContentProviderInterface()"]
        Trans1["queryTransaction1()"]
        Trans2["getTypeTransaction2()"]
        TransN["...Transaction methods"]
    end
    
    subgraph "Interface Dictionary"
        IntDict["interface = {}"]
        Metadata["produced_on, full_name, name, type"]
        CallsList["calls = [...]"]
    end
    
    subgraph "Transaction Dictionary"
        TransDict["transaction = {}"]
        Code["code: int"]
        In["in: list of field defs"]
        Out["out: list of field defs"]
        Name["name: string"]
        OneWay["oneWay: bool"]
    end
    
    MainFunc --> IntDict
    Trans1 --> TransDict
    Trans2 --> TransDict
    TransN --> TransDict
    
    IntDict --> Metadata
    IntDict --> CallsList
    CallsList --> TransDict
    
    TransDict --> Code
    TransDict --> In
    TransDict --> Out
    TransDict --> Name
    TransDict --> OneWay
```

**Interface Dictionary Structure:**

| Key | Type | Description |
|-----|------|-------------|
| `produced_on` | string | Android version this definition was extracted from |
| `full_name` | string | Fully qualified interface name (e.g., `android.content.IContentProvider`) |
| `name` | string | Short interface name (e.g., `IContentProvider`) |
| `type` | string | Always `"Interface"` |
| `calls` | list | List of transaction dictionaries |

**Transaction Dictionary Structure:**

| Key | Type | Description |
|-----|------|-------------|
| `code` | int | Binder transaction code |
| `in` | list | Input parameter definitions |
| `out` | list | Output parameter definitions |
| `name` | string | Method name |
| `oneWay` | bool | Whether the transaction is one-way (no reply) |

**Sources:** [binder_trace/binder_trace/override_IContentProvider.py:258-290](), [binder_trace/binder_trace/override_IBulkCursor.py:75-94]()

---

## IBulkCursor: Simple Interface Override

`IBulkCursor` demonstrates a straightforward interface override with minimal parameter definitions. This interface is used for database cursor operations and has relatively simple method signatures.

### Implementation Structure

```mermaid
graph LR
    subgraph "IBulkCursor Methods"
        M1["getCursorWindow<br/>code=1"]
        M2["deactivate<br/>code=2"]
        M3["requery<br/>code=3"]
        M4["onMove<br/>code=4"]
        M5["getExtras<br/>code=5"]
        M6["respond<br/>code=6"]
        M7["close<br/>code=7"]
    end
    
    GetInterface["getIBulkCursorInterface()"]
    
    GetInterface --> M1
    GetInterface --> M2
    GetInterface --> M3
    GetInterface --> M4
    GetInterface --> M5
    GetInterface --> M6
    GetInterface --> M7
```

### Example Transaction Definitions

The `IBulkCursor` interface defines seven transactions. Each transaction function returns a minimal dictionary with empty `in` and `out` arrays, indicating that the parser will handle these transactions with default logic or that they have no complex parameters:

[binder_trace/binder_trace/override_IBulkCursor.py:5-12]()
```python
def getCursorWindowTransaction1() -> Dict[Any, Any]:
    c: Dict[Any, Any] = {}
    c["code"] = 1
    c["in"] = []
    c["out"] = []
    c["name"] = "getCursorWindow"
    c["oneWay"] = False
    return c
```

This pattern repeats for all seven methods. The empty `in` and `out` arrays indicate that either:
1. The methods have no parameters, or
2. The parameters can be parsed using default logic without special handling

### Interface Assembly

[binder_trace/binder_trace/override_IBulkCursor.py:75-94]()

The `getIBulkCursorInterface()` function assembles all transactions into a complete interface definition. The interface metadata includes the full Android path (`android.database.IBulkCursor`) and marks it as type `"Interface"`.

**Sources:** [binder_trace/binder_trace/override_IBulkCursor.py:1-95]()

---

## IContentProvider: Complex Interface Override

`IContentProvider` demonstrates a sophisticated interface override with conditional parsing, repeated fields, and nested structures. This interface handles content provider operations and requires detailed parameter specifications.

### Interface Overview

```mermaid
graph TB
    subgraph "IContentProvider Methods"
        M1["query (code=1)<br/>Complex in/out"]
        M2["getType (code=2)<br/>Empty in/out"]
        M3["insert (code=3)<br/>Empty in/out"]
        M4["delete (code=4)<br/>Empty in/out"]
        M10["update (code=10)<br/>Empty in/out"]
        M13["bulkInsert (code=13)<br/>Empty in/out"]
        M20["applyBatch (code=20)<br/>Repeated fields"]
        M21["call (code=21)<br/>Bundle in/out"]
        Others["...16 more methods"]
    end
    
    GetInterface["getIContentProviderInterface()"]
    
    GetInterface --> M1
    GetInterface --> M2
    GetInterface --> M3
    GetInterface --> M4
    GetInterface --> M10
    GetInterface --> M13
    GetInterface --> M20
    GetInterface --> M21
    GetInterface --> Others
```

### Query Transaction: Detailed Parameter Specification

The `queryTransaction1()` method demonstrates all major parameter specification features:

[binder_trace/binder_trace/override_IContentProvider.py:12-40]()

**Input Parameters:**
```python
c["in"] = []
c["in"].append({"callingPkg": "readString16"})
c["in"].append({"callingFeatureId": "readString16"})
c["in"].append({"url": "readParcelable", "__parcelType": "android.net.Uri"})
c["in"].append({"projection": "readString16Vector"})
c["in"].append({"queryArgs": "readBundle"})
c["in"].append({"observer": "readStrongBinder"})
c["in"].append({"cancellactionSignal": "readStrongBinder"})
```

Each input parameter is a dictionary where:
- The key is the field name
- The value is the parsing method (e.g., `"readString16"`, `"readParcelable"`)
- Additional keys like `__parcelType` specify the concrete type for parcelables

**Output Parameters with Conditional Parsing:**
```python
c["out"] = []
c["out"].append({"__exception": "readException"})
c["out"].append({"nullcheck": "readInt32"})
c["out"].append(
    {
        "__backreference": "nullcheck",
        "__conditional": [
            {
                "__return": "readParcelable",
                "__parcelType": "android.database.BulkCursorDescriptor",
            }
        ],
    }
)
```

This structure demonstrates conditional parsing: the `BulkCursorDescriptor` is only parsed if the `nullcheck` field is non-zero.

**Sources:** [binder_trace/binder_trace/override_IContentProvider.py:12-40]()

### ApplyBatch Transaction: Repeated Fields

The `applyBatchTransaction20()` method demonstrates the `__repeated` construct for parsing arrays:

[binder_trace/binder_trace/override_IContentProvider.py:113-136]()

```python
c["in"].append({"numOperations": "readInt32"})
c["in"].append(
    {
        "__backreference": "numOperations",
        "__repeated": [
            {
                "operation": "readParcelable",
                "__parcelType": "android.content.ContentProviderOperation",
            }
        ],
    }
)
```

This specifies that:
1. Read `numOperations` as an int32
2. Parse `numOperations` instances of `ContentProviderOperation` parcelables

**Sources:** [binder_trace/binder_trace/override_IContentProvider.py:113-136]()

### Call Transaction: Simple In/Out Pattern

The `callTransaction21()` method demonstrates a simpler pattern with straightforward input and output parameters:

[binder_trace/binder_trace/override_IContentProvider.py:139-156]()

**Inputs:** Multiple string parameters and a Bundle
**Outputs:** Exception check followed by a Bundle return value

This pattern is common for simple RPC-style methods.

**Sources:** [binder_trace/binder_trace/override_IContentProvider.py:139-156]()

---

## Special Parsing Constructs

Interface overrides support special constructs for complex parsing scenarios:

```mermaid
graph TD
    Start["Field Definition"]
    
    HasBackref{"Has __backreference?"}
    HasCond{"Has __conditional?"}
    HasRep{"Has __repeated?"}
    
    ReadBackref["Read referenced field value"]
    EvalCond["Evaluate condition"]
    ParseOnce["Parse field once"]
    ParseLoop["Parse field N times"]
    
    Start --> HasBackref
    HasBackref -->|Yes| ReadBackref
    HasBackref -->|No| ParseOnce
    
    ReadBackref --> HasCond
    HasCond -->|Yes| EvalCond
    HasCond -->|No| HasRep
    
    EvalCond -->|True| HasRep
    EvalCond -->|False| Skip["Skip field"]
    
    HasRep -->|Yes| ParseLoop
    HasRep -->|No| ParseOnce
```

### __backreference

References a previously parsed field by name. Used to access field values for conditional logic or array length determination.

**Example:**
```python
{"__backreference": "nullcheck", "__conditional": [...]}
```
This references the `nullcheck` field parsed earlier.

### __conditional

Parses the enclosed field definition only if the backreferenced field evaluates to true (non-zero).

**Example from queryTransaction1:**
```python
{
    "__backreference": "nullcheck",
    "__conditional": [
        {"__return": "readParcelable", "__parcelType": "android.database.BulkCursorDescriptor"}
    ]
}
```
Parses `BulkCursorDescriptor` only if `nullcheck != 0`.

### __repeated

Parses the enclosed field definition multiple times, using the backreferenced field as the count.

**Example from applyBatchTransaction20:**
```python
{
    "__backreference": "numOperations",
    "__repeated": [
        {"operation": "readParcelable", "__parcelType": "android.content.ContentProviderOperation"}
    ]
}
```
Parses `numOperations` instances of `ContentProviderOperation`.

### __parcelType

Specifies the concrete Parcelable type for `readParcelable` operations. Can be `"__dynamic"` to read the type from the parcel.

**Sources:** [binder_trace/binder_trace/override_IContentProvider.py:12-136]()

---

## Parcelable Overrides

Parcelable overrides differ fundamentally from interface overrides. Instead of providing declarative structure definitions, they provide imperative parsing logic.

```mermaid
graph TB
    subgraph "Parcelable Override System"
        HasOverride["parcelableHasOverride(type)"]
        CallOverride["parcelableOverride(parcel, type, name, parent)"]
        
        Dispatcher["Override Handler Dispatch"]
        
        URI["parseUri()"]
        IntentFilter["parseIntentFilter()"]
        ComponentName["parseComponentName()"]
        Bitmap["parseBitmap()"]
        BulkCursor["parseBulkCursorDescriptor()"]
        MoreHandlers["...15+ more handlers"]
    end
    
    subgraph "Parser Integration"
        ParcelParser["ParcelParser.readParcelable()"]
        CheckOverride{"Override exists?"}
        GenericParse["Generic structure-based parsing"]
    end
    
    ParcelParser --> CheckOverride
    CheckOverride -->|Yes| HasOverride
    CheckOverride -->|No| GenericParse
    
    HasOverride --> CallOverride
    CallOverride --> Dispatcher
    
    Dispatcher --> URI
    Dispatcher --> IntentFilter
    Dispatcher --> ComponentName
    Dispatcher --> Bitmap
    Dispatcher --> BulkCursor
    Dispatcher --> MoreHandlers
```

### Override Registration

[binder_trace/binder_trace/overrides.py:25-54]()

The `parcelableHasOverride()` function maintains a whitelist of types with custom parsers:

```python
overrides = [
    "android.net.Uri",
    "android.net.Uri$StringUri",
    "android.net.Uri$OpaqueUri",
    "android.net.Uri$HierarchicalUri",
    "android.content.IntentFilter",
    "android.content.ComponentName",
    ...
    "android.database.BulkCursorDescriptor",
    "android.content.ContentProviderOperation",
]
```

### Override Dispatch

[binder_trace/binder_trace/overrides.py:57-101]()

The `parcelableOverride()` function dispatches to specific handlers based on type:

```python
override_handlers = {
    "android.net.Uri": parseUri,
    "android.content.IntentFilter": parseIntentFilter,
    "android.content.ComponentName": parseComponentName,
    "android.graphics.Bitmap": parseBitmap,
    "android.database.BulkCursorDescriptor": parseBulkCursorDescriptor,
    ...
}
```

Each handler is called with:
- `parcel`: The `ParcelParser` instance
- Wrapped in `functools.partial()` for consistent calling convention
- Calls `parcel.parse_field()` to build the `Field` tree

**Sources:** [binder_trace/binder_trace/overrides.py:25-101]()

---

## Uri Parcelable Override Example

The `Uri` override demonstrates type-code dispatching for polymorphic Parcelable types:

```mermaid
graph TD
    ParseUri["parseUri()"]
    ReadCode["Read type code (uint32)"]
    
    CheckCode{"Type code?"}
    
    Null["URI_NULL_TYPE_ID<br/>No further parsing"]
    String["URI_STRING_TYPE_ID<br/>parseStringUri()"]
    Opaque["URI_OPAQUE_TYPE_ID<br/>parseOpaqueUri()"]
    Hierarchical["URI_HIERARCHICAL_TYPE_ID<br/>parseHierarchicalUri()"]
    Error["ParseError"]
    
    ParseUri --> ReadCode
    ReadCode --> CheckCode
    
    CheckCode -->|0| Null
    CheckCode -->|1| String
    CheckCode -->|2| Opaque
    CheckCode -->|3| Hierarchical
    CheckCode -->|Other| Error
```

### Implementation

[binder_trace/binder_trace/overrides.py:103-117]()

```python
def parseUri(parcel: ParcelParser, parent: Field) -> None:
    code_field = parcel.parse_field("code", "uint32", parcel.readUint32, parent)

    if code_field.content == binder_trace.constants.URI_NULL_TYPE_ID:
        pass  # NULL URI
    elif code_field.content == binder_trace.constants.URI_STRING_TYPE_ID:
        parseStringUri(parcel, parent)
    elif code_field.content == binder_trace.constants.URI_OPAQUE_TYPE_ID:
        parseOpaqueUri(parcel, parent)
    elif code_field.content == binder_trace.constants.URI_HIERARCHICAL_TYPE_ID:
        parseHierarchicalUri(parcel, parent)
    else:
        raise ParseError(f"Unknown URI type: {code_field.content}")
```

### StringUri Subtype

[binder_trace/binder_trace/overrides.py:139-144]()

```python
def parseStringUri(parcel: ParcelParser, parent: Field) -> None:
    if parcel.android_version > 9:
        parcel.parse_field("uriString", "string", parcel.readString8, parent)
    else:
        parcel.parse_field("uriString", "string", parcel.readString16, parent)
```

This demonstrates version-specific parsing: Android 10+ uses UTF-8 strings, while Android 9 uses UTF-16.

### HierarchicalUri Subtype

[binder_trace/binder_trace/overrides.py:119-129]()

```python
def parseHierarchicalUri(parcel: ParcelParser, parent: Field) -> None:
    parcel.parse_field("scheme", "string", parcel.readString8, parent)
    parcel.parse_field("authority encoding", "string", parcel.readInt32, parent)
    parcel.parse_field("authority", "string", parcel.readString8, parent)
    parcel.parse_field("path encoding", "string", parcel.readInt32, parent)
    parcel.parse_field("path", "string", parcel.readString8, parent)
    parcel.parse_field("query encoding", "string", parcel.readInt32, parent)
    parcel.parse_field("query", "string", parcel.readString8, parent)
    parcel.parse_field("fragment encoding", "string", parcel.readInt32, parent)
    parcel.parse_field("fragment", "string", parcel.readString8, parent)
```

This parses all URI components with their encoding flags.

**Sources:** [binder_trace/binder_trace/overrides.py:103-144]()

---

## IntentFilter Parcelable Override Example

The `IntentFilter` override demonstrates complex conditional parsing with multiple nullable fields:

[binder_trace/binder_trace/overrides.py:146-194]()

### Parsing Pattern

```mermaid
graph TD
    Start["parseIntentFilter()"]
    
    Actions["Parse mActions (string16[])"]
    
    CatNull["Check mCategories nullcheck"]
    CatParse["Parse mCategories if non-null"]
    
    SchemeNull["Check mDataSchemes nullcheck"]
    SchemeParse["Parse mDataSchemes if non-null"]
    
    TypesNull["Check mStaticDataTypes nullcheck"]
    TypesParse["Parse mStaticDataTypes if non-null"]
    
    More["Parse mDataTypes, mMimeGroups (similar pattern)"]
    
    Vectors["Parse PatternMatcher vectors"]
    Flags["Parse priority, flags, order fields"]
    
    Start --> Actions
    Actions --> CatNull
    CatNull --> CatParse
    CatParse --> SchemeNull
    SchemeNull --> SchemeParse
    SchemeParse --> TypesNull
    TypesNull --> TypesParse
    TypesParse --> More
    More --> Vectors
    Vectors --> Flags
```

### Nullable Field Pattern

Each nullable field uses a consistent pattern:

```python
category_nullcheck = parcel.parse_field("mCategories-nullcheck", "", parcel.readInt32, parent)
if category_nullcheck.content:
    parcel.parse_field("mCategories", "", parcel.readString16Vector, parent)
```

This pattern:
1. Reads a nullcheck int32 (1 = present, 0 = null)
2. Conditionally parses the field only if nullcheck is non-zero

### Parcelable Vector Parsing

[binder_trace/binder_trace/overrides.py:169-186]()

```python
parcel.parse_field(
    "mDataSchemeSpecificParts",
    "",
    functools.partial(parcel.readParcelableVectorWithoutNullChecks, "PatternMatcher"),
    parent,
)
```

Uses `functools.partial()` to bind the type argument for vector parsing.

**Sources:** [binder_trace/binder_trace/overrides.py:146-194]()

---

## BulkCursorDescriptor Parcelable Override Example

The `BulkCursorDescriptor` override demonstrates parsing database cursor metadata:

[binder_trace/binder_trace/overrides.py:666-680]()

```python
def parseBulkCursorDescriptor(parcel: ParcelParser, parent: Field) -> None:
    parcel.parse_field("cursor", "StrongBinder", parcel.readStrongBinder, parent)
    parcel.parse_field("columnNames", "string[]", parcel.readString16Vector, parent)
    parcel.parse_field("wantsAllOnMoveCalls", "bool", parcel.readBool, parent)
    parcel.parse_field("count", "int32", parcel.readInt32, parent)
    window_nullcheck_field = parcel.parse_field("window-nullcheck", "int32", parcel.readInt32, parent)

    if window_nullcheck_field.content:
        parcel.parse_field(
            "window-nullcheck",
            "android.database.CursorWindow",
            functools.partial(parcel.readParcelable, "android.database.CursorWindow"),
            parent,
        )
```

This demonstrates:
- Reading Binder references (`readStrongBinder`)
- Reading vectors (`readString16Vector`)
- Reading primitive types (`readBool`, `readInt32`)
- Conditional nested Parcelable parsing (`CursorWindow`)

**Sources:** [binder_trace/binder_trace/overrides.py:666-680]()

---

## ContentProviderOperation Parcelable Override Example

The `ContentProviderOperation` override demonstrates extensive conditional field parsing:

[binder_trace/binder_trace/overrides.py:682-719]()

### Field Presence Pattern

```mermaid
graph TD
    Start["parseContentProviderOperation()"]
    
    Type["Parse mType (int32)"]
    Uri["Parse mUri (Uri parcelable)"]
    
    MethodCheck["Check mMethodPresent"]
    MethodParse["Parse mMethod if present"]
    
    ArgCheck["Check mArgPresent"]
    ArgParse["Parse mArg if present"]
    
    ValuesCheck["Check valuesSize != -1"]
    ValuesParse["Parse mValues ArrayMap"]
    
    ExtrasCheck["Check extrasSize != -1"]
    ExtrasParse["Parse mExtras ArrayMap"]
    
    Selection["Parse mSelection conditionally"]
    SelArgs["Parse mSelectionArgs SparseArray"]
    
    Count["Parse mExpectedCount conditionally"]
    Flags["Parse mYieldAllowed, mExceptionAllowed"]
    
    Start --> Type
    Type --> Uri
    Uri --> MethodCheck
    MethodCheck --> MethodParse
    MethodParse --> ArgCheck
    ArgCheck --> ArgParse
    ArgParse --> ValuesCheck
    ValuesCheck --> ValuesParse
    ValuesParse --> ExtrasCheck
    ExtrasCheck --> ExtrasParse
    ExtrasParse --> Selection
    Selection --> SelArgs
    SelArgs --> Count
    Count --> Flags
```

### Size-Based Presence Check

Unlike boolean nullchecks, some fields use size values:

```python
values_size_field = parcel.parse_field("valuesSize", "int32", parcel.readInt32, parent)
if values_size_field.content != -1:
    parcel.parse_field("mValues", "ArrayMap", parcel.readArrayMap, parent)
```

A size of `-1` indicates the field is null; any other value means the field is present.

### Complex Container Parsing

```python
parcel.parse_field("mValues", "ArrayMap", parcel.readArrayMap, parent)
parcel.parse_field("mSelectionArgs", "SparseArray", parcel.readSparseArray, parent)
```

These methods parse Android container types with their own internal structure.

**Sources:** [binder_trace/binder_trace/overrides.py:682-719]()

---

## Bitmap Parcelable Override Example

The `Bitmap` override demonstrates size calculation for binary blobs:

[binder_trace/binder_trace/overrides.py:537-579]()

### Size Calculation Logic

```python
def get_width_of_pixel_for_color_type(t) -> int:
    # Maps color type enum to bytes per pixel
    if t == 0: return 0
    if t == 1 or t == 9: return 1
    if t == 2 or t == 3: return 2
    if t == 4 or t == 5 or t == 6 or t == 7 or t == 8: return 4
    if t == 10: return 8
    if t == 11 or t == 12: return 16
    raise ParseError(f"Unknown color type: {t}")

def calc_byte_size(w, h, r, t) -> int:
    if h == 0: return 0
    return ((h - 1) * r) + (w * get_width_of_pixel_for_color_type(t))
```

### Parsing Sequence

```python
parcel.parse_field("isMutable", "int32", parcel.readInt32, parent)
color_type_field = parcel.parse_field("colorType", "int32", parcel.readInt32, parent)
parcel.parse_field("alphaType", "int32", parcel.readInt32, parent)
parcel.parse_field("colorSpace", "byte[]", parcel.readByteVector, parent)

width_field = parcel.parse_field("width", "int32", parcel.readInt32, parent)
height_field = parcel.parse_field("height", "int32", parcel.readInt32, parent)
row_bytes_field = parcel.parse_field("rowBytes", "int32", parcel.readInt32, parent)

parcel.parse_field("density", "int32", parcel.readInt32, parent)

blob_size = calc_byte_size(
    width_field.content,
    height_field.content,
    row_bytes_field.content,
    color_type_field.content,
)

parcel.parse_field("blob", "byte[]", functools.partial(parcel.readBlob, blob_size), parent)
```

This demonstrates:
1. Parsing metadata fields first
2. Using parsed field values in calculations
3. Computing blob size from width, height, row bytes, and color type
4. Reading the blob with the calculated size

**Comment from code:** "THIS CHANGED IN LATER ANDROID VERSIONS" - highlights version-specific serialization.

**Sources:** [binder_trace/binder_trace/overrides.py:537-579]()

---

## Integration with Parsing System

Interface and parcelable overrides integrate with the parsing system at different points:

```mermaid
graph TB
    subgraph "Message Receipt"
        OnMessage["parsing.on_message()"]
        LookupInterface["StructureStore.get_interface()"]
    end
    
    subgraph "Interface Resolution"
        StructFile["Structure file (.struct)"]
        InterfaceOverride["override_IContentProvider.py<br/>or override_IBulkCursor.py"]
        
        UseStruct["Use structure definition"]
        UseOverride["Use override definition"]
    end
    
    subgraph "Parameter Parsing"
        ParseParam["Parse parameter from definition"]
        ReadParcelable["ParcelParser.readParcelable()"]
        
        CheckParcelOverride{"Parcelable override exists?"}
        
        GenericParcelable["Generic structure-based parsing"]
        ParcelableOverride["overrides.py handler"]
    end
    
    OnMessage --> LookupInterface
    
    LookupInterface --> StructFile
    LookupInterface --> InterfaceOverride
    
    StructFile --> UseStruct
    InterfaceOverride --> UseOverride
    
    UseStruct --> ParseParam
    UseOverride --> ParseParam
    
    ParseParam --> ReadParcelable
    ReadParcelable --> CheckParcelOverride
    
    CheckParcelOverride -->|Yes| ParcelableOverride
    CheckParcelOverride -->|No| GenericParcelable
```

### Interface Override Loading

When parsing a Binder transaction, the `StructureStore` attempts to load interface definitions in this order:

1. Check for interface override modules (`override_IContentProvider.py`, `override_IBulkCursor.py`)
2. If found, call the module's `get<Name>Interface()` function
3. If not found, load from structure files (`.struct` files)

This allows overrides to take precedence over auto-generated structure definitions.

### Parcelable Override Invocation

When `ParcelParser.readParcelable()` is called:

1. Check `parcelableHasOverride(parcelType)`
2. If true, call `parcelableOverride(parcel, parcelType, name, parent)`
3. The override handler directly calls `parcel.parse_field()` to build the Field tree
4. If false, use generic structure-based parsing

**Sources:** [binder_trace/binder_trace/overrides.py:25-101](), [binder_trace/binder_trace/override_IContentProvider.py:258-290](), [binder_trace/binder_trace/override_IBulkCursor.py:75-94]()

---

## Version-Specific Considerations

Override implementations are tied to specific Android versions:

[binder_trace/binder_trace/overrides.py:19-22]()

```python
# This file is specific to an android version and should be updated for each one
# Eventually I'll check this ANDROID_VERSION against the one in the AOSP sources
ANDROID_VERSION = "android-11.0.0_r25"
```

### Version-Dependent Behavior

Some overrides contain version-specific logic:

**StringUri encoding (Android 9 vs 10+):**
[binder_trace/binder_trace/overrides.py:139-144]()
```python
if parcel.android_version > 9:
    parcel.parse_field("uriString", "string", parcel.readString8, parent)
else:
    parcel.parse_field("uriString", "string", parcel.readString16, parent)
```

**Bitmap serialization:**
[binder_trace/binder_trace/overrides.py:536]()
```python
# THIS CHANGED IN LATER ANDROID VERSIONS
def parseBitmap(parcel: ParcelParser, parent: Field) -> None:
```

### IContentProvider Source Reference

[binder_trace/binder_trace/override_IContentProvider.py:3-6]()

```python
# Due to time constraints, I was not able to finish this / make a nicer solution than this hacky override.
# It mirrors:
# https://cs.android.com/android/platform/superproject/+/android-11.0.0_r48:frameworks/base/core/java/android/content
#   /ContentProviderNative.java
```

This comment indicates that `IContentProvider` was manually transcribed from AOSP source code for Android 11. Different Android versions may require different override implementations.

**Sources:** [binder_trace/binder_trace/overrides.py:19-22](), [binder_trace/binder_trace/overrides.py:139-144](), [binder_trace/binder_trace/override_IContentProvider.py:3-6]()

---

# Page: Adding Structure Support

# Adding Structure Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STRUCTURES.md](STRUCTURES.md)
- [binder_trace/binder_trace/overrides.py](binder_trace/binder_trace/overrides.py)
- [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct](binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct)

</details>



## Purpose and Scope

This document provides a practical guide for developers who need to add structure definitions to binder-trace for new Android versions or custom interfaces. Structure definitions enable the parsing engine to correctly interpret Binder transactions by mapping method codes to function names and defining the arguments for each method.

For an explanation of why structure compatibility is critical and how the structure system works, see [Structure Definition System](#6). For details on the .struct file format, see [Structure Files](#6.1). For information on handling complex Parcelable types, see [Override System](#6.2).

**Sources:** [STRUCTURES.md:1-35]()

---

## Understanding When New Structures Are Needed

Structure definitions may need to be added in three scenarios:

| Scenario | Description | Approach |
|----------|-------------|----------|
| **New Android Version** | A major Android release introduces API changes | Extract complete structure set from AOSP tag |
| **Custom ROM** | Device runs a modified Android build with interface changes | Extract from specific build tag or manually modify existing structures |
| **Missing Interfaces** | Specific interfaces not yet defined in existing structure sets | Add individual .struct files for the missing interfaces |

The fundamental compatibility problem is that Android Binder interfaces are only consistent within a single build. Method numbering changes when methods are added, removed, or reordered in AIDL interfaces. This is documented in [STRUCTURES.md:3-24]().

**Sources:** [STRUCTURES.md:3-35]()

---

## Structure File Format

Structure files use JSON format with a specific schema to define AIDL interfaces. Each .struct file represents one interface.

```mermaid
graph TB
    subgraph StructFile["Structure File (.struct)"]
        Meta["Metadata<br/>full_name, producer, type"]
        Calls["calls array"]
        Call1["Method Definition 1"]
        Call2["Method Definition 2"]
        CallN["Method Definition N"]
    end
    
    subgraph MethodDef["Method Definition"]
        Code["code: int<br/>Method number"]
        Name["name: string<br/>Function name"]
        OneWay["oneWay: bool<br/>Fire-and-forget"]
        InParams["in: array<br/>Input parameters"]
        OutParams["out: array<br/>Output parameters"]
    end
    
    subgraph ParamDef["Parameter Definition"]
        ParamName["key: parameter name"]
        ParamType["value: parse function"]
    end
    
    Meta --> Calls
    Calls --> Call1
    Calls --> Call2
    Calls --> CallN
    Call1 --> MethodDef
    InParams --> ParamDef
    OutParams --> ParamDef
```

### Example Structure File

The structure file defines each method's signature:

```json
{
    "full_name": "android.IGraphicBufferSource",
    "name": "IGraphicBufferSource",
    "type": "Interface",
    "producer": "java-aidl-generator",
    "calls": [
        {
            "code": 1,
            "name": "configure",
            "oneWay": false,
            "in": [
                {"omxNode": "readStrongBinder"},
                {"dataSpace": "readInt32"}
            ],
            "out": [
                {"__exception": "readException"}
            ]
        }
    ]
}
```

As shown in [android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99](), each method definition includes:

- `code`: The numeric identifier assigned during AOSP compilation (method number 0, 1, 2, etc.)
- `name`: The original AIDL method name
- `oneWay`: Whether the method is asynchronous (no reply expected)
- `in`: Array of input parameters with their parse functions
- `out`: Array of output parameters (for replies)

### Parse Function Reference

The `ParcelParser` class provides these parse functions:

| Parse Function | Data Type | Description |
|----------------|-----------|-------------|
| `readInt32` | int32 | 32-bit signed integer |
| `readInt64` | int64 | 64-bit signed integer |
| `readBool` | bool | Boolean value |
| `readFloat` | float | 32-bit float |
| `readDouble` | double | 64-bit double |
| `readString8` | string | UTF-8 string |
| `readString16` | string | UTF-16 string |
| `readStrongBinder` | StrongBinder | Binder reference |
| `readParcelable` | Parcelable | Complex object (requires type parameter) |
| `readException` | Exception | Exception data in reply |

**Sources:** [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:1-99](), [binder_trace/binder_trace/parcel.py]()

---

## Directory Organization and Naming

Structure files are organized by Android version in a hierarchical directory structure:

```mermaid
graph TD
    Root["binder_trace/structs/"]
    V9["android-9.0.0_rXX/"]
    V10["android-10.0.0_rXX/"]
    V11["android-11.0.0_rXX/"]
    
    AndroidPkg["android/"]
    ComPkg["com/"]
    
    Interface1["IActivityManager.struct"]
    Interface2["IWindowManager.struct"]
    Interface3["IGraphicBufferSource.struct"]
    
    Root --> V9
    Root --> V10
    Root --> V11
    V10 --> AndroidPkg
    V10 --> ComPkg
    AndroidPkg --> Interface1
    AndroidPkg --> Interface2
    AndroidPkg --> Interface3
```

### Naming Convention

The directory name must match the AOSP source tag format:

- **Pattern**: `android-<major>.<minor>.<patch>_r<release>`
- **Example**: `android-10.0.0_r47`
- **Source**: AOSP tag from [Android Source Code Tags](https://source.android.com/docs/setup/about/build-numbers#source-code-tags-and-builds)

Package directories mirror the Java package structure:
- `android/` for `android.*` packages
- `com/google/android/` for `com.google.android.*` packages
- Interface files use `.struct` extension

The version string in [binder_trace/overrides.py:22]() must be updated to match the structure set version being used:

```python
ANDROID_VERSION = "android-11.0.0_r25"
```

**Sources:** [STRUCTURES.md:30-31](), [binder_trace/binder_trace/overrides.py:22]()

---

## Extracting Structures from AOSP

The structure extraction process requires access to AOSP source code and a structure generator tool.

```mermaid
flowchart LR
    subgraph AOSP["AOSP Source Tree"]
        Tag["Check out tag<br/>android-X.X.X_rXX"]
        AIDL["AIDL Files<br/>frameworks/base/core/java/"]
        Parcel["Parcelable Classes<br/>*.java files"]
    end
    
    subgraph Generator["Structure Generator"]
        Parse["Parse AIDL<br/>Extract method signatures"]
        Number["Assign method codes<br/>Based on definition order"]
        JSON["Generate .struct files"]
    end
    
    subgraph Output["Structure Set"]
        StructDir["structs/android-X.X.X_rXX/"]
        StructFiles["*.struct files"]
    end
    
    Tag --> AIDL
    Tag --> Parcel
    AIDL --> Parse
    Parcel --> Parse
    Parse --> Number
    Number --> JSON
    JSON --> StructDir
    StructDir --> StructFiles
```

### Structure Generation Workflow

1. **Obtain AOSP Source**
   - Identify the correct tag from [AOSP Build Numbers](https://source.android.com/docs/setup/about/build-numbers)
   - Check out the specific tag: `repo init -u https://android.googlesource.com/platform/manifest -b android-10.0.0_r47`

2. **Extract Interface Definitions**
   - Locate AIDL files in `frameworks/base/core/java/android/`
   - Parse method signatures and data types
   - Assign method codes based on declaration order (0-indexed)

3. **Generate Structure Files**
   - Use the `java-aidl-generator` producer (as noted in [android-10.0.0_r47/android/IGraphicBufferSource.struct:97]())
   - Output JSON files following the schema defined above
   - Organize by package structure

4. **Handle Parcelable Types**
   - Standard types use built-in parse functions
   - Complex types may require override handlers (see next section)

### Manual Structure Creation

For small modifications or missing interfaces, you can manually create .struct files:

1. Find the AIDL definition in AOSP source
2. Create JSON following the schema
3. Assign method codes sequentially starting from 1 (code 0 is reserved)
4. Map parameter types to appropriate parse functions
5. Add `__exception` to `out` array for methods that can throw

**Sources:** [STRUCTURES.md:30-31](), [binder_trace/binder_trace/structs/android-10.0.0_r47/android/IGraphicBufferSource.struct:97]()

---

## Creating Override Handlers

Some Parcelable types have complex serialization logic that cannot be described in .struct files. These require custom parsing functions in the override system.

```mermaid
graph TB
    subgraph ParsingFlow["Parcel Parsing Flow"]
        Encounter["ParcelParser encounters<br/>Parcelable type"]
        Check["parcelableHasOverride()<br/>Check if override exists"]
        Decision{Override<br/>Exists?}
        Override["parcelableOverride()<br/>Call custom handler"]
        Generic["readParcelable()<br/>Use .struct definition"]
    end
    
    subgraph OverrideFile["overrides.py"]
        List["OVERRIDE_LIST<br/>Registered types"]
        Handler1["parseUri()"]
        Handler2["parseIntentFilter()"]
        Handler3["parseBitmap()"]
        HandlerN["parseCustomType()"]
    end
    
    Encounter --> Check
    Check --> Decision
    Decision -->|Yes| Override
    Decision -->|No| Generic
    Override --> Handler1
    Override --> Handler2
    Override --> Handler3
    Override --> HandlerN
    List -.->|lookup| Override
```

### When to Add Override Handlers

Override handlers are required when:

- Parcelable has conditional fields based on runtime values
- Serialization format varies by Android version
- Type uses native structures (e.g., file descriptors, bitmaps)
- Parcelable contains dynamically-typed nested data

Examples from [binder_trace/overrides.py:31-52]():
- `android.net.Uri` - Different subtypes based on URI scheme
- `android.graphics.Bitmap` - Binary blob with size calculation
- `android.content.IntentFilter` - Conditional field presence
- `CharSequence` - Variable span types

### Override Implementation Pattern

1. **Register the Type**

Add the fully-qualified class name to the override list in [binder_trace/overrides.py:31-52]():

```python
def parcelableHasOverride(parcelType: str) -> bool:
    overrides = [
        "android.net.Uri",
        # ... existing overrides
        "com.example.CustomParcelable",  # Add new type
    ]
    return parcelType in overrides
```

2. **Add Handler Function**

Create a parsing function following this signature pattern:

```python
def parseCustomType(parcel: ParcelParser, parent: Field) -> None:
    # Read fields using parcel.parse_field()
    parcel.parse_field("fieldName", "fieldType", parcel.readInt32, parent)
    
    # Handle conditional fields
    flag_field = parcel.parse_field("hasExtra", "bool", parcel.readBool, parent)
    if flag_field.content:
        parcel.parse_field("extraData", "string", parcel.readString8, parent)
```

3. **Register Handler**

Add mapping in [binder_trace/overrides.py:66-92]():

```python
def parcelableOverride(parcel: ParcelParser, parcelType: str, name: str, parent: Field) -> None:
    override_handlers = {
        "android.net.Uri": parseUri,
        # ... existing handlers
        "com.example.CustomParcelable": parseCustomType,
    }
    # ... handler dispatch logic
```

### Complex Override Example: URI Parsing

The URI override demonstrates handling polymorphic types. From [binder_trace/overrides.py:103-117]():

```python
def parseUri(parcel: ParcelParser, parent: Field) -> None:
    code_field = parcel.parse_field("code", "uint32", parcel.readUint32, parent)
    
    if code_field.content == URI_NULL_TYPE_ID:
        pass  # NULL URI
    elif code_field.content == URI_STRING_TYPE_ID:
        parseStringUri(parcel, parent)
    elif code_field.content == URI_OPAQUE_TYPE_ID:
        parseOpaqueUri(parcel, parent)
    elif code_field.content == URI_HIERARCHICAL_TYPE_ID:
        parseHierarchicalUri(parcel, parent)
```

This pattern:
1. Reads a type discriminator field
2. Dispatches to subtype-specific handlers
3. Each subtype handler reads its specific fields

### Version-Specific Override Logic

Override handlers can include version-specific logic. From [binder_trace/overrides.py:139-144]():

```python
def parseStringUri(parcel: ParcelParser, parent: Field) -> None:
    if parcel.android_version > 9:
        parcel.parse_field("uriString", "string", parcel.readString8, parent)
    else:
        parcel.parse_field("uriString", "string", parcel.readString16, parent)
```

The `ParcelParser` instance has an `android_version` property that can be checked for conditional parsing.

**Sources:** [binder_trace/binder_trace/overrides.py:1-727]()

---

## Testing and Validation

After adding structure definitions, validate them using actual device traffic:

```mermaid
graph TD
    subgraph Setup["Test Setup"]
        Device["Target Android Device<br/>Version X.X.X"]
        Install["Install frida-server"]
        App["Run target application"]
    end
    
    subgraph Trace["Trace Execution"]
        Run["binder-trace -a X.X.X"]
        Capture["Capture Binder transactions"]
        Parse["Parse with new structures"]
    end
    
    subgraph Validation["Validation Checks"]
        Names["Method names correct?"]
        Params["Parameters parse correctly?"]
        NoError["No ParseError exceptions?"]
        Values["Values make semantic sense?"]
    end
    
    subgraph Issues["Issue Resolution"]
        CodeMismatch["Method code mismatch<br/>→ Check AIDL definition order"]
        TypeError["Type parsing error<br/>→ Add override handler"]
        MissingField["Missing fields<br/>→ Update .struct file"]
    end
    
    Device --> Install
    Install --> App
    App --> Run
    Run --> Capture
    Capture --> Parse
    Parse --> Names
    Parse --> Params
    Parse --> NoError
    Parse --> Values
    
    Names -.->|Issues| CodeMismatch
    Params -.->|Issues| TypeError
    Values -.->|Issues| MissingField
```

### Validation Checklist

| Check | What to Verify | Common Issues |
|-------|----------------|---------------|
| **Method Names** | Displayed names match actual function calls | Method codes out of order, methods added/removed |
| **Parameter Types** | Arguments parse without errors | Missing override for complex Parcelable |
| **Semantic Validity** | Values make sense in context | Wrong parse function (e.g., readInt32 vs readInt64) |
| **No Parse Errors** | No `ParseError` exceptions in logs | Unexpected data format, version mismatch |
| **Reply Parsing** | Reply data parses correctly | Incorrect `out` parameter definitions |

### Testing Workflow

1. **Run binder-trace with new structure version**
   ```bash
   binder-trace -a 11 -p <target-pid>
   ```

2. **Check parsing logs**
   - Look for `ParseError` exceptions
   - Check logs at `~/.binder_trace/parsing.log`
   - Verify no "No override for X" messages for expected types

3. **Validate common interfaces**
   - Test `IActivityManager` (process management)
   - Test `IWindowManager` (UI operations)
   - Test `IContentProvider` (data access)

4. **Compare with known-good output**
   - If possible, compare against output from official AOSP build

### Debugging Parse Failures

When parsing fails:

1. **Check method code assignment**
   - Verify AIDL method order matches structure file `code` values
   - Count methods starting from 1 (not 0)

2. **Examine raw Parcel data**
   - Look at byte offsets in error messages
   - Check for alignment issues (Parcel data is 4-byte aligned)

3. **Add logging in override handlers**
   - Use `parsing_log.debug()` to trace execution
   - Log field values to verify expectations

4. **Compare with AOSP source**
   - Cross-reference with actual `writeToParcel()` implementation
   - Check for version-specific changes in serialization

**Sources:** [STRUCTURES.md:26-35](), [binder_trace/binder_trace/overrides.py:17](), [binder_trace/binder_trace/parseerror.py]()

---

## Contributing Structure Sets

When contributing new structure definitions to the binder-trace project:

```mermaid
flowchart TD
    subgraph Prepare["Preparation"]
        Tag["Identify AOSP tag<br/>from source.android.com"]
        Generate["Generate structure files"]
        Override["Add required overrides"]
        Test["Test on target device"]
    end
    
    subgraph Organize["Organization"]
        DirName["Create version directory<br/>android-X.X.X_rXX/"]
        Package["Organize by package<br/>android/, com/, etc."]
        Update["Update ANDROID_VERSION<br/>in overrides.py"]
    end
    
    subgraph Submit["Submission"]
        Issue["Open GitHub issue<br/>Reference AOSP tag"]
        PR["Submit pull request<br/>Include test results"]
        Doc["Document known issues"]
    end
    
    Tag --> Generate
    Generate --> Override
    Override --> Test
    Test --> DirName
    DirName --> Package
    Package --> Update
    Update --> Issue
    Issue --> PR
    PR --> Doc
```

### Submission Guidelines

1. **Issue First**
   - Open an issue referencing the AOSP tag from [source.android.com](https://source.android.com/docs/setup/about/build-numbers)
   - Mention device/emulator tested
   - Note any custom ROM modifications

2. **Pull Request Requirements**
   - Place structures in `binder_trace/structs/android-X.X.X_rXX/`
   - Update `ANDROID_VERSION` in [binder_trace/overrides.py:22]()
   - Include override handlers if needed
   - Document testing results

3. **Documentation**
   - Note interfaces with known parsing issues
   - Document version-specific quirks
   - List untested interfaces

4. **Compatibility Notes**
   - As stated in [STRUCTURES.md:35](), 100% accuracy is not achievable
   - Document which interfaces are critical vs. best-effort
   - Note vendor-specific modifications if known

### Community Requests

Users can request structure generation by providing the AOSP tag. From [STRUCTURES.md:30-31]():

> If you know what version of AOSP you're device is based on (or close to) you can raise a ticket and we'll try to generate structures for that version. What we'd need is the tag you're interested in from the list of AOSP tags and builds.

When requesting:
- Provide specific AOSP tag
- Mention device/ROM details
- Note critical interfaces needed

**Sources:** [STRUCTURES.md:28-35](), [binder_trace/binder_trace/overrides.py:22]()

---

# Page: Supporting Components

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/constants.py](binder_trace/binder_trace/constants.py)
- [binder_trace/binder_trace/loggers.py](binder_trace/binder_trace/loggers.py)
- [binder_trace/binder_trace/parseerror.py](binder_trace/binder_trace/parseerror.py)

</details>



## Purpose and Scope

This document provides an overview of the auxiliary systems that support binder-trace's core functionality: the constants system, error handling mechanism, and logging infrastructure. These components provide foundational services used throughout the parsing pipeline, from Binder constant definitions to error reporting and debugging capabilities.

For detailed information about specific supporting systems, see:
- Constants and their values: [Constants](#7.1)
- Error handling and ParseError: [Error Handling](#7.2)  
- Logging configuration and usage: [Logging System](#7.3)

For information about the core parsing components that use these supporting systems, see [Core Components](#5).

## Overview of Supporting Systems

binder-trace relies on three key supporting components that operate across the entire system:

| Component | Purpose | Primary Usage |
|-----------|---------|---------------|
| **Constants** | Define Android Binder protocol values, parcel data types, and error codes | Referenced during parcel deserialization to interpret raw bytes |
| **ParseError** | Custom exception for capturing parsing failures with context | Raised when deserialization encounters invalid or unexpected data |
| **Logging** | Dual logging system for general events and parsing-specific errors | Debug output and persistent error tracking |

These systems are designed to be lightweight and focused, providing specific functionality without imposing architectural constraints on the core components.

**Sources:** [binder_trace/binder_trace/constants.py:1-111](), [binder_trace/binder_trace/parseerror.py:1-20](), [binder_trace/binder_trace/loggers.py:1-32]()

## Architecture Integration

The following diagram shows how supporting components integrate with the core parsing pipeline:

**Integration of Supporting Components with Core Architecture**

```mermaid
graph TB
    subgraph "Parsing Pipeline"
        OnMessage["parsing.on_message"]
        ParcelParser["ParcelParser"]
        StructStore["StructureStore"]
        Override["Override Handlers"]
    end
    
    subgraph "Supporting Components"
        Constants["constants.py<br/>VAL_*, EX_*, BlobType, SpanType"]
        ParseError["ParseError Exception"]
        Loggers["loggers.py<br/>LOG, PARSING_LOG"]
    end
    
    subgraph "Output & Debug"
        BlockQueue["Block Queue"]
        LogFiles["Log Files<br/>binder_trace-log.txt<br/>binder_trace-parse-log.txt"]
    end
    
    ParcelParser -->|"reads type codes"| Constants
    ParcelParser -->|"interprets errors"| Constants
    Override -->|"uses SpanType, BlobType"| Constants
    
    ParcelParser -->|"raises on failure"| ParseError
    Override -->|"raises on failure"| ParseError
    StructStore -->|"raises on missing def"| ParseError
    
    OnMessage -->|"logs exceptions"| Loggers
    ParcelParser -->|"logs debug info"| Loggers
    ParseError -->|"captured by"| Loggers
    
    OnMessage -->|"success"| BlockQueue
    Loggers -->|"writes"| LogFiles
    
    Constants -.->|"defines protocol"| ParcelParser
```

This architecture demonstrates separation of concerns: constants define the protocol, ParseError provides structured error reporting, and loggers capture runtime behavior. The core parsing components depend on these systems but remain independent of their implementation details.

**Sources:** [binder_trace/binder_trace/constants.py:1-111](), [binder_trace/binder_trace/parseerror.py:1-20](), [binder_trace/binder_trace/loggers.py:1-32]()

## Constants System Overview

The constants system ([binder_trace/binder_trace/constants.py]()) defines the Android Binder protocol values used throughout the parsing pipeline. These constants are organized into several categories:

### Constant Categories

| Category | Symbol Prefix | Usage |
|----------|---------------|-------|
| **Exception Codes** | `EX_*` | Identify error types in Binder replies |
| **Parcel Value Types** | `VAL_*` | Specify data type tags for typed values |
| **Bundle Magic Numbers** | `BUNDLE_MAGIC*` | Validate Bundle headers |
| **URI Type Identifiers** | `URI_*_TYPE_ID` | Distinguish URI encoding schemes |
| **Blob Types** | `BlobType.*` | Specify memory storage method for blobs |
| **Span Types** | `SpanType.*` | Identify CharSequence span classes |

### Exception Codes

The exception code constants ([binder_trace/binder_trace/constants.py:3-15]()) define special error values that appear at the start of Binder reply parcels:

```
EX_HAS_NOTED_APPOPS_REPLY_HEADER = -127
EX_HAS_STRICTMODE_REPLY_HEADER = -128
EX_TRANSACTION_FAILED = -129

EX_SECURITY = -1
EX_BAD_PARCELABLE = -2
EX_ILLEGAL_ARGUMENT = -3
...
```

These values allow `ParcelParser` to detect and interpret error responses before attempting full deserialization.

### Value Type Tags

The `VAL_*` constants ([binder_trace/binder_trace/constants.py:17-50]()) map integer type tags to Android's `Parcel.writeValue()` type system. For example:

- `VAL_STRING = 0`: String value
- `VAL_INTEGER = 1`: 32-bit integer
- `VAL_PARCELABLE = 4`: Complex Parcelable object
- `VAL_IBINDER = 15`: Binder reference

These constants are critical for `ParcelParser.readValue()` to correctly interpret typed data.

### Class-Based Constants

Two classes provide namespaced constant groups:

- **`BlobType`** ([binder_trace/binder_trace/constants.py:61-70]()): Defines blob storage methods. Only `BLOB_INPLACE = 0` is supported, as ashmem access is unavailable from the host.

- **`SpanType`** ([binder_trace/binder_trace/constants.py:73-110]()): Enumerates 29 CharSequence span types from `ALIGNMENT_SPAN = 1` to `ACCESSIBILITY_REPLACEMENT_SPAN = 29`. These map to Android's text styling framework.

For complete constant definitions and usage examples, see [Constants](#7.1).

**Sources:** [binder_trace/binder_trace/constants.py:1-111]()

## Error Handling Overview

The `ParseError` exception ([binder_trace/binder_trace/parseerror.py]()) provides structured error reporting when parcel deserialization fails. This custom exception class wraps parsing failures with contextual information about the parcel state.

### ParseError Structure

**ParseError Class Definition Flow**

```mermaid
graph LR
    Exception["Exception<br/>(built-in)"]
    ParseError["ParseError"]
    Init["__init__(message: str)"]
    Reduce["__reduce__()"]
    
    Exception --> ParseError
    ParseError --> Init
    ParseError --> Reduce
    
    Init -->|"stores"| Message["self.message: str"]
    Reduce -->|"enables"| Pickle["Pickle serialization"]
```

The class is intentionally minimal ([binder_trace/binder_trace/parseerror.py:4-19]()):

- **Constructor**: Accepts a single `message` string containing error details
- **`__reduce__`**: Enables pickling for multiprocess scenarios
- **No stack trace manipulation**: Relies on Python's default exception handling

### Usage in Parsing Pipeline

`ParseError` is raised in three primary contexts:

1. **ParcelParser failures**: When byte sequences don't match expected structure definitions
2. **StructureStore lookup failures**: When interface or type definitions are missing
3. **Override handler failures**: When custom parsing logic encounters invalid data

The error propagates up to `parsing.on_message()`, which logs it and continues processing subsequent messages rather than crashing.

### Error Message Format

While `ParseError` itself only stores a message string, the calling code typically includes:
- Current parcel offset and remaining bytes
- Expected vs. actual structure type
- Interface name and method being parsed
- Android version context

For detailed error handling patterns and logging integration, see [Error Handling](#7.2).

**Sources:** [binder_trace/binder_trace/parseerror.py:1-20]()

## Logging Infrastructure Overview

The logging system ([binder_trace/binder_trace/loggers.py]()) provides two separate logging channels optimized for different purposes:

### Dual Logger Architecture

**Logging System Configuration**

```mermaid
graph TB
    Configure["loggers.configure()"]
    
    subgraph "General Logger"
        LOG["LOG = 'log'"]
        LogHandler["RotatingFileHandler<br/>binder_trace-log.txt"]
        LogFormatter["Formatter<br/>timestamp + level + message"]
        LogLevel["DEBUG level"]
    end
    
    subgraph "Parsing Logger"
        PARSING_LOG["PARSING_LOG = 'parsing_log'"]
        ParseHandler["RotatingFileHandler<br/>binder_trace-parse-log.txt"]
        ParseFormatter["Formatter<br/>timestamp + level + message"]
        ParseLevel["INFO level"]
    end
    
    subgraph "Log Files"
        GeneralLog["binder_trace-log.txt<br/>max 1MB, 5 backups"]
        ParseLog["binder_trace-parse-log.txt<br/>max 1MB, 5 backups"]
    end
    
    Configure --> LOG
    Configure --> PARSING_LOG
    
    LOG --> LogFormatter
    LOG --> LogHandler
    LOG --> LogLevel
    LogHandler -->|"writes to"| GeneralLog
    
    PARSING_LOG --> ParseFormatter
    PARSING_LOG --> ParseHandler
    PARSING_LOG --> ParseLevel
    ParseHandler -->|"writes to"| ParseLog
```

### Logger Specifications

| Logger | Name Constant | File | Level | Purpose |
|--------|---------------|------|-------|---------|
| General | `LOG` | `binder_trace-log.txt` | `DEBUG` | System events, initialization, Frida messages |
| Parsing | `PARSING_LOG` | `binder_trace-parse-log.txt` | `INFO` | Parse failures, structure mismatches, data errors |

Both loggers use `RotatingFileHandler` with:
- Maximum file size: 1 MB
- Backup count: 5 (keeps 6 total files)
- Log rotation: Automatic when size limit reached
- `propagate = False`: Prevents duplicate console output

### Configuration Function

The `configure()` function ([binder_trace/binder_trace/loggers.py:10-31]()) must be called during application initialization to set up both logging channels. It creates the handlers, formatters, and file writers, ensuring logs persist across application runs.

### Logger Access Pattern

Other modules access the loggers via:

```python
import logging
from binder_trace.loggers import LOG, PARSING_LOG

log = logging.getLogger(LOG)
parsing_log = logging.getLogger(PARSING_LOG)
```

This indirect access through `logging.getLogger()` ensures proper logger hierarchy and configuration inheritance.

For detailed logging usage examples and debugging techniques, see [Logging System](#7.3).

**Sources:** [binder_trace/binder_trace/loggers.py:1-32]()

## Common Usage Patterns

The three supporting components frequently work together in error scenarios. The following diagram illustrates a typical parsing failure:

**Error Handling and Logging Flow**

```mermaid
sequenceDiagram
    participant PP as ParcelParser
    participant Const as constants.py
    participant PE as ParseError
    participant Log as loggers.PARSING_LOG
    participant File as parse-log.txt
    
    PP->>Const: Check VAL_* constant
    Const-->>PP: VAL_PARCELABLE (4)
    
    PP->>PP: Attempt readParcelable()
    Note over PP: Structure definition missing<br/>or data corrupted
    
    PP->>PE: raise ParseError(context)
    PE-->>PP: Exception with message
    
    PP->>Log: parsing_log.error(exception)
    Log->>File: Write timestamped entry
    
    Note over File: "2024-01-15 10:23:45: ERROR<br/>Failed to parse IContentProvider.query<br/>at offset 124, expected Parcelable..."
```

This pattern demonstrates:
1. **Constants** define the protocol values being parsed
2. **ParseError** captures the failure with context
3. **Logging** persists the error for debugging

### Integration Points

The supporting components integrate with core systems at these key points:

| Core Component | Uses Constants | Raises ParseError | Uses Logging |
|----------------|----------------|-------------------|--------------|
| `ParcelParser` | `VAL_*`, `EX_*` ✓ | On parse failure ✓ | Debug messages ✓ |
| `parsing.on_message()` | — | Catches exceptions ✓ | Error logging ✓ |
| `StructureStore` | — | Missing definitions ✓ | — |
| `Override handlers` | `BlobType.*`, `SpanType.*` ✓ | Complex type failures ✓ | — |

### Design Principles

These supporting components follow several design principles:

1. **Minimal dependencies**: None of the three components depend on each other
2. **Global accessibility**: Importable from anywhere in the codebase
3. **Stateless operation**: Constants are immutable; loggers are configured once
4. **Failure isolation**: Errors in one component don't cascade to others
5. **Backwards compatibility**: Adding new constants or span types doesn't break existing code

**Sources:** [binder_trace/binder_trace/constants.py:1-111](), [binder_trace/binder_trace/parseerror.py:1-20](), [binder_trace/binder_trace/loggers.py:1-32]()

---

# Page: Constants

# Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/constants.py](binder_trace/binder_trace/constants.py)
- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)

</details>



This page documents the Android Binder constants defined in [binder_trace/binder_trace/constants.py:1-111]() that are used throughout the parsing system. These constants represent error codes, data type identifiers, magic numbers, and other fixed values from the Android Binder subsystem.

For information about how these constants are used during parsing, see [Parcel Deserialization](#5.5). For error handling mechanisms, see [Error Handling](#7.2).

---

## Overview

The constants module provides static definitions extracted from Android's Binder implementation. These values enable the parser to correctly interpret Parcel data structures by identifying data types, handling exceptions, and recognizing special markers in the binary format.

**Sources:** [binder_trace/binder_trace/constants.py:1-111]()

---

## Constant Categories

```mermaid
graph TB
    subgraph "constants.py"
        Exceptions["Exception Codes<br/>(EX_*)"]
        ValueTypes["Parcel Value Types<br/>(VAL_*)"]
        BundleMagic["Bundle Magic Numbers<br/>(BUNDLE_MAGIC*)"]
        URITypes["URI Type IDs<br/>(URI_*_TYPE_ID)"]
        BlobTypeClass["BlobType Class"]
        SpanTypeClass["SpanType Class"]
    end
    
    subgraph "ParcelParser Usage"
        ReadException["readException()"]
        GetValueFunc["_get_value_function()"]
        ReadBundle["readBundle()"]
        ReadBlob["readBlob()"]
        CharSeqOverride["CharSequence Override"]
    end
    
    Exceptions --> ReadException
    ValueTypes --> GetValueFunc
    BundleMagic --> ReadBundle
    BlobTypeClass --> ReadBlob
    SpanTypeClass --> CharSeqOverride
    
    ReadException -.->|raises| ParseError
    GetValueFunc -.->|returns| ParseFunction["Parsing Function"]
```

**Sources:** [binder_trace/binder_trace/constants.py:1-111](), [binder_trace/binder_trace/parcel.py:296-351](), [binder_trace/binder_trace/parcel.py:582-625]()

---

## Exception Codes

Exception codes are negative integer values that indicate error conditions in Binder transactions. These appear in REPLY parcels when a transaction fails.

### Exception Code Reference

| Constant | Value | Description |
|----------|-------|-------------|
| `EX_HAS_NOTED_APPOPS_REPLY_HEADER` | -127 | Reply contains AppOps monitoring data |
| `EX_HAS_STRICTMODE_REPLY_HEADER` | -128 | Reply contains StrictMode policy data |
| `EX_TRANSACTION_FAILED` | -129 | Transaction failed at system level |
| `EX_SECURITY` | -1 | Security exception |
| `EX_BAD_PARCELABLE` | -2 | Malformed Parcelable data |
| `EX_ILLEGAL_ARGUMENT` | -3 | Invalid argument passed |
| `EX_NULL_POINTER` | -4 | Null pointer dereference |
| `EX_ILLEGAL_STATE` | -5 | Invalid object state |
| `EX_NETWORK_MAIN_THREAD` | -6 | Network operation on main thread |
| `EX_UNSUPPORTED_OPERATION` | -7 | Operation not supported |
| `EX_SERVICE_SPECIFIC` | -8 | Service-specific error code follows |
| `EX_PARCELABLE` | -9 | Parcelable exception |

### Exception Parsing Flow

```mermaid
flowchart TD
    Start["readException()"] --> ReadCode["Read exception code<br/>(int32)"]
    ReadCode --> CheckCode{"Exception Code?"}
    
    CheckCode -->|EX_HAS_NOTED_APPOPS_REPLY_HEADER| AppOps["Parse AppOps Header<br/>read_app_op_exception()"]
    CheckCode -->|EX_HAS_STRICTMODE_REPLY_HEADER| StrictMode["Parse StrictMode Header<br/>Read length + bytes"]
    CheckCode -->|EX_SERVICE_SPECIFIC| ServiceErr["Parse Message + Stack<br/>Read exception code"]
    CheckCode -->|Other Non-Zero| GenericErr["Parse Message + Stack"]
    CheckCode -->|Zero| NoError["No Exception"]
    
    AppOps --> Recurse["Recursively call<br/>readException()"]
    
    style Start fill:#e1f5ff
    style CheckCode fill:#fff4e1
```

**Usage in Code:**

The `ParcelParser.readException()` method uses these constants to determine how to parse exception data in REPLY parcels:

- [binder_trace/binder_trace/parcel.py:296-351]() - Exception parsing implementation
- [binder_trace/binder_trace/parcel.py:325-332]() - Handling `EX_HAS_NOTED_APPOPS_REPLY_HEADER`
- [binder_trace/binder_trace/parcel.py:333-336]() - Handling `EX_HAS_STRICTMODE_REPLY_HEADER`
- [binder_trace/binder_trace/parcel.py:349-350]() - Handling `EX_SERVICE_SPECIFIC`

**Sources:** [binder_trace/binder_trace/constants.py:3-15](), [binder_trace/binder_trace/parcel.py:296-351]()

---

## Parcel Value Type Codes

Value type codes identify the data type of generic values stored in Parcels. These are used when parsing dynamic types like Bundle values, List elements, and Map values where the type is not known statically.

### Value Type Reference

| Constant | Value | Java Type | Parser Function |
|----------|-------|-----------|-----------------|
| `VAL_NULL` | -1 | null | Returns empty field |
| `VAL_STRING` | 0 | String | `readString16()` |
| `VAL_INTEGER` | 1 | Integer | `readInt32()` |
| `VAL_MAP` | 2 | Map | `readArrayMap()` |
| `VAL_BUNDLE` | 3 | Bundle | `readBundle()` |
| `VAL_PARCELABLE` | 4 | Parcelable | `readDynamicParcelable()` |
| `VAL_SHORT` | 5 | Short | `readInt32()` |
| `VAL_LONG` | 6 | Long | `readInt64()` |
| `VAL_FLOAT` | 7 | Float | `readFloat()` |
| `VAL_DOUBLE` | 8 | Double | `readDouble()` |
| `VAL_BOOLEAN` | 9 | Boolean | `readBool()` |
| `VAL_CHARSEQUENCE` | 10 | CharSequence | `readCharSequence()` |
| `VAL_LIST` | 11 | List | `readList()` |
| `VAL_SPARSEARRAY` | 12 | SparseArray | `readSparseArray()` |
| `VAL_BYTEARRAY` | 13 | byte[] | `readByteVector()` |
| `VAL_STRINGARRAY` | 14 | String[] | `readString16Vector()` |
| `VAL_IBINDER` | 15 | IBinder | `readStrongBinder()` |
| `VAL_PARCELABLEARRAY` | 16 | Parcelable[] | Not fully supported |
| `VAL_OBJECTARRAY` | 17 | Object[] | Not used |
| `VAL_INTARRAY` | 18 | int[] | `readInt32Vector()` |
| `VAL_LONGARRAY` | 19 | long[] | `readInt64Vector()` |
| `VAL_BYTE` | 20 | Byte | `readByte()` |
| `VAL_SERIALIZABLE` | 21 | Serializable | Not used |
| `VAL_SPARSEBOOLEANARRAY` | 22 | SparseBooleanArray | Not used |
| `VAL_BOOLEANARRAY` | 23 | boolean[] | `readBoolVector()` |
| `VAL_CHARSEQUENCEARRAY` | 24 | CharSequence[] | Not used |
| `VAL_PERSISTABLEBUNDLE` | 25 | PersistableBundle | `readBundle()` |
| `VAL_SIZE` | 26 | Size | `readSize()` |
| `VAL_SIZEF` | 27 | SizeF | `readFloatSize()` |
| `VAL_DOUBLEARRAY` | 28 | double[] | `readDoubleVector()` |
| `VAL_CHAR` | 29 | Character | `readChar()` |
| `VAL_SHORTARRAY` | 30 | short[] | `readInt32Vector()` |
| `VAL_CHARARRAY` | 31 | char[] | `readCharVector()` |
| `VAL_FLOATARRAY` | 32 | float[] | `readFloatVector()` |

### Value Type Dispatch

```mermaid
flowchart LR
    ReadValue["readValue()"] --> ReadType["Read value-type<br/>(int32)"]
    ReadType --> Lookup["_get_value_function()"]
    Lookup --> Dict["read_function_lookup<br/>dictionary"]
    Dict --> Function["Return parser<br/>function"]
    Function --> Parse["Parse field with<br/>selected function"]
    
    Dict -.->|VAL_STRING| S["readString16()"]
    Dict -.->|VAL_INTEGER| I["readInt32()"]
    Dict -.->|VAL_BUNDLE| B["readBundle()"]
    Dict -.->|VAL_PARCELABLE| P["readDynamicParcelable()"]
    Dict -.->|"unknown"| U["Return empty lambda"]
    
    style ReadValue fill:#e1f5ff
    style Dict fill:#fff4e1
```

**Usage in Code:**

The `_get_value_function()` method maps value type codes to their corresponding parser functions:

- [binder_trace/binder_trace/parcel.py:582-625]() - Value type dispatch implementation
- [binder_trace/binder_trace/parcel.py:572-580]() - `readValue()` entry point
- [binder_trace/binder_trace/parcel.py:698-713]() - `readArrayMap()` uses `readValue()` for map values
- [binder_trace/binder_trace/parcel.py:643-654]() - `readList()` uses `readValue()` for list elements

**Sources:** [binder_trace/binder_trace/constants.py:17-50](), [binder_trace/binder_trace/parcel.py:572-625]()

---

## Bundle Magic Numbers

Bundle objects in Android have magic number headers that identify their encoding type. These values are checked during parsing to validate Bundle structure.

| Constant | Value (Hex) | ASCII | Description |
|----------|-------------|-------|-------------|
| `BUNDLE_MAGIC` | 0x4C444E42 | "BNDL" | Standard Java Bundle |
| `BUNDLE_MAGIC_NATIVE` | 0x4C444E44 | "BNDN" | Native-encoded Bundle |

**Usage in Code:**

The `readBundle()` method validates these magic numbers:

- [binder_trace/binder_trace/parcel.py:663-683]() - Bundle parsing implementation
- [binder_trace/binder_trace/parcel.py:676-680]() - Magic number validation

```python
# Example validation logic (from parcel.py:676-680)
if magic_field.content not in [
    constants.BUNDLE_MAGIC,
    constants.BUNDLE_MAGIC_NATIVE,
]:
    raise ParseError(f"Error: bad magic number for bundle: {magic_field.content:#x}")
```

**Sources:** [binder_trace/binder_trace/constants.py:52-53](), [binder_trace/binder_trace/parcel.py:663-683]()

---

## URI Type Identifiers

URI type identifiers specify the encoding of URI objects in Parcels.

| Constant | Value | URI Type |
|----------|-------|----------|
| `URI_NULL_TYPE_ID` | 0 | Null URI |
| `URI_STRING_TYPE_ID` | 1 | Simple string URI |
| `URI_OPAQUE_TYPE_ID` | 2 | Opaque URI |
| `URI_HIERARCHICAL_TYPE_ID` | 3 | Hierarchical URI |

**Sources:** [binder_trace/binder_trace/constants.py:55-58]()

---

## BlobType Class

The `BlobType` class defines how Blob data is stored in Parcels. Blobs can be stored inline or in Android Shared Memory (ashmem).

### BlobType Constants

| Constant | Value | Storage Method | Accessibility |
|----------|-------|----------------|---------------|
| `BLOB_INPLACE` | 0 | Stored inline in Parcel | Fully readable |
| `BLOB_ASHMEM_IMMUTABLE` | 1 | Stored in ashmem (read-only) | Not accessible from host |
| `BLOB_ASHMEM_MUTABLE` | 2 | Stored in ashmem (writable) | Not accessible from host |

```mermaid
flowchart TD
    ReadBlob["readBlob(length)"] --> ReadType["Read blob-type<br/>(int32)"]
    ReadType --> Check{"Blob Type?"}
    
    Check -->|BLOB_INPLACE| Inline["Read blob bytes<br/>from Parcel<br/>(length bytes)"]
    Check -->|BLOB_ASHMEM_*| Ashmem["Read file descriptor<br/>(cannot access ashmem<br/>from host)"]
    
    style ReadBlob fill:#e1f5ff
    style Check fill:#fff4e1
    style Ashmem fill:#ffe1e1
```

**Usage in Code:**

The `readBlob()` method uses `BlobType` to determine how to parse blob data:

- [binder_trace/binder_trace/parcel.py:359-385]() - Blob parsing implementation
- [binder_trace/binder_trace/parcel.py:371-377]() - Handling `BLOB_INPLACE`
- [binder_trace/binder_trace/parcel.py:378-385]() - Handling ashmem blobs

**Note:** Ashmem (Android Shared Memory) is not accessible from the host machine where binder-trace runs, so only `BLOB_INPLACE` blobs can be fully parsed.

**Sources:** [binder_trace/binder_trace/constants.py:61-70](), [binder_trace/binder_trace/parcel.py:359-385]()

---

## SpanType Class

The `SpanType` class enumerates the types of text formatting spans that can appear in CharSequence objects. Each span type requires specific parsing logic.

### Span Type Reference

| Constant | Value | Android Class |
|----------|-------|---------------|
| `ALIGNMENT_SPAN` (FIRST_SPAN) | 1 | AlignmentSpan |
| `FOREGROUND_COLOR_SPAN` | 2 | ForegroundColorSpan |
| `RELATIVE_SIZE_SPAN` | 3 | RelativeSizeSpan |
| `SCALE_X_SPAN` | 4 | ScaleXSpan |
| `STRIKETHROUGH_SPAN` | 5 | StrikethroughSpan |
| `UNDERLINE_SPAN` | 6 | UnderlineSpan |
| `STYLE_SPAN` | 7 | StyleSpan |
| `BULLET_SPAN` | 8 | BulletSpan |
| `QUOTE_SPAN` | 9 | QuoteSpan |
| `LEADING_MARGIN_SPAN` | 10 | LeadingMarginSpan |
| `URL_SPAN` | 11 | URLSpan |
| `BACKGROUND_COLOR_SPAN` | 12 | BackgroundColorSpan |
| `TYPEFACE_SPAN` | 13 | TypefaceSpan |
| `SUPERSCRIPT_SPAN` | 14 | SuperscriptSpan |
| `SUBSCRIPT_SPAN` | 15 | SubscriptSpan |
| `ABSOLUTE_SIZE_SPAN` | 16 | AbsoluteSizeSpan |
| `TEXT_APPEARANCE_SPAN` | 17 | TextAppearanceSpan |
| `ANNOTATION` | 18 | Annotation |
| `SUGGESTION_SPAN` | 19 | SuggestionSpan |
| `SPELL_CHECK_SPAN` | 20 | SpellCheckSpan |
| `SUGGESTION_RANGE_SPAN` | 21 | SuggestionRangeSpan |
| `EASY_EDIT_SPAN` | 22 | EasyEditSpan |
| `LOCALE_SPAN` | 23 | LocaleSpan |
| `TTS_SPAN` | 24 | TtsSpan |
| `ACCESSIBILITY_CLICKABLE_SPAN` | 25 | AccessibilityClickableSpan |
| `ACCESSIBILITY_URL_SPAN` | 26 | AccessibilityUrlSpan |
| `LINE_BACKGROUND_SPAN` | 27 | LineBackgroundSpan |
| `LINE_HEIGHT_SPAN` | 28 | LineHeightSpan |
| `ACCESSIBILITY_REPLACEMENT_SPAN` (LAST_SPAN) | 29 | AccessibilityReplacementSpan |

**Usage Note:**

The constants file documentation states: "New span types must be added here and implemented in the override for TextUtils / CharSequence in overrides.py" ([binder_trace/binder_trace/constants.py:77-78]()). This indicates that CharSequence parsing requires custom override logic for each span type.

**Related Components:**

- CharSequence parsing is handled through the override system (see [Override System](#6.2))
- `readCharSequence()` delegates to `readParcelable("android.content.pm.TextUtils")` ([binder_trace/binder_trace/parcel.py:750-755]())

**Sources:** [binder_trace/binder_trace/constants.py:73-110](), [binder_trace/binder_trace/parcel.py:750-755]()

---

## Integration with Parsing System

The constants module integrates with the parsing system at multiple levels:

```mermaid
graph TB
    subgraph "constants.py Module"
        ConstantsFile["constants.py<br/>Static Definitions"]
    end
    
    subgraph "Core Parsing"
        ParcelParser["ParcelParser"]
        ReadException["readException()"]
        GetValueFunc["_get_value_function()"]
        ReadBundle["readBundle()"]
        ReadBlob["readBlob()"]
    end
    
    subgraph "Override System"
        Overrides["overrides.py"]
        CharSeq["CharSequence Override"]
    end
    
    ConstantsFile -->|"EX_* codes"| ReadException
    ConstantsFile -->|"VAL_* codes"| GetValueFunc
    ConstantsFile -->|"BUNDLE_MAGIC*"| ReadBundle
    ConstantsFile -->|"BlobType"| ReadBlob
    ConstantsFile -->|"SpanType"| CharSeq
    
    ReadException -.->|component of| ParcelParser
    GetValueFunc -.->|component of| ParcelParser
    ReadBundle -.->|component of| ParcelParser
    ReadBlob -.->|component of| ParcelParser
    
    CharSeq -.->|uses| ParcelParser
    Overrides -->|contains| CharSeq
    
    style ConstantsFile fill:#fff4e1
    style ParcelParser fill:#ffe1e1
```

### Import Pattern

The constants module is imported in parsing code as:

```python
from binder_trace import constants
```

And accessed with the module prefix:

```python
# Example usage patterns
if code == constants.EX_HAS_NOTED_APPOPS_REPLY_HEADER:
    # Handle AppOps exception
    
value_type = constants.VAL_STRING
if magic == constants.BUNDLE_MAGIC:
    # Valid bundle
    
if blob_type == constants.BlobType.BLOB_INPLACE:
    # Read inline blob
```

**Sources:** [binder_trace/binder_trace/parcel.py:10](), [binder_trace/binder_trace/parcel.py:296-351](), [binder_trace/binder_trace/parcel.py:582-625]()

---

## Summary

The constants module provides essential static definitions that enable correct interpretation of Android Binder Parcels:

- **Exception Codes** identify error conditions in transaction replies
- **Value Type Codes** enable parsing of dynamically-typed data structures
- **Bundle Magic Numbers** validate Bundle object structure
- **URI Type Identifiers** specify URI encoding formats
- **BlobType** determines blob storage location and accessibility
- **SpanType** enumerates CharSequence text formatting span types

These constants are fundamental to the parsing system and are directly extracted from Android's Binder implementation to ensure compatibility.

**Sources:** [binder_trace/binder_trace/constants.py:1-111](), [binder_trace/binder_trace/parcel.py:1-771]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parseerror.py](binder_trace/binder_trace/parseerror.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This document describes the error handling mechanisms in binder-trace, focusing on how parsing errors are detected, raised, reported, and recovered from during Binder parcel deserialization. The system uses a combination of custom exceptions, try-catch blocks, and error storage to ensure that parsing failures are captured without crashing the entire tracing session.

For information about the logging system that records error details, see [Logging System](#7.3). For details on the parsing pipeline where errors occur, see [Parsing Engine](#5.4) and [Parcel Deserialization](#5.5).

---

## ParseError Exception

The system defines a custom exception class `ParseError` that wraps parsing failures with contextual information about the parcel state when the error occurred.

### Exception Definition

The `ParseError` class is defined in [binder_trace/parseerror.py:4-20]():

```python
class ParseError(Exception):
    """
    Parsing Exception.
    
    An exception that wraps another exception, providing more details about 
    the state of the current parcel that caused that exception.
    """
```

| Property | Type | Purpose |
|----------|------|---------|
| `message` | `str` | Human-readable description of the parsing failure |

The exception implements `__reduce__` for proper serialization during exception propagation across module boundaries.

**Sources:** [binder_trace/parseerror.py:1-20]()

---

## Error Detection and Raising

### Detection Points in ParcelParser

The `ParcelParser` class raises `ParseError` at multiple points where parsing invariants are violated or unexpected data is encountered.

```mermaid
graph TD
    subgraph "ParcelParser Error Detection"
        BoundsCheck["_bounds_check()"]
        ReadString["_read_string()"]
        ReadException["readException()"]
        ReadBlob["readBlob()"]
        ReadBundle["readBundle()"]
        ReadVector["_read_vector()"]
        ReadParcelable["_read_parcelable()"]
    end
    
    subgraph "Error Conditions"
        E1["Out of bounds<br/>pos + length > len(data)"]
        E2["Type mismatch<br/>Expected int, got other"]
        E3["Invalid magic number<br/>Bundle magic invalid"]
        E4["Wrong struct type<br/>Not a Parcelable"]
    end
    
    subgraph "ParseError Raised"
        PE["ParseError(message)"]
    end
    
    BoundsCheck --> E1
    ReadString --> E2
    ReadException --> E2
    ReadBlob --> E2
    ReadBundle --> E3
    ReadVector --> E2
    ReadParcelable --> E4
    
    E1 --> PE
    E2 --> PE
    E3 --> PE
    E4 --> PE
```

**Detection Points in ParcelParser**

### Bounds Checking Errors

[binder_trace/parcel.py:211-213]() implements bounds checking to prevent reading beyond the parcel buffer:

```python
def _bounds_check(self, length: int) -> None:
    if self.pos + length > len(self.data):
        raise ParseError(f"Runaway string started at {self.pos:#x}, length {length}")
```

This check is performed before reading variable-length data like strings to prevent buffer overruns.

### Type Validation Errors

Multiple methods validate that parsed fields have expected types before using them:

| Location | Expected Type | Error Condition |
|----------|--------------|-----------------|
| [parcel.py:220-221]() | `int` | String length field is not integer |
| [parcel.py:288-289]() | `int` | App ops count field is not integer |
| [parcel.py:303-304]() | `int` | Exception code field is not integer |
| [parcel.py:341-342]() | `int` | Exception stack size is not integer |
| [parcel.py:366-367]() | `int` | Blob type field is not integer |
| [parcel.py:461-462]() | `int` | Vector length field is not integer |
| [parcel.py:553-554]() | `int` | Generic vector length is not integer |
| [parcel.py:670-671]() | `int` | Bundle size field is not integer |
| [parcel.py:692-693]() | `int` | Array set size is not integer |
| [parcel.py:708-709]() | `int` | Array map size is not integer |
| [parcel.py:722-723]() | `int` | Sparse array size is not integer |

### Magic Number Validation

[binder_trace/parcel.py:676-680]() validates Bundle magic numbers to ensure correct data format:

```python
if magic_field.content not in [
    constants.BUNDLE_MAGIC,
    constants.BUNDLE_MAGIC_NATIVE,
]:
    raise ParseError(f"Error: bad magic number for bundle: {magic_field.content:#x}")
```

### Structural Validation

[binder_trace/parcel.py:414-415]() ensures that parcelable structures have the correct type:

```python
if struct["type"] != "Parcelable":
    raise ParseError(f"{struct['name']} is not a Parcelable")
```

**Sources:** [binder_trace/parcel.py:211-723]()

---

## Detection Points in Parsing Module

The `parsing.py` module raises `ParseError` for higher-level semantic errors during structure interpretation.

### Backreference Resolution Errors

[binder_trace/parsing.py:229-232]() raises errors when conditional parsing cannot resolve field references:

```python
backreference_field = parent.walk_back_to(backreference)

if not backreference_field:
    raise ParseError("Failed to find back reference")
```

[binder_trace/parsing.py:258-264]() performs similar validation for repeated value parsing:

```python
backreference_field = parent_field.walk_back_to(backreference)

if not backreference_field:
    raise ParseError("Failed to find back reference")

if not backreference_field.content:
    raise ParseError(f"Repeated values count field '{backreference}' not found.")
```

### Type Validation for Repeat Counts

[binder_trace/parsing.py:266-267]() validates that repeat count fields contain numeric values:

```python
if not isinstance(backreference_field.content, (str, int)):
    raise ParseError(f"Unexpected repeated value count type: {type(backreference_field.content)}")
```

**Sources:** [binder_trace/parsing.py:229-267]()

---

## Exception Handling Strategy

### Two-Layer Exception Handling

The system implements a two-layer exception handling strategy: specific handling for `FileNotFoundError` (missing structure definitions) and generic handling for all other exceptions.

```mermaid
graph TB
    subgraph "on_message()"
        OnMsg["on_message<br/>Entry Point"]
    end
    
    subgraph "Message Type Routing"
        IsTransact{"type ==<br/>TRANSACT?"}
        IsReply{"type ==<br/>REPLY?"}
    end
    
    subgraph "Handler Functions"
        OnMsgIn["on_message_in()"]
        OnMsgOut["on_message_out()"]
    end
    
    subgraph "Inner Try-Catch"
        TryParse1["try:<br/>read_interface_input()"]
        TryParse2["try:<br/>read_interface_output()"]
        CatchFNF1["except FileNotFoundError:<br/>block.unsupported_call = True"]
        CatchEx1["except Exception:<br/>block.errors = e<br/>parsing_log.error()"]
        CatchFNF2["except FileNotFoundError:<br/>block.unsupported_call = True"]
        CatchEx2["except Exception:<br/>block.errors = e<br/>parsing_log.error()"]
    end
    
    subgraph "Outer Try-Catch"
        CatchFNFOuter1["except FileNotFoundError:<br/>block = None"]
        CatchFNFOuter2["except FileNotFoundError:<br/>block = None"]
    end
    
    OnMsg --> IsTransact
    IsTransact -->|Yes| OnMsgIn
    IsTransact -->|No| IsReply
    IsReply -->|Yes| OnMsgOut
    
    OnMsgIn --> TryParse1
    TryParse1 --> CatchFNF1
    TryParse1 --> CatchEx1
    OnMsgIn --> CatchFNFOuter1
    
    OnMsgOut --> TryParse2
    TryParse2 --> CatchFNF2
    TryParse2 --> CatchEx2
    OnMsgOut --> CatchFNFOuter2
```

**Exception Handling Layers**

### Outer Layer: Interface Structure Lookup

The outer try-catch blocks in [parsing.py:76-109]() and [parsing.py:112-156]() handle `FileNotFoundError` exceptions that occur when attempting to load structure definitions for unknown interfaces:

**on_message_out:**
```python
try:
    interface = struct_store.get_interface(descriptor)
    call = get_call(interface, code)
    # ... create block and parse ...
except FileNotFoundError as e:
    block = None
    parsing_log.debug(e)
    parsing_log.debug(traceback.format_exc())
```

**on_message_in:**
```python
try:
    token = parcel.parse_field("interface-token", "", parcel.read_interface_token)
    descriptor = next(field.content[1].content for field in token.content if field.name == "Token Descriptor")
    interface = struct_store.get_interface(descriptor)
    # ... create block and parse ...
except FileNotFoundError as e:
    block = None
    parsing_log.debug(e)
    parsing_log.debug(traceback.format_exc())
```

When an interface cannot be found, the function returns `None`, indicating that the block cannot be parsed.

### Inner Layer: Parsing Execution

The inner try-catch blocks handle exceptions during actual parsing execution:

**on_message_out ([parsing.py:90-98]()):**
```python
try:
    read_interface_output(call, parcel, root_field)
except FileNotFoundError as e:
    block.errors = e
    block.unsupported_call = True
except Exception as e:
    block.errors = e
    parsing_log.error(e)
    parsing_log.error(traceback.format_exc())
```

**on_message_in ([parsing.py:141-149]()):**
```python
try:
    read_interface_input(call, parcel, root_field)
except FileNotFoundError as e:
    block.errors = e
    block.unsupported_call = True
except Exception as e:
    block.errors = e
    parsing_log.error(e)
    parsing_log.error(traceback.format_exc())
```

| Exception Type | Handling | Block Returned? | Error State |
|----------------|----------|-----------------|-------------|
| `FileNotFoundError` (outer) | Log at debug level | No (`None`) | Not applicable |
| `FileNotFoundError` (inner) | Set `unsupported_call` flag | Yes | Stored in `block.errors` |
| Generic `Exception` | Log at error level | Yes | Stored in `block.errors` |
| `ParseError` | Caught by generic handler | Yes | Stored in `block.errors` |

**Sources:** [binder_trace/parsing.py:76-156]()

---

## Error Reporting and Storage

### Block Error State

When parsing errors occur, the `Block` object stores error information for later inspection and reporting.

```mermaid
graph LR
    subgraph "Block Object State"
        Block["Block Instance"]
        RootField["root_field:<br/>Field"]
        ErrorsAttr["errors:<br/>Exception | None"]
        UnsupportedFlag["unsupported_call:<br/>bool"]
    end
    
    subgraph "Error Scenarios"
        ParseErr["ParseError<br/>during parsing"]
        FileNotFound["FileNotFoundError<br/>missing structure"]
        GenericErr["Other Exception<br/>unexpected error"]
    end
    
    subgraph "Storage Actions"
        StoreErr["block.errors = e"]
        SetFlag["block.unsupported_call = True"]
        LogErr["parsing_log.error(e)<br/>parsing_log.error(traceback)"]
    end
    
    ParseErr --> StoreErr
    FileNotFound --> StoreErr
    FileNotFound --> SetFlag
    GenericErr --> StoreErr
    
    StoreErr --> ErrorsAttr
    SetFlag --> UnsupportedFlag
    StoreErr --> LogErr
```

**Block Error State Management**

### Error Attributes

The `Block` class (referenced in [parsing.py:80-88]() and [parsing.py:131-139]()) maintains error state through two attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `errors` | `Exception \| None` | Stores the exception object that caused parsing to fail |
| `unsupported_call` | `bool` | Indicates that the call uses an unsupported structure definition |

### Error Assignment

Error information is assigned at the point of exception catching:

**FileNotFoundError (inner layer):**
```python
except FileNotFoundError as e:
    block.errors = e
    block.unsupported_call = True
```

**Generic Exception:**
```python
except Exception as e:
    block.errors = e
    parsing_log.error(e)
    parsing_log.error(traceback.format_exc())
```

The difference is that `FileNotFoundError` sets the `unsupported_call` flag, indicating a known limitation (missing structure definition) rather than an unexpected failure.

**Sources:** [binder_trace/parsing.py:90-98](), [binder_trace/parsing.py:141-149]()

---

## Logging Infrastructure

### Logger Instances

The parsing modules use two separate logger instances for different purposes:

```python
log = logging.getLogger(loggers.LOG)
parsing_log = logging.getLogger(loggers.PARSING_LOG)
```

| Logger | Purpose | Usage Context |
|--------|---------|---------------|
| `log` | General application logging | High-level errors, warnings, and info messages |
| `parsing_log` | Parsing-specific logging | Detailed parsing errors, debug information, traceback |

### Log Levels by Error Type

```mermaid
graph TD
    subgraph "Error Type"
        OuterFNF["FileNotFoundError<br/>(outer layer)"]
        UnknownMsg["Unknown message type"]
        ShortParcel["Unexpectedly short parcel"]
        InnerFNF["FileNotFoundError<br/>(inner layer)"]
        ParseEx["ParseError /<br/>Other Exception"]
        UnsupportedVal["Unsupported value type"]
    end
    
    subgraph "Log Level"
        Debug["DEBUG"]
        Info["INFO"]
        Warning["WARNING"]
        Error["ERROR"]
    end
    
    OuterFNF --> Debug
    ShortParcel --> Debug
    InnerFNF --> Error
    ParseEx --> Error
    UnknownMsg --> Warning
    UnsupportedVal --> Warning
    
    subgraph "Logger Used"
        ParsingLog["parsing_log"]
        MainLog["log"]
    end
    
    Debug --> ParsingLog
    Info --> ParsingLog
    Warning --> ParsingLog
    Warning --> MainLog
    Error --> ParsingLog
```

**Logging Strategy by Error Type**

### Logging Patterns

**FileNotFoundError (outer layer)** - [parsing.py:104-105](), [parsing.py:154-155]():
```python
parsing_log.debug(e)
parsing_log.debug(traceback.format_exc())
```
Logged at debug level because missing structure files are expected for unsupported interfaces.

**Parsing Exceptions** - [parsing.py:97-98](), [parsing.py:148-149]():
```python
parsing_log.error(e)
parsing_log.error(traceback.format_exc())
```
Logged at error level because these represent unexpected parsing failures that should be investigated.

**Unknown message types** - [parsing.py:63]():
```python
log.warn(f"Unknown message block type: {block_metadata['type']}")
```

**Unexpectedly short parcels** - [parsing.py:121]():
```python
log.debug("Unexpectedly short parcel detected")
```

**Unsupported value types** - [parcel.py:623]():
```python
parsing_log.warning(f"Unsupported value type '{value_type:#x}'")
```

**Sources:** [binder_trace/parsing.py:63-156](), [binder_trace/parcel.py:623]()

---

## Recovery Mechanisms

### Graceful Degradation

The error handling system implements graceful degradation, allowing the tracing session to continue even when individual blocks fail to parse.

```mermaid
graph TB
    subgraph "Message Stream"
        Msg1["Message 1"]
        Msg2["Message 2<br/>(fails)"]
        Msg3["Message 3"]
        Msg4["Message 4<br/>(fails)"]
        Msg5["Message 5"]
    end
    
    subgraph "on_message Processing"
        Process1["Parse Success<br/>Return Block"]
        Process2["Parse Failure<br/>Return Block<br/>with errors set"]
        Process3["Parse Success<br/>Return Block"]
        Process4["Parse Failure<br/>Return None"]
        Process5["Parse Success<br/>Return Block"]
    end
    
    subgraph "Block Queue"
        Queue["Block Queue"]
        Block1["Block 1"]
        Block2["Block 2<br/>(with errors)"]
        Block3["Block 3"]
        Skip["(Block 4 skipped)"]
        Block5["Block 5"]
    end
    
    subgraph "TUI Display"
        Display["TUI continues<br/>showing parsed blocks"]
    end
    
    Msg1 --> Process1
    Msg2 --> Process2
    Msg3 --> Process3
    Msg4 --> Process4
    Msg5 --> Process5
    
    Process1 --> Block1
    Process2 --> Block2
    Process3 --> Block3
    Process4 --> Skip
    Process5 --> Block5
    
    Block1 --> Queue
    Block2 --> Queue
    Block3 --> Queue
    Skip -.->|Not added| Queue
    Block5 --> Queue
    
    Queue --> Display
```

**Graceful Degradation Flow**

### Recovery Strategies

**Strategy 1: Return Block with Error State**

When parsing fails after the block is created, the block is returned with its `errors` attribute set:

```python
try:
    read_interface_output(call, parcel, root_field)
except Exception as e:
    block.errors = e
    # block is still returned
```

This allows the TUI to display partial parsing results and indicate that an error occurred.

**Strategy 2: Return None**

When interface lookup fails (outer layer `FileNotFoundError`), the function returns `None`:

```python
except FileNotFoundError as e:
    block = None
    # None is returned, block is not added to queue
```

This prevents attempting to display blocks for completely unsupported interfaces.

**Strategy 3: Skip None Blocks in on_message**

[binder_trace/parsing.py:40-42]() handles `None` data at the entry point:

```python
if data is None:
    # TODO: Work out why data is sometimes None here.
    return None
```

### Early Exit on Exception Parsing

[binder_trace/parsing.py:332-334]() implements early exit when exceptions are detected in reply parcels:

```python
if ("readException" in list(outvar.values())) and parent.content[-1].content[0].content:
    # If an exception occurred then no further parsing should occur
    break
```

When a Binder exception is present in the reply, no further output parameters are read, as they are not included in the parcel.

**Sources:** [binder_trace/parsing.py:40-42](), [binder_trace/parsing.py:90-109](), [binder_trace/parsing.py:141-156](), [binder_trace/parsing.py:332-334]()

---

## Error Handling Flow Summary

```mermaid
flowchart TD
    Start["Frida Message<br/>Received"]
    OnMsg["on_message()"]
    Route["Route by<br/>message type"]
    
    subgraph "Outer Try Block"
        GetInterface["struct_store.get_interface()"]
        GetCall["get_call()"]
        CreateBlock["Create Block<br/>object"]
        
        subgraph "Inner Try Block"
            ParseInput["read_interface_input() /<br/>read_interface_output()"]
            ParseCall["parse() functions"]
            ParcelRead["ParcelParser.read*()"]
            Validate["Validation checks"]
        end
        
        InnerCatch["Inner Catch:<br/>Store in block.errors"]
    end
    
    OuterCatch["Outer Catch:<br/>Return None"]
    Success["Return Block<br/>(with or without errors)"]
    BlockQueue["Add to Block Queue<br/>(if not None)"]
    TUI["TUI Display"]
    
    Start --> OnMsg
    OnMsg --> Route
    Route --> GetInterface
    GetInterface -->|FileNotFoundError| OuterCatch
    GetInterface --> GetCall
    GetCall --> CreateBlock
    CreateBlock --> ParseInput
    ParseInput --> ParseCall
    ParseCall --> ParcelRead
    ParcelRead --> Validate
    Validate -->|ParseError| InnerCatch
    ParseCall -->|FileNotFoundError| InnerCatch
    ParcelRead -->|Exception| InnerCatch
    InnerCatch --> Success
    Validate --> Success
    OuterCatch --> BlockQueue
    Success --> BlockQueue
    BlockQueue --> TUI
```

**Complete Error Handling Flow**

**Sources:** [binder_trace/parsing.py:26-156](), [binder_trace/parcel.py:24-755](), [binder_trace/parseerror.py:4-20]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/.gitignore](binder_trace/.gitignore)
- [binder_trace/binder_trace/loggers.py](binder_trace/binder_trace/loggers.py)

</details>



## Purpose and Scope

This document describes binder-trace's logging infrastructure, which captures runtime events and parsing errors for debugging purposes. The logging system consists of two independent loggers that write to rotating log files on the host machine. For information about parsing errors specifically, see [Error Handling](#7.2). For information about the CLI entry point that initializes the logging system, see [CLI Entry Point](#5.1).

---

## Overview

The logging system provides two separate logging channels to segregate general application events from parsing-specific errors. Both loggers use Python's built-in `logging` module with rotating file handlers to prevent unbounded disk usage.

**Sources:** [binder_trace/binder_trace/loggers.py:1-32]()

---

## Logger Architecture

```mermaid
graph TD
    subgraph "Logger Configuration"
        Configure["configure()"]
        LOG_Const["LOG = 'log'"]
        PARSING_LOG_Const["PARSING_LOG = 'parsing_log'"]
    end
    
    subgraph "General Logger"
        LOG_Logger["logging.getLogger(LOG)"]
        LOG_Formatter["logging.Formatter"]
        LOG_Handler["RotatingFileHandler<br/>binder_trace-log.txt"]
        LOG_File["binder_trace-log.txt<br/>+ 5 backups"]
    end
    
    subgraph "Parsing Logger"
        PARSING_Logger["logging.getLogger(PARSING_LOG)"]
        PARSING_Formatter["logging.Formatter"]
        PARSING_Handler["RotatingFileHandler<br/>binder_trace-parse-log.txt"]
        PARSING_File["binder_trace-parse-log.txt<br/>+ 5 backups"]
    end
    
    Configure --> LOG_Const
    Configure --> PARSING_LOG_Const
    LOG_Const --> LOG_Logger
    PARSING_LOG_Const --> PARSING_Logger
    
    LOG_Logger --> LOG_Formatter
    LOG_Formatter --> LOG_Handler
    LOG_Handler --> LOG_File
    
    PARSING_Logger --> PARSING_Formatter
    PARSING_Formatter --> PARSING_Handler
    PARSING_Handler --> PARSING_File
```

The `configure()` function in [loggers.py:10-31]() initializes both logging channels. Each logger is configured independently with its own formatter, handler, and output file.

**Sources:** [binder_trace/binder_trace/loggers.py:10-31]()

---

## Logger Configuration Details

### General Logger (`LOG`)

| Property | Value | Line Reference |
|----------|-------|----------------|
| Logger Name | `"log"` | [loggers.py:6]() |
| Log Level | `DEBUG` | [loggers.py:17]() |
| File Path | `binder_trace-log.txt` | [loggers.py:13]() |
| Max File Size | 1,000,000 bytes (≈1 MB) | [loggers.py:13]() |
| Backup Count | 5 | [loggers.py:13]() |
| Propagate | `False` | [loggers.py:19]() |
| Format | `"%(asctime)s: %(levelname)s %(message)s"` | [loggers.py:12]() |

The general logger captures all application events at `DEBUG` level and above. This logger is used for general runtime information, warnings, and errors not specific to parsing.

**Sources:** [binder_trace/binder_trace/loggers.py:12-19]()

### Parsing Logger (`PARSING_LOG`)

| Property | Value | Line Reference |
|----------|-------|----------------|
| Logger Name | `"parsing_log"` | [loggers.py:7]() |
| Log Level | `INFO` | [loggers.py:29]() |
| File Path | `binder_trace-parse-log.txt` | [loggers.py:24]() |
| Max File Size | 1,000,000 bytes (≈1 MB) | [loggers.py:24]() |
| Backup Count | 5 | [loggers.py:24]() |
| Propagate | `False` | [loggers.py:31]() |
| Format | `"%(asctime)s: %(levelname)s %(message)s"` | [loggers.py:22]() |

The parsing logger specifically captures errors encountered during Parcel deserialization. It operates at `INFO` level, meaning it captures less verbose output than the general logger.

**Sources:** [binder_trace/binder_trace/loggers.py:22-31]()

---

## Rotating File Handler Behavior

Both loggers use `RotatingFileHandler` with identical rotation parameters:

```mermaid
graph LR
    Current["binder_trace-log.txt<br/>or<br/>binder_trace-parse-log.txt"]
    Backup1["*.txt.1"]
    Backup2["*.txt.2"]
    Backup3["*.txt.3"]
    Backup4["*.txt.4"]
    Backup5["*.txt.5"]
    Deleted["Deleted"]
    
    Current -->|"Reaches 1MB"| Backup1
    Backup1 --> Backup2
    Backup2 --> Backup3
    Backup3 --> Backup4
    Backup4 --> Backup5
    Backup5 --> Deleted
```

When a log file reaches 1 MB in size, the handler rotates it:
1. Current file is renamed to `.txt.1`
2. Previous `.txt.1` becomes `.txt.2`, and so on
3. `.txt.5` (oldest backup) is deleted
4. A new empty log file is created

This rotation scheme ensures a maximum of 6 MB per logger (1 MB active + 5 × 1 MB backups).

**Sources:** [binder_trace/binder_trace/loggers.py:13, 23-24]()

---

## Log File Locations

Log files are written to the current working directory from which binder-trace is executed. The files are explicitly ignored in version control:

| File | Purpose | Git Status |
|------|---------|------------|
| `binder_trace-log.txt` | General application log | Ignored ([.gitignore:41]()) |
| `binder_trace-parse-log.txt` | Parsing error log | Ignored ([.gitignore:42]()) |
| `*.txt.1` through `*.txt.5` | Backup files (both loggers) | Ignored by pattern |

**Sources:** [binder_trace/.gitignore:40-42](), [binder_trace/binder_trace/loggers.py:13, 24]()

---

## Usage in Codebase

```mermaid
graph TD
    Main["__main__.py"]
    Configure["loggers.configure()"]
    LOG_Usage["Various modules<br/>logging.getLogger('log')"]
    PARSING_Usage["Parsing modules<br/>logging.getLogger('parsing_log')"]
    LOG_File["binder_trace-log.txt"]
    PARSING_File["binder_trace-parse-log.txt"]
    
    Main --> Configure
    Configure --> LOG_Usage
    Configure --> PARSING_Usage
    LOG_Usage --> LOG_File
    PARSING_Usage --> PARSING_File
```

The `configure()` function must be called during application initialization, typically from the CLI entry point. After configuration, modules retrieve logger instances by name:

```python
import logging

# For general logging
log = logging.getLogger("log")
log.debug("General debug message")

# For parsing errors
parsing_log = logging.getLogger("parsing_log")
parsing_log.error("Parse error occurred")
```

Both loggers have `propagate=False` ([loggers.py:19, 31]()), which prevents log messages from propagating to the root logger and potentially being duplicated.

**Sources:** [binder_trace/binder_trace/loggers.py:16-19, 28-31]()

---

## Logger Constant Names

The logger names are defined as module-level constants to facilitate consistent access across the codebase:

| Constant | Value | Usage |
|----------|-------|-------|
| `LOG` | `"log"` | General application logging |
| `PARSING_LOG` | `"parsing_log"` | Parsing error logging |

These constants should be imported from `loggers` and used with `logging.getLogger()` rather than hardcoding string literals.

**Sources:** [binder_trace/binder_trace/loggers.py:6-7]()

---

## Debugging with Logs

The dual-logger architecture serves specific debugging purposes:

### General Log (`binder_trace-log.txt`)
- **Purpose:** Captures all application-level events
- **Level:** `DEBUG` - includes verbose diagnostic information
- **Use Cases:**
  - Frida connection issues
  - Process attachment/spawning events
  - Configuration loading
  - General runtime errors

### Parsing Log (`binder_trace-parse-log.txt`)
- **Purpose:** Isolates parsing failures for analysis
- **Level:** `INFO` - focuses on significant events
- **Use Cases:**
  - Structure definition mismatches
  - Unknown Parcelable types
  - Malformed Parcel data
  - Override handler failures

By separating parsing errors into their own log, developers can quickly identify whether issues stem from Frida injection/transport or from Parcel deserialization logic.

**Sources:** [binder_trace/binder_trace/loggers.py:12-31]()

---

## Log Format

Both loggers use the same timestamp-based format:

```
%(asctime)s: %(levelname)s %(message)s
```

Example output:
```
2024-01-15 14:32:18,123: DEBUG Starting Frida injection
2024-01-15 14:32:19,456: ERROR Failed to parse Parcelable: InvalidStruct
2024-01-15 14:32:20,789: INFO Successfully attached to process
```

The format includes:
- **Timestamp:** Full date/time with milliseconds
- **Level:** Log level name (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- **Message:** The logged message content

**Sources:** [binder_trace/binder_trace/loggers.py:12, 22]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [binder_trace/.gitignore](binder_trace/.gitignore)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for contributing to binder-trace. It covers the general contribution process, code quality standards, repository organization, and testing approach. For detailed instructions on specific topics, refer to:

- [Development Environment Setup](#8.1) - Python installation, dependencies, and local setup
- [Code Quality Tools](#8.2) - Linters, formatters, and automated checks
- [Release Process](#8.3) - Publishing releases to PyPI

## Contributing Overview

binder-trace is an open-source project that welcomes contributions. The development workflow follows standard GitHub practices with automated quality checks to maintain code consistency and reliability. All contributions must pass style checks and tests before being merged.

**Key Principles:**
- Python 3.9+ compatibility required
- Automated code formatting with `black`
- Type hints validated by `mypy`
- Import ordering enforced by `isort`
- Multi-version testing via `tox`

Sources: [README.md:14-16]()

## Development Workflow

The standard contribution workflow progresses through local development, automated validation, and peer review before changes are merged into the main branch.

### Contribution Process Flow

```mermaid
flowchart TD
    Start["Fork Repository<br/>on GitHub"]
    Clone["Clone Fork<br/>git clone"]
    Branch["Create Feature Branch<br/>git checkout -b feature-name"]
    Setup["Setup Development Environment<br/>See #8.1"]
    Develop["Make Code Changes"]
    Local["Run Local Checks<br/>black, isort, flake8, mypy"]
    Test["Run Tests<br/>tox -e py39,py310,..."]
    Commit["Commit Changes<br/>git commit"]
    Push["Push to Fork<br/>git push origin feature-name"]
    PR["Open Pull Request<br/>to main repository"]
    CI["Automated CI Checks<br/>.github/workflows/style.yml"]
    Review["Code Review<br/>by maintainers"]
    Merge["Merge to Main"]
    Release["Automated Release<br/>.github/workflows/publish.yml"]
    
    Start --> Clone
    Clone --> Branch
    Branch --> Setup
    Setup --> Develop
    Develop --> Local
    Local -->|"Fixes needed"| Develop
    Local -->|"Pass"| Test
    Test -->|"Failures"| Develop
    Test -->|"Pass"| Commit
    Commit --> Push
    Push --> PR
    PR --> CI
    CI -->|"Failures"| Develop
    CI -->|"Pass"| Review
    Review -->|"Changes requested"| Develop
    Review -->|"Approved"| Merge
    Merge --> Release
```

**Key Steps:**

1. **Fork and Clone**: Create your own fork of the repository and clone it locally
2. **Branch**: Create a feature branch for your changes
3. **Develop**: Make your code changes following project conventions
4. **Local Validation**: Run formatters and linters before committing
5. **Test**: Execute the test suite across supported Python versions
6. **Push and PR**: Push to your fork and open a pull request
7. **CI Validation**: Automated checks run via GitHub Actions
8. **Review**: Maintainers review code and provide feedback
9. **Merge**: Approved changes are merged to main

Sources: [README.md:19-44](), Diagram 4 from architecture overview

## Repository Structure

Understanding the repository organization helps navigate the codebase and identify where different types of changes should be made.

### Directory Organization

```mermaid
graph TD
    Root["Repository Root"]
    BinderTrace["binder_trace/<br/>Main Package"]
    Structs["structs/<br/>Android Definitions"]
    JS["js/<br/>Frida Hooks"]
    GHActions[".github/workflows/<br/>CI/CD Pipelines"]
    Config["Configuration Files<br/>.isort.cfg, .mypy.ini, etc"]
    Tests["Test Files<br/>tox.ini"]
    Docs["Documentation<br/>README.md, STRUCTURES.md"]
    
    Root --> BinderTrace
    Root --> Structs
    Root --> JS
    Root --> GHActions
    Root --> Config
    Root --> Tests
    Root --> Docs
    
    BinderTrace --> MainPy["__main__.py<br/>CLI entry"]
    BinderTrace --> GeneratorPy["generator.py<br/>Frida injector"]
    BinderTrace --> ParsingPy["parsing.py<br/>Message handler"]
    BinderTrace --> ParcelPy["parcel.py<br/>Parcel parser"]
    BinderTrace --> StructsPy["parsedParcel.py<br/>Data structures"]
    BinderTrace --> OverridesPy["overrides.py<br/>Custom parsers"]
    
    Structs --> Android9["android-9.0.0_r1/"]
    Structs --> Android10["android-10.0.0_r1/"]
    Structs --> Android11["android-11.0.0_r1/"]
    Structs --> Android12["android-12.0.0_r1/"]
    Structs --> Android13["android-13.0.0_r1/"]
    Structs --> Android14["android-14.0.0_r1/"]
    
    JS --> InterceptJS["interceptbinder.js<br/>Native hooks"]
    
    GHActions --> StyleYML["style.yml<br/>Quality checks"]
    GHActions --> PublishYML["publish.yml<br/>PyPI publishing"]
```

| Directory/File | Purpose |
|----------------|---------|
| `binder_trace/` | Core Python package containing all parsing and UI logic |
| `binder_trace/__main__.py` | CLI entry point and argument parsing |
| `binder_trace/generator.py` | Frida injection and process attachment |
| `binder_trace/parsing.py` | Message parsing orchestration |
| `binder_trace/parcel.py` | Low-level Parcel deserialization |
| `binder_trace/overrides.py` | Custom Parcelable handlers |
| `binder_trace/js/` | JavaScript hooks for Frida injection |
| `structs/` | Version-specific Android structure definitions |
| `.github/workflows/` | GitHub Actions CI/CD pipeline definitions |
| `tox.ini` | Multi-version Python testing configuration |
| `.isort.cfg`, `.mypy.ini` | Tool-specific configuration files |

Sources: [.gitignore:1-25](), [binder_trace/.gitignore:1-42]()

## Code Quality Standards

binder-trace enforces strict code quality standards through automated tooling. All code must pass these checks before being merged.

### Quality Tool Chain

```mermaid
flowchart LR
    Code["Python Source<br/>Code"]
    
    subgraph "Formatting"
        Isort["isort<br/>Import ordering<br/>.isort.cfg"]
        Black["black<br/>Code formatting<br/>line length: 100"]
    end
    
    subgraph "Linting"
        Flake8["flake8<br/>Style violations<br/>PEP 8 compliance"]
        Mypy["mypy<br/>Type checking<br/>.mypy.ini"]
        Pylint["pylint<br/>Code analysis<br/>Optional"]
    end
    
    subgraph "Testing"
        Tox["tox<br/>Multi-version tests<br/>Python 3.9-3.13"]
    end
    
    subgraph "CI Pipeline"
        StyleYML["style.yml<br/>GitHub Actions<br/>Automated checks"]
    end
    
    Code --> Isort
    Code --> Black
    Code --> Flake8
    Code --> Mypy
    Code --> Pylint
    Code --> Tox
    
    Isort --> StyleYML
    Black --> StyleYML
    Flake8 --> StyleYML
    Mypy --> StyleYML
    Tox --> StyleYML
    
    StyleYML --> Pass["✓ Pass<br/>Ready for review"]
    StyleYML --> Fail["✗ Fail<br/>Fix required"]
```

**Tool Summary:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Automatic code formatting | Line length: 100, enforced |
| `isort` | Import statement ordering | Profile: black, configured in `.isort.cfg` |
| `flake8` | PEP 8 style checking | Standard rules with project-specific ignores |
| `mypy` | Static type checking | Strict mode, configuration in `.mypy.ini` |
| `pylint` | Advanced code analysis | Optional, additional checks |
| `tox` | Multi-version testing | Tests Python 3.9, 3.10, 3.11, 3.12, 3.13 |

All checks run automatically on pull requests via GitHub Actions. See [Code Quality Tools](#8.2) for detailed configuration and usage instructions.

Sources: Diagram 4 from architecture overview, [README.md:14-16]()

## Python Version Support

binder-trace maintains compatibility across multiple Python versions to support diverse development and deployment environments.

**Supported Versions:**
- Python 3.9 (minimum)
- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13 (current)

The `tox` configuration ensures all code changes work correctly across this version range. When contributing, consider compatibility implications of language features and standard library changes.

Sources: [README.md:14-16]()

## Testing Strategy

The project uses `tox` for automated testing across multiple Python versions. Tests ensure that code changes don't break existing functionality and work correctly in all supported environments.

### Test Execution

```mermaid
flowchart TD
    Dev["Developer<br/>Local Machine"]
    ToxIni["tox.ini<br/>Configuration"]
    
    subgraph "Test Environments"
        Py39["py39<br/>Python 3.9"]
        Py310["py310<br/>Python 3.10"]
        Py311["py311<br/>Python 3.11"]
        Py312["py312<br/>Python 3.12"]
        Py313["py313<br/>Python 3.13"]
    end
    
    subgraph "CI Server"
        GHActions["GitHub Actions<br/>style.yml"]
    end
    
    Report["Test Results<br/>Pass/Fail Report"]
    
    Dev -->|"tox"| ToxIni
    ToxIni --> Py39
    ToxIni --> Py310
    ToxIni --> Py311
    ToxIni --> Py312
    ToxIni --> Py313
    
    Py39 --> Report
    Py310 --> Report
    Py311 --> Report
    Py312 --> Report
    Py313 --> Report
    
    GHActions -->|"Runs same checks"| ToxIni
```

**Running Tests Locally:**

Run all test environments:
```bash
tox
```

Run specific Python version:
```bash
tox -e py39
```

Run specific environments:
```bash
tox -e py39,py310,py313
```

Tests execute the same checks that run in CI, so passing tests locally indicates your PR will likely pass automated checks.

Sources: [.gitignore:21-23](), [binder_trace/.gitignore:37-38](), Diagram 4 from architecture overview

## Ignored Files and Artifacts

The `.gitignore` configurations prevent temporary files and build artifacts from being committed to version control.

**Common Ignored Patterns:**

| Pattern | Description |
|---------|-------------|
| `__pycache__/`, `*.pyc`, `*.pyo` | Python bytecode cache files |
| `.venv/`, `venv/` | Virtual environment directories |
| `.tox/` | Tox test environment artifacts |
| `*.egg-info/` | Python package metadata |
| `build/`, `dist/` | Package build output |
| `binder_trace-log*` | Runtime log files |
| `.vscode/` | Editor-specific settings |
| `.tox-info.json` | Tox metadata |

These patterns ensure clean repository state and prevent conflicts from environment-specific files.

Sources: [.gitignore:1-25](), [binder_trace/.gitignore:1-42]()

## CI/CD Pipeline

GitHub Actions automates quality checks and release publishing. Two primary workflows manage the development lifecycle:

### CI Workflow Architecture

```mermaid
flowchart TB
    subgraph "Trigger Events"
        Push["Push to Branch"]
        PR["Pull Request"]
        Tag["Tag Push<br/>v*.*.*"]
    end
    
    subgraph "style.yml Workflow"
        Checkout1["Checkout Code"]
        Setup1["Setup Python"]
        InstallDeps["Install Dependencies"]
        RunIsort["Run isort"]
        RunBlack["Run black"]
        RunFlake8["Run flake8"]
        RunMypy["Run mypy"]
        RunTox["Run tox<br/>py39-py313"]
    end
    
    subgraph "publish.yml Workflow"
        Checkout2["Checkout Code"]
        Setup2["Setup Python"]
        BuildWheel["Build Wheel<br/>setup.py bdist_wheel"]
        PublishPyPI["Publish to PyPI<br/>Trusted Publishing"]
        CreateRelease["Create GitHub Release<br/>Upload Artifact"]
    end
    
    Push --> Checkout1
    PR --> Checkout1
    Checkout1 --> Setup1
    Setup1 --> InstallDeps
    InstallDeps --> RunIsort
    RunIsort --> RunBlack
    RunBlack --> RunFlake8
    RunFlake8 --> RunMypy
    RunMypy --> RunTox
    
    Tag --> Checkout2
    Checkout2 --> Setup2
    Setup2 --> BuildWheel
    BuildWheel --> PublishPyPI
    BuildWheel --> CreateRelease
    
    RunTox --> PassFail{"All Checks<br/>Pass?"}
    PassFail -->|"Yes"| MergeReady["✓ Ready to Merge"]
    PassFail -->|"No"| FixRequired["✗ Fix Required"]
```

**Workflow Files:**

- `.github/workflows/style.yml` - Runs on every push and PR, validates code quality
- `.github/workflows/publish.yml` - Runs on version tags, publishes to PyPI

The CI pipeline ensures all merged code meets quality standards and releases are automatically published. See [Release Process](#8.3) for details on creating releases.

Sources: Diagram 4 from architecture overview

## Development Best Practices

Follow these guidelines when contributing to binder-trace:

### Code Style
- Run `black` and `isort` before committing
- Use type hints for function parameters and return values
- Follow PEP 8 conventions (enforced by `flake8`)
- Keep lines under 100 characters

### Structure Definitions
- Android version-specific structures live in `structs/android-X.X.X_rXX/`
- Each version requires separate structure files
- See [Adding Structure Support](#6.4) for adding new Android versions

### Override Handlers
- Complex Parcelable types may require custom parsing logic
- Place custom handlers in `binder_trace/overrides.py`
- See [Override System](#6.2) for implementation patterns

### Commit Messages
- Use clear, descriptive commit messages
- Reference issue numbers when applicable
- Keep commits focused on single logical changes

### Pull Requests
- Provide clear description of changes
- Reference related issues
- Ensure all CI checks pass before requesting review
- Respond to review feedback promptly

Sources: [README.md:14-16]()

## Next Steps

To start contributing:

1. See [Development Environment Setup](#8.1) for local setup instructions
2. Review [Code Quality Tools](#8.2) for detailed tool configuration
3. Understand the [Release Process](#8.3) if you're a maintainer

For architecture and implementation details, refer to:
- [Architecture Overview](#4) - System design and component interaction
- [Core Components](#5) - Implementation of major subsystems
- [Structure Definition System](#6) - Android version compatibility

Sources: README.md, architecture diagrams

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [binder_trace/.gitignore](binder_trace/.gitignore)

</details>



This page guides developers through setting up a local environment for contributing to binder-trace. It covers repository cloning, Python version requirements, virtual environment configuration, and dependency installation. For information about code quality tools and linting configuration, see [Code Quality Tools](#8.2). For release and publishing workflows, see [Release Process](#8.3).

---

## Prerequisites

### Python Version Requirements

binder-trace requires **Python 3.9 or higher**. The project is continuously tested against multiple Python versions to ensure broad compatibility.

| Python Version | Support Status | Test Environment |
|---------------|----------------|------------------|
| 3.9           | ✓ Supported    | `tox` + GitHub Actions |
| 3.10          | ✓ Supported    | `tox` + GitHub Actions |
| 3.11          | ✓ Supported    | `tox` + GitHub Actions |
| 3.12          | ✓ Supported    | `tox` + GitHub Actions |
| 3.13 (beta)   | ✓ Supported    | `tox` + GitHub Actions |

The test matrix is defined in [.github/workflows/style.yml:69-71](), which runs the full test suite across all supported versions on every push.

**Sources**: [README.md:14-16](), [.github/workflows/style.yml:69-78]()

---

## Repository Setup

### Cloning the Repository

```bash
git clone https://github.com/foundryzero/binder-trace.git
cd binder-trace
```

### Repository Structure

```mermaid
graph TB
    subgraph "Repository Root"
        GH[".github/workflows/<br/>CI/CD definitions"]
        BT["binder_trace/<br/>main package"]
        Root["Root configs<br/>.gitignore, README.md"]
    end
    
    subgraph "binder_trace/ Package"
        Main["__main__.py<br/>CLI entry point"]
        Core["Core modules<br/>generator.py, parsing.py, parcel.py"]
        Structs["structs/<br/>Android version definitions"]
        JS["js/interceptbinder.js<br/>Frida hook script"]
        Overrides["overrides.py<br/>override_*.py"]
        Config["config.json<br/>default configuration"]
        Ignore["binder_trace/.gitignore<br/>package-specific"]
    end
    
    Root --> GH
    Root --> BT
    BT --> Main
    BT --> Core
    BT --> Structs
    BT --> JS
    BT --> Overrides
    BT --> Config
    BT --> Ignore
```

**Repository Structure Diagram**: Shows the organization of the binder-trace repository for development purposes

**Sources**: [.gitignore:1-25](), [binder_trace/.gitignore:1-42]()

---

## Virtual Environment Configuration

### Creating a Virtual Environment

A virtual environment isolates binder-trace dependencies from your system Python installation. The repository `.gitignore` files are configured to exclude common virtual environment directories.

```bash
# Navigate to repository root
cd binder-trace

# Create virtual environment
python3 -m venv .venv

# Activate (Linux/macOS)
source .venv/bin/activate

# Activate (Windows)
.venv\Scripts\activate
```

### Excluded Directories

The following virtual environment directories are automatically excluded from version control:

| Directory Pattern | Purpose | Source |
|------------------|---------|--------|
| `.venv/`         | Primary virtual environment location | [.gitignore:14]() |
| `venv/`          | Alternative naming convention | [.gitignore:15]() |
| `.wvenv/`        | Alternative naming convention | [binder_trace/.gitignore:29]() |
| `env/`, `ENV/`   | Generic environment directories | [binder_trace/.gitignore:30-31]() |
| `*.egg-info/`    | Package build artifacts | [.gitignore:25]() |

**Sources**: [.gitignore:14-25](), [binder_trace/.gitignore:26-35]()

---

## Dependency Installation

### Development Workflow Diagram

```mermaid
graph LR
    subgraph "Development Setup"
        Clone["git clone<br/>repository"]
        Venv["python3 -m venv .venv"]
        Activate["source .venv/bin/activate"]
        InstallDev["pip install -e .<br/>editable mode"]
    end
    
    subgraph "Development Dependencies"
        Tox["tox<br/>multi-version testing"]
        Frida["frida<br/>instrumentation framework"]
        Textual["textual<br/>TUI framework"]
        Core["Core dependencies<br/>from setup.py"]
    end
    
    subgraph "Verification"
        RunCLI["binder-trace --help"]
        RunTests["tox"]
        Verify["Development ready"]
    end
    
    Clone --> Venv
    Venv --> Activate
    Activate --> InstallDev
    InstallDev --> Tox
    InstallDev --> Frida
    InstallDev --> Textual
    InstallDev --> Core
    Tox --> RunTests
    Frida --> RunCLI
    Textual --> RunCLI
    Core --> RunCLI
    RunTests --> Verify
    RunCLI --> Verify
```

**Development Workflow Diagram**: Shows the sequence of steps to set up a working development environment

### Installing in Editable Mode

For development, install binder-trace in **editable mode** so that code changes are immediately reflected without reinstallation:

```bash
# Ensure virtual environment is activated
pip install --upgrade pip

# Install in editable mode
pip install -e .
```

This creates an editable installation that links to your local source code rather than copying files to `site-packages`.

### Installing Test Dependencies

For running the test suite and code quality checks:

```bash
# Install tox for multi-version testing
pip install tox tox-gh-actions
```

The `tox` configuration runs tests across all supported Python versions locally, mirroring the CI environment defined in [.github/workflows/style.yml:67-84]().

**Sources**: [.github/workflows/style.yml:79-84](), [README.md:28-29]()

---

## Build and Test Artifacts

### Excluded Artifacts

During development and testing, several artifact directories are generated and automatically excluded from version control:

```mermaid
graph TD
    subgraph "Generated Artifacts"
        Cache["__pycache__/<br/>*.pyc, *.pyo"]
        Build["build/<br/>dist/<br/>*.egg-info/"]
        Tox[".tox/<br/>.tox-info.json"]
        Logs["binder_trace-log*<br/>binder_trace-parse-log*"]
    end
    
    subgraph "Gitignore Configuration"
        Root[".gitignore<br/>(repository root)"]
        Package["binder_trace/.gitignore<br/>(package level)"]
    end
    
    Root -.excludes.-> Cache
    Root -.excludes.-> Build
    Root -.excludes.-> Tox
    Root -.excludes.-> Logs
    Package -.excludes.-> Cache
    Package -.excludes.-> Build
    Package -.excludes.-> Tox
    Package -.excludes.-> Logs
```

**Artifact Exclusion Diagram**: Shows build and runtime artifacts excluded from version control

| Artifact Type | Pattern | Purpose | Cleanup |
|--------------|---------|---------|---------|
| Python bytecode | `__pycache__/`, `*.py[cod]` | Compiled Python files | Auto-regenerated |
| Build outputs | `build/`, `dist/`, `*.egg-info/` | Package distribution artifacts | Remove before rebuild |
| Test cache | `.tox/`, `.tox-info.json` | Tox test environment cache | `tox -r` to rebuild |
| Runtime logs | `binder_trace-log*`, `binder_trace-parse-log*` | Application and parsing logs | Safe to delete |
| IDE files | `.vscode/`, `workspace.xml` | Editor-specific files | IDE-managed |

**Sources**: [.gitignore:1-25](), [binder_trace/.gitignore:1-42]()

---

## Verification

### Verifying Installation

After completing the setup, verify the installation:

```bash
# Check binder-trace CLI is available
binder-trace --help

# Verify Frida version (must match frida-server on device)
pip list | grep frida

# Run tox test suite (optional but recommended)
tox
```

### Expected CLI Output

The `binder-trace --help` command should display available arguments as documented in [README.md:47-57]():

```
usage: binder-trace [-h] [-d DEVICE] [-p PID] [-n NAME] 
                    [-a {9,10,11,12,13,14}] [-s STRUCTPATH] 
                    [-c CONFIG] [--spawn]
```

### Test Matrix Verification

Running `tox` executes the full test suite across all supported Python versions. The test environments are configured in `tox.ini` (not shown in provided files) and orchestrated by [.github/workflows/style.yml:67-84]().

The CI pipeline runs the following checks on every push:
- **isort**: Import statement ordering ([.github/workflows/style.yml:6-14]())
- **black**: Code formatting ([.github/workflows/style.yml:25-34]())
- **flake8**: Linting ([.github/workflows/style.yml:35-45]())
- **tox**: Multi-version testing ([.github/workflows/style.yml:67-84]())

**Sources**: [.github/workflows/style.yml:1-85](), [README.md:47-57]()

---

## Development vs Production Modes

### Installation Mode Comparison

| Mode | Installation Command | Use Case | Code Changes |
|------|---------------------|----------|--------------|
| **Development** | `pip install -e .` | Local development, testing changes | Immediately reflected |
| **Production** | `pip install binder-trace` | End-user installation from PyPI | Requires reinstall |

### Development Mode Benefits

When installed in editable mode (`-e` flag):

1. **Immediate code changes**: Modifications to Python source files are active immediately
2. **Structure file updates**: Changes to `structs/android-*` directories are accessible without reinstall
3. **JavaScript hook updates**: Modifications to `js/interceptbinder.js` are loaded on next injection
4. **Config updates**: `config.json` changes can be tested with `-r` (reload) key during runtime

### Production Mode Characteristics

When installed from PyPI (`pip install binder-trace`):

1. **Isolated installation**: Code is copied to `site-packages/`
2. **Versioned release**: Corresponds to a specific Git tag and GitHub Release
3. **No local modifications**: Changes to source require publishing a new version
4. **Standard Python package**: Behaves like any other pip-installed package

**Sources**: [README.md:28-29](), [.github/workflows/style.yml:1-85]()

---

## Next Steps

After completing the development environment setup:

1. **Code Quality**: Configure and run linters and formatters - see [Code Quality Tools](#8.2)
2. **Structure Development**: Add support for new Android versions - see [Adding Structure Support](#6.4)
3. **Testing**: Understand the CI/CD pipeline and release process - see [Release Process](#8.3)
4. **Architecture**: Review the overall system architecture - see [Architecture Overview](#4)

**Sources**: [README.md:1-154](), [.github/workflows/style.yml:1-85]()

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.isort.cfg](.isort.cfg)
- [.mypy.ini](.mypy.ini)
- [.pydocstyle](.pydocstyle)
- [.pylintrc](.pylintrc)

</details>



## Purpose and Scope

This document describes the code quality tools, formatters, and linters used in the binder-trace project. It covers the specific tools configured for the codebase, their configuration settings, how they are integrated into the CI/CD pipeline, and how developers can run them locally.

For information about the development environment setup and dependencies, see [Development Environment Setup](#8.1). For the release and publishing workflow, see [Release Process](#8.3).

---

## Overview

The binder-trace project employs multiple automated code quality tools to maintain consistent code style, catch common errors, and ensure compatibility across Python versions 3.9 through 3.13. These tools are enforced through a GitHub Actions workflow that runs on every push.

### Active Tools

| Tool | Purpose | Configuration File |
|------|---------|-------------------|
| `isort` | Import statement ordering and organization | `.isort.cfg` |
| `black` | Opinionated code formatting | Command-line args in workflow |
| `flake8` | Linting for PEP 8 compliance and common errors | Command-line args in workflow |
| `tox` | Multi-version testing across Python 3.9-3.13 | `tox.ini` (not shown) |

### Disabled Tools

The following tools have configuration files but are currently commented out in the CI workflow:

| Tool | Purpose | Status | Configuration File |
|------|---------|--------|-------------------|
| `mypy` | Static type checking | Disabled | `.mypy.ini` |
| `pylint` | Comprehensive linting | Disabled | `.pylintrc` |
| `pydocstyle` | Docstring style checking | Disabled | `.pydocstyle` |

**Sources:** [.github/workflows/style.yml:1-85](), [.isort.cfg:1-4](), [.mypy.ini:1-8](), [.pylintrc:1-3](), [.pydocstyle:1-3]()

---

## CI/CD Workflow Architecture

The `style.yml` workflow defines four parallel jobs that execute on every push to the repository. Each job runs independently on `ubuntu-latest` runners.

### Workflow Execution Diagram

```mermaid
graph TB
    Push["Git Push Event"]
    
    subgraph "GitHub Actions Workflow"
        subgraph "Check-isort Job"
            I1["Checkout Code"]
            I2["Run isort-action"]
            I3["Verify Import Ordering"]
        end
        
        subgraph "Check-black Job"
            B1["Checkout Code"]
            B2["Run black@stable"]
            B3["Verify Code Formatting"]
        end
        
        subgraph "Check-flake8 Job"
            F1["Checkout Code"]
            F2["Run flake8 Action"]
            F3["Lint Python Files"]
        end
        
        subgraph "Check-tox Job"
            T1["Checkout Code"]
            T2["Setup Python Matrix<br/>3.9, 3.10, 3.11, 3.12, 3.13"]
            T3["Install tox"]
            T4["Run tox Tests"]
        end
        
        subgraph "Commented Out"
            C1["Check-mypy (Disabled)"]
            C2["Check-pydocstyle (Disabled)"]
            C3["Check-pylint (Disabled)"]
        end
    end
    
    Result["Workflow Result:<br/>Pass or Fail"]
    
    Push --> I1
    Push --> B1
    Push --> F1
    Push --> T1
    
    I1 --> I2 --> I3
    B1 --> B2 --> B3
    F1 --> F2 --> F3
    T1 --> T2 --> T3 --> T4
    
    I3 --> Result
    B3 --> Result
    F3 --> Result
    T4 --> Result
    
    C1 -.-> Result
    C2 -.-> Result
    C3 -.-> Result
```

**Sources:** [.github/workflows/style.yml:1-85]()

---

## Tool-Specific Configurations

### isort: Import Statement Organization

The `Check-isort` job verifies that import statements are properly ordered and formatted using the Black-compatible profile.

**Configuration:**

[.isort.cfg:1-4]()
```
line_length = 120
profile = black
```

**Workflow Integration:**

[.github/workflows/style.yml:6-14]()

The job executes `isort` in check-only mode with the following flags:
- `--check-only`: Exit with error if changes would be made
- `--profile black`: Use Black-compatible import ordering
- `--diff`: Show what would change
- `--verbose`: Provide detailed output

**Import Ordering Rules:**

With `profile = black`, imports are organized into sections:
1. Standard library imports
2. Third-party imports
3. Local application imports

Each section is alphabetically sorted, and the line length is limited to 120 characters.

**Sources:** [.isort.cfg:1-4](), [.github/workflows/style.yml:6-14]()

---

### black: Code Formatting

The `Check-black` job enforces consistent code formatting using Black, an opinionated code formatter.

**Configuration:**

Black uses command-line arguments rather than a configuration file:

[.github/workflows/style.yml:25-34]()

- `--check`: Exit with error code if reformatting is needed
- `--line-length=120`: Maximum line length
- `src: "."`: Format all Python files in the repository

**Formatting Standards:**

Black enforces:
- Consistent string quote style
- Uniform indentation
- Predictable line breaks
- Standardized whitespace

The 120-character line length is shared with `isort` and `flake8` to avoid conflicts.

**Sources:** [.github/workflows/style.yml:25-34]()

---

### flake8: PEP 8 Linting

The `Check-flake8` job performs linting to catch common errors and enforce PEP 8 style guidelines.

**Configuration:**

[.github/workflows/style.yml:35-45]()

Key settings:
- `max-line-length: "120"`: Matches Black and isort
- `path: "."`: Lint all Python files
- `ignore: "E203,W503"`: Disable specific rules

**Ignored Rules:**

| Code | Description | Reason for Ignoring |
|------|-------------|---------------------|
| E203 | Whitespace before ':' | Conflicts with Black's formatting |
| W503 | Line break before binary operator | Conflicts with Black's preferred style |

These ignores are necessary for flake8 compatibility with Black, as Black's opinionated formatting sometimes violates traditional PEP 8 rules that have been superseded by modern practices.

**Sources:** [.github/workflows/style.yml:35-45]()

---

### tox: Multi-Version Testing

The `Check-tox` job runs tests across multiple Python versions using a matrix strategy.

**Matrix Configuration:**

[.github/workflows/style.yml:67-84]()

The job tests against:
- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13.0-beta.1

**Execution Steps:**

1. Checkout repository
2. Setup Python for specific version from matrix
3. Install `pip`, `tox`, and `tox-gh-actions`
4. Execute `tox`

The `tox-gh-actions` integration automatically selects the appropriate tox environment based on the Python version in the matrix.

**Sources:** [.github/workflows/style.yml:67-84]()

---

## Disabled Tools Configuration

### mypy: Static Type Checking

The mypy configuration is present but the corresponding CI job is commented out.

**Configuration:**

[.mypy.ini:1-8]()
```
follow_imports = silent
ignore_missing_imports = True
show_column_numbers = True
pretty = True
strict = True
```

**Key Settings:**

| Setting | Value | Effect |
|---------|-------|--------|
| `follow_imports` | `silent` | Follow imports but suppress errors from untyped modules |
| `ignore_missing_imports` | `True` | Don't error on missing type stubs |
| `show_column_numbers` | `True` | Include column numbers in error messages |
| `pretty` | `True` | Use colored output |
| `strict` | `True` | Enable all optional error checking flags |

The `strict = True` setting enables:
- `--warn-unused-configs`
- `--disallow-any-generics`
- `--disallow-subclassing-any`
- `--disallow-untyped-calls`
- `--disallow-untyped-defs`
- `--disallow-incomplete-defs`
- And several other strict checks

**Commented Workflow Job:**

[.github/workflows/style.yml:15-24]()

The job remains commented out, suggesting that strict type checking may not be fully implemented across the codebase yet.

**Sources:** [.mypy.ini:1-8](), [.github/workflows/style.yml:15-24]()

---

### pylint: Comprehensive Linting

The pylint configuration exists but the tool is disabled in CI.

**Configuration:**

[.pylintrc:1-3]()
```
max-line-length=120
```

The minimal configuration only sets the maximum line length to match other tools.

**Commented Workflow Job:**

[.github/workflows/style.yml:56-65]()

The job would have checked files matching `binder_trace/**/*.py` and used `binder_trace/requirements.txt` for dependency resolution.

**Sources:** [.pylintrc:1-3](), [.github/workflows/style.yml:56-65]()

---

### pydocstyle: Docstring Style Checking

The pydocstyle configuration is minimal and the tool is disabled.

**Configuration:**

[.pydocstyle:1-3]()
```
match = (?!test_).*\.py
```

This regex excludes test files (those starting with `test_`) from docstring validation.

**Commented Workflow Job:**

[.github/workflows/style.yml:46-54]()

**Sources:** [.pydocstyle:1-3](), [.github/workflows/style.yml:46-54]()

---

## Tool Integration and Dependencies

### Configuration Consistency Diagram

```mermaid
graph LR
    subgraph "Line Length Standard"
        L120["120 Characters"]
    end
    
    subgraph "Tool Configurations"
        ISort[".isort.cfg<br/>line_length = 120"]
        Black["style.yml<br/>--line-length=120"]
        Flake8["style.yml<br/>max-line-length: 120"]
        Pylint[".pylintrc<br/>max-line-length=120"]
    end
    
    subgraph "Compatibility Rules"
        BlackProfile[".isort.cfg<br/>profile = black"]
        FlakeIgnore["style.yml<br/>ignore: E203,W503"]
    end
    
    L120 --> ISort
    L120 --> Black
    L120 --> Flake8
    L120 --> Pylint
    
    Black -.->|"requires profile"| BlackProfile
    Black -.->|"requires ignores"| FlakeIgnore
    
    ISort -.->|"compatible with"| Black
    Flake8 -.->|"compatible with"| Black
```

**Sources:** [.isort.cfg:1-4](), [.github/workflows/style.yml:33,43,45](), [.pylintrc:2]()

---

## Local Development Usage

Developers can run these tools locally before pushing code to catch issues early.

### Installing Tools

```bash
pip install isort black flake8 mypy pylint pydocstyle tox
```

### Running Individual Tools

**isort:**
```bash
isort --check-only --profile black --diff --verbose .
```

To automatically fix import ordering:
```bash
isort --profile black .
```

**black:**
```bash
black --check --line-length=120 .
```

To automatically format code:
```bash
black --line-length=120 .
```

**flake8:**
```bash
flake8 --max-line-length=120 --ignore=E203,W503 .
```

**mypy (if enabling):**
```bash
mypy --config-file .mypy.ini .
```

**tox:**
```bash
tox
```

### Running All Active Checks

To replicate the CI workflow locally, run:

```bash
isort --check-only --profile black --diff --verbose .
black --check --line-length=120 .
flake8 --max-line-length=120 --ignore=E203,W503 .
tox
```

If any command exits with a non-zero status, the CI workflow would fail.

**Sources:** [.github/workflows/style.yml:6-84]()

---

## Workflow Execution Flow

### Job Dependency and Execution Pattern

```mermaid
stateDiagram-v2
    [*] --> PushEvent
    
    PushEvent --> CheckIsort: Trigger Workflow
    PushEvent --> CheckBlack: Trigger Workflow
    PushEvent --> CheckFlake8: Trigger Workflow
    PushEvent --> CheckTox: Trigger Workflow
    
    state CheckIsort {
        [*] --> IsortCheckout
        IsortCheckout --> IsortRun
        IsortRun --> IsortResult
        IsortResult --> [*]
    }
    
    state CheckBlack {
        [*] --> BlackCheckout
        BlackCheckout --> BlackRun
        BlackRun --> BlackResult
        BlackResult --> [*]
    }
    
    state CheckFlake8 {
        [*] --> Flake8Checkout
        Flake8Checkout --> Flake8Run
        Flake8Run --> Flake8Result
        Flake8Result --> [*]
    }
    
    state CheckTox {
        [*] --> ToxCheckout
        ToxCheckout --> ToxSetupMatrix
        ToxSetupMatrix --> ToxInstall
        ToxInstall --> ToxRun
        ToxRun --> ToxResult
        ToxResult --> [*]
    }
    
    CheckIsort --> WorkflowComplete: Job Success
    CheckBlack --> WorkflowComplete: Job Success
    CheckFlake8 --> WorkflowComplete: Job Success
    CheckTox --> WorkflowComplete: Job Success
    
    CheckIsort --> WorkflowFailed: Job Failure
    CheckBlack --> WorkflowFailed: Job Failure
    CheckFlake8 --> WorkflowFailed: Job Failure
    CheckTox --> WorkflowFailed: Job Failure
    
    WorkflowComplete --> [*]
    WorkflowFailed --> [*]
```

All four active jobs (`Check-isort`, `Check-black`, `Check-flake8`, `Check-tox`) run in parallel. The workflow only succeeds if all jobs pass. If any job fails, the entire workflow is marked as failed, preventing merge until issues are resolved.

**Sources:** [.github/workflows/style.yml:1-85]()

---

## Summary

The binder-trace project enforces code quality through automated CI checks using:

1. **isort**: Import ordering with Black-compatible profile
2. **black**: Opinionated code formatting with 120-character lines
3. **flake8**: PEP 8 linting with Black compatibility rules
4. **tox**: Multi-version testing across Python 3.9-3.13

Three additional tools (mypy, pylint, pydocstyle) are configured but currently disabled. All active tools share a consistent 120-character line length limit and are configured to avoid conflicts with Black's formatting decisions. The GitHub Actions workflow runs these checks on every push, ensuring code quality standards are maintained across all contributions.

**Sources:** [.github/workflows/style.yml:1-85](), [.isort.cfg:1-4](), [.mypy.ini:1-8](), [.pylintrc:1-3](), [.pydocstyle:1-3]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)

</details>



## Purpose and Scope

This document describes the automated release pipeline for binder-trace, including the versioning strategy, GitHub Actions workflows, and the publication process to PyPI. It covers how maintainers create releases by pushing git tags and how the automated system builds, tests, and publishes packages.

For information about code quality checks that run on every push, see [Code Quality Tools](#8.2). For development environment setup, see [Development Environment Setup](#8.1).

---

## Versioning Strategy

binder-trace uses **git tag-based versioning**. The version number is not hardcoded in the source repository; instead, it uses a placeholder mechanism that is dynamically replaced during the release process.

### Version Placeholder Mechanism

The version in [binder_trace/setup.py]() contains a placeholder string `{{VERSION_PLACEHOLDER}}` which is replaced with the actual version during the GitHub Actions release workflow.

**Key Characteristics:**
- **Version Source**: Git tags (e.g., `v1.0.0`, `2.1.3`)
- **Format**: Follows semantic versioning conventions
- **Replacement**: Automated by [.github/workflows/publish.yml:29-30]()
- **No Manual Updates**: Developers never manually edit version strings in the codebase

Sources: [.github/workflows/publish.yml:24-30]()

---

## Release Workflow Overview

```mermaid
stateDiagram-v2
    [*] --> Development
    Development --> TagCreation: Maintainer pushes git tag
    TagCreation --> WorkflowTrigger: GitHub detects tag push
    WorkflowTrigger --> Checkout: publish.yml triggered
    Checkout --> Setup: Checkout repository
    Setup --> VersionUpdate: Install Python & wheel
    VersionUpdate --> Build: Replace version placeholder
    Build --> PyPIPublish: Build wheel distribution
    PyPIPublish --> GitHubRelease: Trusted publishing to PyPI
    GitHubRelease --> AssetUpload: Create GitHub release
    AssetUpload --> [*]: Upload wheel artifact
    
    note right of TagCreation
        Tag format: any string
        Common: v1.0.0, 2.1.3
    end note
    
    note right of PyPIPublish
        Uses OIDC trusted publishing
        No API tokens required
    end note
```

**Diagram: Release Lifecycle State Machine**

The release process is entirely automated once a git tag is pushed. The workflow completes in approximately 2-5 minutes, depending on PyPI availability.

Sources: [.github/workflows/publish.yml:1-59]()

---

## Automated Release Pipeline

### Trigger Condition

The release workflow is triggered exclusively by **tag push events**:

```yaml
on:
  push:
    tags:
     - '*'
```

Any tag name will trigger the workflow. There are no constraints on tag format, though semantic versioning (e.g., `1.2.3`) is recommended.

Sources: [.github/workflows/publish.yml:1-4]()

---

### Required Permissions

The workflow requires two specific GitHub Actions permissions:

| Permission | Purpose | Used In Steps |
|------------|---------|---------------|
| `contents: write` | Checkout repository and create GitHub releases | [.github/workflows/publish.yml:14-15](), [.github/workflows/publish.yml:39-48]() |
| `id-token: write` | OIDC trusted publishing to PyPI | [.github/workflows/publish.yml:35-38]() |

The `id-token: write` permission enables **trusted publishing** to PyPI, which uses OIDC authentication instead of API tokens. This is more secure and requires no secret management.

Sources: [.github/workflows/publish.yml:10-12]()

---

### Pipeline Steps

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant GH as GitHub
    participant W as publish.yml
    participant PyPI as PyPI Registry
    participant R as GitHub Releases
    
    M->>GH: git push --tags
    GH->>W: Trigger on tag push
    
    rect rgb(240, 240, 240)
        Note over W: Step 1-3: Environment Setup
        W->>W: Checkout repository (actions/checkout@v4)
        W->>W: Setup Python 3.10 (actions/setup-python@v3)
        W->>W: Install wheel package
    end
    
    rect rgb(240, 240, 240)
        Note over W: Step 4-5: Version & Build
        W->>W: Extract tag name from GITHUB_REF
        W->>W: Replace {{VERSION_PLACEHOLDER}} in setup.py
        W->>W: Build wheel (setup.py bdist_wheel)
    end
    
    rect rgb(240, 240, 240)
        Note over W: Step 6-7: Publishing
        W->>PyPI: Publish wheel (gh-action-pypi-publish)
        PyPI-->>W: Package published
        W->>R: Create GitHub Release (actions/create-release@v1)
        R-->>W: Release created
        W->>R: Upload wheel artifact (actions/upload-release-asset@v1)
    end
```

**Diagram: Release Pipeline Sequence**

Sources: [.github/workflows/publish.yml:14-58]()

---

### Detailed Step Breakdown

#### 1. Repository Checkout

```yaml
- name: Checkout
  uses: actions/checkout@v4
```

Checks out the repository at the tagged commit.

Sources: [.github/workflows/publish.yml:14-15]()

---

#### 2. Python Environment Setup

```yaml
- name: Set up Python 3.10
  uses: actions/setup-python@v3
  with:
    python-version: '3.10'
```

Installs Python 3.10 (fixed version) for consistency in wheel builds.

Sources: [.github/workflows/publish.yml:16-19]()

---

#### 3. Build Tools Installation

```yaml
- name: Install pypa/setuptools
  run: >-
    python -m
    pip install wheel
```

Installs the `wheel` package required for building binary distributions.

Sources: [.github/workflows/publish.yml:20-23]()

---

#### 4. Version Extraction

```yaml
- name: Extract tag name
  id: tag
  run: echo ::set-output name=TAG_NAME::$(echo $GITHUB_REF | cut -d / -f 3)
```

Parses the tag name from the `GITHUB_REF` environment variable (format: `refs/tags/<tagname>`). The extracted tag is stored as `TAG_NAME` output for use in subsequent steps.

Sources: [.github/workflows/publish.yml:24-26]()

---

#### 5. Version Injection

```yaml
- name: Update version in setup.py
  working-directory: ./binder_trace
  run: >-
    sed -i "s/{{VERSION_PLACEHOLDER}}/${{ steps.tag.outputs.TAG_NAME }}/g" setup.py
```

Uses `sed` to replace all instances of `{{VERSION_PLACEHOLDER}}` in [binder_trace/setup.py]() with the actual tag name. This ensures the built package has the correct version metadata.

Sources: [.github/workflows/publish.yml:27-30]()

---

#### 6. Wheel Build

```yaml
- name: Build a binary wheel
  working-directory: ./binder_trace
  run: >-
    python setup.py bdist_wheel
```

Executes `setup.py bdist_wheel` to create a platform-independent wheel distribution. The output is placed in `binder_trace/dist/`.

**Output Format**: `binder_trace-<version>-py3-none-any.whl`

Sources: [.github/workflows/publish.yml:31-34]()

---

#### 7. PyPI Publication

```yaml
- name: Publish package distributions to PyPI
  uses: pypa/gh-action-pypi-publish@release/v1
  with:
    packages-dir: binder_trace/dist/
```

Publishes the wheel to PyPI using **trusted publishing** (OIDC). This action:
- Authenticates using the `id-token: write` permission
- Uploads all files in `binder_trace/dist/`
- Does not require API tokens stored as secrets

Sources: [.github/workflows/publish.yml:35-38]()

---

#### 8. GitHub Release Creation

```yaml
- name: Create GitHub Release
  id: create_release
  uses: actions/create-release@v1
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  with:
    tag_name: ${{ github.ref }}
    release_name: Release ${{ github.ref }}
    draft: false
    prerelease: false
```

Creates a GitHub Release linked to the pushed tag. The release is:
- **Not a draft**: Immediately visible to users
- **Not a prerelease**: Marked as a stable release

The step outputs `upload_url`, which is used for asset attachment.

Sources: [.github/workflows/publish.yml:39-48]()

---

#### 9. Wheel Artifact Upload

```yaml
- name: Upload Release Asset
  uses: actions/upload-release-asset@v1
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  with:
    upload_url: ${{ steps.create_release.outputs.upload_url }}
    asset_path: binder_trace/dist/binder_trace-${{ steps.tag.outputs.TAG_NAME }}-py3-none-any.whl
    asset_name: binder_trace-${{ steps.tag.outputs.TAG_NAME }}-py3-none-any.whl
    asset_content_type: application/zip
```

Attaches the built wheel to the GitHub Release as a downloadable asset. Users can install directly from this file as an alternative to PyPI.

Sources: [.github/workflows/publish.yml:49-58]()

---

## Pre-Release Quality Gates

While not part of the release workflow itself, the **style checking workflow** ensures code quality on every push, including commits that will eventually be tagged for release.

### Style Workflow Overview

```mermaid
graph LR
    Push["push event"] --> StyleWorkflow["style.yml"]
    StyleWorkflow --> Isort["Check-isort<br/>Import ordering"]
    StyleWorkflow --> Black["Check-black<br/>Code formatting"]
    StyleWorkflow --> Flake8["Check-flake8<br/>Linting"]
    StyleWorkflow --> Tox["Check-tox<br/>Multi-version tests"]
    
    Tox --> Python39["Python 3.9"]
    Tox --> Python310["Python 3.10"]
    Tox --> Python311["Python 3.11"]
    Tox --> Python312["Python 3.12"]
    Tox --> Python313["Python 3.13.0-beta.1"]
    
    Isort --> Pass1{Pass?}
    Black --> Pass2{Pass?}
    Flake8 --> Pass3{Pass?}
    Python39 --> Pass4{Pass?}
    Python310 --> Pass5{Pass?}
    Python311 --> Pass6{Pass?}
    Python312 --> Pass7{Pass?}
    Python313 --> Pass8{Pass?}
    
    Pass1 -->|No| Fail["Workflow fails"]
    Pass2 -->|No| Fail
    Pass3 -->|No| Fail
    Pass4 -->|No| Fail
    Pass5 -->|No| Fail
    Pass6 -->|No| Fail
    Pass7 -->|No| Fail
    Pass8 -->|No| Fail
    
    Pass1 -->|Yes| Success
    Pass2 -->|Yes| Success
    Pass3 -->|Yes| Success
    Pass4 -->|Yes| Success
    Pass5 -->|Yes| Success
    Pass6 -->|Yes| Success
    Pass7 -->|Yes| Success
    Pass8 -->|Yes| Success["All checks passed"]
```

**Diagram: Pre-Release Quality Gate Pipeline**

### Quality Checks

| Check | Tool | Configuration | Purpose |
|-------|------|---------------|---------|
| Import ordering | `isort` | `--profile black` | Ensures consistent import statement ordering |
| Code formatting | `black` | `--line-length=120` | Enforces consistent code style |
| Linting | `flake8` | `max-line-length: 120`, ignores `E203,W503` | Catches common errors and style issues |
| Multi-version testing | `tox` | Python 3.9-3.13 | Validates compatibility across Python versions |

**Note**: While style checks run on every push, they are **not blocking** for tag pushes. However, maintainers should ensure all checks pass before creating a release tag.

Sources: [.github/workflows/style.yml:1-85]()

---

## Manual Release Steps for Maintainers

To create a new release, maintainers perform the following steps:

### 1. Verify Code Quality

Ensure all CI checks pass on the commit to be released:
```bash
# Check GitHub Actions status
git log -1  # Note the commit SHA
# Visit: https://github.com/foundryzero/binder-trace/actions
```

### 2. Create and Push Tag

```bash
# Create a tag with the desired version
git tag 1.2.3

# Push the tag to trigger the release
git push origin 1.2.3
```

**Alternative: Annotated Tags**
```bash
# Create an annotated tag with release notes
git tag -a 1.2.3 -m "Release 1.2.3: Description of changes"
git push origin 1.2.3
```

### 3. Monitor Workflow Execution

Navigate to the Actions tab on GitHub and monitor the `Upload release to PyPI` workflow:
- Expected duration: 2-5 minutes
- Watch for successful completion of all steps
- Check for errors in PyPI publication or GitHub release creation

### 4. Verify Publication

Confirm the release is available:

**PyPI:**
```bash
# Check PyPI page
https://pypi.org/project/binder-trace/

# Test installation
pip install --upgrade binder-trace
binder-trace --version  # Should show new version
```

**GitHub Releases:**
```bash
# Visit releases page
https://github.com/foundryzero/binder-trace/releases

# Verify wheel artifact is attached
```

---

## Rollback and Troubleshooting

### Rollback Procedure

PyPI does **not allow re-uploading** the same version number. If a release is defective:

1. **Yank the release on PyPI** (makes it unavailable for new installs):
   - Visit PyPI project page
   - Click "Manage" → "Releases"
   - Select the version and click "Yank"

2. **Delete the GitHub Release** (optional):
   - Visit GitHub releases page
   - Click the release → Delete release

3. **Create a new patch version**:
   ```bash
   # If 1.2.3 was bad, create 1.2.4
   git tag 1.2.4
   git push origin 1.2.4
   ```

### Common Issues

| Issue | Cause | Resolution |
|-------|-------|------------|
| PyPI publish fails with 403 | Trusted publishing not configured | Configure OIDC in PyPI project settings |
| Version already exists on PyPI | Tag was pushed twice | Delete tag, increment version, push new tag |
| Workflow doesn't trigger | Tag not pushed to `origin` | Verify tag exists on GitHub: `git ls-remote --tags origin` |
| Wheel build fails | Syntax error in code | Fix error, delete tag, re-tag after fix |
| Asset upload fails | GitHub token permissions | Check repository settings → Actions → General → Workflow permissions |

---

## Trusted Publishing Configuration

The workflow uses **PyPI Trusted Publishing** (OIDC), which requires one-time configuration on PyPI:

### Setup Steps (For Maintainers)

1. **Log in to PyPI** as a project maintainer
2. **Navigate to**: Project → Manage → Publishing
3. **Add a new publisher**:
   - **Publisher**: GitHub
   - **Owner**: `foundryzero`
   - **Repository**: `binder-trace`
   - **Workflow**: `publish.yml`
   - **Environment**: (leave blank)

4. **Save**: PyPI will now accept publications from the GitHub Actions workflow without requiring API tokens

**Security Benefits:**
- No API tokens stored as GitHub secrets
- Automatic token rotation
- Scoped to specific repository and workflow
- Cannot be leaked or misused outside GitHub Actions

---

## Release Artifacts

Each successful release produces two artifacts:

### 1. PyPI Package

- **Location**: `https://pypi.org/project/binder-trace/<version>/`
- **Format**: Wheel (`.whl`)
- **Naming**: `binder_trace-<version>-py3-none-any.whl`
- **Installation**: `pip install binder-trace==<version>`

### 2. GitHub Release Asset

- **Location**: `https://github.com/foundryzero/binder-trace/releases/tag/<version>`
- **Format**: Wheel (`.whl`)
- **Naming**: `binder_trace-<version>-py3-none-any.whl`
- **Installation**: `pip install <downloaded-file>.whl`

Both artifacts are **identical**. The GitHub release provides a backup and allows users to inspect the exact wheel that was published.

Sources: [.github/workflows/publish.yml:31-58]()

---

## Version Numbering Recommendations

While the workflow accepts any tag format, the following conventions are recommended:

### Semantic Versioning

Format: `MAJOR.MINOR.PATCH`

- **MAJOR**: Incompatible API changes
- **MINOR**: Backwards-compatible functionality additions
- **PATCH**: Backwards-compatible bug fixes

**Examples:**
- `1.0.0` - Initial stable release
- `1.1.0` - Added Android 14 support
- `1.1.1` - Fixed parcel parsing bug

### Pre-Release Versions

For testing releases before official publication:

- **Alpha**: `1.2.0a1`, `1.2.0a2`
- **Beta**: `1.2.0b1`, `1.2.0b2`
- **Release Candidate**: `1.2.0rc1`, `1.2.0rc2`

Mark these as **prerelease** in the GitHub Release creation step by modifying [.github/workflows/publish.yml:48]():
```yaml
prerelease: true  # For pre-release versions
```

---

## Summary

The binder-trace release process is fully automated via GitHub Actions:

1. **Maintainer** pushes a git tag
2. **publish.yml** workflow triggers automatically
3. **Version injection** replaces placeholder with tag name
4. **Wheel build** creates distribution package
5. **PyPI publication** via trusted publishing (OIDC)
6. **GitHub Release** created with wheel artifact attached

The entire process requires no manual intervention beyond pushing the tag and takes 2-5 minutes to complete.

Sources: [.github/workflows/publish.yml:1-59](), [.github/workflows/style.yml:1-85]()