<!-- source: DeepWiki mcp.deepwiki.com · repo tiann/epic · page 6 Development and Debugging · fetched 2026-11-16 -->

# Development and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/me/weishu/epic/samples/tests/TestCase.java](app/src/main/java/me/weishu/epic/samples/tests/TestCase.java)
- [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java](app/src/main/java/me/weishu/epic/samples/tests/TestManager.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java)
- [library/proguard-rules.pro](library/proguard-rules.pro)
- [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java](library/src/main/java/com/taobao/android/dexposed/utility/Debug.java)

</details>



This page provides technical guidance for developers who want to contribute to the Epic framework or debug issues when using it. It covers the development environment, debugging tools, testing framework, and common troubleshooting scenarios for Epic's method hooking system.

For information about the general usage of Epic in Android projects, refer to the [Usage Guide](#5) page. For detailed API reference information, see the [API Reference](#3) page.

## Development Environment Setup

Epic is structured as a standard Android project with a library module (containing the core Epic framework) and an app module (containing sample applications and tests).

```mermaid
graph TD
    subgraph "Project Structure"
        Root["Epic Repository"]
        LibModule["library/ - Core Framework"]
        AppModule["app/ - Sample and Tests"]
        
        Root --> LibModule
        Root --> AppModule
        
        LibModule --> JavaComponent["Java Components<br>(Epic Core, DexposedBridge)"]
        LibModule --> NativeComponent["Native Components<br>(JNI Implementation)"]
        
        AppModule --> SampleApp["Sample Application"]
        AppModule --> TestFramework["Testing Framework"]
    end
```

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java]()

### Building the Project

The project uses standard Android build tools. The library module has specific ProGuard rules to maintain the functionality in release builds:

- Preserves signatures, source files, line numbers, and exceptions
- Keeps all classes in the core packages
- Removes logging in release mode

Sources: [library/proguard-rules.pro:26-37]()

## Debugging Tools

Epic provides several debugging utilities to assist with development and troubleshooting.

### Debug Mode and Logging

The framework provides a central `Debug` class with utilities for debugging, controlled by the `DEBUG` flag which is tied to `BuildConfig.DEBUG`:

```mermaid
classDiagram
    class Debug {
        +boolean DEBUG
        +String addrHex(long)
        +String longHex(long)
        +String intHex(int)
        +String byteHex(byte)
        +String dump(byte[], long)
        +String hexdump(byte[], long)
        +String methodDescription(Method)
        +void dumpMaps()
    }
```

These utilities help developers inspect memory addresses, byte arrays, method descriptions, and process memory maps.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:30-118]()

### Release vs. Debug Mode

Debug information is only available in debug builds. In release mode:
- Detailed logging is removed via ProGuard rules
- Debug information methods return a placeholder text: `"none in release mode"`

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:33-41](), [library/proguard-rules.pro:31-41]()

### Method Inspection

Epic includes utilities to inspect method-specific details:

```java
Debug.methodDescription(method)
```

This provides information about a method including:
- Declaring class name
- Method name
- Entry point address (from compiled code)
- Memory address of the ArtMethod structure

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:93-97]()

### Memory Mapping

For low-level debugging of native components, Epic can dump the process memory map:

```java
Debug.dumpMaps()
```

This reads and logs the contents of `/proc/self/maps`, which shows the memory layout of the process including all loaded libraries.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:99-118]()

## Testing Framework

Epic includes a comprehensive testing framework to verify its functionality across different scenarios.

### Test Structure

```mermaid
classDiagram
    class TestManager {
        -static TestManager sManager
        -List~TestSuite~ suites
        +static TestManager getInstance()
        +void addSuite(TestSuite)
        +List~TestSuite~ getAllSuites()
        -void initAllSuites()
    }
    
    class TestSuite {
        -String name
        -List~TestCase~ cases
        +TestSuite(String)
        +void addCase(TestCase)
        +List~TestCase~ getAllCases()
    }
    
    class TestCase {
        #String name
        +TestCase(String)
        +abstract void test()
        +abstract boolean predicate()
        +boolean validate()
        +String getName()
    }
    
    TestManager "1" --> "*" TestSuite : contains
    TestSuite "1" --> "*" TestCase : contains
```

The testing framework is organized into:
- `TestManager`: Singleton that manages all test suites
- `TestSuite`: Collection of related test cases
- `TestCase`: Individual test with implementation and validation logic

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:72-198](), [app/src/main/java/me/weishu/epic/samples/tests/TestCase.java:11-41]()

### Test Categories

Epic's tests are organized into several categories:

1. **Return Value Tests**: Test hooking methods with different return types
   - Primitive types (int, long, float, double, boolean, etc.)
   - Object types (String, arrays, custom objects)
   - Void methods

2. **Arguments Tests**: Test methods with different parameter combinations
   - Various combinations of primitive types
   - Object parameters

3. **Invocation Type Tests**: Test different method invocation patterns
   - Constructor invocation

4. **Custom Tests**: Test specific hooking scenarios
   - Activity lifecycle methods
   - Thread monitoring
   - Multi-callback scenarios
   - Garbage collection interactions
   - Version-specific behaviors

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:93-197]()

### Version-Specific Tests

The test framework conditionally includes tests based on Android version:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
    // Nougat-specific tests
    CaseManager.getInstance().getCase(Case11_SuspendAll.class);
    CaseManager.getInstance().getCase(Case14_GC.class);
}

if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    // Oreo-specific tests
    CaseManager.getInstance().getCase(Case13_FastNative.class);
}
```

This ensures that version-specific features are only tested on compatible devices.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:169-177]()

### Test Target Class

The `Target` class serves as the primary target for method hooking during tests:

```mermaid
classDiagram
    class Target {
        +Target()
        +int test1(Object, int)
        +int returnConst(int)
        +int add(int, int)
        +int plus(int, int)
        +int test3(Object, int)
        +static int test4(int)
        +static float add(int, float)
        +static int test2(Object, int)
        +long longRunMethod()
        +static void validate()
    }
```

This class provides various method signatures for testing different hooking scenarios, including:
- Instance methods vs. static methods
- Methods with different parameter types
- Methods with different return types
- Methods with the same name but different signatures (overloading)
- Long-running methods for testing thread suspension

Sources: [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java:15-85]()

## Common Debugging Scenarios

### Runtime Method Compilation Status

Epic's hooking can be affected by whether a method is compiled (JIT) or interpreted. The framework provides utilities to check a method's compilation status:

```java
Method method = getClass().getEnclosingMethod();
long entry = ArtMethod.of(method).getEntryPointFromQuickCompiledCode();
if (entry != ArtMethod.getQuickToInterpreterBridge()) {
    Log.w("mylog", "method compiled....");
}
```

This code checks if a method is using the quick-to-interpreter bridge (interpreted) or has been compiled.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java:25-31]()

### Fast Native Methods (Android O+)

On Android Oreo and above, Epic needs special handling for "fast native" methods:

```java
// Only run on Android Oreo or higher
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    CaseManager.getInstance().getCase(Case13_FastNative.class);
}
```

The `Case13_FastNative` test provides a specific test case for this scenario.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:175-177](), [app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java:13-28]()

### Thread Suspension (Android N+)

On Android Nougat and above, Epic can suspend all threads during certain operations:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
    CaseManager.getInstance().getCase(Case11_SuspendAll.class);
    CaseManager.getInstance().getCase(Case14_GC.class);
}
```

This functionality is important for operations that need to modify code that might be executing in other threads.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:169-172]()

## Troubleshooting

### Validating Hooks

The framework uses a validation mechanism to verify that hooks are working correctly:

```java
public boolean validate() {
    boolean validate;
    try {
        validate = predicate();
    } catch (Throwable e) {
        validate = false;
        Log.e(TAG, "error happened:", e);
    }
    if (!validate) {
        Toast.makeText(MainApplication.getAppContext(), "测试不通过。", Toast.LENGTH_SHORT).show();
    }
    return validate;
}
```

Each test case implements a `predicate()` method that returns true if the test passes and false otherwise. The `validate()` method calls this predicate and handles any exceptions.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestCase.java:24-36]()

### Diagnosing Method Compilation Issues

When a method is not being hooked correctly, check its compilation status:

```java
long entry = ArtMethod.of(method).getEntryPointFromQuickCompiledCode();
Log.i("mylog", method + "entry: point: 0x" + Long.toHexString(entry));
```

This can help determine if the method is using the expected entry point.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java:78-83]()

## Architecture-Specific Considerations

Epic supports multiple CPU architectures (ARM, ARM64, x86), and each may have specific debugging considerations. When debugging architecture-specific issues, the framework provides utilities to handle architecture detection:

```java
if (Runtime.is64Bit()) {
    return longHex(i);  // 64-bit format
} else {
    return intHex((int) i);  // 32-bit format
}
```

This code adjusts the hexadecimal representation based on the CPU architecture.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:44-48]()