<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 1 Overview · fetched 2026-11-16 -->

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

