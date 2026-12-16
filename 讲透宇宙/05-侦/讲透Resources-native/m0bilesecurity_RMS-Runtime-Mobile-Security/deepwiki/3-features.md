<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 3 Features · fetched 2026-11-16 -->

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_1_Device.gif](DEMO/Android/DEMO_1_Device.gif)
- [DEMO/iOS/DEMO_1_Device.gif](DEMO/iOS/DEMO_1_Device.gif)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [rms.js](rms.js)

</details>



This page provides a comprehensive overview of the core features provided by RMS (Runtime Mobile Security). It covers the primary capabilities that enable security researchers, developers, and penetration testers to analyze and manipulate Android and iOS applications at runtime. For information about specific implementation details, see the respective child pages.

## Feature Overview

Runtime Mobile Security (RMS) leverages FRIDA's dynamic instrumentation capabilities to provide a comprehensive toolkit for mobile application analysis. The system orchestrates interactions between a web interface, a Node.js server, and a mobile agent.

### System Interaction Diagram
This diagram bridges the Natural Language concepts of "Features" to the Code Entity Space by showing how the `rms.js` server manages various data categories and routes.

```mermaid
graph TD
    subgraph "Web Interface (views/templates/)"
        UI["Bootstrap/Nunjucks UI"]
    end

    subgraph "RMS Server (rms.js)"
        direction TB
        Routes["Express Routes"]
        Logs["Console Log Buffers"]
        
        subgraph "Global State"
            LC["loaded_classes"]
            LM["loaded_methods"]
            CC["call_count"]
        end
    end

    subgraph "FRIDA Agent (agent/RMS_core.js)"
        RPC["rpc.exports"]
        Monitor["api_monitor_Android/iOS"]
    end

    UI <--> |"HTTP / Socket.io"| Routes
    Routes <--> |"RPC Calls"| RPC
    RPC <--> |"Instrumentation"| Target["Target Mobile App"]
    
    %% Mapping features to code entities
    Routes -.-> |"/dump"| LC
    Routes -.-> |"/api_monitor"| Monitor
    Routes -.-> |"/console_output"| Logs
```
Sources: [rms.js:31-62](), [rms.js:70-86](), [agent/RMS_core.js:18-84]()

## 1. Class and Method Dumping
This feature allows users to enumerate and inspect all classes and methods loaded in the target application's memory. It serves as the discovery phase of the analysis.

*   **Capabilities**: List loaded classes, filter via regex or string matching, and dump method signatures (including arguments and overloads).
*   **Key Code Entities**: The server uses the `loadclasses` and `loadmethods` RPC exports from the agent.
*   **For details, see [Class and Method Dumping](#3.1)**.

Sources: [rms.js:689-720](), [agent/RMS_core.js:24-41]()

## 2. Method Hooking
Method Hooking enables interception of method calls at runtime to analyze behavior or modify execution flow.

*   **Capabilities**: Real-time argument/return value logging, call stack correlation, and "Massive Hooking" of entire classes.
*   **Templates**: RMS uses specific templates like `template_massive_hook_Android` and `template_hook_lab_iOS` to generate Frida scripts dynamically.
*   **For details, see [Method Hooking](#3.2)**.

Sources: [rms.js:138-162](), [rms.js:164-201](), [rms.js:203-236]()

## 3. Heap Search
The Heap Search feature finds live instances of classes in the application's memory heap, allowing interaction with existing objects without re-instantiating them.

*   **Capabilities**: Search for instances via `Java.choose` (Android) or `ObjC.choose` (iOS) and call methods on those live objects.
*   **Key Code Entities**: Handled by the `heapsearchtemplate` RPC export.
*   **For details, see [Heap Search](#3.3)**.

Sources: [rms.js:265-296](), [agent/RMS_core.js:60-65]()

## 4. API Monitoring
API Monitoring provides visibility into system-level API calls made by the application, categorized into functional groups like "Crypto" or "Network".

*   **Capabilities**: Monitor 20+ categories of Android APIs and native `libc.so` functions (`open`, `read`, `write`).
*   **Configuration**: Behavior is driven by `config/api_monitor.json`.
*   **For details, see [API Monitoring](#3.4)**.

Sources: [rms.js:22](), [agent/RMS_core.js:66-71](), [agent/RMS_core.js:520-560]()

## 5. File Manager
The File Manager (BETA) provides a web-based interface to browse the application's private sandbox and download files.

*   **Capabilities**: Access internal data directories, list files, and download files using `frida-fs`.
*   **Key Code Entities**: Uses `listfilesatpath` and `downloadfileatpath` RPC exports.
*   **For details, see [File Manager](#3.5)**.

Sources: [agent/RMS_core_BETA.js:25](), [agent/RMS_core_BETA.js:83-94](), [rms.js:1167-1200]()

## 6. Console Output
The Console Output is the central telemetry hub where all instrumentation results are streamed in real-time.

*   **Categories**: Output is segmented into `Call_Stack`, `Hook_Stack`, `Heap_Search`, and `API_Monitor`.
*   **Correlation**: Uses `call_count` to link method calls with their corresponding return values and stacks.
*   **For details, see [Console Output](#3.6)**.

Sources: [rms.js:51-60](), [rms.js:1473-1510]()

## Platform Compatibility Matrix

The following table describes the availability of features across the two supported mobile operating systems.

| Feature | Android | iOS | Code Implementation |
| :--- | :---: | :---: | :--- |
| **Class/Method Dumping** | ✅ | ✅ | `load_classes_Android` / `load_classes_iOS` |
| **Method Hooking** | ✅ | ✅ | `hook_classes_and_methods_Android` / `iOS` |
| **Heap Search** | ✅ | ✅ | `heap_search_template_Android` / `iOS` |
| **API Monitoring** | ✅ | ⚠️ | `api_monitor_Android` (Comprehensive) |
| **File Manager** | ✅ | ✅ | `list_files_at_path_Android` / `iOS` |
| **Static Analysis** | ❌ | ✅ | `Static_Analysis_iOS` route |

Sources: [agent/RMS_core.js:18-84](), [rms.js:42](), [rms.js:657-684]()

## Feature Interaction Flow
This diagram illustrates the sequence of events when a user triggers a feature (e.g., Hooking) from the UI.

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant S as "rms.js (Server)"
    participant A as "RMS_core.js (Agent)"
    participant T as "Target App"

    UI->>S: POST /hook_lab (className, method)
    S->>S: Select Template (e.g., template_hook_lab_Android)
    S->>A: rpc.exports.loadcustomfridascript(script)
    A->>T: Interceptor.attach / Java.use
    T-->>A: Method Executed
    A->>S: send({ "[Hook_Stack]": data })
    S->>S: Update global_console_output
    S->>UI: Socket.io emit('message')
```
Sources: [rms.js:203-236](), [rms.js:1515-1550](), [agent/RMS_core.js:42-47]()

---

