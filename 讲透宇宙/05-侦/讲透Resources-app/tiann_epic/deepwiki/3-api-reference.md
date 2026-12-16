<!-- source: DeepWiki mcp.deepwiki.com · repo tiann/epic · page 3 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [library/build.gradle](library/build.gradle)
- [library/src/main/java/com/taobao/android/dexposed/utility/Logger.java](library/src/main/java/com/taobao/android/dexposed/utility/Logger.java)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the Epic API, which enables runtime method hooking in Android applications. Epic is a powerful runtime Aspect-Oriented Programming (AOP) framework that allows for non-invasive interception and modification of Java method calls at runtime.

This reference covers the public API that developers will use to implement method hooking in their applications. For information about the internal implementation details, see [Implementation Details](#4), and for practical guidance on using Epic in projects, see [Usage Guide](#5).

## API Components Overview

The Epic API consists of several core components that work together to provide method hooking functionality:

```mermaid
classDiagram
    class DexposedBridge {
        +findAndHookMethod(Class, String, Object...)
        +hookAllConstructors(Class, XC_MethodHook)
        +findAndHookConstructor(Class, Object...)
        +handleHookedArtMethod(Object, Object, Object[])
    }
    
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam)
        #afterHookedMethod(MethodHookParam)
        +callOriginalMethod(MethodHookParam)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +Throwable throwable
        +setResult(Object)
        +setThrowable(Throwable)
        +hasThrowable()
        +getResult()
    }
    
    class Epic {
        -Map backupMethodsMapping
        -Map originSigs
        +hookMethod(Method)
        +hookMethod(Constructor)
        +getMethodInfo(long)
    }
    
    DexposedBridge --> XC_MethodHook : uses
    DexposedBridge --> MethodHookParam : creates
    DexposedBridge --> Epic : calls
    XC_MethodHook --> MethodHookParam : manipulates
```

Sources: [README.md:52-96](), [README_cn.md:29-76]()

## API Flow

The following diagram illustrates the typical flow when using the Epic API to hook methods:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Bridge as "DexposedBridge"
    participant Hook as "XC_MethodHook"
    participant Epic as "Epic Core"
    participant Original as "Original Method"
    
    App->>Bridge: findAndHookMethod(Class, methodName, callback)
    Bridge->>Epic: hookMethod(Method/Constructor)
    Epic-->>Bridge: Success/Failure
    
    Note over App, Original: Later, when method is called...
    
    App->>Original: Call method()
    Original->>Bridge: Intercept and redirect
    Bridge->>Hook: beforeHookedMethod(param)
    Hook-->>Bridge: Modified parameters (optional)
    
    alt Original method is called
        Bridge->>Original: Call with (possibly modified) parameters
        Original-->>Bridge: Return result
    else Original method is skipped
        Note over Bridge: Skip original method
    end
    
    Bridge->>Hook: afterHookedMethod(param)
    Hook-->>Bridge: Modified result (optional)
    Bridge-->>App: Return (possibly modified) result
```

Sources: [README.md:52-96](), [README_cn.md:29-76]()

## Core API Classes

### DexposedBridge

The `DexposedBridge` class serves as the main entry point for using Epic. It provides methods for hooking Java methods and constructors.

#### Methods

| Method | Description |
|--------|-------------|
| `findAndHookMethod(Class<?> clazz, String methodName, Object... parameterTypesAndCallback)` | Finds and hooks a method of the specified class with the given name and parameter types. The last argument should be an instance of `XC_MethodHook`. |
| `hookAllConstructors(Class<?> clazz, XC_MethodHook callback)` | Hooks all constructors of the specified class. |
| `findAndHookConstructor(Class<?> clazz, Object... parameterTypesAndCallback)` | Finds and hooks a constructor of the specified class with the given parameter types. The last argument should be an instance of `XC_MethodHook`. |
| `handleHookedArtMethod(Object artMethod, Object thisObject, Object[] args)` | Internal method that handles the invocation of a hooked method. This is called by the framework and generally should not be called directly. |

#### Usage Example

```java
// Hook the Thread class's run method
DexposedBridge.findAndHookMethod(Thread.class, "run", new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " is starting");
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " has finished");
    }
});

// Hook all constructors of the Thread class
DexposedBridge.hookAllConstructors(Thread.class, new XC_MethodHook() {
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " was created");
    }
});
```

Sources: [README.md:52-83](), [README_cn.md:29-58]()

### XC_MethodHook

The `XC_MethodHook` class defines callbacks for hooked methods. Subclass this to implement your own hook behavior.

#### Methods

| Method | Description |
|--------|-------------|
| `beforeHookedMethod(MethodHookParam param)` | Called before the hooked method is executed. Override this to perform operations before the original method. |
| `afterHookedMethod(MethodHookParam param)` | Called after the hooked method is executed. Override this to perform operations after the original method. |

#### Usage Example

See the examples in the DexposedBridge section above, which demonstrate subclassing `XC_MethodHook` and implementing its callback methods.

Sources: [README.md:52-67](), [README_cn.md:29-43]()

### MethodHookParam

The `MethodHookParam` class contains information about the hooked method call, allowing you to access and modify parameters, the return value, and handle exceptions.

#### Properties

| Property | Description |
|----------|-------------|
| `thisObject` | The object instance on which the method was called (null for static methods). |
| `args` | An array of the arguments passed to the method. |
| `result` | The result of the method call. This can be modified in `afterHookedMethod`. |
| `throwable` | Any exception thrown by the method. This can be modified in `afterHookedMethod`. |

#### Methods

| Method | Description |
|--------|-------------|
| `setResult(Object result)` | Sets a custom result that will be returned to the caller. |
| `setThrowable(Throwable throwable)` | Sets a custom exception that will be thrown to the caller. |
| `hasThrowable()` | Returns whether the method threw an exception. |
| `getResult()` | Gets the current result of the method call. |

#### Usage Example

```java
DexposedBridge.findAndHookMethod(SomeClass.class, "someMethod", String.class, int.class, new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        // Get the parameters
        String stringArg = (String) param.args[0];
        int intArg = (int) param.args[1];
        
        // Modify a parameter
        param.args[0] = stringArg + " (modified)";
        
        // Skip the original method and return a custom result
        param.setResult("Custom result");
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        // Check if the method threw an exception
        if (param.hasThrowable()) {
            // Handle or modify the exception
            param.setThrowable(new RuntimeException("Custom exception"));
        } else {
            // Get and modify the result
            Object originalResult = param.getResult();
            param.setResult("Modified: " + originalResult);
        }
    }
});
```

Sources: [README.md:52-67](), [README_cn.md:29-43]()

## Internal API Components

While the following components are part of Epic's internal implementation, understanding them can be helpful for advanced usage:

```mermaid
classDiagram
    class Epic {
        -Map backupMethodsMapping
        -Map originSigs
        -Map scripts
        +hookMethod(Method)
        +hookMethod(Constructor)
        +getMethodInfo(long)
    }
    
    class ArtMethod {
        -long address
        +static of(Method) ArtMethod
        +static of(Constructor) ArtMethod
        +backup() ArtMethod
        +compile() boolean
        +getEntryPointFromQuickCompiledCode() long
        +setEntryPointFromQuickCompiledCode(long) void
        +makePrivate() void
    }
    
    class Entry {
        +static onHookInt(Object, Object, Object[])
        +static onHookVoid(Object, Object, Object[])
        +static referenceBridge(int, int, int)
        +static getBridgeMethod(Class)
    }
    
    class EpicNative {
        +static get(long, int) byte[]
        +static put(byte[], long) void
        +static getMethodAddress(Method) long
        +static compileMethod(Method) boolean
        +static suspendAll() long
        +static resumeAll(long) void
        +static activateNative(long, long, long, long, byte[]) boolean
    }
    
    Epic --> ArtMethod : manages
    Epic --> Entry : uses
    ArtMethod --> EpicNative : calls
    Entry --> EpicNative : calls
```

### Epic

The `Epic` class is the core implementation of the method hooking mechanism. It's used internally by `DexposedBridge`.

#### Methods

| Method | Description |
|--------|-------------|
| `hookMethod(Method method)` | Hooks a Java method. |
| `hookMethod(Constructor constructor)` | Hooks a Java constructor. |
| `getMethodInfo(long address)` | Gets information about a method at the specified memory address. |

### ArtMethod

The `ArtMethod` class represents methods in the ART runtime. It provides low-level access to method properties.

#### Methods

| Method | Description |
|--------|-------------|
| `of(Method method)` | Creates an ArtMethod instance for a Java method. |
| `of(Constructor constructor)` | Creates an ArtMethod instance for a Java constructor. |
| `backup()` | Creates a backup of the method for later restoration. |
| `compile()` | Forces compilation of the method. |
| `getEntryPointFromQuickCompiledCode()` | Gets the entry point of the compiled method. |
| `setEntryPointFromQuickCompiledCode(long entryPoint)` | Sets the entry point of the compiled method. |
| `makePrivate()` | Changes the method's access flags to make it private. |

Sources: [library/build.gradle:1-59]()

## Limitations and Compatibility

### Supported Android Versions and Architectures

Epic supports:
- Android versions: 5.0 (Lollipop) to 11
- Architectures: ARM Thumb-2 and ARM64

Not supported:
- ARM32
- x86
- x86_64
- MIPS
- MIPS64
- Android emulator (due to architecture limitations)

### Known Issues

1. **Short methods**: Methods with instruction lengths less than 8 bytes on Thumb-2 or less than 16 bytes on ARM64 cannot be hooked.
2. **Fully inlined methods**: Methods that are fully inlined by the compiler cannot be hooked.

Sources: [README.md:103-111](), [README_cn.md:80-87]()

## Logger Utility

The Epic framework includes a Logger utility class for debugging purposes:

```java
// Usage example
Logger.d("TAG", "Debug message");
Logger.i("TAG", "Info message");
Logger.w("TAG", "Warning message");
Logger.e("TAG", "Error message");
```

Note that most logging is only active when the `DEBUG` flag is set to true.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Logger.java:1-42]()

## Dependencies

Epic depends on the following external libraries:
- FreeReflection (v3.1.0) - For reflection operations
- Exposed XposedAPI (v0.4.5) - For Xposed-compatible API

Sources: [library/build.gradle:42-46]()

---

