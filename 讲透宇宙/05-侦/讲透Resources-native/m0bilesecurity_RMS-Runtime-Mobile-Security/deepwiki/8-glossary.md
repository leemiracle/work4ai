<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile/Dockerfile](Dockerfile/Dockerfile)
- [Dockerfile/README.md](Dockerfile/README.md)
- [README.md](README.md)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [custom_scripts/Android/dex_classes_enumeration.js](custom_scripts/Android/dex_classes_enumeration.js)
- [custom_scripts/Android/enum_all_native_lib_exports.js](custom_scripts/Android/enum_all_native_lib_exports.js)
- [custom_scripts/Android/enum_native_lib_exports.js](custom_scripts/Android/enum_native_lib_exports.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js)
- [mobilesecurity.py](mobilesecurity.py)
- [package.json](package.json)
- [rms.js](rms.js)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and abbreviations used within the Runtime Mobile Security (RMS) project. It serves as a reference for onboarding engineers and security researchers to understand how high-level concepts map to specific code entities.

## Core System Terms

### RMS (Runtime Mobile Security)
The name of the overall system. It is a Node.js-powered web interface designed to orchestrate Frida for the manipulation of Android and iOS applications at runtime [package.json:2-4]().
*   **Implementation**: The entry point is `rms.js` [rms.js:1-5]().

### Frida
The dynamic instrumentation toolkit that powers RMS. RMS uses the `frida` Node.js bindings to interact with mobile devices [package.json:44]().
*   **Code Pointer**: `const frida = await import('frida');` [rms.js:96]().

### Agent
The JavaScript code injected into the target mobile process. In RMS, the source agent is located at `agent/RMS_core.js` [rms.js:20](). It contains the logic for class dumping, method hooking, and API monitoring.

### compiled_RMS_core.js
The production version of the Frida agent. Because the agent uses modern JS features and imports (like `frida-java-bridge`), it must be bundled into a single file using `frida-compile` [package.json:12]().
*   **Source**: `agent/RMS_core.js` [rms.js:20]().
*   **Output**: `agent/compiled_RMS_core.js` [rms.js:20]().

### rpc.exports
The mechanism Frida uses to expose JavaScript functions from the agent to the Node.js controller. RMS defines a large set of exported APIs to allow the web interface to trigger actions on the device [agent/RMS_core.js:18-84]().
*   **Key Exports**: `loadclasses`, `loadmethods`, `apimonitor`, `getappenvinfo` [agent/RMS_core.js:24-83]().

### Persistence Process
A system-level process that RMS attaches to initially to gather environmental information and classes already loaded in memory before the target app starts.
*   **Android**: `com.android.systemui` [README.md:122]().
*   **iOS**: `SpringBoard` [README.md:122]().

---

## Technical Mapping: Web to Agent

The following diagram bridges the "Natural Language Space" (UI features) to the "Code Entity Space" (specific RPC functions and variables).

**UI Feature to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Web Interface (UI Space)"
        UI_Classes["Class Explorer"]
        UI_Methods["Method Explorer"]
        UI_HookLab["Hook Lab"]
        UI_Monitor["API Monitor"]
    end

    subgraph "Frida Agent (Code Entity Space)"
        RPC_LC["rpc.exports.loadclasses"]
        RPC_LM["rpc.exports.loadmethods"]
        RPC_HT["rpc.exports.generatehooktemplate"]
        RPC_AM["rpc.exports.apimonitor"]
    end

    UI_Classes --> RPC_LC
    UI_Methods --> RPC_LM
    UI_HookLab --> RPC_HT
    UI_Monitor --> RPC_AM

    subgraph "Agent Internal Functions"
        LC_And["load_classes_Android()"]
        LC_iOS["load_classes_iOS()"]
    end

    RPC_LC --> LC_And
    RPC_LC --> LC_iOS
```
**Sources**: [agent/RMS_core.js:18-84](), [agent/RMS_core.js:93-112]().

---

## Hooking & Instrumentation Jargon

### Hook Lab
A feature in RMS that allows users to generate and refine custom hooks for specific methods. It uses `generatehooktemplate` to create a JS snippet based on the selected class and method [agent/RMS_core.js:54-59]().

### Hook Hack (Massive Hook)
An RMS feature for hooking multiple methods or classes simultaneously. It utilizes `template_massive_hook_Android` or `template_massive_hook_iOS` to wrap logic around every selected method [rms.js:138-201]().

### Java.perform
A Frida-Java-Bridge function that ensures the current thread is attached to the Java VM and provides a scope for interacting with Java objects [agent/RMS_core.js:96-110]().

### ObjC
The Frida-ObjC-Bridge object used for interacting with the Objective-C runtime on iOS. It is used to enumerate classes and attach interceptors to method implementations [agent/RMS_core.js:16]().

### Smali Notation
A human-readable version of Android's Dex bytecode. RMS uses Smali-style descriptors (e.g., `Ljava/lang/String;`) when parsing method arguments for Android hooks [agent/RMS_core.js:216-225]().

### Interceptor
A Frida-Gum module used to intercept function calls at the native level. RMS uses `Interceptor.attach` for iOS method hooking [rms.js:171]() and for replacing native functions in SSL pinning bypasses [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:44]().

### send()
The Frida function used to stream data (JSON or strings) from the agent back to the Node.js server [agent/RMS_core.js:177](). RMS uses specific prefixes like `[Call_Stack]` or `[Hook_Stack]` in these messages to categorize logs [rms.js:146-150]().

---

## API & Platform Specifics

### API Monitor
A specialized subsystem that hooks common sensitive APIs (Crypto, File System, Network). It is configured via `api_monitor.json` [rms.js:22]().
*   **Function**: `apimonitor(api_to_monitor)` [agent/RMS_core.js:66-71]().

### SSL Pinning
A security mechanism where an app validates the server's certificate against a "pinned" copy. RMS provides several scripts to bypass this, often targeting `libboringssl.dylib` on iOS [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:19-24]().

### usbmuxd
The system service used to coordinate connections to iOS devices over USB. RMS relies on this (via Frida) to detect and communicate with iPhones [README.md:47]().

### DexFile / ActivityThread
Internal Android classes often targeted by custom scripts. `ActivityThread` is used to find the current application context [custom_scripts/Android/enum_all_native_lib_exports.js:10-14]().

---

## Infrastructure Components

### Socket.io
The library used for real-time, bi-directional communication between the RMS Node.js server and the web browser. It is used to stream Frida logs and telemetry [rms.js:9-10]().
*   **Implementation**: `const io = socket_io(server);` [rms.js:70]().

### Nunjucks
The templating engine used by the RMS server to render HTML views [rms.js:5]().
*   **Configuration**: `nunjucks.configure(TEMPLATE_PATH, ...)` [rms.js:83-86]().

### frida-fs
A Frida module that provides a filesystem API for the agent. It is used in the RMS "BETA" agent for file downloads [agent/RMS_core_BETA.js:25]().

### Stetho
A debug bridge for Android applications. RMS includes custom scripts to integrate Stetho for inspecting SQLite databases and network traffic [Overview (Page 1)]().

---

## Data Flow: Native to Web

The following diagram illustrates how a native event (like a method call) travels through the code entities defined in the glossary.

**Telemetry Data Flow**
```mermaid
sequenceDiagram
    participant App as "Target App (Native/VM)"
    participant Agent as "compiled_RMS_core.js (Frida Agent)"
    participant Server as "rms.js (Node.js Server)"
    participant Web as "Web Interface (Socket.io Client)"

    App->>Agent: Triggers Hooked Method
    Note over Agent: Uses Java.perform or Interceptor
    Agent->>Agent: Formats log with [Hook_Stack]
    Agent->>Server: send(log_string)
    Note over Server: rpc.exports handler receives data
    Server->>Web: io.emit('console_output', data)
    Web->>Web: Update UI Terminal
```
**Sources**: [rms.js:116-122](), [rms.js:145-157](), [agent/RMS_core.js:18-84]().