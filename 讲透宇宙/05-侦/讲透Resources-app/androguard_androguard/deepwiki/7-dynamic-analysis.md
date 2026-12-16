<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 7 Dynamic Analysis · fetched 2026-11-16 -->

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/internal/utils.js](androguard/pentest/internal/utils.js)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)

</details>



Dynamic Analysis in Androguard provides runtime inspection and manipulation capabilities for Android applications. This system leverages Frida, a dynamic instrumentation toolkit, to monitor and modify the behavior of running Android applications. Unlike static analysis, which examines application code without execution, dynamic analysis allows observation of actual runtime behavior and interaction with system resources.

## Architecture Overview

The dynamic analysis subsystem in Androguard is implemented in the `pentest` package, which provides a Python interface to manage Frida sessions and script injection. The architecture relies on a bridge between the Python-based `Pentest` class and JavaScript-based Frida scripts.

### System Components Diagram

```mermaid
graph TD
    subgraph "Python Space (Host)"
        PT["Pentest Class [androguard/pentest/__init__.py]"]
        MQ["message_queue [queue.Queue]"]
        AMH["androguard_message_handler"]
        ADB["adb helper [androguard/pentest/adb.py]"]
    end

    subgraph "JavaScript Space (Target Device)"
        PKT["Packet Object [androguard/pentest/internal/utils.js]"]
        AGP["agPacket() / agSysPacket()"]
        UTIL["utils.js (Core Hooks)"]
        MODS["Instrumentation Modules"]
    end

    PT -- "1. attach_package() / spawn()" --> ADB
    ADB -- "2. Instrument" --> MODS
    MODS -- "3. send(json)" --> AMH
    AMH -- "4. put()" --> MQ
    PKT -- "Message Format" --> AMH
```

Sources: [androguard/pentest/__init__.py:24-37](), [androguard/pentest/__init__.py:93-125](), [androguard/pentest/internal/utils.js:35-84]()

## Core Components

### Pentest Class
The `Pentest` class is the main entry point for dynamic analysis. It manages the lifecycle of a Frida session, from device connection via `connect_default_usb()` to script orchestration.

*   **Session Management**: Handles attaching to PIDs or spawning packages with `attach_package` [androguard/pentest/__init__.py:93-125](). It enables spawn gating to catch child processes and handles various Frida events like `spawn-added` and `child-added` [androguard/pentest/__init__.py:104-112]().
*   **Script Loading**: Uses `load_scripts` to inject combined JS payloads into the target process [androguard/pentest/__init__.py:129-139](). The `read_scripts` method ensures `internal/utils.js` is always loaded first as a dependency [androguard/pentest/__init__.py:82-89]().
*   **Message Handling**: The `androguard_message_handler` parses incoming JSON from Frida and routes it to the `ag_session` or `message_queue` [androguard/pentest/__init__.py:144-255]().

### Communication Protocol
Communication between the device and host is performed via JSON message passing. Androguard defines specific message types in `internal/utils.js`:

| Message ID | Purpose | JS Constructor |
| :--- | :--- | :--- |
| `AG-EVENT` | Standard function hook data (args, return values) | `agPacket(source)` |
| `AG-SYSTEM` | System status or bypass notifications | `agSysPacket(source)` |
| `AG-BINDER` | Inter-process communication (IPC) data | `agBinderPacket(source, payload)` |

Sources: [androguard/pentest/internal/utils.js:49-84](), [androguard/pentest/__init__.py:154-219]()

## Instrumentation Modules

Androguard includes a library of pre-built Frida modules categorized by their analysis purpose. These are loaded into the `Pentest` session via `list_file_scripts`.

### Module Categories

*   **Security Bypasses**: Automated scripts to neutralize environment checks.
    *   **Anti-Debugging**: Bypasses root detection and debugger checks. For details, see [Anti-Debugging Bypasses](#7.2).
    *   **SSL Pinning**: Neutralizes certificate pinning in common libraries like OkHttp3, TrustKit, and standard `X509TrustManager` [androguard/pentest/modules/helpers/pinning/ssl.js:6-87](). For details, see [SSL Pinning Bypasses](#7.3).
*   **Data Interception**:
    *   **Cryptography**: Hooks `javax.crypto.Cipher` to extract keys, IVs, and plaintext.
    *   **Preferences**: Monitors `getSharedPreferences` to see how the app stores local data.
    *   **Native Code**: Tracks `java.lang.System.load` and `mapLibraryName` to identify native library usage [androguard/pentest/modules/code_loading/native.js:5-23]().
*   **Web & Network**:
    *   **WebViews**: Inspects `WebView` settings such as `JavaScriptEnabled` and `AllowFileAccess` [androguard/pentest/internal/utils.js:122-134]().
    *   **Keystore**: Monitors access to the Android Keystore system.

For a full list of available hooks, see [Additional Instrumentation Modules](#7.4).

## Memory Operations

Beyond instrumentation, the `Pentest` class provides memory-resident code extraction. The `dump` method is designed to scan the memory space of a running process for DEX headers, allowing the recovery of dynamically unpacked or downloaded code that may not be present in the original APK.

For detailed implementation of the Frida pipeline and Dynamic UI, see [Frida Integration](#7.1).

Sources: [androguard/pentest/__init__.py:24-140](), [androguard/pentest/internal/utils.js:1-134](), [androguard/pentest/modules/helpers/pinning/ssl.js:1-155](), [androguard/pentest/modules/code_loading/native.js:1-23]()

---

