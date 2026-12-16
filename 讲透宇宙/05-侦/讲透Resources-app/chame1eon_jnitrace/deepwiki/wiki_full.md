# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [setup.py](setup.py)

</details>



This document provides an introduction to jnitrace, a specialized tool for tracing Java Native Interface (JNI) API calls in Android applications. jnitrace helps reverse engineers and security researchers analyze how Android apps interact with native code through the JNI.

## What is jnitrace?

jnitrace is a dynamic analysis tool that intercepts and monitors JNI function calls between Java and native code in Android applications. Similar to tools like frida-trace or strace, but specifically focused on the JNI layer, jnitrace provides visibility into an otherwise difficult-to-analyze part of Android applications.

```mermaid
graph TD
    subgraph "jnitrace"
        CLI["Python CLI Component"]
        JSEngine["JavaScript Tracing Engine"]
    end
    
    subgraph "Android Application"
        Java["Java Code"]
        JNILayer["JNI Layer"]
        Native["Native Libraries (.so)"]
    end
    
    CLI -->|"Controls"| JSEngine
    JSEngine -->|"Intercepts"| JNILayer
    Java <-->|"Calls via JNI"| JNILayer
    JNILayer <-->|"Executes"| Native
    JSEngine -->|"Reports data"| CLI
```

Sources: [setup.py:11-12](), [README.md:1-9]()

## Key Features

jnitrace provides several capabilities for analyzing JNI usage in Android applications:

- Tracing JNI API calls from specific native libraries or all libraries
- Displaying arguments and return values for JNI functions
- Generating backtraces to understand the call context
- Filtering traces by method name or library exports
- Exporting trace data to JSON for post-processing
- Supporting custom Frida scripts for pre and post-loading customization

```mermaid
graph TD
    subgraph "Core jnitrace Features"
        A["Library Filtering"]
        B["Method Tracing"]
        C["Argument Capture"]
        D["Return Value Inspection"]
        E["Backtrace Generation"]
        F["Export to JSON"]
        G["Custom Script Support"]
    end
    
    User(["User"]) --> CLI["jnitrace CLI"]
    CLI --> A & B & C & D & E & F & G
    
    subgraph "Command Line Options"
        O1["-l: Libraries to trace"]
        O2["-m: Attach mode"]
        O3["-b: Backtrace mode"]
        O4["-i/-e: Method filters"]
        O5["-I/-E: Export filters"]
        O6["-o: JSON output"]
        O7["-p/-a: Custom scripts"]
    end
    
    CLI --- O1 & O2 & O3 & O4 & O5 & O6 & O7
```

Sources: [README.md:32-58](), [CHANGELOG.md:7-82]()

## System Architecture

jnitrace consists of two main components:

1. **Python CLI Component**: Provides the command-line interface, handles argument parsing, communicates with Frida, and formats/displays trace output
2. **JavaScript/TypeScript Tracing Engine**: Gets injected into the target application via Frida to perform the actual interception of JNI calls

```mermaid
sequenceDiagram
    participant User
    participant PyJNITrace as "jnitrace.py (CLI)"
    participant FridaClient as "Frida Client"
    participant FridaServer as "Frida Server"
    participant JSEngine as "jnitrace.js (Tracer)"
    participant TargetApp as "Android App"
    
    User->>PyJNITrace: Run with options
    PyJNITrace->>FridaClient: Connect to device
    FridaClient->>FridaServer: Establish connection
    PyJNITrace->>FridaClient: Load jnitrace.js
    FridaClient->>FridaServer: Inject script
    FridaServer->>TargetApp: Inject jnitrace.js
    JSEngine->>TargetApp: Create shadow JNIEnv
    TargetApp->>JSEngine: JNI calls intercepted
    JSEngine->>FridaServer: Send trace data
    FridaServer->>FridaClient: Forward data
    FridaClient->>PyJNITrace: Process data
    PyJNITrace->>User: Display formatted output
```

Sources: [setup.py:34-48](), [package.json:3-14]()

## JNI Tracing Mechanism

jnitrace employs a sophisticated approach to efficiently trace JNI calls without causing performance issues. The key concept is the "shadow JNIEnv" - a custom implementation of the JNI environment that contains function trampolines to intercept and monitor JNI API calls.

```mermaid
graph TD
    subgraph "JNITrace Interception Mechanism"
        App["Android App"] -->|"Makes JNI call"| ShadowJNIEnv["Shadow JNIEnv"]
        ShadowJNIEnv -->|"Contains"| Trampolines["Function Trampolines"]
        Trampolines -->|"Use"| NativeCallbacks["Frida NativeCallbacks"]
        NativeCallbacks -->|"Extract + Log"| Args["Arguments & Return Values"]
        NativeCallbacks -->|"Eventually call"| RealJNIEnv["Real JNIEnv Functions"]
        RealJNIEnv -->|"Return to"| App
        
        subgraph "Method Signature Management"
            GetMethodID["GetMethodID tracking"]
            MethodCache["Method Signature Cache"]
            DynamicCallbacks["Dynamic NativeCallbacks"]
        end
        
        GetMethodID -->|"Builds"| MethodCache
        MethodCache -->|"Used by"| DynamicCallbacks
        DynamicCallbacks -->|"Used for"| VariadicMethods["Variadic Methods"]
    end
```

Sources: [README.md:123-162]()

For a more detailed explanation of the JNI tracing mechanism, see [JNI Tracing Mechanism](#2.1).

## Integration with Android Reverse Engineering

jnitrace fills an important gap in the Android reverse engineering toolkit by providing visibility into JNI interactions. It complements static analysis tools by showing the actual runtime behavior of native code.

### When to Use jnitrace

- When investigating how an app communicates between Java and native code
- When analyzing security mechanisms implemented in native libraries
- When reverse engineering obfuscated applications that use native code to hide functionality
- When debugging JNI-related issues in Android applications

### Requirements and Dependencies

jnitrace requires:

- An ARM, ARM64, x86, or x64 Android device or emulator
- Frida installed on the Android device (version 14+ required)
- Python 3 with pip on the host machine

For installation and usage instructions, see [Usage Guide](#5).

Sources: [README.md:13-25](), [setup.py:35-38]()

## Version History

jnitrace has undergone significant development since its creation, with major feature additions including:

| Version | Key Features Added |
|---------|-------------------|
| 3.3.x   | UTF-8 jstring value display, remote Frida server support |
| 3.0.0   | Engine extraction to separate project for API usage |
| 2.2.x   | Debug symbol support in backtraces |
| 2.1.0   | Library export filtering |
| 2.0.0   | JavaVM struct tracing, method filters, JSON export |

For a complete changelog, see [Changelog and Roadmap](#7).

Sources: [CHANGELOG.md:1-86]()

## Technical Implementation

jnitrace is implemented as a dual-language system:

1. **Python Component**: Provides the CLI and user experience
   - Handles configuration, filtering, and output formatting
   - Uses Frida Python bindings to communicate with the target device

2. **TypeScript/JavaScript Component**: Implements core tracing functionality
   - Uses Frida's JavaScript API to hook JNI functions
   - Processes and transmits trace data back to the Python component

The TypeScript code is compiled into JavaScript using frida-compile and bundled with the Python package. This architecture combines Python's ease of use for CLI with TypeScript's type safety and integration with Frida.

Sources: [package.json:7-11](), [setup.py:40-52]()

---

# Page: Architecture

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

# Page: JNI Tracing Mechanism

# JNI Tracing Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [jnitrace/src/main.ts](jnitrace/src/main.ts)

</details>



## Purpose and Scope

This document explains the core mechanism behind jnitrace's ability to intercept and monitor Java Native Interface (JNI) calls in Android applications. It details how jnitrace creates a shadow JNIEnv structure, implements function trampolines, and handles the complexities of JNI method signatures and variadic arguments. For information about the overall system architecture, see [Architecture](#2), and for details on how data flows through the system, see [Data Flow](#2.2).

## The Challenge of JNI Tracing

Tracing JNI calls presents unique challenges that required innovative solutions. The most straightforward approach—directly intercepting all function pointers in the JNIEnv structure—causes system overload and application crashes because of the high volume of function calls made through these pointers by unrelated libraries.

Sources: [README.md:123-131]()

## Shadow JNIEnv Approach

To solve this problem, jnitrace creates a "shadow JNIEnv" structure that it provides to the libraries it wants to trace. This shadow structure contains identical function pointers that redirect to jnitrace's custom implementations rather than the original JNI functions.

```mermaid
graph TD
    subgraph "JNI Tracing Architecture"
        App["Android Application"] -->|"Calls JNI function"| JNICheck{"Is call from\ntracked library?"}
        JNICheck -->|"Yes"| ShadowJNIEnv["Shadow JNIEnv"]
        JNICheck -->|"No"| OriginalJNIEnv["Original JNIEnv"]
        
        ShadowJNIEnv -->|"Contains"| Trampolines["Function Trampolines"]
        Trampolines -->|"Invoke"| NativeCallbacks["Frida NativeCallbacks"]
        NativeCallbacks -->|"Process & record"| TraceData["Trace Data"]
        NativeCallbacks -->|"Eventually call"| OriginalImpl["Original JNI Implementation"]
        OriginalImpl -->|"Return to"| App
    end
```

When a tracked library makes a JNI call, it uses the shadow JNIEnv pointer instead of the original one, allowing jnitrace to selectively monitor only the calls from specific libraries.

Sources: [README.md:132-136]()

## Function Trampolines & Native Callbacks

At the heart of the JNI tracing mechanism are function trampolines that work together with Frida's NativeCallback API:

1. Each function in the shadow JNIEnv structure points to a trampoline
2. The trampoline redirects execution to a Frida NativeCallback
3. The NativeCallback captures the function's arguments and return value
4. After recording data, the NativeCallback invokes the original JNI function
5. The result is returned to the calling application, maintaining normal functionality

This approach allows jnitrace to monitor both the input and output of JNI calls without modifying the actual behavior of the functions.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant ShadowEnv as "Shadow JNIEnv"
    participant Callback as "NativeCallback"
    participant Data as "DataTransport"
    participant Original as "Original JNI Function"
    
    App->>ShadowEnv: Call FindClass("java/lang/String")
    ShadowEnv->>Callback: Redirect to Callback
    Callback->>Callback: Record args (className)
    Callback->>Original: Call original FindClass
    Original->>Callback: Return jclass
    Callback->>Data: Send trace data
    Callback->>App: Return result
```

The callbacks are implemented in the main TypeScript file where hundreds of JNI functions are individually attached to the JNIInterceptor:

Sources: [jnitrace/src/main.ts:83-318]()

## Handling Variadic Arguments

A significant challenge in JNI tracing is handling variadic arguments in methods like `CallObjectMethod`, which can take any number of arguments of different types. jnitrace tackles this with a sophisticated approach:

1. Monitor calls to `GetMethodID` and `GetStaticMethodID` to build a mapping of method IDs to their signatures
2. When a method with variadic arguments is called, first extract the method ID
3. Look up the signature from the cached mapping
4. Parse the signature to determine the number and types of arguments
5. Dynamically create a NativeCallback with the correct argument types
6. Cache this specialized callback for future calls to the same method

```mermaid
graph TD
    subgraph "Variadic Argument Handling"
        GetMethodID["GetMethodID Call"] -->|"Intercept"| StoreSignature["Store Method Signature"]
        StoreSignature -->|"Add to"| SignatureCache["Method Signature Cache"]
        
        MethodCall["CallObjectMethod"] -->|"Intercept"| ExtractID["Extract methodID"]
        ExtractID -->|"Look up in"| SignatureCache
        SignatureCache -->|"Provide"| Signature["Method Signature"]
        Signature -->|"Parse"| ArgTypes["Argument Types"]
        ArgTypes -->|"Create"| DynamicCallback["Dynamic NativeCallback"]
        DynamicCallback -->|"Store in"| CallbackCache["Callback Cache"]
        
        FutureCall["Future Method Call"] -->|"Look up in"| CallbackCache
        CallbackCache -->|"Use existing"| DynamicCallback
    end
```

This system allows jnitrace to extract and trace arguments from any JNI call, regardless of its complexity.

Sources: [README.md:137-142](), [README.md:143-155]()

## Architecture-Specific Considerations

The JNI tracing mechanism includes some architecture-specific components:

1. **Shellcode for Stack Setup**: After creating a dynamic NativeCallback for a method, a bit of architecture-specific shellcode sets up the stack and registers correctly for the specific platform.

2. **VA Args Extraction**: For functions using va_args (variable argument lists), jnitrace includes architecture-specific code to extract arguments from the provided pointer.

jnitrace supports multiple architectures including arm, arm64, x86, and x86_64, each requiring different implementations for these components.

Sources: [README.md:156-161]()

## Data Collection and Transport

Once JNI calls are intercepted, jnitrace needs to collect and transmit the data back to the Python component for display. This is handled by the DataTransport class, which:

1. Formats the captured data into a standardized format
2. Applies any include/exclude filters specified by the user
3. Transmits the data to the Python component through Frida's messaging mechanism

```mermaid
graph TD
    subgraph "Data Collection Flow"
        JNICall["JNI Call Intercept"] -->|"Capture args/return"| MethodData["MethodData Creation"]
        MethodData -->|"Send to"| DataTransport["DataTransport"]
        DataTransport -->|"Apply filters"| Filter["Include/Exclude Filter"]
        
        Filter -->|"Pass"| Report["Report Data"]
        Filter -->|"Reject"| Discard["Discard Data"]
        
        Report -->|"Send via Frida"| Python["Python Component"]
        Python -->|"Format and display"| Console["Console Output/JSON"]
    end
```

The JNI interception mechanism is initialized in the main.ts file and gets configured through a message sent from the Python component. This allows for dynamic configuration of which libraries to trace, what filters to apply, and other options.

Sources: [jnitrace/src/main.ts:11-53](), [jnitrace/src/main.ts:55-81]()

## Integration with JavaVM and JNIEnv

jnitrace intercepts both JNIEnv functions and JavaVM functions, providing comprehensive coverage of the JNI API. The attachment to these functions can be seen in the main.ts file:

```mermaid
graph TD
    subgraph "JNI Function Interception Coverage"
        JNIInterceptor["JNIInterceptor"] -->|"Attach to"| JavaVMFuncs["JavaVM Functions"]
        JNIInterceptor -->|"Attach to"| JNIEnvFuncs["JNIEnv Functions"]
        
        JavaVMFuncs -->|"Examples"| VMFuncList["DestroyJavaVM\nAttachCurrentThread\nGetEnv\n..."]
        JNIEnvFuncs -->|"Examples"| EnvFuncList["FindClass\nGetMethodID\nRegisterNatives\nNewStringUTF\n..."]
    end
```

Each function is intercepted using the same pattern, with a consistent callback structure that captures the input arguments and return values.

Sources: [jnitrace/src/main.ts:83-88](), [jnitrace/src/main.ts:90-318]()

## Summary

The JNI Tracing Mechanism in jnitrace represents a sophisticated approach to intercepting and monitoring JNI calls without overloading the target application. Through the use of shadow structures, function trampolines, and dynamic callback creation, jnitrace is able to provide detailed information about JNI interactions that would otherwise be difficult to observe through static analysis.

This mechanism forms the foundation of jnitrace's ability to assist in reverse engineering and analysis of Android applications that use native code.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)
- [jnitrace/src/transport/data_transport.ts](jnitrace/src/transport/data_transport.ts)
- [jnitrace/src/utils/method_data.ts](jnitrace/src/utils/method_data.ts)

</details>



This document describes how data flows through the jnitrace system from the moment a JNI function is intercepted until it's presented to the user. It covers the data capture, transformation, transmission, and presentation processes.

## Overview of Data Flow

In jnitrace, data flows from the instrumented Android application through Frida to the command-line interface. JNI calls are intercepted, processed, and displayed to provide insights into how an application interacts with native code.

```mermaid
flowchart TD
    subgraph "Target Android Application"
        JNICall["JNI Function Call"]
        JNIEnv["JNIEnv/JavaVM"]
    end
    
    subgraph "JavaScript/TypeScript (Frida Agent)"
        DataTransport["DataTransport"]
        MethodData["MethodData"]
        JSONContainers["JSON Containers"]
    end
    
    subgraph "Python CLI"
        FridaClient["Frida Client"]
        TraceFormatter["TraceFormatter"]
        Output["Console/JSON Output"]
    end
    
    JNICall -->|"Invokes"| JNIEnv
    JNIEnv -->|"Intercepted"| DataTransport
    DataTransport -->|"Creates"| MethodData
    MethodData -->|"Transformed into"| JSONContainers
    JSONContainers -->|"send()"| FridaClient
    FridaClient -->|"on_message()"| TraceFormatter
    TraceFormatter -->|"Formats"| Output
```

Sources:
- [jnitrace/jnitrace.py:599-601]()
- [jnitrace/src/transport/data_transport.ts:969-997]()

## Data Capture in the JavaScript Agent

When a JNI function is called in the target application, the JavaScript component intercepts it and captures all relevant information.

### Initial Data Capture

1. The JNI call is intercepted by Frida's instrumentation 
2. A `MethodData` object is created containing:
   - Method information (name, signature)
   - Arguments passed to the method
   - Return value
   - Optional Java method context

### Data Processing and Enrichment

The `DataTransport` class handles processing and enriching the captured JNI call data:

```mermaid
classDiagram
    class DataTransport {
        -Map byteArraySizes
        -Map jobjects
        -Map jfieldIDs
        -Map jmethodIDs
        -Map jstrings
        +reportJavaVMCall()
        +reportJNIEnvCall()
        -updateState()
        -enrichTraceData()
        -sendToHost()
    }
    
    class MethodData {
        +JNIMethod method
        +JavaMethod javaMethod
        +NativeArgumentValue[] args
        +NativeReturnValue ret
        +getArgAsPtr()
        +getArgAsNum()
    }
    
    DataTransport --> MethodData: processes
```

The `DataTransport` maintains state information that allows it to provide context for subsequent calls:

- **Object References**: Maps `jobject` handles to their Java class names
- **Method IDs**: Associates `jmethodID` handles with method signatures
- **Field IDs**: Associates `jfieldID` handles with field names
- **String References**: Tracks the string content of `jstring` objects
- **Array Sizes**: Remembers array lengths for later element access

Sources:
- [jnitrace/src/transport/data_transport.ts:139-165]()
- [jnitrace/src/utils/method_data.ts:5-60]()
- [jnitrace/src/transport/data_transport.ts:244-376]()

## Data Transformation

Before transmission to the Python component, the captured data is structured into a format suitable for serialization.

### JSON Container Classes

The JavaScript agent uses several container classes to structure the data:

```mermaid
classDiagram
    class NativeMethodJSONContainer {
        +name: object
        +sig: object
        +addr: object
    }
    
    class DataJSONContainer {
        +value: any
        +data: any
        +data_for: number
        +has_data: boolean
        +metadata: string
        +getMetadata()
        +setMetadata()
    }
    
    class BacktraceJSONContainer {
        +address: NativePointer
        +module: Module
        +symbol: DebugSymbol
    }
    
    class RecordJSONContainer {
        +type: string
        +call_type: string
        +method: JNIMethod
        +args: DataJSONContainer[]
        +ret: DataJSONContainer
        +thread_id: number
        +timestamp: number
        +java_params: string[]
        +backtrace: BacktraceJSONContainer[]
    }
    
    RecordJSONContainer o-- DataJSONContainer: contains
    RecordJSONContainer o-- BacktraceJSONContainer: contains
    DataJSONContainer ..> NativeMethodJSONContainer: may contain
```

These container classes provide a structured way to represent:
- Method arguments with their values and any binary data
- Return values with metadata
- Backtrace information when enabled
- Thread and timestamp information

Sources:
- [jnitrace/src/transport/data_transport.ts:14-137]()

## Data Transmission

Once structured, the data is transmitted from the JavaScript agent to the Python component.

### Transmission Process

1. `DataTransport.sendToHost()` creates a `RecordJSONContainer` with all call information
2. Optional backtrace information is added if configured
3. Frida's `send()` method transfers both the JSON data and any binary data
4. The Python component receives the data via its message handler

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant DT as "DataTransport"
    participant Frida as "Frida"
    participant Python as "Python CLI"
    
    App->>DT: JNI call intercepted
    DT->>DT: Process & enrich call data
    DT->>DT: Create RecordJSONContainer
    DT->>DT: Generate backtrace (if enabled)
    DT->>Frida: send(jsonData, binaryData)
    Frida->>Python: Message + binary data
    Python->>Python: Process in on_message
```

The actual transmission uses Frida's built-in messaging system which handles the interprocess communication between the instrumented Android application and the Python CLI.

Sources:
- [jnitrace/src/transport/data_transport.ts:969-997]()
- [jnitrace/jnitrace.py:599-601]()

## Data Processing in Python

The Python component receives and processes the data through the `TraceFormatter` class.

### Message Handling

The `on_message` method in `TraceFormatter` handles the incoming data:

```mermaid
flowchart TD
    OnMessage["on_message(message, data)"]
    CheckError["Check if error message"]
    CheckMeta["Check if meta message"]
    Buffer["Update output buffer (if enabled)"]
    UpdateColor["Update thread color"]
    PrintMethod["Print method call"]
    PrintBacktrace["Print backtrace (if enabled)"]
    
    OnMessage --> CheckError
    CheckError -->|"Not error"| CheckMeta
    CheckMeta -->|"Not meta"| Buffer
    Buffer --> UpdateColor
    UpdateColor --> PrintMethod
    PrintMethod --> PrintBacktrace
```

When a message is received, the formatter:
1. Checks if it's an error or meta message
2. Updates the output buffer if JSON output is enabled
3. Updates the color for the current thread
4. Formats and prints the method call
5. Prints the backtrace if configured

Sources:
- [jnitrace/jnitrace.py:424-449]()

### Data Formatting

The `TraceFormatter` formats the received data for display using several methods:

- `_print_thread_id()`: Displays the thread ID
- `_print_method_name()`: Formats and displays the method name
- `_print_args()`: Formats method arguments
- `_print_ret_data()`: Formats the return value
- `_print_backtrace()`: Formats backtrace information when enabled

It also handles color-coding using the `ColorManager` class to assign consistent colors to different threads.

Sources:
- [jnitrace/jnitrace.py:83-99]()
- [jnitrace/jnitrace.py:144-177]()
- [jnitrace/jnitrace.py:209-242]()
- [jnitrace/jnitrace.py:36-67]()

## Data Persistence and Output

The system supports two primary output mechanisms: console display and JSON file output.

### Console Output

For console output, the `TraceFormatter` formats the data with:
- Color-coded thread information
- Method name and signature
- Argument types, values, and metadata
- Return values
- Optional backtrace information

Example console output format:
```
/* TID 1234 */
7654 ms [+] JNIEnv->FindClass
7654 ms | - jstring     : 0x12345678    { "java/lang/String" }
7654 ms | = jclass      : 0x87654321

-----------------Backtrace-----------------
7654 ms |-> 0x10001234: library!function (libnative.so:0x1000)
7654 ms |-> 0x10005678: library!otherFunc (libnative.so:0x1000)
```

### JSON File Output

If the `--output` option is specified, trace data is collected in the `output_buffer` and saved to a JSON file:

```mermaid
sequenceDiagram
    participant TF as "TraceFormatter"
    participant Buffer as "output_buffer"
    participant CLI as "CLI main"
    participant File as "JSON File"
    
    TF->>Buffer: _update_output_buffer()
    Note over Buffer: Collect all trace data
    CLI->>TF: get_output()
    TF->>CLI: Return output_buffer
    CLI->>File: json.dump(formatter.get_output())
```

The JSON output preserves all the details of the trace, including binary data (converted to hex), enabling post-processing and analysis.

Sources:
- [jnitrace/jnitrace.py:374-416]()
- [jnitrace/jnitrace.py:630-632]()

## Complete Data Flow Sequence

The following diagram shows the complete sequence of data flow through the system:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant JNI as "JNI Function"
    participant DT as "DataTransport"
    participant Frida as "Frida"
    participant TF as "TraceFormatter"
    participant Output as "Output (Console/File)"
    
    App->>JNI: Call JNI function
    JNI->>DT: Intercept call
    DT->>DT: Create MethodData
    DT->>DT: Update internal state
    DT->>DT: Process arguments
    JNI-->>App: Execute original function
    App-->>JNI: Return value
    JNI-->>DT: Intercept return
    DT->>DT: Process return value
    DT->>DT: Enrich data with metadata
    DT->>DT: Create RecordJSONContainer
    DT->>Frida: send(jsonData, binaryData)
    Frida->>TF: on_message(message, data)
    TF->>TF: Update thread color
    TF->>TF: Format method call
    TF->>Output: Print formatted data
    TF->>TF: Update output buffer (if JSON output)
    TF->>Output: Write to JSON file (when tracing ends)
```

Sources:
- [jnitrace/jnitrace.py:69-451]()
- [jnitrace/src/transport/data_transport.ts:175-242]()
- [jnitrace/src/transport/data_transport.ts:969-997]()

This document describes the data flow within jnitrace. For information about the JNI tracing mechanism itself, see [JNI Tracing Mechanism](#2.1).

---

# Page: Python Components

# Python Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)
- [setup.py](setup.py)

</details>



This document details the Python side of JNITrace, which provides the command-line interface, handles configuration, manages the Frida integration, and formats trace output. For information about the JavaScript components that perform the actual JNI interception, see [JavaScript Components](#4).

## Architecture Overview

The Python portion of JNITrace serves as the control center for the tracing process. It provides a user-friendly command-line interface, manages the connection to Frida, injects the JavaScript code into the target application, and formats the trace results for display or export.

```mermaid
flowchart TD
    subgraph "JNITrace Python Components"
        CLI["jnitrace.py CLI Entry Point"]
        ArgParser["Command-Line\nArgument Parser"]
        FridaIntegration["Frida Integration"]
        TraceFormatter["TraceFormatter"]
        ColorManager["ColorManager"]
        JSON["JSON Output"]
    end
    
    User(["User"]) --> CLI
    CLI --> ArgParser
    CLI --> FridaIntegration
    FridaIntegration --> JSScript["jnitrace.js Script"]
    JSScript --> TraceFormatter
    TraceFormatter --> ColorManager
    TraceFormatter --> Console["Console Output"]
    TraceFormatter --> JSON
```

Sources: [jnitrace/jnitrace.py:552-637](), [setup.py:9-52]()

## Package Structure

JNITrace is distributed as a Python package that can be installed via pip. The package structure includes the Python code for the CLI interface and bundles the compiled JavaScript code needed for JNI interception.

```mermaid
classDiagram
    class "jnitrace Package" {
        jnitrace.py: Main entry point
        build/: Build artifacts
        jnitrace.js: Bundled JavaScript
    }
    
    class "setup.py" {
        name: jnitrace
        version: 3.3.1
        entry_points: jnitrace=jnitrace.jnitrace:main
        dependencies: frida, colorama, hexdump
    }
    
    "setup.py" --> "jnitrace Package" : configures
```

Sources: [setup.py:9-52]()

## Key Python Components

### CLI Entry Point

The main entry point for JNITrace is the `main()` function in `jnitrace.py`. This function:
1. Loads the JavaScript code to be injected
2. Parses command-line arguments
3. Connects to the target device via Frida
4. Injects the JNITrace script into the target application
5. Processes and formats the trace data

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Parser as "_parse_args()"
    participant Device as "Frida Device"
    participant Session as "Frida Session"
    participant Script as "Frida Script"
    participant Formatter as "TraceFormatter"
    
    User->>Main: Execute jnitrace command
    Main->>Parser: Parse arguments
    Main->>Device: Connect to device
    
    alt spawn mode
        Main->>Device: spawn(target)
    else attach mode
        Main->>Device: get_process(target)
    end
    
    Main->>Device: attach(pid)
    Device->>Main: Return session
    Main->>Session: create_script(jscode)
    Session->>Main: Return script
    Main->>Script: on("message", formatter.on_message)
    Main->>Script: load()
    Main->>Script: post(config)
    Main->>Device: resume(pid) if spawn mode
    Main->>User: Wait for user input to finish
    Main->>Formatter: get_output() if JSON output requested
```

Sources: [jnitrace/jnitrace.py:552-634]()

### Command-Line Argument Parser

JNITrace offers an extensive set of command-line options to customize the tracing behavior. The argument parser is implemented in the `_parse_args()` function.

Key command-line options include:

| Option | Description |
|--------|-------------|
| `-l, --libraries` | Specify native libraries to track JNI calls from |
| `-m, --inject-method` | Choose between "spawn" or "attach" injection methods |
| `-R, --remote` | Connect to a remote Frida server |
| `-b, --backtrace` | Enable backtrace printing in various modes |
| `-i, --include` | Include specific JNI method names via regex |
| `-e, --exclude` | Exclude specific JNI method names via regex |
| `-o, --output` | Save trace data to a JSON formatted file |
| `--hide-data` | Don't print contents of arguments |
| `--ignore-env` | Don't trace JNIEnv calls |
| `--ignore-vm` | Don't trace JavaVM calls |

Sources: [jnitrace/jnitrace.py:473-522]()

### TraceFormatter

The `TraceFormatter` class is responsible for processing trace data received from the JavaScript component and formatting it for display or export. It handles:

1. Displaying thread IDs and timestamps
2. Formatting method calls, arguments, and return values
3. Showing backtraces when enabled
4. Handling binary data with hexdump representation
5. Colorizing output based on thread ID
6. Building a structured output buffer for JSON export

```mermaid
classDiagram
    class TraceFormatter {
        -_config: dict
        -_buffer_output: bool
        -_current_ts: int
        -_color_manager: ColorManager
        -_output_buffer: list
        -_is_64b: bool
        +__init__(_config, _buffer_output)
        +on_message(message, data)
        +get_output()
        -_print_thread_id(thread_id)
        -_print_method_name(struct_type, name)
        -_print_data_prefix()
        -_print_data_value()
        -_print_arg_data()
        -_print_ret_data()
        -_print_backtrace()
        -_update_output_buffer()
    }
    
    class ColorManager {
        -_current_color: str
        -_next_color: int
        -_thread_colors: dict
        +update_current_color(thread_id)
        +get_current_color()
    }
    
    TraceFormatter --> ColorManager : uses
```

Sources: [jnitrace/jnitrace.py:69-448]()

### ColorManager

The `ColorManager` class is responsible for maintaining consistent colors for each thread ID, making it easier to visually track different threads in the console output.

It assigns colors from a predefined palette to thread IDs as they appear in the trace data, and cycles through the available colors if there are more threads than colors in the palette.

Sources: [jnitrace/jnitrace.py:36-67]()

## Frida Integration

JNITrace uses Frida for dynamic instrumentation of Android applications. The Python component manages the Frida connection, including:

1. Connecting to the target device (USB or remote)
2. Spawning or attaching to the target application
3. Creating and loading the JavaScript scripts
4. Handling messages from the scripts
5. Cleaning up resources when tracing is complete

```mermaid
flowchart TD
    subgraph "Python Side"
        CLI["jnitrace CLI"]
        Session["Frida Session"]
        Scripts["Frida Scripts"]
    end
    
    subgraph "Device Side"
        FridaServer["Frida Server"]
        TargetApp["Target Application"]
        JNICode["Native JNI Code"]
    end
    
    CLI -->|"1. Connect"| FridaServer
    CLI -->|"2. Spawn/Attach"| TargetApp
    CLI -->|"3. Create"| Session
    Session -->|"4. Create & Load"| Scripts
    Scripts -->|"5. Inject"| TargetApp
    Scripts -->|"6. Hook"| JNICode
    JNICode -->|"7. Send Data"| Scripts
    Scripts -->|"8. on_message"| CLI
    CLI -->|"9. Format Output"| Console["Console/JSON"]
```

Sources: [jnitrace/jnitrace.py:574-633]()

## Data Flow

The data flow through the Python components follows a clear path from command-line input to formatted output:

```mermaid
flowchart LR
    subgraph "Input"
        CLI["CLI Arguments"]
        Config["Configuration"]
    end
    
    subgraph "Processing"
        FridaConnect["Frida Connection"]
        ScriptInjection["Script Injection"]
        MessageHandling["Message Handling"]
        TraceFormat["Trace Formatting"]
    end
    
    subgraph "Output"
        Console["Console Output"]
        JSON["JSON File"]
    end
    
    CLI --> Config
    Config --> FridaConnect
    FridaConnect --> ScriptInjection
    ScriptInjection --> MessageHandling
    MessageHandling --> TraceFormat
    TraceFormat --> Console
    TraceFormat --> JSON
```

When a JNI call is intercepted by the JavaScript component, it sends a message to the Python side with details about the call, including:

1. Call type (JNIEnv or JavaVM)
2. Method name and signature
3. Arguments and return values
4. Thread ID and timestamp
5. Backtrace information (if enabled)
6. Binary data (when applicable)

The `TraceFormatter.on_message()` method processes this data and formats it for display or export.

Sources: [jnitrace/jnitrace.py:424-448]()

## Package Distribution

JNITrace is distributed as a Python package through PyPI. The package configuration in `setup.py` specifies:

1. Package metadata (name, version, description)
2. Dependencies (frida, colorama, hexdump)
3. Package contents, including the bundled JavaScript code
4. Command-line entry point mapping

Key package details:

| Item | Value |
|------|-------|
| Package Name | jnitrace |
| Version | 3.3.1 |
| Python Compatibility | >=3.0, <4 |
| Required Dependencies | frida>=14.0.5, colorama, hexdump |
| Entry Point | jnitrace=jnitrace.jnitrace:main |

Sources: [setup.py:9-52]()

## Integration with JavaScript Components

The Python side of JNITrace loads and injects the JavaScript code that performs the actual JNI interception. The integration occurs through:

1. Loading the JavaScript code from the package resources
2. Creating a Frida script with this code
3. Configuring the script based on command-line options
4. Setting up message handling through the `TraceFormatter.on_message` callback
5. Processing and formatting the data received from the JavaScript component

```mermaid
sequenceDiagram
    participant Python as "Python Component"
    participant Frida as "Frida"
    participant JS as "JavaScript Component"
    participant JNI as "JNI Functions"
    
    Python->>Python: Load jnitrace.js from package
    Python->>Frida: Create script
    Python->>Frida: Set on_message callback
    Python->>Frida: Load script
    Python->>Frida: Post configuration
    
    Frida->>JS: Inject into target process
    JS->>JNI: Intercept JNI calls
    JNI->>JS: Execute call and capture data
    JS->>Frida: Send message with call data
    Frida->>Python: Deliver message to callback
    Python->>Python: Format and display/save data
```

Sources: [jnitrace/jnitrace.py:556-623]()

## Summary

The Python components of JNITrace provide the user interface and orchestration layer for JNI tracing. They handle configuration, Frida integration, and the formatting of trace results. The main components include:

1. The CLI entry point in `main()`
2. The command-line argument parser in `_parse_args()`
3. The `TraceFormatter` class for formatting trace output
4. The `ColorManager` class for consistent thread color coding
5. Frida integration for connecting to devices and injecting scripts

These components work together to enable effective JNI tracing in Android applications, making it easier to understand and reverse engineer native code interactions.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)

</details>



This document details the command-line interface for JNITrace, a tool designed to trace Java Native Interface (JNI) calls in Android applications. The CLI serves as the primary user interface, allowing you to specify target applications, configure tracing parameters, manage output formats, and control how Frida attaches to target processes.

For information about the internal Python components that implement this interface, see [Python Components](#3).

## Overview

The JNITrace command-line interface connects user commands to the Frida-based tracing mechanism that's injected into target Android applications. The CLI is responsible for:

- Processing command-line arguments
- Establishing connections to Android devices
- Injecting the JNITrace JavaScript engine into target applications
- Configuring the tracing behavior
- Formatting and displaying trace results

## Command-Line Syntax

The basic syntax for using JNITrace is:

```
jnitrace [options] -l libname target
```

Where:
- `-l libname` specifies which native library/libraries to trace (required)
- `target` is the Android package name to trace (required)
- `[options]` are additional parameters controlling tracing behavior

Sources: [jnitrace/jnitrace.py:474-517]()

## CLI Architecture

The JNITrace CLI follows a sequential processing flow when tracing JNI calls:

```mermaid
graph TD
    subgraph "CLI Components"
        ArgParser["Command-Line Parser"]
        FridaManager["Frida Session Manager"]
        ScriptInjector["Script Injector"]
        ConfigManager["Configuration Manager"]
        TFormatter["TraceFormatter"]
    end
    
    User["User"] -->|"runs command"| ArgParser
    ArgParser -->|"parsed args"| FridaManager
    FridaManager -->|"creates session"| ScriptInjector
    ScriptInjector -->|"injects JS"| JSEngine["JNITrace JS Engine"]
    ArgParser -->|"config options"| ConfigManager
    ConfigManager -->|"configures"| JSEngine
    JSEngine -->|"sends trace data"| TFormatter
    TFormatter -->|"formats output"| Output["Console/JSON"]
```

Sources: [jnitrace/jnitrace.py:552-634]()

## Command-Line Processing Flow

The diagram below illustrates how the CLI processes commands from user input to trace output:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "jnitrace.py"
    participant Frida as "Frida"
    participant JSEngine as "JNITrace JS Engine"
    participant App as "Android App"
    
    User->>CLI: Run jnitrace with options
    CLI->>CLI: Parse arguments
    
    alt Remote device specified
        CLI->>Frida: Connect to remote Frida server
    else No remote specified
        CLI->>Frida: Connect to USB device
    end
    
    alt Spawn mode
        CLI->>Frida: Spawn target process
    else Attach mode
        CLI->>Frida: Attach to running process
    end
    
    opt Prepend script specified
        CLI->>Frida: Load prepend script
    end
    
    CLI->>Frida: Load JNITrace script
    CLI->>JSEngine: Send configuration
    
    opt Append script specified
        CLI->>Frida: Load append script
    end
    
    alt Spawn mode
        CLI->>Frida: Resume target process
    end
    
    App->>JSEngine: JNI calls
    JSEngine->>CLI: Send trace data
    CLI->>User: Display formatted trace
    
    User->>CLI: Terminate trace (press any key)
    
    opt Output file specified
        CLI->>CLI: Write JSON output
    end
    
    CLI->>Frida: Unload scripts
    CLI->>Frida: Kill target process
```

Sources: [jnitrace/jnitrace.py:552-634]()

## Command-Line Options

### Core Options (Required)

| Option | Description |
|--------|-------------|
| `-l, --libraries` | Specify native libraries to track JNI calls from. Use `*` to track all libraries or specify multiple times for specific libraries. |
| `target` | The name of the application to trace. |

Sources: [jnitrace/jnitrace.py:507-516]()

### Target Selection Options

| Option | Description | Default |
|--------|-------------|---------|
| `-m, --inject-method` | Specify how Frida should inject into the process (`spawn` or `attach`). | `spawn` |
| `-R, --remote` | Connect to remote Frida server in the format IP:PORT. If only flag is given without value, uses `127.0.0.1:27042`. | Local USB device |
| `--aux` | Set auxiliary options when spawning an application. Format: `name=(string|bool|int)value` | None |

Sources: [jnitrace/jnitrace.py:475-479](), [jnitrace/jnitrace.py:512-514]()

### Trace Control Options

| Option | Description | Default |
|--------|-------------|---------|
| `-b, --backtrace` | Print a backtrace from each JNI call (`fuzzy`, `accurate`, or `none`). | `accurate` |
| `--hide-data` | Hide additional data displayed as hexdumps or string dereferences. | Show data |
| `--ignore-env` | Do not trace JNIEnv calls. | Trace JNIEnv |
| `--ignore-vm` | Do not trace JavaVM calls. | Trace JavaVM |

Sources: [jnitrace/jnitrace.py:481-497]()

### Filtering Options

| Option | Description | Default |
|--------|-------------|---------|
| `-i, --include` | Regex filter to include JNIEnv or JavaVM method names. Can be specified multiple times. | Include all |
| `-e, --exclude` | Regex filter to exclude JNIEnv or JavaVM method names. Can be specified multiple times. | Exclude none |
| `-I, --include-export` | List of library exports to trace from. Can be specified multiple times. | Include all |
| `-E, --exclude-export` | List of library exports to avoid tracing from. Can be specified multiple times. | Exclude none |

Sources: [jnitrace/jnitrace.py:484-491]()

### Output Options

| Option | Description | Default |
|--------|-------------|---------|
| `-o, --output` | Output trace data to a JSON formatted file. | Console output only |
| `-v, --version` | Show the installed version of JNITrace. | N/A |

Sources: [jnitrace/jnitrace.py:502-505]()

### Script Injection Options

| Option | Description | Default |
|--------|-------------|---------|
| `-p, --prepend` | Prepend a Frida script to run before JNITrace does. | None |
| `-a, --append` | Append a Frida script to run after JNITrace has started. | None |

Sources: [jnitrace/jnitrace.py:498-501]()

## Configuration Flow

The following diagram shows how CLI options affect different components of the JNITrace system:

```mermaid
graph TD
    subgraph "Command-Line Options"
        Libraries["-l Libraries"]
        Target["Target package"]
        InjectMethod["-m Inject method"]
        Remote["-R Remote device"]
        Backtrace["-b Backtrace"]
        Filters["Filtering options"]
        ScriptOptions["Script options"]
        OutputOptions["Output options"]
    end
    
    subgraph "JNITrace Components"
        Device["Frida Device Connection"]
        Session["Frida Session"]
        JSConfig["JavaScript Configuration"]
        TraceFormat["TraceFormatter"]
        JSONOutput["JSON Output"]
    end
    
    Remote -->|"configures"| Device
    Target -->|"selects"| Device
    InjectMethod -->|"determines"| Session
    
    Libraries -->|"configures"| JSConfig
    Backtrace -->|"configures"| JSConfig
    Filters -->|"configures"| JSConfig
    
    ScriptOptions -->|"loads"| Session
    
    JSConfig -->|"affects"| TraceFormat
    OutputOptions -->|"enables"| JSONOutput
```

Sources: [jnitrace/jnitrace.py:603-616]()

## Usage Examples

### Basic Usage

Trace all JNI calls from a specific library:

```
jnitrace -l libnative-lib.so com.example.myapplication
```

### Tracing All Libraries

Trace JNI calls from all libraries in an application:

```
jnitrace -l * com.example.myapplication
```

### Method Filtering

Include only specific JNI method calls:

```
jnitrace -l libnative-lib.so -i GetMethodID -i RegisterNatives com.example.myapplication
```

Exclude specific JNI method calls:

```
jnitrace -l libnative-lib.so -e FindClass -e GetEnv com.example.myapplication
```

### Export Filtering

Include only specific library exports:

```
jnitrace -l libnative-lib.so -I stringFromJNI -I nativeMethod com.example.myapplication
```

### Output to JSON

Save trace results to a JSON file for later analysis:

```
jnitrace -l libnative-lib.so -o trace_output.json com.example.myapplication
```

### Remote Device Connection

Connect to a Frida server running on a remote device:

```
jnitrace -l libnative-lib.so -R 192.168.1.100:27042 com.example.myapplication
```

### Custom Scripts

Run a custom Frida script before JNITrace for anti-detection:

```
jnitrace -l libnative-lib.so -p bypass_detection.js com.example.myapplication
```

Sources: [README.md:26-58]()

## Terminating a Trace

Once JNITrace is running, you can terminate the trace by pressing any key. The CLI will:

1. Unload all injected scripts
2. Write JSON output if specified
3. Kill the target process if in spawn mode
4. Clean up and exit

Sources: [jnitrace/jnitrace.py:524-550]()

## Implementation Details

The CLI is implemented in Python and uses the following key components:

1. **ArgParser**: Uses Python's `argparse` to process command-line arguments
2. **TraceFormatter**: Formats trace data received from the JavaScript side for display
3. **ColorManager**: Manages colored output for different threads
4. **Frida API**: Used to connect to devices, inject scripts, and interact with the target application

These components work together to provide a smooth interface between the user and the core JNITrace functionality implemented in JavaScript.

Sources: [jnitrace/jnitrace.py:36-450]()

---

# Page: TraceFormatter

# TraceFormatter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)

</details>



## Purpose and Scope

The `TraceFormatter` class is responsible for transforming JNI trace data captured by jnitrace's JavaScript component into human-readable console output or structured JSON. It handles the formatting of method calls, arguments, return values, and backtraces, while also managing colored output to distinguish between different threads. This document covers the implementation details, data flow, and output capabilities of the `TraceFormatter` class.

For information about how trace data is captured, see [JavaScript Components](#4) and [JNIInterceptor](#4.1). For details on the command-line interface that uses this formatter, see [Command-Line Interface](#3.1).

Sources: [jnitrace/jnitrace.py:69-448]()

## Architecture Overview

The `TraceFormatter` integrates with jnitrace's event system to receive and process trace data from the JavaScript instrumentation component. It maintains internal state about the current thread and timestamp, and works with a companion `ColorManager` class to provide thread-based color coding in the output.

### TraceFormatter in the JNITrace System

```mermaid
flowchart TD
    subgraph "JavaScript Component"
        JNIInterceptor["JNIInterceptor"]
        DataTransport["DataTransport"]
    end
    
    subgraph "Python Component"
        CLI["jnitrace CLI (main())"]
        TraceFormatter["TraceFormatter"]
        ColorManager["ColorManager"]
        Output["Console Output/JSON File"]
    end
    
    JNIInterceptor -->|"Captures JNI calls"| DataTransport
    DataTransport -->|"Sends message via Frida"| FridaMsg["Frida message API"]
    FridaMsg -->|"on_message callback"| TraceFormatter
    TraceFormatter -->|"Uses"| ColorManager
    TraceFormatter -->|"Formats output to"| Output
    CLI -->|"Creates and configures"| TraceFormatter
    CLI -->|"Reads output from"| TraceFormatter
```

Sources: [jnitrace/jnitrace.py:556-632]()

### Internal Structure

```mermaid
classDiagram
    class TraceFormatter {
        -_config: dict
        -_buffer_output: bool
        -_current_ts: int
        -_color_manager: ColorManager
        -_output_buffer: list
        -_is_64b: bool
        +__init__(_config, _buffer_output)
        +on_message(message, data)
        +get_output()
        -_print_thread_id(thread_id)
        -_print_method_name(struct_type, name)
        -_print_data_prefix()
        -_print_data_value(sym, value, arg_type, opt, padding)
        -_print_data(block, arg_type, padding, data)
        -_print_arg_data(arg, arg_type, padding, data)
        -_print_arg_sub_data(arg, arg_type, opt, padding)
        -_print_ret_data(ret, ret_type, padding, data)
        -_print_additional_data(arg, data)
        -_print_args(method, args, java_params, data)
        -_print_method_call(payload, data)
        -_print_backtrace(backtrace)
        -_calculate_backtrace_lengths(backtrace)
        -_update_output_buffer(payload, data)
        -_is_error(message)
        -_is_meta_message(payload)
        -_create_backtrace_symbol(module, symbol)
        -_get_data_metadata(arg_type, value)
    }
    
    class ColorManager {
        -_current_color: string
        -_next_color: int
        -_thread_colors: dict
        +__init__()
        +update_current_color(thread_id)
        +get_current_color()
    }
    
    TraceFormatter o-- ColorManager
```

Sources: [jnitrace/jnitrace.py:69-82](), [jnitrace/jnitrace.py:36-67]()

## Initialization and Configuration

The `TraceFormatter` is initialized with configuration settings and a flag indicating whether to buffer output for JSON export:

```mermaid
sequenceDiagram
    participant Main as "main() function"
    participant Formatter as "TraceFormatter"
    participant Script as "Frida Script"
    
    Main->>Formatter: "Creates with config"
    Note right of Formatter: Config contains:<br/>show_backtrace<br/>show_data
    Main->>Script: "Loads script"
    Main->>Script: "Sets on_message callback"
    Script->>Formatter: "Calls on_message with trace data"
    Formatter->>Main: "Returns buffered output if requested"
```

Sources: [jnitrace/jnitrace.py:568-571](), [jnitrace/jnitrace.py:599-600]()

## Data Flow and Processing

### Message Processing Flow

```mermaid
flowchart TD
    subgraph "TraceFormatter.on_message"
        CheckError["_is_error check"]
        CheckMeta["_is_meta_message check"]
        UpdateBuffer["_update_output_buffer (if buffer_output=True)"]
        PrintMethodCall["_print_method_call"]
        PrintBacktrace["_print_backtrace (if show_backtrace=True)"]
    end
    
    Input["Frida Message + Data"] --> CheckError
    CheckError -->|"Not an error"| CheckMeta
    CheckMeta -->|"Not meta message"| UpdateBuffer
    UpdateBuffer --> PrintMethodCall
    PrintMethodCall --> PrintBacktrace
    
    subgraph "Method Call Printing"
        ThreadId["_print_thread_id"]
        MethodName["_print_method_name"]
        PrintArgs["_print_args"]
        PrintRet["_print_ret_data"]
    end
    
    PrintMethodCall --> ThreadId
    ThreadId --> MethodName
    MethodName --> PrintArgs
    PrintArgs --> PrintRet
```

Sources: [jnitrace/jnitrace.py:424-448](), [jnitrace/jnitrace.py:354-372]()

### Message Type Handling

The `TraceFormatter` handles three types of messages:

1. **Error messages**: Displayed in red with the error details
2. **Meta messages**: Information about tracked libraries being loaded
3. **Trace data messages**: JNI calls with arguments, return values, and optional backtraces

Sources: [jnitrace/jnitrace.py:332-352]()

## Output Formatting

### Console Output Example

```
   1234 ms [+] JNIEnv->FindClass
   1234 ms | - jclass*         : 0x12345678    { "java/lang/String" }
   1234 ms | = jclass          : 0x87654321

   1235 ms [+] JNIEnv->GetMethodID
   1235 ms | - jclass          : 0x87654321    { "java/lang/String" }
   1235 ms | - const char*     : 0x11223344    { "<init>" }
   1235 ms | - const char*     : 0x44332211    { "()V" }
   1235 ms | = jmethodID       : 0x12344321

   1235 ms ---------------Backtrace---------------
   1235 ms |-> 0xabcd1234: libexample.so!JNI_OnLoad+0x124 (libexample.so:0x1000)
   1235 ms |-> 0xabcd5678: libexample.so!Java_com_example_init+0x56 (libexample.so:0x1000)
```

The formatter uses several techniques to make the output readable:
- Thread IDs shown at the beginning of method calls
- Timestamps displayed for every line
- Color-coding by thread ID (managed by `ColorManager`)
- Argument types and values clearly formatted
- ASCII art symbols to distinguish arguments (`-`) from return values (`=`)
- Metadata shown in curly braces `{}`
- Binary data displayed in hexdump format when relevant

Sources: [jnitrace/jnitrace.py:83-144]()

### Argument and Return Value Formatting

Arguments and return values go through a multi-stage formatting process:

1. Basic value display with type information
2. Optional metadata display (e.g., converting `jboolean` 0/1 to "false"/"true")
3. Optional additional data display (hex dumps for binary data)
4. Special handling for variable argument calls (varargs)

Sources: [jnitrace/jnitrace.py:145-243]()

### Backtrace Formatting

When backtraces are enabled, the formatter displays function call stacks with:

1. Module names and base addresses
2. Symbol names when available (or offsets when not)
3. Memory addresses formatted appropriately for 32-bit or 64-bit addresses

The backtrace display adapts to the data, calculating appropriate widths for columns.

Sources: [jnitrace/jnitrace.py:297-330](), [jnitrace/jnitrace.py:256-296]()

## JSON Output Support

When the `--output` option is specified, `TraceFormatter` collects all trace data in a structured format for JSON export. This includes:

- Method information (name, arguments, return values)
- Thread IDs and timestamps
- Backtraces when enabled
- Binary data (encoded as hexadecimal strings)

The JSON output can be used for post-processing, analysis, or integration with other tools.

Sources: [jnitrace/jnitrace.py:375-416](), [jnitrace/jnitrace.py:417-422](), [jnitrace/jnitrace.py:630-632]()

## Color Management Integration

The `TraceFormatter` uses the `ColorManager` class to provide consistent color-coding by thread ID. This makes it easier to visually track related JNI calls.

```mermaid
sequenceDiagram
    participant Formatter as "TraceFormatter"
    participant Manager as "ColorManager"
    
    Formatter->>Manager: "update_current_color(thread_id)"
    Manager->>Manager: "Look up thread in _thread_colors"
    alt Thread has assigned color
        Manager->>Formatter: "Return existing color"
    else Thread is new
        Manager->>Manager: "Assign next color from PALETTE"
        Manager->>Manager: "Store in _thread_colors"
        Manager->>Formatter: "Return new color"
    end
    Formatter->>Formatter: "Apply color to output"
```

Sources: [jnitrace/jnitrace.py:36-67](), [jnitrace/jnitrace.py:25-32](), [jnitrace/jnitrace.py:442-443]()

## Integration with Main JNITrace System

The `TraceFormatter` is integrated into the main jnitrace system through:

1. Creation and configuration in the `main()` function
2. Registration as the message handler for the Frida script
3. Output retrieval for JSON export after tracing is complete

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Formatter as "TraceFormatter"
    participant Script as "Frida Script"
    
    Main->>Formatter: "Create with config"
    Main->>Script: "script.on('message', formatter.on_message)"
    Script-->>Formatter: "Messages with trace data"
    Main->>Main: "_wait_for_finish()"
    Note right of Main: User presses key to stop
    Main->>Formatter: "get_output()"
    Main->>Main: "json.dump(formatter.get_output(), args.output)"
```

Sources: [jnitrace/jnitrace.py:568-571](), [jnitrace/jnitrace.py:599-600](), [jnitrace/jnitrace.py:630-632]()

---

# Page: JavaScript Components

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

# Page: JNIInterceptor

# JNIInterceptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jnitrace/src/main.ts](jnitrace/src/main.ts)

</details>



## Purpose and Scope

The JNIInterceptor is a core component of the jnitrace system that provides the ability to intercept and monitor Java Native Interface (JNI) function calls in Android applications. It acts as the primary mechanism for attaching to JNI functions and redirecting their execution through monitoring hooks. This document covers the JNIInterceptor's architecture, functionality, and interaction with other components of jnitrace.

For information about how traced data is transported back to the client, see [DataTransport](#4.2).

## Overview

The JNIInterceptor creates a "shadow JNIEnv" structure that replaces the original JNIEnv in targeted libraries. This approach allows jnitrace to selectively monitor JNI calls from specific libraries rather than intercepting all JNI calls in the application, which would cause performance issues or crashes.

```mermaid
graph TD
    subgraph "JNIInterceptor System"
        direction TB
        JNIInterceptor["JNIInterceptor"]
        ShadowJNIEnv["Shadow JNIEnv"]
        Trampolines["Function Trampolines"]
        NativeCallbacks["Frida NativeCallbacks"]
        
        JNIInterceptor -->|"creates"| ShadowJNIEnv
        ShadowJNIEnv -->|"contains"| Trampolines
        Trampolines -->|"implemented with"| NativeCallbacks
    end
    
    subgraph "Target Application"
        direction TB
        NativeLib["Native Library (.so)"]
        OriginalJNIEnv["Original JNIEnv"]
        JNI["JNI Calls"]
        
        NativeLib -->|"makes"| JNI
        JNI -->|"uses"| OriginalJNIEnv
    end
    
    JNIInterceptor -->|"intercepts"| JNI
    ShadowJNIEnv -->|"redirects to"| OriginalJNIEnv
```

Sources: [jnitrace/src/main.ts:1-318](), [README.md:124-155]()

## JNIInterceptor API

The JNIInterceptor exposes a simple API that allows developers to attach callbacks to specific JNI functions. It follows a pattern similar to Frida's Interceptor API.

```mermaid
classDiagram
    class JNIInterceptor {
        +attach(methodName: string, callbacks: JNIInvocationCallback): void
    }
    
    class JNIInvocationCallback {
        +onEnter(args: NativeArgumentValue[]): void
        +onLeave(retval: JNINativeReturnValue): void
        +methodDef: MethodDefinition
        +args: NativeArgumentValue[]
        +javaMethod: JavaMethod|null
        +backtrace: Backtrace|null
    }
    
    JNIInterceptor --> JNIInvocationCallback : uses
```

Sources: [jnitrace/src/main.ts:2-4](), [jnitrace/src/main.ts:83-318]()

## Interception Mechanism

The JNIInterceptor uses a sophisticated approach to intercept JNI calls without overloading the application.

### Shadow JNIEnv Strategy

Instead of hooking into the libart.so functions directly (which would intercept all JNI calls and cause performance issues), JNIInterceptor creates a custom JNIEnv structure with trampolines for each JNI function.

```mermaid
sequenceDiagram
    participant NativeLib as "Native Library"
    participant Shadow as "Shadow JNIEnv"
    participant Callback as "NativeCallback"
    participant Original as "Original JNIEnv"
    participant DataTransport as "DataTransport"
    
    NativeLib->>Shadow: Call JNI function
    Shadow->>Callback: Redirect to trampoline
    Callback->>Callback: Record function arguments
    Callback->>Original: Call original function
    Original-->>Callback: Return result
    Callback->>Callback: Record return value
    Callback->>DataTransport: Report call data
    Callback-->>Shadow: Return to trampoline
    Shadow-->>NativeLib: Return to native library
```

Sources: [README.md:124-137]()

### Handling Variadic Arguments

One of the challenges in JNI tracing is handling variadic arguments in functions like `CallObjectMethod`. JNIInterceptor solves this by:

1. Monitoring calls to `GetMethodID` and `GetStaticMethodID` to build a mapping of method IDs to method signatures
2. Using this mapping to dynamically create appropriate NativeCallbacks when variable argument JNI functions are called

```mermaid
graph TD
    subgraph "Method Signature Tracking"
        GetMethodID["GetMethodID Call"]
        MethodMap["Method ID to Signature Map"]
        GetMethodID -->|"updates"| MethodMap
    end
    
    subgraph "Variadic Call Handling"
        CallMethod["Call*Method"]
        DynamicCallback["Dynamic NativeCallback"]
        CallMethod -->|"extracts method ID"| ExtractID["Extract Method ID"]
        ExtractID -->|"looks up in"| MethodMap
        MethodMap -->|"enables creation of"| DynamicCallback
        DynamicCallback -->|"properly parses"| Arguments["Method Arguments"]
    end
```

Sources: [README.md:138-155]()

## Usage in jnitrace

In the main jnitrace application, JNIInterceptor is used extensively to attach to a wide range of JNI functions. The application defines two primary callback types:

1. `jniEnvCallback` - For intercepting JNIEnv function calls
2. `javaVMCallback` - For intercepting JavaVM function calls

These callbacks capture method arguments on entry and create a `MethodData` object on exit, which is then reported via the `DataTransport` class.

```mermaid
graph TD
    subgraph "jnitrace Application"
        Main["main.ts"]
        EnvCallback["jniEnvCallback"]
        VMCallback["javaVMCallback"]
        
        Main -->|"defines"| EnvCallback
        Main -->|"defines"| VMCallback
    end
    
    subgraph "JNI Functions"
        JNIEnvFuncs["JNIEnv Functions"]
        JavaVMFuncs["JavaVM Functions"]
    end
    
    subgraph "Reporting"
        MethodData["MethodData"]
        Transport["DataTransport"]
        
        MethodData -->|"sent via"| Transport
    end
    
    JNIInterceptor -->|"attach to"| JNIEnvFuncs
    JNIInterceptor -->|"attach to"| JavaVMFuncs
    
    JNIEnvFuncs -->|"trigger"| EnvCallback
    JavaVMFuncs -->|"trigger"| VMCallback
    
    EnvCallback -->|"creates"| MethodData
    VMCallback -->|"creates"| MethodData
```

Sources: [jnitrace/src/main.ts:55-81](), [jnitrace/src/main.ts:83-318]()

## Example Usage

JNIInterceptor is designed to be used in a similar way to Frida's Interceptor. Below is an example of how to use JNIInterceptor to trace a specific JNI function:

```javascript
import { JNIInterceptor } from "jnitrace-engine";

JNIInterceptor.attach("FindClass", {
    onEnter(args) {
        console.log("FindClass method called");
        this.className = Memory.readCString(args[1]);
    },
    onLeave(retval) {
        console.log("\tLoading Class:", this.className);
        console.log("\tClass ID:", retval.get());
    }
});
```

In the jnitrace application, multiple JNI functions are attached using consistent callbacks:

```javascript
JNIInterceptor.attach("FindClass", jniEnvCallback);
JNIInterceptor.attach("GetMethodID", jniEnvCallback);
JNIInterceptor.attach("RegisterNatives", jniEnvCallback);
// ... and many more
```

Sources: [README.md:70-83](), [jnitrace/src/main.ts:83-318]()

## Architecture Integration

The JNIInterceptor integrates with other jnitrace components to provide a complete JNI tracing solution.

```mermaid
flowchart TB
    subgraph "jnitrace System"
        CLI["Python CLI"]
        FridaClient["Frida Client"]
        
        subgraph "JavaScript Components"
            JNIInterceptor["JNIInterceptor"]
            DataTransport["DataTransport"]
            MethodData["MethodData"]
            JNILibraryWatcher["JNILibraryWatcher"]
        end
        
        CLI -->|"loads"| FridaClient
        FridaClient -->|"injects"| JNIInterceptor
        JNIInterceptor -->|"calls"| DataTransport
        DataTransport -->|"creates"| MethodData
        JNILibraryWatcher -->|"notifies"| JNIInterceptor
    end
    
    subgraph "Target Application"
        NativeLibs["Native Libraries"]
        JNICalls["JNI Calls"]
        
        NativeLibs -->|"make"| JNICalls
    end
    
    JNIInterceptor -->|"intercepts"| JNICalls
    MethodData -->|"reports to"| FridaClient
    FridaClient -->|"displays in"| CLI
```

Sources: [jnitrace/src/main.ts:1-9]()

## Summary

The JNIInterceptor is a critical component of jnitrace that enables the efficient interception of JNI calls. By creating a shadow JNIEnv structure with function trampolines, it allows for selective monitoring of JNI functions without impacting the overall application performance. The interception mechanism handles complex cases like variadic arguments by dynamically creating appropriate callbacks based on monitored method signatures.

This approach makes it possible to comprehensively trace JNI activity in Android applications, providing valuable insights for reverse engineering and application analysis.

---

# Page: DataTransport

# DataTransport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jnitrace/src/transport/data_transport.ts](jnitrace/src/transport/data_transport.ts)

</details>



## Purpose and Scope

The DataTransport class is a core component of jnitrace responsible for capturing, processing, and transmitting JNI call data between the instrumented Android application and the host system. It serves as the bridge between the JNI interception mechanism (described in [JNIInterceptor](#4.1)) and the data presentation layer in the Python client.

Sources: [jnitrace/src/transport/data_transport.ts:139-1000]()

## Overview

DataTransport captures detailed information about JNI method calls, enriches this data with contextual metadata, applies filtering rules, and transmits the processed information to the host system. It maintains state across method calls to provide richer context for understanding the JNI interactions.

### DataTransport in the jnitrace Architecture

```mermaid
flowchart TD
    subgraph "Target Android Application"
        JNI["JNI Functions"]
        JNIInt["JNIInterceptor"]
        DT["DataTransport"]
        JNIEnv["JNIEnv Shadow"]
        JavaVM["JavaVM Shadow"]
    end

    subgraph "Host System"
        FC["Frida Client"]
        CLI["jnitrace CLI"]
        TF["TraceFormatter"]
    end

    JNI -->|"intercepted by"| JNIInt
    JNIInt -->|"calls"| DT
    DT -->|"captures from"| JNIEnv
    DT -->|"captures from"| JavaVM
    DT -->|"sends via send()"| FC
    FC -->|"forwards to"| CLI
    CLI -->|"formats with"| TF
```

Sources: [jnitrace/src/transport/data_transport.ts:139-242]()

## Internal Data Structure

DataTransport maintains several internal data structures to keep track of JNI objects and their relationships:

```mermaid
classDiagram
    class DataTransport {
        -start: number
        -byteArraySizes: Map<string, number>
        -jobjects: Map<string, string>
        -jfieldIDs: Map<string, string>
        -jmethodIDs: Map<string, string>
        -jstrings: Map<string, string>
        -include: string[]
        -exclude: string[]
        +setIncludeFilter(include: string[])
        +setExcludeFilter(exclude: string[])
        +reportJavaVMCall(data: MethodData, context: NativePointer[])
        +reportJNIEnvCall(data: MethodData, context: NativePointer[])
    }

    class RecordJSONContainer {
        +type: string
        +call_type: string
        +method: JNIMethod
        +args: DataJSONContainer[]
        +ret: DataJSONContainer
        +thread_id: number
        +timestamp: number
        +java_params: string[]
        +backtrace: BacktraceJSONContainer[]
    }

    class DataJSONContainer {
        +value: NativeArgumentValue | NativeReturnValue
        +data: ArrayBuffer | other types
        +data_for: number
        +has_data: boolean
        -metadata: string
        +getMetadata()
        +setMetadata(metadata: string)
    }

    class BacktraceJSONContainer {
        +address: NativePointer
        +module: Module
        +symbol: DebugSymbol
    }

    class NativeMethodJSONContainer {
        +name: {[id: string]: string}
        +sig: {[id: string]: string}
        +addr: {[id: string]: string}
    }

    DataTransport -- RecordJSONContainer : creates
    RecordJSONContainer *-- DataJSONContainer : contains
    RecordJSONContainer *-- BacktraceJSONContainer : contains
    DataJSONContainer -- NativeMethodJSONContainer : can contain
```

Sources: [jnitrace/src/transport/data_transport.ts:14-136](), [jnitrace/src/transport/data_transport.ts:139-165]()

## State Management

DataTransport maintains state across JNI method calls through several specialized mapping tables. This state tracking enables it to enrich future JNI call data with contextual information.

### Key State Tracking Methods

| Method | Purpose | Source Line |
|--------|---------|-------------|
| `updateArrayLengths` | Tracks sizes of JNI array objects | 244-254 |
| `updateMethodIDs` | Maps methodIDs to human-readable method signatures | 256-265 |
| `updateFieldIDs` | Maps fieldIDs to field names and signatures | 267-276 |
| `updateClassIDs` | Maps class IDs to class names | 278-286 |
| `updateObjectIDsFromRefs` | Tracks object references from ref operations | 288-300 |
| `updateObjectIDsFromClass` | Updates mappings when getting class from object | 302-309 |
| `updateObjectIDsFromCall` | Tracks objects involved in JNI calls | 311-339 |
| `updateStringIDs` | Maps string IDs to their content | 341-350 |
| `updateState` | Central method that delegates to specific updaters | 352-375 |

Sources: [jnitrace/src/transport/data_transport.ts:244-375]()

## Data Capture and Processing Flow

```mermaid
sequenceDiagram
    participant JNIInt as JNIInterceptor
    participant DT as DataTransport
    participant Maps as "Internal Maps"
    participant JSON as "JSON Containers"
    participant Host as "Host System"

    JNIInt->>DT: reportJNIEnvCall(data, context)
    DT->>DT: updateState(data)
    DT->>Maps: Update mappings
    DT->>DT: addJNIEnvArgs(data, outputArgs)
    DT->>DT: addJNIEnvRet(data, outputRet)
    DT->>DT: enrichTraceData(data, args, ret)
    DT->>DT: shouldIgnoreMethod(data)
    
    alt Method should not be ignored
        DT->>JSON: Create RecordJSONContainer
        DT->>DT: createBacktrace(context, type)
        DT->>Host: send(output, sendData)
    end
```

Sources: [jnitrace/src/transport/data_transport.ts:204-242](), [jnitrace/src/transport/data_transport.ts:969-997]()

## Filtering Mechanism

DataTransport implements a filtering mechanism to control which JNI method calls are reported:

```mermaid
flowchart TD
    JNICall["JNI Method Call"]
    Filter["shouldIgnoreMethod()"]
    Include["Include Filters"]
    Exclude["Exclude Filters"]
    Report["Report Call"]
    Skip["Skip Call"]

    JNICall --> Filter
    Filter -->|"check"| Include
    Filter -->|"check"| Exclude
    Include -->|"matches include pattern"| Report
    Include -->|"no include patterns OR\ndoesn't match any"| Skip
    Exclude -->|"matches exclude pattern"| Skip
    Exclude -->|"no exclude patterns OR\ndoesn't match any"| Report
```

Sources: [jnitrace/src/transport/data_transport.ts:378-399](), [jnitrace/src/transport/data_transport.ts:167-173]()

## Data Enrichment

DataTransport enriches the raw JNI call data with contextual information using the state it has collected:

```mermaid
flowchart TD
    RawData["Raw JNI Call Data"]
    Enrich["enrichTraceData()"]
    Types["Types Class"]
    JobjectMap["jobjects Map"]
    JmethodMap["jmethodIDs Map"]
    JfieldMap["jfieldIDs Map"]
    JstringMap["jstrings Map"]
    EnrichedData["Enriched Data"]

    RawData --> Enrich
    Enrich -->|"check type"| Types
    Types -->|"if complex object type"| JobjectMap
    Types -->|"if jmethodID"| JmethodMap
    Types -->|"if jfieldID"| JfieldMap
    Types -->|"if jstring"| JstringMap
    JobjectMap --> EnrichedData
    JmethodMap --> EnrichedData
    JfieldMap --> EnrichedData
    JstringMap --> EnrichedData
```

Sources: [jnitrace/src/transport/data_transport.ts:401-464]()

## Specialized JNI Function Handlers

DataTransport contains specialized handlers for different types of JNI functions to properly extract and process their arguments and return values:

| Handler | Purpose | JNI Functions |
|---------|---------|---------------|
| `addDefineClassArgs` | Handle class definition data | DefineClass |
| `addFindClassArgs` | Process class name lookup | FindClass |
| `addThrowNewArgs` | Process exception throws | ThrowNew |
| `addGetGenericIDArgs` | Handle method/field ID retrieval | GetMethodID, GetFieldID, etc. |
| `addNewStringArgs` | Process string creation | NewString |
| `addNewStringUTFArgs` | Process UTF string creation | NewStringUTF |
| `addRegisterNativesArgs` | Handle native method registration | RegisterNatives |
| `addGetJavaVMArgs` | Process JavaVM retrieval | GetJavaVM |
| `addReleaseElementsArgs` | Handle array access | Release*Elements |

Sources: [jnitrace/src/transport/data_transport.ts:465-818](), [jnitrace/src/transport/data_transport.ts:929-942]()

## Data Transmission

The final step in DataTransport's process is to package and send the captured data to the host system:

```mermaid
flowchart TD
    Data["Method Data"]
    Args["Arguments"]
    Ret["Return Value"]
    Backtrace["Backtrace"]
    Create["Create RecordJSONContainer"]
    JSON["JSON Data Structure"]
    Send["send() to Host"]
    
    Data --> Create
    Args --> Create
    Ret --> Create
    Backtrace --> Create
    Create --> JSON
    JSON --> Send
```

Sources: [jnitrace/src/transport/data_transport.ts:969-997]()

## Example Data Flow

Let's trace a typical data flow through the DataTransport system for a JNI call:

1. JNIInterceptor intercepts a JNI method call and collects arguments and return values
2. JNIInterceptor calls `reportJNIEnvCall()` with this data and context
3. DataTransport updates its internal state maps with new information
4. Method-specific handlers process arguments (e.g., `addFindClassArgs()` for FindClass)
5. DataTransport enriches the data with metadata from previous calls
6. The filtering system determines if the call should be reported
7. If the call passes filtering, a complete RecordJSONContainer is constructed
8. The container is sent to the host via Frida's `send()` mechanism

Sources: [jnitrace/src/transport/data_transport.ts:139-1000]()

## Integration with Other Components

DataTransport integrates with other parts of the jnitrace system:

1. **MethodData**: Provides structured method call data to process
2. **Types**: Utility for type conversions and size calculations
3. **Config**: System configuration (accessed via singleton)
4. **JNIMethod**: Method metadata from jnitrace-engine
5. **Frida APIs**: For backtrace generation and data transmission

Sources: [jnitrace/src/transport/data_transport.ts:1-4](), [jnitrace/src/transport/data_transport.ts:944-967]()

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [jnitrace/src/utils/java_method.ts](jnitrace/src/utils/java_method.ts)
- [jnitrace/src/utils/method_data.ts](jnitrace/src/utils/method_data.ts)
- [jnitrace/src/utils/types.ts](jnitrace/src/utils/types.ts)

</details>



## Introduction

The Utility Classes in jnitrace provide essential support functions for the core JNI interception functionality. These classes handle method data representation, type conversions, and Java method signature parsing. They serve as the backbone for processing intercepted JNI calls and transforming data between different representations.

For information about the core interception mechanism, see [JNI Tracing Mechanism](#2.1). For details on how intercepted data is transmitted, see [DataTransport](#4.2).

## Overview

The jnitrace utility layer consists of three main classes that work together to process and represent JNI method calls:

```mermaid
classDiagram
    class MethodData {
        -JNIMethod _method
        -JavaMethod _jmethod
        -NativeArgumentValue[] _args
        -string[] _jparams
        -NativeReturnValue _ret
        +getMethod()
        +getJavaMethod()
        +getArgs()
        +getArgAsPtr()
        +getArgAsNum()
        +getJParams()
        +getRet()
    }
    
    class JavaMethod {
        -string __
        -string[] _params
        -string _ret
        +getParams()
        +getNativeParams()
        +getFridaParams()
        +getRet()
        +getFridaRet()
    }
    
    class Types {
        +isComplexObjectType(type)
        +sizeOf(type)
        +convertNativeJTypeToFridaType(jtype)
        +convertJTypeToNativeJType(jtype)
    }

    MethodData --> JavaMethod : references
    JavaMethod --> Types : uses for conversions
```

Sources: [jnitrace/src/utils/method_data.ts:1-62](), [jnitrace/src/utils/java_method.ts:1-100](), [jnitrace/src/utils/types.ts:1-138]()

## Data Flow and Integration

These utility classes form a pipeline for processing JNI method call data:

```mermaid
flowchart TD
    subgraph "JNI Interception"
        JNICalls["JNI Function Calls"]
    end
    
    subgraph "Utility Processing"
        JM["JavaMethod Class"]
        MD["MethodData Class"]
        T["Types Utility"]
        
        JM -->|"Provides type information"| MD
        JM -->|"Uses for type conversion"| T
    end
    
    subgraph "Core System"
        DT["DataTransport"]
        JI["JNIInterceptor"]
    end
    
    JNICalls -->|"Raw call data"| JI
    JI -->|"Creates"| MD
    JI -->|"Creates"| JM
    MD -->|"Structured data"| DT
    DT -->|"Sends to Python"| Output["Trace Output"]
```

Sources: [jnitrace/src/utils/method_data.ts:5-62](), [jnitrace/src/utils/java_method.ts:5-97]()

## MethodData Class

The `MethodData` class acts as a container for intercepted JNI method call information. It stores the original JNI method, the corresponding Java method (if available), the arguments passed to the method, and the return value.

### Key Properties

- `method`: The intercepted JNI method
- `javaMethod`: The corresponding Java method (if available)
- `args`: Arguments passed to the method
- `jParams`: Java parameter types
- `ret`: The return value from the method call

### Key Methods

- `getArgAsPtr()`: Retrieves an argument as a pointer
- `getArgAsNum()`: Retrieves an argument as a numeric value

### Usage Context

The `MethodData` class is used by the `DataTransport` component to structure and organize intercepted JNI calls before sending them to the Python component for processing and display.

Sources: [jnitrace/src/utils/method_data.ts:5-62]()

## JavaMethod Class

The `JavaMethod` class parses and represents Java method signatures. It extracts information about parameter types and return types from JNI method signatures in standard Java format (e.g., `(Ljava/lang/String;I)V`).

### Method Signature Parsing

The class parses Java method signatures by:
1. Identifying parameters between the opening `(` and closing `)` characters
2. Recognizing the return type after the closing parenthesis
3. Handling array types indicated by `[` prefix
4. Processing primitive types and object types

### Key Methods and Properties

- `params`: Returns the original Java parameter types
- `nativeParams`: Converts Java parameter types to native JNI types
- `fridaParams`: Converts Java parameter types to Frida-compatible types
- `ret`: Returns the original Java return type
- `fridaRet`: Converts the Java return type to a Frida-compatible type

Sources: [jnitrace/src/utils/java_method.ts:5-97]()

## Types Utility

The `Types` utility provides methods for working with Java, JNI, and Frida types. It facilitates the conversion between different type systems and provides information about type characteristics.

### Key Functions

#### Type Identification

- `isComplexObjectType`: Determines if a type is a complex object type (jobject, jclass, etc.)

```typescript
isComplexObjectType(type: string): boolean
```

#### Size Determination

- `sizeOf`: Returns the size in bytes of a specified type

```typescript
sizeOf(type: string): number
```

#### Type Conversion

- `convertNativeJTypeToFridaType`: Converts JNI native types to Frida types
- `convertJTypeToNativeJType`: Converts Java types to JNI native types

### Type Conversion Table

| Java Type | Native JNI Type | Frida Type |
|-----------|----------------|------------|
| B | jbyte | char |
| S | jshort | int16 |
| I | jint | int |
| J | jlong | int64 |
| F | jfloat | float |
| D | jdouble | double |
| C | jchar | uint16 |
| Z | jboolean | char |
| L* | jobject | pointer |
| [* | j*Array | pointer |

Sources: [jnitrace/src/utils/types.ts:5-135]()

## Interaction Example

To demonstrate how these utility classes work together, let's consider a typical scenario of processing a JNI method call:

1. The `JNIInterceptor` intercepts a call to a JNI method
2. A `JavaMethod` instance is created to parse the method signature
3. The `Types` utility is used to convert between different type representations
4. A `MethodData` instance is created to store all the information about the call
5. The `DataTransport` component uses this `MethodData` to send the information to the Python client

```mermaid
sequenceDiagram
    participant JNIInterceptor
    participant MethodData
    participant JavaMethod
    participant Types
    participant DataTransport
    
    JNIInterceptor->>JavaMethod: new JavaMethod(signature)
    JavaMethod->>Types: convertJTypeToNativeJType()
    Types-->>JavaMethod: return converted types
    JNIInterceptor->>MethodData: new MethodData(method, args, ret, jmethod)
    JNIInterceptor->>DataTransport: send(methodData)
    
    Note over MethodData,JavaMethod: MethodData holds JavaMethod instance
    Note over JavaMethod,Types: JavaMethod uses Types for conversions
```

Sources: [jnitrace/src/utils/method_data.ts:16-31](), [jnitrace/src/utils/java_method.ts:12-62](), [jnitrace/src/utils/types.ts:91-134]()

## Conclusion

The utility classes in jnitrace provide essential functionality for processing and representing JNI method calls. The `MethodData` class stores information about intercepted calls, the `JavaMethod` class parses Java method signatures, and the `Types` utility handles type conversions between different systems. Together, these classes form the backbone of jnitrace's ability to intercept, interpret, and present JNI calls in a structured and meaningful way.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)

</details>



This guide provides comprehensive instructions on how to effectively use JNITrace for monitoring Java Native Interface (JNI) calls in Android applications. JNITrace enables dynamic analysis of the communication between Java and native code, making it a valuable tool for Android application reverse engineering.

For information about the overall architecture and technical components, see [Architecture](#2).

## Installation

JNITrace can be easily installed using pip, the Python package manager:

```
pip install jnitrace
```

### Prerequisites

Before using JNITrace, ensure you have the following:

* An Android device or emulator (supporting arm, arm64, x86, or x64 architecture)
* Frida server installed and running on the Android device (version > 14)
* A host computer with Python 3 and pip installed (Linux, macOS, or Windows)

To start the Frida server on your Android device:

```
adb shell /data/local/tmp/frida-server
```

Sources: [README.md:13-66]()

## Basic Usage

JNITrace requires at minimum two parameters to run:

```
jnitrace -l <library_name> <package_name>
```

* `-l <library_name>`: Specifies the native library to trace
* `<package_name>`: The Android package name to trace

Example:
```
jnitrace -l libnative-lib.so com.example.myapplication
```

To trace all libraries in an application, use the wildcard:
```
jnitrace -l * com.example.myapplication
```

### Basic Usage Workflow

```mermaid
flowchart LR
    subgraph "Host Computer"
        A["jnitrace command"] --> B["Frida Client"]
    end
    
    subgraph "Android Device"
        B --> C["Frida Server"]
        C --> D["Target App Process"]
        
        subgraph "Inside App"
            D --> E["JNI Interception"]
            E <--> F["Native Libraries"]
            E <--> G["Java Code"]
        end
    end
    
    E --> B
    B --> A
```

Sources: [README.md:26-34](), [jnitrace/jnitrace.py:552-627]()

## Command-Line Options

JNITrace provides numerous options for customizing the tracing process:

### Connection Options
* `-R <host:port>`: Connect to a remote Frida server (default: 127.0.0.1:27042)
* `-m <spawn|attach>`: Injection method (default: spawn)

### Filtering Options
* `-l <library>`: Specify libraries to trace (can be used multiple times, or use * for all)
* `-i <regex>`: Include only JNI methods matching the regex pattern
* `-e <regex>`: Exclude JNI methods matching the regex pattern
* `-I <string>`: Include only specific library exports
* `-E <string>`: Exclude specific library exports
* `--ignore-env`: Ignore JNIEnv calls
* `--ignore-vm`: Ignore JavaVM calls

### Output Options
* `-b <fuzzy|accurate|none>`: Control backtrace output (default: accurate)
* `--hide-data`: Hide detailed data in output
* `-o <file.json>`: Save trace data to a JSON file

### Integration Options
* `-p <script.js>`: Run a custom Frida script before JNITrace
* `-a <script.js>`: Run a custom Frida script after JNITrace
* `--aux <name=(string|bool|int)value>`: Pass custom parameters when spawning the application

### Command Line Options Diagram

```mermaid
graph TD
    subgraph "jnitrace Command Options"
        A["jnitrace"] --> B["Connection Options"]
        A --> C["Filtering Options"]
        A --> D["Output Options"]
        A --> E["Integration Options"]
        
        B --> B1["-R &lt;host:port&gt;\nRemote connection"]
        B --> B2["-m &lt;spawn|attach&gt;\nInjection method"]
        
        C --> C1["-l &lt;library&gt;\nLibraries to trace"]
        C --> C2["-i &lt;regex&gt;\nInclude methods"]
        C --> C3["-e &lt;regex&gt;\nExclude methods"]
        C --> C4["-I &lt;string&gt;\nInclude exports"]
        C --> C5["-E &lt;string&gt;\nExclude exports"]
        C --> C6["--ignore-env\nIgnore JNIEnv calls"]
        C --> C7["--ignore-vm\nIgnore JavaVM calls"]
        
        D --> D1["-b &lt;fuzzy|accurate|none&gt;\nBacktrace control"]
        D --> D2["--hide-data\nHide detailed data"]
        D --> D3["-o &lt;file.json&gt;\nSave to JSON"]
        
        E --> E1["-p &lt;script.js&gt;\nPrepend script"]
        E --> E2["-a &lt;script.js&gt;\nAppend script"]
        E --> E3["--aux &lt;name=(type)value&gt;\nCustom spawn parameters"]
    end
```

Sources: [jnitrace/jnitrace.py:473-522](), [README.md:35-58]()

## Advanced Features

### Filtering Methods

JNITrace allows you to include or exclude specific JNI methods to focus your analysis:

| Option | Purpose | Example |
|--------|---------|---------|
| `-i <regex>` | Include only methods matching pattern | `-i Get -i RegisterNatives` |
| `-e <regex>` | Exclude methods matching pattern | `-e ^Find -e GetEnv` |

This is particularly useful for reducing noise in large applications with many JNI calls.

### Library Export Filtering

Track only specific exported functions from native libraries:

| Option | Purpose | Example |
|--------|---------|---------|
| `-I <string>` | Include only specific exports | `-I stringFromJNI -I nativeMethod([B)V` |
| `-E <string>` | Exclude specific exports | `-E JNI_OnLoad -E nativeMethod` |

### Backtrace Options

Control the level of backtrace information:

| Option | Description |
|--------|-------------|
| `-b fuzzy` | Less accurate but more comprehensive |
| `-b accurate` | More reliable but potentially limited |
| `-b none` | Disable backtrace completely |

### Custom Scripts

Integrate custom Frida scripts with JNITrace:

* `-p <script.js>`: Runs before JNITrace, useful for bypassing anti-Frida techniques
* `-a <script.js>`: Runs after JNITrace is loaded

### JSON Output

Save the trace data to a JSON file for later analysis:

```
jnitrace -l libnative-lib.so -o trace.json com.example.myapplication
```

### Advanced Configuration Diagram

```mermaid
sequenceDiagram
    participant User
    participant JNITrace as "jnitrace"
    participant Filters as "Method Filters"
    participant Scripts as "Custom Scripts"
    participant Target as "Target App"
    participant Output as "Output Handler"
    
    User->>JNITrace: Start with options
    JNITrace->>Filters: Configure filters
    JNITrace->>Scripts: Load prepend script (if any)
    JNITrace->>Target: Inject tracing code
    JNITrace->>Scripts: Load append script (if any)
    Target->>Filters: JNI calls
    Filters->>Output: Filtered calls
    Output->>User: Console output
    Output->>Output: JSON file (if specified)
```

Sources: [README.md:35-58](), [jnitrace/jnitrace.py:473-627]()

## Interpreting Output

JNITrace displays the intercepted JNI calls in a structured format:

### Output Components

1. **Thread ID**: Each thread is assigned a unique color
2. **Method Name**: The JNI API method being called
3. **Arguments**: Prefixed with `|-`
4. **Return Values**: Prefixed with `|=`
5. **Backtrace**: Call stack if enabled

### Sample Output Structure

```
/* TID 1234 */
[+] JNIEnv->FindClass

|-  jclass*: 0x1234abcd    { "java/lang/String" }

|=  jclass: 0xfedcba98
```

In this example:
- Call came from thread ID 1234
- The JNI method called was `FindClass`
- The argument was a class name pointer
- The return value was a jclass reference

### Data Representation

For complex data types, JNITrace shows additional information:

1. **Method, Field, and Class IDs**: Shows Java type in curly braces
2. **Buffers**: Displayed as hexdumps below the argument value
3. **Java Method Calls**: Shows method signature information

### Output Format Diagram

```mermaid
graph TD
    subgraph "JNITrace Output Format"
        A["Thread ID"] --> B["Method Name"]
        B --> C["Arguments"]
        C --> D["Return Value"]
        D --> E["Backtrace (if enabled)"]
        
        C --> C1["Simple Types"]
        C --> C2["Complex Types"]
        
        C2 --> C21["Buffer Data\nHexdump"]
        C2 --> C22["Java References\nw/ Metadata"]
    end
```

Sources: [README.md:100-122](), [jnitrace/jnitrace.py:69-448]()

## Troubleshooting

### Common Issues

1. **Frida Connection Problems**
   - Ensure Frida server is running with `adb shell ps | grep frida-server`
   - Check the connection with `frida-ps -U` for USB or `frida-ps -R` for remote

2. **Target Application Crashes**
   - Try running with more selective method filtering using `-i` and `-e` options
   - Use `-m attach` instead of spawn for apps with anti-tampering

3. **Missing Data in Output**
   - JNITrace can only display data for methods it has observed
   - Run the application longer or interact with it to trigger more JNI calls

4. **Performance Issues**
   - Trace fewer libraries using specific `-l` parameters
   - Use method filtering with `-i`, `-e`, `-I`, and `-E`
   - Consider disabling backtrace with `-b none`

### Recommended Testing Environment

For best results, most testing has been done on an Android x86_64 emulator running Marshmallow. If you experience issues on other devices, consider testing on a similar emulator.

Sources: [README.md:166-179]()

## Advanced Usage Scenarios

### Anti-Frida Bypass

To bypass anti-debugging or anti-Frida protection:

```
jnitrace -l libnative-lib.so -p anti_frida_bypass.js com.example.protected
```

### Focusing on Specific Methods

For targeted analysis of specific JNI functionality:

```
jnitrace -l libnative-lib.so -i GetStringUTF -i RegisterNatives com.example.myapp
```

### Monitoring Library Loading

To focus only on library loading and registration:

```
jnitrace -l * -i RegisterNatives -i FindClass com.example.myapp
```

### Exporting for Further Analysis

Generate a JSON file for custom post-processing:

```
jnitrace -l * -o trace.json com.example.myapp
```

Sources: [README.md:35-58](), [jnitrace/jnitrace.py:473-637]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [setup.py](setup.py)

</details>



This document provides instructions for installing jnitrace, a Frida-based tool for tracing JNI API calls in Android applications. For information on how to use jnitrace after installation, see [Basic Examples](#5.2).

## Prerequisites

Before installing jnitrace, ensure your environment meets these requirements:

| Component | Requirements |
|-----------|--------------|
| Host System | Linux, macOS, or Windows with Python 3.0+ |
| Android Device | arm, arm64, x86, or x64 architecture |
| Frida | Frida server on Android device, Frida client (v14.0.5+) |
| Python Packages | colorama, hexdump |

Sources: [setup.py:34-38](), [README.md:19-23]()

## Installation Architecture

jnitrace uses a host-device architecture where the tool runs on your computer while interacting with an Android device running Frida server.

```mermaid
graph TD
    subgraph "Host Computer"
        Python["Python 3.0+"]
        PythonPackages["Python Packages"]
        JNITrace["jnitrace CLI"]
        FridaClient["Frida Client"]
    end
    
    subgraph "Android Device"
        FridaServer["Frida Server"]
        App["Target Android App"]
    end
    
    Python -->|"prerequisite for"| PythonPackages
    PythonPackages -->|"includes"| JNITrace
    PythonPackages -->|"includes"| FridaClient
    FridaClient <-->|"connects to"| FridaServer
    FridaServer -->|"instruments"| App
    JNITrace -->|"commands"| FridaClient
```

Sources: [README.md:19-23]()

## Installation Methods

### Using pip (Recommended)

The easiest and recommended way to install jnitrace is using pip:

```
pip install jnitrace
```

This command automatically installs jnitrace and its Python dependencies (`frida`, `colorama`, and `hexdump`).

Sources: [README.md:15-17](), [setup.py:35-38]()

### Building from Source

For development or customization, you can build jnitrace from source:

1. Install Node.js (required for the JavaScript component)
2. Clone the repository:
   ```
   git clone https://github.com/chame1eon/jnitrace.git
   cd jnitrace
   ```
3. Install JavaScript dependencies and build:
   ```
   npm install
   npm run watch
   ```
4. In another terminal, install the Python package in development mode:
   ```
   pip install -e .
   ```

```mermaid
graph TD
    subgraph "Build Process"
        Clone["Clone Repository"]
        NPMInstall["npm install"]
        NPMBuild["npm run watch"]
        PIPInstall["pip install -e ."]
    end
    
    subgraph "Development Dependencies"
        Node["Node.js"]
        FridaCompile["frida-compile"]
        TypeScript["TypeScript"]
        ESLint["ESLint"]
    end
    
    subgraph "Output"
        JSBuild["jnitrace.js"]
        PythonPackage["jnitrace Python Package"]
    end
    
    Node -->|"prerequisite for"| NPMInstall
    Clone --> NPMInstall
    NPMInstall -->|"installs"| FridaCompile
    NPMInstall -->|"installs"| TypeScript
    NPMInstall -->|"installs"| ESLint
    NPMBuild -->|"uses"| FridaCompile
    NPMBuild -->|"compiles to"| JSBuild
    Clone --> PIPInstall
    PIPInstall -->|"installs"| PythonPackage
    JSBuild -->|"used by"| PythonPackage
```

Sources: [README.md:89-98](), [package.json:7-24]()

## Setting up Frida Server

jnitrace requires a running Frida server on the Android device:

1. Download the appropriate Frida server for your device architecture from the Frida releases page
2. Push the Frida server to your Android device:
   ```
   adb push frida-server-<version>-android-<arch> /data/local/tmp/frida-server
   ```
3. Make the server executable:
   ```
   adb shell chmod 755 /data/local/tmp/frida-server
   ```
4. Start the server:
   ```
   adb shell /data/local/tmp/frida-server
   ```

Sources: [README.md:60-65]()

## Dependency Details

### Python Dependencies

jnitrace requires the following Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| frida | ≥14.0.5 | Core instrumentation functionality |
| colorama | Any | Terminal color output |
| hexdump | Any | Buffer data visualization |

Sources: [setup.py:35-38]()

### JavaScript Dependencies

When building from source, these JavaScript dependencies are used:

| Package | Purpose |
|---------|---------|
| jnitrace-engine | Core JNI tracing engine |
| frida-compile | Compiles TypeScript to JavaScript |
| @types/frida-gum | TypeScript definitions for Frida |
| @types/node | TypeScript definitions for Node.js |

Sources: [package.json:13-24]()

## Verifying Installation

To verify that jnitrace is installed correctly:

1. Check the installed version:
   ```
   jnitrace --help
   ```
   
2. Ensure Frida can see your device:
   ```
   frida-ls-devices
   ```
   
3. Check that your device has the Frida server running:
   ```
   frida-ps -U
   ```

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `frida not found` error | Install Frida: `pip install frida>=14.0.5` |
| No devices detected | Check USB connection and ensure Frida server is running |
| ADB device unauthorized | Authorize USB debugging on your Android device |
| Permission denied | Run ADB as root or with sufficient permissions |

### Version Compatibility

jnitrace requires Python 3.0 or greater and is compatible with:
- Python 3.4
- Python 3.5
- Python 3.6
- Python 3.7

Frida version must be 14.0.5 or higher.

Sources: [setup.py:26-30](), [setup.py:34-36]()

---

# Page: Basic Examples

# Basic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)

</details>



This document provides basic examples of using jnitrace to trace JNI API calls in Android applications. It covers common command-line usage patterns and explains how to interpret the output. For advanced features such as filtering and custom scripting, see [Advanced Features](#5.3).

## Getting Started

To begin using jnitrace, you need to have Frida server running on your Android device and the target application installed. The simplest way to trace JNI calls in an application is by specifying a native library to monitor:

```bash
jnitrace -l libnative-lib.so com.example.myapplication
```

This command will:
1. Start the target application (`com.example.myapplication`)
2. Inject the jnitrace instrumentation
3. Monitor all JNI calls made through the specified library (`libnative-lib.so`)
4. Display the results in real-time on the console

### Basic Command Flow

```mermaid
flowchart LR
    subgraph "Command execution"
        CLI["CLI command\njnitrace -l lib.so app"]
        args["Parse arguments\n_parse_args()"]
        device["Connect to device\nfrida.get_usb_device()"]
        spawn["Spawn or attach\ndevice.spawn()/attach()"]
        script["Load jnitrace script\nsession.create_script()"]
        trace["Display trace\nTraceFormatter.on_message()"]
    end
    CLI --> args --> device --> spawn --> script --> trace
```

Sources: [jnitrace/jnitrace.py:454-473](), [jnitrace/jnitrace.py:552-616]()

## Common Usage Examples

### Tracing a Specific Library

This is the most basic and common use case - tracing a single native library:

```bash
jnitrace -l libnative-lib.so com.example.myapplication
```

### Tracing Multiple Libraries

To trace multiple specific libraries, use the `-l` flag multiple times:

```bash
jnitrace -l libnative-lib.so -l libcrypto.so com.example.myapplication
```

### Tracing All Libraries

To trace JNI calls from all libraries in the application:

```bash
jnitrace -l * com.example.myapplication
```

This can generate a lot of output, so consider using with filtering options (see [Advanced Features](#5.3)).

### Different Attach Methods

By default, jnitrace uses the "spawn" method which launches the application. To attach to an already running application:

```bash
jnitrace -m attach -l libnative-lib.so com.example.myapplication
```

The spawn method is generally recommended as it ensures jnitrace can intercept all JNI calls from the start of the application.

```mermaid
flowchart TD
    subgraph "Attach Methods"
        input["jnitrace command"]
        choice{"Attach method?"}
        spawn["Spawn method\ndevice.spawn([args.target])"]
        attach["Attach method\ndevice.get_process(args.target).pid"]
        session["Create Frida session\ndevice.attach(pid)"]
        scriptLoad["Load jnitrace script"]
        resumeApp["Resume application\ndevice.resume(pid)"]
        output["Trace output"]
    end
    input --> choice
    choice -->|"-m spawn (default)"| spawn
    choice -->|"-m attach"| attach
    spawn --> session
    attach --> session
    session --> scriptLoad
    scriptLoad -->|"If spawn mode"| resumeApp
    scriptLoad -->|"If attach mode"| output
    resumeApp --> output
```

Sources: [jnitrace/jnitrace.py:579-587](), [jnitrace/jnitrace.py:625-626]()

### Saving Output to JSON

To save the trace output to a JSON file for later analysis:

```bash
jnitrace -l libnative-lib.so -o output.json com.example.myapplication
```

The JSON output contains all the trace information including method calls, arguments, return values, and timestamps.

Sources: [jnitrace/jnitrace.py:630-632](), [jnitrace/jnitrace.py:374-415]()

## Understanding the Output

### Output Components

When you run jnitrace, the output follows a consistent format:

```
   TID 1234          /* Thread ID */
   123 ms [+] JNIEnv->FindClass  /* Timestamp, JNI structure and method name */
   |    - jclass: 0x12345678     /* Arguments with types and values */
   |    = jclass: 0x87654321     /* Return value */
```

### Data Flow

```mermaid
flowchart TD
    subgraph "Host Computer"
        CLI["jnitrace CLI"]
        formatter["TraceFormatter\nFormatting and display"]
    end
    
    subgraph "Android Device"
        frida["Frida Server"]
        subgraph "Target Application"
            JNI["JNI API Calls"]
            intercept["JNIInterceptor\nTraces JNI functions"]
            transport["DataTransport\nCaptures call data"]
        end
    end
    
    JNI --> intercept
    intercept --> transport
    transport -->|"JSON message"| frida
    frida -->|"JSON + binary data"| CLI
    CLI --> formatter
```

Sources: [jnitrace/jnitrace.py:424-448](), [README.md:100-121]()

### Elements of Trace Output

A full trace output contains several key elements:

1. **Thread ID** - Shows which thread made the JNI call (color-coded)
2. **Timestamp** - Milliseconds since tracing began
3. **JNI Method** - The name of the JNI function called
4. **Arguments** - Input arguments to the function (prefixed with `|-`)
5. **Return Value** - The function's return value (prefixed with `|=`)
6. **Data Dumps** - For buffer arguments, hexdumps show the content
7. **Backtrace** - Optional stack trace showing what led to the JNI call

```mermaid
flowchart TD
    subgraph "Trace Output Structure"
        header["Thread ID and timestamp"]
        method["JNI Method name"]
        args["Arguments\n|- arg_type: value { metadata }"]
        ret["Return value\n|= ret_type: value { metadata }"]
        data["Additional data\n: hexdump or string data"]
        bt["Backtrace (if enabled)\n|-> address: function (module)"]
    end
    
    header --> method --> args --> ret --> data --> bt
```

Sources: [jnitrace/jnitrace.py:91-99](), [jnitrace/jnitrace.py:145-152](), [README.md:100-121]()

## Example Interpretation

Let's look at a sample output from tracing `FindClass`:

```
   TID 3456
   789 ms [+] JNIEnv->FindClass
   |    - const char*: 0x12345678    { "java/lang/String" }
   |    = jclass: 0x87654321
```

This indicates:
- Thread 3456 called the JNI function `FindClass`
- The call occurred 789 milliseconds after tracing began
- It was looking for the Java class "java/lang/String"
- The function returned a jclass reference (0x87654321)

For method calls, the output would include the method signature and arguments:

```
   TID 3456
   790 ms [+] JNIEnv->CallObjectMethod
   |    - jobject: 0x11223344        { instance of java/lang/String }
   |    - jmethodID: 0x12345678      { String.getBytes() }
   |    = jobject: 0x87654321        { instance of [B }
   :    48 65 6c 6c 6f 20 57 6f 72 6c 64                 Hello World
```

This shows:
- A call to get the bytes from a String object
- The first argument is the String instance
- The second argument is the method ID for getBytes()
- The return value is a byte array
- The data section shows the actual bytes ("Hello World")

Sources: [README.md:100-121]()

## Essential Command Patterns

The following table summarizes the most common command patterns:

| Purpose | Command |
|---------|---------|
| Trace a single library | `jnitrace -l libnative-lib.so com.example.app` |
| Trace multiple libraries | `jnitrace -l lib1.so -l lib2.so com.example.app` |
| Trace all libraries | `jnitrace -l * com.example.app` |
| Attach to running app | `jnitrace -m attach -l lib.so com.example.app` |
| Save output to JSON | `jnitrace -l lib.so -o output.json com.example.app` |
| Show backtrace | `jnitrace -b accurate -l lib.so com.example.app` |

Sources: [jnitrace/jnitrace.py:474-516](), [README.md:26-57]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)

</details>



This document covers the advanced features of jnitrace that allow for more precise and customized JNI API tracing. These features enable better control over what gets traced, how backtraces are generated, customizing the output format, and extending functionality with custom scripts. For basic usage examples, refer to [Basic Examples](#5.2), and for help interpreting the trace output, see [Interpreting Output](#5.4).

## Filtering Options

jnitrace provides several powerful filtering mechanisms to focus your tracing efforts on specific areas of interest, reducing noise and improving performance.

### Method Name Filtering

You can include or exclude specific JNI methods using regular expressions:

```bash
# Only trace methods containing "Register" or "Find" in their names
jnitrace -l libnative-lib.so -i Register -i Find com.example.app

# Exclude GetStringUTFChars and DeleteLocalRef calls
jnitrace -l libnative-lib.so -e GetStringUTFChars -e DeleteLocalRef com.example.app
```

Method filters are applied to both JNIEnv and JavaVM function calls. The filtering system works as follows:

```mermaid
flowchart TD
    A["JNI Method Call"] --> B{"Included by -i filter?"}
    B -->|"Yes or No -i filter"| C{"Excluded by -e filter?"}
    B -->|"No"| E["Skip Tracing"]
    C -->|"Yes"| E
    C -->|"No"| D["Trace Method"]
```

Sources: [jnitrace/jnitrace.py:484-487](), [README.md:41-44]()

### Export Filtering

Export filters target the exported functions from native libraries:

```bash
# Only trace the stringFromJNI export
jnitrace -l libnative-lib.so -I stringFromJNI com.example.app

# Trace all exports except JNI_OnLoad
jnitrace -l libnative-lib.so -E JNI_OnLoad com.example.app
```

This filtering happens at a different level than method filtering:

```mermaid
flowchart TD
    A["Native Library Load"] --> B["Scan Exports"]
    B --> C{"Export Filter Applied?"}
    C -->|"Yes"| D["Apply Include Filter (-I)"]
    C -->|"No"| F["Hook All Exports"]
    D --> E{"Export Matches Filter?"}
    E -->|"Yes"| F
    E -->|"No"| G["Skip Export"]
    F --> H["Hook Function"]
    H --> I["Apply Method Filters"]
```

Sources: [jnitrace/jnitrace.py:488-491](), [README.md:45-51]()

## Backtrace Options

jnitrace can display a backtrace for each JNI call, showing the call chain that led to the JNI function:

```bash
# Use accurate backtracer (default)
jnitrace -l libnative-lib.so -b accurate com.example.app

# Use fuzzy backtracer (may provide more info but less accurate)
jnitrace -l libnative-lib.so -b fuzzy com.example.app

# Disable backtracing
jnitrace -l libnative-lib.so -b none com.example.app
```

The backtrace system works as follows:

```mermaid
flowchart TD
    A["JNI Call Intercepted"] --> B{"Backtrace Mode?"}
    B -->|"none"| C["Continue Without Backtrace"]
    B -->|"accurate"| D["Generate Accurate Backtrace"]
    B -->|"fuzzy"| E["Generate Fuzzy Backtrace"]
    D --> F["Include Symbol Information"]
    E --> F
    F --> G["Format Backtrace"]
    G --> H["Add to Trace Output"]
```

The backtrace feature attempts to resolve function names and module information for each address in the call stack. In v2.2.0, debug symbol resolution was improved to provide more meaningful backtraces.

Sources: [jnitrace/jnitrace.py:481-483](), [README.md:38-40](), [CHANGELOG.md:64-66]()

## Output Customization

### JSON Output

For advanced analysis, you can export trace data to a JSON file:

```bash
jnitrace -l libnative-lib.so -o trace.json com.example.app
```

This creates a structured JSON file containing all trace information, which can be parsed and analyzed by other tools or custom scripts.

```mermaid
flowchart TD
    A["TraceFormatter"] --> B["Console Output"]
    A --> C{"JSON Output Enabled?"}
    C -->|"Yes"| D["Build JSON Record"]
    D --> E["Add to Output Buffer"]
    E --> F["Write to File on Exit"]
```

The JSON output includes all traced method calls, arguments, return values, and additional metadata that may not be visible in the console output.

Sources: [jnitrace/jnitrace.py:502-503](), [jnitrace/jnitrace.py:630-632](), [README.md:52]()

### Display Customization

You can reduce output verbosity by hiding additional data:

```bash
jnitrace -l libnative-lib.so --hide-data com.example.app
```

This option suppresses hexdump output and other detailed data displays, making the trace more compact.

Sources: [jnitrace/jnitrace.py:492-493](), [README.md:55]()

## Custom Scripts Integration

jnitrace allows extending its functionality by loading custom Frida scripts:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "jnitrace CLI"
    participant PreScript as "Pre-load Script"
    participant JNITrace as "JNITrace Script"
    participant PostScript as "Post-load Script"
    participant Target as "Target Process"
    
    User->>CLI: Run with -p and -a options
    CLI->>Target: Attach/Spawn
    CLI->>PreScript: Load (-p script)
    PreScript->>Target: Run (anti-debugging defeat, etc)
    CLI->>JNITrace: Load main jnitrace script
    JNITrace->>Target: Setup JNI hooks
    CLI->>PostScript: Load (-a script)
    PostScript->>Target: Run (additional processing)
    JNITrace->>CLI: Send trace data
```

### Pre-loading Scripts

Pre-load scripts run before jnitrace's main instrumentation:

```bash
jnitrace -l libnative-lib.so -p anti_frida_bypass.js com.example.app
```

This is particularly useful for:
- Bypassing anti-debugging or anti-Frida protections
- Setting up environment before tracing starts
- Performing preliminary instrumentation

Sources: [jnitrace/jnitrace.py:498-499](), [jnitrace/jnitrace.py:590-596](), [README.md:53]()

### Post-loading Scripts

Post-load scripts run after jnitrace has been initialized:

```bash
jnitrace -l libnative-lib.so -a custom_processor.js com.example.app
```

Use cases include:
- Processing trace data with custom logic
- Adding additional hooks or instrumentation
- Extending jnitrace's functionality

Sources: [jnitrace/jnitrace.py:500-501](), [jnitrace/jnitrace.py:618-623](), [README.md:54]()

## Remote Tracing

jnitrace supports connecting to a remote Frida server:

```bash
jnitrace -l libnative-lib.so -R 192.168.1.100:27042 com.example.app
```

If no host:port is specified with the `-R` option, it defaults to connecting to `127.0.0.1:27042`.

```mermaid
flowchart LR
    A["jnitrace CLI"] --> B{"Remote Option?"}
    B -->|"Yes"| C["Connect to Remote Frida Server"]
    B -->|"No"| D["Connect to USB Device"]
    C --> E["Remote Device"]
    D --> F["USB Device"]
    E --> G["Target Process"]
    F --> G
```

This feature was added in v3.2.0 and enables tracing applications on devices that aren't directly connected to your development machine.

Sources: [jnitrace/jnitrace.py:479-480](), [jnitrace/jnitrace.py:573-577](), [README.md:36](), [CHANGELOG.md:16-17]()

## Selective Tracing Options

### JNIEnv and JavaVM Filtering

You can choose to ignore either JNIEnv or JavaVM calls:

```bash
# Ignore JNIEnv calls and only trace JavaVM calls
jnitrace -l libnative-lib.so --ignore-env com.example.app

# Ignore JavaVM calls and only trace JNIEnv calls
jnitrace -l libnative-lib.so --ignore-vm com.example.app
```

Note that ignoring both would result in no output as mentioned in [jnitrace/jnitrace.py:519-520]().

Sources: [jnitrace/jnitrace.py:494-497](), [README.md:56-57]()

## Custom Spawn Parameters

When using the spawn mode, you can provide custom parameters to the application:

```bash
jnitrace -l libnative-lib.so --aux 'uid=(int)10' com.example.app
```

This feature allows you to customize how the application is launched, which can be useful for:
- Running the app as a specific user
- Setting custom flags
- Passing initialization parameters

The `--aux` option supports three data types:
- `string`: Text values
- `bool`: Boolean values
- `int`: Integer values

Sources: [jnitrace/jnitrace.py:512-514](), [jnitrace/jnitrace.py:580-584](), [README.md:58]()

## Data Collection and Privacy

When using advanced features like JSON output, be aware that the collected data may contain sensitive information:

```mermaid
flowchart TD
    A["JNI Call"] --> B["JNITrace Engine"]
    B --> C["Data Capture"]
    C --> D{"What is captured?"}
    D --> E["Method signatures"]
    D --> F["String values"]
    D --> G["Binary data"]
    D --> H["Memory addresses"]
    D --> I["Backtraces"]
    E & F & G & H & I --> J{"Output destination?"}
    J -->|"Console"| K["Formatted output"]
    J -->|"JSON"| L["Complete data dump"]
```

The JSON output contains all captured data, including potentially sensitive information like string contents, memory addresses, and binary data. When sharing trace results, ensure you're not inadvertently exposing sensitive application data.

Sources: [jnitrace/jnitrace.py:374-415]()

## Using Multiple Advanced Features Together

Advanced features can be combined for powerful tracing capabilities:

```bash
# Complex example combining multiple features
jnitrace -l libnative-lib.so -i RegisterNatives -b fuzzy -o output.json -p bypass.js -R 192.168.1.100:27042 com.example.app
```

This would:
1. Connect to a remote Frida server at 192.168.1.100:27042
2. Load a custom script to bypass protections
3. Trace only RegisterNatives calls in libnative-lib.so
4. Use fuzzy backtracer for more call chain details
5. Output all data to output.json for later analysis

Sources: [README.md:36-58]()

---

# Page: Interpreting Output

# Interpreting Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)
- [jnitrace/src/transport/data_transport.ts](jnitrace/src/transport/data_transport.ts)

</details>



This page explains how to understand and analyze the output generated by jnitrace when monitoring JNI API calls. Understanding this output is essential for effective reverse engineering and analysis of Android applications using native code. For information about configuring output options, see [Advanced Features](#5.3).

## Output Overview

jnitrace provides rich trace information about JNI calls in two formats:

1. **Console output** - Formatted, colorized output displayed directly in the terminal
2. **JSON output** - Machine-readable format saved to a file when using the `-o` option

The console output is designed for interactive analysis, while the JSON output is intended for post-processing and automated analysis.

```mermaid
flowchart TD
    A["JNI API Call"] --> B["jnitrace Interception"]
    B --> C["Data Processing"]
    C --> D["Console Output"]
    C --> E["JSON Output"]
    
    subgraph "Output Components"
        D --> D1["Thread ID"]
        D --> D2["Timestamp"]
        D --> D3["Method Name"]
        D --> D4["Arguments"]
        D --> D5["Return Value"]
        D --> D6["Optional Backtrace"]
        
        E --> E1["Structured JSON Records"]
    end
```

Sources: [jnitrace/jnitrace.py:68-447](), [README.md:100-122]()

## Console Output Structure

The console output is organized to provide a comprehensive view of each JNI call while maintaining readability.

### Thread-based Coloring

Output is color-coded based on the thread ID, making it easier to follow JNI calls happening on the same thread. Different threads receive different colors from a predefined palette, helping to visually distinguish between concurrent operations.

### Basic Output Format

For each JNI call, the following information is displayed:

- **Thread ID** - The Android thread ID where the call originated
- **Timestamp** - Time in milliseconds since tracing began
- **API Method Name** - The JNI function name (e.g., `FindClass`, `GetMethodID`)
- **Arguments** - Each argument prefixed with `|-` and showing type and value
- **Return Value** - Prefixed with `|=` (not shown for void methods)
- **Optional Backtrace** - Stack trace showing the call origin (when enabled)

```mermaid
flowchart TD
    subgraph "Console Output Structure"
        A["Thread ID Identifier"]
        B["Timestamp (ms)"]
        C["Method Name"]
        D["Arguments (preceded by '|-')"]
        E["Return Value (preceded by '|=')"]
        F["Optional Backtrace"]
    end
    
    A --> B --> C --> D --> E --> F
    
    subgraph "Example Format"
        G["/* TID 1234 */"]
        H["7123 ms [+] JNIEnv->FindClass"]
        I["|- jnienv*: 0xabcd1234"]
        J["|- char*: 'java/lang/String'"]
        K["|= jclass: 0xdef45678    { java/lang/String }"]
        L["------ Backtrace ------"]
    end
```

Sources: [jnitrace/jnitrace.py:83-99](), [jnitrace/jnitrace.py:445-448](), [README.md:103-107]()

## Arguments and Return Values

### Argument Format

Arguments are displayed with a consistent format:

```
|- argument_type: argument_value    { optional_metadata }
```

- The `|-` prefix indicates an argument
- `argument_type` shows the JNI type (e.g., `jstring`, `jmethodID`, `jclass`)
- `argument_value` shows the actual value, typically as a pointer or numeric value
- `optional_metadata` (in curly braces) provides additional context about the value

### Return Value Format

Return values follow a similar pattern but use the `|=` prefix:

```
|= return_type: return_value    { optional_metadata }
```

Sources: [jnitrace/jnitrace.py:119-143](), [jnitrace/jnitrace.py:177-178](), [README.md:108-114]()

## Metadata and Type Information

jnitrace enriches the output with valuable metadata that helps understand what's happening beneath the raw pointer values.

### Object Type Metadata

For JNI references such as `jclass`, `jobject`, or `jmethodID`, additional metadata is shown in curly braces. This helps identify what Java types these pointers refer to:

- **Classes**: The Java class name (e.g., `java/lang/String`)
- **Methods**: The method name and signature (e.g., `onClick(Landroid/view/View;)V`)
- **Fields**: The field name and type (e.g., `id:I`)

This metadata is accumulated as jnitrace observes JNI calls like `FindClass`, `GetMethodID`, and `GetFieldID`.

### Additional Data Display

For certain JNI calls that deal with data buffers (like strings or byte arrays), jnitrace will display:

1. The raw pointer value in the argument or return section
2. Additional data below the argument showing:
   - String content for string operations
   - Hexdump for binary data operations

Example of additional data display:
```
|- jbyteArray: 0x12345678
|  : 00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  ................
```

Sources: [jnitrace/jnitrace.py:180-207](), [jnitrace/src/transport/data_transport.ts:401-423](), [README.md:112-114]()

## Specialized JNI Call Displays

jnitrace provides enhanced output for various categories of JNI calls to make analysis easier.

### String Operations

For JNI calls dealing with strings (`NewStringUTF`, `GetStringUTFChars`, etc.), jnitrace displays both the pointer value and the actual string content:

```
|- jstring: 0x12345678
|  : "The actual string content"
```

### Native Method Registration

For `RegisterNatives` calls, jnitrace displays structured information about each registered method:

```
|- JNINativeMethod*: 0x12345678
|  : 0xAAAA: nativeMethod - (I)V
|  : 0xBBBB: anotherMethod - (Ljava/lang/String;)I
```

This shows the native function address, method name, and JNI signature for each registered method.

### Array Elements

For access to array elements (`Get<Type>ArrayElements`, `Release<Type>ArrayElements`), jnitrace shows:

1. The array reference
2. The content buffer pointer
3. Hexdump of the actual data

Sources: [jnitrace/src/transport/data_transport.ts:631-640](), [jnitrace/src/transport/data_transport.ts:642-694](), [jnitrace/src/transport/data_transport.ts:728-763]()

## Backtrace Information

When enabled, backtraces provide context about where a JNI call originated. This is particularly useful for understanding which native function is making a specific JNI call.

### Reading Backtraces

Each backtrace line contains:

- **Address**: Memory address of the function
- **Symbol**: Function name (if available)
- **Module**: Library containing the function
- **Base**: Base address of the library

The backtrace displays from the most recent call to the oldest, helping you understand the call chain.

```mermaid
flowchart TD
    A["JNI Call"] --> B["First Backtrace Frame"]
    B --> C["Second Backtrace Frame"]
    C --> D["Third Backtrace Frame"]
    
    subgraph "Backtrace Components"
        E["Function Address"]
        F["Function Symbol"]
        G["Module Name"]
        H["Module Base Address"]
    end
```

### Backtrace Modes

jnitrace supports different backtrace modes that affect the quality and performance of the displayed stack:

- **accurate**: The default mode, providing the most reliable stack information
- **fuzzy**: Faster but may include inaccurate frames
- **none**: Disables backtrace collection

Sources: [jnitrace/jnitrace.py:244-330](), [README.md:115-121]()

## JSON Output Format

When using the `-o` option, jnitrace saves detailed trace data in JSON format for post-processing. The JSON output contains the same information as the console output but in a structured format.

### JSON Structure

Each JNI call is represented as a JSON object with the following structure:

```mermaid
flowchart TD
    A["JSON Record"] --> B["struct: JNIEnv or JavaVM"]
    A --> C["method: Information about the JNI method"]
    A --> D["thread_id: Thread identifier"]
    A --> E["timestamp: Time in ms since tracing started"]
    A --> F["args: Array of argument objects"]
    A --> G["ret: Return value object"]
    A --> H["backtrace: Stack trace (if enabled)"]
    A --> I["java_params: Java parameter types (if available)"]
    
    F --> F1["value: Raw value"]
    F --> F2["data: Additional data (if available)"]
    F --> F3["metadata: Type information (if available)"]
    
    G --> G1["value: Raw value"]
    G --> G2["data: Additional data (if available)"]
    G --> G3["metadata: Type information (if available)"]
```

### Generating and Using JSON Output

To generate JSON output:

```
jnitrace -o output.json -l libnative-lib.so com.example.app
```

This JSON data can then be processed using custom scripts or imported into analysis tools for:

- Statistical analysis of JNI usage
- Correlation with other events
- Automated report generation
- Integration with other reverse engineering tools

Sources: [jnitrace/jnitrace.py:377-416](), [jnitrace/jnitrace.py:630-632](), [jnitrace/src/transport/data_transport.ts:97-136]()

## Common Analysis Patterns

When analyzing jnitrace output, look for these common patterns:

### Method and Field References

Track `GetMethodID` and `GetFieldID` calls to understand what Java methods and fields the native code is accessing. These calls are always performed before the actual method invocation or field access.

### Data Marshalling

Watch for conversion between Java types and native types:
- String conversion: `GetStringUTFChars`, `NewStringUTF`
- Array access: `Get<Type>ArrayElements`, `Release<Type>ArrayElements`
- Buffer operations: `GetDirectBufferAddress`

### Native Method Registration

`RegisterNatives` calls reveal which Java methods are implemented in native code and where those implementations are located in memory.

### JNI Error Handling

Check for `ExceptionCheck` and `ExceptionClear` to understand how the native code handles Java exceptions.

```mermaid
flowchart LR
    subgraph "Common JNI Operation Sequences"
        A["FindClass"] --> B["GetMethodID"]
        B --> C["Call<Type>Method"]
        
        D["GetArrayElements"] --> E["Access native buffer"]
        E --> F["ReleaseArrayElements"]
        
        G["NewStringUTF"] --> H["Pass to Java"]
        
        I["ThrowNew"] --> J["ExceptionCheck"]
    end
```

Sources: [jnitrace/src/transport/data_transport.ts:352-375](), [README.md:123-128]()

## Interpreting Multi-Threaded Behavior

The thread ID and color coding help track operations across multiple threads:

1. **Thread Initialization**: Look for `AttachCurrentThread` calls on the JavaVM interface when native code creates new threads that need JNI access
2. **Thread Separation**: Use the color coding to separate JNI operations happening on different threads
3. **Thread Termination**: Watch for `DetachCurrentThread` calls when native threads complete

Sources: [jnitrace/jnitrace.py:36-67](), [README.md:103]()

## Troubleshooting Output Issues

If you're having trouble with the jnitrace output:

1. **Overwhelming output volume**: Use filters with `-i` or `-e` to focus on specific JNI methods
2. **Missing context**: Enable backtrace with `-b accurate` to see call origins
3. **Performance issues**: Disable backtrace with `-b none` or reduce the scope of tracing
4. **Missing data**: Ensure you're tracing the correct libraries with `-l`

Sources: [README.md:35-44]()

## Related Tools and Next Steps

Once you've analyzed the jnitrace output, you might want to:

1. Use a decompiler to examine the Java side of the JNI interaction
2. Use a disassembler to analyze the native functions identified in the backtrace
3. Create custom Frida scripts to interoperate with specific JNI functionality
4. Export the JSON data for integration with other analysis tools

For advanced usage of jnitrace with custom scripts and hooks, see [Advanced Features](#5.3).

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-and-deploy.yml](.github/workflows/lint-and-deploy.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides essential information for developers who want to build, modify, or contribute to the jnitrace project. It covers the development environment setup, build process, project structure, and continuous integration pipeline. For specific usage instructions, see the [Usage Guide](#5) page.

## Development Environment

To work on jnitrace, you'll need to set up both JavaScript/TypeScript and Python development environments, as the project consists of components written in both languages.

### Prerequisites

- Node.js (v14+) and npm
- Python 3.7+ with pip
- Frida tools
- Git

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/chame1eon/jnitrace.git
   cd jnitrace
   ```

2. Install JavaScript dependencies:
   ```bash
   npm install
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install the package in development mode:
   ```bash
   pip install -e .
   ```

Sources: [package.json:7-24](), [.github/workflows/lint-and-deploy.yml:7-19]()

## Project Architecture

JNITrace is a dual-language system with components in both TypeScript/JavaScript and Python. Understanding how these components interact is crucial for development.

```mermaid
graph TD
    subgraph "Development Components"
        TSSource["TypeScript Source<br>/jnitrace/src/*.ts"]
        JSOutput["Compiled JavaScript<br>/jnitrace/build/jnitrace.js"]
        PyComponents["Python Components<br>/jnitrace/jnitrace.py"]
        PyPackage["Python Package"]
    end
    
    subgraph "Build Process"
        FridaCompile["frida-compile"]
        NPMScripts["npm scripts"]
        PySetup["setup.py"]
    end
    
    TSSource -->|"compiled by"| FridaCompile
    FridaCompile -->|"produces"| JSOutput
    NPMScripts -->|"runs"| FridaCompile
    JSOutput -->|"bundled into"| PyPackage
    PyComponents -->|"included in"| PyPackage
    PySetup -->|"builds"| PyPackage
```

Sources: [package.json:7-11]()

## Build System

JNITrace uses npm scripts to manage its build process, with frida-compile handling the TypeScript to JavaScript compilation.

### Build Commands

- **Build**: Compiles TypeScript source files to JavaScript
  ```bash
  npm run build
  ```

- **Watch**: Continuously watches for changes and recompiles
  ```bash
  npm run watch
  ```

- **Lint**: Checks code quality with ESLint
  ```bash
  npm run lint
  ```

The build process typically follows this workflow:

```mermaid
sequenceDiagram
    participant Developer
    participant TSFiles as "TypeScript Files"
    participant FridaCompile as "frida-compile"
    participant JSOutput as "JavaScript Output"
    participant PyPackage as "Python Package"
    
    Developer->>TSFiles: Modify source code
    Developer->>FridaCompile: Run "npm run build"
    FridaCompile->>TSFiles: Process source files
    FridaCompile->>JSOutput: Compile to jnitrace.js
    Developer->>PyPackage: Run "pip install -e ."
    PyPackage->>JSOutput: Bundle JavaScript
    PyPackage->>Developer: Install for testing
```

Sources: [package.json:7-11]()

## Project Structure

Understanding the codebase organization is essential for contributing effectively.

```mermaid
graph TD
    subgraph "Repository Structure"
        RootDir["jnitrace/"]
        SrcDir["jnitrace/src/"]
        BuildDir["jnitrace/build/"]
        PyDir["jnitrace/"]
        GithubDir[".github/"]
    end
    
    RootDir -->|"TypeScript source"| SrcDir
    RootDir -->|"Compiled JavaScript"| BuildDir
    RootDir -->|"Python components"| PyDir
    RootDir -->|"CI/CD config"| GithubDir
    
    subgraph "Key Files"
        MainTS["main.ts"]
        JNITraceJS["jnitrace.js"]
        JNITracePY["jnitrace.py"]
        PackageJSON["package.json"]
        SetupPY["setup.py"]
        WorkflowYML["lint-and-deploy.yml"]
    end
    
    SrcDir --> MainTS
    BuildDir --> JNITraceJS
    PyDir --> JNITracePY
    RootDir --> PackageJSON
    RootDir --> SetupPY
    GithubDir --> WorkflowYML
```

### Key Components

- **TypeScript Source** (`jnitrace/src/main.ts`): Core JNI interception logic
- **Compiled JavaScript** (`jnitrace/build/jnitrace.js`): The bundled JavaScript injected by Frida
- **Python CLI** (`jnitrace/jnitrace.py`): Command-line interface and integration with Frida
- **Build Configuration** (`package.json`): NPM scripts and dependencies
- **Package Configuration** (`setup.py`): Python package configuration

Sources: [package.json:6]()

## Development Workflow

The typical development workflow involves:

1. **Setup**: Install dependencies and development environment
2. **Code**: Modify TypeScript or Python source files
3. **Build**: Compile TypeScript to JavaScript with `npm run build`
4. **Test**: Test changes with the development installation
5. **Lint**: Ensure code quality with `npm run lint`
6. **Commit**: Commit changes with descriptive messages
7. **Push**: Push changes to GitHub
8. **CI**: Wait for CI pipeline to run linting and tests
9. **Review**: Address any issues identified by CI or reviewers

```mermaid
graph TD
    Setup["Setup Environment"] --> Code["Write Code"]
    Code --> Build["Build (npm run build)"]
    Build --> Test["Test Changes"]
    Test -->|"Issues found"| Code
    Test -->|"No issues"| Lint["Lint (npm run lint)"]
    Lint -->|"Issues found"| Code
    Lint -->|"No issues"| Commit["Commit Changes"]
    Commit --> Push["Push to GitHub"]
    Push --> CI["CI Pipeline Runs"]
    CI -->|"Fails"| Code
    CI -->|"Passes"| PR["Pull Request/Merge"]
    PR -->|"If tag release"| PyPI["Deploy to PyPI"]
```

Sources: [package.json:7-11](), [.github/workflows/lint-and-deploy.yml:1-26]()

## Continuous Integration and Deployment

JNITrace uses GitHub Actions for its CI/CD pipeline, which automates linting, testing, and deployment to PyPI.

### CI/CD Pipeline

The CI/CD pipeline is defined in `.github/workflows/lint-and-deploy.yml` and performs the following steps:

1. **Setup**: Configures Node.js and Python environments
2. **Install**: Installs dependencies for both Python and JavaScript
3. **Lint**: Checks code quality with pylint and ESLint
4. **Build**: Builds the Python package
5. **Deploy**: If the commit is tagged, deploys to PyPI

```mermaid
graph TD
    subgraph "GitHub Actions CI/CD"
        Push["Git Push"]
        Setup["Setup Node.js & Python"]
        Install["Install Dependencies"]
        PythonLint["Python Linting"]
        JSLint["JavaScript Linting"]
        Build["Build Package"]
        CheckTag["Check for Tag"]
        Deploy["Deploy to PyPI"]
    end
    
    Push --> Setup
    Setup --> Install
    Install --> PythonLint
    Install --> JSLint
    PythonLint --> Build
    JSLint --> Build
    Build --> CheckTag
    CheckTag -->|"Is tagged release"| Deploy
    CheckTag -->|"Not tagged"| End["End Pipeline"]
```

### Deployment

Releases are automatically deployed to PyPI when a new tag is pushed to the repository. This process is handled by the GitHub Actions workflow.

For a detailed explanation of the CI/CD pipeline, see the [CI/CD Pipeline](#6.3) page.

Sources: [.github/workflows/lint-and-deploy.yml:1-26]()

## Dependencies

JNITrace has dependencies in both the JavaScript and Python ecosystems:

### JavaScript Dependencies

- **jnitrace-engine**: Core engine for JNI tracing (v1.1.1)

### JavaScript Development Dependencies

- **@types/frida-gum**: TypeScript type definitions for Frida
- **@types/node**: TypeScript type definitions for Node.js
- **@typescript-eslint**: ESLint plugins for TypeScript
- **eslint**: JavaScript linter
- **frida-compile**: Tool to compile TypeScript for Frida

### Python Dependencies

The Python dependencies are listed in the `requirements.txt` file and include Frida Python bindings.

Sources: [package.json:13-24]()

## Contributing Guidelines

When contributing to JNITrace, please follow these guidelines:

1. **Code Style**: Follow the existing code style enforced by ESLint and pylint
2. **Testing**: Test your changes thoroughly
3. **Documentation**: Update documentation to reflect your changes
4. **Commits**: Write clear, concise commit messages
5. **Pull Requests**: Create pull requests with a clear description of changes

For more detailed instructions on building JNITrace from source, see the [Building from Source](#6.1) page. For an explanation of the repository structure, see the [Project Structure](#6.2) page.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for building JNITrace from source code. It covers both the JavaScript/TypeScript component and the Python CLI component, explaining the build process and requirements for each. For information about installing the pre-built package, see [Installation](#5.1).

## Overview of the Build Process

JNITrace consists of two main components that need to be built:

1. A **TypeScript/JavaScript component** that performs the actual JNI function interception using Frida
2. A **Python CLI component** that provides the command-line interface and manages the communication with Frida

The build process compiles the TypeScript code into JavaScript and then packages everything into a Python module that can be installed via pip.

```mermaid
flowchart TD
    subgraph "Build Process"
        direction TB
        TS["TypeScript Source Files"]
        JS["Compiled JavaScript"]
        PY["Python Package"]
        NPM["npm build"]
        SETUPPY["setup.py"]
        
        TS -->|"frida-compile"| NPM
        NPM -->|"builds"| JS
        JS -->|"included in"| PY
        SETUPPY -->|"creates"| PY
    end
```

Sources: [package.json:7-11](), [setup.py:40-43]()

## Prerequisites

Before building JNITrace from source, ensure you have the following prerequisites installed:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| Python      | 3.4 or higher  | Required for the CLI component |
| Node.js     | 12 or higher   | Required for building TypeScript |
| npm         | 6 or higher    | Package manager for Node.js dependencies |
| Git         | Any recent version | To clone the repository |

Sources: [setup.py:26-30](), [package.json:16-24]()

## Cloning the Repository

Start by cloning the JNITrace repository:

```
git clone https://github.com/chame1eon/jnitrace.git
cd jnitrace
```

## Building the JavaScript Component

The JavaScript component is written in TypeScript and needs to be compiled before it can be used. 

```mermaid
flowchart LR
    subgraph "JavaScript Build"
        direction LR
        SRC["jnitrace/src/main.ts"]
        DEPS["Dependencies"]
        COMPILE["frida-compile"]
        OUTPUT["jnitrace/build/jnitrace.js"]
        
        SRC -->|"source file"| COMPILE
        DEPS -->|"imported by"| SRC
        COMPILE -->|"produces"| OUTPUT
    end
```

Sources: [package.json:7-11]()

### JavaScript Build Steps

1. Install Node.js dependencies:
   ```
   npm install
   ```

2. Build the JavaScript component:
   ```
   npm run build
   ```

   This command runs `frida-compile` to compile the TypeScript source in `jnitrace/src/main.ts` to JavaScript at `jnitrace/build/jnitrace.js`.

For development, you can use the watch mode which automatically recompiles when source files change:
```
npm run watch
```

Sources: [package.json:7-11]()

## Building the Python Package

Once the JavaScript component is built, you can build and install the Python package:

```mermaid
flowchart TD
    subgraph "Python Package Build"
        direction TB
        JS["jnitrace.js"]
        SETUP["setup.py"]
        PACKAGE["Python Package"]
        WHEEL["Wheel/Distribution File"]
        INSTALL["Installed Package"]
        
        JS -->|"included in"| PACKAGE
        SETUP -->|"build"| PACKAGE
        PACKAGE -->|"pip wheel"| WHEEL
        WHEEL -->|"pip install"| INSTALL
    end
```

Sources: [setup.py:1-52]()

### Python Build Steps

1. Install the required Python build tools:
   ```
   pip install setuptools wheel
   ```

2. Build the Python package:
   ```
   python setup.py build
   ```

3. Create a wheel distribution:
   ```
   python setup.py bdist_wheel
   ```

4. Install the package locally:
   ```
   pip install .
   ```
   
   Alternatively, install in development mode to reflect code changes immediately:
   ```
   pip install -e .
   ```

Sources: [setup.py:9-52]()

## Development Workflow

When developing JNITrace, you'll typically work with both the TypeScript and Python components.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        direction TB
        TS_EDIT["Edit TypeScript Files"]
        PY_EDIT["Edit Python Files"]
        BUILD_JS["npm run build/watch"]
        TEST_CLI["Test CLI"]
        
        TS_EDIT -->|"after changes"| BUILD_JS
        BUILD_JS -->|"updates"| TEST_CLI
        PY_EDIT -->|"directly affects"| TEST_CLI
    end
```

Sources: [package.json:7-11](), [setup.py:44-48]()

### Recommended Development Workflow

1. Start the TypeScript watch process:
   ```
   npm run watch
   ```

2. Install JNITrace in development mode:
   ```
   pip install -e .
   ```

3. Make changes to the TypeScript or Python code

4. Test your changes:
   ```
   jnitrace -h
   ```

5. Lint your TypeScript code:
   ```
   npm run lint
   ```

Sources: [package.json:7-11]()

## Installation Verification

After building and installing JNITrace, verify that it works correctly:

```
jnitrace --version
```

This should display the current version of JNITrace.

## Package Structure

Below is an overview of the key files in the JNITrace project structure:

| File/Directory | Purpose |
|----------------|---------|
| `jnitrace/src/main.ts` | Main TypeScript source file |
| `jnitrace/build/jnitrace.js` | Compiled JavaScript output |
| `jnitrace/jnitrace.py` | Python CLI entry point |
| `setup.py` | Python package configuration |
| `package.json` | Node.js package configuration |

Sources: [package.json:6](), [setup.py:44-48]()

## Troubleshooting Build Issues

### JavaScript Build Issues

If you encounter issues with the JavaScript build:

1. Ensure you have the correct version of Node.js and npm installed
2. Clear the npm cache and node_modules:
   ```
   rm -rf node_modules
   npm cache clean --force
   npm install
   ```
3. Check for TypeScript errors in the console output

### Python Build Issues

If you encounter issues with the Python build:

1. Ensure you have the required Python version (3.4+)
2. Verify that the JavaScript component was built successfully
3. Check if the `jnitrace/build/jnitrace.js` file exists
4. Ensure all dependencies are installed:
   ```
   pip install frida colorama hexdump
   ```

Sources: [setup.py:35-39]()

## Publishing the Package

For maintainers who want to publish a new version:

1. Update the version number in both `setup.py` and `package.json`
2. Build the JavaScript component: `npm run build`
3. Build the Python distribution: `python setup.py sdist bdist_wheel`
4. Upload to PyPI: `twine upload dist/*`

Sources: [setup.py:11](), [package.json:3]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [package-lock.json](package-lock.json)
- [setup.py](setup.py)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the organization and structure of the jnitrace codebase. It provides a technical overview of how the different components are arranged within the repository, the relationship between Python and JavaScript/TypeScript elements, and the build process that transforms source files into the final tool.

For information about the actual architecture and data flow, see [Architecture](#2). For details on building the project from source, see [Building from Source](#6.1).

## Repository Overview

The jnitrace repository is structured as a dual-language project with both Python and TypeScript/JavaScript components. This hybrid structure supports the tool's operation: Python code handles the command-line interface and result formatting, while TypeScript code (compiled to JavaScript) performs the actual JNI tracing inside target applications.

```mermaid
graph TD
    subgraph "Project Root"
        Python["Python Package<br/>(jnitrace)"]
        TypeScript["TypeScript Source<br/>(src/)"]
        Build["Build Configuration<br/>(package.json, setup.py)"]
        Tests["Tests"]
        Docs["Documentation"]
    end
    
    TypeScript -->|"compiled to"| JSBundle["JavaScript Bundle<br/>(jnitrace.js)"]
    JSBundle -->|"packaged with"| Python
    Python -->|"imports"| JSBundle
    Build -->|"configures"| PythonBuild["Python Build"]
    Build -->|"configures"| TypeScriptBuild["TypeScript Build"]
    PythonBuild -->|"produces"| PyPI["PyPI Package"]
    TypeScriptBuild -->|"produces"| JSBundle
```

Sources: [setup.py:1-52](), [package-lock.json:1-9](), [tsconfig.json:1-13]()

## Directory Structure

The repository is organized with Python code at the root level and TypeScript code in dedicated source directories:

```mermaid
graph LR
    Root["Repository Root"] --> Python["jnitrace/ (Python package)"]
    Root --> TypeScript["src/ (TypeScript source)"]
    Root --> BuildFiles["Build Files<br>package.json, setup.py, tsconfig.json"]
    Root --> Docs["docs/ (Documentation)"]
    Root --> Tests["tests/ (Test code)"]
    
    TypeScript -->|"compiled to"| JSBundle["jnitrace.js (Bundled script)"]
    JSBundle -->|"included in"| Python
```

Sources: [setup.py:33-34](), [.gitignore:1-107]()

## Python Package Structure

The Python component of jnitrace is organized as a standard Python package. It contains the command-line interface, configuration parsing, and output formatting logic.

```mermaid
graph TD
    PyPackage["jnitrace/ (Python package)"] --> PyMain["jnitrace.py<br/>(Main entry point)"]
    PyPackage --> PyTraceFormatter["trace_formatter.py<br/>(Output formatting)"]
    PyPackage --> PyColorManager["color_manager.py<br/>(Terminal color handling)"]
    PyPackage --> JNITraceJS["jnitrace.js<br/>(Bundled JavaScript)"]
    
    PyMain -->|"entry point"| CLI["CLI interface<br/>(jnitrace command)"]
    PyMain -->|"uses"| FridaPy["Frida Python API"]
    PyMain -->|"loads"| JNITraceJS
    PyMain -->|"uses"| PyTraceFormatter
    PyTraceFormatter -->|"uses"| PyColorManager
```

The main Python entry point is defined in `setup.py` as `jnitrace.jnitrace:main`, which makes the tool available as a command-line utility after installation.

Sources: [setup.py:44-47](), [setup.py:33-42]()

## TypeScript/JavaScript Structure

The JavaScript component is written in TypeScript and compiled to a single JavaScript file that gets injected into the target Android application. This component performs the actual JNI tracing by intercepting calls to JNI functions.

```mermaid
graph TD
    TypeScript["src/ (TypeScript source)"] --> Main["main.ts<br/>(Entry point)"]
    TypeScript --> JNIInterceptor["jni_interceptor.ts<br/>(JNI function hooking)"]
    TypeScript --> DataTransport["data_transport.ts<br/>(Data communication)"]
    TypeScript --> Utils["utils/<br/>(Helper utilities)"]
    
    JNIInterceptor -->|"creates"| ShadowJNIEnv["Shadow JNIEnv"]
    JNIInterceptor -->|"uses"| FridaJS["Frida JavaScript API"]
    DataTransport -->|"sends data to"| PyMain
    Main -->|"initializes"| JNIInterceptor
    Main -->|"initializes"| DataTransport
```

The TypeScript code is compiled using the TypeScript compiler with configuration specified in `tsconfig.json`. The compiled JavaScript is then bundled into a single file using tools like Browserify, as indicated in the package-lock.json.

Sources: [tsconfig.json:1-13]()

## Build System

The project uses a dual build system corresponding to its dual-language nature:

1. **JavaScript/TypeScript Build**: Uses npm/Node.js tools for transpiling TypeScript to JavaScript
2. **Python Build**: Uses setuptools to package the Python code along with the compiled JavaScript into a PyPI package

```mermaid
flowchart TD
    subgraph "TypeScript Build"
        TS["TypeScript Source<br/>(src/*.ts)"] -->|"tsc"| JS["JavaScript<br/>(*.js)"]
        JS -->|"browserify/frida-compile"| Bundle["jnitrace.js<br/>(Single bundle)"]
    end
    
    subgraph "Python Build"
        PyCode["Python Code<br/>(jnitrace/*.py)"] -->|"setuptools"| PyPackage["Python Package<br/>(jnitrace-*.tar.gz)"]
        Bundle -->|"included as<br/>package_data"| PyPackage
    end
    
    PyPackage -->|"published to"| PyPI["PyPI Repository"]
    PyPI -->|"pip install"| EndUser["End User Installation"]
```

The build process is configured through:

1. `package.json` - Defines Node.js dependencies and build scripts for the TypeScript portion
2. `tsconfig.json` - Configures TypeScript compilation options
3. `setup.py` - Defines Python package metadata, dependencies, and includes the JavaScript bundle

Sources: [setup.py:9-52](), [tsconfig.json:1-13](), [package-lock.json:2-4]()

## Deployment Structure

When installed via pip, jnitrace is structured as follows:

```mermaid
graph TD
    PythonSite["Python Site-packages<br/>(jnitrace/)"] --> PyModule["jnitrace Module"]
    PythonSite --> JSBundle["jnitrace.js<br/>(Bundled script)"]
    PythonSite --> EntryPoints["Entry Points"]
    
    EntryPoints -->|"creates"| Command["jnitrace Command"]
    Command -->|"runs"| PyModule
    PyModule -->|"loads"| JSBundle
    PyModule -->|"sends to"| Frida["Frida API"]
    Frida -->|"injects"| JSBundle
```

The entry point defined in `setup.py` makes the `jnitrace` command available in the user's PATH after installation.

Sources: [setup.py:44-47](), [setup.py:40-42]()

## Dependencies and Requirements

The project has dependencies in both languages:

**Python Dependencies:**
- frida (version 14.0.5 or higher)
- colorama
- hexdump

**JavaScript/TypeScript Dependencies:**
- Frida JavaScript API
- Various TypeScript build tools and type definitions

The Python dependencies are declared in `setup.py` and automatically installed when users install jnitrace via pip. The JavaScript/TypeScript dependencies are managed through npm and are only needed during development.

Sources: [setup.py:35-39](), [package-lock.json:100-105]()

## Version Management

The project version is maintained in multiple places that need to stay synchronized:

1. Python package version in `setup.py`
2. JavaScript package version in `package.json`

When updating the version, all these locations need to be updated to maintain consistency.

Sources: [setup.py:11]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-and-deploy.yml](.github/workflows/lint-and-deploy.yml)
- [package.json](package.json)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the jnitrace project. It covers how code changes are automatically validated, built, and deployed to PyPI. For information about building the project locally, see [Building from Source](#6.1).

## Pipeline Overview

The jnitrace project uses GitHub Actions to automate testing, building, and deploying the application. The pipeline ensures code quality through automated linting and manages the release process for the PyPI package.

```mermaid
flowchart TD
    Push["Git Push"] --> Workflow["GitHub Actions Workflow"]
    Workflow --> Setup["Setup Environment"]
    Setup --> PythonLint["Python Linting"]
    Setup --> TypeScriptLint["TypeScript Linting"]
    Setup --> BuildPackage["Build Python Package"]
    PythonLint --> Evaluation["Evaluation"]
    TypeScriptLint --> Evaluation
    BuildPackage --> Evaluation
    Evaluation --> IsPushTag{"Is Push to Tag?"}
    IsPushTag -->|"Yes"| DeployPyPI["Deploy to PyPI"]
    IsPushTag -->|"No"| End["End Workflow"]
    DeployPyPI --> End
```

Sources: [.github/workflows/lint-and-deploy.yml:1-26]()

## Workflow Configuration

The CI/CD pipeline is defined in the GitHub Actions workflow file. It runs on Ubuntu 22.04 and is triggered on every push to the repository.

### Environment Setup

The workflow sets up the required environments for both JavaScript and Python components:

```mermaid
flowchart LR
    Runner["Ubuntu Runner"] --> Node["Node.js 16"]
    Runner --> Python["Python 3.7.16"]
    Python --> PythonDeps["Install Python Dependencies"]
    Node --> NodeDeps["Install Node Dependencies"]
```

Sources: [.github/workflows/lint-and-deploy.yml:5-19]()

## Linting Process

The pipeline performs linting for both Python and TypeScript components to maintain code quality:

| Component | Linting Tool | Target |
|-----------|--------------|--------|
| Python    | pylint       | jnitrace.py |
| TypeScript | ESLint      | TypeScript sources |

The linting configuration for TypeScript is defined in package.json and executed using npm:

```mermaid
flowchart TD
    NpmLint["npm run lint"] --> ESLint["ESLint"]
    ESLint --> TSFiles["TypeScript Files"]
    TSFiles --> ValidationRules["ESLint Rules"]
```

Sources: [.github/workflows/lint-and-deploy.yml:17-19](), [package.json:11-23]()

## Build Process

After linting, the pipeline builds the Python package for distribution:

```mermaid
flowchart TD
    PrepareInit["Create __init__.py"] --> BuildSDist["python setup.py sdist"]
    BuildSDist --> PythonPackage["Python Package"]
    PythonPackage --> IncludeJS["Include Compiled JavaScript"]
```

The build process packages the Python command-line interface with the compiled JavaScript code that performs the actual JNI tracing.

Sources: [.github/workflows/lint-and-deploy.yml:21-22](), [setup.py:9-52]()

## Deployment Process

The pipeline automatically deploys to PyPI only when specific conditions are met:

```mermaid
flowchart TD
    Condition{"Push to Tag?"} -->|"Yes"| PyPIPublish["PyPI Publish Action"]
    Condition -->|"No"| Skip["Skip Deployment"]
    PyPIPublish --> Authentication["Authenticate with PyPI Token"]
    Authentication --> Upload["Upload Package"]
```

The deployment uses the official PyPA GitHub Action with credentials stored as GitHub Secrets.

Sources: [.github/workflows/lint-and-deploy.yml:23-26]()

## Integration with Project Components

The CI/CD pipeline interacts with both the Python and JavaScript components of jnitrace:

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Lint["Linting"] 
        Build["Build"]
        Deploy["Deploy"]
    end
    
    subgraph "Python Components"
        PyLint["pylint"]
        SetupPy["setup.py"]
        PyPI["PyPI Package"]
    end
    
    subgraph "JavaScript Components"
        TSLint["ESLint"]
        TSBuild["frida-compile"]
        JSOutput["jnitrace.js"]
    end
    
    Lint --> PyLint
    Lint --> TSLint
    Build --> SetupPy
    Build --> TSBuild
    TSBuild --> JSOutput
    SetupPy --> PyPI
    Deploy --> PyPI
```

Sources: [.github/workflows/lint-and-deploy.yml:1-26](), [package.json:7-12](), [setup.py:9-52]()

## Version Management

The project version is maintained in two places that must be kept synchronized:

1. In Python's `setup.py` for the PyPI package
2. In Node.js `package.json` for the JavaScript component

```mermaid
flowchart TD
    Version["Version Definitions"] --> SetupPy["setup.py version"]
    Version --> PackageJson["package.json version"]
    SetupPy --> PyPIRelease["PyPI Release"]
    PackageJson --> NPMBuild["Build Process"]
```

Sources: [setup.py:11](), [package.json:3]()

## Release Process

The complete release process for a new version of jnitrace follows these steps:

1. Code changes are committed and pushed
2. The pipeline runs linting to ensure code quality
3. When ready for release, a new tag is created and pushed
4. The pipeline builds the package and deploys to PyPI
5. Users can then install the new version via pip

```mermaid
flowchart LR
    Dev["Development"] --> Push["Push Changes"]
    Push --> CI["CI Checks"]
    CI --> CreateTag["Create Tag"]
    CreateTag --> TagPush["Push Tag"]
    TagPush --> Build["Build Package"]
    Build --> PyPI["Deploy to PyPI"]
    PyPI --> PipInstall["User pip install"]
```

Sources: [.github/workflows/lint-and-deploy.yml:23-26](), [setup.py:9-52]()

## Local vs CI Builds

The build process varies slightly between local development and CI:

| Environment | Build Command | Purpose |
|-------------|--------------|---------|
| Local Development | `npm run build` | Compile TypeScript to JavaScript |
| Local Development | `python setup.py sdist` | Create Python distribution |
| CI | Same commands + automated deployment | Validate, build, and deploy |

Sources: [package.json:7-11](), [.github/workflows/lint-and-deploy.yml:21-22]()

---

# Page: Changelog and Roadmap

# Changelog and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose

This document provides a comprehensive overview of jnitrace's version history and potential future development directions. It covers all major and minor releases, highlighting key features, improvements, and bug fixes introduced in each version. The roadmap section discusses potential future enhancements based on current development patterns.

For information about installation and usage, see [Usage Guide](#5), and for development details, see [Development](#6).

## Release History Overview

The jnitrace project has evolved significantly since its early versions, with three major version releases (1.x, 2.x, and 3.x) and numerous minor releases that have added functionality, fixed bugs, and improved performance.

```mermaid
timeline
    title "jnitrace Version Timeline"
    section 1.x Series
        1.2.0 : "Added arm64 support"
        1.3.0 : "Added JavaVM interception"
    section 2.x Series
        2.0.0 : "Major refactoring to TypeScript"
              : "Added method filtering"
              : "Added custom script support"
        2.1.0 : "Added library export filtering"
        2.2.0 : "Improved backtrace with debug symbols"
    section 3.x Series
        3.0.0 : "Extracted engine to separate project"
        3.1.0 : "Added Frida 14 & QuickJS support"
        3.2.0 : "Added remote Frida server support"
        3.3.0 : "Added UTF-8 jstring display"
        3.3.1 : "Verified Frida 16 compatibility"
```

Sources: [CHANGELOG.md:1-118]()

## Detailed Changelog

### 3.x Series - Engine Extraction and Modern Frida Support

#### 3.3.1 (Current)
- Security vulnerability fixes in dependencies
- Verified compatibility with Frida 16

#### 3.3.0
- Added support for displaying UTF-8 values of jstring objects during tracing
- Improved visibility of string content in JNI calls

#### 3.2.0/3.2.1/3.2.2
- Added support for connecting to remote Frida servers
- Fixed output timing issues
- Fixed REPL flag processing

#### 3.1.0
- Added support for Frida 14 and QuickJS
- Updated TypeScript code to fix linting errors

#### 3.0.0-3.0.8
- Major architectural change: extracted the tracing engine to a separate project (jnitrace-engine)
- Addressed multiple issues with JNI reference handling
- Fixed JavaVM call labeling
- Updated dependency versions for security

Sources: [CHANGELOG.md:3-51]()

### 2.x Series - TypeScript Refactoring and Advanced Features

#### 2.2.0-2.2.3
- Improved backtrace output with debug symbols
- Fixed issues with array element handling
- Enhanced backtrace formatting and alignment

#### 2.1.0
- Added library export filtering capabilities
- Improved object data association with output

#### 2.0.0
- Complete codebase refactoring to TypeScript
- Added JavaVM struct tracing by default
- Implemented method filtering (include/exclude)
- Added support for custom Frida scripts (pre/post loading)
- Added JSON export functionality
- Improved handling of floating-point values on x86
- Added support for displaying jvalue* and va_list values
- Fixed arm 32-bit device crashes

Sources: [CHANGELOG.md:52-87]()

### 1.x Series - Initial Releases

#### 1.3.0-1.3.5
- Added support for jvalue array argument extraction
- Added version command argument
- Implemented JavaVM interception with shadow JavaVM
- Improved backtrace output for variadic functions
- Enhanced boolean value display
- Various bug fixes

#### 1.2.0-1.2.1
- Added arm64 architecture support
- Modified dlopen interception for Android 7+ compatibility
- Fixed variadic argument method interception

Sources: [CHANGELOG.md:88-118]()

## Release Patterns Analysis

```mermaid
graph TD
    subgraph "Release Focus Areas"
        A["Architecture & Platform Support"]
        B["Feature Enhancement"]
        C["Bug Fixes & Stability"]
        D["Security Updates"]
    end

    subgraph "Development Progression"
        E["1.x: Foundation & Platform Support"]
        F["2.x: Feature Expansion & UI Improvements"]
        G["3.x: Modularization & Modern Frida Support"]
    end

    A --> E
    B --> F
    B --> G
    C --> E
    C --> F
    C --> G
    D --> G
```

Sources: [CHANGELOG.md:1-118]()

### Key Observations

1. **Platform Support Evolution**: Early releases focused on expanding architecture support (arm64, x86) and ensuring compatibility with different Android versions.

2. **Feature Expansion**: The 2.x series introduced significant new features like method filtering, export filtering, and improved data visualization.

3. **Architectural Changes**: The 3.x series represents a significant architectural change with the extraction of the core engine into a separate project to improve maintainability and enable API usage.

4. **Security and Dependency Management**: Recent releases show increased attention to dependency updates and security vulnerability fixes.

5. **Regular Bug Fixes**: Throughout all versions, bug fixes have been consistently released to address user-reported issues and edge cases.

Sources: [CHANGELOG.md:1-118](), [README.md:67-86]()

## Current Status

The current version (3.3.1) offers:

- Full support for modern Frida versions (up to 16)
- Comprehensive JNI API tracing with customizable filtering
- Remote Frida server support
- UTF-8 string display
- JSON export for post-processing
- Pre/post custom script loading
- Separated engine allowing programmatic API usage
- Support for all major Android architectures

Sources: [CHANGELOG.md:3-6](), [README.md:1-86]()

## Roadmap and Future Directions

While there is no officially published roadmap, based on the development patterns and recent changes, the following areas are likely directions for future development:

```mermaid
graph LR
    subgraph "Potential Future Developments"
        A["Enhanced Performance"]
        B["Expanded Data Analysis"]
        C["UI Improvements"]
        D["Integration Capabilities"]
        E["Engine API Enhancements"]
    end

    A --> A1["Optimized tracing for high-volume JNI calls"]
    A --> A2["Reduced overhead in complex applications"]
    
    B --> B1["Advanced pattern recognition in JNI usage"]
    B --> B2["Statistical analysis of JNI call patterns"]
    
    C --> C1["Interactive trace visualization"]
    C --> C2["Improved filtering UI"]
    
    D --> D1["Integration with other analysis tools"]
    D --> D2["Plugin system for custom analyzers"]
    
    E --> E1["Extended jnitrace-engine capabilities"]
    E --> E2["More flexible API for custom instrumentation"]
```

### Likely Areas of Future Development

1. **Performance Optimization**
   - Further optimizations for high-volume JNI applications
   - Reduced overhead in memory-constrained environments

2. **Enhanced Analysis Capabilities**
   - More sophisticated pattern detection in JNI usage
   - Statistical analysis of call frequencies and relationships
   - Deeper integration with Android framework understanding

3. **Extended Engine API**
   - Additional hooks and customization points in jnitrace-engine
   - More comprehensive data capture options
   - Enhanced programmatic control over tracing behavior

4. **UI and Usability Improvements**
   - More interactive trace visualization
   - Improved filtering capabilities
   - Enhanced backtrace representation

5. **Integration Capabilities**
   - Better integration with other Android analysis tools
   - Extended export formats for third-party processing
   - Plugin system for custom analyzers

6. **Modern Android Support**
   - Ongoing updates for compatibility with newer Android versions
   - Support for changes in the Android Runtime (ART)
   - Adaptation to changes in Frida's capabilities

Sources: [CHANGELOG.md:1-118](), [README.md:67-86]()

## Version Compatibility Table

| jnitrace Version | Frida Version Support | Key Feature Additions |
|------------------|------------------------|------------------------|
| 3.3.1 (Current)  | Up to Frida 16        | Security fixes |
| 3.3.0            | Frida 14+             | UTF-8 jstring display |
| 3.2.0            | Frida 14+             | Remote Frida server support |
| 3.1.0            | Frida 14+ (QuickJS)   | QuickJS support |
| 3.0.0            | Frida 12.5.0+         | Separated engine (jnitrace-engine) |
| 2.0.0            | Frida 12+             | TypeScript refactoring, method filtering |
| 1.3.0+           | Early Frida versions  | JavaVM interception |
| 1.2.0            | Early Frida versions  | arm64 support |

Sources: [CHANGELOG.md:3-118]()

## Contributing to Future Development

For developers interested in contributing to jnitrace's future development, please refer to the [Development](#6) and [Building from Source](#6.1) sections for information on setting up a development environment and building the project.

The project structure is designed to allow for extensions and enhancements, with the core functionality now separated into the jnitrace-engine project for improved maintainability and API use.

Sources: [README.md:88-98]()