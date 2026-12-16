<!-- source: DeepWiki mcp.deepwiki.com · repo chame1eon/jnitrace · page 4 JavaScript Components · fetched 2026-11-16 -->

# JavaScript Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jnitrace/src/main.ts](jnitrace/src/main.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the JavaScript/TypeScript components of JNITrace, which form the core instrumentation layer that performs the actual JNI interception inside target Android applications. These components are injected into the target process by the Python CLI (covered in [Python Components](#3)) and use Frida's JavaScript API to intercept and analyze JNI function calls.

## Overview

The JavaScript components of JNITrace are written in TypeScript and compiled into JavaScript for injection into the target Android application. They are responsible for:

1. Intercepting JNI function calls via function hooking
2. Capturing method arguments and return values 
3. Processing and transporting trace data back to the Python component
4. Monitoring library loading events

```mermaid
graph TD
    subgraph "JavaScript Components"
        JNIInterceptor["JNIInterceptor"]
        DataTransport["DataTransport"]
        LibraryWatcher["JNILibraryWatcher"]
        MethodData["MethodData"]
        
        JNIInterceptor -->|"Intercepts calls"| JNI["JNI Functions"]
        JNIInterceptor -->|"Processes data with"| DataTransport
        DataTransport -->|"Uses"| MethodData
        LibraryWatcher -->|"Monitors"| Libraries["Native Libraries"]
        LibraryWatcher -->|"Notifies"| JNIInterceptor
    end
    
    Python["Python CLI"] -->|"Injects"| JNIInterceptor
    DataTransport -->|"Reports to"| Python
```

Sources: [jnitrace/src/main.ts:1-12](), [package.json:13-14]()

## Component Architecture

The JavaScript components follow a modular architecture centered around the core interception mechanism provided by the `jnitrace-engine` package. The main module orchestrates the interaction between these components.

```mermaid
graph TD
    subgraph "Frida Runtime"
        Frida["Frida API"]
    end

    subgraph "jnitrace-engine Module"
        JNIInterceptorEngine["JNIInterceptor"]
        LibraryWatcherEngine["JNILibraryWatcher"]
        Config["Config/ConfigBuilder"]
        Callbacks["JNIInvocationCallback"]
    end

    subgraph "jnitrace Module"
        Main["main.ts"]
        TransportModule["data_transport.ts"]
        MethodDataModule["method_data.ts"]

        Main -->|"Uses"| TransportModule
        Main -->|"Uses"| MethodDataModule
    end

    Main -->|"Configures & uses"| JNIInterceptorEngine
    Main -->|"Configures"| LibraryWatcherEngine
    Main -->|"Implements"| Callbacks
    Main -->|"Receives"| Config
    
    LibraryWatcherEngine -.->|"Event callbacks"| Main
    JNIInterceptorEngine -.->|"Method callbacks"| Main
    
    Frida -->|"Provides API"| JNIInterceptorEngine
    Frida -->|"Provides API"| LibraryWatcherEngine
```

Sources: [jnitrace/src/main.ts:1-7](), [package.json:13-14]()

## Core Components

### JNIInterceptor

The JNIInterceptor is the central component responsible for attaching to JNI functions and intercepting their calls. It creates hooks for both JNIEnv methods (used by native code to call Java methods) and JavaVM methods (used to manage JNI runtime state).

Key features:
- Attaches to over 200 different JNI functions
- Uses callback-based interception model
- Captures arguments on function entry and return values on exit
- Supports backtrace generation for call stack analysis

```mermaid
flowchart TD
    subgraph "JNIInterceptor"
        attach["JNIInterceptor.attach()"]
        EnvCallback["jniEnvCallback"]
        VMCallback["javaVMCallback"]
    end
    
    subgraph "Target Application"
        JNIEnv["JNIEnv Functions"]
        JavaVM["JavaVM Functions"]
    end
    
    attach -->|"Hooks"| JNIEnv
    attach -->|"Hooks"| JavaVM
    JNIEnv -.->|"Triggers"| EnvCallback
    JavaVM -.->|"Triggers"| VMCallback
    EnvCallback -->|"Reports via"| DataTransport["DataTransport"]
    VMCallback -->|"Reports via"| DataTransport
```

Sources: [jnitrace/src/main.ts:55-81](), [jnitrace/src/main.ts:83-318]()

### DataTransport

The DataTransport class is responsible for processing and transmitting JNI interception data back to the Python CLI. It formats the captured data and applies filtering rules to limit output based on user-defined criteria.

Key features:
- Handles both JNIEnv and JavaVM calls
- Applies include/exclude filters to control trace verbosity
- Formats method argument data for transmission
- Sends structured trace data via Frida IPC messaging

Sources: [jnitrace/src/main.ts:8](), [jnitrace/src/main.ts:11](), [jnitrace/src/main.ts:63-65](), [jnitrace/src/main.ts:77-79]()

### JNILibraryWatcher

The JNILibraryWatcher monitors the loading of native libraries in the target application. It provides notifications when specified libraries are loaded, enabling selective tracing of JNI calls from specific libraries.

Key features:
- Monitors dynamic library loading events
- Filters libraries based on user configuration
- Notifies the Python CLI when tracked libraries are loaded
- Enables targeted analysis of specific native components

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Loader as "Native Library Loader"
    participant Watcher as "JNILibraryWatcher"
    participant Config as "Config"
    participant Transport as "Python CLI"
    
    App->>Loader: Load native library
    Loader->>Watcher: Library loaded event
    Watcher->>Config: Check library filters
    
    alt Library matches filter
        Watcher->>Transport: Send tracked_library message
        Transport->>Transport: Begin tracing library
    else Library doesn't match
        Watcher->>Watcher: Ignore library
    end
```

Sources: [jnitrace/src/main.ts:1](), [jnitrace/src/main.ts:14-53]()

## Supporting Classes

### MethodData

The MethodData class encapsulates information about intercepted JNI method calls, including the method definition, arguments, return values, and related Java method information. It serves as a data structure for organizing intercepted call information before transmission.

Key responsibilities:
- Stores intercepted method details
- Formats arguments for readability and analysis
- Associates JNI method calls with their Java counterparts
- Provides a consistent data representation for transport

Sources: [jnitrace/src/main.ts:7](), [jnitrace/src/main.ts:60-62](), [jnitrace/src/main.ts:74-76]()

## Initialization and Configuration Flow

The JavaScript components follow a specific initialization sequence to establish the interception environment:

```mermaid
sequenceDiagram
    participant Python as "Python CLI"
    participant Frida as "Frida"
    participant JS as "JavaScript Components"
    participant JNI as "JNI Functions"
    
    Python->>Frida: Load script
    Frida->>JS: Initialize script
    JS->>JS: Setup JNILibraryWatcher
    
    Note over JS: Wait for config message
    Python->>JS: Send config message
    JS->>JS: Create ConfigBuilder
    JS->>JS: Build Config
    JS->>JS: Configure filters
    
    JS->>JNI: Attach to JNIEnv functions
    JS->>JNI: Attach to JavaVM functions
    
    Note over JS,JNI: Interception Ready
    
    JNI-->>JS: JNI call detected
    JS-->>JS: Process data
    JS-->>Python: Report call data
```

Sources: [jnitrace/src/main.ts:10-53](), [jnitrace/src/main.ts:83-318]()

## Function Hooking Mechanism

JNITrace establishes hooks for a comprehensive set of JNI functions. The interception process follows this pattern:

1. The JNIInterceptor attaches to JNI function entry points
2. When a function is called, the `onEnter` callback captures arguments
3. After the original function executes, the `onLeave` callback captures the return value
4. The DataTransport processes and sends the complete call data

```mermaid
graph TD
    subgraph "Hooking Process"
        Attach["JNIInterceptor.attach()"]
        OnEnter["Callback.onEnter()"]
        Original["Original JNI Function"]
        OnLeave["Callback.onLeave()"]
        Report["DataTransport.report*Call()"]
    end
    
    App["Native Code"] -->|"1. Calls JNI function"| Trampoline["Frida Function Hook"]
    Trampoline -->|"2. Triggers"| OnEnter
    OnEnter -->|"3. Stores args"| Trampoline
    Trampoline -->|"4. Calls"| Original
    Original -->|"5. Returns to"| Trampoline
    Trampoline -->|"6. Triggers"| OnLeave
    OnLeave -->|"7. Creates"| MethodData["MethodData"]
    MethodData -->|"8. Passed to"| Report
    Report -->|"9. Sends to Python"| PythonCLI["Python CLI"]
    Trampoline -->|"10. Returns to"| App
```

Sources: [jnitrace/src/main.ts:55-81](), [jnitrace/src/main.ts:83-318]()

## Integration with the JNI Environment

The JavaScript components directly interact with the Java Native Interface environment by creating a shadow JNIEnv structure and intercepting function pointers:

```mermaid
graph TD
    subgraph "Native Application"
        NativeCode["Native C/C++ Code"]
        OriginalJNIEnv["Original JNIEnv"]
    end
    
    subgraph "JNITrace JavaScript"
        ShadowJNIEnv["Shadow JNIEnv"]
        Trampolines["Function Trampolines"]
        Callbacks["JNI Callbacks"]
    end
    
    subgraph "Java VM"
        JavaInterface["Java Interface"]
    end
    
    NativeCode -->|"Calls JNI functions through"| OriginalJNIEnv
    OriginalJNIEnv -.->|"Redirected to"| ShadowJNIEnv
    ShadowJNIEnv -->|"Invokes"| Trampolines
    Trampolines -->|"Call"| Callbacks
    Callbacks -->|"Process & record"| Transport["DataTransport"]
    Callbacks -->|"Call original"| OriginalJNIEnv
    OriginalJNIEnv -->|"Interact with"| JavaInterface
```

Sources: [jnitrace/src/main.ts:55-81](), [jnitrace/src/main.ts:83-318]()

## JNI Function Coverage

JNITrace's JavaScript components intercept a comprehensive set of JNI functions across several categories:

| Category | Example Functions | Purpose |
|----------|------------------|---------|
| Reference Management | `NewGlobalRef`, `DeleteLocalRef` | Track object references across JNI boundary |
| Class Operations | `FindClass`, `GetObjectClass` | Monitor class loading and inspection |
| Method Operations | `GetMethodID`, `CallObjectMethod` | Track method resolution and invocation |
| Field Operations | `GetFieldID`, `SetIntField` | Monitor field access and modification |
| String Operations | `NewString`, `GetStringUTFChars` | Track string creation and manipulation |
| Array Operations | `NewIntArray`, `GetByteArrayElements` | Monitor array creation and access |
| Exception Handling | `ExceptionOccurred`, `ExceptionClear` | Track exception flow across JNI |
| VM Management | `AttachCurrentThread`, `GetEnv` | Monitor JNI environment creation |

Sources: [jnitrace/src/main.ts:83-318]()

## Communication with Python Components

The JavaScript components communicate with the Python CLI through Frida's message passing system:

```mermaid
sequenceDiagram
    participant Python as "Python CLI"
    participant JS as "JavaScript Components"
    
    Note over JS: Script loaded
    
    Python->>JS: Send "config" message
    Note over JS: Configuration received
    JS->>JS: Configure tracing
    
    Note over JS: Library loaded
    JS->>Python: Send "tracked_library" message
    
    Note over JS: JNI call intercepted
    JS->>Python: Send trace data
    
    Note over Python: Format and display trace
```

Sources: [jnitrace/src/main.ts:16-38](), [jnitrace/src/main.ts:46-50]()

## Usage in the JNITrace Workflow

Within the overall JNITrace system, the JavaScript components perform the following roles:

1. **Initialization**: Receive configuration from Python CLI
2. **Library Monitoring**: Notify when target libraries are loaded
3. **Function Hooking**: Intercept JNI function calls
4. **Data Collection**: Capture call arguments and return values
5. **Data Transport**: Send trace data back to Python CLI

For more information on how these components are leveraged by the Python CLI, see [Python Components](#3). For details on the specific interception mechanisms, see [JNI Tracing Mechanism](#2.1).

Sources: [jnitrace/src/main.ts:1-319]()

---

