<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 5 Frameworks and Libraries · fetched 2026-11-16 -->

# Frameworks and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/RevealServer.framework/RevealServer](Frameworks/RevealServer.framework/RevealServer)
- [Frameworks/libcycript.cy](Frameworks/libcycript.cy)
- [Frameworks/libcycript.dylib](Frameworks/libcycript.dylib)
- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [include/substrate.h](include/substrate.h)

</details>



This document provides detailed information about the core frameworks and libraries included with MonkeyDev. These components are essential for enabling runtime modifications, code injection, UI analysis, and debugging of iOS applications without requiring a jailbreak. For installation instructions, see [Installation and Setup](#2).

## Overview

MonkeyDev includes several powerful frameworks that enable developers to modify and analyze iOS applications. The following diagram illustrates the relationship between these frameworks and their integration into the overall system:

```mermaid
flowchart TB
    subgraph "MonkeyDev Frameworks"
        direction TB
        substrate["libsubstrate.dylib"]
        cycript["libcycript"]
        reveal["RevealServer.framework"]
        frida["FridaGadget.dylib"]
    end

    subgraph "iOS Application"
        direction TB
        app["App Binary"]
        frameworks["Frameworks Directory"]
        
        app --- frameworks
    end

    substrate -->|"Injected for\nmethod hooking"| frameworks
    cycript -->|"Runtime JavaScript\nscripting"| frameworks
    reveal -->|"UI inspection\nand analysis"| frameworks
    frida -->|"Dynamic\ninstrumentation"| frameworks

    subgraph "Developer Tools"
        direction TB
        xcode["Xcode"]
        reveal_app["Reveal App"]
        cycript_console["Cycript Console"]
        frida_scripts["Frida Scripts"]
    end

    reveal_app --- reveal
    cycript_console --- cycript
    frida_scripts --- frida
    xcode --- app
```

Sources: Based on system architecture diagrams and the organization of frameworks in the repository

## Core Frameworks

### libsubstrate.dylib

libsubstrate.dylib is a powerful code modification and injection framework based on Cydia Substrate. It enables:

- Runtime function and method hooking
- Code substitution
- Function redirection

The framework provides a C API for hooking Objective-C methods and C functions, allowing developers to modify the behavior of iOS applications without requiring source code access.

```mermaid
flowchart LR
    subgraph "libsubstrate API"
        MSHookFunction["MSHookFunction()"]
        MSHookMessage["MSHookMessageEx()"]
        MSFindSymbol["MSFindSymbol()"]
    end

    subgraph "Runtime Modification"
        original["Original Function/Method"]
        replacement["Replacement Implementation"]
        original --> replacement
    end

    MSHookFunction -->|"Hook C functions"| original
    MSHookMessage -->|"Hook Objective-C methods"| original
    MSFindSymbol -->|"Find function address"| original
```

#### Key Functions

libsubstrate provides several critical functions for method hooking:

| Function | Description |
|----------|-------------|
| `MSHookMessageEx` | Hooks an Objective-C class method, redirecting calls to your implementation |
| `MSHookFunction` | Hooks a C function, replacing it with your implementation |
| `MSFindSymbol` | Finds the address of a symbol in a specific image |

#### Usage Example

When using the substrate framework, a typical hooking pattern would be:

```objective-c
// Hook an Objective-C method
MSHookMessageEx(
    [SomeClass class],    // Target class
    @selector(methodName:),   // Target method
    (IMP)newMethod,       // Replacement implementation
    (IMP*)&originalMethod // Original method pointer
);

// Hook a C function
MSHookFunction(
    (void *)originalFunction,  // Target function
    (void *)replacementFunction, // Replacement function
    (void **)&originalFunctionPtr // Original function pointer
);
```

Sources: [include/substrate.h:1-15](), [Frameworks/libsubstrate.dylib]()

### Cycript Integration

Cycript is a JavaScript-like scripting language that allows runtime exploration and modification of iOS applications. MonkeyDev includes libcycript for advanced runtime debugging and manipulation.

#### Key Features

- JavaScript syntax with Objective-C integration
- Runtime object inspection
- Dynamic method calling
- Protocol exploration

```mermaid
flowchart TB
    subgraph "Cycript Runtime"
        cycript_core["Cycript Core"]
        javascript["JavaScript Engine"]
        objc_bridge["Objective-C Bridge"]
    end

    subgraph "iOS Application"
        runtime["iOS Runtime"]
        objects["Application Objects"]
    end

    developer["Developer"] -->|"Sends commands"| cycript_core
    cycript_core --- javascript
    cycript_core --- objc_bridge
    objc_bridge -->|"Interacts with"| runtime
    runtime --- objects
    cycript_core -->|"Returns results"| developer
```

#### Key Components in libcycript

The libcycript framework contains several important elements that enable its functionality:

| Component | Purpose |
|-----------|---------|
| Cycript JavaScript Runtime | Executes JavaScript code within the application context |
| Objective-C Bridge | Provides seamless access to Objective-C objects from JavaScript |
| Type Conversion System | Handles data conversion between JavaScript and Objective-C |
| Module System | Supports require() functionality for script inclusion |

MonkeyDev's libcycript.cy file implements various JavaScript functions for accessing and manipulating Objective-C objects from JavaScript:

```javascript
// Example from libcycript.cy
$cy_set(NSArray.prototype, {
    $cyg: function(key) {
        return objc_msgSend(this, "objectAtIndex:", key);
    },

    $cys: function(key, value) {
        return objc_msgSend(this, "setObject:atIndex:", value, key);
    },
});
```

Sources: [Frameworks/libcycript.cy:22-120](), [Frameworks/libcycript.cy:96-114]()

### RevealServer.framework

RevealServer.framework integrates the Reveal application with iOS apps for UI debugging and analysis. This framework enables real-time inspection of view hierarchies, constraints, and UI properties.

#### Key Capabilities

- Live view hierarchy inspection
- Constraint visualization and debugging
- UI measurements and spacing analysis
- Property modification at runtime

```mermaid
flowchart LR
    subgraph "Development Machine"
        reveal_app["Reveal App"]
    end

    subgraph "iOS Device/Simulator"
        ios_app["iOS App"]
        reveal_server["RevealServer.framework"]
        
        ios_app --- reveal_server
    end

    reveal_app <-->|"Network Connection\nJSON Protocol"| reveal_server
    reveal_server -->|"Monitors"| views["UIView Hierarchy"]
    reveal_server -->|"Inspects"| constraints["Auto Layout Constraints"]
    reveal_server -->|"Analyzes"| properties["UI Properties"]
```

#### Integration Process

RevealServer.framework is automatically injected into the application during the MonkeyDev build process. When the application runs:

1. RevealServer initializes and connects to the Reveal application over the network
2. It continuously monitors the application's view hierarchy
3. Reveal app displays the UI structure in real-time
4. Developers can modify properties from the Reveal interface

Sources: [Frameworks/RevealServer.framework/RevealServer]()

### FridaGadget Integration

FridaGadget.dylib enables dynamic instrumentation of iOS applications through Frida, a powerful dynamic code instrumentation toolkit.

#### Key Features

- Runtime JavaScript injection
- Function interception
- Memory manipulation
- Native code access

```mermaid
flowchart TB
    subgraph "Host Machine"
        frida_cli["Frida CLI"]
        custom_scripts["JavaScript Scripts"]
    end

    subgraph "iOS Device"
        app["iOS Application"]
        frida_gadget["FridaGadget.dylib"]
        
        app --- frida_gadget
    end

    frida_cli -->|"Connects to"| frida_gadget
    custom_scripts -->|"Executed by"| frida_gadget
    frida_gadget -->|"Instruments"| app_code["Application Code"]
    frida_gadget -->|"Monitors"| memory["Memory & Resources"]
    frida_gadget -->|"Hooks"| methods["Functions & Methods"]
```

#### Usage Patterns

FridaGadget is particularly useful for:

1. API monitoring and tracing
2. Security testing and bypass
3. Prototype patching
4. Dynamic analysis of closed-source applications

The framework is injected into the application during the MonkeyDev build process, allowing for remote connection from the Frida client tools.

## Framework Relationships and Integration

The frameworks included with MonkeyDev work together to provide a comprehensive app analysis and modification environment:

```mermaid
flowchart TD
    ios_app["iOS Application"]
    
    subgraph "Runtime Modification"
        substrate["libsubstrate.dylib"]
        hooks["Method Hooks"]
        patches["Code Patches"]
        
        substrate --> hooks
        substrate --> patches
    end
    
    subgraph "Analysis & Debugging"
        cycript["libcycript"]
        reveal["RevealServer.framework"]
        frida["FridaGadget.dylib"]
        
        cycript --> runtime_scripting["Runtime Scripting"]
        reveal --> ui_inspection["UI Inspection"]
        frida --> dynamic_instrumentation["Dynamic Instrumentation"]
    end
    
    ios_app --- substrate
    ios_app --- cycript
    ios_app --- reveal
    ios_app --- frida
    
    hooks --> analysis["Runtime Analysis"]
    patches --> modification["Behavior Modification"]
    
    analysis --- runtime_scripting
    analysis --- ui_inspection
    analysis --- dynamic_instrumentation
    
    modification --- runtime_scripting
    modification --- dynamic_instrumentation
```

Sources: Based on system architecture diagrams and the organization of frameworks in the repository

## Framework Configuration

MonkeyDev's pack.sh script automatically manages the injection of these frameworks during the build process. Developers can control which frameworks to include through:

- Project template settings
- Build settings configuration
- Custom script options

For more details on configuring these frameworks during the build process, see [iOS Application Packaging](#4).

## Summary

The frameworks and libraries included with MonkeyDev provide a comprehensive set of tools for application analysis, debugging, and modification. By integrating these components, developers can enhance their applications with runtime modifications, UI inspection capabilities, and advanced debugging features without requiring a jailbroken device.

Sources: Based on general repository analysis and functionality descriptions

---

