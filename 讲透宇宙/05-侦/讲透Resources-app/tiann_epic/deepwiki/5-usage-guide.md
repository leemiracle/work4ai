<!-- source: DeepWiki mcp.deepwiki.com · repo tiann/epic · page 5 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [app/build.gradle](app/build.gradle)
- [library/build.gradle](library/build.gradle)

</details>



This document provides comprehensive instructions for using the Epic framework in Android applications. Epic is a runtime AOP (Aspect-Oriented Programming) framework for Android that enables method hooking at the virtual machine level. For theoretical information about how Epic works internally, see [System Architecture](#2).

## Integration

### Adding Epic to Your Project

To include Epic in your Android project, add it as a Gradle dependency:

```groovy
dependencies {
    compile 'com.github.tiann:epic:0.11.2'
}
```

Epic requires minimal setup, with no annotation processors, bytecode weavers, or complex configurations needed.

Sources: [README.md:35-41](), [README_cn.md:11-21](), [library/build.gradle:42-46]()

## Basic Usage Flow

When using Epic, you typically follow this process:

```mermaid
graph TD
    A["Add Epic dependency"] --> B["Import DexposedBridge and XC_MethodHook"]
    B --> C["Create method hook callback"]
    C --> D["Implement before/after hook methods"]
    D --> E["Use DexposedBridge to hook target method"]
    E --> F["Method gets intercepted at runtime"]
```

Sources: [README.md:45-49](), [README_cn.md:24-29]()

## Core Components

The primary classes you'll work with when using Epic:

```mermaid
classDiagram
    class DexposedBridge {
        +findAndHookMethod(Class, String, Object...)
        +hookAllConstructors(Class, XC_MethodHook)
        +hookMethod(Member, XC_MethodHook)
    }
    
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam)
        #afterHookedMethod(MethodHookParam)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +Throwable throwable
        +setResult(Object)
        +setThrowable(Throwable)
    }
    
    DexposedBridge ..> XC_MethodHook : uses
    XC_MethodHook ..> MethodHookParam : operates on
```

Sources: [README.md:53-67](), [README_cn.md:29-43]()

## Hooking Methods

### Basic Method Hooking

To hook a specific method, use `DexposedBridge.findAndHookMethod()`:

```java
DexposedBridge.findAndHookMethod(
    TargetClass.class,       // Class containing the method
    "methodName",            // Name of the method to hook
    paramType1.class,        // Parameter types (if any)
    paramType2.class,
    new XC_MethodHook() {    // Hook callback
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            // Code executed before the original method
            // Access method parameters via param.args
            // Access the object instance via param.thisObject (for instance methods)
        }

        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // Code executed after the original method
            // Access the return value via param.result
            // Modify the return value with param.setResult(newValue)
        }
    }
);
```

Sources: [README.md:52-83](), [README_cn.md:29-59]()

### Hooking Constructors

To hook all constructors of a class:

```java
DexposedBridge.hookAllConstructors(
    TargetClass.class,
    new XC_MethodHook() {
        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // The newly constructed object is available as param.thisObject
        }
    }
);
```

Sources: [README.md:69-81](), [README_cn.md:45-57]()

## Method Hook Execution Flow

When a hooked method is called, the execution follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Hook as "Epic Hook"
    participant Original as "Original Method"
    
    App->>Hook: Method call
    Hook->>Hook: Execute beforeHookedMethod
    opt No early return set
        Hook->>Original: Call original method
        Original-->>Hook: Return result
    end
    Hook->>Hook: Execute afterHookedMethod
    Hook-->>App: Return (possibly modified) result
```

Sources: [README.md:48-67](), [README_cn.md:29-43]()

## Common Use Cases

### Example 1: Monitoring Thread Creation and Destruction

This example shows how to track the creation and lifecycle of all Java threads in your application:

```java
// Hook Thread constructors
DexposedBridge.hookAllConstructors(Thread.class, new XC_MethodHook() {
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Class<?> clazz = thread.getClass();
        if (clazz != Thread.class) {
            // Also hook custom Thread subclasses
            DexposedBridge.findAndHookMethod(clazz, "run", new ThreadMethodHook());
        }
        Log.d(TAG, "Thread: " + thread.getName() + " created.");
    }
});

// Hook Thread.run method
DexposedBridge.findAndHookMethod(Thread.class, "run", new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Thread t = (Thread) param.thisObject;
        Log.i(TAG, "Thread " + t.getName() + " started running");
    }

    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread t = (Thread) param.thisObject;
        Log.i(TAG, "Thread " + t.getName() + " finished execution");
    }
});
```

Sources: [README.md:52-83](), [README_cn.md:29-59]()

### Example 2: Intercepting Dex File Loading

This example demonstrates how to monitor when dex files are loaded in your application:

```java
DexposedBridge.findAndHookMethod(
    DexFile.class,
    "loadDex",
    String.class, String.class, int.class,
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            String dex = (String) param.args[0];
            String odex = (String) param.args[1];
            Log.i(TAG, "Loading dex file: " + dex + ", output: " + odex);
        }
    }
);
```

Sources: [README.md:85-96](), [README_cn.md:67-76]()

## Limitations and Compatibility

### Device and Android Version Compatibility

Epic supports:
- Android versions 5.0 (Lollipop) through 11
- Architectures: ARM Thumb-2 and ARM64
- Does not support: x86, x86_64, MIPS, and emulators

### Technical Limitations

1. **Short Methods**: Methods with fewer than 8 bytes of instructions on Thumb-2 or 16 bytes on ARM64 cannot be hooked.
2. **Inlined Methods**: Methods that are fully inlined by the compiler cannot be intercepted.

Sources: [README.md:101-111](), [README_cn.md:79-87](), [library/build.gradle:14-18]()

## Best Practices

### Performance Considerations

Method hooking introduces overhead, especially for frequently called methods. Consider these guidelines:

1. Avoid hooking performance-critical methods when possible
2. Keep hook implementations lightweight, especially in `beforeHookedMethod`
3. Only call the original method when necessary

### Debugging Hook Issues

If your hooks aren't working as expected:

1. Verify the method signature (parameter types must match exactly)
2. Check if the method is eligible for hooking (not too short, not inlined)
3. Implement error handling in your hook callbacks to catch exceptions
4. Use logging in hooks to trace execution flow

Sources: [README.md:114-119]()

## Conclusion

Epic provides a powerful way to intercept and modify method calls at runtime without modifying application code. By following this guide, you should be able to integrate Epic into your project and implement various method hooks for debugging, monitoring, or enhancing your application's functionality.

For more detailed information about the internal architecture of Epic, see [System Architecture](#2) and [Method Hooking Mechanism](#2.1).

---

