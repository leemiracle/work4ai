# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the frida-scripts repository, a comprehensive collection of Frida instrumentation scripts designed for reverse engineering and security analysis of mobile applications on iOS and Android platforms. These scripts enable dynamic analysis without requiring source code access or application modification.

For detailed information about specific components, refer to the dedicated pages on [Core Functionality](#2), [iOS Snippets](#3), and [Android Snippets](#4).

## Repository Purpose and Scope

The frida-scripts repository serves as a toolkit for security researchers, penetration testers, and reverse engineers who need to:

- Trace and intercept function calls in iOS and Android applications
- Enumerate classes and methods to identify potential analysis targets
- Bypass security controls (TouchID, SSL pinning, root detection)
- Perform low-level runtime analysis of mobile applications

The scripts leverage the Frida dynamic instrumentation framework to inject JavaScript into running processes, enabling real-time analysis and manipulation of mobile applications.

Sources: [README.md:1-12]()

## Repository Structure

The repository is organized by platform and functionality:

```mermaid
graph TD
    subgraph "frida-scripts Repository"
        README["README.md"]
        
        subgraph "Core Scripts"
            IOS_TRACE["raptor_frida_ios_trace.js"]
            ANDROID_TRACE["raptor_frida_android_trace.js"]
            IOS_ENUM["raptor_frida_ios_enum.js"]
            ANDROID_ENUM["raptor_frida_android_enum.js"]
        end
        
        subgraph "iOS Snippets"
            IOS_SNIPPETS["Various iOS-specific scripts"]
        end
        
        subgraph "Android Snippets"
            ANDROID_SNIPPETS["Various Android-specific scripts"]
        end
        
        README --> IOS_TRACE
        README --> ANDROID_TRACE
        README --> IOS_ENUM
        README --> ANDROID_ENUM
        README --> IOS_SNIPPETS
        README --> ANDROID_SNIPPETS
    end
```

Sources: [README.md:20-28]()

## Core Components

The repository contains four primary scripts that form the foundation of its functionality:

| Script | Platform | Purpose |
|--------|----------|---------|
| `raptor_frida_ios_trace.js` | iOS | Trace Objective-C methods and module functions |
| `raptor_frida_android_trace.js` | Android | Trace Java methods and native module functions |
| `raptor_frida_ios_enum.js` | iOS | Enumerate Objective-C classes and methods |
| `raptor_frida_android_enum.js` | Android | Enumerate Java classes and methods |

These core scripts are complemented by various specialized snippets for both platforms, targeting specific security features and analysis scenarios.

Sources: [README.md:20-28]()

## Functional Architecture

The diagram below illustrates how the different components of the frida-scripts repository interact with the Frida framework and target applications:

```mermaid
graph TD
    subgraph "frida-scripts Repository"
        TRACE_SCRIPTS["Tracing Scripts
        raptor_frida_ios_trace.js
        raptor_frida_android_trace.js"]
        
        ENUM_SCRIPTS["Enumeration Scripts
        raptor_frida_ios_enum.js
        raptor_frida_android_enum.js"]
        
        SNIPPETS["Specialized Snippets
        iOS and Android security bypasses
        Debugging utilities
        Low-level analysis tools"]
    end
    
    subgraph "Frida Framework"
        FRIDA["Frida Runtime"]
    end
    
    subgraph "Target Applications"
        IOS_APP["iOS Applications"]
        ANDROID_APP["Android Applications"]
    end
    
    TRACE_SCRIPTS --> FRIDA
    ENUM_SCRIPTS --> FRIDA
    SNIPPETS --> FRIDA
    
    FRIDA --> IOS_APP
    FRIDA --> ANDROID_APP
    
    ENUM_SCRIPTS -.-> |"Provides targets for"| TRACE_SCRIPTS
```

Sources: [README.md:12-15]()

## Core Capabilities

The repository provides a set of core capabilities through its scripts:

### Tracing and Interception

The tracing scripts (`raptor_frida_ios_trace.js` and `raptor_frida_android_trace.js`) allow for:
- Interception of method calls
- Logging of function arguments and return values
- Capturing backtraces
- Setting conditional hooks based on arguments

### Discovery and Enumeration

The enumeration scripts (`raptor_frida_ios_enum.js` and `raptor_frida_android_enum.js`) provide:
- Listing of available classes
- Filtering classes by name pattern
- Enumerating methods within classes
- Identifying potential targets for further analysis

### Specialized Operations

The snippet collections for iOS and Android enable:
- Security bypass (TouchID, jailbreak detection, root detection)
- Deep inspection of cryptographic operations
- File system operations monitoring
- Runtime debugging utilities

Sources: [README.md:20-28]()

## Relationship Between Components

The diagram below illustrates the logical relationship between the different script types and their practical applications:

```mermaid
flowchart TD
    subgraph "Analysis Workflow"
        direction LR
        ENUM["Enumeration
        raptor_frida_ios_enum.js
        raptor_frida_android_enum.js"] -->|"Identifies targets"| TRACE["Tracing
        raptor_frida_ios_trace.js
        raptor_frida_android_trace.js"]
        
        TRACE -->|"Reveals security mechanisms"| BYPASS["Security Bypass
        TouchID, SSL pinning, 
        Root detection, etc."]
        
        TRACE -->|"Exposes internals"| DEBUG["Debugging
        Method interception,
        Function stalking"]
    end
```

Sources: [README.md:20-28]()

## Practical Applications

The scripts in this repository can be applied to various security research and analysis tasks:

1. **Mobile Application Penetration Testing**
   - Bypassing client-side security controls
   - Testing authentication mechanisms
   - Identifying data leakage

2. **Reverse Engineering**
   - Understanding application logic
   - Extracting proprietary algorithms
   - Analyzing communication protocols

3. **Malware Analysis**
   - Tracing malicious behavior
   - Identifying C2 communication
   - Understanding obfuscation techniques

4. **Security Validation**
   - Verifying security control implementations
   - Testing secure coding practices
   - Validating cryptographic implementations

Sources: [README.md:12-15]()

## Related Resources

The repository includes a reference to a blog post explaining the usage of these scripts:
https://web.archive.org/web/20200623001844/https://techblog.mediaservice.net/2017/09/tracing-arbitrary-methods-and-function-calls-on-android-and-ios/

Additionally, the README mentions a well-maintained project called Brida that incorporates some of these scripts:
https://github.com/federicodotta/Brida

To learn more about specific aspects of the repository, refer to the following pages:
- [Core Functionality](#2) - Details on the main tracing and enumeration scripts
- [iOS Snippets](#3) - Information about iOS-specific scripts
- [Android Snippets](#4) - Coverage of Android-specific scripts

Sources: [README.md:14-18]()

---

# Page: Core Functionality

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

# Page: iOS Tracing

# iOS Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raptor_frida_ios_trace.js](raptor_frida_ios_trace.js)

</details>



## Purpose and Scope

This document covers the iOS tracing functionality in the frida-scripts repository, which allows for dynamic analysis of iOS applications by intercepting and analyzing Objective-C methods and module functions at runtime. The core implementation is found in the `raptor_frida_ios_trace.js` script. For Android tracing capabilities, see [Android Tracing](#2.2).

## Overview

The iOS tracing system enables detailed monitoring of function calls in iOS applications without modifying the application source code. It provides visibility into:

- Method/function entry and exit points
- Arguments passed to methods/functions
- Return values
- Execution backtraces

This functionality is essential for reverse engineering, security analysis, and debugging iOS applications.

```mermaid
flowchart TD
    subgraph "iOS Tracing System"
        direction LR
        trace["trace()"] --> resolver["ApiResolver"]
        resolver --> targets["Match Targets"]
        targets --> traceObjC["traceObjC()"]
        targets --> traceModule["traceModule()"]
        traceObjC --> interceptor["Interceptor.attach()"]
        traceModule --> interceptor
        interceptor --> onEnter["onEnter Callback"]
        interceptor --> onLeave["onLeave Callback"]
        onEnter --> logCaller["Log Caller & Arguments"]
        onLeave --> logReturn["Log Return Value"]
    end
```

Sources: [raptor_frida_ios_trace.js:24-37](), [raptor_frida_ios_trace.js:50-131]()

## Key Components

### Main Entry Point: trace()

The `trace()` function is the primary interface of the iOS tracing system. It takes a pattern string as input and determines whether to trace an Objective-C method or a module function.

```mermaid
flowchart TD
    trace["trace(pattern)"] --> patternCheck{"Pattern contains space?"}
    patternCheck -->|"Yes"| objcType["type = 'objc'"]
    patternCheck -->|"No"| moduleType["type = 'module'"]
    objcType --> resolver["ApiResolver(type)"]
    moduleType --> resolver
    resolver --> matches["EnumerateMatchesSync(pattern)"]
    matches --> deduplicate["Remove duplicates (uniqBy)"]
    deduplicate --> iterate["For each target"]
    iterate -->|"type === 'objc'"| traceObjC["traceObjC(address, name)"]
    iterate -->|"type === 'module'"| traceModule["traceModule(address, name)"]
```

Sources: [raptor_frida_ios_trace.js:24-37]()

### Tracing Objective-C Methods: traceObjC()

The `traceObjC()` function attaches to Objective-C method implementations and logs detailed information about each call:

- Method entry and exit
- Caller information
- Method arguments with names
- Return values

```mermaid
flowchart TD
    traceObjC["traceObjC(impl, name)"] --> log["Log 'Tracing' message"]
    log --> attach["Interceptor.attach()"]
    attach --> callbacks["Define callbacks"]
    callbacks --> onEnter["onEnter: When method starts"]
    callbacks --> onLeave["onLeave: When method returns"]
    onEnter --> flagSet["Set flag = 1 (enable tracing)"]
    flagSet --> flagCheck{"flag === 1?"}
    flagCheck -->|"Yes"| logEntry["Log method entry"]
    flagCheck -->|"No"| skipLog["Skip logging"]
    logEntry --> printCaller["Print caller information"]
    printCaller --> argsCheck{"Method has parameters?"}
    argsCheck -->|"Yes"| printArgs["Print method arguments"]
    onLeave --> leaveFlag{"flag === 1?"}
    leaveFlag -->|"Yes"| printReturn["Print return value"]
    leaveFlag -->|"No"| skipReturn["Skip logging"]
    printReturn --> logExit["Log method exit"]
```

Sources: [raptor_frida_ios_trace.js:50-94]()

### Tracing Module Functions: traceModule()

The `traceModule()` function works similarly to `traceObjC()` but is specialized for native functions within modules:

- Function entry and exit
- Complete backtrace
- Return values

```mermaid
flowchart TD
    traceModule["traceModule(impl, name)"] --> log["Log 'Tracing' message"]
    log --> attach["Interceptor.attach()"]
    attach --> callbacks["Define callbacks"]
    callbacks --> onEnter["onEnter: When function starts"]
    callbacks --> onLeave["onLeave: When function returns"]
    onEnter --> flagSet["Set flag = 1 (enable tracing)"]
    flagSet --> flagCheck{"flag === 1?"}
    flagCheck -->|"Yes"| logEntry["Log function entry"]
    flagCheck -->|"No"| skipLog["Skip logging"]
    logEntry --> printBacktrace["Print full backtrace"]
    onLeave --> leaveFlag{"flag === 1?"}
    leaveFlag -->|"Yes"| printReturn["Print return value"]
    leaveFlag -->|"No"| skipReturn["Skip logging"]
    printReturn --> logExit["Log function exit"]
```

Sources: [raptor_frida_ios_trace.js:97-131]()

### Helper Functions

#### printArg()

This helper function attempts to print arguments as Objective-C objects and falls back to printing raw values if that fails.

```mermaid
flowchart TD
    printArg["printArg(desc, arg)"] --> tryBlock{"Try block"}
    tryBlock -->|"Success"| printObjC["console.log(desc + ObjC.Object(arg))"]
    tryBlock -->|"Failure/Exception"| printRaw["console.log(desc + arg)"]
```

Sources: [raptor_frida_ios_trace.js:134-142]()

#### uniqBy()

This utility function removes duplicate items from an array based on a provided key function.

```mermaid
flowchart TD
    uniqBy["uniqBy(array, key)"] --> seen["Create 'seen' object"]
    seen --> filter["Filter array"]
    filter --> forEachItem["For each item"]
    forEachItem --> keyCheck{"Has key been seen?"}
    keyCheck -->|"Yes"| exclude["Filter out item"]
    keyCheck -->|"No"| include["Mark key as seen and keep item"]
    include --> returnArray["Return filtered array"]
```

Sources: [raptor_frida_ios_trace.js:40-47]()

## Usage Patterns

### Running the Script

The script is typically used with Frida's command-line tools:

```
frida -U -f com.target.app -l raptor_frida_ios_trace.js --no-pause
```

Sources: [raptor_frida_ios_trace.js:16-18]()

### Pattern Syntax

The iOS tracing system supports various pattern formats for targeting specific functions:

| Pattern Format | Example | Description |
|----------------|---------|-------------|
| Specific ObjC Method | `-[CredManager setPassword:]` | Traces a single method |
| All Methods of a Class | `*[CredManager *]` | Traces all methods of a class |
| Methods Matching Pattern | `*[* *Password:*]` | Traces methods matching keyword |
| Specific Module Function | `exports:libSystem.B.dylib!CCCrypt` | Traces a specific library function |
| Module Functions By Pattern | `exports:*!open*` | Traces functions across modules |

```mermaid
sequenceDiagram
    participant User
    participant trace as "trace() function"
    participant Frida as "Frida Runtime"
    participant App as "iOS Application"
    
    User->>trace: Call with pattern
    Note over User,trace: -[CredManager setPassword:]
    trace->>Frida: Find matches using ApiResolver
    Frida->>App: Instrument matching methods
    App-->>Frida: Method called
    Frida-->>trace: Trigger callbacks
    trace-->>User: Display trace info
```

Sources: [raptor_frida_ios_trace.js:144-152]()

## Advanced Features

### Conditional Tracing

The script includes commented examples for filtering which calls are actually traced based on runtime conditions:

For ObjC methods:
```javascript
// debug only the intended calls
this.flag = 0;
// if (ObjC.Object(args[2]).toString() === "1234567890abcdef1234567890abcdef12345678")
    this.flag = 1;
```

For module functions:
```javascript
// debug only the intended calls
this.flag = 0;
// var filename = Memory.readCString(ptr(args[0]));
// if (filename.indexOf("Bundle") === -1 && filename.indexOf("Cache") === -1) // exclusion list
// if (filename.indexOf("my.interesting.file") !== -1) // inclusion list
    this.flag = 1;
```

These conditional checks allow for focused tracing of specific execution paths.

Sources: [raptor_frida_ios_trace.js:58-61](), [raptor_frida_ios_trace.js:106-110]()

### Backtrace Options

The script provides backtrace capabilities for both types of tracing:

- For ObjC methods, backtrace is commented out by default but can be enabled:
  ```javascript
  // print full backtrace
  // console.log("\nBacktrace:\n" + Thread.backtrace(this.context, Backtracer.ACCURATE)
  //         .map(DebugSymbol.fromAddress).join("\n"));
  ```

- For module functions, backtrace is enabled by default:
  ```javascript
  // print backtrace
  console.log("\nBacktrace:\n" + Thread.backtrace(this.context, Backtracer.ACCURATE)
          .map(DebugSymbol.fromAddress).join("\n"));
  ```

Sources: [raptor_frida_ios_trace.js:67-68](), [raptor_frida_ios_trace.js:116-117]()

## Integration with Other Components

The iOS tracing functionality works well in conjunction with other components in the frida-scripts repository:

```mermaid
graph TD
    subgraph "Workflow"
        enum["iOS Enumeration (raptor_frida_ios_enum.js)"] -->|"Discover methods"| trace["iOS Tracing (raptor_frida_ios_trace.js)"]
        trace -->|"Monitor security-related methods"| bypass["iOS Security Bypasses"]
        trace -->|"Track low-level operations"| lowLevel["iOS Low-Level Analysis"]
        trace -->|"Support debugging efforts"| debug["iOS Debugging Utilities"]
    end
```

For discovering methods to trace, the iOS enumeration functionality ([Class and Method Enumeration](#2.3)) can be used first to identify interesting targets.

Sources: [raptor_frida_ios_trace.js]()

## Example Output

When tracing a method, the output typically looks like this:

```
Tracing -[CredManager setPassword:]

*** entered -[CredManager setPassword:]

Caller: 0x10090a4f8 UIKit!-[UIViewController viewDidLoad]

setPassword: <SecurePassword: secure data>

retval: nil

*** exiting -[CredManager setPassword:]
```

Sources: [raptor_frida_ios_trace.js:52-89]()

## Conclusion

The iOS tracing functionality in `raptor_frida_ios_trace.js` provides powerful capabilities for analyzing iOS applications at runtime. Its flexible pattern matching and detailed call information make it an essential tool for reverse engineering, security analysis, and debugging of iOS applications.

The system's design allows for targeted tracing of specific methods or broad monitoring of many functions, with options to filter results based on runtime conditions. This functionality complements other components in the frida-scripts repository to provide a comprehensive toolkit for iOS application analysis.

---

# Page: Android Tracing

# Android Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raptor_frida_android_trace.js](raptor_frida_android_trace.js)

</details>



## Purpose and Scope

This page documents the Android tracing capabilities provided by the `raptor_frida_android_trace.js` script in the frida-scripts repository. The script enables dynamic tracing of Java methods and native module functions in Android applications, helping with debugging and reverse engineering tasks. For iOS tracing capabilities, see [iOS Tracing](#2.1).

## Overview

The Android tracing script allows security researchers to intercept and monitor function calls at runtime without modifying the target application. It provides detailed logging of method entries, arguments, return values, and optionally backtraces.

```mermaid
graph TD
    subgraph "Android Tracing System"
        A["trace() Function"] --> B["Pattern Analysis"]
        B -->|"Java Class/Method"| C["traceClass()"]
        B -->|"Java Method"| D["traceMethod()"]
        B -->|"Module Function"| E["traceModule()"]
        C --> D
        
        F["Frida Runtime"] --> G["Target Android App"]
    end
```

Sources: [raptor_frida_android_trace.js:24-63]()

## Script Architecture

The script is designed with a layered approach to tracing different components of an Android application. Each function in the script serves a specific purpose in the tracing workflow.

```mermaid
flowchart TD
    subgraph "User Interface"
        A["trace(pattern)"]
    end
    
    subgraph "Pattern Handling"
        B["Pattern Analysis"]
        C["ApiResolver"]
        D["Java.enumerateLoadedClasses"]
    end
    
    subgraph "Tracing Implementation"
        E["traceClass(targetClass)"]
        F["traceMethod(targetClassMethod)"]
        G["traceModule(impl, name)"]
    end
    
    subgraph "Runtime Interception"
        H["Method Implementation Override"]
        I["Interceptor.attach"]
    end
    
    subgraph "Utilities"
        J["uniqBy(array, key)"]
    end
    
    A --> B
    B -->|"Module pattern (contains !)"| C
    B -->|"Java class pattern"| D
    B -->|"Java method pattern"| F
    
    C --> G
    D --> E
    E --> F
    
    F --> H
    G --> I
    
    C --> J
    E --> J
```

Sources: [raptor_frida_android_trace.js:24-168]()

## Core Functions

### Main Trace Function

The `trace()` function serves as the primary entry point for all tracing operations. It determines the type of target to trace based on the provided pattern.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `pattern` | String or RegEx specifying target to trace | `"com.example.CryptoUtils.decrypt"` |

```mermaid
flowchart TD
    A["trace(pattern)"] --> B{"Pattern contains '!'?"}
    B -->|"Yes"| C["Trace Module"]
    B -->|"No"| D{"Is Java Class?"}
    
    C --> E["ApiResolver('module')"]
    E --> F["traceModule()"]
    
    D -->|"Yes"| G["traceClass()"]
    D -->|"No"| H["traceMethod()"]
```

Sources: [raptor_frida_android_trace.js:24-63]()

### Tracing Java Classes

The `traceClass()` function discovers and traces all methods within a specified Java class.

```mermaid
flowchart LR
    A["traceClass(targetClass)"] --> B["Java.use(targetClass)"]
    B --> C["Get Declared Methods"]
    C --> D["Parse Method Names"]
    D --> E["Remove Duplicates"]
    E --> F["For each method"]
    F --> G["traceMethod(className.methodName)"]
```

Sources: [raptor_frida_android_trace.js:66-81]()

### Tracing Java Methods

The `traceMethod()` function is responsible for intercepting calls to a specific Java method across all its overloads.

#### Method Implementation:

1. Parses the target class and method name
2. Uses Java.use() to get a reference to the class
3. Counts the number of method overloads
4. Replaces each overload's implementation with a custom function that:
   - Logs method entry
   - Logs method arguments
   - Calls the original method
   - Logs the return value
   - Logs method exit

Sources: [raptor_frida_android_trace.js:84-121]()

### Tracing Module Functions

The `traceModule()` function intercepts calls to native functions in loaded modules.

```mermaid
flowchart TD
    A["traceModule(impl, name)"] --> B["Interceptor.attach()"]
    
    subgraph "Interceptor Callbacks"
        C["onEnter"]
        D["onLeave"]
    end
    
    B --> C
    B --> D
    
    C --> E["Optional filtering"]
    C --> F["Log function entry"]
    C --> G["Print backtrace"]
    
    D --> H["Log return value"]
    D --> I["Log function exit"]
```

Sources: [raptor_frida_android_trace.js:124-158]()

## Usage Examples

To use the Android tracing script, you need to launch Frida with your target application and the script:

```
frida -U -f com.target.app -l raptor_frida_android_trace.js --no-pause
```

Then, within the script, you can call the `trace()` function with different pattern types:

| Pattern Type | Example | Description |
|--------------|---------|-------------|
| Class Name | `trace("com.target.utils.CryptoUtils")` | Traces all methods in the CryptoUtils class |
| Method Name | `trace("com.target.utils.CryptoUtils.decrypt")` | Traces only the decrypt method |
| Partial Class Name | `trace("CryptoUtils")` | Traces any class with this name |
| RegEx | `trace(/crypto/i)` | Traces classes matching regex (case insensitive) |
| Module Export | `trace("exports:*!open*")` | Traces module functions matching pattern |

Sources: [raptor_frida_android_trace.js:170-182]()

## Tracing Process Visualization

The following diagram illustrates how the Android tracing system interacts with the target application:

```mermaid
sequenceDiagram
    participant User
    participant Frida
    participant "trace() Function"
    participant "Target Method"
    participant "Console"
    
    User->>Frida: Launch with script and target app
    Frida->>+"trace() Function": Call with pattern
    
    "trace() Function"->>Frida: Identify target
    Frida-->>+"trace() Function": Return target info
    
    "trace() Function"->>Frida: Apply implementation override
    
    Note over Frida,Target Method: Application runs normally
    
    User->>+"Target Method": Trigger method (via app interaction)
    "Target Method"-->>Console: Log method entry
    "Target Method"-->>Console: Log arguments
    "Target Method"->>+"Target Method": Execute original implementation
    "Target Method"-->>-"Target Method": Return result
    "Target Method"-->>Console: Log return value
    "Target Method"-->>Console: Log method exit
    "Target Method"-->>-User: Return result to app
```

Sources: [raptor_frida_android_trace.js:84-121](), [raptor_frida_android_trace.js:124-158]()

## Technical Implementation Details

### Java Method Interception

The script intercepts Java methods by replacing their implementations with custom functions that log activity before and after calling the original method.

For each method:
1. It determines all available overloads (different argument signatures)
2. For each overload, it replaces the implementation with a custom function
3. The custom function logs entry, arguments, return value, and exit points
4. The original functionality is preserved by calling the original method

### Module Function Interception

Native module functions are intercepted using Frida's `Interceptor.attach()` API:

1. The interceptor attaches to the function's memory address
2. The `onEnter` callback logs function entry and optional backtrace
3. The `onLeave` callback logs the return value and function exit
4. A filtering mechanism can be enabled to trace only specific calls

### Helper Functions

The script includes a utility function `uniqBy()` that removes duplicates from an array based on a specified key function. This is used to ensure that methods are only traced once, even if they appear multiple times in the enumeration results.

Sources: [raptor_frida_android_trace.js:161-168]()

## Comparison with iOS Tracing

The Android tracing script shares a similar design philosophy with its iOS counterpart ([iOS Tracing](#2.1)), but is adapted for the Android platform's specifics:

| Feature | Android Implementation | iOS Implementation |
|---------|------------------------|-------------------|
| Target | Java methods and native modules | Objective-C methods and native modules |
| Method Discovery | Uses Java reflection APIs | Uses Objective-C runtime APIs |
| Class Enumeration | Java.enumerateLoadedClasses | ObjC.classes |
| Method Interception | Java.use and method overriding | Interceptor.attach for all methods |
| Backtracing | Optional Java exception-based backtrace | Uses Thread.backtrace |

Both scripts follow the same general pattern of identifying targets, instrumenting them, and logging their activity, but each is tailored to the platform-specific APIs and runtime environments.

---

# Page: Class and Method Enumeration

# Class and Method Enumeration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raptor_frida_android_enum.js](raptor_frida_android_enum.js)
- [raptor_frida_ios_enum.js](raptor_frida_ios_enum.js)

</details>



## Purpose and Overview

This page documents the class and method enumeration capabilities provided by Frida scripts in this repository. These scripts enable reverse engineers and security researchers to discover and explore classes and methods within mobile applications, which is an essential first step before implementing more targeted hooks and analysis. The enumeration scripts serve as reconnaissance tools that complement the tracing functionality covered in [iOS Tracing](#2.1) and [Android Tracing](#2.2).

The repository provides separate enumeration scripts for iOS and Android platforms:
- `raptor_frida_ios_enum.js` - For enumerating Objective-C classes and methods
- `raptor_frida_android_enum.js` - For enumerating Java classes and methods

These scripts allow you to discover potential targets for method hooking, identify security-sensitive classes, and understand application structure without access to source code.

## Enumeration Functionality Overview

```mermaid
flowchart TD
    subgraph "Enumeration Scripts"
        direction LR
        iOS["raptor_frida_ios_enum.js"]
        Android["raptor_frida_android_enum.js"]
    end
    
    subgraph "Common Functions"
        direction TB
        enumAllClasses["enumAllClasses()"]
        findClasses["findClasses(pattern)"]
        enumMethods["enumMethods(targetClass)"]
    end
    
    subgraph "iOS-Only Functions"
        direction TB
        enumAllMethods["enumAllMethods()"]
        findMethods["findMethods(pattern)"]
    end
    
    iOS --> Common
    iOS --> iOS-Only
    Android --> Common
    
    Common --> enumAllClasses
    Common --> findClasses
    Common --> enumMethods
    
    iOS-Only --> enumAllMethods
    iOS-Only --> findMethods
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [raptor_frida_ios_enum.js:20-89](), [raptor_frida_android_enum.js:20-63]()

## iOS Class and Method Enumeration

The iOS enumeration script (`raptor_frida_ios_enum.js`) provides comprehensive functionality for discovering Objective-C classes and methods in iOS applications.

### Key Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `enumAllClasses()` | Lists all Objective-C classes | None | Array of class names |
| `findClasses(pattern)` | Finds classes matching a pattern | Regex pattern | Array of matching class names |
| `enumMethods(targetClass)` | Lists methods in a specific class | Class name | Array of method names |
| `enumAllMethods()` | Lists all methods in all classes | None | Object with class names as keys and arrays of methods as values |
| `findMethods(pattern)` | Finds methods matching a pattern | Regex pattern | Object with matching classes and their methods |

### Implementation Details

The iOS enumeration script uses Frida's ObjC API to interact with the Objective-C runtime. It iterates through available classes and methods, applying filters when necessary:

```mermaid
sequenceDiagram
    participant "Frida Script" as Script
    participant "ObjC Runtime" as ObjC
    participant "iOS App" as App
    
    Script->>ObjC: ObjC.classes
    ObjC->>App: Access runtime metadata
    App-->>ObjC: Return class information
    ObjC-->>Script: Return class dictionary
    
    alt enumAllClasses()
        Script->>Script: Iterate through ObjC.classes
    else findClasses(pattern)
        Script->>Script: Filter classes with regex
    else enumMethods(targetClass)
        Script->>ObjC: ObjC.classes[targetClass].$ownMethods
        ObjC-->>Script: Return methods array
    else enumAllMethods()
        loop For each class
            Script->>Script: Call enumMethods() and aggregate results
        end
    else findMethods(pattern)
        Script->>Script: Call enumAllMethods() and filter with regex
    end
```

Sources: [raptor_frida_ios_enum.js:20-89]()

## Android Class and Method Enumeration

The Android enumeration script (`raptor_frida_android_enum.js`) provides functionality for discovering Java classes and methods in Android applications.

### Key Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `enumAllClasses()` | Lists all Java classes | None | Array of class names |
| `findClasses(pattern)` | Finds classes matching a pattern | Regex pattern | Array of matching class names |
| `enumMethods(targetClass)` | Lists methods in a specific class | Class name | Array of method names |

### Implementation Details

The Android enumeration script uses Frida's Java API to interact with the Java runtime:

```mermaid
sequenceDiagram
    participant "Frida Script" as Script
    participant "Java API" as Java
    participant "Android App" as App
    
    Script->>Java: Java.enumerateLoadedClassesSync()
    Java->>App: Access loaded classes
    App-->>Java: Return class information
    Java-->>Script: Return classes array
    
    alt enumAllClasses()
        Script->>Script: Process class names (format from L/pkg/Class; to pkg.Class)
    else findClasses(pattern)
        Script->>Script: Call enumAllClasses() and filter with regex
    else enumMethods(targetClass)
        Script->>Java: Java.use(targetClass)
        Java-->>Script: Return class reference
        Script->>Java: hook.class.getDeclaredMethods()
        Java-->>Script: Return methods array
        Script->>Java: hook.$dispose
    end
```

The Android script explicitly notes that certain functions implemented in the iOS version (like `enumAllMethods()` and `findMethods()`) were not implemented because they were "deemed impractical" - likely due to the large number of classes and methods in typical Android applications.

Sources: [raptor_frida_android_enum.js:20-72]()

## Usage Examples

Both scripts include commented-out example code that demonstrates how to use each function. These examples can be uncommented and modified for your specific needs.

### iOS Usage Examples

```javascript
// Enumerate all classes
var a = enumAllClasses();
a.forEach(function(s) { 
    console.log(s); 
});

// Find classes that match a pattern
var a = findClasses(/password/i);
a.forEach(function(s) { 
    console.log(s); 
});

// Enumerate all methods in a class
var a = enumMethods("PasswordManager")
a.forEach(function(s) { 
    console.log(s); 
});

// Find methods that match a pattern
var d = findMethods(/password/i);
for (k in d) {
    console.log(k);
    d[k].forEach(function(s) {
        console.log("\t" + s);
    });
}
```

Sources: [raptor_frida_ios_enum.js:94-138]()

### Android Usage Examples

```javascript
// Enumerate all classes
var a = enumAllClasses();
a.forEach(function(s) { 
    console.log(s); 
});

// Find classes that match a pattern
var a = findClasses(/password/i);
a.forEach(function(s) { 
    console.log(s); 
});

// Enumerate all methods in a class
var a = enumMethods("com.target.app.PasswordManager")
a.forEach(function(s) { 
    console.log(s); 
});
```

Sources: [raptor_frida_android_enum.js:74-101]()

## Practical Application in Mobile Security Testing

```mermaid
graph TD
    subgraph "Typical Security Testing Workflow"
        direction TB
        start["Start Testing"]
        enum["Enumerate Classes/Methods"]
        identify["Identify Interesting Targets"]
        trace["Apply Targeted Tracing"]
        analyze["Analyze Results"]
        exploit["Exploit Vulnerabilities"]
        
        start --> enum
        enum --> identify
        identify --> trace
        trace --> analyze
        analyze --> exploit
    end
    
    subgraph "Enumeration Tools"
        direction LR
        ios_enum["raptor_frida_ios_enum.js"]
        android_enum["raptor_frida_android_enum.js"]
    end
    
    subgraph "Tracing Tools"
        direction LR
        ios_trace["raptor_frida_ios_trace.js"]
        android_trace["raptor_frida_android_trace.js"]
    end
    
    enum --- Enumeration
    Enumeration --> ios_enum
    Enumeration --> android_enum
    
    trace --- Tracing
    Tracing --> ios_trace
    Tracing --> android_trace
```

Sources: [raptor_frida_ios_enum.js](), [raptor_frida_android_enum.js]()

## Platform-Specific Differences

Although the iOS and Android enumeration scripts serve the same purpose, there are some important differences due to the underlying platform differences:

| Feature | iOS | Android |
|---------|-----|---------|
| Runtime access | Uses Frida's ObjC API | Uses Frida's Java API |
| Class enumeration | Direct access via ObjC.classes | Uses Java.enumerateLoadedClassesSync() |
| Method enumeration | Uses $ownMethods property | Uses getDeclaredMethods() |
| Comprehensive method search | Supports enumAllMethods() | Not implemented (deemed impractical) |
| Method pattern search | Supports findMethods() | Not implemented (deemed impractical) |
| Class format | Simple class names | Full package paths (reformatted from L/pkg/Class; notation) |
| Error handling | Checks if ObjC runtime is available | Uses try/catch for class name processing |

Sources: [raptor_frida_ios_enum.js](), [raptor_frida_android_enum.js]()

## Integration with Tracing Scripts

The enumeration scripts are designed to complement the tracing scripts by helping identify targets for more detailed analysis. A typical workflow would be:

1. Use enumeration scripts to discover interesting classes and methods
2. Use the findings to configure targeted hooks with the tracing scripts
3. Analyze the runtime behavior of the identified components

This approach is more efficient than attempting to trace all methods in an application, which would generate overwhelming amounts of data.

Sources: [raptor_frida_ios_enum.js](), [raptor_frida_android_enum.js]()

## Conclusion

The class and method enumeration scripts provide essential reconnaissance capabilities for mobile application analysis. By allowing security researchers to discover and explore the structure of iOS and Android applications, these scripts serve as the foundation for more targeted analysis using the tracing scripts and other specialized tools in the repository.

The enumeration process is an essential first step in understanding an application's attack surface and identifying potential security vulnerabilities.

---

# Page: iOS Snippets

# iOS Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ios-snippets/raptor_frida_ios_stalker.js](ios-snippets/raptor_frida_ios_stalker.js)
- [ios-snippets/raptor_frida_ios_touchid.js](ios-snippets/raptor_frida_ios_touchid.js)

</details>



## Purpose and Scope

This page documents the collection of iOS-specific Frida scripts in the repository designed for specialized mobile application analysis tasks. These scripts complement the core iOS tracing functionality covered in [iOS Tracing](#2.1) by providing targeted capabilities for security bypasses, low-level analysis, and debugging utilities.

These snippets are designed to be compact, focused solutions for common challenges faced during iOS application security assessments and reverse engineering tasks.

Sources: [README.md:20-23]()

## Overview of iOS Snippets

The iOS snippets collection provides specialized instrumentation capabilities for various scenarios encountered during iOS application analysis. Each snippet focuses on a specific functionality, from bypassing security controls to enabling detailed function tracing.

```mermaid
graph TD
    subgraph "iOS Snippets Collection"
        TOUCHID["ios_touchid.js"]
        STALKER["ios_stalker.js"]
        LOWLEVEL["ios_lowlevel1/2.js"]
        DEBUG["ios_debug.js"]
        CALL["ios_call.js"]
        BYPASS["ios_bypass1/2.js"]
        AUTOINT["ios_autoIntercept.js"]
    end

    TOUCHID -->|"Implements"| AUTH["TouchID Authentication Bypass"]
    STALKER -->|"Provides"| PRECISE["Precise Function Call Tracing"]
    LOWLEVEL -->|"Monitors"| SYS["System & Low-level Operations"]
    DEBUG -->|"Offers"| DBGUTIL["Debugging Utilities"]
    CALL -->|"Enables"| INVOKE["Dynamic Method Invocation"]
    BYPASS -->|"Circumvents"| SEC["Security Mechanisms"]
    AUTOINT -->|"Automates"| HOOK["Method Interception"]
```

Sources: [README.md:23](), [ios-snippets/raptor_frida_ios_touchid.js](), [ios-snippets/raptor_frida_ios_stalker.js]()

## TouchID Bypass Script

The `raptor_frida_ios_touchid.js` script enables bypassing TouchID authentication in iOS applications by hooking the Local Authentication framework. This is particularly useful for security researchers who need to bypass biometric authentication during app assessments.

### Implementation Details

The script works by intercepting the standard TouchID authentication flow:

```mermaid
sequenceDiagram
    participant "iOS App" as App
    participant "LAContext" as LA
    participant "Frida Hook" as Hook

    App->>LA: "evaluatePolicy:localizedReason:reply:"
    LA->>Hook: "Intercepted by Frida"
    Hook->>Hook: "Modify reply callback"
    Hook->>App: "Return success (true)"
    Note over App: "User taps Cancel in TouchID prompt"
```

The script hooks the `evaluatePolicy:localizedReason:reply:` method in the `LAContext` class, which is the primary method iOS apps use to implement TouchID authentication. When this method is called, the script intercepts it and modifies the reply callback block to always return success (`true`), effectively bypassing the authentication check regardless of the actual TouchID verification result.

After executing the script, the user needs to tap "Cancel" in the TouchID popup that appears, but the app will still proceed as if authentication was successful.

Sources: [ios-snippets/raptor_frida_ios_touchid.js:20-46]()

## Function Stalking Script

The `raptor_frida_ios_stalker.js` script provides advanced function call tracing capabilities beyond what the standard tracing scripts offer. It uses Frida's Stalker API to follow the execution of functions at a granular level, allowing for detailed analysis of an application's execution flow.

### Architecture and Flow

The stalker script implements a sophisticated tracing mechanism that tracks function calls within a target function's execution:

```mermaid
flowchart TD
    START["stalk() Function"] --> RESOLVE["Determine API Type<br>(module or objc)"]
    RESOLVE --> MATCHES["Find Matching Functions"]
    MATCHES --> UNIQUE["Remove Duplicates"]
    UNIQUE --> STALKFUNC["Call stalkFunction()<br>for Each Target"]
    
    STALKFUNC --> INTERCEPT["Intercept Target Function"]
    INTERCEPT --> CHECK["Check if Already Stalking"]
    CHECK --> ACTIVATE["Activate Stalker<br>on Function Entry"]
    ACTIVATE --> EVENTS["Configure Event Tracking<br>(CALL instructions)"]
    EVENTS --> SUMMARY["Process Call Summary"]
    SUMMARY --> DEACTIVATE["Deactivate Stalker<br>on Function Exit"]
```

### Key Components

The script consists of three main functions:

1. `stalk(pattern)`: Takes a search pattern and finds matching functions to stalk
2. `uniqBy(array, key)`: Utility function to remove duplicates from the results
3. `stalkFunction(impl, name)`: The core function that implements the stalking logic

When activated, the script follows function execution and records all function calls made during that execution. The results are presented as a summary showing which functions were called and how many times.

The script uses a flag system to ensure that stalking is only active for one function at a time, preventing recursion issues.

Sources: [ios-snippets/raptor_frida_ios_stalker.js:19-123]()

## Usage Examples

The iOS snippets are designed to be used with Frida's command-line tools. Here are typical usage patterns for these scripts:

| Script | Usage Command | Notes |
|--------|---------------|-------|
| TouchID Bypass | `frida -U -f com.xxx.yyy -l raptor_frida_ios_touchid.js --no-pause` | Tap "Cancel" in TouchID popup after execution |
| Function Stalking | `frida -U -f com.xxx.yyy -l raptor_frida_ios_stalker.js --no-pause` | Requires modifying the script to target specific functions |

To use the TouchID bypass script effectively, you need to:
1. Identify the target application's bundle identifier
2. Run the script before triggering the TouchID prompt in the application
3. Tap "Cancel" when the TouchID prompt appears
4. Observe that the application proceeds as if authentication was successful

For the function stalking script, you need to:
1. Uncomment or modify the example patterns at the end of the script to specify functions to stalk
2. Launch the script against your target application
3. Trigger the functionality that would call your target functions
4. Review the call summary output showing all functions called during execution

Sources: [ios-snippets/raptor_frida_ios_touchid.js:15-17](), [ios-snippets/raptor_frida_ios_stalker.js:15-17]()

## Understanding the Snippet Structure

All iOS snippets in the repository follow a common structure and coding pattern:

```mermaid
flowchart TD
    HEADER["Script Header<br>Copyright & Purpose"]
    CHECK["ObjC.available Check"]
    IMPLEMENTATION["Script-specific Implementation"]
    ERROR["Error Handling"]
    
    HEADER --> CHECK
    CHECK -->|"ObjC Available"| IMPLEMENTATION
    CHECK -->|"ObjC Not Available"| ERROR
```

This structure ensures that:
1. Each script begins with clear attribution and purpose information
2. Scripts verify the Objective-C runtime is available before attempting to execute
3. Script-specific implementation uses consistent patterns for hooking and interception
4. Scripts provide appropriate error handling when requirements aren't met

The consistent structure makes it easier to understand and modify the snippets for specific use cases.

Sources: [ios-snippets/raptor_frida_ios_touchid.js:1-18](), [ios-snippets/raptor_frida_ios_touchid.js:44-46](), [ios-snippets/raptor_frida_ios_stalker.js:1-17](), [ios-snippets/raptor_frida_ios_stalker.js:121-123]()

## Relationship to Core Functionality

The iOS snippets complement the core tracing functionality provided by `raptor_frida_ios_trace.js` and `raptor_frida_ios_enum.js`. While the core scripts offer comprehensive tracing and enumeration capabilities, the snippets provide more targeted solutions for specific scenarios.

```mermaid
graph TB
    subgraph "Core iOS Functionality"
        TRACE["raptor_frida_ios_trace.js<br>Comprehensive Method Tracing"]
        ENUM["raptor_frida_ios_enum.js<br>Class & Method Enumeration"]
    end
    
    subgraph "iOS Snippets"
        TOUCHID["TouchID Bypass"]
        STALKER["Function Stalking"]
        OTHER["Other Specialized Scripts"]
    end
    
    TRACE -->|"Provides foundation for"| SNIPPETS["All Snippets"]
    ENUM -->|"Helps identify targets for"| SNIPPETS
    
    SNIPPETS --- TOUCHID
    SNIPPETS --- STALKER
    SNIPPETS --- OTHER
```

This layered approach allows users to:
1. Start with enumeration to identify classes and methods of interest
2. Use the core tracing functionality to understand general application behavior
3. Apply specialized snippets to address specific security controls or analysis needs

Sources: [README.md:20-23]()

## Conclusion

The iOS snippets in the frida-scripts repository provide valuable, specialized tools for iOS application analysis. From bypassing security controls to enabling detailed function tracing, these scripts help security researchers overcome common challenges encountered during iOS app assessments.

The modular design of these snippets allows them to be used independently or in combination with the core tracing functionality, providing a flexible and powerful toolkit for dynamic analysis of iOS applications.

For security bypasses specifically focused on jailbreak detection and other protection mechanisms, refer to [iOS Security Bypasses](#3.1).

---

# Page: iOS Security Bypasses

# iOS Security Bypasses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios-snippets/raptor_frida_ios_bypass1.js](ios-snippets/raptor_frida_ios_bypass1.js)
- [ios-snippets/raptor_frida_ios_bypass2.js](ios-snippets/raptor_frida_ios_bypass2.js)
- [ios-snippets/raptor_frida_ios_touchid.js](ios-snippets/raptor_frida_ios_touchid.js)

</details>



## Purpose and Scope

This document details the Frida scripts provided in the repository for bypassing various iOS security mechanisms. These scripts demonstrate how security researchers can use Frida to circumvent common iOS application security controls including TouchID/Face ID authentication, jailbreak detection, and SSL certificate pinning. For information about general iOS low-level analysis techniques, see [iOS Low-Level Analysis](#3.2), and for debugging utilities, see [iOS Debugging Utilities](#3.3).

## Overview of iOS Security Bypass Techniques

The repository contains three primary iOS security bypass scripts that target different protection mechanisms commonly implemented in iOS applications:

```mermaid
flowchart TD
    subgraph "iOS Security Bypasses"
        direction TB
        TOUCHID["TouchID/Face ID Bypass
        (LAContext evaluatePolicy)"]
        
        JAILBREAK["Jailbreak Detection Bypass
        (isJailbroken method)"]
        
        SSL["SSL Pinning Bypass
        (Certificate Validation)"]
    end
    
    APP["iOS Application"] --> SECURITY["Security Controls"]
    SECURITY --> AUTH["Authentication"]
    SECURITY --> INTEGRITY["App Integrity"]
    SECURITY --> COMM["Secure Communication"]
    
    FRIDA["Frida Instrumentation"] -.->|Hooks| TOUCHID
    FRIDA -.->|Hooks| JAILBREAK
    FRIDA -.->|Hooks| SSL
    
    TOUCHID -.->|Bypasses| AUTH
    JAILBREAK -.->|Bypasses| INTEGRITY
    SSL -.->|Bypasses| COMM
```

Sources: [ios-snippets/raptor_frida_ios_touchid.js](), [ios-snippets/raptor_frida_ios_bypass1.js](), [ios-snippets/raptor_frida_ios_bypass2.js]()

## TouchID/Face ID Authentication Bypass

### Description

This script bypasses iOS biometric authentication by hooking into the LocalAuthentication framework. It intercepts the authentication callback and forces it to always return a successful result, regardless of whether the biometric check actually succeeded.

### Implementation Details

The script hooks the `evaluatePolicy:localizedReason:reply:` method of the `LAContext` class, which is the core API for biometric authentication in iOS. When this method is called, the script modifies the reply callback to always return success (`YES`/`true`), effectively bypassing any biometric verification.

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant LA as "LAContext"
    participant Hook as "Frida Hook"
    participant System as "iOS Biometrics"
    
    App->>LA: "evaluatePolicy:localizedReason:reply:"
    LA->>Hook: "Intercepted call"
    Hook->>System: "Forward authentication request"
    Note over Hook,System: User can press "Cancel" in Touch ID popup
    Hook->>LA: "Modify reply callback"
    LA->>App: "Authentication successful (always)"
```

Sources: [ios-snippets/raptor_frida_ios_touchid.js:20-46]()

### Key Code Components

The TouchID bypass script targets the following components:

| Component | Description |
|-----------|-------------|
| `LAContext` | Core class of LocalAuthentication framework |
| `evaluatePolicy:localizedReason:reply:` | Method that triggers biometric verification |
| `ObjC.Block` | Frida API to intercept and modify callback blocks |

The hook implementation is located in [ios-snippets/raptor_frida_ios_touchid.js:30-42](), where it attaches to the method implementation and modifies the reply block to always return success (`1` for `YES`).

### Usage Instructions

1. Launch the target application with Frida using the following command:
   ```
   frida -U -f com.target.app -l raptor_frida_ios_touchid.js --no-pause
   ```

2. When the TouchID/Face ID prompt appears in the app, tap "Cancel".

3. Despite cancellation, the application will process as if authentication succeeded.

Sources: [ios-snippets/raptor_frida_ios_touchid.js:15-18]()

## Jailbreak Detection Bypass

### Description

Many iOS applications implement jailbreak detection to prevent execution on compromised devices. This script demonstrates how to bypass such detection by intercepting and modifying the return value of jailbreak check methods.

### Implementation Details

The script uses Frida's `onLeave` interceptor to modify the return value of the `isJailbroken` method, replacing it with a string value of "false" to indicate the device is not jailbroken, regardless of its actual state.

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant JB as "JailbreakChecks"
    participant Hook as "Frida Hook"
    
    App->>JB: "isJailbroken call"
    JB->>JB: "Perform jailbreak checks"
    JB-->>Hook: "Method returns (true/false)"
    Hook->>Hook: "Replace return value with 'false'"
    Hook-->>App: "App receives 'false' (not jailbroken)"
    App->>App: "Continue execution normally"
```

Sources: [ios-snippets/raptor_frida_ios_bypass2.js:21-40]()

### Key Code Components

The jailbreak detection bypass targets these components:

| Component | Description |
|-----------|-------------|
| `JailbreakChecks` | Application-specific class with jailbreak detection |
| `isJailbroken` | Method that returns jailbreak status |
| `Interceptor.attach` | Frida API to hook methods |
| `onLeave` handler | Captures and modifies return values |

The script reads the original return value, logs it, and then replaces it with the string "false" to bypass detection as shown in [ios-snippets/raptor_frida_ios_bypass2.js:27-39]().

### Usage Instructions

1. Launch the target application with Frida using:
   ```
   frida -U -f com.target.app -l raptor_frida_ios_bypass2.js --no-pause
   ```

2. The script will automatically intercept jailbreak detection calls and force them to return "false".

Sources: [ios-snippets/raptor_frida_ios_bypass2.js:15-17]()

## SSL Pinning Bypass

### Description

SSL certificate pinning is a security technique used by applications to prevent man-in-the-middle attacks by validating server certificates against known, trusted certificates. This script demonstrates how to bypass SSL pinning by reimplementing certificate validation methods.

### Implementation Details

The script uses Frida's `ObjC.implement` to completely replace the implementation of the `getID:` method in the `CertPinning` class. Instead of performing actual certificate validation, it returns a hardcoded certificate ID that the application considers valid.

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant CP as "CertPinning"
    participant Hook as "Frida Hook"
    
    App->>CP: "getID: request"
    CP->>Hook: "Original implementation replaced"
    Note over Hook: Implementation completely substituted
    Hook->>Hook: "Create hardcoded certificate ID"
    Hook-->>App: "Return valid certificate ID"
    App->>App: "SSL validation passes"
```

Sources: [ios-snippets/raptor_frida_ios_bypass1.js:21-32]()

### Key Code Components

| Component | Description |
|-----------|-------------|
| `CertPinning` | Application-specific class for certificate validation |
| `getID:` | Method that returns certificate identifier |
| `ObjC.implement` | Frida API to replace method implementations |
| `NSString.stringWithString_` | Creates a new string with hardcoded certificate ID |

The script completely reimplements the `getID:` method to return a hardcoded certificate ID as shown in [ios-snippets/raptor_frida_ios_bypass1.js:27-32]().

### Usage Instructions

1. Launch the target application with Frida:
   ```
   frida -U -f com.target.app -l raptor_frida_ios_bypass1.js --no-pause
   ```

2. All SSL certificate validations will pass, allowing for inspection of encrypted traffic with a proxy like Burp Suite or Charles.

Sources: [ios-snippets/raptor_frida_ios_bypass1.js:15-17]()

## Techniques Comparison

The following table compares the different bypass techniques used in the scripts:

| Security Feature | Bypass Method | Technical Approach | Script File |
|------------------|---------------|-------------------|-------------|
| TouchID/Face ID | Callback Modification | Hooks authentication reply callback to always return success | raptor_frida_ios_touchid.js |
| Jailbreak Detection | Return Value Modification | Intercepts method exit and changes return value | raptor_frida_ios_bypass2.js |
| SSL Pinning | Method Reimplementation | Completely replaces method implementation with custom code | raptor_frida_ios_bypass1.js |

```mermaid
flowchart LR
    subgraph "iOS Security Bypass Implementation Techniques"
        direction TB
        CALLBACK["Callback Modification
        (TouchID Bypass)"]
        
        RETVAL["Return Value Modification
        (Jailbreak Detection Bypass)"]
        
        REIMPL["Method Reimplementation
        (SSL Pinning Bypass)"]
    end
    
    CALLBACK -->|Uses| OBJC_BLOCK["ObjC.Block
    Intercepts completion handler"]
    
    RETVAL -->|Uses| ON_LEAVE["Interceptor.attach with onLeave
    Modifies return value"]
    
    REIMPL -->|Uses| IMPLEMENT["ObjC.implement
    Replaces entire method"]
```

Sources: [ios-snippets/raptor_frida_ios_touchid.js](), [ios-snippets/raptor_frida_ios_bypass1.js](), [ios-snippets/raptor_frida_ios_bypass2.js]()

## Security Considerations

While these scripts are powerful tools for security research and penetration testing, they should be used responsibly and ethically. Some important considerations:

1. **Legal compliance**: Only use these scripts on applications you own or have permission to test.
2. **Testing limitations**: These bypasses may not work on all applications, as some implement multiple layers of protection.
3. **iOS version compatibility**: Scripts may need adjustments for different iOS versions as APIs evolve.
4. **Detection evasion**: Some applications employ anti-tampering techniques that could detect Frida instrumentation.

## Conclusion

The iOS security bypass scripts in this repository demonstrate how Frida can be used to circumvent common iOS application security controls. They serve as valuable educational resources for understanding mobile application security mechanisms and potential weaknesses. For more advanced iOS analysis techniques, refer to [iOS Low-Level Analysis](#3.2) and [iOS Debugging Utilities](#3.3).

---

# Page: iOS Low-Level Analysis

# iOS Low-Level Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios-snippets/raptor_frida_ios_lowlevel1.js](ios-snippets/raptor_frida_ios_lowlevel1.js)
- [ios-snippets/raptor_frida_ios_lowlevel2.js](ios-snippets/raptor_frida_ios_lowlevel2.js)
- [ios-snippets/raptor_frida_ios_stalker.js](ios-snippets/raptor_frida_ios_stalker.js)

</details>



## Purpose and Scope

This page documents the low-level analysis capabilities provided by the Frida scripts in this repository for iOS applications. These scripts enable deep inspection of iOS application internals, focusing on function execution stalking, system call interception, and cryptographic operation monitoring. For iOS security bypasses, see [iOS Security Bypasses](#3.1), and for iOS debugging utilities, see [iOS Debugging Utilities](#3.3).

## Function Execution Stalking

The function stalking mechanism provides detailed visibility into function execution paths, tracking which functions are called within a target function or method. This is particularly useful for understanding complex control flows without having to manually trace through disassembly.

```mermaid
flowchart TD
    subgraph "Function Stalking Process"
        A["stalk() Function"] --> B["Resolve Target by Pattern"]
        B --> C["Interceptor.attach() to Target"]
        C --> D["Stalker.follow() on Entry"]
        D --> E["Call Summary Collection"]
        E --> F["Stalker.unfollow() on Exit"]
    end

    subgraph "Components"
        G["ApiResolver"] --> B
        H["Interceptor API"] --> C
        I["Stalker API"] --> D
        I --> F
        J["DebugSymbol API"] --> E
    end
```

Sources: [ios-snippets/raptor_frida_ios_stalker.js:22-109]()

### Key Components

The stalking functionality consists of the following core components:

| Component | Function | Description |
|-----------|----------|-------------|
| `stalk(pattern)` | Entry point | Accepts an API resolver pattern to identify target functions |
| `stalkFunction(impl, name)` | Core stalker | Attaches to target function and enables the Stalker |
| `Stalker.follow()` | Execution tracking | Follows execution and collects call summaries |
| `onCallSummary` | Result processing | Prints called functions with symbol information |

When using the stalker, you define a pattern to target specific functions:

- Module functions: `"exports:libSystem.B.dylib!open"`
- Objective-C methods: `"-[OWSMessageSender attemptToSendMessage*]"`

Sources: [ios-snippets/raptor_frida_ios_stalker.js:111-123]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Stalker as "Stalker Module"
    participant Target as "Target Function"
    participant Frida as "Frida Runtime"
    
    User->>Stalker: stalk("pattern")
    Stalker->>Frida: ApiResolver.enumerateMatchesSync()
    Frida-->>Stalker: matching functions
    Stalker->>Target: Interceptor.attach()
    
    note over Target: Function called
    Target->>Stalker: onEnter callback
    Stalker->>Frida: Stalker.follow()
    
    note over Target: Function executes
    Target->>+Frida: Calls other functions
    Frida-->>-Stalker: onCallSummary callback
    Stalker->>User: Log called functions
    
    note over Target: Function returns
    Target->>Stalker: onLeave callback
    Stalker->>Frida: Stalker.unfollow()
```

Sources: [ios-snippets/raptor_frida_ios_stalker.js:46-109]()

## System Call Interception

This component allows for intercepting low-level system calls, particularly file operations, to understand how applications interact with the file system. It provides backtrace information to reveal the call stack leading to the system call.

```mermaid
flowchart LR
    subgraph "System Call Interception"
        A["libSystem.B.dylib"] -->|"open() function"| B["Interceptor"]
        B --> C["Filter by filename"]
        C -->|"if match"| D["Generate Backtrace"]
        D --> E["Display Call Stack"]
    end
```

Sources: [ios-snippets/raptor_frida_ios_lowlevel2.js:21-42]()

### Implementation Details

The script hooks the `open` system call which is used for file operations:

```javascript
Interceptor.attach(Module.findExportByName("libSystem.B.dylib", "open"), {
    // Interception logic
});
```

Key features include:

1. Filtering capabilities to focus on specific files
   - Inclusion list: `if (filename.indexOf("my.interesting.file") != -1)`
   - Exclusion list: `if (filename.indexOf("Bundle") == -1 && filename.indexOf("Cache") == -1)`

2. Backtrace generation with symbol resolution:
   ```javascript
   Thread.backtrace(this.context, Backtracer.ACCURATE)
         .map(DebugSymbol.fromAddress).join("\n")
   ```

Sources: [ios-snippets/raptor_frida_ios_lowlevel2.js:23-41]()

## Cryptographic Operation Monitoring

The cryptographic monitoring functionality allows for intercepting and inspecting cryptographic operations performed by iOS applications. This is crucial for analyzing how apps implement encryption and identifying potential security issues.

```mermaid
flowchart TB
    subgraph "Crypto Monitoring Flow"
        A["CCCrypt Function"] --> B["Interceptor.attach()"]
        B --> C["Capture Parameters on Entry"]
        C --> D["Extract Key"]
        C --> E["Extract Input Data"]
        F["Function Execution"] --> G["Capture Results on Exit"]
        G --> H["Extract Output Data"]
    end
```

Sources: [ios-snippets/raptor_frida_ios_lowlevel1.js:21-55]()

### Implementation Details

The script intercepts the `CCCrypt` function from iOS's CommonCrypto framework:

```javascript
Interceptor.attach(Module.findExportByName("libSystem.B.dylib", "CCCrypt"), {
    // Interception logic
});
```

The implementation captures and displays:

1. **Encryption key** - Extracted from the third parameter
2. **Input data** - The plaintext or ciphertext being processed
3. **Output data** - The result of the cryptographic operation

The script uses the `hexdump()` function to display binary data in a readable format, making it easier to analyze cryptographic operations.

Sources: [ios-snippets/raptor_frida_ios_lowlevel1.js:25-53]()

## Integration with Frida's Core APIs

The low-level analysis scripts leverage multiple Frida APIs to achieve their functionality:

```mermaid
flowchart LR
    subgraph "Frida Core APIs"
        A["Module API"] -->|"findExportByName()"| G["Low-Level Functions"]
        B["Interceptor API"] -->|"attach()"| G
        C["Memory API"] -->|"readCString()"| G
        D["DebugSymbol API"] -->|"fromAddress()"| G
        E["Thread API"] -->|"backtrace()"| G
        F["Stalker API"] -->|"follow()/unfollow()"| G
    end
    
    subgraph "Analysis Scripts"
        G --> H["Function Stalker"]
        G --> I["System Call Interceptor"]
        G --> J["Crypto Monitor"]
    end
```

Sources: [ios-snippets/raptor_frida_ios_stalker.js:20-109](), [ios-snippets/raptor_frida_ios_lowlevel1.js:23-55](), [ios-snippets/raptor_frida_ios_lowlevel2.js:23-41]()

## Usage Scenarios and Examples

### When to Use Each Technique

| Technique | Use Cases | Example Script |
|-----------|-----------|----------------|
| Function Stalking | - Analyzing execution paths<br>- Identifying hidden function calls<br>- Understanding complex app logic | [ios-snippets/raptor_frida_ios_stalker.js]() |
| System Call Interception | - Monitoring file access<br>- Detecting sensitive file operations<br>- Understanding data persistence | [ios-snippets/raptor_frida_ios_lowlevel2.js]() |
| Crypto Monitoring | - Extracting encryption keys<br>- Analyzing crypto implementations<br>- Identifying insecure crypto usage | [ios-snippets/raptor_frida_ios_lowlevel1.js]() |

### Sample Analysis Workflow

```mermaid
flowchart TD
    A["Initial Analysis"] --> B["Enumerate Classes & Methods"]
    B --> C["Identify Interesting Functions"]
    C --> D["Apply Low-Level Analysis"]
    
    subgraph "Low-Level Analysis"
        D --> E["Stalk Functions for Execution Path"]
        D --> F["Intercept System Calls"]
        D --> G["Monitor Cryptographic Operations"]
    end
    
    E --> H["Generate Call Graphs"]
    F --> I["Map File Access Patterns"]
    G --> J["Extract Cryptographic Keys"]
    
    H --> K["Comprehensive Application Understanding"]
    I --> K
    J --> K
```

Sources: [ios-snippets/raptor_frida_ios_stalker.js](), [ios-snippets/raptor_frida_ios_lowlevel1.js](), [ios-snippets/raptor_frida_ios_lowlevel2.js]()

## Usage Examples

### Function Stalking

To stalk an Objective-C method:

```javascript
// Stalk a specific method
stalk("-[OWSMessageSender attemptToSendMessage*]");

// Stalk all methods of a class
stalk("*[OWSMessageSender *]");

// Stalk a system function
stalk("exports:libSystem.B.dylib!open");
```

Sources: [ios-snippets/raptor_frida_ios_stalker.js:112-120]()

### System Call Interception

For filtering specific files in system call interception:

```javascript
// Inclusion filter (target specific files)
if (filename.indexOf("my.interesting.file") != -1)
    this.flag = 1;

// Exclusion filter (ignore common noise)
if (filename.indexOf("Bundle") == -1 && filename.indexOf("Cache") == -1)
    this.flag = 1;
```

Sources: [ios-snippets/raptor_frida_ios_lowlevel2.js:31-33]()

## Conclusion

The low-level analysis scripts provide powerful capabilities for iOS application analysis, enabling researchers to:

1. Track execution flows with the stalker functionality
2. Monitor system calls to understand file interactions
3. Intercept and analyze cryptographic operations

These tools form a crucial part of the overall iOS analysis toolkit and complement the tracing and enumeration functionality provided by the core scripts of this repository.

---

# Page: iOS Debugging Utilities

# iOS Debugging Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios-snippets/raptor_frida_ios_autoIntercept.js](ios-snippets/raptor_frida_ios_autoIntercept.js)
- [ios-snippets/raptor_frida_ios_call.js](ios-snippets/raptor_frida_ios_call.js)
- [ios-snippets/raptor_frida_ios_debug.js](ios-snippets/raptor_frida_ios_debug.js)

</details>



This page documents the debugging utilities available in the frida-scripts repository for iOS applications. These utilities enable security researchers and reverse engineers to intercept method calls, inspect arguments, analyze return values, and call methods with custom parameters during dynamic analysis of iOS applications.

For information about iOS security bypasses, see [iOS Security Bypasses](#3.1). For information about low-level iOS analysis, see [iOS Low-Level Analysis](#3.2).

## Overview of iOS Debugging Utilities

The repository provides three main debugging utilities for iOS applications:

1. **Method Debugging** - Intercept specific methods to analyze their arguments and return values
2. **Method Calling** - Call Objective-C methods with custom parameters
3. **Automated Interception** - Automatically intercept methods with minimal configuration

These utilities leverage Frida's instrumentation capabilities to provide runtime insights into iOS application behavior without modifying the original application code.

## Method Debugging

The method debugging utility enables you to intercept specific Objective-C methods, examine their arguments, and analyze return values during runtime execution.

### Method Debugging Process

```mermaid
sequenceDiagram
    participant "Application" as app
    participant "Frida Script" as frida
    participant "Target Method" as method
    
    Note over frida: "1. Identify target method"
    frida->>method: "2. Attach interceptor"
    
    app->>method: "3. Call method"
    method->>frida: "4. onEnter hook triggered"
    Note over frida: "5. Examine arguments"
    method->>frida: "6. onLeave hook triggered" 
    Note over frida: "7. Examine return value"
    method->>app: "8. Return result"
```

The `raptor_frida_ios_debug.js` script provides a simple template for debugging specific methods. It demonstrates intercepting a method from the `KeychainManager` class by:

1. Obtaining a reference to the target method
2. Attaching an interceptor to the method implementation
3. Defining logic for when the method is entered (to examine arguments)
4. Defining logic for when the method returns (to examine return values)

### Implementation Details

The script uses Frida's `Interceptor.attach()` function to hook into a method's implementation and define callbacks for when the method is entered and exited:

[ios-snippets/raptor_frida_ios_debug.js:23-69]()

This approach allows for selective debugging by setting a flag based on specific conditions. The example above shows how to:

- Analyze argument types and values
- Examine return value types and values
- Selectively debug specific method calls

Sources: ios-snippets/raptor_frida_ios_debug.js

## Method Calling

The method calling utility allows you to dynamically invoke Objective-C methods with custom parameters. This is particularly useful for testing API behavior or validating security controls.

### Method Calling Process

```mermaid
flowchart TD
    A["1. Define Target Method"] --> B["2. Create Argument Objects"]
    B --> C["3. Call Method with Arguments"]
    C --> D["4. Intercept Call to Validate"]
    D --> E["5. Analyze Return Value"]
    
    subgraph "Arguments Construction"
        F["Create NSString Objects"]
        G["Create NSMutableArray"]
        H["Add Objects to Array"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> C
```

The `raptor_frida_ios_call.js` script demonstrates how to call an Objective-C method with arbitrary parameters by:

1. Building argument objects (strings, arrays, etc.)
2. Properly calling the target method
3. Optionally intercepting the method call to validate arguments and return values

### Implementation Details

The script shows how to construct various argument types and call a method:

[ios-snippets/raptor_frida_ios_call.js:56-76]()

It also demonstrates how to intercept the method to observe its behavior:

[ios-snippets/raptor_frida_ios_call.js:23-54]()

This approach allows you to:
- Test methods with specific inputs
- Validate security controls
- Explore API behavior

Sources: ios-snippets/raptor_frida_ios_call.js

## Automated Interception

The automated interception utility provides a more generalized approach to method interception, simplifying the process of hooking and analyzing multiple methods.

### Automated Interception Architecture

```mermaid
classDiagram
    class autoIntercept {
        +intercept(target)
        -parse method signature
        -attach interceptor
        -handle arguments
        -handle return value
    }
    
    class printType {
        +print(description, arg)
    }
    
    class printValue {
        +print(description, arg)
    }
    
    autoIntercept --> printType: uses
    autoIntercept --> printValue: uses
```

The `raptor_frida_ios_autoIntercept.js` script provides a more sophisticated approach to method interception with:

1. Helper functions for printing argument and return value types/values
2. A main interceptor function that parses method signatures
3. Support for different method types and argument counts

### Implementation Details

The script includes helper functions for printing types and values:

[ios-snippets/raptor_frida_ios_autoIntercept.js:19-39]()

The main `autoIntercept` function handles method signature parsing and interception:

[ios-snippets/raptor_frida_ios_autoIntercept.js:42-86]()

This automated approach enables:
- More efficient debugging of multiple methods
- Consistent output format for method arguments and return values
- Support for various method signatures

Sources: ios-snippets/raptor_frida_ios_autoIntercept.js

## Method Interception Comparison

The following table compares the three debugging utilities:

| Feature | Method Debugging | Method Calling | Automated Interception |
|---------|------------------|----------------|------------------------|
| **Purpose** | Debug specific methods | Call methods with custom args | Simplify method interception |
| **Flexibility** | Medium | High | High |
| **Ease of Use** | Medium | Medium | High |
| **Use Case** | Targeted debugging | API testing | Multiple method analysis |
| **Implementation** | `raptor_frida_ios_debug.js` | `raptor_frida_ios_call.js` | `raptor_frida_ios_autoIntercept.js` |

## Integration with Frida Workflow

The following diagram illustrates how these debugging utilities integrate with the overall Frida instrumentation workflow:

```mermaid
flowchart LR
    A["iOS Application"] --> B["Frida Runtime"]
    
    subgraph "iOS Debugging Utilities"
        C["Method Debugging"]
        D["Method Calling"]
        E["Automated Interception"]
    end
    
    B --> C
    B --> D
    B --> E
    
    C --> F["Method Arguments Analysis"]
    C --> G["Return Value Analysis"]
    
    D --> H["Custom Method Invocation"]
    D --> I["API Testing"]
    
    E --> J["Multiple Method Analysis"]
    E --> K["Consistent Output Format"]
```

Sources: ios-snippets/raptor_frida_ios_debug.js, ios-snippets/raptor_frida_ios_call.js, ios-snippets/raptor_frida_ios_autoIntercept.js

## Usage Examples

### Debugging a Keychain Manager Method

```javascript
// Target the readKey method
var oldImpl = ObjC.classes.KeychainManager["+ readKey:"];

// Attach interceptor
Interceptor.attach(oldImpl.implementation, {
    onEnter: function(args) {
        // Examine arguments
        var obj = ObjC.Object(args[2]);
        console.log("Key:", obj.toString());
    },
    onLeave: function(retval) {
        // Examine return value
        var obj = ObjC.Object(retval);
        console.log("Value:", obj.toString());
    }
});
```

### Calling a Method with Custom Parameters

```javascript
// Build string argument
var arg1 = ObjC.classes.NSString.stringWithString_("test_key");

// Call the target method
var result = ObjC.classes.KeychainManager.readKey_(arg1);
console.log(result.toString());
```

### Using Automated Interception

```javascript
// Automatically intercept a method
autoIntercept("-[KeychainManager storeKey:value:]");
```

Sources: ios-snippets/raptor_frida_ios_debug.js, ios-snippets/raptor_frida_ios_call.js, ios-snippets/raptor_frida_ios_autoIntercept.js

## Conclusion

The iOS debugging utilities provided in the frida-scripts repository offer powerful tools for security researchers and reverse engineers to analyze iOS application behavior at runtime. By intercepting methods, examining arguments and return values, and dynamically calling methods with custom parameters, these utilities enable comprehensive dynamic analysis without modifying the original application code.

---

# Page: Android Snippets

# Android Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android-snippets/raptor_frida_android_bypass.js](android-snippets/raptor_frida_android_bypass.js)

</details>



## Purpose

This document introduces the Android-specific Frida script snippets from the frida-scripts repository. These scripts provide specialized functionality for dynamic analysis and instrumentation of Android applications, complementing the core tracing and enumeration capabilities provided by the main scripts. For information about the core Android functionality, see [Core Functionality](#2) and specifically [Android Tracing](#2.2).

The Android snippets are designed for targeted use cases in mobile application security assessments, including security bypasses, debugging utilities, and specialized analysis tools.

## Android Snippets Overview

```mermaid
graph TD
    subgraph "Android Snippets"
        ROOT_BYPASS["Root Detection Bypass (android_bypass.js)"]
        DEBUG["Debug Utilities (android_debug.js)"]
        FIND_CLASS["Class Finding (android_findClass1/2.js)"]
        LOWLEVEL["Low-level Analysis (android_lowlevel.js)"]
    end
    
    subgraph "Integration Points"
        JAVA_LAYER["Java Application Layer"]
        NATIVE_LAYER["Native Code Layer"]
    end
    
    ROOT_BYPASS -->|"Hooks into"| JAVA_LAYER
    DEBUG -->|"Monitors"| JAVA_LAYER
    DEBUG -->|"Inspects"| NATIVE_LAYER
    FIND_CLASS -->|"Explores"| JAVA_LAYER
    LOWLEVEL -->|"Analyzes"| NATIVE_LAYER
```

Sources: README.md

## Script Categories

Android snippets are organized into several functional categories, each addressing specific needs during Android application analysis:

### Security Bypass Scripts

These scripts circumvent security mechanisms implemented in Android applications. The primary example is the root detection bypass script:

#### Root Detection Bypass

The `raptor_frida_android_bypass.js` script demonstrates how to bypass root detection mechanisms in Android applications. Root detection is a common security measure in sensitive applications to prevent execution on rooted devices.

The script works by:
1. Using `setTimeout` to ensure the Java VM is ready
2. Using `Java.perform()` to interact with Java layer
3. Hooking a target class (e.g., `com.target.utils.RootCheck`)
4. Overriding the `isRooted()` method to always return `false`

```mermaid
sequenceDiagram
    participant F as "Frida Engine"
    participant H as "Hook (raptor_frida_android_bypass.js)"
    participant A as "Android App"
    participant R as "RootCheck.isRooted()"
    
    F->>H: Load script
    H->>A: Attach to application
    H->>R: Override isRooted() method
    A->>R: Check if device is rooted
    R->>H: Original result (true/false)
    H->>R: Force return false
    R->>A: Return modified result (false)
    A->>A: Continue execution (no root detected)
```

Sources: android-snippets/raptor_frida_android_bypass.js

#### Implementation Details

The root bypass script shows a common pattern used in Android security bypasses:

```
setTimeout(function() { // avoid java.lang.ClassNotFoundException
    Java.perform(function() {
        // Hook target class
        var hook = Java.use("com.target.utils.RootCheck");
        
        // Override method
        hook.isRooted.overload().implementation = function() {
            // Call original method
            var retval = this.isRooted.overload().call(this);
            console.log("old ret value: " + retval);
            
            // Return false regardless of actual result
            return false;
        }
    });   
}, 0);
```

This pattern can be adapted for other security bypasses by:
1. Identifying the correct class/method to hook
2. Understanding what return value needs to be modified
3. Implementing the appropriate hook

Sources: [android-snippets/raptor_frida_android_bypass.js:19-43]()

### Debug and Analysis Utilities

The repository includes several scripts for debugging and analyzing Android applications:

#### Debug Utilities

The debug utilities provide functionality for:
- Logging method calls and parameters
- Inspecting object properties
- Monitoring specific events
- Facilitating runtime manipulation

#### Class Finding Utilities

Class finding scripts help identify classes of interest within the application, which is useful for:
- Locating security-relevant components
- Understanding application architecture
- Finding entry points for analysis
- Identifying potential vulnerabilities

#### Low-Level Analysis

Low-level analysis scripts focus on the native layer of Android applications:
- Native library loading and function calls
- JNI (Java Native Interface) interactions
- System call monitoring
- Memory operations

These scripts help identify vulnerabilities in native code or understand how the application interacts with the device at a lower level.

## Common Usage Patterns

The Android snippets follow common usage patterns for Frida instrumentation:

| Component | Description |
|-----------|-------------|
| `setTimeout()` | Delays execution to ensure Java VM initialization |
| `Java.perform()` | Manages interaction with the Java layer |
| `Java.use()` | Creates JavaScript wrapper for Java classes |
| Method overrides | Intercepts method calls for inspection or modification |
| Console logging | Provides visibility into execution and data |
| Method overloading | Handles different method signatures via `.overload()` |

### Usage Examples

```mermaid
flowchart TD
    subgraph "Android Snippets Workflow"
        A["1. Start Application with Frida"]
        B["2. Identify Target Classes/Methods"]
        C["3. Apply Appropriate Script"]
        D["4. Observe/Modify Behavior"]
        
        A --> B
        B --> C
        C --> D
        D -->|"Refine targets"| B
    end
    
    subgraph "Example Commands"
        CMD1["frida -U -f com.target.app -l android-snippets/raptor_frida_android_bypass.js --no-pause"]
        CMD2["frida -U -f com.target.app -l android-snippets/raptor_frida_android_findClass.js --no-pause"]
    end
    
    C --> CMD1
    C --> CMD2
```

Sources: [android-snippets/raptor_frida_android_bypass.js:15-17](), README.md

## Integration with Core Functionality

The Android snippets complement the core functionality provided by the main scripts in the repository:

```mermaid
graph TD
    subgraph "Core Scripts"
        TRACE["raptor_frida_android_trace.js"]
        ENUM["raptor_frida_android_enum.js"]
    end
    
    subgraph "Android Snippets"
        BYPASS["Root Detection Bypass"]
        DEBUG["Debug Utilities"]
        FIND["Class Finding"]
        LOW["Low-level Analysis"]
    end
    
    ENUM -->|"Discovers classes for"| BYPASS
    ENUM -->|"Identifies targets for"| DEBUG
    ENUM -->|"Provides input to"| FIND
    TRACE -->|"Complements"| LOW
    
    BYPASS -->|"Enables deeper analysis with"| TRACE
    FIND -->|"Feeds targets to"| TRACE
```

The typical workflow involves:
1. Using `raptor_frida_android_enum.js` to discover classes and methods
2. Using `raptor_frida_android_trace.js` to trace method calls
3. Using specific Android snippets to address particular challenges

Sources: README.md

## Extension and Customization

The Android snippets are designed to be modular and extensible, serving as building blocks for more complex instrumentation. The common pattern follows this structure:

1. Setup phase with `setTimeout` and `Java.perform()`
2. Class hooking with `Java.use()`
3. Method overriding with `.implementation = function() {...}`
4. Optional original method call with `.call(this)`
5. Return value modification as needed

This pattern can be adapted for various scenarios, including:
- Security bypass for SSL pinning
- Monitoring cryptographic operations
- Intercepting network requests
- Analyzing data storage operations

## Conclusion

The Android snippets in the frida-scripts repository provide specialized tools for dynamic analysis of Android applications. They serve as practical examples that can be adapted for various reverse engineering and security assessment tasks.

For more detailed information about specific categories of Android snippets, see:
- [Android Security Bypasses](#4.1)
- [Android Analysis Utilities](#4.2)

Sources: README.md, [android-snippets/raptor_frida_android_bypass.js:1-43]()

---

# Page: Android Security Bypasses

# Android Security Bypasses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android-snippets/raptor_frida_android_bypass.js](android-snippets/raptor_frida_android_bypass.js)

</details>



## Purpose and Scope

This document details the Frida scripts in the repository that are designed to bypass Android security mechanisms. The focus is on techniques for circumventing common security controls that Android applications implement, such as root detection. For information about general Android analysis utilities, see [Android Analysis Utilities](#4.2).

## Overview of Android Security Bypass Scripts

Android applications often implement various security measures to protect against unauthorized access, tampering, or execution in compromised environments. The Frida scripts documented here provide methods to circumvent these security mechanisms during security assessments or reverse engineering efforts.

The primary bypass technique currently implemented in this repository focuses on:
- Root detection bypass

```mermaid
flowchart TD
    subgraph "Android Application"
        SEC["Security Checks"]
        ROOT["Root Detection"]
        APP["Application Logic"]
    end
    
    subgraph "Frida Script"
        HOOK["Hook Implementation"]
        INTERCEPT["Method Interception"]
        RETVAL["Return Value Modification"]
    end
    
    SEC --> ROOT
    ROOT --> APP
    
    HOOK --> |"Targets"| ROOT
    INTERCEPT --> |"Captures call to"| ROOT
    RETVAL --> |"Modifies result from"| ROOT
    
    ROOT --> |"Original flow: true if rooted"| APP
    RETVAL --> |"Modified flow: always returns false"| APP
```

Sources: [android-snippets/raptor_frida_android_bypass.js:21-43]()

## Root Detection Bypass

### Concept and Implementation

The repository includes a script that demonstrates how to bypass root detection in Android applications. Root detection is a security measure implemented by apps to determine if the device is rooted (has elevated privileges), which could potentially compromise the app's security.

The bypass mechanism works by:
1. Hooking into the application's root checking method
2. Intercepting the original return value 
3. Substituting it with a false return value (indicating no root)

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant RC as "RootCheck.isRooted()"
    participant FS as "Frida Script"
    
    App->>RC: Check if device is rooted
    RC->>FS: Method intercepted
    FS->>RC: Call original method
    RC-->>FS: Return original result (true/false)
    Note over FS: Log original return value
    FS-->>App: Override with false (not rooted)
    Note over App: App proceeds as if device is not rooted
```

Sources: [android-snippets/raptor_frida_android_bypass.js:21-43]()

### Implementation Details

The script `raptor_frida_android_bypass.js` provides a working example of root detection bypass:

1. The script targets a class named `com.target.utils.RootCheck`
2. It overloads the `isRooted()` method 
3. When `isRooted()` is called, the script:
   - Logs that the target method was entered
   - Calls the original implementation to get the actual return value
   - Logs the original return value for reference
   - Returns `false` regardless of the original value

This approach ensures that the application behaves as if it's running on a non-rooted device, even when it is.

Sources: [android-snippets/raptor_frida_android_bypass.js:25-39]()

### Technical Implementation

The core implementation of the root detection bypass uses Frida's Java hooking capabilities:

```mermaid
classDiagram
    class "com.target.utils.RootCheck" {
        +isRooted(): boolean
    }
    
    class "Frida Hook" {
        +overload()
        +implementation()
    }
    
    "Frida Hook" --> "com.target.utils.RootCheck" : hooks
```

The script uses `Java.use()` to get a reference to the target class, then overrides the `isRooted()` method with a custom implementation that always returns `false`.

Sources: [android-snippets/raptor_frida_android_bypass.js:25-39]()

## Usage Guide

### Basic Usage

To use the root detection bypass script, run the following command:

```
frida -U -f com.xxx.yyy -l raptor_frida_android_bypass.js --no-pause
```

Where:
- `-U` connects to a USB device
- `-f com.xxx.yyy` specifies the target application package
- `-l raptor_frida_android_bypass.js` loads the bypass script
- `--no-pause` starts the application immediately

Sources: [android-snippets/raptor_frida_android_bypass.js:15-17]()

### Customization

The script can be customized to target different classes and methods by modifying:

1. The target class reference:
   ```
   var hook = Java.use("com.target.utils.RootCheck");
   ```

2. The method being hooked:
   ```
   hook.isRooted.overload().implementation = function() { ... }
   ```

For different applications, you'll need to identify the specific classes and methods responsible for root detection through static analysis or dynamic exploration.

Sources: [android-snippets/raptor_frida_android_bypass.js:25-39]()

## Extending to Other Security Bypasses

The pattern demonstrated in the root detection bypass script can be adapted to bypass other Android security mechanisms by:

1. Identifying the target class and method
2. Hooking the method using Frida
3. Implementing a custom version that returns the desired value

Potential extensions could include:
- SSL pinning bypass
- Emulator detection bypass
- Tamper detection bypass
- Debug detection bypass

These would follow a similar pattern but target different methods specific to each security mechanism.

Sources: [android-snippets/raptor_frida_android_bypass.js:21-43]()

## Technical Notes

1. The script uses `setTimeout()` with a 0 ms delay to avoid `java.lang.ClassNotFoundException` errors that can occur when trying to access Java classes too early in the application lifecycle.

2. The hook is implemented within the `Java.perform()` function, which ensures that the Java runtime is available before attempting to hook methods.

3. The script preserves normal application flow by calling the original method and logging its return value before substituting a new value.

Sources: [android-snippets/raptor_frida_android_bypass.js:19-43]()

---

# Page: Android Analysis Utilities

# Android Analysis Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android-snippets/raptor_frida_android_debug.js](android-snippets/raptor_frida_android_debug.js)
- [android-snippets/raptor_frida_android_findClass1.js](android-snippets/raptor_frida_android_findClass1.js)
- [android-snippets/raptor_frida_android_findClass2.js](android-snippets/raptor_frida_android_findClass2.js)
- [android-snippets/raptor_frida_android_lowlevel.js](android-snippets/raptor_frida_android_lowlevel.js)

</details>



## Purpose and Scope

This page documents the Android-specific analysis utilities available in the frida-scripts repository. These utilities focus on enhancing the reverse engineering and security assessment process for Android applications through runtime debugging, class discovery, and low-level system monitoring. The utilities complement the core Android tracing capabilities covered in [Android Tracing](#2.2) and serve as companion tools to [Android Security Bypasses](#4.1).

## Overview of Android Analysis Utilities

The Android analysis utilities consist of three main categories of tools:

1. **Debugging Utilities** - For detailed monitoring of specific methods and classes
2. **Class Finding Utilities** - For discovering loaded classes at runtime
3. **Low-Level Monitoring** - For intercepting system calls and native functions

```mermaid
flowchart TD
    subgraph "Android Analysis Utilities"
        direction TB
        debug["Debug Utilities
        (Method Tracing & Monitoring)"]
        finding["Class Finding Utilities
        (Sync & Async Methods)"]
        lowlevel["Low-Level Monitoring
        (System Call Interception)"]
    end

    debug -->|"Targets"| methods["Specific Methods
    (e.g., Crypto, Preferences)"]
    finding -->|"Discovers"| classes["Loaded Classes
    (Pattern Matching)"]
    lowlevel -->|"Intercepts"| syscalls["System Calls
    (e.g., open())"]

    classDef primary stroke-width:2px;
    class debug,finding,lowlevel primary;
```

Sources: [android-snippets/raptor_frida_android_debug.js](), [android-snippets/raptor_frida_android_findClass1.js](), [android-snippets/raptor_frida_android_findClass2.js](), [android-snippets/raptor_frida_android_lowlevel.js]()

## Debugging Utilities

The debugging utilities allow for detailed monitoring of specific Android application methods and classes. The primary script (`raptor_frida_android_debug.js`) demonstrates how to hook and monitor the execution of critical methods, focusing on logging input parameters and return values.

### Key Features

- Hook and override target methods in Android applications
- Log detailed information about method parameters and return values
- Track method entry and exit points
- Support for overloaded methods

### Example Application

The script provides an example that hooks `CryptoUtils` and `PrefUtils` classes, monitoring their methods:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Frida as "Frida Hooks"
    participant Console as "Debug Console"

    App->>+Frida: Call CryptoUtils.decrypt(arg0)
    Frida->>Console: Log method entry
    Frida->>Console: Log argument: arg0
    Frida->>+App: Call original method
    App-->>-Frida: Return value
    Frida->>Console: Log return value
    Frida-->>-App: Return value to app
    
    App->>+Frida: Call CryptoUtils.decrypt(arg0, arg1)
    Frida->>Console: Log method entry
    Frida->>Console: Log arguments: arg0, arg1
    Frida->>+App: Call original method
    App-->>-Frida: Return value
    Frida->>Console: Log return value
    Frida-->>-App: Return value to app
    
    App->>+Frida: Call CryptoUtils.genIv()
    Frida->>Console: Log method entry
    Frida->>+App: Call original method
    App-->>-Frida: Return value
    Frida->>Console: Log return value
    Frida-->>-App: Return value to app
    
    App->>+Frida: Call PrefUtils.saveUser(arg0)
    Frida->>Console: Log method entry
    Frida->>Console: Log argument: arg0
    Frida->>+App: Call original method
    App-->>-Frida: Return value
    Frida->>Console: Log return value
    Frida-->>-App: Return value to app
```

Sources: [android-snippets/raptor_frida_android_debug.js:20-71]()

### Implementation Example

The debug script demonstrates a practical implementation of method hooking that includes:

1. Hooking `CryptoUtils.decrypt` with a single parameter
2. Hooking `CryptoUtils.decrypt` with two parameters (overload)
3. Hooking `CryptoUtils.genIv`
4. Hooking `PrefUtils.saveUser`

Each hook follows a common pattern:
- Log when entering the method (with a distinctive warning message)
- Call the original method
- Log the arguments and return value
- Log when exiting the method

Sources: [android-snippets/raptor_frida_android_debug.js:24-67]()

## Class Finding Utilities

The repository provides two approaches for finding classes in Android applications:

1. **Synchronous Class Finding** - Simpler but blocking
2. **Asynchronous Class Finding** - Non-blocking, better for large applications

Both utilities help discover classes that match specific patterns, which is essential when analyzing unfamiliar applications.

### Synchronous Class Finding

The synchronous implementation uses `Java.enumerateLoadedClassesSync()` to retrieve all loaded classes in one operation and then filters them based on the provided pattern.

```mermaid
flowchart TD
    start["Start findClass(pattern)"] --> enumerate["Call Java.enumerateLoadedClassesSync()"]
    enumerate --> iterate["Iterate through all classes"]
    iterate --> match{"Does class match\npattern?"}
    match -->|"Yes"| log["Log class name"]
    match -->|"No"| next["Continue to next class"]
    next --> iterate
    log --> iterate
```

Sources: [android-snippets/raptor_frida_android_findClass1.js:20-29]()

### Asynchronous Class Finding

The asynchronous approach uses `Java.enumerateLoadedClasses()` with callbacks, making it more suitable for applications with many loaded classes as it doesn't block execution.

```mermaid
flowchart TD
    start["Start findClass(pattern)"] --> enumerate["Call Java.enumerateLoadedClasses()"]
    enumerate --> callback["Set up callbacks:\n- onMatch\n- onComplete"]
    callback --> process["Process classes as they're found"]
    process --> match{"Does class match\npattern?"}
    match -->|"Yes"| log["Log class name"]
    match -->|"No"| continue["Continue processing"]
    log --> continue
```

Sources: [android-snippets/raptor_frida_android_findClass2.js:20-31]()

### Usage Examples

Both class finding utilities support:

- Finding all loaded classes (no pattern)
- Finding classes that match a string (e.g., "Root")
- Finding classes that match a regex (e.g., case-insensitive `/root/i`)

These utilities are particularly useful when:
- Exploring an unknown application
- Looking for security-relevant classes
- Identifying potential hooking targets

The implementation in both cases is compact and easy to use within other scripts.

Sources: [android-snippets/raptor_frida_android_findClass1.js:32-42](), [android-snippets/raptor_frida_android_findClass2.js:33-44]()

## Low-Level System Call Interception

The low-level monitoring utility enables the interception of system calls and native functions, providing deeper insights into an application's interactions with the operating system.

### File System Monitoring Example

The primary example in the repository demonstrates how to intercept the `open` system call from the C library to monitor file access operations:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Interceptor as "Frida Interceptor"
    participant System as "System (libc.so)"
    participant Console as "Debug Console"

    App->>+Interceptor: Call open()
    Note over Interceptor: onEnter handler
    Interceptor->>Console: Log entrance to function
    Interceptor->>System: Read filename from memory
    Interceptor->>Console: Log filename
    Interceptor->>System: Generate backtrace
    Interceptor->>Console: Log backtrace
    Interceptor->>+System: Call original open()
    System-->>-Interceptor: Return file descriptor
    Note over Interceptor: onLeave handler
    Interceptor->>Console: Log return value
    Interceptor->>Console: Log exit from function
    Interceptor-->>-App: Return file descriptor
```

Sources: [android-snippets/raptor_frida_android_lowlevel.js:25-57]()

### Key Features

The low-level interception utility provides:

1. **Function Entry Point Analysis**
   - Capture and inspect function arguments
   - Read string parameters from memory
   - Generate and display accurate backtraces

2. **Function Exit Point Analysis**
   - Capture return values
   - Log the outcome of system calls

3. **Filtering Capabilities**
   - Focus on specific files or patterns
   - Exclude irrelevant calls to reduce noise
   - Flag only interesting operations for detailed analysis

Sources: [android-snippets/raptor_frida_android_lowlevel.js:30-36]()

## Integration with Android Application Analysis Workflow

These utilities integrate into the broader Android application analysis workflow, complementing the core tracing functionality and providing specialized capabilities.

```mermaid
flowchart TD
    subgraph "Android Analysis Workflow"
        direction TB
        discovery["1. Class Discovery
        (findClass utilities)"]
        tracing["2. Method Tracing
        (raptor_frida_android_trace.js)"]
        detailed["3. Detailed Method Analysis
        (debug utilities)"]
        lowlevel["4. Low-Level Monitoring
        (system call interception)"]
        bypass["5. Security Bypass
        (if needed)"]
    end

    discovery -->|"Identify\nrelevant classes"| tracing
    tracing -->|"Identify key\nmethods"| detailed
    detailed -->|"Identify system\ninteractions"| lowlevel
    detailed -->|"Identify security\nchecks"| bypass

    classDef current stroke-width:3px;
    class discovery,detailed,lowlevel current;
```

Sources: [android-snippets/raptor_frida_android_findClass1.js](), [android-snippets/raptor_frida_android_findClass2.js](), [android-snippets/raptor_frida_android_debug.js](), [android-snippets/raptor_frida_android_lowlevel.js]()

## Usage Guidelines

### When to Use Each Utility

| Utility | When to Use | Example Scenario |
|---------|-------------|------------------|
| **Debug Utilities** | When you need detailed information about specific method calls | Analyzing authentication or encryption logic |
| **Synchronous Class Finding** | When you need a quick way to discover classes in smaller applications | Initial reconnaissance of an app |
| **Asynchronous Class Finding** | When working with large applications where performance matters | Analyzing complex enterprise applications |
| **Low-Level Monitoring** | When you need to trace system interactions or file operations | Investigating file access patterns or security features |

### Example Command Line Usage

The scripts can be used with the Frida CLI tool:

```
frida -U -f com.target.application -l raptor_frida_android_debug.js --no-pause
```

This will:
1. Connect to a USB device (`-U`)
2. Target the specified package (`-f com.target.application`)
3. Load the debug script (`-l raptor_frida_android_debug.js`)
4. Launch immediately without pausing (`--no-pause`)

Sources: [android-snippets/raptor_frida_android_debug.js:15-17](), [android-snippets/raptor_frida_android_findClass1.js:15-17](), [android-snippets/raptor_frida_android_findClass2.js:15-17](), [android-snippets/raptor_frida_android_lowlevel.js:15-17]()

## Conclusion

The Android Analysis Utilities provide a powerful set of tools for reverse engineers and security researchers to analyze Android applications. From discovering classes to monitoring specific method calls and intercepting system operations, these utilities offer comprehensive capabilities for understanding application behavior at runtime.

When used in conjunction with the main [Android Tracing](#2.2) functionality and [Android Security Bypasses](#4.1), these utilities form a complete toolkit for thorough Android application analysis.

---

# Page: Legal Information

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document outlines the legal terms and conditions governing the use, modification, and distribution of the frida-scripts repository. It provides essential information about licensing, copyright, permissions, limitations, and proper attribution requirements. For information about the functionality and technical aspects of the repository, see [Overview](#1) and [Core Functionality](#2).

## License Overview

The frida-scripts repository is licensed under the MIT License, a permissive open-source license that allows for significant freedom in using and modifying the code while providing limited liability for the author.

```mermaid
flowchart TD
    subgraph "Repository License Structure"
        LICENSE["LICENSE File"]
        REPO["frida-scripts Repository"]
        
        subgraph "Core Components"
            IOS_TRACE["raptor_frida_ios_trace.js"]
            ANDROID_TRACE["raptor_frida_android_trace.js"]
            IOS_ENUM["raptor_frida_ios_enum.js"]
            ANDROID_ENUM["raptor_frida_android_enum.js"]
        end
        
        subgraph "Snippet Collections"
            IOS_SNIPPETS["iOS Snippets"]
            ANDROID_SNIPPETS["Android Snippets"]
        end
        
        LICENSE -->|"Governs"| REPO
        REPO --> Core Components
        REPO --> Snippet Collections
    end
```

Sources: [LICENSE:1-21]()

## Copyright Information

The repository is copyrighted by Marco Ivaldi, with the copyright notice dating from 2017. The copyright holder is identified with the contact email raptor@0xdeadbeef.info.

```mermaid
flowchart LR
    subgraph "Copyright Information"
        COPYRIGHT["Copyright (c) 2017"]
        HOLDER["Marco Ivaldi"]
        CONTACT["raptor@0xdeadbeef.info"]
        
        COPYRIGHT -->|"Held by"| HOLDER
        HOLDER -->|"Contact"| CONTACT
    end
```

Sources: [LICENSE:3]()

## MIT License Terms and Permissions

The MIT License grants users extensive rights while requiring minimal obligations. Below is a breakdown of the permissions and requirements.

### Permissions Granted

The MIT License provides users with the following permissions for the frida-scripts repository:

```mermaid
flowchart TD
    subgraph "MIT License Permissions"
        LICENSE["MIT License"]
        
        USE["Use"]
        COPY["Copy"]
        MODIFY["Modify"]
        MERGE["Merge"]
        PUBLISH["Publish"]
        DISTRIBUTE["Distribute"]
        SUBLICENSE["Sublicense"]
        SELL["Sell"]
        
        LICENSE --> USE
        LICENSE --> COPY
        LICENSE --> MODIFY
        LICENSE --> MERGE
        LICENSE --> PUBLISH
        LICENSE --> DISTRIBUTE
        LICENSE --> SUBLICENSE
        LICENSE --> SELL
    end
```

Sources: [LICENSE:5-10]()

### Requirements and Limitations

While the MIT License is highly permissive, it does include some requirements and disclaimers:

| Requirement | Description |
|-------------|-------------|
| Copyright Notice | The original copyright notice must be included in all copies or substantial portions of the software |
| License Notice | The permission notice must be included in all copies or substantial portions of the software |
| No Warranty | The software is provided "as is" without warranty of any kind |
| No Liability | The authors are not liable for any claims, damages, or other liability |

Sources: [LICENSE:11-21]()

## Compliance Guidelines

To properly comply with the MIT License when using the frida-scripts repository, follow these guidelines:

```mermaid
flowchart LR
    subgraph "MIT License Compliance Steps"
        ORIGINAL["Original frida-scripts"]
        
        subgraph "Your Project"
            COPY["Copy of frida-scripts"]
            MODIFIED["Modified version"]
            DERIVATIVE["Derivative work"]
        end
        
        ORIGINAL -->|"Include license"| COPY
        ORIGINAL -->|"Include license"| MODIFIED
        ORIGINAL -->|"Include license"| DERIVATIVE
        
        NOTICE["Include copyright notice:\nCopyright (c) 2017 Marco Ivaldi"]
        
        COPY --> NOTICE
        MODIFIED --> NOTICE
        DERIVATIVE --> NOTICE
    end
```

Sources: [LICENSE:11-13]()

## Legal Considerations for Security Research

When using frida-scripts for security research and reverse engineering, it's important to note:

1. The MIT License grants permission to use the scripts, but this does not override any applicable laws, terms of service, or other legal constraints related to the applications being analyzed.

2. While these scripts are tools for security research, users must ensure they have proper authorization to analyze target applications.

3. The disclaimer of liability in the MIT License means the author is not responsible for any legal issues arising from improper use of the scripts.

## Disclaimer of Warranty and Liability

The MIT License explicitly disclaims all warranties and liability. This is an important legal protection for the author and a key consideration for users.

```mermaid
flowchart TD
    subgraph "MIT License Disclaimers"
        WARRANTY["No Warranty"]
        LIABILITY["No Liability"]
        
        subgraph "Not Covered"
            MERCHANTABILITY["Merchantability"]
            FITNESS["Fitness for purpose"]
            NONINFRINGEMENT["Non-infringement"]
            DAMAGES["Damages"]
            CLAIMS["Claims"]
        end
        
        WARRANTY --> MERCHANTABILITY
        WARRANTY --> FITNESS
        WARRANTY --> NONINFRINGEMENT
        LIABILITY --> DAMAGES
        LIABILITY --> CLAIMS
    end
```

Sources: [LICENSE:15-21]()

## Summary

The frida-scripts repository is available under the permissive MIT License, allowing users extensive freedom to use, modify, and distribute the code. The only significant requirements are to include the original copyright notice and license text in any copies or substantial portions of the software. Users should be aware that the software comes with no warranty or liability, and that while the license permits use of the scripts, users must still comply with applicable laws and regulations when using the tools for security research.

Sources: [LICENSE:1-21]()