<!-- source: DeepWiki mcp.deepwiki.com · repo chame1eon/jnitrace · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the overall architecture of JNITrace, explaining how its Python and JavaScript components interact to provide JNI call tracing functionality in Android applications. It covers the high-level system design, component relationships, and the fundamental mechanisms that enable JNI interception. For more specific details about the JNI tracing mechanism itself, see [JNI Tracing Mechanism](#2.1).

## High-Level Architecture Overview

JNITrace follows a dual-language architecture that leverages both Python and JavaScript/TypeScript to provide its functionality:

```mermaid
graph TD
    subgraph "Host Computer"
        CLI["jnitrace CLI (Python)"]
        FridaClient["Frida Client API"]
        Output["Console/JSON Output"]
    end
    
    subgraph "Android Device"
        FridaServer["Frida Server"]
        subgraph "Target Application"
            Java["Java Code"]
            JNI["JNI Layer"]
            Native["Native Libraries (.so)"]
        end
    end
    
    CLI -->|"Connects via"| FridaClient
    FridaClient -->|"Communicates with"| FridaServer
    FridaServer -->|"Injects"| JNIScript["jnitrace.js Script"]
    JNIScript -->|"Creates Shadow"| JNIEnv["Shadow JNIEnv"]
    JNIEnv -->|"Intercepts"| JNI
    JNI -->|"Calls"| Native
    Java <-->|"Interacts via JNI"| JNI
    JNIScript -->|"Reports call data"| FridaClient
    FridaClient -->|"Returns data"| CLI
    CLI -->|"Formats"| Output
```

Sources: [setup.py:1-52](), [package.json:1-25](), [README.md:123-136]()

## Component Structure

JNITrace consists of two main components:

1. **Python Component**: Provides the user interface and orchestrates the tracing process
2. **JavaScript Component**: Performs the actual interception and monitoring of JNI calls

```mermaid
graph TD
    subgraph "JNITrace System"
        subgraph "Python Component"
            CLI["jnitrace.py"]
            ArgParser["Command-Line Parser"]
            Formatter["TraceFormatter"]
            FridaPython["Frida Python API"]
        end
        
        subgraph "JavaScript Component"
            MainScript["main.ts"]
            JNIInterceptor["JNIInterceptor"]
            DataTransport["DataTransport"]
            ShadowJNIEnv["Shadow JNIEnv Creator"]
            MethodTracker["Method Signature Tracker"]
        end
    end
    
    CLI --> ArgParser
    CLI --> Formatter
    CLI --> FridaPython
    FridaPython -->|"Loads and injects"| MainScript
    MainScript --> JNIInterceptor
    JNIInterceptor --> ShadowJNIEnv
    JNIInterceptor --> MethodTracker
    JNIInterceptor --> DataTransport
    DataTransport -->|"Sends data back to"| FridaPython
```

Sources: [setup.py:9-52](), [package.json:6-14](), [README.md:130-140]()

## Integration and Build Workflow

The JNITrace project maintains separate but integrated Python and TypeScript/JavaScript components. The TypeScript code is compiled into JavaScript and then bundled with the Python package:

```mermaid
graph LR
    subgraph "Development"
        TS["TypeScript Source"]
        JS["Compiled JavaScript"]
        PY["Python Source"]
        PKG["Python Package"]
    end
    
    subgraph "Deployment"
        PyPI["PyPI Repository"]
        User["User Installation"]
    end
    
    TS -->|"frida-compile"| JS
    JS -->|"bundle into"| PKG
    PY -->|"include in"| PKG
    PKG -->|"publish to"| PyPI
    PyPI -->|"pip install"| User
```

Sources: [setup.py:40-43](), [package.json:8-11](), [README.md:88-98]()

## How Python and JavaScript Components Interact

The interaction between the Python and JavaScript components is facilitated through Frida's script injection and message handling mechanisms:

```mermaid
sequenceDiagram
    participant User
    participant CLI as jnitrace CLI
    participant Frida as Frida Framework
    participant JNIScript as jnitrace.js
    participant JNIEnv as JNI Environment
    
    User->>CLI: Execute with parameters
    CLI->>CLI: Parse arguments
    CLI->>Frida: Connect to device/emulator
    CLI->>Frida: Load jnitrace.js script
    Frida->>JNIScript: Inject into target process
    JNIScript->>JNIScript: Set up interceptors
    JNIScript->>JNIEnv: Create shadow JNIEnv
    Note over JNIEnv: Intercepts calls through trampolines
    JNIEnv->>JNIScript: Call detected
    JNIScript->>JNIScript: Process call data
    JNIScript->>Frida: Send message with call data
    Frida->>CLI: Forward message
    CLI->>CLI: Format trace data
    CLI->>User: Display formatted output
```

Sources: [README.md:27-36](), [README.md:100-122](), [setup.py:44-48]()

## Core Technical Mechanisms

### Shadow JNIEnv Structure

JNITrace uses a shadow JNIEnv structure to intercept JNI calls:

```mermaid
graph TD
    subgraph "Original App Flow"
        App["Android App"] -->|"Uses"| OrigJNIEnv["Original JNIEnv"]
        OrigJNIEnv -->|"Calls"| JNIFUNC["JNI Functions"]
    end
    
    subgraph "JNITrace Interception"
        AppWithTrace["Android App w/JNITrace"] -->|"Uses"| ShadowJNIEnv["Shadow JNIEnv"]
        ShadowJNIEnv -->|"Contains"| Trampolines["Function Trampolines"]
        Trampolines -->|"Intercept calls"| Callbacks["NativeCallbacks"]
        Callbacks -->|"Log call data"| DataCapture["Data Capture"]
        Callbacks -->|"Eventually call"| JNIFUNC
        DataCapture -->|"Send to"| PythonCLI["Python CLI"]
    end
```

Sources: [README.md:130-136]()

### Method Signature Tracking

To handle variadic arguments in JNI calls, JNITrace monitors method lookups:

```mermaid
graph TD
    subgraph "Method Signature Tracking"
        GetMethodID["GetMethodID/GetStaticMethodID"] -->|"Intercepted by"| JNIInterceptor
        JNIInterceptor -->|"Extracts"| MethodSignature["Method Signature"]
        MethodSignature -->|"Stored in"| SignatureCache["Signature Cache"]
        
        JavaMethodCall["Java Method Call"] -->|"Intercepted by"| CallInterceptor["Call Interceptor"]
        CallInterceptor -->|"Looks up"| SignatureCache
        SignatureCache -->|"Provides signature for"| ArgumentExtractor["Argument Extractor"]
        ArgumentExtractor -->|"Creates dynamic"| MethodCallback["Method-Specific Callback"]
        MethodCallback -->|"Handles"| JavaMethodCall
    end
```

Sources: [README.md:136-155]()

## Data Flow Through the System

```mermaid
graph TD
    subgraph "JNI Call Flow"
        JNICall["JNI Call"] -->|"Intercepted by"| Trampoline["Function Trampoline"]
        Trampoline -->|"Calls"| NativeCallback["Frida NativeCallback"]
        NativeCallback -->|"Records"| CallData["Call Data"]
        NativeCallback -->|"Executes original"| OriginalFunction["Original Function"]
        OriginalFunction -->|"Returns result to"| NativeCallback
        NativeCallback -->|"Records"| ReturnData["Return Data"]
        ReturnData -->|"Combined with"| CallData
        CallData -->|"Sent through"| MessageAPI["Frida Message API"]
        MessageAPI -->|"Received by"| PythonClient["Python Client"]
        PythonClient -->|"Formatted by"| TraceFormatter["TraceFormatter"]
        TraceFormatter -->|"Displayed as"| ConsoleOutput["Console Output"]
        TraceFormatter -->|"Optionally stored as"| JSONOutput["JSON Output"]
    end
```

Sources: [README.md:100-122]()

## Build and Package Architecture

JNITrace is built as a Python package that contains a bundled JavaScript component:

```mermaid
graph TD
    subgraph "Source Code"
        TS["TypeScript Files"]
        PY["Python Files"]
    end
    
    subgraph "Build Process"
        NPM["npm build script"]
        FridaCompile["frida-compile"]
        PythonSetup["setup.py"]
    end
    
    subgraph "Output"
        JS["Compiled JavaScript"]
        PythonPackage["Python Package"]
        PyPI["PyPI Repository"]
    end
    
    TS -->|"Input to"| NPM
    NPM -->|"Runs"| FridaCompile
    FridaCompile -->|"Produces"| JS
    JS -->|"Bundled into"| PythonPackage
    PY -->|"Included in"| PythonPackage
    PythonSetup -->|"Creates"| PythonPackage
    PythonPackage -->|"Published to"| PyPI
```

Sources: [setup.py:9-52](), [package.json:8-11](), [README.md:88-98]()

## Integration with Frida Framework

JNITrace is built on top of the Frida dynamic instrumentation framework, which provides the core capabilities for injecting and executing code within target applications:

```mermaid
graph TD
    subgraph "JNITrace"
        CLI["jnitrace CLI"]
        JNIScript["jnitrace.js"]
    end
    
    subgraph "Frida Framework"
        FridaPython["Frida Python API"]
        FridaGum["Frida Gum Library"]
        FridaServer["Frida Server"]
        Injector["Process Injector"]
    end
    
    subgraph "Target App"
        AndroidApp["Android Application"]
        NativeLibs["Native Libraries"]
        JavaVM["Java VM"]
    end
    
    CLI -->|"Uses"| FridaPython
    FridaPython -->|"Communicates with"| FridaServer
    FridaServer -->|"Uses"| Injector
    Injector -->|"Injects into"| AndroidApp
    JNIScript -->|"Uses"| FridaGum
    JNIScript -->|"Loaded by"| Injector
    AndroidApp -->|"Loads"| NativeLibs
    AndroidApp -->|"Runs on"| JavaVM
    NativeLibs -->|"Interact with"| JavaVM
```

Sources: [setup.py:35-39](), [package.json:13-14](), [README.md:19-23]()

## Architecture Summary

JNITrace uses a dual-language architecture where Python provides the user interface and Frida integration, while JavaScript/TypeScript provides the dynamic instrumentation capabilities. The key innovation in JNITrace is the shadow JNIEnv approach that allows efficient interception of JNI calls without overloading the application. By monitoring method lookups, JNITrace can dynamically adapt to handle various method signatures, including those with variadic arguments.

Sources: [README.md:123-155]()

---

