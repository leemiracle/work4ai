<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 5 Java Runtime Library · fetched 2026-11-17 -->

# Java Runtime Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jcl/src/java.base/share/classes/com/ibm/oti/util/ExternalMessages-MasterIndex.properties](jcl/src/java.base/share/classes/com/ibm/oti/util/ExternalMessages-MasterIndex.properties)
- [jcl/src/java.base/share/classes/java/lang/Access.java](jcl/src/java.base/share/classes/java/lang/Access.java)
- [jcl/src/java.base/share/classes/java/lang/Class.java](jcl/src/java.base/share/classes/java/lang/Class.java)
- [jcl/src/java.base/share/classes/java/lang/ClassLoader.java](jcl/src/java.base/share/classes/java/lang/ClassLoader.java)
- [jcl/src/java.base/share/classes/java/lang/System.java](jcl/src/java.base/share/classes/java/lang/System.java)
- [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java](jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java)
- [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandles.java](jcl/src/java.base/share/classes/java/lang/invoke/MethodHandles.java)
- [jcl/src/java.base/share/classes/java/lang/invoke/MethodType.java](jcl/src/java.base/share/classes/java/lang/invoke/MethodType.java)
- [jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java](jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java)
- [runtime/bcutil/ConstantPoolMap.cpp](runtime/bcutil/ConstantPoolMap.cpp)
- [runtime/bcutil/ConstantPoolMap.hpp](runtime/bcutil/ConstantPoolMap.hpp)
- [runtime/include/vendor_version.h](runtime/include/vendor_version.h)
- [runtime/jcl/common/java_lang_Class.cpp](runtime/jcl/common/java_lang_Class.cpp)
- [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp](runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp)
- [runtime/jcl/common/reflecthelp.c](runtime/jcl/common/reflecthelp.c)
- [runtime/jcl/common/sun_misc_Unsafe.cpp](runtime/jcl/common/sun_misc_Unsafe.cpp)
- [runtime/jcl/common/system.c](runtime/jcl/common/system.c)
- [runtime/jcl/common/vm_scar.c](runtime/jcl/common/vm_scar.c)
- [runtime/jcl/uma/java_dyn_methodhandle_exports.xml](runtime/jcl/uma/java_dyn_methodhandle_exports.xml)
- [runtime/jcl/uma/java_dyn_methodhandle_objects.xml](runtime/jcl/uma/java_dyn_methodhandle_objects.xml)
- [runtime/jcl/uma/java_lang_invoke_MethodHandleNatives_exports.xml](runtime/jcl/uma/java_lang_invoke_MethodHandleNatives_exports.xml)
- [runtime/jcl/uma/se11_exports.xml](runtime/jcl/uma/se11_exports.xml)
- [runtime/jcl/uma/se15_exports.xml](runtime/jcl/uma/se15_exports.xml)
- [runtime/jcl/uma/se7_objects.xml](runtime/jcl/uma/se7_objects.xml)
- [runtime/jcl/uma/se829_exports.xml](runtime/jcl/uma/se829_exports.xml)
- [runtime/jcl/uma/sun_misc_Unsafe_exports.xml](runtime/jcl/uma/sun_misc_Unsafe_exports.xml)
- [runtime/jvmti/jvmtiClass.c](runtime/jvmti/jvmtiClass.c)
- [runtime/oti/util_api.h](runtime/oti/util_api.h)
- [runtime/util/hshelp.c](runtime/util/hshelp.c)
- [runtime/util/optinfo.c](runtime/util/optinfo.c)
- [runtime/util/vmargs.c](runtime/util/vmargs.c)
- [runtime/vm/lookupmethod.c](runtime/vm/lookupmethod.c)
- [runtime/vm/visible.c](runtime/vm/visible.c)
- [runtime/vm/vmprops.c](runtime/vm/vmprops.c)
- [test/functional/Java8andUp/src/org/openj9/test/vmArguments/VmArgumentTests.java](test/functional/Java8andUp/src/org/openj9/test/vmArguments/VmArgumentTests.java)
- [test/functional/TestUtilities/src/org/openj9/test/util/HelloWorld.java](test/functional/TestUtilities/src/org/openj9/test/util/HelloWorld.java)

</details>



The Java Runtime Library in Eclipse OpenJ9 provides the core Java class implementations and native method interfaces that bridge between Java applications and the underlying JVM. This page describes the architecture and key components of the Java runtime library, focusing on how standard Java classes are implemented and how they interact with native code.

For information about the VM core components themselves, see [VM Core Architecture](#2). For details about JIT compilation, see [JIT Compiler System](#3). For memory management implementation details, see [Memory Management](#4).

## Overview

The Java Runtime Library primarily consists of:

1. Core class implementations for the standard Java API
2. Native method interfaces that connect Java code to JVM functions
3. Method handles and invocation mechanisms
4. System property management
5. Class loading mechanisms

```mermaid
graph TD
    classDef nocolor stroke:#333,stroke-width:1px
    
    subgraph JRE["Java Runtime Library"]
        CoreClasses["Core Java Classes"]
        NativeMethods["Native Method Interfaces"]
        MethodHandles["Method Handles & Invocation"]
        SystemProps["System Properties"]
        ClassLoading["Class Loading"]
    end
    
    App["Java Application"] --> CoreClasses
    
    CoreClasses --> NativeMethods
    NativeMethods --> VMCore["VM Core"]
    
    CoreClasses --> MethodHandles
    MethodHandles --> NativeMethods
    
    CoreClasses --> SystemProps
    SystemProps --> NativeMethods
    
    CoreClasses --> ClassLoading
    ClassLoading --> NativeMethods
    
    class JRE,CoreClasses,NativeMethods,MethodHandles,SystemProps,ClassLoading,App,VMCore nocolor
```

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java](), [jcl/src/java.base/share/classes/java/lang/System.java](), [runtime/jcl/common/system.c](), [jcl/src/java.base/share/classes/java/lang/ClassLoader.java]()

## Core Java Classes Implementation

The Java Runtime Library provides implementations of the standard Java API classes. These classes are typically split between Java code and native methods implemented in C/C++.

### Key Java Classes

The most fundamental Java classes are implemented with a combination of Java code and native methods:

| Class | Purpose | Key Native Components |
|-------|---------|----------------------|
| `java.lang.Object` | Base class for all objects | Object allocation, synchronization, native hashCode |
| `java.lang.Class` | Represents Java classes | Class loading, reflection support, metadata |
| `java.lang.System` | System operations and properties | System properties, I/O stream setup, security |
| `java.lang.ClassLoader` | Class loading and resolution | Native class definition and resolution |
| `java.lang.invoke.*` | Method handle framework | JVM method invocation support |

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java](), [jcl/src/java.base/share/classes/java/lang/System.java](), [jcl/src/java.base/share/classes/java/lang/ClassLoader.java](), [runtime/jcl/common/java_lang_Class.cpp]()

### Native Method Integration

Native methods in the Java Runtime Library use JNI (Java Native Interface) to connect Java code to C/C++ implementations. The native code is organized in C/C++ files that correspond to the Java classes they support.

```mermaid
graph TB
    classDef nocolor stroke:#333,stroke-width:1px
    
    JavaClass["Java Class\n(e.g., java.lang.System)"] --> NativeMethod["Native Method Declaration\n(e.g., native void arraycopy())"]
    
    NativeMethod --> JNIImplementation["JNI Implementation\n(e.g., Java_java_lang_System_arraycopy)"]
    
    JNIImplementation --> VMFunction["VM Internal Function\n(e.g., memcpy or specialized implementation)"]
    
    class JavaClass,NativeMethod,JNIImplementation,VMFunction nocolor
```

Sources: [runtime/jcl/common/system.c](), [runtime/jcl/common/java_lang_Class.cpp](), [runtime/jcl/common/reflecthelp.c]()

## Method Handles and Invocation Framework

The method handles framework (`java.lang.invoke` package) provides a more flexible and efficient way to call methods than reflection. This is a critical component used by language features like lambda expressions, default methods, and dynamic languages.

### Method Handle Architecture

```mermaid
graph TD
    classDef nocolor stroke:#333,stroke-width:1px
    
    User["Java Code"] --> Lookup["MethodHandles.Lookup\n(Access Control)"]
    
    Lookup --> |"find methods"| MethodHandles["MethodHandles\n(Factory Methods)"]
    
    MethodHandles --> |"creates"| MethodHandle["MethodHandle\n(Typed Invocation Point)"]
    
    MethodHandle --> |"describes"| MethodType["MethodType\n(Signature)"]
    
    MethodHandle --> |"invokes via"| MethodHandleNatives["MethodHandleNatives\n(Native Bridge)"]
    
    MethodHandleNatives --> VMImpl["VM Implementation\n(Direct Method Invocation)"]
    
    class User,Lookup,MethodHandles,MethodHandle,MethodType,MethodHandleNatives,VMImpl nocolor
```

Sources: [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandles.java](), [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java](), [jcl/src/java.base/share/classes/java/lang/invoke/MethodType.java](), [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp]()

### Method Handle Types and Operations

The method handle framework includes several types of method handles:

| Method Handle Type | Purpose | Implementation |
|-------------------|---------|----------------|
| Direct Method Handles | Invoke methods directly | VM-accelerated invocation |
| Bound Method Handles | Pre-bind 'this' or arguments | Adapter on top of direct handles |
| Astype Method Handles | Convert arguments | Adapter for type conversion |
| Varargs Collectors | Pack trailing arguments | Support for variable arity |
| Filter Method Handles | Transform arguments | Adapters that pre-process args |

The method handle system is defined in `java.lang.invoke.MethodHandle` with various kinds of handles:

```java
static final byte KIND_BOUND = 0;
static final byte KIND_GETFIELD = 1;
static final byte KIND_GETSTATICFIELD = 2;
static final byte KIND_PUTFIELD = 3;
static final byte KIND_PUTSTATICFIELD = 4;
static final byte KIND_VIRTUAL = 5;
static final byte KIND_STATIC = 6;
static final byte KIND_SPECIAL = 7;
static final byte KIND_CONSTRUCTOR = 8;
static final byte KIND_INTERFACE = 9;
// ... and more
```

Sources: [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java:100-136]()

## Class Loading System

The class loading system is responsible for locating, loading, and defining Java classes at runtime. It's a critical part of the Java Runtime Library that enables dynamic class loading and separation of namespaces.

### ClassLoader Hierarchy

```mermaid
graph BT
    classDef nocolor stroke:#333,stroke-width:1px
    
    AppLoader["Application ClassLoader\n(loads application classes)"] --> ExtLoader["Extension ClassLoader\n(loads extension libraries)"]
    ExtLoader --> BootLoader["Bootstrap ClassLoader\n(loads core Java classes)"]
    
    UserLoader["User-defined ClassLoader\n(custom class loading)"] --> AppLoader
    
    class AppLoader,ExtLoader,BootLoader,UserLoader nocolor
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java]()

### Class Definition and Resolution Process

```mermaid
sequenceDiagram
    participant App as "Java Application"
    participant Loader as "ClassLoader"
    participant JVM as "JVM Native Implementation"
    
    App->>Loader: loadClass("com.example.MyClass")
    Loader->>Loader: Check if already loaded
    Loader->>Loader: Check parent loaders
    Loader->>Loader: findClass("com.example.MyClass")
    Loader->>JVM: defineClass(byteCode, ...)
    JVM->>JVM: Parse class file format
    JVM->>JVM: Verify bytecode
    JVM->>JVM: Create internal class representation
    JVM-->>Loader: Return J9Class
    Loader-->>App: Return Class object
```

The `ClassLoader` implementation in OpenJ9 includes specialized support for:

- Parallel class loading
- Class data sharing
- Security checks for class access
- Module system integration (Java 9+)

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java](), [runtime/util/hshelp.c]()

## System Properties and Environment

The Java Runtime Library manages system properties that configure the JVM and provide environment information to Java applications.

### Key System Properties

| Property | Purpose | Related Native Code |
|----------|---------|---------------------|
| `java.version` | JVM version | vmprops.c |
| `java.home` | JRE installation directory | vmprops.c |
| `file.encoding` | Default character encoding | system.c |
| `line.separator` | Line separator character | system.c |
| `user.dir` | Current working directory | system.c |
| `os.name`, `os.version` | Operating system information | vmprops.c |
| `java.class.path` | Application classpath | vmprops.c |

Sources: [jcl/src/java.base/share/classes/java/lang/System.java](), [runtime/jcl/common/system.c](), [runtime/vm/vmprops.c]()

### System Property Management

```mermaid
graph TD
    classDef nocolor stroke:#333,stroke-width:1px
    
    VmArgs["Command Line Arguments\n-D Properties"] --> VMInitProperties["VM Property Initialization\n(vmprops.c)"]
    
    DefaultProps["Default Property Values\n(Hard-coded)"] --> VMInitProperties
    
    VMInitProperties --> SystemProperties["System Properties Map"]
    
    JavaApp["Java Application"] --> |"System.getProperty()"| SystemClass["java.lang.System"]
    
    SystemClass --> |"access"| SystemProperties
    
    class VmArgs,VMInitProperties,DefaultProps,SystemProperties,JavaApp,SystemClass nocolor
```

Sources: [jcl/src/java.base/share/classes/java/lang/System.java](), [runtime/vm/vmprops.c](), [runtime/util/vmargs.c]()

## Native Access APIs

The Java Runtime Library includes APIs for accessing native memory and system functions from Java. These APIs are used by low-level system code and not typically meant for application code.

### Unsafe API

The `Unsafe` API provides direct memory access and other low-level operations. In OpenJ9, it's implemented by:

- `jdk.internal.misc.Unsafe.java` - Java interface (Java 9+)
- `sun.misc.Unsafe.java` - Java interface (Java 8)
- `sun_misc_Unsafe.cpp` - Native implementation

Key capabilities include:
- Direct memory allocation and access
- Object field access without reflection checks
- Array element access
- Memory barrier operations
- CAS (Compare-And-Swap) operations
- Native memory allocation/deallocation

Sources: [jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java](), [runtime/jcl/common/sun_misc_Unsafe.cpp]()

### JNI Helper Functions

The JVM provides helper functions to facilitate the integration between Java code and native implementations:

```mermaid
graph LR
    classDef nocolor stroke:#333,stroke-width:1px
    
    JNIFunctions["JNI Functions\n(Standard JNI API)"] --> JMethod["Native Method Implementation"]
    
    JVMHelpers["JVM Helper Functions\n(OpenJ9 extensions)"] --> JMethod
    
    JMethod --> VMFunctions["VM Internal Functions"]
    
    class JNIFunctions,JVMHelpers,JMethod,VMFunctions nocolor
```

Sources: [runtime/oti/util_api.h](), [runtime/jcl/common/java_lang_Class.cpp]()

## Integration with Other VM Components

The Java Runtime Library integrates with other components of the OpenJ9 JVM:

```mermaid
graph TD
    classDef nocolor stroke:#333,stroke-width:1px
    
    JRL["Java Runtime Library"] --> |"uses"| ClassLoading["Class Loading\nSubsystem"]
    JRL --> |"allocates via"| MemMgmt["Memory Management\nSubsystem"]
    JRL --> |"optimized by"| JIT["JIT Compiler\nSubsystem"]
    JRL --> |"triggers"| GC["Garbage Collection\nSubsystem"]
    JRL --> |"provides data for"| Diag["Diagnostic & Monitoring\nSubsystem"]
    
    class JRL,ClassLoading,MemMgmt,JIT,GC,Diag nocolor
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java](), [jcl/src/java.base/share/classes/java/lang/System.java](), [jcl/src/java.base/share/classes/java/lang/Class.java]()

## Internationalization and Error Messages

The Java Runtime Library includes support for internationalized error messages with a system of message keys and localized message texts.

For example, the exception message `"checking permissions is not supported"` is defined with key `K002e` in the message resource file:

```
K002e=checking\ permissions\ is\ not\ supported
```

This allows for easy localization of error messages across different languages.

Sources: [jcl/src/java.base/share/classes/com/ibm/oti/util/ExternalMessages-MasterIndex.properties]()

## Best Practices and Considerations

When interacting with the Java Runtime Library, consider these best practices:

1. Avoid direct use of implementation classes that aren't part of the public Java API
2. Be aware that native method implementations can vary across JVM versions
3. Use method handles instead of reflection for better performance when repeatedly invoking methods
4. Avoid using `Unsafe` API as it can lead to JVM crashes if used incorrectly
5. When implementing custom class loaders, follow proper delegation patterns

## Conclusion

The Java Runtime Library in Eclipse OpenJ9 provides the essential bridge between Java applications and the JVM's native functionality. It implements the standard Java API classes using a combination of Java code and native methods, enabling features like class loading, reflection, and system property management. Understanding this layer helps in diagnosing issues and optimizing Java applications running on OpenJ9.

---

