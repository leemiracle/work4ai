<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 5 Dynamic Analysis Tools · fetched 2026-11-16 -->

# Dynamic Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/appintruder.py](intruder/appintruder.py)
- [intruder/scripts/iOS/installCACert.js](intruder/scripts/iOS/installCACert.js)
- [tracer/android_tracer.py](tracer/android_tracer.py)

</details>



Dynamic Analysis Tools form the core runtime instrumentation capabilities of the AppMon framework, providing real-time monitoring and security analysis of mobile applications during execution. These tools leverage the Frida dynamic instrumentation framework to inject JavaScript agents into running processes, enabling comprehensive API hooking, data interception, and behavioral analysis without requiring source code access or application recompilation.

The dynamic analysis capabilities are primarily implemented through two specialized tools: the Intruder system for advanced instrumentation and security bypass techniques, and the Android Tracer for automated method discovery and tracing. For information about platform-specific monitoring scripts that work with these tools, see [Monitoring Scripts](#6). For details about preparing applications for dynamic analysis, see [Application Preparation](#4).

## Architecture Overview

The dynamic analysis tools operate as standalone command-line utilities that integrate with the broader AppMon ecosystem through shared instrumentation techniques and data collection patterns. They serve as the primary interface between security analysts and target applications during runtime analysis.

### Dynamic Analysis Tool Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI_INTRUDER["appintruder.py<br/>Main Entry Point"]
        CLI_TRACER["android_tracer.py<br/>Tracer Entry Point"]
    end
    
    subgraph "Core Components"
        OPTS_PARSER["init_opts()<br/>Argument Processing"]
        SESSION_MGR["init_session()<br/>Device & Session Management"]
        SCRIPT_MERGER["merge_scripts()<br/>JavaScript Aggregation"]
        INJECTION_GEN["generate_injection()<br/>Payload Generation"]
    end
    
    subgraph "Frida Integration Layer"
        DEVICE_CONN["frida.get_usb_device()<br/>frida.get_local_device()"]
        PROCESS_ENUM["session.enumerate_processes()"]
        SCRIPT_CREATION["session.create_script()"]
        MESSAGE_HANDLER["on_message()<br/>Data Processing"]
    end
    
    subgraph "Target Platform Interface"
        IOS_TARGET["iOS Applications<br/>Objective-C Runtime"]
        ANDROID_TARGET["Android Applications<br/>Java/Dalvik Runtime"]
        MACOS_TARGET["macOS Applications<br/>Native Runtime"]
    end
    
    subgraph "Script Repository"
        JS_SCRIPTS["JavaScript Agents<br/>Platform-specific Hooks"]
        MERGED_TEMP["/tmp/merged.js<br/>Combined Script"]
    end
    
    %% CLI connections
    CLI_INTRUDER --> OPTS_PARSER
    CLI_TRACER --> OPTS_PARSER
    
    %% Core component flow
    OPTS_PARSER --> SESSION_MGR
    SESSION_MGR --> DEVICE_CONN
    SCRIPT_MERGER --> INJECTION_GEN
    INJECTION_GEN --> SCRIPT_CREATION
    
    %% Frida layer
    DEVICE_CONN --> PROCESS_ENUM
    SCRIPT_CREATION --> MESSAGE_HANDLER
    
    %% Target connections
    SCRIPT_CREATION --> IOS_TARGET
    SCRIPT_CREATION --> ANDROID_TARGET
    SCRIPT_CREATION --> MACOS_TARGET
    
    %% Script handling
    JS_SCRIPTS --> SCRIPT_MERGER
    SCRIPT_MERGER --> MERGED_TEMP
    MERGED_TEMP --> INJECTION_GEN
```

**Sources:** [intruder/appintruder.py:93-127](), [intruder/appintruder.py:184-240](), [tracer/android_tracer.py:33-49]()

## Data Flow During Runtime Analysis

The dynamic analysis process follows a structured workflow from target selection through data collection and reporting. The tools coordinate between the host system, target device, and injected JavaScript agents to provide comprehensive runtime visibility.

### Runtime Analysis Data Flow

```mermaid
flowchart TD
    subgraph "Target Selection"
        APP_DISCOVERY["list_processes()<br/>Process Enumeration"]
        TARGET_SELECT["Application Selection<br/>PID or Bundle ID"]
    end
    
    subgraph "Session Initialization"
        DEVICE_ATTACH["device.attach()<br/>Process Attachment"]
        SPAWN_HANDLING["device.spawn()<br/>Process Spawning"]
        BUNDLE_RESOLUTION["getBundleID()<br/>Identifier Resolution"]
    end
    
    subgraph "Script Preparation"
        SCRIPT_MERGE["merge_scripts()<br/>Combine JS Files"]
        INJECTION_BUILD["generate_injection()<br/>Create Payload"]
        TEMP_STORAGE["/tmp/merged.js<br/>Temporary Script"]
    end
    
    subgraph "Runtime Instrumentation"
        SCRIPT_INJECT["session.create_script()<br/>Agent Injection"]
        HOOK_INSTALLATION["JavaScript Agent Execution<br/>API Hook Installation"]
        PROCESS_RESUME["device.resume()<br/>Process Continuation"]
    end
    
    subgraph "Data Collection"
        API_INTERCEPT["API Call Interception<br/>Method Arguments & Returns"]
        MESSAGE_SEND["send() Calls<br/>JSON Payload Transmission"]
        MESSAGE_RECEIVE["on_message()<br/>Host-side Processing"]
    end
    
    subgraph "Analysis Output"
        CONSOLE_OUTPUT["Terminal Display<br/>Real-time Logging"]
        TRACE_GENERATION["Method Trace Files<br/>__handlers__ Directory"]
        STATUS_TRACKING["Progress Indicators<br/>Completion Signals"]
    end
    
    %% Flow connections
    APP_DISCOVERY --> TARGET_SELECT
    TARGET_SELECT --> DEVICE_ATTACH
    TARGET_SELECT --> SPAWN_HANDLING
    SPAWN_HANDLING --> BUNDLE_RESOLUTION
    
    DEVICE_ATTACH --> SCRIPT_MERGE
    BUNDLE_RESOLUTION --> SCRIPT_MERGE
    SCRIPT_MERGE --> TEMP_STORAGE
    TEMP_STORAGE --> INJECTION_BUILD
    INJECTION_BUILD --> SCRIPT_INJECT
    
    SCRIPT_INJECT --> HOOK_INSTALLATION
    HOOK_INSTALLATION --> PROCESS_RESUME
    PROCESS_RESUME --> API_INTERCEPT
    
    API_INTERCEPT --> MESSAGE_SEND
    MESSAGE_SEND --> MESSAGE_RECEIVE
    MESSAGE_RECEIVE --> CONSOLE_OUTPUT
    MESSAGE_RECEIVE --> TRACE_GENERATION
    MESSAGE_RECEIVE --> STATUS_TRACKING
```

**Sources:** [intruder/appintruder.py:61-64](), [intruder/appintruder.py:242-263](), [tracer/android_tracer.py:158-171]()

## Intruder System

The Intruder system (`appintruder.py`) serves as AppMon's primary dynamic instrumentation engine, providing comprehensive runtime analysis capabilities across iOS, Android, and macOS platforms. It functions as a command-line utility that coordinates Frida-based script injection with flexible script management and cross-platform session handling.

### Core Components

| Component | Function | Key Methods |
|-----------|----------|-------------|
| Argument Parser | Command-line interface management | `init_opts()` |
| Session Manager | Device connection and process attachment | `init_session()`, `getBundleID()` |
| Script Engine | JavaScript payload preparation and injection | `merge_scripts()`, `generate_injection()` |
| Message Handler | Runtime data processing and display | `on_message()` |

### Platform Support Matrix

The Intruder system provides differentiated capabilities based on target platform characteristics:

| Platform | Connection Method | Process Identification | Spawning Support |
|----------|------------------|----------------------|------------------|
| iOS | `frida.get_usb_device()` | Bundle ID resolution | Yes |
| Android | `frida.get_usb_device()` | Package name | Yes |
| macOS | `frida.get_local_device()` | Process name/Bundle ID | Yes |

### Session Lifecycle Management

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant INTRUDER as "appintruder.py"
    participant FRIDA as "Frida Framework"
    participant TARGET as "Target Process"
    
    CLI->>INTRUDER: "Launch with arguments"
    INTRUDER->>INTRUDER: "init_opts()<br/>Parse arguments"
    INTRUDER->>FRIDA: "get_usb_device() or<br/>get_local_device()"
    FRIDA-->>INTRUDER: "Device handle"
    
    alt Spawn Mode
        INTRUDER->>FRIDA: "device.spawn([bundle_id])"
        FRIDA-->>INTRUDER: "Process PID"
        INTRUDER->>FRIDA: "device.attach(pid)"
    else Attach Mode
        INTRUDER->>FRIDA: "device.attach(app_name)"
    end
    
    FRIDA-->>INTRUDER: "Session object"
    INTRUDER->>INTRUDER: "merge_scripts()<br/>generate_injection()"
    INTRUDER->>FRIDA: "session.create_script(payload)"
    FRIDA-->>INTRUDER: "Script object"
    INTRUDER->>FRIDA: "script.load()"
    
    opt Spawn Mode
        INTRUDER->>FRIDA: "device.resume(pid)"
    end
    
    loop Runtime Analysis
        TARGET->>FRIDA: "Hooked API calls"
        FRIDA->>INTRUDER: "on_message() callbacks"
        INTRUDER->>CLI: "Display results"
    end
    
    CLI->>INTRUDER: "SIGINT (Ctrl+C)"
    INTRUDER->>FRIDA: "script.unload()<br/>session.detach()"
    INTRUDER->>INTRUDER: "_exit_()<br/>Cleanup"
```

**Sources:** [intruder/appintruder.py:184-240](), [intruder/appintruder.py:242-263](), [intruder/appintruder.py:40-48]()

## Android Tracer

The Android Tracer (`android_tracer.py`) provides specialized capabilities for automated Java class discovery and method instrumentation on Android applications. It operates in two phases: discovery and tracing, enabling analysts to identify and monitor specific method calls within the Android runtime environment.

### Discovery Phase Architecture

The tracer implements wildcard-based search functionality to locate classes and methods within the Android application's loaded class space:

| Search Type | Trigger Condition | JavaScript Template |
|-------------|-------------------|-------------------|
| Class Enumeration | Method name empty or not provided | `Java.enumerateLoadedClassesSync()` |
| Method Discovery | Both class and method patterns provided | `Java.enumerateLoadedClasses()` with method introspection |

### Method Tracing Implementation

```mermaid
graph TB
    subgraph "Search Phase"
        PATTERN_INPUT["Class/Method Patterns<br/>Wildcard Support"]
        SEARCH_SCRIPT["build_search_script()<br/>JavaScript Generation"]
        CLASS_ENUM["Java.enumerateLoadedClasses()<br/>Runtime Discovery"]
    end
    
    subgraph "Discovery Processing"
        WILDCARD_MATCH["wildcard_search()<br/>Pattern Matching"]
        METHOD_INTROSPECT["handle.class.getMethods()<br/>Reflection Analysis"]
        OVERLOAD_COUNT["overloads.length<br/>Variant Enumeration"]
    end
    
    subgraph "Candidate Collection"
        CANDIDATE_STORE["classCandidates[]<br/>Result Storage"]
        PAYLOAD_FORMAT["JSON Payload<br/>className, methodName, overloads"]
        MESSAGE_SEND["send() to Host<br/>Discovery Results"]
    end
    
    subgraph "Trace Generation"
        OVERLOAD_ENUM["enumerate_overloads()<br/>Hook Generation"]
        TRACE_TEMPLATE["Instrumentation Template<br/>Argument Type Detection"]
        HANDLER_OUTPUT["__handlers__/<script>.js<br/>Persistent Scripts"]
    end
    
    subgraph "Runtime Tracing"
        HOOK_INSTALL["Method Hook Installation<br/>Overload-specific"]
        ARG_ANALYSIS["getType() Function<br/>Parameter Inspection"]
        TRACE_OUTPUT["Method Call Logging<br/>Caller Context"]
    end
    
    %% Flow connections
    PATTERN_INPUT --> SEARCH_SCRIPT
    SEARCH_SCRIPT --> CLASS_ENUM
    CLASS_ENUM --> WILDCARD_MATCH
    WILDCARD_MATCH --> METHOD_INTROSPECT
    METHOD_INTROSPECT --> OVERLOAD_COUNT
    
    OVERLOAD_COUNT --> CANDIDATE_STORE
    CANDIDATE_STORE --> PAYLOAD_FORMAT
    PAYLOAD_FORMAT --> MESSAGE_SEND
    
    MESSAGE_SEND --> OVERLOAD_ENUM
    OVERLOAD_ENUM --> TRACE_TEMPLATE
    TRACE_TEMPLATE --> HANDLER_OUTPUT
    
    HANDLER_OUTPUT --> HOOK_INSTALL
    HOOK_INSTALL --> ARG_ANALYSIS
    ARG_ANALYSIS --> TRACE_OUTPUT
```

**Sources:** [tracer/android_tracer.py:73-156](), [tracer/android_tracer.py:173-208](), [tracer/android_tracer.py:210-295]()

### Argument Type Detection System

The Android Tracer implements sophisticated argument type detection to provide meaningful trace output. The `getType()` function handles multiple Java type categories:

| Type Category | Detection Method | Output Format |
|---------------|------------------|---------------|
| Java Objects | `arg.getClass().toString()` | Fully qualified class name |
| Primitive Strings | `typeof arg === "string"` | "String" |
| Numbers | `typeof arg === "number"` | "Number" |
| Booleans | `typeof arg === "boolean"` | "Boolean" |
| Arrays | `arg.length` property | "Array" |
| Generic Objects | `typeof arg === "object"` | "Object" |

**Sources:** [tracer/android_tracer.py:220-288]()

## Integration with AppMon Core

The dynamic analysis tools integrate with the broader AppMon framework through standardized data formats and shared instrumentation patterns. While they operate as standalone utilities, they follow the same architectural principles used by the main AppMon orchestrator for consistency and interoperability.

### Message Protocol Compatibility

Both tools implement compatible message handling that aligns with AppMon's data collection patterns:

```mermaid
graph LR
    subgraph "JavaScript Agents"
        SEND_CALLS["send() Function Calls<br/>JSON Payloads"]
        STATUS_MSGS["Status Messages<br/>start/end Indicators"]
    end
    
    subgraph "Python Message Handlers"
        ON_MESSAGE["on_message() Function<br/>Type Classification"]
        PAYLOAD_PARSE["json.loads()<br/>Data Extraction"]
        CONSOLE_OUT["Terminal Output<br/>Formatted Display"]
    end
    
    subgraph "Data Structures"
        TRACE_FORMAT["Method Trace Format<br/>className, methodName, caller"]
        STATUS_FORMAT["Status Format<br/>type, status, payload"]
        ERROR_FORMAT["Error Format<br/>stack, message, type"]
    end
    
    SEND_CALLS --> ON_MESSAGE
    STATUS_MSGS --> ON_MESSAGE
    ON_MESSAGE --> PAYLOAD_PARSE
    PAYLOAD_PARSE --> TRACE_FORMAT
    PAYLOAD_PARSE --> STATUS_FORMAT
    PAYLOAD_PARSE --> ERROR_FORMAT
    TRACE_FORMAT --> CONSOLE_OUT
    STATUS_FORMAT --> CONSOLE_OUT
    ERROR_FORMAT --> CONSOLE_OUT
```

**Sources:** [intruder/appintruder.py:50-59](), [tracer/android_tracer.py:60-71](), [intruder/scripts/iOS/installCACert.js:29-38]()

---

