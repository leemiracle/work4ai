<!-- source: DeepWiki mcp.deepwiki.com · repo 0xdea/frida-scripts · page 2 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [raptor_frida_android_trace.js](raptor_frida_android_trace.js)
- [raptor_frida_ios_trace.js](raptor_frida_ios_trace.js)

</details>



This page documents the foundational scripts in the frida-scripts repository that provide the main tracing and enumeration capabilities. These core scripts are the primary building blocks upon which more specialized functionality is built, enabling dynamic analysis of mobile applications on both iOS and Android platforms.

For information about platform-specific implementations, see [iOS Tracing](#2.1), [Android Tracing](#2.2), and [Class and Method Enumeration](#2.3).

## Core Scripts Overview

The frida-scripts repository is built around four primary scripts that provide the essential functionality for mobile application analysis:

| Script | Platform | Primary Purpose | Importance |
|--------|----------|----------------|------------|
| `raptor_frida_ios_trace.js` | iOS | Trace ObjC methods and module functions | High |
| `raptor_frida_android_trace.js` | Android | Trace Java methods and module functions | High |
| `raptor_frida_ios_enum.js` | iOS | Enumerate ObjC classes and methods | Medium |
| `raptor_frida_android_enum.js` | Android | Enumerate Java classes and methods | Medium |

Sources: [README.md:20-28](). [raptor_frida_ios_trace.js:1-21](), [raptor_frida_android_trace.js:1-21]()

## Architecture and Relationships

The core functionality is organized around platform-specific tracing and enumeration capabilities, with shared design patterns across iOS and Android implementations.

```mermaid
flowchart TD
    subgraph "Core Functionality"
        subgraph "Tracing Scripts"
            IOS_TRACE["raptor_frida_ios_trace.js"]
            AND_TRACE["raptor_frida_android_trace.js"]
        end
        
        subgraph "Enumeration Scripts"
            IOS_ENUM["raptor_frida_ios_enum.js"]
            AND_ENUM["raptor_frida_android_enum.js"]
        end
        
        FRIDA["Frida Runtime"]
    end
    
    IOS_TRACE -->|"Uses"| FRIDA
    AND_TRACE -->|"Uses"| FRIDA
    IOS_ENUM -->|"Uses"| FRIDA
    AND_ENUM -->|"Uses"| FRIDA
    
    IOS_ENUM -->|"Supports"| IOS_TRACE
    AND_ENUM -->|"Supports"| AND_TRACE
    
    IOS_TRACE -->|"Hooks"| OBJ_METHODS["ObjC Methods"]
    IOS_TRACE -->|"Hooks"| IOS_MODULES["iOS Module Functions"]
    
    AND_TRACE -->|"Hooks"| JAVA_METHODS["Java Methods"]
    AND_TRACE -->|"Hooks"| AND_MODULES["Android Module Functions"]
```

Sources: [raptor_frida_ios_trace.js:23-63](), [raptor_frida_android_trace.js:23-63]()

## Common Design Patterns

Despite targeting different platforms, the core scripts share common design patterns and functionality:

1. **Generic Trace Function**: Both iOS and Android tracers implement a `trace()` function that serves as the main entry point
2. **Pattern Resolution**: Scripts determine whether to trace a method/class or a module function based on the pattern syntax
3. **Interceptor Mechanism**: Both use Frida's Interceptor to attach to method/function implementations
4. **Argument Printing**: Both capture and display function arguments and return values
5. **Backtracing**: Both provide capabilities to show the call stack for deeper analysis

Sources: [raptor_frida_ios_trace.js:24-47](), [raptor_frida_android_trace.js:24-63]()

## Tracing Workflow

The core tracing functionality follows a consistent workflow across both platforms:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "Tracing Script"
    participant Resolver as "ApiResolver"
    participant Interceptor as "Frida Interceptor"
    participant App as "Target Application"
    
    User->>Script: Calls trace() with pattern
    Script->>Resolver: Resolves matches using pattern
    Resolver-->>Script: Returns matching methods/functions
    Script->>Script: Deduplicates results
    
    loop For each target
        Script->>Interceptor: Attaches to implementation
        Interceptor->>App: Hooks method/function
    end
    
    App->>Interceptor: Method/function called
    Interceptor->>Script: onEnter callback
    Script->>User: Displays entry information
    
    App->>Interceptor: Method/function returns
    Interceptor->>Script: onLeave callback
    Script->>User: Displays return value
```

Sources: [raptor_frida_ios_trace.js:23-47, 96-131](), [raptor_frida_android_trace.js:23-168]()

## Tracing Capabilities

### Common Tracing Functions

Both iOS and Android tracers share similar core functions with platform-specific implementations:

| Function | Purpose |
|----------|---------|
| `trace(pattern)` | Main entry point that determines the type of tracing and calls appropriate handlers |
| `traceModule(impl, name)` | Traces native module functions by attaching to their implementation |
| `uniqBy(array, key)` | Utility function to remove duplicates from arrays of results |

Additionally, platform-specific tracing functions implement the appropriate method for each platform:

| Platform | Function | Purpose |
|----------|----------|---------|
| iOS | `traceObjC(impl, name)` | Traces Objective-C methods |
| Android | `traceMethod(targetClassMethod)` | Traces Java methods |
| Android | `traceClass(targetClass)` | Finds and traces all methods in a Java class |

Sources: [raptor_frida_ios_trace.js:23-142](), [raptor_frida_android_trace.js:23-168]()

### Tracing Features and Capabilities

The core tracing scripts provide several key features:

1. **Pattern-Based Targeting**: 
   - For iOS: Target specific ObjC methods (e.g., `-[ClassName methodName:]`) or use wildcards (e.g., `*[ClassName *]`)
   - For Android: Target by full method name (e.g., `com.target.utils.CryptoUtils.decrypt`) or class name

2. **Selective Debugging**:
   - Both scripts include commented code for filtering traced calls based on arguments or other criteria
   - The flag mechanism allows for conditional tracing of only relevant calls

3. **Output Information**:
   - Method/function entry and exit notifications
   - Arguments with proper formatting
   - Return values
   - Backtraces to understand the call context
   - Caller information (iOS)

4. **Module Function Tracing**:
   - Both platforms can trace native library functions
   - Format: `exports:libName!functionName` (e.g., `exports:libSystem.B.dylib!open`)

Sources: [raptor_frida_ios_trace.js:49-142](), [raptor_frida_android_trace.js:64-158]()

## Enumeration Support

The enumeration scripts complement the tracing capabilities by helping identify potential targets for tracing. While the full enumeration script code wasn't provided in the reference materials, their functionality is described in the README and referenced in the diagrams.

The key relationship between enumeration and tracing can be visualized as:

```mermaid
graph TD
    subgraph "Analysis Workflow"
        ENUM["Enumeration Scripts"]
        TRACE["Tracing Scripts"]
        APP["Target Application"]
    end
    
    ENUM -->|"1. Discover classes/methods"| TARGETS["Target Methods/Functions"]
    TARGETS -->|"2. Select interesting targets"| PATTERNS["Trace Patterns"]
    PATTERNS -->|"3. Feed into trace()"| TRACE
    TRACE -->|"4. Instrument"| APP
    APP -->|"5. Runtime data"| OUTPUT["Analysis Output"]
```

Sources: [README.md:20-28]()

## Key Utility Functions

Both tracing scripts implement several shared utility functions:

1. **`uniqBy(array, key)`**: Removes duplicates from arrays of API matches
2. **`printArg(desc, arg)` (iOS)**: Helper for consistently formatting arguments
3. **Pattern determination**: Logic to distinguish between module and method patterns

Sources: [raptor_frida_ios_trace.js:40-47, 133-142](), [raptor_frida_android_trace.js:161-168]()

## Usage Examples

The tracing scripts include commented examples demonstrating typical usage patterns:

### iOS Examples
```javascript
// trace("-[CredManager setPassword:]");
// trace("*[CredManager *]");
// trace("*[* *Password:*]");
// trace("exports:libSystem.B.dylib!CCCrypt");
// trace("exports:libSystem.B.dylib!open");
// trace("exports:*!open*");
```

### Android Examples
```javascript
// trace("com.target.utils.CryptoUtils.decrypt");
// trace("com.target.utils.CryptoUtils");
// trace("CryptoUtils");
// trace(/crypto/i);
// trace("exports:*!open*");
```

These examples demonstrate the flexibility of the pattern syntax for targeting specific methods, classes, or module functions.

Sources: [raptor_frida_ios_trace.js:144-156](), [raptor_frida_android_trace.js:170-182]()

## Integration with Frida Framework

The core scripts integrate with Frida's key APIs:

```mermaid
graph TD
    subgraph "Core Scripts"
        TRACE["trace()"]
    end
    
    subgraph "Frida Framework"
        API_RESOLVER["ApiResolver"]
        INTERCEPTOR["Interceptor"]
        JAVA["Java Interface"]
        MEM["Memory API"]
        THREAD["Thread API"]
        DEBUG["DebugSymbol"]
    end
    
    TRACE -->|"Resolves patterns"| API_RESOLVER
    TRACE -->|"Hooks functions"| INTERCEPTOR
    INTERCEPTOR -->|"Captures context"| CONTEXTS["Function Context"]
    TRACE -->|"For Android"| JAVA
    INTERCEPTOR -->|"Captures backtraces"| THREAD
    THREAD -->|"Symbolizes addresses"| DEBUG
    INTERCEPTOR -->|"Access arguments"| MEM
```

Sources: [raptor_frida_ios_trace.js:23-37](), [raptor_frida_android_trace.js:23-62]()

## Summary

The core functionality of the frida-scripts repository provides a powerful foundation for mobile application analysis through:

1. **Comprehensive Tracing**: The ability to intercept and analyze method and function calls across both iOS and Android
2. **Flexible Targeting**: Pattern-based targeting of specific methods, classes, or native functions
3. **Rich Information**: Capture of arguments, return values, and execution context
4. **Enumeration Support**: Complementary scripts to discover potential tracing targets

This core functionality forms the basis for the more specialized snippets and scripts in the repository tailored to specific security analysis tasks.

Sources: [README.md:12-28](), [raptor_frida_ios_trace.js:1-156](), [raptor_frida_android_trace.js:1-182]()

---

