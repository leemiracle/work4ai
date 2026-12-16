<!-- source: DeepWiki mcp.deepwiki.com · repo chame1eon/jnitrace · page 1 Overview · fetched 2026-11-16 -->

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

