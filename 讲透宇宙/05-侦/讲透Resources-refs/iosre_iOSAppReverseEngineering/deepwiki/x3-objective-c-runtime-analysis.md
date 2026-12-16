<!-- source: DeepWiki mcp.deepwiki.com · repo iosre/iOSAppReverseEngineering · extra page Objective-C Runtime Analysis · fetched 2026-11-16 -->

# Objective-C Runtime Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOSAppReverseEngineering.pdf](iOSAppReverseEngineering.pdf)

</details>



## Purpose and Scope

This document provides a technical examination of the Objective-C runtime system as it pertains to iOS application reverse engineering. It covers the fundamental runtime structures, method dispatch mechanisms, and practical techniques for analyzing and manipulating iOS applications through runtime interactions. Understanding the Objective-C runtime is critical for effective dynamic analysis, as it provides the foundation for examining application behavior, intercepting method calls, and modifying functionality during execution.

For information about using ARM assembly for lower-level analysis, see [ARM Assembly Analysis](#2.3.2). For practical dynamic analysis techniques using tools that leverage the runtime, see [Runtime Analysis Techniques](#3.3).

## Objective-C Runtime Fundamentals

The Objective-C runtime is a C-based library that provides the infrastructure for Objective-C's dynamic features. Unlike statically compiled languages, Objective-C resolves many behaviors at runtime rather than compile time, which creates opportunities for runtime inspection and modification.

```mermaid
flowchart TD
    subgraph "Runtime Architecture"
        A["iOS Application"] -->|Uses| B["Objective-C Runtime"]
        B -->|System Calls| C["iOS Kernel"]
        
        subgraph "Runtime Components"
            B --- D["Class Management"]
            B --- E["Method Dispatch"]
            B --- F["Dynamic Binding"]
            B --- G["Runtime Introspection"]
        end
    end
```

Sources: N/A (Standard Objective-C runtime architecture)

### Key Runtime Data Structures

Understanding the key data structures within the Objective-C runtime is essential for effective reverse engineering.

```mermaid
classDiagram
    class objc_object {
        isa: Class
    }
    
    class objc_class {
        isa: Class
        superclass: Class
        cache: method_cache_t
        data_bits: class_data_bits_t
    }
    
    class class_ro_t {
        name: const char*
        methodList: method_list_t*
        ivarList: ivar_list_t*
        propertyList: property_list_t*
        protocolList: protocol_list_t*
    }
    
    class method_t {
        name: SEL
        types: const char*
        imp: IMP
    }
    
    objc_object <|-- objc_class
    objc_class --> class_ro_t
    class_ro_t --> method_t
```

Sources: N/A (Standard Objective-C runtime data structures)

The core structures include:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `objc_object` | Base for all ObjC objects | `isa` pointer to class |
| `objc_class` | Class metadata structure | `superclass`, `cache`, `data_bits` |
| `class_ro_t` | Read-only class data | `name`, `methodList`, `ivarList`, etc. |
| `method_t` | Method metadata | `name` (selector), `types` (encoding), `imp` (implementation) |
| `ivar_t` | Instance variable | `offset`, `name`, `type` |
| `property_t` | Property metadata | `name`, `attributes` |

## Method Dispatch Mechanism

The Objective-C runtime uses dynamic method dispatch through message sending. When you call a method on an object, the runtime resolves the implementation at execution time.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Runtime as "objc_msgSend"
    participant ClassMethod as "Class Method Cache"
    participant ClassHierarchy as "Class Hierarchy"
    
    App->>Runtime: [object method:arg]
    Note over Runtime: Converted to objc_msgSend(object, @selector(method:), arg)
    
    Runtime->>ClassMethod: Look up in method cache
    alt Found in cache
        ClassMethod-->>Runtime: Return IMP (function pointer)
    else Not in cache
        Runtime->>ClassHierarchy: Search method table in class hierarchy
        ClassHierarchy-->>Runtime: Return IMP and update cache
    end
    
    Runtime->>App: Execute implementation
```

Sources: N/A (Standard Objective-C message dispatch flow)

Key points about method dispatch:

1. The compiler translates method calls into `objc_msgSend` function calls
2. `objc_msgSend` uses the object's `isa` pointer to find its class
3. The runtime searches the method cache, then the method lists
4. If not found in the class, the search continues up the inheritance chain
5. When found, the implementation (IMP) is called directly

## Runtime Analysis Techniques

### Method Swizzling

Method swizzling is the process of replacing one method implementation with another at runtime. This is a fundamental technique for intercepting method calls during reverse engineering.

```mermaid
flowchart LR
    subgraph "Before Swizzling"
        A["@selector(originalMethod)"] --> B["Original IMP"]
        C["@selector(replacementMethod)"] --> D["Replacement IMP"]
    end
    
    subgraph "After method_exchangeImplementations()"
        E["@selector(originalMethod)"] --> F["Replacement IMP"]
        G["@selector(replacementMethod)"] --> H["Original IMP"]
    end
```

Sources: N/A (Standard method swizzling technique)

Implementation approach:

```objective-c
// Basic method swizzling implementation
Method originalMethod = class_getInstanceMethod(targetClass, @selector(originalMethodName));
Method swizzledMethod = class_getInstanceMethod(hookClass, @selector(swizzledMethodName));
method_exchangeImplementations(originalMethod, swizzledMethod);
```

### Class and Method Introspection

The runtime provides APIs to examine classes, methods, and object structures during execution.

```mermaid
flowchart TD
    A["objc_getClassList()"] --> B["Enumerate All Classes"]
    B --> C["class_getName()"]
    B --> D["class_getSuperclass()"]
    B --> E["class_copyMethodList()"]
    E --> F["method_getName()"]
    E --> G["method_getImplementation()"]
    E --> H["method_getTypeEncoding()"]
    B --> I["class_copyIvarList()"]
    B --> J["class_copyPropertyList()"]
```

Sources: N/A (Standard runtime introspection APIs)

Key introspection APIs:

| Function | Purpose | Common Reverse Engineering Use |
|----------|---------|--------------------------------|
| `objc_getClassList` | Get all registered classes | Discover undocumented classes |
| `class_copyMethodList` | List all methods of a class | Find security-related methods |
| `method_getImplementation` | Get function pointer for a method | Locate code in memory |
| `class_copyPropertyList` | List all properties | Find sensitive data storage |
| `class_copyIvarList` | List all instance variables | Discover internal state |
| `object_getClass` | Get runtime class of an object | Handle class clusters |

## Runtime Analysis Tools Integration

### LLDB and the Objective-C Runtime

LLDB provides built-in integration with the Objective-C runtime, allowing reverse engineers to inspect objects and invoke methods during debugging.

```mermaid
flowchart TD
    A["LLDB Debugging Session"] --> B["po [UIApp keyWindow]"]
    A --> C["expression [object method]"]
    A --> D["expr -l objc -O -- [NSString stringWithFormat:@...]"]
    A --> E["expression -lobjc -O -- @import ObjectiveC; Class cls = NSClassFromString(@\"ClassToInvestigate\"); [cls _methodDescription]"]
```

Sources: N/A (Standard LLDB usage with Objective-C)

Useful LLDB commands for runtime analysis:

```
(lldb) po [UIApp keyWindow]
(lldb) po [[[UIApp keyWindow] rootViewController] _printHierarchy]
(lldb) po [SomeClass _methodDescription]
(lldb) po [SomeClass performSelector:@selector(privateMethod)]
(lldb) po objc_getClass("SomeClass")
```

### Cycript Integration

Cycript is a hybrid of JavaScript and Objective-C that provides an interactive console for exploring and modifying running applications.

```mermaid
flowchart TD
    A["Cycript Session"] --> B["Inject into App Process"]
    B --> C["ObjectiveC.classes"]
    B --> D["choose(UIViewController)"]
    B --> E["SomeClass.messages"]
    B --> F["instance.privateProperty"]
    B --> G["UIApp.keyWindow.recursiveDescription().toString()"]
```

Sources: N/A (Standard Cycript usage patterns)

Example Cycript commands:

```javascript
cy# var vc = choose(UIViewController)[0]
cy# vc.view.recursiveDescription().toString()
cy# vc.viewDidLoad.implementation = function() { console.log("View loaded!"); }
cy# var methods = {};
cy# Object.keys(LoginManager.prototype).forEach(function(m) { methods[m] = LoginManager.prototype[m]; })
```

### Frida for Runtime Manipulation

Frida provides a powerful JavaScript API for dynamic instrumentation, with specific capabilities for Objective-C runtime manipulation.

```mermaid
flowchart TD
    A["Frida Script"] --> B["ObjC.available"]
    A --> C["ObjC.classes.NSUserDefaults"]
    A --> D["ObjC.classes.MyClass['- sensitiveMethod:'].implementation"]
    A --> E["Interceptor.attach()"]
    E --> F["onEnter callback"]
    E --> G["onLeave callback"]
    A --> H["ObjC.Object(ptr)"]
```

Sources: N/A (Standard Frida usage patterns)

Example Frida script for method interception:

```javascript
// Hook an Objective-C method
Interceptor.attach(ObjC.classes.LoginManager["- validateCredentials:withPassword:"].implementation, {
    onEnter: function(args) {
        // args[0] is 'self', args[1] is 'SEL', args[2] is first method argument
        var username = ObjC.Object(args[2]).toString();
        var password = ObjC.Object(args[3]).toString();
        console.log("Login attempt: " + username + " / " + password);
    },
    onLeave: function(retval) {
        // Force authentication to succeed
        retval.replace(1);
    }
});
```

## Practical Runtime Analysis Scenarios

### Bypassing Jailbreak Detection

Jailbreak detection methods often rely on file existence checks, process verification, and runtime environment analysis. Runtime manipulation can bypass these mechanisms.

```mermaid
flowchart TD
    A["Identify Detection Methods"] --> B["JailbreakDetection class"]
    B --> C["isJailbroken method"]
    C --> D1["fileExistsAtPath checks"]
    C --> D2["canOpenURL check for cydia://"]
    C --> D3["env variable checks"]
    C --> D4["dyld image checks"]
    A --> E["Hook Detection Methods"]
    E --> F["Return false"]
```

Sources: N/A (Common jailbreak detection patterns)

Example approach:

1. Use class introspection to find jailbreak detection classes
2. Identify detection methods (often named like `isJailbroken`, `checkDeviceIntegrity`)
3. Use method swizzling or function hooking to force these methods to return `false`

### Extracting Cryptographic Keys

Applications often contain hardcoded cryptographic keys or implement custom encryption that can be analyzed through runtime inspection.

```mermaid
flowchart TD
    A["Find Crypto Classes"] --> B["EncryptionManager"]
    B --> C["encryptData:withKey:"]
    B --> D["decryptData:withKey:"]
    A --> E["Hook Methods"]
    E --> F["Log Keys and IVs"]
    E --> G["Capture Plain/Cipher Text"]
```

Sources: N/A (Common encryption handling patterns)

Typical approach:

1. Identify classes with "Crypt", "Secure", "AES", etc. in their names
2. Hook encryption/decryption methods to log keys and inputs/outputs
3. Look for key derivation methods that might compute keys from other values
4. Extract hardcoded keys from memory during runtime

### Analyzing Network Security

Runtime analysis enables examination of network request creation before encryption or TLS takes effect.

```mermaid
flowchart TD
    A["Network Stack Analysis"] --> B["AFNetworking or NSURLSession"]
    B --> C["Hook Request Creation"]
    C --> D["Log Request Details"]
    B --> E["Hook -connection:willSendRequestForAuthenticationChallenge:"]
    E --> F["SSL Pinning Bypass"]
    B --> G["Hook Response Processing"]
    G --> H["Log Response Data"]
```

Sources: N/A (Common networking patterns)

Implementation approach:

1. Identify networking classes (often wrappers around `NSURLSession` or `AFNetworking`)
2. Hook request creation methods to log URLs, headers, and body data
3. Hook authentication methods to bypass certificate pinning
4. Hook response handling methods to capture data before processing

## Advanced Runtime Analysis Techniques

### Dynamic Subclassing

Creating new classes at runtime allows for powerful runtime modifications beyond simple method swizzling.

```mermaid
flowchart TD
    A["objc_allocateClassPair"] --> B["Create New Subclass"]
    B --> C["class_addMethod"]
    B --> D["class_addIvar"]
    B --> E["class_addProperty"]
    B --> F["class_addProtocol"]
    B --> G["objc_registerClassPair"]
    G --> H["Runtime Class Registration"]
    H --> I["object_setClass"]
    I --> J["Dynamically Change Object Class"]
```

Sources: N/A (Standard runtime class creation APIs)

Example use cases:

1. Replacing entire classes while maintaining compatibility
2. Adding logging functionality to all methods of a class
3. Implementing missing functionality in third-party libraries
4. Creating proxy objects that intercept all method calls

### Method Implementation Replacement

Unlike swizzling, direct IMP replacement allows more targeted function hooking.

```mermaid
flowchart TD
    A["Find Method"] --> B["class_getInstanceMethod"]
    B --> C["method_getImplementation"]
    C --> D["method_setImplementation"]
    D --> E["Store Original Implementation"]
    E --> F["Call Original from Replacement"]
```

Sources: N/A (Standard method implementation replacement pattern)

Implementation approach:

```objective-c
// Direct method replacement
Method method = class_getInstanceMethod(targetClass, @selector(methodName));
IMP originalImp = method_getImplementation(method);
IMP newImp = imp_implementationWithBlock(^(id self, ...) {
    // Custom functionality
    // Call original implementation when needed
    return ((ReturnType (*)(id, SEL, ...))originalImp)(self, @selector(methodName), ...);
});
method_setImplementation(method, newImp);
```

## Security Implications and Countermeasures

Reverse engineers should be aware of countermeasures that applications may employ to hinder runtime analysis.

```mermaid
flowchart TD
    A["Runtime Protection Methods"] --> B["Anti-Swizzling"]
    A --> C["Symbol Obfuscation"]
    A --> D["Integrity Checks"]
    A --> E["Anti-Debugging"]
    
    B --> B1["IMP Verification"]
    B --> B2["Method Signature Checks"]
    
    C --> C1["Selector Encryption"]
    C --> C2["Class Name Mangling"]
    
    D --> D1["Class/Method Hash Verification"]
    D --> D2["Binary Integrity Checks"]
    
    E --> E1["ptrace Detection"]
    E --> E2["Debugger Attachment Checks"]
```

Sources: N/A (Common runtime protection techniques)

Common countermeasures include:

1. **Method swizzling detection**: Applications may store and verify method IMPs
2. **Symbol obfuscation**: Renaming classes and methods to hinder identification
3. **Binary integrity checks**: Verifying code signatures or checksums at runtime
4. **Anti-debugging**: Detecting debugger attachment and terminating execution
5. **Runtime environment checks**: Looking for Frida, Cycript, or other tools

## Conclusion

The Objective-C runtime provides a rich environment for reverse engineering iOS applications due to its dynamic nature. By understanding the runtime structures and leveraging appropriate tools, reverse engineers can inspect, modify, and monitor application behavior at runtime, revealing internal application logic and security mechanisms.

Effective runtime analysis requires a combination of technical knowledge about the Objective-C language, runtime system internals, and practical experience with analysis tools. This knowledge, combined with strategic application of the techniques outlined in this document, enables comprehensive dynamic analysis of iOS applications.

---

