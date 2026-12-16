# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [buildenv/jenkins/ARTIFACTORY.md](buildenv/jenkins/ARTIFACTORY.md)
- [buildenv/jenkins/README.md](buildenv/jenkins/README.md)
- [buildenv/jenkins/common/build.groovy](buildenv/jenkins/common/build.groovy)
- [buildenv/jenkins/common/pipeline-functions.groovy](buildenv/jenkins/common/pipeline-functions.groovy)
- [buildenv/jenkins/common/variables-functions.groovy](buildenv/jenkins/common/variables-functions.groovy)
- [buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy](buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy)
- [buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy](buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy)
- [buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy](buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy)
- [buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy](buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy)
- [buildenv/jenkins/jobs/infrastructure/promote_repo.groovy](buildenv/jenkins/jobs/infrastructure/promote_repo.groovy)
- [buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy](buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy](buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy)
- [buildenv/jenkins/variables/defaults.yml](buildenv/jenkins/variables/defaults.yml)
- [jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java](jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java)
- [runtime/gc_base/StringTable.cpp](runtime/gc_base/StringTable.cpp)
- [runtime/j9vm/exports.cmake](runtime/j9vm/exports.cmake)
- [runtime/j9vm/j7vmi.c](runtime/j9vm/j7vmi.c)
- [runtime/j9vm/j9scar.tdf](runtime/j9vm/j9scar.tdf)
- [runtime/j9vm/j9vmnatives.xml](runtime/j9vm/j9vmnatives.xml)
- [runtime/j9vm/java11vmi.c](runtime/j9vm/java11vmi.c)
- [runtime/j9vm/javanextvmi.cpp](runtime/j9vm/javanextvmi.cpp)
- [runtime/j9vm/jvm.c](runtime/j9vm/jvm.c)
- [runtime/j9vm/module.xml](runtime/j9vm/module.xml)
- [runtime/jcl/common/getstacktrace.c](runtime/jcl/common/getstacktrace.c)
- [runtime/jcl/common/jclexception.cpp](runtime/jcl/common/jclexception.cpp)
- [runtime/nls/j9vm/j9vm.nls](runtime/nls/j9vm/j9vm.nls)
- [runtime/oti/ContinuationHelpers.hpp](runtime/oti/ContinuationHelpers.hpp)
- [runtime/oti/UnsafeAPI.hpp](runtime/oti/UnsafeAPI.hpp)
- [runtime/oti/VMHelpers.hpp](runtime/oti/VMHelpers.hpp)
- [runtime/oti/j9.h](runtime/oti/j9.h)
- [runtime/oti/j9cfg_builder.h](runtime/oti/j9cfg_builder.h)
- [runtime/oti/j9consts.h](runtime/oti/j9consts.h)
- [runtime/oti/j9nonbuilder.h](runtime/oti/j9nonbuilder.h)
- [runtime/oti/jvminit.h](runtime/oti/jvminit.h)
- [runtime/oti/vm_api.h](runtime/oti/vm_api.h)
- [runtime/oti/vmconstantpool.xml](runtime/oti/vmconstantpool.xml)
- [runtime/redirector/forwarders.m4](runtime/redirector/forwarders.m4)
- [runtime/redirector/module.xml](runtime/redirector/module.xml)
- [runtime/sunvmi/sunvmi.tdf](runtime/sunvmi/sunvmi.tdf)
- [runtime/util/thrhelp.c](runtime/util/thrhelp.c)
- [runtime/util/util.tdf](runtime/util/util.tdf)
- [runtime/vm/BytecodeInterpreter.hpp](runtime/vm/BytecodeInterpreter.hpp)
- [runtime/vm/ContinuationHelpers.cpp](runtime/vm/ContinuationHelpers.cpp)
- [runtime/vm/FastJNI_java_lang_Class.cpp](runtime/vm/FastJNI_java_lang_Class.cpp)
- [runtime/vm/FastJNI_java_lang_Throwable.cpp](runtime/vm/FastJNI_java_lang_Throwable.cpp)
- [runtime/vm/OutOfLineINL.hpp](runtime/vm/OutOfLineINL.hpp)
- [runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp](runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp)
- [runtime/vm/bindnatv.cpp](runtime/vm/bindnatv.cpp)
- [runtime/vm/callin.cpp](runtime/vm/callin.cpp)
- [runtime/vm/classsupport.c](runtime/vm/classsupport.c)
- [runtime/vm/createramclass.cpp](runtime/vm/createramclass.cpp)
- [runtime/vm/intfunc.c](runtime/vm/intfunc.c)
- [runtime/vm/j9vm.tdf](runtime/vm/j9vm.tdf)
- [runtime/vm/jnifield.cpp](runtime/vm/jnifield.cpp)
- [runtime/vm/jvminit.c](runtime/vm/jvminit.c)
- [runtime/vm/monhelpers.c](runtime/vm/monhelpers.c)
- [runtime/vm/montable.c](runtime/vm/montable.c)
- [runtime/vm/resolvesupport.cpp](runtime/vm/resolvesupport.cpp)
- [runtime/vm/vmbootlib.c](runtime/vm/vmbootlib.c)
- [runtime/vm/vmthinit.c](runtime/vm/vmthinit.c)

</details>



Eclipse OpenJ9 is a high-performance, scalable Java Virtual Machine (JVM) implementation that powers the Eclipse Foundation's Java runtime environment. This document provides an overview of OpenJ9's architecture, core components, and primary execution flows. Understanding these fundamentals is essential for developers who want to contribute to or customize the OpenJ9 codebase.

This page provides a high-level introduction to OpenJ9's architecture. For detailed information about specific subsystems, refer to the following pages:
- For VM core architecture details, see [VM Core Architecture](#2)
- For JIT compiler information, see [JIT Compiler System](#3)
- For memory management details, see [Memory Management](#4)
- For Java runtime library implementation details, see [Java Runtime Library](#5)
- For diagnostics and monitoring capabilities, see [Diagnostics and Monitoring](#6)
- For build system information, see [Build System](#7)

Sources: [buildenv/jenkins/variables/defaults.yml:22-161](), [runtime/oti/j9nonbuilder.h:22-99]()

## Core Architecture

OpenJ9 follows a modular architecture with clear separation between its major components. This design allows for independent development and testing of subsystems while maintaining clean integration points between them.

```mermaid
graph TD
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef subsystem fill:#e5e5e5,stroke:#333,stroke-width:1px

    VM["VM Core"] --> |initializes| GC["Garbage Collection"]
    VM --> |initializes| JIT["JIT Compilation"]
    VM --> |loads| ClassLib["Java Class Libraries"]
    VM --> |provides| JNI["JNI Interface"]
    
    subgraph "Runtime Components"
        VM
        GC
        JIT
        ClassLib
        JNI
    end
    
    subgraph "Class Management"
        ClassLoading["Class Loading System"]
        VMHelpers["VM Helpers"]
        ROMClass["ROM Class Representation"]
        RAMClass["RAM Class Creation"]
    end
    
    subgraph "Execution Model"
        BytecodeInterpreter["Bytecode Interpreter"]
        JITComp["JIT Optimizations"]
        ThreadMgmt["Thread Management"]
    end
    
    subgraph "Memory Management"
        ObjectAlloc["Object Allocation"]
        HeapMgmt["Heap Management"]
        GCPolicies["GC Policies"]
    end

    VM --> ClassLoading
    VM --> ThreadMgmt
    VM --> ObjectAlloc
    
    ClassLoading --> ROMClass
    ClassLoading --> RAMClass
    RAMClass --> VMHelpers
    
    ThreadMgmt --> BytecodeInterpreter
    BytecodeInterpreter --> |hot methods| JITComp
    JITComp --> JIT
    
    GC --> HeapMgmt
    GC --> GCPolicies
    ObjectAlloc --> HeapMgmt

    class VM,GC,JIT,ClassLib,JNI component
    class ClassLoading,VMHelpers,ROMClass,RAMClass,BytecodeInterpreter,JITComp,ThreadMgmt,ObjectAlloc,HeapMgmt,GCPolicies subsystem
```

The core architecture of OpenJ9 consists of several tightly integrated yet modular components:

- **VM Core**: The central system that bootstraps and coordinates all other components
- **Garbage Collection**: Manages memory allocation, object lifecycle, and heap cleanup
- **JIT Compilation**: Translates Java bytecode to native machine code for performance
- **Class Libraries**: Implements standard Java APIs
- **Class Management**: Handles class loading, verification, and representation in memory
- **Execution Model**: Provides both interpreted and compiled code execution paths

Sources: [runtime/vm/jvminit.c:22-138](), [runtime/oti/j9.h:1-20](), [runtime/vm/createramclass.cpp:22-100]()

## VM Initialization

The initialization process of the OpenJ9 VM follows a structured sequence starting from the JNI interface and progressing through multiple stages until the VM is ready to execute Java code.

```mermaid
sequenceDiagram
    participant Launcher as "Java Launcher"
    participant JNI as "JNI Interface"
    participant VMInit as "VM Initialization"
    participant Bootstrap as "Bootstrap Loader"
    participant GCInit as "GC Initialization"
    participant JITInit as "JIT Initialization"
    participant ThreadInit as "Thread Initialization"
    
    Launcher->>JNI: JNI_CreateJavaVM
    JNI->>VMInit: protectedInitializeJavaVM
    VMInit->>VMInit: VMInitStages
    
    VMInit->>Bootstrap: initializeBootstrapClassLoader
    VMInit->>ThreadInit: threadInitStages
    VMInit->>GCInit: initializeGarbageCollector
    VMInit->>JITInit: initializeJITRuntime
    
    Bootstrap->>Bootstrap: loadSystemClasses
    
    Note over VMInit: Initialization Complete
    VMInit-->>JNI: Return JNI_OK
    JNI-->>Launcher: Return JavaVM pointer
```

Key stages in the VM initialization process:

1. **JNI_CreateJavaVM**: Entry point that begins the VM startup process
2. **VM Initialization**: Processes command-line arguments and initializes core structures
3. **Bootstrap Class Loading**: Loads essential system classes
4. **Thread Initialization**: Sets up thread management structures
5. **GC Initialization**: Prepares memory management subsystems
6. **JIT Initialization**: Sets up the Just-In-Time compiler environment

The initialization flow is managed through a staged approach in `VMInitStages()` and various subsystem initialization functions that are called during the VM startup.

Sources: [runtime/vm/jvminit.c:215-298](), [runtime/j9vm/jvm.c:137-169]()

## Runtime Execution Model

OpenJ9's execution model provides multiple pathways for executing Java bytecode, balancing flexibility with performance.

```mermaid
flowchart TD
    Java["Java Source/Class"] --> |load| ClassLoader["Class Loader"]
    ClassLoader --> |define| BytecodeExec["Bytecode Execution"]
    
    subgraph "Execution Pathways"
        BytecodeExec --> Interpreter["Interpreter"]
        Interpreter --> |profile| JIT["JIT Compilation"]
        JIT --> NativeCode["Native Code"]
        
        BytecodeExec -.-> AOT["AOT Compilation"]
        AOT --> SharedCache["Shared Class Cache"]
        SharedCache -.-> NativeCode
    end
    
    NativeCode --> |execute| Runtime["Runtime Services"]
    Interpreter --> |execute| Runtime
    
    Runtime --> GC["Garbage Collection"]
    Runtime --> ExceptionHandling["Exception Handling"]
    Runtime --> ThreadScheduling["Thread Scheduling"]
    
    JIT --> |optimizes| JITOptimizations["JIT Optimizations"]
    JITOptimizations --> NativeCode
```

The execution model operates through several key mechanisms:

1. **Bytecode Interpretation**: The `BytecodeInterpreter` class interprets Java bytecode directly, providing a baseline execution mechanism
2. **JIT Compilation**: Hot methods (frequently executed) are compiled to native code by the JIT compiler
3. **Ahead-of-Time (AOT) Compilation**: Precompiles methods and stores them in a shared cache for faster startup
4. **I2J/J2I Transitions**: Switches between interpreted and compiled code execution
5. **Runtime Services**: Provides essential services like garbage collection, exception handling, and thread management

The interpreter and JIT compiler work together to provide an adaptive optimization system that balances startup speed with runtime performance.

Sources: [runtime/vm/BytecodeInterpreter.hpp:159-626](), [runtime/oti/VMHelpers.hpp:32-169]()

## Memory Management

OpenJ9's memory management system is built around a flexible garbage collection framework that supports multiple GC policies and memory management strategies.

```mermaid
classDiagram
    class GCExtensions {
        +scavengerEnabled: bool
        +concurrentMark: bool
        +largeObjectArea: bool
        +dynamicBreadthFirstScanOrdering: bool
        +compressedRefs: bool
    }

    class GCConfiguration {
        +initialize()
        +createCollector()
        +createMemorySpace()
    }
    
    class GlobalCollector {
        +collect()
        +incrementalCollect()
    }
    
    class MemoryManager {
        +allocateObject()
        +allocateArray()
    }
    
    class Heap {
        +allocateAndInitializeObject()
        +walkReferencesFromRoots()
    }
    
    class ObjectModel {
        +getSizeInBytes()
        +getClass()
    }
    
    GCConfiguration --|> "Implementations"
    Implementations : +ConfigurationIncrementalGenerational
    Implementations : +ConfigurationFlat
    Implementations : +ConfigurationRealtime
    
    GCConfiguration --> GlobalCollector : creates
    GCConfiguration --> Heap : creates
    Heap --> MemoryManager : uses
    GlobalCollector --> Heap : manages
    Heap --> ObjectModel : uses
    GCExtensions --> GCConfiguration : configures
```

The memory management system provides:

1. **Configurable GC Policies**: Multiple garbage collection strategies tailored for different workloads
2. **Object Allocation**: Fast paths for creating Java objects and arrays
3. **Reference Processing**: Handling of weak, soft, and phantom references
4. **Memory Layout**: Support for compressed references to reduce memory footprint
5. **Write Barriers**: Ensures GC consistency during concurrent operations

OpenJ9 supports various GC policies including Gencon (generational), Balanced (region-based), Metronome (real-time), and others, each optimized for different application characteristics.

Sources: [runtime/oti/j9consts.h:31-57](), [runtime/gc_base/StringTable.cpp:1-39]()

## Class Loading and Representation

OpenJ9 employs a sophisticated class loading and representation system that efficiently handles Java class files and their in-memory representation.

```mermaid
flowchart LR
    ClassFile["Class File"] --> ROMClass["ROM Class"]
    ROMClass --> RAMClass["RAM Class"]
    
    subgraph "ROM Class" 
        ROMMethod["ROM Method"]
        ROMField["ROM Field"]
        ConstantPool["Constant Pool"]
        InterfaceList["Interface List"]
    end
    
    subgraph "RAM Class"
        Methods["RAM Methods"]
        Fields["RAM Fields"]
        ResolvedCP["Resolved CP"]
        VTable["Virtual Method Table"]
        ITable["Interface Method Table"]
    end
    
    ROMClass --> |sharedClasses| ClassCache["Shared Class Cache"]
    ClassCache --> RAMClass
    
    RAMClass --> ROMClass
    
    Methods --> ROMMethod
    Fields --> ROMField
    ResolvedCP --> ConstantPool
```

The class loading system consists of:

1. **Class Loaders**: Hierarchical delegation model for loading classes from various sources
2. **ROM Class**: Read-Only Memory representation of class metadata (shared across instances)
3. **RAM Class**: Read-Write Memory representation with instance-specific data
4. **Method Tables**: Virtual and interface method tables for efficient method dispatch
5. **Shared Class Cache**: Optional caching mechanism for ROM classes to improve startup time

The creation of RAM classes from ROM classes is a complex process that involves resolving references, building method tables, and setting up class hierarchies.

Sources: [runtime/vm/createramclass.cpp:154-321](), [runtime/oti/j9nonbuilder.h:102-154]()

## Integration Points Between Subsystems

OpenJ9's subsystems are designed with well-defined integration points that allow them to work together efficiently while maintaining modularity.

```mermaid
graph TD
    VM[VM Core] --- GC[Garbage Collection]
    VM --- JIT[JIT Compiler]
    VM --- ClassMgmt[Class Management]
    
    GC --- JIT
    GC --- MemoryMgr[Memory Manager]
    GC --- ClassMgmt
    
    JIT --- ClassMgmt
    JIT --- ThreadMgmt[Thread Management]
    
    subgraph "Key Integration Points"
        WriteBarrier[Write Barriers]
        StackMaps[Stack Maps]
        FrameWalking[Frame Walking]
        ObjectAlloc[Object Allocation]
        ExceptionHandling[Exception Handling]
        Monitors[Monitor Handling]
        Intrinsics[Intrinsic Methods]
    end
    
    GC --- WriteBarrier
    GC --- StackMaps
    GC --- ObjectAlloc
    
    JIT --- WriteBarrier
    JIT --- StackMaps
    JIT --- FrameWalking
    JIT --- ObjectAlloc
    JIT --- ExceptionHandling
    JIT --- Monitors
    JIT --- Intrinsics
    
    ClassMgmt --- Intrinsics
    
    ThreadMgmt --- FrameWalking
    ThreadMgmt --- ExceptionHandling
    ThreadMgmt --- Monitors
```

Critical integration points include:

1. **Write Barriers**: Coordinate between JIT and GC for memory operations
2. **Stack Maps**: Enable precise garbage collection of stack-allocated objects
3. **Frame Walking**: Used for exception handling, stack traces, and GC scanning
4. **Object Allocation**: Fast paths for object creation and initialization
5. **Exception Handling**: Mechanism for throwing and catching exceptions
6. **Monitor Handling**: Coordination of thread synchronization
7. **Intrinsic Methods**: Special handling of commonly used methods for performance

These integration points are crucial for the overall performance and correctness of the VM.

Sources: [runtime/oti/VMHelpers.hpp:169-300](), [runtime/vm/BytecodeInterpreter.hpp:398-540]()

## Platform Support and Compatibility

OpenJ9 is designed to run on multiple platforms and support various Java versions, providing consistent behavior and performance across environments.

```mermaid
graph TD
    OpenJ9["Eclipse OpenJ9 JVM"] --- Platforms
    OpenJ9 --- JavaVersions
    OpenJ9 --- Features
    
    subgraph "Platforms"
        x86_64["x86-64: Linux/Windows/macOS"]
        s390x["s390x: Linux/zOS"]
        ppc64["ppc64: AIX/Linux"]
        arm64["aarch64: Linux/macOS"]
    end
    
    subgraph "Java Versions"
        Java8["Java 8"]
        Java11["Java 11"]
        Java17["Java 17"]
        Java21["Java 21"]
        Java24["Java 24"]
        JavaNext["Java Next"]
    end
    
    subgraph "Features"
        JITServer["JIT Server"]
        AOT["AOT Compilation"]
        SharedClasses["Shared Classes"]
        CReferences["Compressed References"]
        Continuations["Virtual Threads & Continuations"]
        Valhalla["Project Valhalla Support"]
    end
```

OpenJ9 supports a wide range of platforms and Java versions:

1. **Platforms**: x86-64 (Linux, Windows, macOS), s390x (Linux, z/OS), ppc64 (AIX, Linux), and aarch64 (Linux, macOS)
2. **Java Versions**: Java 8, 11, 17, 21, 24, and development versions
3. **Feature Support**: JIT Server, AOT compilation, shared classes, compressed references, virtual threads, and Project Valhalla features

This broad platform and version support makes OpenJ9 suitable for a wide range of deployment scenarios, from desktop applications to enterprise server environments.

Sources: [buildenv/jenkins/variables/defaults.yml:22-161](), [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:69-119]()

## Build and CI/CD Infrastructure

OpenJ9 uses a sophisticated build and continuous integration infrastructure to ensure quality and compatibility across platforms and Java versions.

```mermaid
flowchart TD
    subgraph "Source Repositories"
        OpenJ9Repo["Eclipse OpenJ9"]
        OMRRepo["Eclipse OMR"]
        OpenJDKRepo["OpenJDK Extensions"]
    end
    
    subgraph "Build Pipeline"
        GetSource["Get Source"]
        Configure["Configure Build"]
        Compile["Compile"]
        Package["Package"]
        Test["Test"]
    end
    
    subgraph "CI Platforms"
        LinuxBuilds["Linux: x86, PPC, s390x, ARM"]
        WindowsBuilds["Windows: x86"]
        MacBuilds["macOS: x86, ARM"]
        AIXBuilds["AIX: PPC"]
        ZOSBuilds["z/OS: s390x"]
    end
    
    OpenJ9Repo --> GetSource
    OMRRepo --> GetSource
    OpenJDKRepo --> GetSource
    
    GetSource --> Configure
    Configure --> Compile
    Compile --> Package
    Package --> Test
    
    Compile --> LinuxBuilds
    Compile --> WindowsBuilds
    Compile --> MacBuilds
    Compile --> AIXBuilds
    Compile --> ZOSBuilds
```

The build and CI/CD infrastructure includes:

1. **Source Repositories**: Eclipse OpenJ9, Eclipse OMR (metronome runtime), and OpenJDK Extensions
2. **Build Pipeline**: Source retrieval, configuration, compilation, packaging, and testing
3. **CI Platforms**: Builds and tests on Linux, Windows, macOS, AIX, and z/OS
4. **Specialized Builds**: AOT, JITServer, Valhalla, and other feature-specific builds

This infrastructure ensures that OpenJ9 remains compatible with all supported platforms and Java versions while enabling rapid development and testing of new features.

Sources: [buildenv/jenkins/common/build.groovy:29-47](), [buildenv/jenkins/common/pipeline-functions.groovy:23-45](), [buildenv/jenkins/README.md:1-14]()

## Summary

Eclipse OpenJ9 provides a high-performance Java Virtual Machine implementation with a modular architecture that emphasizes:

1. **Performance Focus**: Sophisticated JIT compilation, adaptive optimization, and efficient garbage collection
2. **Memory Efficiency**: Multiple GC policies and compressed references for reduced memory footprint
3. **Scalability**: Designed for enterprise workloads with efficient thread management and synchronization
4. **Modularity**: Clear component boundaries with well-defined interfaces
5. **Platform Support**: Works across a wide range of platforms and Java versions

This overview provides the foundation for understanding OpenJ9's architecture. For more detailed information about specific subsystems, refer to the dedicated wiki pages for each component.

Sources: [runtime/vm/jvminit.c:215-310](), [runtime/oti/j9consts.h:268-312]()

---

# Page: VM Core Architecture

# VM Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java](jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java)
- [runtime/gc_base/StringTable.cpp](runtime/gc_base/StringTable.cpp)
- [runtime/j9vm/exports.cmake](runtime/j9vm/exports.cmake)
- [runtime/j9vm/j7vmi.c](runtime/j9vm/j7vmi.c)
- [runtime/j9vm/j9scar.tdf](runtime/j9vm/j9scar.tdf)
- [runtime/j9vm/j9vmnatives.xml](runtime/j9vm/j9vmnatives.xml)
- [runtime/j9vm/java11vmi.c](runtime/j9vm/java11vmi.c)
- [runtime/j9vm/javanextvmi.cpp](runtime/j9vm/javanextvmi.cpp)
- [runtime/j9vm/jvm.c](runtime/j9vm/jvm.c)
- [runtime/j9vm/module.xml](runtime/j9vm/module.xml)
- [runtime/jcl/common/getstacktrace.c](runtime/jcl/common/getstacktrace.c)
- [runtime/jcl/common/jclexception.cpp](runtime/jcl/common/jclexception.cpp)
- [runtime/nls/j9vm/j9vm.nls](runtime/nls/j9vm/j9vm.nls)
- [runtime/oti/ContinuationHelpers.hpp](runtime/oti/ContinuationHelpers.hpp)
- [runtime/oti/UnsafeAPI.hpp](runtime/oti/UnsafeAPI.hpp)
- [runtime/oti/VMHelpers.hpp](runtime/oti/VMHelpers.hpp)
- [runtime/oti/j9.h](runtime/oti/j9.h)
- [runtime/oti/j9cfg_builder.h](runtime/oti/j9cfg_builder.h)
- [runtime/oti/j9consts.h](runtime/oti/j9consts.h)
- [runtime/oti/j9nonbuilder.h](runtime/oti/j9nonbuilder.h)
- [runtime/oti/jvminit.h](runtime/oti/jvminit.h)
- [runtime/oti/vm_api.h](runtime/oti/vm_api.h)
- [runtime/oti/vmconstantpool.xml](runtime/oti/vmconstantpool.xml)
- [runtime/redirector/forwarders.m4](runtime/redirector/forwarders.m4)
- [runtime/redirector/module.xml](runtime/redirector/module.xml)
- [runtime/sunvmi/sunvmi.tdf](runtime/sunvmi/sunvmi.tdf)
- [runtime/util/thrhelp.c](runtime/util/thrhelp.c)
- [runtime/util/util.tdf](runtime/util/util.tdf)
- [runtime/vm/BytecodeInterpreter.hpp](runtime/vm/BytecodeInterpreter.hpp)
- [runtime/vm/ContinuationHelpers.cpp](runtime/vm/ContinuationHelpers.cpp)
- [runtime/vm/FastJNI_java_lang_Class.cpp](runtime/vm/FastJNI_java_lang_Class.cpp)
- [runtime/vm/FastJNI_java_lang_Throwable.cpp](runtime/vm/FastJNI_java_lang_Throwable.cpp)
- [runtime/vm/OutOfLineINL.hpp](runtime/vm/OutOfLineINL.hpp)
- [runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp](runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp)
- [runtime/vm/bindnatv.cpp](runtime/vm/bindnatv.cpp)
- [runtime/vm/callin.cpp](runtime/vm/callin.cpp)
- [runtime/vm/classsupport.c](runtime/vm/classsupport.c)
- [runtime/vm/createramclass.cpp](runtime/vm/createramclass.cpp)
- [runtime/vm/intfunc.c](runtime/vm/intfunc.c)
- [runtime/vm/j9vm.tdf](runtime/vm/j9vm.tdf)
- [runtime/vm/jnifield.cpp](runtime/vm/jnifield.cpp)
- [runtime/vm/jvminit.c](runtime/vm/jvminit.c)
- [runtime/vm/monhelpers.c](runtime/vm/monhelpers.c)
- [runtime/vm/montable.c](runtime/vm/montable.c)
- [runtime/vm/resolvesupport.cpp](runtime/vm/resolvesupport.cpp)
- [runtime/vm/vmbootlib.c](runtime/vm/vmbootlib.c)
- [runtime/vm/vmthinit.c](runtime/vm/vmthinit.c)

</details>



This page provides a high-level overview of the OpenJ9 VM core components, their relationships, and the VM lifecycle. For detailed information about specific subsystems, refer to their dedicated sections such as [VM Initialization and Lifecycle](#2.1), [Thread Management](#2.2), [Class Loading System](#2.3), or [JIT Compiler System](#3).

## VM Core Components

The Eclipse OpenJ9 JVM consists of several tightly integrated core components that work together to provide a complete Java runtime environment. The following diagram illustrates these major components and their relationships:

```mermaid
graph TD
    subgraph "VM Core"
        Bootstrap["Bootstrap/Initialization"] --> |initializes| VMRuntime["VM Runtime"]
        VMRuntime --> |manages| ThreadSystem["Thread System"]
        VMRuntime --> |manages| ClassSystem["Class Management System"]
        VMRuntime --> |manages| ExecSystem["Execution System"]
        VMRuntime --> |manages| MemSystem["Memory Management"]
        VMRuntime --> |provides| JNIInterface["JNI Interface"]
    end

    subgraph "Execution Components"
        ExecSystem --> Interpreter["Bytecode Interpreter"]
        ExecSystem --> JIT["JIT Compiler"]
        ExecSystem --> JITServer["JIT Server"]
        ExecSystem --> Thunks["Native Method Thunks"]
    end

    subgraph "Memory Components"
        MemSystem --> GC["Garbage Collection"]
        MemSystem --> ObjAlloc["Object Allocation"]
        MemSystem --> JITCodeCache["JIT Code Cache"]
    end

    subgraph "Class Components"
        ClassSystem --> ClassLoader["Class Loaders"]
        ClassSystem --> SharedClasses["Shared Classes"]
        ClassSystem --> Verifier["Class Verifier"]
    end

    subgraph "Thread Components"
        ThreadSystem --> VMThreads["VM Threads"]
        ThreadSystem --> NativeThreads["Native Threads"]
        ThreadSystem --> ThreadLib["Thread Library"]
        ThreadSystem --> Monitor["Monitor System"]
    end

    ExternalApp["Java Application"] --> |uses| JNIInterface
    NativeLib["Native Libraries"] --> |uses| JNIInterface
```

Sources: [runtime/vm/jvminit.c:215-243](), [runtime/oti/j9.h](), [runtime/oti/vm_api.h:34-71](), [runtime/vm/BytecodeInterpreter.hpp:159-182]()

## VM Lifecycle

The OpenJ9 VM follows a well-defined lifecycle from creation to destruction, with several key stages:

```mermaid
stateDiagram-v2
    [*] --> Creation
    Creation --> Initialization: JNI_CreateJavaVM()
    Initialization --> ZeroInitStage: zeroInitStages()
    ZeroInitStage --> VMInitStage: VMInitStages()
    VMInitStage --> ThreadInitStage: threadInitStages()
    ThreadInitStage --> Running: bootStrapAttachAndStartThreads()
    Running --> Shutdown: DestroyJavaVM()
    Running --> Shutdown: exitJavaVM()
    Shutdown --> [*]

    state Initialization {
        [*] --> ParseArgs
        ParseArgs --> LoadLibraries
        LoadLibraries --> InitPortLib
        InitPortLib --> InitThreadLib
        InitThreadLib --> [*]
    }

    state VMInitStage {
        [*] --> INTERPRETER_SHUTDOWN
        INTERPRETER_SHUTDOWN --> LIBRARIES_ONUNLOAD
        LIBRARIES_ONUNLOAD --> HEAP_STRUCTURES_FREED
        HEAP_STRUCTURES_FREED --> GC_SHUTDOWN_COMPLETE
        GC_SHUTDOWN_COMPLETE --> [*]
    }
```

Sources: [runtime/vm/jvminit.c:215-221]()), [runtime/vm/jvminit.c:481-616]()

## VM Core Data Structures

The core data structures of the OpenJ9 VM provide the foundation for its functionality. The most important structures are:

| Structure | Description | Key Responsibilities |
|-----------|-------------|----------------------|
| `J9JavaVM` | The main VM structure | Contains pointers to all major subsystems, VM state, configuration |
| `J9VMThread` | Represents a Java thread | Thread state, execution context, stack information |
| `J9PortLibrary` | Platform abstraction layer | Provides portable OS services (memory, I/O, threading) |
| `J9Class` | Runtime class representation | Class metadata, method table, interface implementation |
| `J9ROMClass` | Read-only class metadata | Constant data describing a class |
| `J9Method` | Runtime method representation | Method metadata and bytecode |
| `J9JITConfig` | JIT compiler configuration | JIT settings and entry points |
| `J9MemoryManagerFunctions` | Memory management functions | GC and memory allocation APIs |

Sources: [runtime/oti/j9nonbuilder.h:313-368](), [runtime/oti/j9.h]()

### J9JavaVM Structure

The `J9JavaVM` structure is the central data structure that represents an instance of the Java VM:

```mermaid
classDiagram
    class J9JavaVM {
        +J9InternalVMFunctions* internalVMFunctions
        +J9MemoryManagerFunctions* memoryManagerFunctions
        +J9PortLibrary* portLibrary
        +J9Pool* dllLoadTable
        +J9Pool* classLoaderBlocks
        +J9JITConfig* jitConfig
        +UDATA runtimeFlags
        +J9ClassLoader* systemClassLoader
        +J9VMInitArgs* vmArgsArray
        +J9Class** knownClasses
        +void* javaVM
        +omrthread_monitor_t* vmThreadListMutex
        +J9VMThread* mainThread
        +UDATA verboseLevel
        +UDATA initialStackSize
        +UDATA enabledGCConfig
    }
```

Sources: [runtime/oti/j9.h](), [runtime/vm/jvminit.c:643-690]()

### J9VMThread Structure

The `J9VMThread` structure represents a Java thread in the VM:

```mermaid
classDiagram
    class J9VMThread {
        +omrthread_t osThread
        +J9JavaVM* javaVM
        +UDATA* sp
        +U_8* pc
        +UDATA* arg0EA
        +J9Method* literals
        +j9object_t threadObject
        +J9JavaStack* stackObject
        +UDATA publicFlags
        +UDATA privateFlags
        +j9object_t currentException
        +UDATA jitStackFrameFlags
        +J9StackWalkState* stackWalkState
    }
```

Sources: [runtime/oti/j9nonbuilder.h:940-1080](), [runtime/vm/BytecodeInterpreter.hpp:400-417]()

## VM Initialization

The VM initialization process is complex and carefully orchestrated to ensure all components are properly initialized in the correct order:

1. JNI_CreateJavaVM is called to create and initialize a new VM instance
2. The port library and thread library are initialized
3. Command line arguments are parsed and configuration is set up
4. Required DLLs are loaded
5. Basic VM structures are allocated and initialized
6. The bootstrap class loader is set up
7. The VM enters the running state

This process involves multiple initialization stages that are modeled as callback functions:

```mermaid
flowchart TD
    JNI_CreateJavaVM --> protectedInitializeJavaVM
    protectedInitializeJavaVM --> registerIgnoredOptions
    protectedInitializeJavaVM --> initializeDllLoadTable
    protectedInitializeJavaVM --> |"run load stages (EARLY_LOAD)"| modifyDllLoadTable
    protectedInitializeJavaVM --> |"execute initialization stages"| runInitializationStage

    subgraph "Initialization Stages"
        runInitializationStage --> zeroInitStages
        zeroInitStages --> VMInitStages
        VMInitStages --> threadInitStages
    end

    VMInitStages --> |VM_INITIALIZATION_STAGE_INTERPRETER_STARTUP| initializeVM
    VMInitStages --> |VM_INITIALIZATION_STAGE_THREADS_STARTUP| initializeThreads
    VMInitStages --> |VM_INITIALIZATION_STAGE_CLASSES_STARTUP| initializeClasses
    VMInitStages --> |VM_INITIALIZATION_STAGE_THREADS_STARTABLE| initializeJIT
    VMInitStages --> |VM_INITIALIZATION_STAGE_LIBRARIES_ONLOAD| runOnLoads
```

Sources: [runtime/vm/jvminit.c:274-306](), [runtime/vm/jvminit.c:233-268]()

## Bytecode Execution

The OpenJ9 VM provides multiple execution modes for Java bytecode:

1. **Interpreter Mode** - The default execution mode, where bytecode is interpreted directly
2. **JIT Mode** - Once methods become "hot", they are compiled to native code for faster execution
3. **AOT Mode** - Ahead-of-time compilation for faster startup and performance
4. **Interception Mode** - For special methods that are intercepted and handled natively

The interpreter is organized as a large bytecode dispatch loop that processes Java bytecode instructions:

```mermaid
flowchart TD
    Entry[VM Thread Entry] --> bytecodeLoop
    
    subgraph "Bytecode Interpreter Loop"
        bytecodeLoop --> |fetch bytecode| Dispatch
        Dispatch --> |"based on opcode"| ExecuteBytecode
        ExecuteBytecode --> |"process current instruction"| NextAction
        NextAction --> |"EXECUTE_BYTECODE"| Dispatch
        NextAction --> |"GOTO_DONE"| Exit
        NextAction --> |"GOTO_ASYNC_CHECK"| AsyncCheck
        AsyncCheck --> Dispatch
        NextAction --> |"RUN_METHOD_INTERPRETED"| callMethodInterpeted
        callMethodInterpeted --> buildMethodFrame
        buildMethodFrame --> bytecodeLoop
    end
    
    Exit --> FinalHandling[Thread Final Handling]
```

Sources: [runtime/vm/BytecodeInterpreter.hpp:239-280](), [runtime/vm/BytecodeInterpreter.hpp:606-645]()

## Integration with JIT Compiler

The VM Core interfaces with the JIT compiler to improve performance by compiling frequently executed methods to native code:

```mermaid
sequenceDiagram
    participant VM as "VM Core"
    participant Interpreter as "Bytecode Interpreter"
    participant JIT as "JIT Compiler"
    participant CodeCache as "JIT Code Cache"
    
    VM->>Interpreter: Execute method
    Interpreter->>Interpreter: Increment invocation count
    Interpreter->>JIT: Request compilation (if hot)
    JIT->>CodeCache: Store compiled code
    JIT->>VM: Update method's extra field
    Interpreter->>VM: Check if method is compiled
    VM->>Interpreter: Return compiled code address
    Interpreter->>VM: i2jTransition()
    VM->>CodeCache: Execute compiled code
    CodeCache->>VM: j2iTransition() for uncompiled paths
```

Sources: [runtime/vm/BytecodeInterpreter.hpp:577-625](), [runtime/vm/BytecodeInterpreter.hpp:627-719]()

## Memory Structure

The OpenJ9 memory system is organized into different zones and sections to efficiently manage Java objects, class metadata, JIT code, and other VM resources:

```mermaid
graph TD
    subgraph "Java Heap"
        JavaObjects["Java Objects"]
        Arrays["Arrays"]
        ClassObjects["Class Objects"]
    end
    
    subgraph "JIT Memory"
        JITCode["JIT Compiled Code"]
        JITData["JIT Metadata"]
        JITCache["JIT Code Cache"]
    end
    
    subgraph "VM Memory"
        ClassMetadata["Class Metadata"]
        NativeLibs["Native Libraries"]
        ThreadStacks["Thread Stacks"]
        SystemMetadata["System Metadata"]
    end
    
    subgraph "Shared Memory (Optional)"
        SharedClasses["Shared Classes"]
        SharedStrings["Shared Strings Cache"]
        SharedAOTCode["AOT Code Cache"]
    end
    
    JavaHeap["Heap Management"] --> JavaObjects
    JavaHeap --> Arrays
    JavaHeap --> ClassObjects
    
    MemManager["Memory Manager"] --> JavaHeap
    MemManager --> JITMemory["JIT Memory Manager"]
    MemManager --> VMMemory["VM Memory Manager"]
    MemManager --> SharedMem["Shared Memory Manager"]
    
    JITMemory --> JITCode
    JITMemory --> JITData
    JITMemory --> JITCache
    
    VMMemory --> ClassMetadata
    VMMemory --> NativeLibs
    VMMemory --> ThreadStacks
    VMMemory --> SystemMetadata
    
    SharedMem --> SharedClasses
    SharedMem --> SharedStrings
    SharedMem --> SharedAOTCode
```

Sources: [runtime/oti/j9nonbuilder.h:868-932](), [runtime/vm/createramclass.cpp:52-77]()

## Runtime System States

The VM can exist in different runtime states, controlled by flags that indicate its current status:

```mermaid
stateDiagram-v2
    [*] --> NOT_INITIALIZED
    NOT_INITIALIZED --> INITIALIZING: Start Initialization
    INITIALIZING --> INITIALIZED: J9_RUNTIME_INITIALIZED
    INITIALIZED --> JIT_ACTIVE: J9_RUNTIME_JIT_ACTIVE
    JIT_ACTIVE --> SHUTDOWN_STARTED: J9_RUNTIME_SHUTDOWN_STARTED
    SHUTDOWN_STARTED --> EXIT_STARTED: J9_RUNTIME_EXIT_STARTED 
    EXIT_STARTED --> [*]
    
    state INITIALIZED {
        [*] --> RUNNING
        RUNNING --> VM_ACCESS: acquire VM access
        VM_ACCESS --> RUNNING: release VM access
        RUNNING --> EXCLUSIVE_ACCESS: acquire exclusive access
        EXCLUSIVE_ACCESS --> RUNNING: release exclusive access
    }
```

Sources: [runtime/oti/j9consts.h:269-303](), [runtime/vm/jvminit.c:520-536]()

## VM Core API

The VM provides a rich API for internal and external components to interact with it:

1. **JNI (Java Native Interface)** - Standard interface for native code to interact with Java
2. **Internal VM Functions** - Used by VM components to access core functionality
3. **VM Hooks** - Event notification system for VM events
4. **JIT Interface** - Interface between the VM and JIT compiler
5. **Memory Manager Interface** - Interface for memory management operations

The internal VM functions table (`J9InternalVMFunctions`) provides a comprehensive API for VM functionality:

```mermaid
classDiagram
    class J9InternalVMFunctions {
        +internalEnterVMFromJNI()
        +internalExitVMToJNI()
        +internalAllocateUTF8()
        +findClassUTF8()
        +internalFindClass()
        +allocateAndInitializeMethodHandle()
        +createRAMClassFromROMClass()
        +dispatchNextException()
        +allocateObject()
        +instantiateClass()
        +setNativeOutOfMemoryError()
        +resolveMethodHandle()
        +sendCompleteInitialization()
    }
```

Sources: [runtime/vm/intfunc.c:39-78](), [runtime/oti/vm_api.h:44-70]()

## Integration Points Between Subsystems

The VM Core acts as a central coordinator between various subsystems, with several key integration points that enable smooth operation:

```mermaid
graph TD
    subgraph "VM Core"
        VMCore["VM Core"]
    end
    
    subgraph "Integration Points"
        WriteBarriers["Write Barriers"]
        StackMaps["Stack Maps"]
        FrameWalking["Frame Walking"]
        ClassBuild["Class Building"]
        ExceptionHandling["Exception Handling"]
        JNIInterface["JNI Interface"]
        VMHooks["VM Event Hooks"]
        SignalHandling["Signal Handling"]
    end
    
    VMCore --- WriteBarriers
    GC["Garbage Collection"] --- WriteBarriers
    JIT["JIT Compiler"] --- WriteBarriers
    
    VMCore --- StackMaps
    GC --- StackMaps
    JIT --- StackMaps
    
    VMCore --- FrameWalking
    ExceptionHandling --- FrameWalking
    Debugger["Debugger"] --- FrameWalking
    
    VMCore --- ClassBuild
    ClassLoading["Class Loading"] --- ClassBuild
    JIT --- ClassBuild
    
    VMCore --- ExceptionHandling
    JIT --- ExceptionHandling
    Interpreter["Interpreter"] --- ExceptionHandling
    
    VMCore --- JNIInterface
    NativeCode["Native Code"] --- JNIInterface
    
    VMCore --- VMHooks
    Extensions["VM Extensions"] --- VMHooks
    Monitoring["Monitoring"] --- VMHooks
    
    VMCore --- SignalHandling
    OS["Operating System"] --- SignalHandling
```

Sources: [runtime/oti/VMHelpers.hpp:2033-2068](), [runtime/vm/jvminit.c:274-289]()

## Summary

The OpenJ9 VM Core Architecture provides a robust foundation for executing Java applications. It consists of several closely integrated subsystems that collectively provide the Java runtime environment. The VM follows a carefully orchestrated lifecycle from initialization to shutdown, with well-defined interfaces between components.

Key strengths of the OpenJ9 VM Core Architecture include:

1. Modular design with clear component boundaries
2. Flexible execution model with interpreter and JIT compilation
3. Comprehensive memory management with multiple GC strategies
4. Robust thread management with support for various thread models
5. Extensive extension points through hooks and interfaces

Understanding the VM Core Architecture is essential for working with other subsystems like the JIT compiler, garbage collector, and class loader.

---

# Page: VM Initialization and Lifecycle

# VM Initialization and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java](jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java)
- [runtime/gc_base/StringTable.cpp](runtime/gc_base/StringTable.cpp)
- [runtime/j9vm/exports.cmake](runtime/j9vm/exports.cmake)
- [runtime/j9vm/j7vmi.c](runtime/j9vm/j7vmi.c)
- [runtime/j9vm/j9scar.tdf](runtime/j9vm/j9scar.tdf)
- [runtime/j9vm/j9vmnatives.xml](runtime/j9vm/j9vmnatives.xml)
- [runtime/j9vm/java11vmi.c](runtime/j9vm/java11vmi.c)
- [runtime/j9vm/javanextvmi.cpp](runtime/j9vm/javanextvmi.cpp)
- [runtime/j9vm/jvm.c](runtime/j9vm/jvm.c)
- [runtime/j9vm/module.xml](runtime/j9vm/module.xml)
- [runtime/jcl/common/getstacktrace.c](runtime/jcl/common/getstacktrace.c)
- [runtime/jcl/common/jclexception.cpp](runtime/jcl/common/jclexception.cpp)
- [runtime/nls/j9vm/j9vm.nls](runtime/nls/j9vm/j9vm.nls)
- [runtime/oti/ContinuationHelpers.hpp](runtime/oti/ContinuationHelpers.hpp)
- [runtime/oti/UnsafeAPI.hpp](runtime/oti/UnsafeAPI.hpp)
- [runtime/oti/VMHelpers.hpp](runtime/oti/VMHelpers.hpp)
- [runtime/oti/j9.h](runtime/oti/j9.h)
- [runtime/oti/j9cfg_builder.h](runtime/oti/j9cfg_builder.h)
- [runtime/oti/j9consts.h](runtime/oti/j9consts.h)
- [runtime/oti/j9nonbuilder.h](runtime/oti/j9nonbuilder.h)
- [runtime/oti/jvminit.h](runtime/oti/jvminit.h)
- [runtime/oti/vm_api.h](runtime/oti/vm_api.h)
- [runtime/oti/vmconstantpool.xml](runtime/oti/vmconstantpool.xml)
- [runtime/redirector/forwarders.m4](runtime/redirector/forwarders.m4)
- [runtime/redirector/module.xml](runtime/redirector/module.xml)
- [runtime/sunvmi/sunvmi.tdf](runtime/sunvmi/sunvmi.tdf)
- [runtime/util/thrhelp.c](runtime/util/thrhelp.c)
- [runtime/util/util.tdf](runtime/util/util.tdf)
- [runtime/vm/BytecodeInterpreter.hpp](runtime/vm/BytecodeInterpreter.hpp)
- [runtime/vm/ContinuationHelpers.cpp](runtime/vm/ContinuationHelpers.cpp)
- [runtime/vm/FastJNI_java_lang_Class.cpp](runtime/vm/FastJNI_java_lang_Class.cpp)
- [runtime/vm/FastJNI_java_lang_Throwable.cpp](runtime/vm/FastJNI_java_lang_Throwable.cpp)
- [runtime/vm/OutOfLineINL.hpp](runtime/vm/OutOfLineINL.hpp)
- [runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp](runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp)
- [runtime/vm/bindnatv.cpp](runtime/vm/bindnatv.cpp)
- [runtime/vm/callin.cpp](runtime/vm/callin.cpp)
- [runtime/vm/classsupport.c](runtime/vm/classsupport.c)
- [runtime/vm/createramclass.cpp](runtime/vm/createramclass.cpp)
- [runtime/vm/intfunc.c](runtime/vm/intfunc.c)
- [runtime/vm/j9vm.tdf](runtime/vm/j9vm.tdf)
- [runtime/vm/jnifield.cpp](runtime/vm/jnifield.cpp)
- [runtime/vm/jvminit.c](runtime/vm/jvminit.c)
- [runtime/vm/monhelpers.c](runtime/vm/monhelpers.c)
- [runtime/vm/montable.c](runtime/vm/montable.c)
- [runtime/vm/resolvesupport.cpp](runtime/vm/resolvesupport.cpp)
- [runtime/vm/vmbootlib.c](runtime/vm/vmbootlib.c)
- [runtime/vm/vmthinit.c](runtime/vm/vmthinit.c)

</details>



This page documents the initialization process, runtime stages, and shutdown sequence of the Eclipse OpenJ9 VM. Understanding these processes is critical for developers working with the JVM internals, those implementing VM extensions, or troubleshooting startup issues. For information about thread management after initialization, see [Thread Management](#2.2).

## Overview of VM Initialization

The Eclipse OpenJ9 JVM follows a multi-stage initialization process that prepares the runtime environment for Java code execution. This initialization sequence is driven by the JNI interface through `JNI_CreateJavaVM` and progresses through several well-defined stages, from port library initialization to JIT compiler setup.

```mermaid
flowchart TD
    Start([JNI_CreateJavaVM]) --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> PortLib["Initialize Port Library"]
    PortLib --> ThreadLib["Initialize Thread Library"]
    ThreadLib --> VMStruct["Allocate & Initialize VM Structures"]
    VMStruct --> RunStages["Run VM Initialization Stages"]
    RunStages --> LoadJCL["Load Java Class Library"]
    LoadJCL --> JIT["Initialize JIT Compiler"]
    JIT --> GC["Initialize GC System"]
    GC --> Done([VM Ready])

    classDef stages fill:#f9f9f9,stroke:#333,stroke-width:1px
    class RunStages stages
```

Sources: [runtime/vm/jvminit.c:215-240](). [runtime/vm/jvminit.c:233-239](), [runtime/j9vm/jvm.c:630-750]()

## VM Initialization Entry Points

The VM initialization begins with the JNI_CreateJavaVM function, which serves as the public entry point for creating a new Java Virtual Machine instance.

```mermaid
sequenceDiagram
    participant App as "Native Application"
    participant JNI as "JNI Interface"
    participant VM as "VM Initialization"
    participant Stages as "Initialization Stages"
    
    App->>JNI: JNI_CreateJavaVM(JavaVM**, JNIEnv**, JavaVMInitArgs*)
    JNI->>VM: protectedInitializeJavaVM()
    VM->>VM: initializeDllLoadTable()
    VM->>VM: processVMArgsFromFirstToLast()
    VM->>Stages: runInitializationStage(INTERPRETER_INITIALIZE)
    Stages->>VM: VMInitStages(stage)
    Stages->>VM: threadInitStages(stage)
    VM-->>JNI: Return JNI_OK
    JNI-->>App: Return created VM
```

Sources: [runtime/j9vm/jvm.c:628-750](), [runtime/vm/jvminit.c:233-239]()

### Key Entry Point Functions

1. **JNI_CreateJavaVM** - The public API entry point that applications call to create a new JVM instance.
2. **protectedInitializeJavaVM** - An internal function that handles the actual VM initialization process in a protected manner to catch exceptions.
3. **VMInitStages** - The main function that orchestrates the different initialization stages of the VM.

## VM Initialization Stages

The OpenJ9 JVM initializes in a series of well-defined stages, coordinated by the `VMInitStages` function. Each stage has specific responsibilities and dependencies on previous stages.

```mermaid
graph TD
    subgraph "VM Initialization Stages"
        INTERPRETER_INITIALIZE["Stage: INTERPRETER_INITIALIZE"]
        VM_INITIALIZATION["Stage: VM_INITIALIZATION"]
        THREADS_INITIALIZE["Stage: THREADS_INITIALIZE"]
        TRACE_INITIALIZE["Stage: TRACE_INITIALIZE"]
        HOOKS_INITIALIZE["Stage: HOOKS_INITIALIZE"]
        VM_GLOBAL_STORAGE_ALLOCATION["Stage: VM_GLOBAL_STORAGE_ALLOCATION"]
        CHARACTER_ENCODING["Stage: CHARACTER_ENCODING"]
        PORT_LIBRARY_RESERVE["Stage: PORT_LIBRARY_RESERVE"]
        VM_STARTUP["Stage: VM_STARTUP"]
    end

    INTERPRETER_INITIALIZE --> VM_INITIALIZATION
    VM_INITIALIZATION --> THREADS_INITIALIZE
    THREADS_INITIALIZE --> TRACE_INITIALIZE
    TRACE_INITIALIZE --> HOOKS_INITIALIZE
    HOOKS_INITIALIZE --> VM_GLOBAL_STORAGE_ALLOCATION
    VM_GLOBAL_STORAGE_ALLOCATION --> CHARACTER_ENCODING
    CHARACTER_ENCODING --> PORT_LIBRARY_RESERVE
    PORT_LIBRARY_RESERVE --> VM_STARTUP
```

Sources: [runtime/vm/jvminit.c:215-217](), [runtime/vm/jvminit.c:233-239]()

### Stage Details

The initialization proceeds through the following major stages:

1. **INTERPRETER_INITIALIZE**: Sets up the basic VM structures and prepares for further initialization.
   
2. **VM_INITIALIZATION**: Initializes core VM data structures, command line argument parsing, and selects the appropriate bytecode interpreter.
   
3. **THREADS_INITIALIZE**: Initializes thread management subsystems and creates the main Java thread.
   
4. **TRACE_INITIALIZE**: Sets up tracing and diagnostic capabilities.
   
5. **HOOKS_INITIALIZE**: Initializes the VM hook structure for event notification.
   
6. **VM_GLOBAL_STORAGE_ALLOCATION**: Allocates memory required for VM-wide data structures.
   
7. **CHARACTER_ENCODING**: Sets up character encoding support.
   
8. **PORT_LIBRARY_RESERVE**: Completes port library initialization and reserves resources.
   
9. **VM_STARTUP**: Performs final initialization steps before the VM is ready to execute Java code.

Sources: [runtime/vm/jvminit.c:215-240]()

## Key VM Runtime States and Flags

The VM's runtime state is controlled by a collection of flags that indicate its current operational status. These flags are stored in various fields of the `J9JavaVM` structure.

### Runtime Flags (runtimeFlags)

These flags control the overall behavior of the VM:

| Flag | Description |
|------|-------------|
| `J9_RUNTIME_INITIALIZED` | Indicates the VM has been successfully initialized |
| `J9_RUNTIME_SHUTDOWN` | Indicates the VM is in shutdown process |
| `J9_RUNTIME_EXIT_STARTED` | Set when VM exit process has started |
| `J9_RUNTIME_SHUTDOWN_STARTED` | Set during early shutdown phase |
| `J9_RUNTIME_JAVA_BASE_MODULE_CREATED` | Set when the java.base module is created |
| `J9_RUNTIME_JIT_ACTIVE` | Indicates the JIT compiler is active |

Sources: [runtime/oti/j9consts.h:269-303]()

### Extended Runtime Flags (extendedRuntimeFlags)

These flags control additional aspects of VM behavior:

| Flag | Description |
|------|-------------|
| `J9_EXTENDED_RUNTIME_DEBUG_MODE` | VM is running in debug mode |
| `J9_EXTENDED_RUNTIME_ENABLE_HCR` | Hot code replacement is enabled |
| `J9_EXTENDED_RUNTIME_CLASSLOADER_LOCKING_ENABLED` | Classloader locking is enforced |
| `J9_EXTENDED_RUNTIME_USE_VECTOR_REGISTERS` | Vector registers are enabled |

Sources: [runtime/oti/j9consts.h:305-336]()

## VM Structure Initialization

The core of the VM is the `J9JavaVM` structure, which contains or references all other major components of the system. This structure is initialized during the early stages of VM startup.

```mermaid
classDiagram
    class J9JavaVM {
        +J9InternalVMFunctions* internalVMFunctions
        +J9PortLibrary* portLibrary
        +J9MemoryManagerFunctions* memoryManagerFunctions
        +J9JITConfig* jitConfig
        +UDATA runtimeFlags
        +UDATA privateFlags
        +UDATA extendedRuntimeFlags
        +omrthread_t* exclusiveAccessState
        +J9Pool* dllLoadTable
        +J9VMInitArgs* vmArgsArray
    }
    
    class J9VMInitArgs {
        +JavaVMInitArgs* actualVMArgs
        +J9CmdLineOption* j9Options
        +UDATA nOptions
    }
    
    class J9VMThread {
        +J9JavaVM* javaVM
        +J9InternalVMFunctions* functions
        +omrthread_t osThread
        +UDATA publicFlags
        +UDATA privateFlags
        +j9object_t threadObject
        +J9VMThread* linkNext
        +J9VMThread* linkPrevious
    }
    
    J9JavaVM --> J9VMInitArgs : "vmArgsArray"
    J9JavaVM --> "0..*" J9VMThread : "mainThread"
```

Sources: [runtime/oti/j9.h:2450-2460](), [runtime/vm/jvminit.c:1065-1075]()

## Command Line Processing

During initialization, the VM processes command line arguments to configure itself appropriately. This processing happens in multiple phases:

1. **Registration of ignored options** - Some options are registered to be silently ignored
2. **Option mapping** - Some options are mapped to others with different syntax
3. **Option value extraction** - Values are extracted from options
4. **Option application** - The values are applied to configure the VM

```mermaid
flowchart TD
    Args[Command Line Arguments] --> Register["registerIgnoredOptions()"]
    Register --> ForwardPass["processVMArgsFromFirstToLast()"]
    ForwardPass --> |For each argument| FindArg["FIND_AND_CONSUME_VMARG()"]
    FindArg --> |Recognized| Apply["Apply option settings"]
    FindArg --> |Unrecognized| Next["Try next option"]
    Apply --> Next
    Next --> |More args| FindArg
    Next --> |Done| SetupDlls["modifyDllLoadTable()"]
    SetupDlls --> InitXRuns["initializeXruns()"]
```

Sources: [runtime/vm/jvminit.c:245-248](), [runtime/vm/jvminit.c:272-280]()

## Thread Initialization

Thread initialization is a critical component of VM startup. The VM initializes thread management subsystems and creates the main Java thread.

```mermaid
flowchart LR
    subgraph "Thread Initialization"
        ThreadStruct["Allocate J9VMThread structure"] --> AttachThread["Attach thread to VM"]
        AttachThread --> CreateMainThread["Create main Java thread"]
        CreateMainThread --> InitThread["Initialize thread structures"]
        InitThread --> RegisterHooks["Register thread hooks"]
    end
```

Sources: [runtime/vm/jvminit.c:618-620]()

The thread initialization process involves:

1. Allocating the thread structure for the main Java thread
2. Attaching the thread to the VM
3. Initializing thread-local storage
4. Setting up thread state monitoring
5. Creating the Java Thread object corresponding to the main thread

## Class Loading System Initialization

The class loading system is initialized to prepare for loading the Java class library:

1. Creating the bootstrap class loader
2. Setting up the class loader hierarchy
3. Initializing the class hash tables
4. Preparing internal classes needed for VM operation

```mermaid
flowchart TD
    subgraph "Class Loading Initialization"
        Bootstrap["Create bootstrap class loader"] --> ClassLoaderTable["Initialize class loader table"]
        ClassLoaderTable --> HashTable["Initialize class hash tables"]
        HashTable --> SystemClasses["Load essential system classes"]
    end
```

Sources: [runtime/vm/createramclass.cpp:460-465](), [runtime/vm/jvminit.c:740-755]()

## JIT Compiler Initialization

If enabled, the Just-In-Time (JIT) compiler is initialized during VM startup to optimize Java code execution:

1. Loading the JIT library
2. Initializing JIT data structures
3. Setting up compilation threads
4. Configuring optimization levels

## Garbage Collection Initialization

The Garbage Collection (GC) system is initialized to manage Java heap memory:

1. Creating the Java heap
2. Initializing GC algorithms
3. Setting up heap monitoring
4. Configuring GC policies based on command line options

## VM Shutdown Process

The VM shutdown process is triggered by a call to `DestroyJavaVM` or when the main Java thread exits. The shutdown follows these stages:

```mermaid
flowchart TD
    Start([VM Shutdown Trigger]) --> CheckFlag["Check J9_RUNTIME_EXIT_STARTED flag"]
    CheckFlag --> |Already Set| SuspendWait["Suspend thread indefinitely"]
    CheckFlag --> |Not Set| SetFlag["Set J9_RUNTIME_EXIT_STARTED flag"]
    SetFlag --> SidecarExit["Call sidecar exit hook (if present)"]
    SidecarExit --> TriggerHook["TRIGGER_J9HOOK_VM_SHUTTING_DOWN"]
    TriggerHook --> RunExitStages["Run exit stages"]
    RunExitStages --> AcquireExclusive["Acquire exclusive VM access"]
    AcquireExclusive --> CloseLibraries["Close all DLLs"]
    CloseLibraries --> FreeVM["Free VM resources"]
    FreeVM --> Exit([Process Exit])
```

Sources: [runtime/vm/jvminit.c:482-616]()

### Shutdown Stages

The VM shutdown proceeds through several stages:

1. **Mark exit started** - Flag to prevent multiple shutdown attempts
2. **Trigger shutdown hooks** - Notify components of impending shutdown
3. **Run exit stages** - Orderly shutdown of subsystems
4. **Wait for threads** - Ensure all threads are at safe points
5. **Release resources** - Free memory and other resources
6. **Exit process** - Final termination of the process

## Key Data Structures

### VM Structures

| Structure | Description |
|-----------|-------------|
| `J9JavaVM` | The main VM structure containing all VM-wide information |
| `J9VMThread` | Represents a Java thread in the VM |
| `J9VMInitArgs` | Contains VM initialization arguments |
| `J9Pool` | Pool data structure used for various VM components |
| `J9VMDllLoadInfo` | Information about a loaded native library |

Sources: [runtime/oti/j9.h:2450-2460](), [runtime/vm/jvminit.c:1040-1050]()

### Initialization State Management

The VM maintains its initialization state through a combination of flags and hooks, allowing for proper startup and shutdown sequencing:

| State Management | Description |
|-----------------|-------------|
| `runtimeFlags` | Primary flags indicating VM state |
| `vmExitCode` | Exit code to be returned by the process |
| `dllLoadTable` | Table of loaded native libraries |
| `hookInterface` | Interface for VM event notifications |

Sources: [runtime/oti/j9consts.h:269-303](), [runtime/vm/jvminit.c:1060-1075]()

## Conclusion

The VM initialization and lifecycle in Eclipse OpenJ9 is a complex, multi-stage process that sets up all the necessary components for executing Java code efficiently. Understanding this process is essential for diagnosing startup issues, implementing VM extensions, or modifying the JVM itself.

The initialization begins with JNI_CreateJavaVM, proceeds through various stages of setup, and eventually makes the VM ready to execute Java code. The shutdown process ensures an orderly release of resources when the VM terminates. Throughout its lifecycle, the VM maintains state information to coordinate the operations of its various subsystems.

---

# Page: Thread Management

# Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java](jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java)
- [runtime/gc_base/StringTable.cpp](runtime/gc_base/StringTable.cpp)
- [runtime/j9vm/exports.cmake](runtime/j9vm/exports.cmake)
- [runtime/j9vm/j7vmi.c](runtime/j9vm/j7vmi.c)
- [runtime/j9vm/j9scar.tdf](runtime/j9vm/j9scar.tdf)
- [runtime/j9vm/j9vmnatives.xml](runtime/j9vm/j9vmnatives.xml)
- [runtime/j9vm/java11vmi.c](runtime/j9vm/java11vmi.c)
- [runtime/j9vm/javanextvmi.cpp](runtime/j9vm/javanextvmi.cpp)
- [runtime/j9vm/jvm.c](runtime/j9vm/jvm.c)
- [runtime/j9vm/module.xml](runtime/j9vm/module.xml)
- [runtime/jcl/common/getstacktrace.c](runtime/jcl/common/getstacktrace.c)
- [runtime/jcl/common/jclexception.cpp](runtime/jcl/common/jclexception.cpp)
- [runtime/nls/j9vm/j9vm.nls](runtime/nls/j9vm/j9vm.nls)
- [runtime/oti/ContinuationHelpers.hpp](runtime/oti/ContinuationHelpers.hpp)
- [runtime/oti/UnsafeAPI.hpp](runtime/oti/UnsafeAPI.hpp)
- [runtime/oti/VMHelpers.hpp](runtime/oti/VMHelpers.hpp)
- [runtime/oti/j9.h](runtime/oti/j9.h)
- [runtime/oti/j9cfg_builder.h](runtime/oti/j9cfg_builder.h)
- [runtime/oti/j9consts.h](runtime/oti/j9consts.h)
- [runtime/oti/j9nonbuilder.h](runtime/oti/j9nonbuilder.h)
- [runtime/oti/jvminit.h](runtime/oti/jvminit.h)
- [runtime/oti/vm_api.h](runtime/oti/vm_api.h)
- [runtime/oti/vmconstantpool.xml](runtime/oti/vmconstantpool.xml)
- [runtime/redirector/forwarders.m4](runtime/redirector/forwarders.m4)
- [runtime/redirector/module.xml](runtime/redirector/module.xml)
- [runtime/sunvmi/sunvmi.tdf](runtime/sunvmi/sunvmi.tdf)
- [runtime/util/thrhelp.c](runtime/util/thrhelp.c)
- [runtime/util/util.tdf](runtime/util/util.tdf)
- [runtime/vm/BytecodeInterpreter.hpp](runtime/vm/BytecodeInterpreter.hpp)
- [runtime/vm/ContinuationHelpers.cpp](runtime/vm/ContinuationHelpers.cpp)
- [runtime/vm/FastJNI_java_lang_Class.cpp](runtime/vm/FastJNI_java_lang_Class.cpp)
- [runtime/vm/FastJNI_java_lang_Throwable.cpp](runtime/vm/FastJNI_java_lang_Throwable.cpp)
- [runtime/vm/OutOfLineINL.hpp](runtime/vm/OutOfLineINL.hpp)
- [runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp](runtime/vm/OutOfLineINL_jdk_internal_misc_Unsafe.cpp)
- [runtime/vm/bindnatv.cpp](runtime/vm/bindnatv.cpp)
- [runtime/vm/callin.cpp](runtime/vm/callin.cpp)
- [runtime/vm/classsupport.c](runtime/vm/classsupport.c)
- [runtime/vm/createramclass.cpp](runtime/vm/createramclass.cpp)
- [runtime/vm/intfunc.c](runtime/vm/intfunc.c)
- [runtime/vm/j9vm.tdf](runtime/vm/j9vm.tdf)
- [runtime/vm/jnifield.cpp](runtime/vm/jnifield.cpp)
- [runtime/vm/jvminit.c](runtime/vm/jvminit.c)
- [runtime/vm/monhelpers.c](runtime/vm/monhelpers.c)
- [runtime/vm/montable.c](runtime/vm/montable.c)
- [runtime/vm/resolvesupport.cpp](runtime/vm/resolvesupport.cpp)
- [runtime/vm/vmbootlib.c](runtime/vm/vmbootlib.c)
- [runtime/vm/vmthinit.c](runtime/vm/vmthinit.c)

</details>



Thread management in Eclipse OpenJ9 encompasses the lifecycle, scheduling, and synchronization of Java threads, including both platform (native OS) threads and virtual threads (starting from Java 21). This page describes the internal structures, mechanisms, and operations that OpenJ9 uses to implement Java threading capabilities.

For information about threading-related JIT optimizations, see [JIT Optimization Framework](#3.3).

## Thread Structure and Representation

The OpenJ9 runtime represents Java threads using a combination of data structures, with the core being the `J9VMThread` structure. This structure maintains the thread's state, execution context, and provides the interface between Java threads and native OS threads.

```mermaid
classDiagram
    class J9VMThread {
        +J9JavaVM* javaVM
        +omrthread_t osThread
        +j9object_t threadObject
        +j9object_t stackObject
        +UDATA publicFlags
        +UDATA privateFlags
        +UDATA* sp
        +U_8* pc
        +J9Method* literals
        +J9JavaStack* stackObject
        +j9object_t currentException
        +J9MonitorEnterRecord* monitorEnterRecords
    }
    
    class J9JavaVM {
        +J9InternalVMFunctions* internalVMFunctions
        +omrthread_monitor_t vmThreadListMutex
        +J9VMThread* mainThread
    }
    
    class J9JavaStack {
        +J9JavaStack* previous
        +UDATA* end
        +UDATA size
        +BOOLEAN isVirtual
    }
    
    J9VMThread --> J9JavaVM : "belongs to"
    J9VMThread --> J9JavaStack : "has"
    J9JavaVM --> J9VMThread : "manages"
```

Sources: [runtime/oti/j9nonbuilder.h:337-354](runtime/oti/j9nonbuilder.h:337-354), [runtime/vm/BytecodeInterpreter.hpp:167-181](runtime/vm/BytecodeInterpreter.hpp:167-181)

### Thread Flags and States

Threads in OpenJ9 have their state represented through flag bits in the `publicFlags` and `privateFlags` fields of the `J9VMThread` structure. These flags indicate various states and conditions like:

| Flag | Description |
|------|-------------|
| `J9_PUBLIC_FLAGS_VM_ACCESS` | Thread has VM access (can access VM data structures) |
| `J9_PUBLIC_FLAGS_THREAD_BLOCKED` | Thread is blocked on a monitor |
| `J9_PUBLIC_FLAGS_THREAD_WAITING` | Thread is in waiting state |
| `J9_PUBLIC_FLAGS_THREAD_SLEEPING` | Thread is sleeping |
| `J9_PUBLIC_FLAGS_THREAD_PARKED` | Thread is parked |
| `J9_PRIVATE_FLAGS_DAEMON_THREAD` | Thread is a daemon thread |
| `J9_PRIVATE_FLAGS_SYSTEM_THREAD` | Thread is a system thread |

Starting from Java 21, additional flags for virtual threads include:

| Flag | Description |
|------|-------------|
| `J9_PRIVATE_FLAGS_VIRTUAL_THREAD_HIDDEN_FRAMES` | Thread has hidden frames for virtual thread implementation |
| `JAVA_LANG_VIRTUALTHREAD_RUNNING` | Virtual thread is running |
| `JAVA_LANG_VIRTUALTHREAD_BLOCKING` | Virtual thread is in blocking state |

Sources: [runtime/oti/j9consts.h:146-178](runtime/oti/j9consts.h:146-178), [runtime/oti/j9consts.h:187-214](runtime/oti/j9consts.h:187-214), [runtime/oti/j9nonbuilder.h:302-313](runtime/oti/j9nonbuilder.h:302-313)

## Thread Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Creation: AttachCurrentThread
    Creation --> Initialization: threadInitStages
    Initialization --> Running: Thread.start()
    Running --> Blocked: monitor entry
    Running --> Waiting: Object.wait()
    Running --> TimedWaiting: Thread.sleep()
    Running --> Parked: LockSupport.park()
    Blocked --> Running: monitor acquired
    Waiting --> Running: Object.notify()
    TimedWaiting --> Running: timeout/interrupt
    Parked --> Running: LockSupport.unpark()
    Running --> Termination: DetachCurrentThread
    Termination --> [*]
```

### Thread Creation and Initialization

Thread creation in OpenJ9 involves multiple steps:

1. **OS Thread Creation**: An OS thread is created or attached using `omrthread_attach_ex`
2. **J9VMThread Allocation**: Memory is allocated for the `J9VMThread` structure
3. **Stack Allocation**: A Java stack is allocated for the thread
4. **Thread Initialization**: The thread is initialized through the `threadInitStages` function 
5. **Java Thread Object Creation**: A Java thread object is created and associated with the `J9VMThread`

```mermaid
flowchart TD
    A["JNI_CreateJavaVM/\nAttachCurrentThread"] --> B["Allocate J9VMThread"]
    B --> C["Allocate Java Stack"]
    C --> D["Initialize Thread (threadInitStages)"]
    D --> E["Create Java Thread Object"]
    E --> F["Add to VM's Thread List"]
    F --> G["Thread Ready to Execute"]
    
    subgraph "Threading API"
        A
    end
    
    subgraph "Thread Initialization"
        B
        C
        D
        E
        F
    end
    
    subgraph "Thread Execution"
        G
    end
```

Sources: [runtime/vm/jvminit.c:218-222](runtime/vm/jvminit.c:218-222), [runtime/j9vm/j7vmi.c](runtime/j9vm/j7vmi.c)

### Thread Termination

When a thread completes execution, the following steps occur:

1. **Notification**: Hooks like `J9HOOK_VM_THREAD_DESTROY` are triggered
2. **Resource Cleanup**: Thread resources are released
3. **OS Thread Detachment**: The OS thread is detached using `omrthread_detach`
4. **J9VMThread Deallocation**: The `J9VMThread` structure is freed

During JVM shutdown, `exitJavaVM` handles the orderly shutdown of all threads.

Sources: [runtime/vm/jvminit.c:482-616](runtime/vm/jvminit.c:482-616)

## Thread Synchronization

OpenJ9 implements Java synchronization primitives using native mechanisms and VM monitors.

### Monitor Operations

Java's synchronized blocks and methods are implemented using monitor operations:

1. **Monitor Entry**: Implemented through functions like `objectMonitorEnter`
2. **Monitor Exit**: Implemented through functions like `objectMonitorExit`
3. **Wait/Notify**: Implemented through Java's Object methods

```mermaid
sequenceDiagram
    participant JavaThread as "Java Thread"
    participant VMThread as "J9VMThread"
    participant Monitor as "Object Monitor"
    
    JavaThread->>VMThread: synchronized block entry
    VMThread->>Monitor: objectMonitorEnter()
    alt monitor free
        Monitor->>VMThread: acquire immediately
    else monitor owned
        Monitor->>VMThread: block thread
        Note over VMThread: Thread state: BLOCKED
        Monitor-->>VMThread: monitor released by owner
        Monitor->>VMThread: wake up thread
    end
    VMThread->>JavaThread: execute synchronized code
    
    JavaThread->>VMThread: synchronized block exit
    VMThread->>Monitor: objectMonitorExit()
    Monitor->>VMThread: release monitor
    Monitor->>VMThread: notify waiting threads
```

Sources: [runtime/vm/monhelpers.c](runtime/vm/monhelpers.c), [runtime/vm/BytecodeInterpreter.hpp:76](runtime/vm/BytecodeInterpreter.hpp:76)

### Thread Wait and Sleep

The `wait()`, `notify()`, and `sleep()` methods in Java are implemented using VM helpers:

1. **Wait**: Thread releases the monitor and enters WAITING state
2. **Notify**: Wakes up a single thread waiting on the monitor
3. **NotifyAll**: Wakes up all threads waiting on the monitor
4. **Sleep**: Puts the thread in TIMED_WAITING state without releasing any monitors

```mermaid
flowchart TD
    A["Thread.wait()"] --> B["Release Monitor"]
    B --> C["Set Thread State: WAITING"]
    C --> D["Thread Blocked"]
    D --> E{"Notification Received?"}
    E -->|"Yes"| F["Reacquire Monitor"]
    F --> G["Resume Execution"]
    
    H["Thread.notify()"] --> I["Select Waiting Thread"]
    I --> J["Signal Thread"]
    
    K["Thread.sleep()"] --> L["Set Thread State: TIMED_WAITING"]
    L --> M["Thread Blocked"]
    M --> N{"Sleep Time Elapsed?"}
    N -->|"Yes"| G
```

Sources: [runtime/j9vm/java11vmi.c](runtime/j9vm/java11vmi.c)

## Virtual Threads (Java 21+)

Starting from Java 21, OpenJ9 supports virtual threads, which are lightweight threads managed by the JVM rather than the OS.

### Continuation-Based Implementation

Virtual threads in OpenJ9 are implemented using continuations, which allow threads to be paused and resumed efficiently:

```mermaid
classDiagram
    class J9VMContinuation {
        +J9JavaStack* stackObject
        +UDATA* stackOverflowMark
        +UDATA* sp
        +U_8* pc
        +J9Method* literals
        +UDATA* arg0EA
        +J9MonitorEnterRecord* monitorEnterRecordPool
    }
    
    class VirtualThread {
        +long state
        +Continuation continuation
    }
    
    class Continuation {
        +J9VMContinuation* vmRef
    }
    
    VirtualThread --> Continuation : "uses"
    Continuation --> J9VMContinuation : "references"
```

Sources: [runtime/vm/ContinuationHelpers.cpp:42-161](runtime/vm/ContinuationHelpers.cpp:42-161), [jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java](jcl/src/java.base/share/classes/jdk/internal/vm/Continuation.java)

### Virtual Thread Mounting and Unmounting

Virtual threads are executed by carrier threads (platform threads) through a process of mounting and unmounting:

1. **Mounting**: A virtual thread's continuation is mounted on a carrier thread
2. **Execution**: The carrier thread executes the virtual thread's code
3. **Unmounting**: When a virtual thread blocks or yields, its continuation is unmounted from the carrier thread
4. **Parking**: The continuation is stored for later resumption

```mermaid
sequenceDiagram
    participant VT as "Virtual Thread"
    participant CT as "Carrier Thread (Platform)"
    participant VM as "VM Runtime"
    
    VT->>VM: schedule()
    VM->>CT: assign virtual thread
    CT->>VT: mount continuation
    Note over CT, VT: Carrier executes virtual thread code
    
    alt Blocking operation
        VT->>VM: blocking call
        VM->>VT: unmount continuation
        VM->>VT: park continuation
        VM->>CT: free carrier thread
    else Yield
        VT->>VM: yield()
        VM->>VT: unmount continuation
        VM->>VT: park continuation
        VM->>CT: free carrier thread
    end
    
    VM->>CT: assign virtual thread (later)
    CT->>VT: mount continuation
    Note over CT, VT: Execution resumes
```

Sources: [runtime/vm/ContinuationHelpers.cpp:164-210](runtime/vm/ContinuationHelpers.cpp:164-210)

## Thread Stack Management

OpenJ9 carefully manages thread stacks to support operations like method execution, exception handling, and garbage collection.

### Stack Structure

Each thread has a Java stack represented by the `J9JavaStack` structure:

```mermaid
classDiagram
    class J9JavaStack {
        +J9JavaStack* previous
        +UDATA* end
        +UDATA size
        +UDATA firstReferenceFrame
        +BOOLEAN isVirtual
    }
    
    class JavaStackFrame {
        +StackFrameType type
        +J9Method* method
        +UDATA* previousFrame
        +U_8* returnPC
    }
    
    J9JavaStack --> JavaStackFrame : "contains"
```

Sources: [runtime/vm/BytecodeInterpreter.hpp:419-481](runtime/vm/BytecodeInterpreter.hpp:419-481)

### Stack Overflow Detection

OpenJ9 implements stack overflow detection by:

1. Setting a safe region at the end of the stack (`stackOverflowMark`)
2. Checking if the stack pointer (`sp`) has crossed this boundary during method calls
3. Throwing a `StackOverflowError` when detected

```mermaid
flowchart TD
    A["Method Call"] --> B{"Check SP < stackOverflowMark?"}
    B -->|"Yes"| C["Continue Execution"]
    B -->|"No"| D["Stack Overflow Detected"]
    D --> E["Throw StackOverflowError"]
```

Sources: [runtime/oti/j9consts.h:74-90](runtime/oti/j9consts.h:74-90), [runtime/vm/jvminit.c:425-452](runtime/vm/jvminit.c:425-452)

## Thread Scheduling and Priorities

OpenJ9 maps Java thread priorities to native OS thread priorities using conversions defined in `javaPriority.h`.

Thread priority affects how the OS scheduler allocates CPU time to threads:

1. Java thread priorities range from `Thread.MIN_PRIORITY` (1) to `Thread.MAX_PRIORITY` (10)
2. OpenJ9 maps these to appropriate OS-specific priority values
3. The OS scheduler uses these priorities to determine thread execution time

Sources: [runtime/vm/jvminit.c:84](runtime/vm/jvminit.c:84)

## Thread-Local Storage

OpenJ9 provides thread-local storage mechanisms for both VM implementation needs and Java code through the `ThreadLocal` class. The VM implementation uses:

1. `threadGlobal` for accessing thread-specific data
2. Thread-local allocation buffers (TLABs) for efficient object allocation
3. Thread-specific caches for various operations

Sources: [runtime/oti/jvminit.h](runtime/oti/jvminit.h)

## Integration with JIT Compilation

The OpenJ9 JIT compiler integrates with the thread management system to:

1. Optimize thread synchronization operations
2. Compile frequently executed thread-related code
3. Handle thread transitions between interpreted and compiled code

```mermaid
flowchart TD
    A["Thread Execution"] --> B{"JIT Compiled Method?"}
    B -->|"Yes"| C["Execute Native Code"]
    B -->|"No"| D["Interpret Bytecode"]
    C --> E{"Thread Transition"}
    D --> E
    E --> A
```

Sources: [runtime/vm/BytecodeInterpreter.hpp:627-715](runtime/vm/BytecodeInterpreter.hpp:627-715)

## Conclusion

OpenJ9's thread management system provides a robust foundation for Java's multithreading capabilities, supporting both platform threads and virtual threads with efficient scheduling, synchronization, and stack management. The tight integration with other VM components like the JIT compiler and garbage collector ensures optimal performance for multithreaded Java applications.

---

# Page: Class Loading System

# Class Loading System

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
- [runtime/bcutil/ClassFileOracle.cpp](runtime/bcutil/ClassFileOracle.cpp)
- [runtime/bcutil/ClassFileOracle.hpp](runtime/bcutil/ClassFileOracle.hpp)
- [runtime/bcutil/ClassFileWriter.hpp](runtime/bcutil/ClassFileWriter.hpp)
- [runtime/bcutil/ComparingCursor.cpp](runtime/bcutil/ComparingCursor.cpp)
- [runtime/bcutil/ComparingCursor.hpp](runtime/bcutil/ComparingCursor.hpp)
- [runtime/bcutil/ROMClassBuilder.cpp](runtime/bcutil/ROMClassBuilder.cpp)
- [runtime/bcutil/ROMClassBuilder.hpp](runtime/bcutil/ROMClassBuilder.hpp)
- [runtime/bcutil/ROMClassCreationContext.hpp](runtime/bcutil/ROMClassCreationContext.hpp)
- [runtime/bcutil/ROMClassWriter.cpp](runtime/bcutil/ROMClassWriter.cpp)
- [runtime/bcutil/ROMClassWriter.hpp](runtime/bcutil/ROMClassWriter.hpp)
- [runtime/bcutil/bcutil.c](runtime/bcutil/bcutil.c)
- [runtime/bcutil/cfreader.c](runtime/bcutil/cfreader.c)
- [runtime/include/vendor_version.h](runtime/include/vendor_version.h)
- [runtime/jcl/common/clsldr.cpp](runtime/jcl/common/clsldr.cpp)
- [runtime/jcl/common/java_lang_Class.cpp](runtime/jcl/common/java_lang_Class.cpp)
- [runtime/jcl/common/jcldefine.c](runtime/jcl/common/jcldefine.c)
- [runtime/jcl/common/sun_misc_Unsafe.cpp](runtime/jcl/common/sun_misc_Unsafe.cpp)
- [runtime/jcl/common/system.c](runtime/jcl/common/system.c)
- [runtime/jcl/common/vm_scar.c](runtime/jcl/common/vm_scar.c)
- [runtime/jcl/uma/se11_exports.xml](runtime/jcl/uma/se11_exports.xml)
- [runtime/jcl/uma/sun_misc_Unsafe_exports.xml](runtime/jcl/uma/sun_misc_Unsafe_exports.xml)
- [runtime/nls/cfre/cfrerr.nls](runtime/nls/cfre/cfrerr.nls)
- [runtime/oti/cfr.h](runtime/oti/cfr.h)
- [runtime/oti/j9javaaccessflags.h](runtime/oti/j9javaaccessflags.h)
- [runtime/oti/j9modifiers_api.h](runtime/oti/j9modifiers_api.h)
- [runtime/oti/verbose_api.h](runtime/oti/verbose_api.h)
- [runtime/shared_common/Manager.cpp](runtime/shared_common/Manager.cpp)
- [runtime/shared_common/SCImplementedAPI.cpp](runtime/shared_common/SCImplementedAPI.cpp)
- [runtime/util/shchelp_j9.c](runtime/util/shchelp_j9.c)
- [runtime/util/strhelp.c](runtime/util/strhelp.c)
- [runtime/util/utf8hash.c](runtime/util/utf8hash.c)
- [runtime/util/vmargs.c](runtime/util/vmargs.c)
- [runtime/verbose/verbose.c](runtime/verbose/verbose.c)
- [runtime/vm/dllsup.c](runtime/vm/dllsup.c)
- [runtime/vm/lookupmethod.c](runtime/vm/lookupmethod.c)
- [runtime/vm/visible.c](runtime/vm/visible.c)
- [runtime/vm/vmprops.c](runtime/vm/vmprops.c)
- [test/functional/Java8andUp/src/org/openj9/test/vmArguments/VmArgumentTests.java](test/functional/Java8andUp/src/org/openj9/test/vmArguments/VmArgumentTests.java)
- [test/functional/TestUtilities/src/org/openj9/test/util/HelloWorld.java](test/functional/TestUtilities/src/org/openj9/test/util/HelloWorld.java)

</details>



This document describes the Eclipse OpenJ9 JVM's class loading system, which is responsible for locating, loading, parsing, and preparing Java classes for execution. The class loading system provides the foundation for Java's dynamic linking capabilities and enables features like lazy loading, runtime type checking, and namespace isolation.

## Class Loader Architecture

OpenJ9's class loading system implements the Java ClassLoader framework with a hierarchical delegation model. Each ClassLoader (except the bootstrap loader) has a parent loader, and the standard delegation pattern requires a ClassLoader to first ask its parent to load a class before attempting to load it itself.

```mermaid
graph TD
    subgraph "Class Loader Hierarchy"
        BL["Bootstrap ClassLoader"] --> EL["Extension ClassLoader"]
        EL --> AL["Application ClassLoader"]
        AL --> C1["Custom ClassLoader 1"]
        AL --> C2["Custom ClassLoader 2"]
        C1 --> C1C["Child of Custom 1"]
    end

    subgraph "Key Responsibilities"
        F["Find Class Files"]
        P["Parse Class Files"]
        V["Verify Class Structure"]
        R["Resolve References"]
        D["Define Classes"]
    end

    BL --- F
    BL --- P
    BL --- V
    BL --- R
    BL --- D

    subgraph "Native Implementation"
        CR["Class File Reader<br/>(cfreader.c)"]
        CFO["ClassFileOracle"]
        RCB["ROMClassBuilder"]
        LM["LoadModule"]
    end

    P --> CR
    V --> CFO
    R --> RCB
    D --> LM
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:88-166](). [runtime/bcutil/cfreader.c:22-123](). [runtime/bcutil/ClassFileOracle.hpp:1-25](). [runtime/bcutil/ROMClassBuilder.cpp:1-113]().

## Core Components of the Class Loading System

The class loading system consists of the following key components:

1. **ClassLoader** - The Java-side framework for class loading
2. **Class File Reader** - Native code for parsing and validating class files
3. **ROM Class Builder** - Transforms class files into JVM runtime format
4. **Class File Oracle** - Analyzes class file attributes and annotations

Each of these components plays a specific role in the process of loading and preparing classes for execution.

### ClassLoader

The `java.lang.ClassLoader` is an abstract class that defines the Java-side framework for class loading. It provides methods for loading classes, finding resources, and managing packages. 

Key aspects of the ClassLoader implementation:

- **Hierarchical delegation model** - Most loaders have a parent and delegate first
- **Built-in loaders** - Bootstrap, Extension, and Application loaders
- **Parallel-capable loading** - Support for concurrent class definition
- **Package management** - Tracking of defined packages and their metadata
- **Security checks** - Permission checks for class loading operations

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:88-316](). [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:396-475]().

### Class Representation

Once loaded, classes are represented by the `java.lang.Class` class, which encapsulates:

- Class metadata (name, package, modifiers)
- References to methods, fields, and constructors
- Reference to the ClassLoader that loaded it
- Connection to the VM's internal class representations

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java:107-156](). [runtime/jcl/common/java_lang_Class.cpp:22-30]().

## Class Loading Process

The class loading process follows these key steps:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CL as "ClassLoader"
    participant BR as "Bootstrap Resolution"
    participant CR as "Class Reader"
    participant RCB as "ROMClassBuilder"
    participant VM as "VM Internals"
    
    App->>CL: loadClass("com.example.MyClass")
    CL->>CL: Check if already loaded
    CL->>BR: Try parent class loader
    BR-->>CL: Return if found
    CL->>CL: findClass("com.example.MyClass")
    CL->>CR: Read class bytes
    CR->>CR: Parse class file format
    CR->>CR: Verify structure
    CR->>RCB: Build ROM class
    RCB->>VM: defineClass into JVM
    VM-->>CL: Return Class object
    CL-->>App: Return loaded class
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:396-475](). [runtime/bcutil/cfreader.c:129-387](). [runtime/bcutil/ROMClassBuilder.cpp:57-113]().

### Class Loading Initialization

When the VM starts, it initializes the class loading system in the following sequence:

1. Create the bootstrap ClassLoader
2. Initialize ClassLoader internal data structures
3. Configure the anonymous class loader
4. Set up the extension ClassLoader 
5. Create the application ClassLoader
6. Load core system classes

This initialization is critical for VM startup and happens before any application code runs.

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:187-321](). [runtime/jcl/common/system.c:356-467]().

### Finding Classes

To locate classes, ClassLoaders use a variety of mechanisms:

1. **Bootstrap ClassLoader** searches the boot classpath
2. **Extension ClassLoader** searches the extension directories
3. **Application ClassLoader** searches the application classpath 
4. **Custom ClassLoaders** typically override `findClass()` to implement custom search logic

When a class is requested, the ClassLoader first checks if it's already loaded, then delegates to its parent, and finally tries to find and load it itself.

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:396-475]().

## Class File Parsing

The class file parser in `cfreader.c` is responsible for reading the Java class file format and validating its structure. The parsing process includes:

```mermaid
flowchart TD
    Start["Start Parsing"] --> Magic["Read Magic Number (0xCAFEBABE)"]
    Magic --> Version["Read Version Numbers"]
    Version --> CheckVersion["Verify Version Compatibility"]
    CheckVersion --> ConstPool["Read Constant Pool"]
    ConstPool --> CheckPool["Validate Constant Pool"]
    CheckPool --> ClassInfo["Read Class Info<br/>(access flags, this class, super class)"]
    ClassInfo --> Interfaces["Read Interfaces"]
    Interfaces --> Fields["Read Fields"]
    Fields --> CheckFields["Validate Fields"]
    CheckFields --> Methods["Read Methods"]
    Methods --> CheckMethods["Validate Methods"]
    CheckMethods --> Attributes["Read Class Attributes"]
    Attributes --> CheckAttributes["Validate Attributes"]
    CheckAttributes --> End["Return Parsed Class File"]
```

The parser validates:
- Magic number and version compatibility
- Constant pool entries and references
- Field and method signatures
- Various attributes (e.g., Code, Exceptions, SourceFile)
- Class file structural constraints

Sources: [runtime/bcutil/cfreader.c:45-100](). [runtime/bcutil/cfreader.c:129-387](). [runtime/oti/cfr.h:33-373]().

### Class File Oracle

The `ClassFileOracle` analyzes class files and provides insights about:

- Special annotations (e.g., `@CallerSensitive`, `@FrameIteratorSkip`)
- Class file attributes and their meanings
- Verification of class file structure
- Handling of synthetic class elements

Sources: [runtime/bcutil/ClassFileOracle.cpp:32-101](). [runtime/bcutil/ClassFileOracle.hpp:1-25]().

## ROM Class Generation

After parsing, the class file is transformed into a "ROM Class" format that is optimized for runtime use. This process:

1. Reorganizes class data for efficient memory layout
2. Optimizes constant pool references
3. Prepares methods for JIT compilation
4. Sets up class metadata for the VM

The `ROMClassBuilder` is responsible for this transformation.

```mermaid
flowchart LR
    subgraph "Class File Format"
        CF_CP["Constant Pool"]
        CF_INFO["Class Info"]
        CF_FIELDS["Fields"]
        CF_METHODS["Methods"]
        CF_ATTRS["Attributes"]
    end
    
    subgraph "ROM Class Format"
        ROM_HEADER["ROM Class Header"]
        ROM_CP["ROM Constant Pool"]
        ROM_CLASS["ROM Class Data"]
        ROM_METHODS["ROM Methods"]
        ROM_FIELDS["ROM Fields"]
    end
    
    CF_CP --> ROM_CP
    CF_INFO --> ROM_HEADER
    CF_INFO --> ROM_CLASS
    CF_FIELDS --> ROM_FIELDS
    CF_METHODS --> ROM_METHODS
    CF_ATTRS --> ROM_CLASS
    
    ROM_HEADER --> J9CLASS["J9Class (Runtime)"]
    ROM_CP --> J9CLASS
    ROM_CLASS --> J9CLASS
    ROM_METHODS --> J9CLASS
    ROM_FIELDS --> J9CLASS
```

Sources: [runtime/bcutil/ROMClassBuilder.cpp:57-113](). [runtime/bcutil/ROMClassWriter.cpp:1-99]().

## Class Loading APIs

The class loading system exposes several key APIs:

### Java-Side APIs

| API | Purpose |
|-----|---------|
| `ClassLoader.loadClass(String name)` | Main method to load a class by name |
| `Class.forName(String className)` | Static utility to load a class with the caller's loader |
| `Class.forName(String, boolean, ClassLoader)` | Load a class with a specific loader and initialization control |
| `ClassLoader.defineClass(...)` | Convert bytes to a Class instance |
| `ClassLoader.findResource(String)` | Find a resource by name |

### Native APIs

| API | Purpose |
|-----|---------|
| `forNameImpl` | Native implementation of Class.forName |
| `defineClassImpl` | Native implementation of ClassLoader.defineClass |
| `j9bcutil_readClassFile` | Parse a class file buffer |
| `buildROMClass` | Transform parsed class into ROM format |

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java:404-474](). [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:396-475](). [runtime/jcl/common/java_lang_Class.cpp:22-30]().

## Class Loading Security

The class loading system includes several security mechanisms:

1. **Access Control** - Permission checks for class loading operations
2. **Package Sealing** - Ensures all classes in a package come from the same source
3. **Class Verification** - Validates class file structure and bytecode
4. **Protection Domains** - Associates classes with their security context

These security features ensure that classes can't bypass Java's security model during the loading process.

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:329-375](). [runtime/vm/visible.c:1-18]().

## Special Class Loading Features

### Anonymous Classes

OpenJ9 supports anonymous classes (classes not registered in the loader's namespace):

```mermaid
graph TD
    AC["Anonymous Class Loading"] --> ICL["InternalAnonymousClassLoader"]
    ICL --> DACL["defineAnonymousClass"]
    DACL --> NA["No classloader registry entry"]
    DACL --> NH["No hierarchy relationship"]
    DACL --> HS["Host class for context"]
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:161-166](). [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:262-265]().

### Parallel-Capable ClassLoaders

OpenJ9 supports parallel class definition to improve performance in multi-threaded environments:

```mermaid
flowchart TD
    PCC["Parallel-Capable ClassLoader"] --> REG["Register as parallel-capable<br/>registerAsParallelCapable()"]
    REG --> COLL["Store in parallelCapableCollection"]
    
    PCC --> LOCK["Class name-based locks"]
    LOCK --> LOAD["Concurrent class loading"]
    
    LOAD --> CHECK["Check if already loaded"]
    CHECK --> YES["If yes: return existing class"]
    CHECK --> NO["If no: continue loading"]
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:141-185](). [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:396-475]().

## Integration with Other Subsystems

The class loading system integrates with several other JVM subsystems:

1. **JIT Compiler** - Classes are prepared for JIT compilation
2. **Garbage Collector** - Class objects and metadata are managed by GC
3. **JNI** - Native methods can interact with class loading
4. **Method Handles** - Dynamic invocation works with loaded classes
5. **Security Manager** - Enforces permissions for class loading operations

Sources: [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandles.java:98-168](). [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java:93-190]().

## Class Loading System Initialization

The class loading system is initialized during JVM startup with this sequence:

```mermaid
sequenceDiagram
    participant VM as "VM Startup"
    participant BCL as "Bootstrap ClassLoader"
    participant ACL as "Application ClassLoader"
    participant STRCM as "String Intern Manager"
    participant SYS as "System Class"
    
    VM->>BCL: Create Bootstrap ClassLoader
    VM->>STRCM: Initialize String Intern Table
    VM->>ACL: Create Application ClassLoader
    BCL->>SYS: Load System class
    SYS->>SYS: Initialize system properties
    SYS->>SYS: Set up standard streams
    VM->>VM: Complete initialization
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:187-321](). [jcl/src/java.base/share/classes/java/lang/System.java:177-215](). [runtime/jcl/common/system.c:356-467]().

## Class Loading Error Handling

The class loading system has comprehensive error detection and reporting:

1. **ClassNotFoundException** - When a class can't be found
2. **NoClassDefFoundError** - When a class was found previously but is no longer available
3. **ClassFormatError** - When a class file is malformed
4. **UnsupportedClassVersionError** - When class version is not supported
5. **LinkageError** - Various errors during linking process

Sources: [runtime/nls/cfre/cfrerr.nls:50-56](). [runtime/bcutil/cfreader.c:80-122]().

## Summary

OpenJ9's class loading system provides the foundation for Java's dynamic linking capabilities. It's designed to be secure, efficient, and extensible, supporting both standard Java class loading semantics and advanced features like parallel-capable loaders and anonymous classes.

The system's architecture enables the JVM to load classes on demand, verify their structure, prepare them for execution, and link them with other classes, all while maintaining proper isolation between different class namespaces.

---

# Page: JIT Compiler System

# JIT Compiler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/aarch64/codegen/J9CodeGenerator.cpp](runtime/compiler/aarch64/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/aarch64/codegen/J9CodeGenerator.hpp](runtime/compiler/aarch64/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/arm/codegen/J9CodeGenerator.hpp](runtime/compiler/arm/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/codegen/J9CodeGenerator.cpp](runtime/compiler/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/codegen/J9CodeGenerator.hpp](runtime/compiler/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp](runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp)
- [runtime/compiler/compile/J9SymbolReferenceTable.cpp](runtime/compiler/compile/J9SymbolReferenceTable.cpp)
- [runtime/compiler/compile/J9SymbolReferenceTable.hpp](runtime/compiler/compile/J9SymbolReferenceTable.hpp)
- [runtime/compiler/control/CMakeLists.txt](runtime/compiler/control/CMakeLists.txt)
- [runtime/compiler/control/CompilationRuntime.hpp](runtime/compiler/control/CompilationRuntime.hpp)
- [runtime/compiler/control/CompilationThread.cpp](runtime/compiler/control/CompilationThread.cpp)
- [runtime/compiler/control/CompilationThread.hpp](runtime/compiler/control/CompilationThread.hpp)
- [runtime/compiler/control/CompileBeforeCheckpoint.cpp](runtime/compiler/control/CompileBeforeCheckpoint.cpp)
- [runtime/compiler/control/CompileBeforeCheckpoint.hpp](runtime/compiler/control/CompileBeforeCheckpoint.hpp)
- [runtime/compiler/control/DLLMain.cpp](runtime/compiler/control/DLLMain.cpp)
- [runtime/compiler/control/HookedByTheJit.cpp](runtime/compiler/control/HookedByTheJit.cpp)
- [runtime/compiler/control/J9Options.cpp](runtime/compiler/control/J9Options.cpp)
- [runtime/compiler/control/J9Options.hpp](runtime/compiler/control/J9Options.hpp)
- [runtime/compiler/control/JITClientCompilationThread.cpp](runtime/compiler/control/JITClientCompilationThread.cpp)
- [runtime/compiler/control/JITServerCompilationThread.cpp](runtime/compiler/control/JITServerCompilationThread.cpp)
- [runtime/compiler/control/JITServerHelpers.cpp](runtime/compiler/control/JITServerHelpers.cpp)
- [runtime/compiler/control/JITServerHelpers.hpp](runtime/compiler/control/JITServerHelpers.hpp)
- [runtime/compiler/control/OptionsPostRestore.cpp](runtime/compiler/control/OptionsPostRestore.cpp)
- [runtime/compiler/control/OptionsPostRestore.hpp](runtime/compiler/control/OptionsPostRestore.hpp)
- [runtime/compiler/control/rossa.cpp](runtime/compiler/control/rossa.cpp)
- [runtime/compiler/control/rossa.h](runtime/compiler/control/rossa.h)
- [runtime/compiler/env/J9KnownObjectTable.cpp](runtime/compiler/env/J9KnownObjectTable.cpp)
- [runtime/compiler/env/J9KnownObjectTable.hpp](runtime/compiler/env/J9KnownObjectTable.hpp)
- [runtime/compiler/env/J9PersistentInfo.hpp](runtime/compiler/env/J9PersistentInfo.hpp)
- [runtime/compiler/env/J9SharedCache.cpp](runtime/compiler/env/J9SharedCache.cpp)
- [runtime/compiler/env/J9SharedCache.hpp](runtime/compiler/env/J9SharedCache.hpp)
- [runtime/compiler/env/SharedCache.hpp](runtime/compiler/env/SharedCache.hpp)
- [runtime/compiler/env/VMJ9.cpp](runtime/compiler/env/VMJ9.cpp)
- [runtime/compiler/env/VMJ9.h](runtime/compiler/env/VMJ9.h)
- [runtime/compiler/env/VMJ9Server.cpp](runtime/compiler/env/VMJ9Server.cpp)
- [runtime/compiler/env/VMJ9Server.hpp](runtime/compiler/env/VMJ9Server.hpp)
- [runtime/compiler/env/j9method.cpp](runtime/compiler/env/j9method.cpp)
- [runtime/compiler/env/j9method.h](runtime/compiler/env/j9method.h)
- [runtime/compiler/env/j9methodServer.cpp](runtime/compiler/env/j9methodServer.cpp)
- [runtime/compiler/env/j9methodServer.hpp](runtime/compiler/env/j9methodServer.hpp)
- [runtime/compiler/exceptions/AOTFailure.hpp](runtime/compiler/exceptions/AOTFailure.hpp)
- [runtime/compiler/il/J9MethodSymbol.cpp](runtime/compiler/il/J9MethodSymbol.cpp)
- [runtime/compiler/il/J9MethodSymbol.hpp](runtime/compiler/il/J9MethodSymbol.hpp)
- [runtime/compiler/ilgen/IlGenerator.cpp](runtime/compiler/ilgen/IlGenerator.cpp)
- [runtime/compiler/ilgen/J9ByteCodeIlGenerator.hpp](runtime/compiler/ilgen/J9ByteCodeIlGenerator.hpp)
- [runtime/compiler/ilgen/Walker.cpp](runtime/compiler/ilgen/Walker.cpp)
- [runtime/compiler/net/CommunicationStream.hpp](runtime/compiler/net/CommunicationStream.hpp)
- [runtime/compiler/net/MessageTypes.cpp](runtime/compiler/net/MessageTypes.cpp)
- [runtime/compiler/net/MessageTypes.hpp](runtime/compiler/net/MessageTypes.hpp)
- [runtime/compiler/optimizer/EstimateCodeSize.cpp](runtime/compiler/optimizer/EstimateCodeSize.cpp)
- [runtime/compiler/optimizer/EstimateCodeSize.hpp](runtime/compiler/optimizer/EstimateCodeSize.hpp)
- [runtime/compiler/optimizer/InlinerTempForJ9.cpp](runtime/compiler/optimizer/InlinerTempForJ9.cpp)
- [runtime/compiler/optimizer/InterpreterEmulator.cpp](runtime/compiler/optimizer/InterpreterEmulator.cpp)
- [runtime/compiler/optimizer/InterpreterEmulator.hpp](runtime/compiler/optimizer/InterpreterEmulator.hpp)
- [runtime/compiler/optimizer/J9CallGraph.hpp](runtime/compiler/optimizer/J9CallGraph.hpp)
- [runtime/compiler/optimizer/J9EstimateCodeSize.cpp](runtime/compiler/optimizer/J9EstimateCodeSize.cpp)
- [runtime/compiler/optimizer/J9EstimateCodeSize.hpp](runtime/compiler/optimizer/J9EstimateCodeSize.hpp)
- [runtime/compiler/optimizer/J9Inliner.cpp](runtime/compiler/optimizer/J9Inliner.cpp)
- [runtime/compiler/optimizer/J9Inliner.hpp](runtime/compiler/optimizer/J9Inliner.hpp)
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp](runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp)
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.hpp](runtime/compiler/optimizer/J9RecognizedCallTransformer.hpp)
- [runtime/compiler/optimizer/J9TransformUtil.cpp](runtime/compiler/optimizer/J9TransformUtil.cpp)
- [runtime/compiler/optimizer/J9TransformUtil.hpp](runtime/compiler/optimizer/J9TransformUtil.hpp)
- [runtime/compiler/optimizer/UnsafeFastPath.cpp](runtime/compiler/optimizer/UnsafeFastPath.cpp)
- [runtime/compiler/optimizer/UnsafeFastPath.hpp](runtime/compiler/optimizer/UnsafeFastPath.hpp)
- [runtime/compiler/p/codegen/J9CodeGenerator.cpp](runtime/compiler/p/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/p/codegen/J9CodeGenerator.hpp](runtime/compiler/p/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/p/codegen/J9TreeEvaluator.cpp](runtime/compiler/p/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/runtime/CRRuntime.cpp](runtime/compiler/runtime/CRRuntime.cpp)
- [runtime/compiler/runtime/CRRuntime.hpp](runtime/compiler/runtime/CRRuntime.hpp)
- [runtime/compiler/runtime/IProfiler.cpp](runtime/compiler/runtime/IProfiler.cpp)
- [runtime/compiler/runtime/IProfiler.hpp](runtime/compiler/runtime/IProfiler.hpp)
- [runtime/compiler/runtime/J9Runtime.hpp](runtime/compiler/runtime/J9Runtime.hpp)
- [runtime/compiler/runtime/JITClientSession.cpp](runtime/compiler/runtime/JITClientSession.cpp)
- [runtime/compiler/runtime/JITClientSession.hpp](runtime/compiler/runtime/JITClientSession.hpp)
- [runtime/compiler/runtime/MetaData.cpp](runtime/compiler/runtime/MetaData.cpp)
- [runtime/compiler/runtime/RelocationRuntime.cpp](runtime/compiler/runtime/RelocationRuntime.cpp)
- [runtime/compiler/runtime/RelocationRuntime.hpp](runtime/compiler/runtime/RelocationRuntime.hpp)
- [runtime/compiler/x/amd64/codegen/J9CodeGenerator.hpp](runtime/compiler/x/amd64/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/amd64/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/amd64/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/x/codegen/J9CodeGenerator.cpp](runtime/compiler/x/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/x/codegen/J9CodeGenerator.hpp](runtime/compiler/x/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/codegen/J9TreeEvaluator.cpp](runtime/compiler/x/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/x/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/x/i386/codegen/J9CodeGenerator.hpp](runtime/compiler/x/i386/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/i386/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/i386/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/z/codegen/J9BCDTreeEvaluator.cpp](runtime/compiler/z/codegen/J9BCDTreeEvaluator.cpp)
- [runtime/compiler/z/codegen/J9CodeGenerator.cpp](runtime/compiler/z/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/z/codegen/J9CodeGenerator.hpp](runtime/compiler/z/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/z/codegen/J9TreeEvaluator.cpp](runtime/compiler/z/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/z/codegen/J9TreeEvaluator.hpp](runtime/compiler/z/codegen/J9TreeEvaluator.hpp)
- [runtime/nls/jitm/j9jit.nls](runtime/nls/jitm/j9jit.nls)

</details>



The Just-In-Time (JIT) Compiler System in Eclipse OpenJ9 transforms Java bytecode into optimized native machine code at runtime. This component is a critical performance element that enables JVM applications to achieve near-native execution speeds after warm-up. This page describes the architecture, components, and operation of the OpenJ9 JIT compiler system.

For information about architecture-specific code generation, see [Code Generation](#3.4). For information about the AOT (Ahead-of-Time) compilation subsystem, see [AOT Compilation](#3.5).

## Overview of JIT Compilation

The OpenJ9 JIT compiler identifies frequently executed methods ("hot" methods) and compiles them to native code during application execution. This compilation happens on separate compiler threads, allowing the application to continue running while methods are being optimized in the background.

```mermaid
flowchart TD
    JVM[/"Java Virtual Machine"\] --> ByteCode["Java Bytecode"]
    ByteCode --> Interpreter["Interpreter"]
    Interpreter --> |"Method becomes hot"| CompQueue["Compilation Queue"]
    
    subgraph "JIT Compilation Process"
        CompQueue --> CompThread["Compilation Thread"]
        CompThread --> IL["IL Generation"]
        IL --> Analysis["Analysis Phase"]
        Analysis --> Optimization["Optimization Phase"]
        Optimization --> CodeGen["Code Generation"]
        CodeGen --> NativeCode["Native Machine Code"]
    end
    
    NativeCode --> CodeCache["Code Cache"]
    
    Interpreter --> |"Method already compiled"| CodeCache
    CodeCache --> Execution["Execution"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [runtime/compiler/control/CompilationThread.cpp:156-156](runtime/compiler/control/CompilationThread.cpp:156-156)
- [runtime/compiler/control/CompilationThread.cpp:211-228](runtime/compiler/control/CompilationThread.cpp:211-228)
- [runtime/compiler/control/CompilationRuntime.hpp:227-265](runtime/compiler/control/CompilationRuntime.hpp:227-265)

## Core Components

The JIT Compiler System consists of several interrelated components that work together to transform bytecode into optimized machine code.

```mermaid
classDiagram
    class CompilationInfo {
        +getMethodQueueSize()
        +getCompilationQueueEntry()
        +shouldActivateNewCompThread()
    }

    class CompilationThread {
        +compilationThreadProc()
        +protectedCompilationThreadProc()
    }

    class MethodToBeCompiled {
        +_methodDetails
        +_optimizationPlan
        +_priority
        +_jitStateWhenQueued
    }

    class OptimizationPlan {
        +getOptLevel()
        +setOptLevel()
    }

    class CodeGenerator {
        +generate()
        +allocateRegister()
        +evaluate()
    }

    class VMAccess {
        +acquireVMAccessIfNeeded()
        +releaseVMAccessIfNeeded()
    }

    class JITOptions {
        +getOptLevel()
        +getInlinerOptions()
    }

    CompilationInfo "1" --> "*" CompilationThread : manages
    CompilationInfo "1" --> "*" MethodToBeCompiled : queues
    MethodToBeCompiled "1" --> "1" OptimizationPlan : has
    CompilationThread --> CodeGenerator : uses
    CompilationThread --> VMAccess : uses
    CodeGenerator --> JITOptions : configuredBy
```

Sources:
- [runtime/compiler/control/CompilationThread.cpp:414-521](runtime/compiler/control/CompilationThread.cpp:414-521)
- [runtime/compiler/control/CompilationRuntime.hpp:105-170](runtime/compiler/control/CompilationRuntime.hpp:105-170)
- [runtime/compiler/codegen/J9CodeGenerator.hpp:41-110](runtime/compiler/codegen/J9CodeGenerator.hpp:41-110)

### CompilationInfo and Thread Management

The `TR::CompilationInfo` class manages the compilation infrastructure including compilation threads and the queue of methods to be compiled. It monitors compilation load and can dynamically adjust resources based on workload.

```mermaid
flowchart TD
    CompInfo["CompilationInfo"] --> CompQueue["Compilation Queue"]
    CompInfo --> ThreadPool["Thread Pool"]
    CompInfo --> Options["Compilation Options"]
    
    CompQueue --> |prioritize| Methods["Methods to be Compiled"]
    ThreadPool --> |activate/suspend| CompThreads["Compilation Threads"]
    CompThreads --> |dequeue| Methods
    CompThreads --> |compile| CompiledCode["Compiled Method Code"]
    
    subgraph "Thread Management"
        CompInfo --> |monitor queue size| QueueMonitor["Queue Monitor"]
        QueueMonitor --> |"if queue grows"| SpawnThread["Spawn Thread Decision"]
        SpawnThread --> |"activate thread"| CompThreads
    end
```

Sources:
- [runtime/compiler/control/CompilationThread.cpp:480-612](runtime/compiler/control/CompilationThread.cpp:480-612)
- [runtime/compiler/control/CompilationRuntime.hpp:267-310](runtime/compiler/control/CompilationRuntime.hpp:267-310)

The system dynamically manages compiler threads based on queue backlog:

```cpp
// Activate new compilation thread when queue weight exceeds threshold
if (_queueWeight > _compThreadActivationThresholds[getNumCompThreadsActive()])
    return TR_yes;
```

Source: [runtime/compiler/control/CompilationThread.cpp:583-607](runtime/compiler/control/CompilationThread.cpp:583-607)

### Method Selection and Compilation Priorities

Methods are selected for compilation based on:
1. Sampling - methods that are frequently executed are detected via sampling
2. Direct invocation - methods can be explicitly marked for compilation
3. Recompilation - previously compiled methods may be recompiled at higher optimization levels

Methods in the compilation queue have different priorities:

| Priority Level | Description | Example Scenarios |
|----------------|-------------|-------------------|
| 0 (Highest) | Critical methods | Startup methods, synchronization primitives |
| 1 | High priority | Methods in hot path, JSR292 methods |
| 2 | Normal | Standard hot methods |
| 3 | Low | Methods compiled for future use |
| 4 (Lowest) | Background | Methods compiled during idle time |

Sources:
- [runtime/compiler/control/CompilationThread.cpp:669-739](runtime/compiler/control/CompilationThread.cpp:669-739)
- [runtime/compiler/control/CompilationRuntime.hpp:227-265](runtime/compiler/control/CompilationRuntime.hpp:227-265)

## Compilation Pipeline

The compilation pipeline consists of several phases that transform bytecode into optimized native code.

```mermaid
flowchart LR
    ByteCode["Java Bytecode"] --> ILGen["IL Generation"]
    ILGen --> Analysis["Analysis"]
    Analysis --> Optimization["Optimization"]
    Optimization --> CodeGen["Code Generation"]
    CodeGen --> NativeCode["Native Code"]
    
    subgraph "Analysis Phase"
        TypeAnalysis["Type Analysis"]
        ControlFlow["Control Flow Analysis"]
        DataFlow["Data Flow Analysis"]
        AliasAnalysis["Alias Analysis"]
    end
    
    subgraph "Optimization Phase"
        Inlining["Method Inlining"]
        LocalOpt["Local Optimizations"]
        GlobalOpt["Global Optimizations"]
        LoopOpt["Loop Optimizations"]
        EscapeAnalysis["Escape Analysis"]
    end
    
    Analysis --> TypeAnalysis
    Analysis --> ControlFlow
    Analysis --> DataFlow
    Analysis --> AliasAnalysis
    
    Optimization --> Inlining
    Optimization --> LocalOpt
    Optimization --> GlobalOpt
    Optimization --> LoopOpt
    Optimization --> EscapeAnalysis
```

Sources:
- [runtime/compiler/ilgen/Walker.cpp:53-114](runtime/compiler/ilgen/Walker.cpp:53-114)
- [runtime/compiler/optimizer/InlinerTempForJ9.cpp:98-144](runtime/compiler/optimizer/InlinerTempForJ9.cpp:98-144)

### IL Generation

The IL (Intermediate Language) generation phase translates Java bytecode into the JIT compiler's intermediate representation. This is performed by classes in the `TR::IL` namespace.

Key components:
- `TR::Walker`: Performs the actual bytecode traversal
- `TR::ByteCodeIterator`: Iterates through bytecode instructions
- `TR::IlGenerator`: Generates IL nodes from bytecode

Sources:
- [runtime/compiler/ilgen/Walker.cpp:151-207](runtime/compiler/ilgen/Walker.cpp:151-207)

### Optimization

The optimization phase applies various transformations to improve code performance.

Key optimizations include:
- Method inlining: Replaces method calls with the method body to eliminate call overhead
- Escape analysis: Identifies when objects can be allocated on the stack instead of the heap
- Loop optimization: Optimizes loop structures (unrolling, hoisting, etc.)
- Value propagation: Propagates constants and known values through the code
- Redundancy elimination: Removes redundant computations

Sources:
- [runtime/compiler/optimizer/InlinerTempForJ9.cpp:210-265](runtime/compiler/optimizer/InlinerTempForJ9.cpp:210-265)
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp:1-20](runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp:1-20)

### Code Generation

The code generation phase translates the optimized IL into native machine code for the target architecture.

OpenJ9 supports multiple architectures with specialized code generators:
- x86/x86-64: [runtime/compiler/x/codegen/J9TreeEvaluator.cpp](runtime/compiler/x/codegen/J9TreeEvaluator.cpp)
- PowerPC: [runtime/compiler/p/codegen/J9TreeEvaluator.cpp](runtime/compiler/p/codegen/J9TreeEvaluator.cpp)
- z/Architecture: [runtime/compiler/z/codegen/J9TreeEvaluator.cpp](runtime/compiler/z/codegen/J9TreeEvaluator.cpp)
- AArch64: [runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp)

Each architecture has a specialized "TreeEvaluator" that knows how to translate IL nodes into the appropriate machine instructions.

Sources:
- [runtime/compiler/codegen/J9CodeGenerator.cpp:74-85](runtime/compiler/codegen/J9CodeGenerator.cpp:74-85)
- [runtime/compiler/x/codegen/J9TreeEvaluator.cpp:95-107](runtime/compiler/x/codegen/J9TreeEvaluator.cpp:95-107)

## Optimization Levels

The JIT compiler supports multiple optimization levels, balancing compilation speed with code quality.

| Optimization Level | Description | Compilation Speed | Code Quality | Use Case |
|-------------------|-------------|------------------|--------------|----------|
| cold | Basic optimizations | Very Fast | Low | Methods called rarely |
| warm | Standard optimizations | Fast | Medium | Most methods |
| hot | Aggressive optimizations | Slow | High | Frequently called methods |
| scorching | Maximum optimizations | Very Slow | Very High | Critical hot paths |

The optimization level affects which optimizations are applied:

```mermaid
flowchart TD
    Method["Method Selected for Compilation"] --> Cold["Cold Level?"]
    Cold -->|Yes| ColdOpt["Basic Optimizations"]
    Cold -->|No| Warm["Warm Level?"]
    
    Warm -->|Yes| WarmOpt["Standard Optimizations<br>- Local Value Propagation<br>- Simple Inlining"]
    Warm -->|No| Hot["Hot Level?"]
    
    Hot -->|Yes| HotOpt["Aggressive Optimizations<br>- Global Value Propagation<br>- Loop Transformations<br>- Aggressive Inlining"]
    Hot -->|No| Scorching["Scorching Level"]
    
    Scorching --> ScorchingOpt["Maximum Optimizations<br>- Escape Analysis<br>- Advanced Loop Opts<br>- Vectorization<br>- Deep Inlining"]
    
    ColdOpt --> CodeGen["Code Generation"]
    WarmOpt --> CodeGen
    HotOpt --> CodeGen
    ScorchingOpt --> CodeGen
```

Sources:
- [runtime/compiler/control/J9Options.cpp:99-107](runtime/compiler/control/J9Options.cpp:99-107)
- [runtime/compiler/optimizer/InlinerTempForJ9.cpp:98-109](runtime/compiler/optimizer/InlinerTempForJ9.cpp:98-109)

## JITServer Architecture

OpenJ9 includes a JITServer mode that allows compilation to be offloaded to a remote server, reducing memory usage on client JVMs.

```mermaid
sequenceDiagram
    participant Client as "JIT Client VM"
    participant Server as "JIT Server"
    
    Client->>Server: Connect and authenticate
    Server-->>Client: Connection acknowledged
    
    loop For each method to compile
        Client->>Server: Send compilation request
        Server->>Server: Perform compilation
        Server-->>Client: Return compiled code
        Client->>Client: Install compiled code
    end
    
    Client->>Server: Disconnect
```

Sources:
- [runtime/compiler/control/JITClientCompilationThread.cpp:113-151](runtime/compiler/control/JITClientCompilationThread.cpp:113-151)
- [runtime/compiler/runtime/JITClientSession.cpp:1-20](runtime/compiler/runtime/JITClientSession.cpp:1-20)

The JITServer architecture consists of:
1. **JIT Client**: Runs in the application JVM and sends compilation requests
2. **JIT Server**: Dedicated process that receives requests and performs compilations
3. **Communication Layer**: Network protocol for exchanging compilation data

```mermaid
flowchart TD
    subgraph "Application JVM"
        AppCode["Application Code"]
        Interpreter["Interpreter"]
        JITClient["JIT Client"]
        CodeCache["Code Cache"]
    end
    
    subgraph "JITServer Process"
        JITServer["JIT Server"]
        CompThreads["Compilation Threads"]
        ServerCache["Method Cache"]
    end
    
    AppCode --> Interpreter
    Interpreter -->|"Hot method"| JITClient
    JITClient -->|"Compilation request"| JITServer
    JITServer --> CompThreads
    CompThreads -->|"Cache compiled data"| ServerCache
    ServerCache -->|"Reuse for similar requests"| CompThreads
    CompThreads -->|"Compiled code"| JITClient
    JITClient -->|"Install"| CodeCache
    Interpreter -->|"Jump to compiled code"| CodeCache
```

Sources:
- [runtime/compiler/net/CommunicationStream.hpp:23-30](runtime/compiler/net/CommunicationStream.hpp:23-30)
- [runtime/compiler/control/JITServerCompilationThread.cpp:1-20](runtime/compiler/control/JITServerCompilationThread.cpp:1-20)

## Integration with the VM

The JIT compiler integrates with the VM through various interfaces and hooks.

### VM Access and Synchronization

The JIT compiler needs to synchronize with the VM, especially for operations that affect the VM state, such as class loading and garbage collection.

Key synchronization mechanisms:
- `VMAccessCriticalSection`: Acquires VM access for operations that require it
- `ClassTableCriticalSection`: Provides safe access to the class table
- Monitors for thread synchronization

Source: [runtime/compiler/env/VMJ9.cpp:290-421](runtime/compiler/env/VMJ9.cpp:290-421)

### Runtime Helpers and VM Callbacks

The JIT compiler uses VM helpers for operations like:
- Object allocation
- Type checking
- Exception handling
- Synchronization operations

```mermaid
flowchart LR
    CompiledCode["Compiled Code"] --> |"Runtime helper call"| VMHelper["VM Helper Function"]
    VMHelper --> VMImplementation["VM Implementation"]
    
    subgraph "JIT-Generated Code"
        CompiledCode
    end
    
    subgraph "VM Runtime"
        VMHelper
        VMImplementation
    end
```

Sources:
- [runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp:28-65](runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp:28-65)
- [runtime/compiler/control/HookedByTheJit.cpp:290-350](runtime/compiler/control/HookedByTheJit.cpp:290-350)

## Performance Features

The JIT compiler includes several features to optimize application performance.

### Method Inlining

Method inlining is a key optimization that replaces method calls with the body of the called method, eliminating call overhead and enabling further optimizations.

The inliner uses heuristics to decide when to inline methods:
- Method size: Smaller methods are more likely to be inlined
- Call frequency: Frequently called methods are prioritized
- Call context: Methods called in hot paths are prioritized
- Special cases: Constructor calls, accessor methods, etc. have special handling

Source: [runtime/compiler/optimizer/InlinerTempForJ9.cpp:96-171](runtime/compiler/optimizer/InlinerTempForJ9.cpp:96-171)

### Profiling-Guided Optimization

The JIT compiler uses runtime profiling information to guide optimization decisions:

1. **Interpreter Profiling**: Collects data during interpreted execution
2. **Method Sampling**: Periodically samples thread stacks to identify hot methods
3. **Hardware Profiling**: Uses hardware performance counters (when available)

```mermaid
flowchart TD
    Execution["Method Execution"] --> Sampling["Sampling"]
    Sampling --> ProfileData["Profile Data"]
    ProfileData --> CompDecision["Compilation Decision"]
    ProfileData --> OptDecision["Optimization Decisions"]
    
    subgraph "Sampling Mechanisms"
        IntSampling["Interpreter Sampling"]
        MethodSampling["Method Sampling"]
        HWSampling["Hardware Sampling"]
    end
    
    Sampling --> IntSampling
    Sampling --> MethodSampling
    Sampling --> HWSampling
```

Sources:
- [runtime/compiler/runtime/IProfiler.cpp:1-15](runtime/compiler/runtime/IProfiler.cpp:1-15)
- [runtime/compiler/control/CompilationThread.cpp:159-175](runtime/compiler/control/CompilationThread.cpp:159-175)

### Recognized Methods

The JIT compiler specially handles certain frequently used methods from the Java standard library, replacing them with optimized implementations.

A subset of the recognized methods includes:

| Method | Optimization |
|--------|-------------|
| `java.lang.String.equals` | Special case comparison |
| `java.lang.Math` methods | Hardware instructions |
| `java.util.HashMap` methods | Optimized implementations |
| `java.util.ArrayList` methods | Optimized operations |

Source: [runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp:28-50](runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp:28-50)

## Conclusion

The JIT Compiler System in OpenJ9 is a sophisticated component that significantly contributes to Java application performance. By dynamically compiling hot methods to native code with various optimization levels, it balances startup time with steady-state performance. The JITServer capability further extends the system's versatility by allowing compilation to be offloaded to dedicated servers.

The compiler's integration with the VM, profiling-guided optimizations, and specialized handling of recognized methods all work together to deliver optimized performance across a variety of workloads and hardware platforms.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/control/CMakeLists.txt](runtime/compiler/control/CMakeLists.txt)
- [runtime/compiler/control/CompilationRuntime.hpp](runtime/compiler/control/CompilationRuntime.hpp)
- [runtime/compiler/control/CompilationThread.cpp](runtime/compiler/control/CompilationThread.cpp)
- [runtime/compiler/control/CompilationThread.hpp](runtime/compiler/control/CompilationThread.hpp)
- [runtime/compiler/control/CompileBeforeCheckpoint.cpp](runtime/compiler/control/CompileBeforeCheckpoint.cpp)
- [runtime/compiler/control/CompileBeforeCheckpoint.hpp](runtime/compiler/control/CompileBeforeCheckpoint.hpp)
- [runtime/compiler/control/DLLMain.cpp](runtime/compiler/control/DLLMain.cpp)
- [runtime/compiler/control/HookedByTheJit.cpp](runtime/compiler/control/HookedByTheJit.cpp)
- [runtime/compiler/control/J9Options.cpp](runtime/compiler/control/J9Options.cpp)
- [runtime/compiler/control/J9Options.hpp](runtime/compiler/control/J9Options.hpp)
- [runtime/compiler/control/OptionsPostRestore.cpp](runtime/compiler/control/OptionsPostRestore.cpp)
- [runtime/compiler/control/OptionsPostRestore.hpp](runtime/compiler/control/OptionsPostRestore.hpp)
- [runtime/compiler/control/rossa.cpp](runtime/compiler/control/rossa.cpp)
- [runtime/compiler/control/rossa.h](runtime/compiler/control/rossa.h)
- [runtime/compiler/env/J9PersistentInfo.hpp](runtime/compiler/env/J9PersistentInfo.hpp)
- [runtime/compiler/env/J9SharedCache.cpp](runtime/compiler/env/J9SharedCache.cpp)
- [runtime/compiler/env/J9SharedCache.hpp](runtime/compiler/env/J9SharedCache.hpp)
- [runtime/compiler/env/SharedCache.hpp](runtime/compiler/env/SharedCache.hpp)
- [runtime/compiler/exceptions/AOTFailure.hpp](runtime/compiler/exceptions/AOTFailure.hpp)
- [runtime/compiler/runtime/CRRuntime.cpp](runtime/compiler/runtime/CRRuntime.cpp)
- [runtime/compiler/runtime/CRRuntime.hpp](runtime/compiler/runtime/CRRuntime.hpp)
- [runtime/compiler/runtime/IProfiler.cpp](runtime/compiler/runtime/IProfiler.cpp)
- [runtime/compiler/runtime/IProfiler.hpp](runtime/compiler/runtime/IProfiler.hpp)
- [runtime/compiler/runtime/J9Runtime.hpp](runtime/compiler/runtime/J9Runtime.hpp)
- [runtime/compiler/runtime/MetaData.cpp](runtime/compiler/runtime/MetaData.cpp)
- [runtime/compiler/runtime/RelocationRuntime.cpp](runtime/compiler/runtime/RelocationRuntime.cpp)
- [runtime/compiler/runtime/RelocationRuntime.hpp](runtime/compiler/runtime/RelocationRuntime.hpp)
- [runtime/nls/jitm/j9jit.nls](runtime/nls/jitm/j9jit.nls)

</details>



This document describes the compilation pipeline of the Eclipse OpenJ9 JVM, detailing how Java bytecode is transformed into optimized native machine code. It covers the process from method selection to code generation and installation, including the key components involved in managing compilations and their interactions.

For information about the overall JIT compilation system, see [JIT Compiler System](#3). For details about the Intermediate Language representation, see [Intermediate Language and Analysis](#3.2).

## Overview

The compilation pipeline is responsible for taking methods selected for compilation, determining the appropriate optimization level, and transforming the bytecode into optimized native code. The pipeline is designed to handle everything from method selection criteria to code generation and installation.

```mermaid
flowchart TD
    subgraph "Method Selection"
        A["Method Execution in Interpreter"] --> B["Invocation Counter Reaches Zero"]
        C["Sampling Thread"] --> D["Method Detected as Hot"]
        E["Runtime Recompilation Request"] --> F["Method Needs Optimization"]
    end
    
    subgraph "Compilation Queuing"
        G["Create Compilation Request"]
        H["Determine Optimization Level"]
        I["Queue Method for Compilation"]
    end
    
    subgraph "Compilation Execution"
        J["Compilation Thread Picks Request"]
        K["IL Generation"]
        L["Optimization"]
        M["Code Generation"]
        N["Code Installation"]
    end
    
    B --> G
    D --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O["Method Execution using Compiled Code"]
    O --> |"Hot Method Detection"| F
```

Sources: [runtime/compiler/control/CompilationThread.cpp:270-488](). [runtime/compiler/control/rossa.cpp:276-425]()

## Method Selection and Compilation Requests

Before methods enter the compilation pipeline, they must be selected for compilation. OpenJ9 uses several mechanisms to identify methods worth compiling.

### Selection Mechanisms

1. **Invocation Counting**: Methods are given an initial invocation count that decreases on each call. When the count reaches zero, the method is selected for compilation.
2. **Sampling-based Selection**: A sampling thread periodically samples the execution stack. Methods that appear frequently are marked for compilation.
3. **Recompilation Requests**: Previously compiled methods can be selected for recompilation at higher optimization levels.

### Creating Compilation Requests

When a method is selected for compilation, a `TR_MethodToBeCompiled` object is created and populated with:

- Method details (captured in `TR::IlGeneratorMethodDetails`)
- An optimization plan (`TR::OptimizationPlan`)
- A compilation priority
- Other metadata needed for compilation

```mermaid
classDiagram
    class TR_MethodToBeCompiled {
        +TR::IlGeneratorMethodDetails _methodDetails
        +TR::OptimizationPlan* _optimizationPlan
        +CompilationPriority _priority
        +uint8_t _weight
        +UDATA _methodIsInSharedCache
        +void* _oldStartPC
        +bool isJNINative()
        +bool isAotLoad()
    }
    
    class CompilationPriority {
        <<enumeration>>
        MIN_PRIORITY
        LOW_PRIORITY
        NORMAL_PRIORITY
        HIGH_PRIORITY
        MAX_PRIORITY
    }
    
    class TR_OptimizationPlan {
        +OptimizationPlLevel _optLevel
        +bool _isDowngraded
        +getOptLevel()
        +isDowngraded()
    }
    
    TR_MethodToBeCompiled -- CompilationPriority : has
    TR_MethodToBeCompiled -- TR_OptimizationPlan : has
```

Sources: [runtime/compiler/control/MethodToBeCompiled.hpp](). [runtime/compiler/control/HookedByTheJit.cpp:400-450]()

### Optimization Plans

Each method is compiled with a specific optimization plan, which determines the optimization level and strategies. OpenJ9 defines several optimization levels:

| Optimization Level | Description | Common Use Cases |
|-------------------|-------------|------------------|
| `noOpt` | Minimal optimizations | Debugging, method body invalidation |
| `cold` | Basic optimizations | Infrequently executed methods |
| `warm` | Moderate optimizations | Normal method execution |
| `hot` | Aggressive optimizations | Frequently executed methods |
| `scorching` | Most aggressive optimizations | Extremely hot methods |

The optimization level is determined based on:
- Method execution frequency
- Method characteristics (size, complexity)
- System state (startup, steady-state)
- Compilation queue size

Sources: [runtime/compiler/control/OptimizationPlan.hpp](). [runtime/compiler/control/CompilationRuntime.hpp:350-363]()

## Compilation Queue Management

The compilation pipeline manages different queues for methods awaiting compilation.

### Queue Structure

```mermaid
flowchart TD
    A["TR::CompilationInfo"] --> B["Main Queue"]
    A --> C["Low Priority Queue (LPQ)"]
    A --> D["JProfiling Queue"]
    
    B --> |"Contains"| E["High Priority Requests"]
    B --> |"Contains"| F["Normal Priority Requests"]
    
    C --> |"Contains"| G["Upgrade Requests"]
    C --> |"Contains"| H["Interpreter-driven Low Priority"]
    C --> |"Contains"| I["Sampling-driven Low Priority"]
    
    D --> |"Contains"| J["Methods for Profiled Compilation"]
    
    K["Compilation Threads"] --> |"Process"| B
    K --> |"Process when Main Queue Empty"| C
    K --> |"Process when enabled"| D
```

Sources: [runtime/compiler/control/CompilationRuntime.hpp:107-217](). [runtime/compiler/control/CompilationThread.cpp:420-480]()

### Queue Prioritization and Downgrading

Methods can be downgraded in priority based on various factors:

- Queue size exceeds thresholds
- System is in startup phase with AOT enabled
- Runtime instrumentation is enabled
- Method is a JNI native or certain system methods

The `shouldDowngradeCompReq` method in `TR::CompilationInfo` evaluates these factors and decides whether a warm compilation should be downgraded to cold.

```mermaid
flowchart TD
    A["Method selected for compilation at warm"] --> B{"shouldDowngradeCompReq check"}
    B --> |"Queue size too large"| C["Downgrade to cold"]
    B --> |"Startup phase with AOT"| C
    B --> |"Runtime Instrumentation active"| C
    B --> |"JNI Native"| C
    B --> |"No downgrade needed"| D["Compile at warm"]
```

Sources: [runtime/compiler/control/CompilationThread.cpp:670-810]()

## Compilation Thread Management

The compilation pipeline uses dedicated threads to process the compilation queue.

### Thread States and Management

Compilation threads can be in various states:
- **Active**: Processing compilation requests
- **Idle**: Waiting for new compilation requests
- **DeepIdle**: In a deeper sleep state during periods of inactivity
- **Suspended**: Temporarily stopped due to system constraints

The number of active compilation threads is dynamically adjusted based on:
- Current queue size and weight
- CPU utilization
- Physical memory availability
- System configuration

```mermaid
stateDiagram-v2
    [*] --> ACTIVE
    ACTIVE --> IDLE: Queue empty
    IDLE --> ACTIVE: New requests
    IDLE --> DEEPIDLE: Extended inactivity
    DEEPIDLE --> ACTIVE: Significant new requests
    ACTIVE --> SUSPENDED: Exceed CPU entitlement
    ACTIVE --> SUSPENDED: Low memory condition
    SUSPENDED --> ACTIVE: Resource constraints resolved
```

Sources: [runtime/compiler/control/CompilationThread.cpp:477-612](). [runtime/compiler/control/CompilationRuntime.hpp:365-400]()

### Compilation Thread Processing Logic

When a compilation thread processes a method, it follows these steps:

1. Select a method from the queue based on priority
2. Create a compilation object (`TR::Compilation`)
3. Perform the compilation through various stages
4. Handle any exceptions that occur during compilation
5. Install the compiled code
6. Update method metadata

Sources: [runtime/compiler/control/CompilationThread.cpp](). [runtime/compiler/control/rossa.cpp:270-426]()

## Compilation Pipeline Execution

The actual compilation process consists of several stages executed within a compilation thread.

### Pipeline Stages

```mermaid
flowchart TD
    A["Method Selection"] --> B["IL Generation"]
    B --> C["Analysis"]
    C --> D["Optimization"]
    D --> E["Code Generation"]
    E --> F["Code Installation"]
    
    subgraph "IL Generation"
        B1["Build TR_MethodSymbol"]
        B2["Create IL Trees"]
        B3["Build CFG"]
    end
    
    subgraph "Analysis"
        C1["Type Analysis"]
        C2["Value Propagation"]
        C3["Escape Analysis"]
    end
    
    subgraph "Optimization"
        D1["Inlining"]
        D2["Loop Optimization"]
        D3["Code Specialization"]
    end
    
    subgraph "Code Generation"
        E1["Register Allocation"]
        E2["Instruction Selection"]
        E3["Binary Encoding"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
    
    C --> C1
    C1 --> C2
    C2 --> C3
    
    D --> D1
    D1 --> D2
    D2 --> D3
    
    E --> E1
    E1 --> E2
    E2 --> E3
```

Sources: [runtime/compiler/control/CompilationThread.cpp](). [runtime/compiler/runtime/MetaData.cpp]()

### Compilation Object

The `TR::Compilation` object coordinates the entire compilation process and maintains the state needed for compilation. It provides access to:

- The method being compiled
- The optimization level
- Compilation options
- IL trees and control flow graph
- Compilation region memory
- Profiling information

Sources: [runtime/compiler/control/CompilationThread.cpp]()

## Profiling Integration

The compilation pipeline integrates profiling information to make better optimization decisions.

### Interpreter Profiling

The `TR_IProfiler` collects profile data from interpreted method executions, including:

- Branch probabilities
- Virtual call targets
- Type information for parameters and variables
- Object allocation patterns

This information is used to guide various optimizations such as method inlining, branch prediction, and code specialization.

```mermaid
flowchart TD
    A["Interpreter Execution"] --> B["TR_IProfiler"]
    B --> C["Profile Data Storage"]
    
    C --> D["Method Compilation"]
    
    D --> E["Inlining Decisions"]
    D --> F["Type Specialization"]
    D --> G["Branch Optimization"]
    
    subgraph "Profile Data Types"
        H["Virtual Call Targets"]
        I["Branch Probabilities"]
        J["Type Information"]
        K["Allocation Patterns"]
    end
    
    C --> H
    C --> I
    C --> J
    C --> K
```

Sources: [runtime/compiler/runtime/IProfiler.cpp](). [runtime/compiler/runtime/IProfiler.hpp:26-64]()

### Hardware-based Profiling

On some platforms, hardware profiling mechanisms are used to collect additional runtime information that can guide recompilation decisions.

Sources: [runtime/compiler/runtime/HWProfiler.hpp]()

## Shared Cache and AOT Compilation

OpenJ9 supports Ahead-of-Time (AOT) compilation, where methods are compiled and stored in a shared cache for future use.

### AOT Compilation Process

```mermaid
flowchart TD
    A["Method Selected for AOT"] --> B["Normal JIT Compilation"]
    B --> C["Generate Relocation Records"]
    C --> D["Store in Shared Cache"]
    
    E["VM Startup"] --> F["Load AOT Code from Cache"]
    F --> G["Validate AOT Header"]
    G --> H["Relocate AOT Code"]
    H --> I["Install AOT Code"]
```

The `TR_J9SharedCache` class manages the shared cache operations, and the `TR_RelocationRuntime` handles the relocation of AOT compiled code.

Sources: [runtime/compiler/env/J9SharedCache.hpp](). [runtime/compiler/env/J9SharedCache.cpp](). [runtime/compiler/runtime/RelocationRuntime.cpp]()

### AOT Validation and Relocation

Before AOT compiled code can be used, it must be validated and relocated:

1. The AOT header is validated to ensure compatibility with the current JVM
2. References to classes, methods, and fields are resolved
3. Addresses are fixed up to account for the current memory layout
4. Assumptions made during compilation are validated

Sources: [runtime/compiler/runtime/RelocationRuntime.hpp:58-110](). [runtime/compiler/runtime/RelocationRuntime.cpp:234-267]()

## Error Handling and Recovery

The compilation pipeline includes mechanisms for handling errors and recovering from failed compilations.

### Compilation Error Types

OpenJ9 defines a comprehensive set of compilation error codes, including:

- Compilation failures due to unsupported features
- Excessive method complexity or size
- Memory allocation failures
- Class loading or resolution errors
- Code cache exhaustion

Sources: [runtime/compiler/control/rossa.cpp:167-226]()

### Recovery Strategies

When a compilation fails, the system can:

1. Downgrade to a lower optimization level
2. Leave the method to be interpreted
3. Attempt compilation again later
4. Use previously compiled code if available

Sources: [runtime/compiler/control/CompilationThread.cpp](). [runtime/compiler/control/rossa.cpp:276-426]()

## Conclusion

The OpenJ9 compilation pipeline is a sophisticated system that efficiently transforms Java bytecode into optimized native code. It balances compilation quality with resource usage through mechanisms like queue management, thread control, and optimization level selection. Integration with profiling data and the shared cache system further enhances its effectiveness in delivering high-performance Java applications.

---

# Page: Intermediate Language and Analysis

# Intermediate Language and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/codegen/CodeGenGPU.cpp](runtime/compiler/codegen/CodeGenGPU.cpp)
- [runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp](runtime/compiler/codegen/J9RecognizedMethodsEnum.hpp)
- [runtime/compiler/compile/J9SymbolReferenceTable.cpp](runtime/compiler/compile/J9SymbolReferenceTable.cpp)
- [runtime/compiler/compile/J9SymbolReferenceTable.hpp](runtime/compiler/compile/J9SymbolReferenceTable.hpp)
- [runtime/compiler/control/JITClientCompilationThread.cpp](runtime/compiler/control/JITClientCompilationThread.cpp)
- [runtime/compiler/control/JITServerCompilationThread.cpp](runtime/compiler/control/JITServerCompilationThread.cpp)
- [runtime/compiler/control/JITServerHelpers.cpp](runtime/compiler/control/JITServerHelpers.cpp)
- [runtime/compiler/control/JITServerHelpers.hpp](runtime/compiler/control/JITServerHelpers.hpp)
- [runtime/compiler/env/J9KnownObjectTable.cpp](runtime/compiler/env/J9KnownObjectTable.cpp)
- [runtime/compiler/env/J9KnownObjectTable.hpp](runtime/compiler/env/J9KnownObjectTable.hpp)
- [runtime/compiler/env/VMJ9.cpp](runtime/compiler/env/VMJ9.cpp)
- [runtime/compiler/env/VMJ9.h](runtime/compiler/env/VMJ9.h)
- [runtime/compiler/env/VMJ9Server.cpp](runtime/compiler/env/VMJ9Server.cpp)
- [runtime/compiler/env/VMJ9Server.hpp](runtime/compiler/env/VMJ9Server.hpp)
- [runtime/compiler/env/j9method.cpp](runtime/compiler/env/j9method.cpp)
- [runtime/compiler/env/j9method.h](runtime/compiler/env/j9method.h)
- [runtime/compiler/env/j9methodServer.cpp](runtime/compiler/env/j9methodServer.cpp)
- [runtime/compiler/env/j9methodServer.hpp](runtime/compiler/env/j9methodServer.hpp)
- [runtime/compiler/il/ILOps.hpp](runtime/compiler/il/ILOps.hpp)
- [runtime/compiler/il/J9DataTypes.cpp](runtime/compiler/il/J9DataTypes.cpp)
- [runtime/compiler/il/J9DataTypes.hpp](runtime/compiler/il/J9DataTypes.hpp)
- [runtime/compiler/il/J9IL.cpp](runtime/compiler/il/J9IL.cpp)
- [runtime/compiler/il/J9IL.hpp](runtime/compiler/il/J9IL.hpp)
- [runtime/compiler/il/J9MethodSymbol.cpp](runtime/compiler/il/J9MethodSymbol.cpp)
- [runtime/compiler/il/J9MethodSymbol.hpp](runtime/compiler/il/J9MethodSymbol.hpp)
- [runtime/compiler/il/J9Symbol.cpp](runtime/compiler/il/J9Symbol.cpp)
- [runtime/compiler/il/J9Symbol.hpp](runtime/compiler/il/J9Symbol.hpp)
- [runtime/compiler/il/J9SymbolReference.cpp](runtime/compiler/il/J9SymbolReference.cpp)
- [runtime/compiler/ilgen/IlGenerator.cpp](runtime/compiler/ilgen/IlGenerator.cpp)
- [runtime/compiler/ilgen/J9ByteCodeIlGenerator.hpp](runtime/compiler/ilgen/J9ByteCodeIlGenerator.hpp)
- [runtime/compiler/ilgen/Walker.cpp](runtime/compiler/ilgen/Walker.cpp)
- [runtime/compiler/net/CommunicationStream.hpp](runtime/compiler/net/CommunicationStream.hpp)
- [runtime/compiler/net/MessageTypes.cpp](runtime/compiler/net/MessageTypes.cpp)
- [runtime/compiler/net/MessageTypes.hpp](runtime/compiler/net/MessageTypes.hpp)
- [runtime/compiler/optimizer/EstimateCodeSize.cpp](runtime/compiler/optimizer/EstimateCodeSize.cpp)
- [runtime/compiler/optimizer/EstimateCodeSize.hpp](runtime/compiler/optimizer/EstimateCodeSize.hpp)
- [runtime/compiler/optimizer/InlinerTempForJ9.cpp](runtime/compiler/optimizer/InlinerTempForJ9.cpp)
- [runtime/compiler/optimizer/InterpreterEmulator.cpp](runtime/compiler/optimizer/InterpreterEmulator.cpp)
- [runtime/compiler/optimizer/InterpreterEmulator.hpp](runtime/compiler/optimizer/InterpreterEmulator.hpp)
- [runtime/compiler/optimizer/J9CallGraph.hpp](runtime/compiler/optimizer/J9CallGraph.hpp)
- [runtime/compiler/optimizer/J9EstimateCodeSize.cpp](runtime/compiler/optimizer/J9EstimateCodeSize.cpp)
- [runtime/compiler/optimizer/J9EstimateCodeSize.hpp](runtime/compiler/optimizer/J9EstimateCodeSize.hpp)
- [runtime/compiler/optimizer/J9Inliner.cpp](runtime/compiler/optimizer/J9Inliner.cpp)
- [runtime/compiler/optimizer/J9Inliner.hpp](runtime/compiler/optimizer/J9Inliner.hpp)
- [runtime/compiler/optimizer/J9Simplifier.cpp](runtime/compiler/optimizer/J9Simplifier.cpp)
- [runtime/compiler/optimizer/J9Simplifier.hpp](runtime/compiler/optimizer/J9Simplifier.hpp)
- [runtime/compiler/optimizer/J9TransformUtil.cpp](runtime/compiler/optimizer/J9TransformUtil.cpp)
- [runtime/compiler/optimizer/J9TransformUtil.hpp](runtime/compiler/optimizer/J9TransformUtil.hpp)
- [runtime/compiler/optimizer/J9ValuePropagation.cpp](runtime/compiler/optimizer/J9ValuePropagation.cpp)
- [runtime/compiler/optimizer/J9ValuePropagation.hpp](runtime/compiler/optimizer/J9ValuePropagation.hpp)
- [runtime/compiler/optimizer/SPMDParallelizer.cpp](runtime/compiler/optimizer/SPMDParallelizer.cpp)
- [runtime/compiler/optimizer/SPMDPreCheck.cpp](runtime/compiler/optimizer/SPMDPreCheck.cpp)
- [runtime/compiler/optimizer/TreeLowering.cpp](runtime/compiler/optimizer/TreeLowering.cpp)
- [runtime/compiler/optimizer/TreeLowering.hpp](runtime/compiler/optimizer/TreeLowering.hpp)
- [runtime/compiler/optimizer/UnsafeFastPath.cpp](runtime/compiler/optimizer/UnsafeFastPath.cpp)
- [runtime/compiler/optimizer/UnsafeFastPath.hpp](runtime/compiler/optimizer/UnsafeFastPath.hpp)
- [runtime/compiler/optimizer/VectorAPIExpansion.cpp](runtime/compiler/optimizer/VectorAPIExpansion.cpp)
- [runtime/compiler/optimizer/VectorAPIExpansion.hpp](runtime/compiler/optimizer/VectorAPIExpansion.hpp)
- [runtime/compiler/runtime/JITClientSession.cpp](runtime/compiler/runtime/JITClientSession.cpp)
- [runtime/compiler/runtime/JITClientSession.hpp](runtime/compiler/runtime/JITClientSession.hpp)
- [runtime/libffi/arm/gentramp.sh](runtime/libffi/arm/gentramp.sh)

</details>



This document describes the Intermediate Language (IL) used in the Eclipse OpenJ9 JIT compiler and the various analysis phases that operate on it. The IL serves as a bridge between Java bytecode and machine code, providing a representation that is easier to analyze and optimize. It focuses on the structure of the IL, its generation from bytecode, and the analysis phases that gather information for optimization.

For information about the optimization techniques that leverage these analyses, see [Optimization Framework](#3.3).

## IL Structure and Generation

The Intermediate Language (IL) is generated from Java bytecode as part of the compilation process. This transformation happens early in the pipeline and provides a foundation for subsequent analysis and optimization phases.

### Bytecode to IL Translation Process

The compilation pipeline begins with bytecode and progresses through several transformations:

```mermaid
graph TD
    Bytecode["Java Bytecode"] --> Walker["Bytecode Walker"]
    Walker --> ILNodes["IL Nodes"]
    ILNodes --> Trees["IL Trees"]
    Trees --> CFG["Control Flow Graph"]
    
    subgraph ILGeneration["IL Generation"]
        Walker
        ILNodes
        Trees
        CFG
    end
```

The translation from Java bytecode to IL is performed by the `TR_J9ByteCodeIlGenerator` class, which uses a walker pattern to process bytecode instructions. The walker, implemented in the `walker` method, iterates through the bytecode, translating each instruction into IL nodes.

The `walker` method in [runtime/compiler/ilgen/Walker.cpp:189-689]() processes bytecode by iterating through each instruction and generating the appropriate IL nodes:

```cpp
TR::Block * TR_J9ByteCodeIlGenerator::walker(TR::Block * prevBlock)
   {
   // ...
   while (_bcIndex < _maxByteCodeIndex)
      {
      // ...
      uint8_t opcode = _code[_bcIndex];
      // ...
      _bc = convertOpCodeToByteCodeEnum(opcode);
      stashArgumentsForOSR(_bc);
      switch (_bc)
         {
         case J9BCaconstnull: loadConstant(TR::aconst, (void *)0);  _bcIndex += 1; break;
         case J9BCiconstm1:   loadConstant(TR::iconst, -1); _bcIndex += 1; break;
         case J9BCiconst0: loadConstant(TR::iconst, 0); _bcIndex += 1; break;
         // ... many more bytecode handling cases
         }
      }
   // ...
   }
```

The translation process:
1. Reads the bytecode instruction
2. Converts it to an internal bytecode enum
3. Processes the instruction based on its type
4. Generates appropriate IL nodes
5. Updates the bytecode index to move to the next instruction

Each Java bytecode instruction maps to one or more IL nodes. For example:
- Java bytecode `iconst_1` becomes an IL node with opcode `TR::iconst` and value 1
- Java bytecode `iadd` becomes a `TR::iadd` node with two child nodes representing operands
- Java bytecode `invokevirtual` becomes a call node with children for receiver and arguments

The walker maintains a stack of values during translation, mirroring the Java bytecode stack, popping and pushing values as it processes instructions.

Sources: [runtime/compiler/ilgen/Walker.cpp](), [runtime/compiler/ilgen/J9ByteCodeIlGenerator.hpp]()

### IL Node Hierarchy

The IL consists of various node types organized in a hierarchical structure:

```mermaid
graph TD
    ILNode["IL Node"] --> Expression["Expression Node"]
    ILNode --> Call["Call Node"]
    ILNode --> Control["Control Flow Node"]
    ILNode --> Memory["Memory Access Node"]
    ILNode --> Constant["Constant Node"]
    
    Expression --> Add["iadd, fadd, etc"]
    Expression --> Sub["isub, fsub, etc"]
    Expression --> Mul["imul, fmul, etc"]
    
    Call --> DirectCall["Direct Call"]
    Call --> VirtualCall["Virtual Call"]
    Call --> InterfaceCall["Interface Call"]
    
    Control --> If["If Statement"]
    Control --> Switch["Switch Statement"]
    Control --> Loop["Loop Structure"]
    
    Memory --> Load["Load (iload, aload, etc)"]
    Memory --> Store["Store (istore, astore, etc)"]
    
    Constant --> IconstNode["iconst"]
    Constant --> FconstNode["fconst"]
    Constant --> AconstNode["aconst"]
```

The IL nodes represent different operations or constructs:

1. **Expression Nodes**: Represent arithmetic, logical, and other operations. Examples include `TR::iadd` (integer addition), `TR::isub` (integer subtraction), and `TR::imul` (integer multiplication).

2. **Call Nodes**: Represent method calls. The OpenJ9 IL includes several types of call nodes:
   - `TR::call` for direct calls to resolved methods
   - `TR::vcall` for virtual method calls
   - `TR::icall` for interface method calls
   - `TR::acall`, `TR::lcall`, etc. for calls with different return types

3. **Control Flow Nodes**: Represent branches, switches, and other control flow constructs. Examples include `TR::ifcmpne` (if not equal), `TR::ifcmplt` (if less than), and `TR::goto` (unconditional branch).

4. **Memory Access Nodes**: Represent loads and stores to variables, fields, arrays. Examples include `TR::iload` (load integer), `TR::astore` (store reference), `TR::iaload` (load from integer array).

5. **Constant Nodes**: Represent literal values. Examples include `TR::iconst` (integer constant), `TR::fconst` (float constant), and `TR::aconst` (reference constant, typically null).

From [runtime/compiler/env/j9method.cpp:77-88](), we can see how different data types are mapped to IL opcodes:

```cpp
static TR::DataType J9ToTRMap[] =
   { TR::NoType, TR::Int8, TR::Int8, TR::Int16, TR::Int16, TR::Float, TR::Int32, TR::Double, TR::Int64, TR::Address, TR::Address };
static TR::ILOpCodes J9ToTRDirectCallMap[] =
   { TR::call, TR::icall, TR::icall, TR::icall, TR::icall, TR::fcall, TR::icall, TR::dcall, TR::lcall, TR::acall };
static TR::ILOpCodes J9ToTRIndirectCallMap[] =
   { TR::calli, TR::icalli, TR::icalli, TR::icalli, TR::icalli, TR::fcalli, TR::icalli, TR::dcalli, TR::lcalli, TR::acalli };
static TR::ILOpCodes J9ToTRReturnOpCodeMap[] =
   { TR::Return, TR::ireturn, TR::ireturn, TR::ireturn, TR::ireturn, TR::freturn, TR::ireturn, TR::dreturn, TR::lreturn, TR::areturn };
```

These maps show how Java types are mapped to TR data types and how different operation codes are chosen based on the operand types.

Sources: [runtime/compiler/env/j9method.cpp](), [runtime/compiler/ilgen/Walker.cpp]()

### IL Tree and Control Flow Structure

The IL is organized into a hierarchical structure:

1. **Nodes**: Individual IL operations with opcodes, data types, and child references
2. **Trees**: A tree of nodes representing an expression or statement, with a root node and child nodes
3. **TreeTops**: A sequence of trees, where each tree represents a statement in the program
4. **Basic Blocks**: Sequences of TreeTops that execute without branches or targets in the middle
5. **Control Flow Graph (CFG)**: A graph where nodes are basic blocks and edges represent control flow

This structure allows for both local analysis within expressions and global analysis across the control flow of the program.

The OpenJ9 IL design enables efficient analysis because:
- Expression trees capture data dependencies explicitly
- Control flow is represented separately from expressions
- Data types are explicitly represented in nodes
- Operations are represented at a higher level than machine instructions

Sources: [runtime/compiler/ilgen/Walker.cpp](), [runtime/compiler/ilgen/IlGenerator.cpp]()

## Analysis Phases

Once the IL is generated, various analysis phases operate on it to gather information that can be used for optimization.

```mermaid
graph TD
    IL["Intermediate Language"] --> ValueProp["Value Propagation"]
    IL --> TypeAnalysis["Type Analysis"]
    IL --> CFAnalysis["Control Flow Analysis"]
    
    ValueProp --> ValueConstraints["Value Constraints"]
    TypeAnalysis --> TypeInfo["Type Information"]
    CFAnalysis --> LoopInfo["Loop Information"]
    
    ValueConstraints --> Inlining["Method Inlining"]
    TypeInfo --> Devirt["Devirtualization"]
    LoopInfo --> LoopOpt["Loop Optimizations"]
```

### Value Propagation

Value propagation is a cornerstone analysis in the OpenJ9 JIT compiler. It tracks the possible values of variables throughout the program, creating and propagating constraints that represent what is known about each value.

The `TR_J9ValuePropagation` class [runtime/compiler/optimizer/J9ValuePropagation.cpp]() implements this analysis. It creates constraints for variables based on assignments, conditionals, and other operations, and propagates these constraints through the control flow graph.

Key aspects of value propagation include:

1. **Constant Propagation**: Tracking when a variable has a known constant value, which enables constant folding and dead code elimination.

2. **Constraint Creation**: Creating constraints that represent what is known about a value, such as:
   - Value is a specific constant
   - Value is within a certain range
   - Value is of a specific type
   - Value has specific properties (null/non-null, etc.)

3. **Constraint Propagation**: Propagating constraints through operations and control flow paths to derive new constraints.

4. **BCD Sign Constraints**: Special handling for binary coded decimal (BCD) types, tracked through the `getBCDSignConstraints` method:

   ```cpp
   TR::VP_BCDSign **J9::ValuePropagation::getBCDSignConstraints(TR::DataType dt)
   {
      TR_ASSERT(dt.isBCD(),"dt %s not a bcd type\n",dt.toString());
      if (_bcdSignConstraints == NULL)
         {
         size_t size = TR::DataType::numBCDTypes() * TR_Sign_Num_Types * sizeof(TR::VP_BCDSign*);
         _bcdSignConstraints = (TR::VP_BCDSign**)trMemory()->allocateStackMemory(size);
         memset(_bcdSignConstraints, 0, size);
         }
      return _bcdSignConstraints + (dt-TR::FirstBCDType)*TR_Sign_Num_Types;
   }
   ```

5. **Call Folding**: Identifying method calls whose result can be determined at compile time, implemented in methods like `transformCallToIconstInPlaceOrInDelayedTransformations`:

   ```cpp
   void J9::ValuePropagation::transformCallToIconstInPlaceOrInDelayedTransformations(
      TR::TreeTop* callTree, int32_t result, bool isGlobal, bool inPlace, bool requiresGuard)
   {
      TR::Node * callNode = callTree->getNode()->getFirstChild();
      TR::Method * calledMethod = callNode->getSymbol()->castToMethodSymbol()->getMethod();
      const char *signature = calledMethod->signature(comp()->trMemory(), stackAlloc);
      if (inPlace)
         {
         if (trace())
            traceMsg(comp(), "Fold the call to %s on node %p to %d\n", signature, callNode, result);
         replaceByConstant(callNode, TR::VPIntConst::create(this, result), isGlobal);
         }
      else
         {
         if (trace())
            traceMsg(comp(), "The call to %s on node %p will be folded to %d in delayed transformations\n", 
                     signature, callNode, result);
         _callsToBeFoldedToNode.add(new (trStackMemory()) TreeNodeResultPair(callTree, 
            TR::Node::iconst(callTree->getNode()->getFirstChild(), result), requiresGuard));
         }
   }
   ```

Sources: [runtime/compiler/optimizer/J9ValuePropagation.cpp](), [runtime/compiler/optimizer/J9ValuePropagation.hpp]()

### Type Analysis

Type analysis determines the precise types of objects and variables. In OpenJ9, this is integrated with value propagation and leverages the class hierarchy information from the `TR_PersistentCHTable`.

Key aspects of type analysis include:

1. **Class Hierarchy Analysis**: Using the class hierarchy to determine possible types for reference variables.

2. **Devirtualization**: Identifying when virtual calls can be converted to direct calls based on type information.

3. **Type Constraints**: Creating and propagating constraints that represent type information for reference variables.

4. **Object Identity**: Tracking known objects through the `KnownObjectTable` mechanism, enabling more precise analysis.

The `getObjectLocationFromConstraint` method in [runtime/compiler/optimizer/J9ValuePropagation.cpp:156-172]() shows how type information is used to locate actual objects:

```cpp
uintptr_t* J9::ValuePropagation::getObjectLocationFromConstraint(TR::VPConstraint *constraint)
{
   uintptr_t* objectLocation = NULL;
   if (constraint->isConstString())
      {
      // VPConstString constraint, the symref is resolved for VPConstString constraint
      objectLocation = (uintptr_t*)constraint->getClassType()->asConstString()->getSymRef()
                       ->getSymbol()->castToStaticSymbol()->getStaticAddress();
      }
   else if (constraint->getKnownObject())
      {
      TR::KnownObjectTable::Index index = constraint->getKnownObject()->getIndex();
      if (index != TR::KnownObjectTable::UNKNOWN)
         objectLocation = comp()->getKnownObjectTable()->getPointerLocation(index);
      }
   return objectLocation;
}
```

The results of type analysis are used extensively in optimizations like method inlining, where knowledge of the actual types enables more aggressive inlining decisions.

Sources: [runtime/compiler/env/CHTable.hpp](), [runtime/compiler/optimizer/J9ValuePropagation.cpp]()

### Control Flow Analysis

Control flow analysis examines the program's control flow graph to identify patterns that can be optimized. This includes:

1. **Loop Identification**: Finding loops in the control flow graph, which is crucial for loop-specific optimizations.

2. **Loop Nesting Depth**: Determining the nesting depth of loops, which affects optimization decisions:

   ```cpp
   int32_t J9::TransformUtil::getLoopNestingDepth(TR::Compilation *comp, TR::Block *block)
   {
      TR_RegionStructure *region = block->getParentStructureIfExists(comp->getFlowGraph());
      int32_t nestingDepth = 0;
      while (region && region->isNaturalLoop())
         {
         nestingDepth++;
         region = region->getParent();
         }
      return nestingDepth;
   }
   ```

3. **Path Profiling**: Using runtime feedback to identify hot paths through the code.

4. **Exception Path Analysis**: Identifying and optimizing exception handling paths.

The results of control flow analysis feed into various optimizations, particularly loop optimizations and method inlining decisions.

Sources: [runtime/compiler/optimizer/J9TransformUtil.cpp](), [runtime/compiler/optimizer/TreeLowering.cpp]()

### Code Size Estimation

The IL is also used to estimate the size of the generated code through the `TR_J9EstimateCodeSize` class [runtime/compiler/optimizer/J9EstimateCodeSize.cpp](). This helps in making decisions about which optimizations to apply, particularly for inlining.

The estimation process takes into account:
- The types of IL nodes
- The complexity of expressions
- Special cases like string operations
- Platform-specific considerations

From [runtime/compiler/optimizer/InlinerTempForJ9.cpp:111-170](), we can see how bytecode size is adjusted for various methods:

```cpp
static int32_t getJ9InitialBytecodeSize(TR_ResolvedMethod * feMethod, 
                                        TR::ResolvedMethodSymbol * methodSymbol, 
                                        TR::Compilation *comp)
{
   int32_t size = feMethod->maxBytecodeIndex();

   if (methodSymbol && methodSymbol->getRecognizedMethod() == TR::java_util_ArrayList_remove)
      {
      size >>= 1;
      }

   if (feMethod->getRecognizedMethod() == TR::java_lang_String_indexOf_String_int ||
       feMethod->getRecognizedMethod() == TR::java_lang_String_init_String       ||
       feMethod->getRecognizedMethod() == TR::java_lang_String_indexOf_fast)
      {
      size >>= 1;
      }
   // ...more special cases...

   TR_J9EstimateCodeSize::adjustEstimateForStringCompression(feMethod, size, 
      TR_J9EstimateCodeSize::STRING_COMPRESSION_ADJUSTMENT_FACTOR);

   return size;
}
```

The code size estimation is used particularly in the inliner to decide whether inlining a method would lead to excessive code growth.

Sources: [runtime/compiler/optimizer/J9EstimateCodeSize.cpp](), [runtime/compiler/optimizer/InlinerTempForJ9.cpp]()

## Impact on Optimizations

The analyses described above provide the foundation for many optimizations in the OpenJ9 JIT compiler:

### Method Inlining

Method inlining, implemented in `TR_J9Inliner` [runtime/compiler/optimizer/J9Inliner.cpp](), heavily relies on IL analysis:
- Value propagation helps identify constant arguments, which can simplify inlined code
- Type analysis enables devirtualization of calls, allowing inlining of virtual methods
- Code size estimation helps balance performance gain against code growth

The decision to inline is often influenced by the IL properties of the method:

```cpp
bool
TR_J9InlinerPolicy::alwaysWorthInlining(TR_ResolvedMethod * calleeMethod, TR::Node *callNode)
{
   if (!calleeMethod)
      return false;

   if (isInlineableJNI(calleeMethod, callNode))
      return true;

   if (((TR_ResolvedJ9Method*)calleeMethod)->isDAAWrapperMethod())
      return true;

   // ...more decision criteria...
}
```

Sources: [runtime/compiler/optimizer/J9Inliner.cpp](), [runtime/compiler/optimizer/J9Inliner.hpp]()

### Vector API Expansion

Vector API operations are expanded and optimized in the `TR_VectorAPIExpansion` class [runtime/compiler/optimizer/VectorAPIExpansion.cpp](). This optimization:
- Uses type analysis to determine element types and vector lengths
- Expands high-level vector operations into lower-level IL operations
- Applies vector-specific optimizations like load/store elimination

From [runtime/compiler/optimizer/VectorAPIExpansion.cpp:149-162]():

```cpp
void
TR_VectorAPIExpansion::getElementTypeAndNumLanes(TR::Node *node, TR::DataType &elementType, int32_t &numLanes)
{
   TR_ASSERT_FATAL(node->getOpCode().isFunctionCall(), 
      "getElementTypeAndVectorLength can only be called on a call node");

   TR::MethodSymbol *methodSymbol = node->getSymbolReference()->getSymbol()->castToMethodSymbol();

   int32_t i = getElementTypeIndex(methodSymbol);
   TR::Node *elementTypeNode = node->getChild(i);
   elementType = getDataTypeFromClassNode(comp(), elementTypeNode);

   i = getNumLanesIndex(methodSymbol);
   TR::Node *numLanesNode = node->getChild(i);
   numLanes = numLanesNode->get32bitIntegralValue();
}
```

Sources: [runtime/compiler/optimizer/VectorAPIExpansion.cpp](), [runtime/compiler/optimizer/VectorAPIExpansion.hpp]()

### Dead Code Elimination and Other Optimizations

IL analysis enables effective dead code elimination by:
- Identifying code that cannot be reached (unreachable code)
- Finding computations whose results are never used (dead stores)
- Determining when conditional branches always go one way (simplifiable conditionals)

Other key optimizations that benefit from IL analysis include:
- Unsafe Path Optimization [runtime/compiler/optimizer/UnsafeFastPath.cpp]()
- Exception Path Optimization
- Devirtualization of method calls
- Common subexpression elimination

## Conclusion

The Intermediate Language (IL) and its analysis phases form the backbone of the OpenJ9 JIT compiler's optimization capabilities. By providing a rich, analyzable representation of the program, the IL enables sophisticated analyses that drive effective optimizations, significantly improving the performance of Java applications.

The design of the IL, with its explicit representation of operations, types, and control flow, makes it an ideal foundation for the complex analysis and transformation phases that follow in the compilation pipeline.

Sources: [runtime/compiler/optimizer/TreeLowering.cpp](), [runtime/compiler/optimizer/J9TransformUtil.cpp](), [runtime/compiler/optimizer/J9ValuePropagation.cpp](), [runtime/compiler/optimizer/VectorAPIExpansion.cpp](), [runtime/compiler/ilgen/Walker.cpp]()

---

# Page: Optimization Framework

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/codegen/CodeGenGPU.cpp](runtime/compiler/codegen/CodeGenGPU.cpp)
- [runtime/compiler/compile/J9Compilation.cpp](runtime/compiler/compile/J9Compilation.cpp)
- [runtime/compiler/compile/J9Compilation.hpp](runtime/compiler/compile/J9Compilation.hpp)
- [runtime/compiler/env/J9ClassEnv.cpp](runtime/compiler/env/J9ClassEnv.cpp)
- [runtime/compiler/env/J9ClassEnv.hpp](runtime/compiler/env/J9ClassEnv.hpp)
- [runtime/compiler/il/ILOps.hpp](runtime/compiler/il/ILOps.hpp)
- [runtime/compiler/il/J9DataTypes.cpp](runtime/compiler/il/J9DataTypes.cpp)
- [runtime/compiler/il/J9DataTypes.hpp](runtime/compiler/il/J9DataTypes.hpp)
- [runtime/compiler/il/J9IL.cpp](runtime/compiler/il/J9IL.cpp)
- [runtime/compiler/il/J9IL.hpp](runtime/compiler/il/J9IL.hpp)
- [runtime/compiler/il/J9Symbol.cpp](runtime/compiler/il/J9Symbol.cpp)
- [runtime/compiler/il/J9Symbol.hpp](runtime/compiler/il/J9Symbol.hpp)
- [runtime/compiler/il/J9SymbolReference.cpp](runtime/compiler/il/J9SymbolReference.cpp)
- [runtime/compiler/optimizer/EscapeAnalysis.cpp](runtime/compiler/optimizer/EscapeAnalysis.cpp)
- [runtime/compiler/optimizer/EscapeAnalysis.hpp](runtime/compiler/optimizer/EscapeAnalysis.hpp)
- [runtime/compiler/optimizer/EscapeAnalysisTools.cpp](runtime/compiler/optimizer/EscapeAnalysisTools.cpp)
- [runtime/compiler/optimizer/EscapeAnalysisTools.hpp](runtime/compiler/optimizer/EscapeAnalysisTools.hpp)
- [runtime/compiler/optimizer/J9Simplifier.cpp](runtime/compiler/optimizer/J9Simplifier.cpp)
- [runtime/compiler/optimizer/J9Simplifier.hpp](runtime/compiler/optimizer/J9Simplifier.hpp)
- [runtime/compiler/optimizer/J9ValuePropagation.cpp](runtime/compiler/optimizer/J9ValuePropagation.cpp)
- [runtime/compiler/optimizer/J9ValuePropagation.hpp](runtime/compiler/optimizer/J9ValuePropagation.hpp)
- [runtime/compiler/optimizer/JitProfiler.cpp](runtime/compiler/optimizer/JitProfiler.cpp)
- [runtime/compiler/optimizer/MonitorElimination.cpp](runtime/compiler/optimizer/MonitorElimination.cpp)
- [runtime/compiler/optimizer/PostEscapeAnalysis.cpp](runtime/compiler/optimizer/PostEscapeAnalysis.cpp)
- [runtime/compiler/optimizer/PostEscapeAnalysis.hpp](runtime/compiler/optimizer/PostEscapeAnalysis.hpp)
- [runtime/compiler/optimizer/PreEscapeAnalysis.cpp](runtime/compiler/optimizer/PreEscapeAnalysis.cpp)
- [runtime/compiler/optimizer/PreEscapeAnalysis.hpp](runtime/compiler/optimizer/PreEscapeAnalysis.hpp)
- [runtime/compiler/optimizer/SPMDParallelizer.cpp](runtime/compiler/optimizer/SPMDParallelizer.cpp)
- [runtime/compiler/optimizer/SPMDPreCheck.cpp](runtime/compiler/optimizer/SPMDPreCheck.cpp)
- [runtime/compiler/optimizer/TreeLowering.cpp](runtime/compiler/optimizer/TreeLowering.cpp)
- [runtime/compiler/optimizer/TreeLowering.hpp](runtime/compiler/optimizer/TreeLowering.hpp)
- [runtime/compiler/optimizer/VectorAPIExpansion.cpp](runtime/compiler/optimizer/VectorAPIExpansion.cpp)
- [runtime/compiler/optimizer/VectorAPIExpansion.hpp](runtime/compiler/optimizer/VectorAPIExpansion.hpp)
- [runtime/libffi/arm/gentramp.sh](runtime/libffi/arm/gentramp.sh)

</details>



The OpenJ9 JIT compiler's Optimization Framework is a collection of transformations that analyze and modify code to improve performance while maintaining program semantics. The framework provides the foundation for both basic and advanced optimizations, applying them systematically through a pipeline of optimization phases.

This page describes the general architecture of the optimization framework, its core components, and the mechanisms available for implementing optimization techniques. For information about specific optimization techniques, see [JIT Compiler System](#3) and its child pages.

## Architecture Overview

The optimization framework is organized around a tree transformation model where optimizations examine and transform the Intermediate Language (IL) tree. The framework manages the sequencing of optimization phases and provides the infrastructure for analyzing code and safely applying transformations.

```mermaid
graph TD
    classDef core fill:#eee,stroke:#333,stroke-width:2px
    
    Compilation["Compilation"] --> Optimizer["Optimizer"]
    Optimizer --> OptManager["OptimizationManager"]
    OptManager --> |"creates and runs"| Optimization["Optimization<br>(base class)"]
    
    Optimization --> |"inherits"| VP["ValuePropagation"]
    Optimization --> |"inherits"| EA["EscapeAnalysis"]
    Optimization --> |"inherits"| VE["VectorExpansion"]
    Optimization --> |"inherits"| TL["TreeLowering"]
    Optimization --> |"inherits"| OtherOpt["Other Optimizations..."]
    
    Optimization --> |"uses"| TransformUtil["TransformUtil"]
    
    VP --> VPConstraints["VP Constraints"]
    EA --> StackAllocation["Stack Allocation"]
    VE --> ScalarExpansion["Scalar Expansion"]
    
    class Optimization,OptManager,Optimizer core
```
**Diagram: Optimization Framework Class Hierarchy**

Sources: [runtime/compiler/optimizer/J9ValuePropagation.hpp:34-65](), [runtime/compiler/optimizer/EscapeAnalysis.hpp:110-165](), [runtime/compiler/optimizer/VectorAPIExpansion.hpp:66-74](), [runtime/compiler/optimizer/TreeLowering.hpp:50-52]()

## Key Components

### OptimizationManager

The `OptimizationManager` is responsible for creating and running optimizations at the appropriate times during compilation. It manages optimization configuration, tracks how many times an optimization has been run, and handles optimization requests.

Each optimization phase has its own `OptimizationManager` instance that controls when and how that optimization is applied. The manager determines if an optimization should run based on:

- Compilation options and optimization level
- The number of times the optimization has already been run 
- Whether the optimization has been explicitly requested

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:281-307](), [runtime/compiler/compile/J9Compilation.cpp:425-432]()

### Optimization Base Class

All optimizations inherit from the base `Optimization` class, which provides:

- Access to the compiler, symbol table, and IL trees
- Utility methods for transforming code
- Trace facilities for debugging and diagnostics
- A consistent interface for the optimization manager

The base class defines the `perform()` method that concrete optimizations must implement to apply their transformations.

Sources: [runtime/compiler/optimizer/J9ValuePropagation.cpp:57-64](), [runtime/compiler/optimizer/VectorAPIExpansion.cpp:47-65](), [runtime/compiler/optimizer/EscapeAnalysis.cpp:116-146](), [runtime/compiler/optimizer/TreeLowering.cpp:38-70]()

### Transformation Infrastructure

The framework provides infrastructure for safely transforming code:

- `TransformUtil`: Utility methods for common transformations
- Tree manipulation APIs for adding, modifying, and removing nodes
- Block and control flow manipulation utilities
- Symbol table management for creating and tracking symbols

Sources: [runtime/compiler/optimizer/J9ValuePropagation.cpp:109-143](), [runtime/compiler/optimizer/TreeLowering.cpp:72-194]()

## Core Optimization Techniques

The Optimization Framework includes several key optimization implementations:

### Value Propagation

Value Propagation (VP) is a powerful optimization that:

1. Tracks and propagates value constraints through the program
2. Identifies and eliminates unreachable code paths based on those constraints
3. Folds constant expressions and method calls with known results
4. Specializes polymorphic calls when the target can be determined

VP constraints represent information about variables, such as:
- Constant values
- Value ranges
- Object types
- Relationship between variables

```mermaid
graph TD
    VP["ValuePropagation"] --> Constraints["VP Constraints"]
    Constraints --> ConstValues["Constant Values"]
    Constraints --> Ranges["Value Ranges"]
    Constraints --> Types["Type Information"]
    Constraints --> Relations["Relationship Information"]
    
    VP --> |"applies"| Transformations["Transformations"]
    Transformations --> CallFolding["Call Folding"]
    Transformations --> DeadCode["Dead Code Elimination"]
    Transformations --> Devirtualization["Devirtualization"]
    
    VP --> Handlers["Constraint Handlers"]
    Handlers --> |"handle"| LoadHandlers["Load Operations"]
    Handlers --> |"handle"| StoreHandlers["Store Operations"]
    Handlers --> |"handle"| CallHandlers["Call Operations"]
    Handlers --> |"handle"| CompareHandlers["Compare Operations"]
```
**Diagram: Value Propagation Components**

Sources: [runtime/compiler/optimizer/J9ValuePropagation.cpp:57-97](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:109-221](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:273-321](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:410-507]()

### Escape Analysis

Escape Analysis identifies objects that don't "escape" a method scope, enabling optimizations like:

1. Stack allocation of objects instead of heap allocation (reducing GC pressure)
2. Removal of synchronization operations on non-escaping objects
3. Direct field access rather than indirect access
4. Special handling for immutable objects like value types

The analysis categorizes objects as:
- Method local: objects that never leave the method
- Thread local: objects that escape the method but not the thread
- Escaping: objects that might be accessed by other threads

```mermaid
graph TD
    EA["Escape Analysis"] --> |"identifies"| Candidates["Allocation Candidates"]
    Candidates --> Analysis["Analysis Phase"]
    Analysis --> |"classifies as"| Classifications["Classifications"]
    
    Classifications --> LocalObj["Method Local<br>Objects"]
    Classifications --> ThreadObj["Thread Local<br>Objects"]
    Classifications --> Escaping["Escaping<br>Objects"]
    
    LocalObj --> |"enables"| StackAlloc["Stack Allocation"]
    LocalObj --> |"enables"| SyncRemoval["Sync Removal"]
    LocalObj --> |"enables"| FieldAccess["Direct Field Access"]
    
    EA --> |"has special handling for"| ValueTypes["Value Types"]
    EA --> |"has special handling for"| ImmutableObjects["Immutable Objects"]
```
**Diagram: Escape Analysis Components**

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:116-146](), [runtime/compiler/optimizer/EscapeAnalysis.cpp:171-229](), [runtime/compiler/optimizer/EscapeAnalysis.cpp:233-446]()

### Vector API Expansion

The Vector API Expansion optimization transforms Java Vector API operations into efficient native vector operations or scalar operations:

1. Identifies Vector API method calls
2. Analyzes vector operations, element types, and lane counts
3. Transforms operations into either:
   - Vectorized operations that use hardware SIMD instructions
   - Scalarized operations that handle each lane individually

```mermaid
graph TD
    VE["Vector API Expansion"] --> Analysis["Analysis Phase"]
    Analysis --> |"identifies"| VectorOps["Vector API Operations"]
    VectorOps --> |"analyzes"| OpTypes["Operation Types"]
    VectorOps --> |"analyzes"| ElementTypes["Element Types"]
    VectorOps --> |"analyzes"| LaneCounts["Lane Counts"]
    
    Analysis --> |"produces"| AliasTable["Alias Table"]
    Analysis --> |"produces"| NodeTable["Node Table"]
    
    VE --> Transformation["Transformation Phase"]
    Transformation --> |"chooses"| Transformation_Options["Transformation Options"]
    
    Transformation_Options --> Vectorization["Vectorization"]
    Transformation_Options --> Scalarization["Scalarization"]
    
    Vectorization --> VectorInstructions["Vector Instructions"]
    Scalarization --> ScalarOperations["Scalar Operations"]
```
**Diagram: Vector API Expansion Components**

Sources: [runtime/compiler/optimizer/VectorAPIExpansion.cpp:47-65](), [runtime/compiler/optimizer/VectorAPIExpansion.cpp:146-200](), [runtime/compiler/optimizer/VectorAPIExpansion.cpp:215-244](), [runtime/compiler/optimizer/VectorAPIExpansion.hpp:95-197]()

### Tree Lowering

Tree Lowering transforms high-level IL operations into lower-level operations that are closer to the target machine instructions:

1. Replaces complex operations with simpler operations
2. Applies platform-specific transformations
3. Handles special cases for value types and other language features

```mermaid
graph TD
    TL["Tree Lowering"] --> Analysis["Tree Analysis"]
    Analysis --> |"identifies"| TransformPoints["Transformation Points"]
    
    TL --> Transformers["Transformers"]
    Transformers --> AcmpTransformer["AcmpTransformer"]
    Transformers --> OtherTransformers["Other Transformers..."]
    
    TransformPoints --> |"pass to"| Transformers
    Transformers --> |"create"| Transformations["Transformations"]
    
    Transformations --> |"applies"| NewTrees["Transformed Trees"]
```
**Diagram: Tree Lowering Components**

Sources: [runtime/compiler/optimizer/TreeLowering.cpp:38-70](), [runtime/compiler/optimizer/TreeLowering.cpp:72-194](), [runtime/compiler/optimizer/TreeLowering.cpp:227-296]()

## Optimization Pipeline

Optimizations are organized into groups that run at different stages of compilation. The key stages include:

1. **Global Analysis**: Initial analysis passes that gather program information
2. **Loop Optimizations**: Transforms focused on loops
3. **Local Optimizations**: Peephole and local transformations
4. **Control Flow Optimizations**: Control flow graph transformations
5. **Code Generation Preparation**: Transformations that prepare for code generation

The `OptimizationManager` determines the sequence of optimizations and when to repeat optimization phases based on new information.

Sources: [runtime/compiler/compile/J9Compilation.cpp:425-432](), [runtime/compiler/optimizer/EscapeAnalysis.cpp:233-446]()

## Intra-Optimization Communication

Optimizations can communicate with each other through several mechanisms:

1. **Optimization Structure**: Optimizations can be run in sequences where later optimizations build on the work of earlier ones.

2. **Shared Analysis Information**: Optimizations can share information through the compilation object:
   - Value Number Information
   - Use/Def Information
   - Type information
   - Alias sets

3. **Optimization Repetition**: An optimization can request that itself or other optimizations be re-run when new information is discovered.

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:327-446](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:109-143]()

## Implementation Details

### Constraint Framework

The Value Propagation optimization uses a constraint framework to represent and propagate value information:

| Constraint Type | Purpose | Example |
|-----------------|---------|---------|
| VP_IntConst | Integer constant | `x == 5` |
| VP_IntRange | Integer range | `0 <= x < 10` |
| VP_Class | Class/type information | `x is String` |
| VP_ObjectLocation | Object storage location | `x is at address 0x1234` |
| VP_BCDSign | BCD sign information | `x has clean sign` |
| VP_Relation | Relationship between values | `x == y + 1` |

These constraints are propagated through the program flow and used to enable transformations.

Sources: [runtime/compiler/optimizer/J9ValuePropagation.cpp:82-97](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:156-172](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:234-253]()

### Escape Analysis Candidate Classification

Escape analysis identifies allocation sites in the code and classifies them:

| Classification | Description | Enabled Optimizations |
|----------------|-------------|----------------------|
| Method Local | Object never escapes method scope | Stack allocation, sync removal, direct field access |
| Thread Local | Object escapes method but not thread | Sync removal |
| Escaping | Object might be accessed by other threads | None |

The analysis also identifies special cases:
- Immutable objects (like value types)
- Objects with finalizers (cannot be stack allocated)
- Objects used in special ways (reflection, JNI, etc.)

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:171-229](), [runtime/compiler/optimizer/EscapeAnalysis.cpp:486-650]()

### Transformation Application

The framework provides mechanisms for safely applying transformations:

1. **Immediate Transformations**: Applied directly during analysis
2. **Delayed Transformations**: Queued during analysis and applied afterward
3. **Protected Transformations**: Applied with special protection (e.g., HCR guards)

This allows optimizations to gather complete information before committing to transformations.

Sources: [runtime/compiler/optimizer/J9ValuePropagation.cpp:109-143](), [runtime/compiler/optimizer/J9ValuePropagation.cpp:190-221](), [runtime/compiler/optimizer/TreeLowering.cpp:129-143]()

## Extending the Optimization Framework

New optimizations can be added to the framework by:

1. Creating a new class that inherits from `TR::Optimization`
2. Implementing the `perform()` method to analyze and transform code
3. Adding the optimization to the appropriate optimization group

The framework provides utility functions through `TransformUtil` and other helper classes to simplify common transformations.

Optimizations can also be customized through compiler options, allowing for experimentation and tuning.

Sources: [runtime/compiler/optimizer/TreeLowering.cpp:38-70](), [runtime/compiler/optimizer/VectorAPIExpansion.cpp:47-65]()

## Summary

The OpenJ9 Optimization Framework provides a flexible and powerful system for implementing compiler optimizations. Through its structured approach to code analysis and transformation, it enables a wide range of performance improvements while maintaining program correctness.

Key optimizations like Value Propagation, Escape Analysis, and Vector API Expansion demonstrate how the framework can be used to implement sophisticated program analyses and transformations that significantly improve Java application performance.

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/aarch64/codegen/J9CodeGenerator.cpp](runtime/compiler/aarch64/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/aarch64/codegen/J9CodeGenerator.hpp](runtime/compiler/aarch64/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/arm/codegen/J9CodeGenerator.hpp](runtime/compiler/arm/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/codegen/J9CodeGenerator.cpp](runtime/compiler/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/codegen/J9CodeGenerator.hpp](runtime/compiler/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp](runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp)
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.hpp](runtime/compiler/optimizer/J9RecognizedCallTransformer.hpp)
- [runtime/compiler/p/codegen/J9CodeGenerator.cpp](runtime/compiler/p/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/p/codegen/J9CodeGenerator.hpp](runtime/compiler/p/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/p/codegen/J9TreeEvaluator.cpp](runtime/compiler/p/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/x/amd64/codegen/J9CodeGenerator.hpp](runtime/compiler/x/amd64/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/amd64/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/amd64/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/x/codegen/J9CodeGenerator.cpp](runtime/compiler/x/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/x/codegen/J9CodeGenerator.hpp](runtime/compiler/x/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/codegen/J9TreeEvaluator.cpp](runtime/compiler/x/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/x/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/x/i386/codegen/J9CodeGenerator.hpp](runtime/compiler/x/i386/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/i386/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/i386/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/z/codegen/J9BCDTreeEvaluator.cpp](runtime/compiler/z/codegen/J9BCDTreeEvaluator.cpp)
- [runtime/compiler/z/codegen/J9CodeGenerator.cpp](runtime/compiler/z/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/z/codegen/J9CodeGenerator.hpp](runtime/compiler/z/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/z/codegen/J9TreeEvaluator.cpp](runtime/compiler/z/codegen/J9TreeEvaluator.cpp)
- [runtime/compiler/z/codegen/J9TreeEvaluator.hpp](runtime/compiler/z/codegen/J9TreeEvaluator.hpp)

</details>



This document describes the code generation phase of the OpenJ9 JIT compiler. Code generation is the process of translating the compiler's Intermediate Language (IL) trees into native machine code for the target hardware platform. The code generator handles platform-specific instruction selection, register allocation, memory access patterns, and optimization of the final executable code.

For information about the IL representation before code generation, see [Intermediate Language and Analysis](#3.2). For information about optimizations applied before code generation, see [Optimization Framework](#3.3).

## 1. Code Generation Architecture

The code generation system in OpenJ9 is designed with a layered architecture to support multiple hardware platforms while reusing common functionality.

```mermaid
classDiagram
    class OMR::CodeGenerator {
        +initialize()
        +doCode()
        +doInstructionSelection()
        +doRegisterAllocation()
        #allocateBasicBlocks()
    }
    
    class J9::CodeGenerator {
        +initialize()
        +lowerTrees()
        +lowerCompressedRefs()
        +compressedReferenceRematerialization()
        +createLinkage()
    }
    
    class J9::Z::CodeGenerator {
        +initialize()
        +createLinkage()
        +doInlineAllocate()
    }
    
    class J9::Power::CodeGenerator {
        +initialize()
        +createLinkage()
        +canEmitDataForExternallyRelocatableInstructions()
    }
    
    class J9::X86::CodeGenerator {
        +initialize()
        +createLinkage()
        +doBinaryEncoding()
    }
    
    class J9::ARM64::CodeGenerator {
        +initialize()
        +createLinkage()
        +doRegisterAssignment()
    }
    
    OMR::CodeGenerator <|-- J9::CodeGenerator
    J9::CodeGenerator <|-- J9::Z::CodeGenerator
    J9::CodeGenerator <|-- J9::Power::CodeGenerator
    J9::CodeGenerator <|-- J9::X86::CodeGenerator
    J9::CodeGenerator <|-- J9::ARM64::CodeGenerator
```

The OpenJ9 code generator extends the base OMR code generator with Java-specific functionality, then further specialized by platform-specific code generators. Each platform implementation customizes instruction selection, register allocation, and other hardware-specific aspects.

Sources:
- [runtime/compiler/codegen/J9CodeGenerator.hpp](runtime/compiler/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/z/codegen/J9CodeGenerator.hpp](runtime/compiler/z/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/p/codegen/J9CodeGenerator.hpp](runtime/compiler/p/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/x/codegen/J9CodeGenerator.hpp](runtime/compiler/x/codegen/J9CodeGenerator.hpp)
- [runtime/compiler/aarch64/codegen/J9CodeGenerator.hpp](runtime/compiler/aarch64/codegen/J9CodeGenerator.hpp)

## 2. Code Generation Process

The code generation process converts IL trees into final machine code through a series of well-defined phases:

```mermaid
flowchart TD
    A["IL Trees"] --> B["Tree Lowering"]
    B --> C["Instruction Selection"]
    C --> D["Register Assignment"]
    D --> E["Binary Encoding"]
    E --> F["Relocation Processing"]
    F --> G["Final Machine Code"]
    
    subgraph "Tree Lowering"
        B1["Materialization of Special Values"] 
        B2["Compressed Reference Conversion"]
        B3["Dual Operator Handling"]
    end
    
    subgraph "Instruction Selection"
        C1["Tree Evaluation"] 
        C2["Platform-Specific Instructions"] 
        C3["Pattern Matching"]
    end
    
    subgraph "Register Assignment"
        D1["Live Range Analysis"] 
        D2["Register Interference Graph"] 
        D3["Global Register Allocation"]
    end
    
    B --> B1 --> B2 --> B3
    C --> C1 --> C2 --> C3
    D --> D1 --> D2 --> D3
```

### 2.1 Tree Lowering

Tree lowering is the first phase that prepares IL trees for platform-specific code generation. Key operations include:

1. **Lowering Special Operators**: Transforming high-level operations into simpler forms that match platform capabilities
2. **Compressed Reference Handling**: Converting reference operations to use compressed pointers when enabled
3. **Dual Operator Processing**: Converting dual operations from DAG representation to cyclic representation
4. **Java-Specific Transformations**: Processing of monent/monexit operations, array access checks, etc.

For example, compressed references are handled by converting pointer operations into appropriate shifts and masks:

```mermaid
flowchart TD
    A["Original Tree (aloadi)"] --> B["Lowered Tree"]
    
    subgraph "Compressed Reference Load"
        B --> C["iloadi - Load compressed ref"]
        C --> D["iu2l - Zero-extend to long"]
        D --> E["lshl - Shift left by offset"]
        E --> F["l2a - Convert to address"]
    end
```

Sources:
- [runtime/compiler/codegen/J9CodeGenerator.cpp:170-232](runtime/compiler/codegen/J9CodeGenerator.cpp:170-232)
- [runtime/compiler/codegen/J9CodeGenerator.cpp:282-488](runtime/compiler/codegen/J9CodeGenerator.cpp:282-488)

### 2.2 Instruction Selection

Instruction selection maps IL nodes to platform-specific instructions using a tree evaluation mechanism. Each platform provides evaluators for different IL operations:

```mermaid
flowchart LR
    IL["IL Node"] --> TE["Tree Evaluator"]
    TE --> Instructions["Platform Instructions"]
    
    subgraph "Tree Evaluator Types"
        TE1["Arithmetic Evaluators"]
        TE2["Memory Access Evaluators"]
        TE3["Control Flow Evaluators"]
        TE4["Java-Specific Evaluators"]
    end
    
    TE --- TE1
    TE --- TE2
    TE --- TE3
    TE --- TE4
```

Tree evaluators are registered during initialization:

```
TEMPORARY_initJ9X86TreeEvaluatorTable(cg)
TEMPORARY_initJ9S390TreeEvaluatorTable(cg)
TEMPORARY_initJ9ARM64TreeEvaluatorTable(cg)
TEMPORARY_initJ9PPCTreeEvaluatorTable(cg)
```

These functions populate a table mapping IL opcodes to platform-specific evaluation functions that generate the appropriate machine instructions.

Sources:
- [runtime/compiler/x/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/z/codegen/J9TreeEvaluator.hpp](runtime/compiler/z/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/p/codegen/J9TreeEvaluator.cpp:836-853](runtime/compiler/p/codegen/J9TreeEvaluator.cpp:836-853)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp)

## 3. Platform-Specific Code Generation

Each supported hardware platform has specialized code generation strategies to exploit platform-specific features.

### 3.1 Platform Capabilities Matrix

| Capability | x86 | ARM64 | IBM Z | POWER |
|------------|-----|-------|-------|-------|
| SIMD Vector Support | Yes | Yes | Yes (VSX) | Yes (VSX) |
| Conditional Instructions | Limited | Yes | Yes | Yes |
| Compressed References | Yes | Yes | Yes | Yes |
| Direct JNI Calls | Yes | Yes | Yes | Yes |
| Value Types Support | Yes | Yes | Yes | Yes |
| Hardware Transactions | AMD only | No | Yes | Yes |
| Inline String Operations | Yes | Yes | Yes | Yes |
| Inline Allocation | Yes | Yes | Yes | Yes |

Sources:
- [runtime/compiler/z/codegen/J9CodeGenerator.cpp:44-275](runtime/compiler/z/codegen/J9CodeGenerator.cpp:44-275)
- [runtime/compiler/p/codegen/J9CodeGenerator.cpp:46-170](runtime/compiler/p/codegen/J9CodeGenerator.cpp:46-170)
- [runtime/compiler/x/codegen/J9CodeGenerator.cpp:52-88](runtime/compiler/x/codegen/J9CodeGenerator.cpp:52-88)
- [runtime/compiler/aarch64/codegen/J9CodeGenerator.cpp:36-116](runtime/compiler/aarch64/codegen/J9CodeGenerator.cpp:36-116)

### 3.2 Code Generation Strategies by Platform

#### x86 (32-bit and 64-bit)
- Register-memory architecture requiring careful register allocation
- Different calling conventions between 32-bit and 64-bit modes
- Specialized treatment for floating-point operations (XMM registers)
- Extensive use of SIMD instructions (SSE/AVX) for vector operations

#### ARM64
- Register-rich architecture with 31 general-purpose registers
- Predicated execution with conditional instructions
- Extensive use of NEON SIMD instructions for vector operations
- Specialized handling for memory barriers

#### IBM Z (System Z)
- Register-memory architecture with 16 general-purpose registers
- Rich instruction set with RX-style addressing modes
- Vector support through VSX extensions
- Hardware transaction support (for locks and concurrent data structures)

#### POWER
- Register-register architecture with 32 general-purpose registers
- Complex addressing modes for memory operations
- Vector support through VSX extensions
- Support for hardware transactional memory

Sources:
- [runtime/compiler/x/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/z/codegen/J9TreeEvaluator.hpp](runtime/compiler/z/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/p/codegen/J9CodeGenerator.cpp](runtime/compiler/p/codegen/J9CodeGenerator.cpp)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp](runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp)

## 4. Tree Evaluation System

The core of code generation is the tree evaluation system that transforms IL nodes into platform-specific instructions.

```mermaid
flowchart TD
    IL["IL Node"] --> Evaluator["TreeEvaluator for NodeOp"]
    Evaluator --> Output["Output (Instructions + Register)"]
    
    subgraph "Evaluator Process"
        E1["Evaluate Child Nodes"]
        E2["Allocate Result Register"]
        E3["Generate Instructions"]
        E4["Set Dependencies"]
        E5["Return Result Register"]
    end
    
    Evaluator --> E1 --> E2 --> E3 --> E4 --> E5
```

### 4.1 Tree Evaluator Registration

Each platform initializes its evaluator table during code generator initialization:

```mermaid
flowchart LR
    CGInit["CodeGenerator::initialize()"] --> InitTable["Initialize Tree Evaluator Table"]
    InitTable --> BuildTable["Build opcode-to-evaluator mapping"]
    BuildTable --> RegisterEvaluators["Register Platform-Specific Evaluators"]
```

For example, the evaluators for Java-specific operations are registered as shown in this partial table:

| OpCode | x86 Evaluator | ARM64 Evaluator | Z Evaluator | POWER Evaluator |
|--------|--------------|----------------|------------|----------------|
| monent | monentEvaluator | monentEvaluator | monentEvaluator | monentEvaluator |
| monexit | monexitEvaluator | monexitEvaluator | monexitEvaluator | monexitEvaluator |
| New | newEvaluator | newObjectEvaluator | newObjectEvaluator | newObjectEvaluator |
| instanceof | checkcastinstanceofEvaluator | instanceofEvaluator | instanceofEvaluator | instanceofEvaluator |
| checkcast | checkcastinstanceofEvaluator | checkcastEvaluator | checkcastEvaluator | checkcastEvaluator |
| ArrayCHK | ArrayCHKEvaluator | ArrayCHKEvaluator | ArrayCHKEvaluator | ArrayCHKEvaluator |

Sources:
- [runtime/compiler/x/codegen/J9TreeEvaluator.hpp](runtime/compiler/x/codegen/J9TreeEvaluator.hpp)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp:54-93](runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp:54-93)
- [runtime/compiler/p/codegen/J9TreeEvaluator.cpp:304-353](runtime/compiler/p/codegen/J9TreeEvaluator.cpp:304-353)
- [runtime/compiler/z/codegen/J9TreeEvaluator.hpp](runtime/compiler/z/codegen/J9TreeEvaluator.hpp)

### 4.2 Java-Specific Evaluators

The Java-specific evaluators handle special JVM operations like:

1. **Monitor operations** (monent/monexit): Generate code for object locking/unlocking
2. **Array bounds checks**: Generate code to verify array indices are in bounds
3. **Type checks**: Instance-of and checkcast operations
4. **Memory barriers**: Read and write barriers for garbage collection
5. **Object allocation**: Fast-path memory allocation
6. **Method invocation**: Direct/virtual/interface method calls

For example, a simplified sequence for the array bounds check evaluator:

```mermaid
flowchart TD
    Start["BNDCHKEvaluator"] --> EvalIndex["Evaluate Index"]
    EvalIndex --> EvalArray["Evaluate Array"]
    EvalArray --> LoadLength["Load Array Length"]
    LoadLength --> Gen["Generate Comparison"]
    Gen --> Branch["Branch to Failure Handler"]
    Branch --> SetupFailure["Set Up Failure Snippet"]
    SetupFailure --> End["End"]
```

Sources:
- [runtime/compiler/x/codegen/J9TreeEvaluator.hpp:46-67](runtime/compiler/x/codegen/J9TreeEvaluator.hpp:46-67)
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp:51-67](runtime/compiler/aarch64/codegen/J9TreeEvaluator.hpp:51-67)
- [runtime/compiler/z/codegen/J9TreeEvaluator.cpp](runtime/compiler/z/codegen/J9TreeEvaluator.cpp)

## 5. Specialized Code Generation Features

OpenJ9's code generator includes specialized features for Java programs:

### 5.1 Compressed References

Compressed references reduce Java heap memory usage by representing 64-bit object references in 32 bits. The code generator handles:

1. Compression of references when storing to memory
2. Decompression when loading from memory
3. Handling of compressed and uncompressed object operations

```mermaid
flowchart LR
    Load["aloadi"] --> Decompress["Decompression Sequence"]
    Store["astorei"] --> Compress["Compression Sequence"]
    
    subgraph "Decompression"
        D1["iloadi - Load compressed ref"]
        D2["iu2l - Zero extend"]
        D3["lshl - Shift left"]
        D4["l2a - Convert to address"]
    end
    
    subgraph "Compression"
        C1["a2l - Convert to long"]
        C2["lushr - Shift right"]
        C3["l2i - Truncate to int"]
        C4["istorei - Store compressed"]
    end
    
    Decompress --> D1 --> D2 --> D3 --> D4
    Compress --> C1 --> C2 --> C3 --> C4
```

This transformation is performed during tree lowering to replace pointer operations with appropriate integer operations and shifts.

Sources:
- [runtime/compiler/codegen/J9CodeGenerator.cpp:221-489](runtime/compiler/codegen/J9CodeGenerator.cpp:221-489)

### 5.2 Recognized Method Calls

The code generator works with the RecognizedCallTransformer to replace calls to well-known methods with more efficient implementations:

```mermaid
flowchart LR
    Call["Call Node"] --> RCT["RecognizedCallTransformer"]
    RCT --> Decision{"Recognized?"}
    Decision -->|Yes| Intrinsic["Generate Intrinsic"]
    Decision -->|No| Normal["Generate Normal Call"]
    
    Intrinsic --> IL["IL Replacement"]
    IL --> Evaluator["Tree Evaluator"]
    Normal --> Evaluator
```

Examples of recognized methods include:
- Math functions (sin, cos, max, min)
- String operations (indexOf, hashCode)
- Array operations (arraycopy)
- Type operations (Class.cast, Class.isAssignableFrom)

Sources:
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp:51-171](runtime/compiler/optimizer/J9RecognizedCallTransformer.cpp:51-171)
- [runtime/compiler/optimizer/J9RecognizedCallTransformer.hpp](runtime/compiler/optimizer/J9RecognizedCallTransformer.hpp)

### 5.3 Vector Operations

Code generation for SIMD vector operations varies by platform but follows common patterns:

```mermaid
flowchart TD
    VectorOp["Vector Operation"] --> Eval["Evaluate Child Vectors"]
    Eval --> VReg["Allocate Vector Register"]
    VReg --> Platform{"Platform?"}
    Platform -->|x86| SSE["Generate SSE/AVX"]
    Platform -->|ARM64| NEON["Generate NEON"]
    Platform -->|Z| VSX_Z["Generate VSX"]
    Platform -->|POWER| VSX_P["Generate VSX"]
```

Vector operations are used for efficient implementation of:
- String operations (indexOf, compare, hash)
- Array operations (arraycopy, arraycmp)
- Numeric array processing
- Value type operations

Examples include vectorized string operations in Z systems:

Sources:
- [runtime/compiler/z/codegen/J9TreeEvaluator.cpp:96-272](runtime/compiler/z/codegen/J9TreeEvaluator.cpp:96-272)

## 6. Platform-Specific Code Generation Examples

### 6.1 x86 Example: Floating-Point Conversions

The x86 platform has specific code generation for floating-point to integer conversions:

```mermaid
flowchart TD
    Start["f2iEvaluator"] --> CheckOp{"Check OpCode"}
    CheckOp -->|f2i| F2I["Setup f2i conversion"]
    CheckOp -->|f2l| F2L["Setup f2l conversion"]
    CheckOp -->|d2i| D2I["Setup d2i conversion"]
    CheckOp -->|d2l| D2L["Setup d2l conversion"]
    
    F2I --> CVTTSS2SI["Generate CVTTSS2SI"]
    F2L --> CVTTSS2SI
    D2I --> CVTTSD2SI["Generate CVTTSD2SI"]
    D2L --> CVTTSD2SI
    
    CVTTSS2SI --> CheckOverflow["Check for overflow"]
    CVTTSD2SI --> CheckOverflow
    
    CheckOverflow -->|No overflow| Done["Return result register"]
    CheckOverflow -->|Overflow| HandleOverflow["Generate overflow handling"]
    HandleOverflow --> Done
```

Sources:
- [runtime/compiler/x/codegen/J9TreeEvaluator.cpp:714-818](runtime/compiler/x/codegen/J9TreeEvaluator.cpp:714-818)

### 6.2 Z Systems Example: String Latin1 Inflate

The Z platform provides vectorized implementation of string inflation:

```mermaid
flowchart TD
    Start["inlineStringLatin1Inflate"] --> Setup["Setup source and destination arrays"]
    Setup --> CheckLength["Check string length"]
    CheckLength -->|Length >= 16| VectorLoop["Process in 16-byte chunks"]
    CheckLength -->|Length < 16| GPR["Process with GPR instructions"]
    
    VectorLoop --> LoadBytes["Load 16 bytes with VL"]
    LoadBytes --> Unpack["Unpack with VUPLH/VUPLL"]
    Unpack --> Store["Store with VST"]
    Store --> UpdateCounters["Update counters"]
    UpdateCounters --> CheckMore{"More bytes?"}
    CheckMore -->|Yes| VectorLoop
    CheckMore -->|No| Residue{"Residue bytes?"}
    
    Residue -->|Yes| ProcessResidue["Process residue bytes"]
    Residue -->|No| Done["Return"]
    ProcessResidue --> Done
    GPR --> Done
```

Sources:
- [runtime/compiler/z/codegen/J9TreeEvaluator.cpp:274-490](runtime/compiler/z/codegen/J9TreeEvaluator.cpp:274-490)

### 6.3 ARM64 Example: Object Field Watch

ARM64 implements specialized code for field watch notifications:

```mermaid
flowchart TD
    Start["generateTestAndReportFieldWatchInstructions"] --> LoadClass["Load field class"]
    LoadClass --> CheckFlags["Check J9Class flags"]
    CheckFlags -->|Not Watched| Done["End"]
    CheckFlags -->|Watched| GenerateCall["Generate VM helper call"]
    
    GenerateCall --> SetupArgs["Setup helper arguments"]
    SetupArgs --> Call["Generate helper call"]
    Call --> Done
```

Sources:
- [runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp:272-352](runtime/compiler/aarch64/codegen/J9TreeEvaluator.cpp:272-352)

### 6.4 POWER Example: Write Barriers

POWER implements write barriers for garbage collection:

```mermaid
flowchart TD
    Start["VMoutlinedHelperWrtbarEvaluator"] --> CheckGCMode{"Check GC Mode"}
    CheckGCMode -->|No Barriers| Done["Return"]
    CheckGCMode -->|Need Barriers| CheckNullSource{"Is source null?"}
    
    CheckNullSource -->|Yes| GenerateNullCheck["Generate null check"]
    CheckNullSource -->|No| SkipNullCheck["Skip null check"]
    
    GenerateNullCheck --> CheckBarrierType{"Barrier Type?"}
    SkipNullCheck --> CheckBarrierType
    
    CheckBarrierType -->|Write| SetupWriteBarrier["Setup write barrier"]
    CheckBarrierType -->|Card Mark| SetupCardMark["Setup card mark"]
    CheckBarrierType -->|Both| SetupBoth["Setup both barriers"]
    
    SetupWriteBarrier --> GenerateCall["Generate helper call"]
    SetupCardMark --> GenerateCall
    SetupBoth --> GenerateCall
    
    GenerateCall --> Done
```

Sources:
- [runtime/compiler/p/codegen/J9TreeEvaluator.cpp:366-430](runtime/compiler/p/codegen/J9TreeEvaluator.cpp:366-430)

## 7. Conclusion

The code generation system in OpenJ9 provides a flexible framework for translating intermediate language (IL) trees into optimized machine code across multiple target platforms. It combines common code generation patterns with platform-specific optimizations to produce efficient native code.

The system is designed with extensibility in mind, allowing each platform to implement specialized strategies while sharing common infrastructure. The tree evaluation mechanism provides a clean mapping between IL operations and platform instructions, while specialized features like compressed references and recognized method transformations enhance Java performance.

---

# Page: AOT Compilation

# AOT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.cpp](runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.cpp)
- [runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.hpp](runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.hpp)
- [runtime/compiler/arm/codegen/J9AheadOfTimeCompile.cpp](runtime/compiler/arm/codegen/J9AheadOfTimeCompile.cpp)
- [runtime/compiler/arm/codegen/J9AheadOfTimeCompile.hpp](runtime/compiler/arm/codegen/J9AheadOfTimeCompile.hpp)
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp](runtime/compiler/codegen/J9AheadOfTimeCompile.cpp)
- [runtime/compiler/codegen/J9AheadOfTimeCompile.hpp](runtime/compiler/codegen/J9AheadOfTimeCompile.hpp)
- [runtime/compiler/p/codegen/J9AheadOfTimeCompile.cpp](runtime/compiler/p/codegen/J9AheadOfTimeCompile.cpp)
- [runtime/compiler/p/codegen/J9AheadOfTimeCompile.hpp](runtime/compiler/p/codegen/J9AheadOfTimeCompile.hpp)
- [runtime/compiler/runtime/RelocationRecord.cpp](runtime/compiler/runtime/RelocationRecord.cpp)
- [runtime/compiler/runtime/RelocationRecord.hpp](runtime/compiler/runtime/RelocationRecord.hpp)
- [runtime/compiler/runtime/SymbolValidationManager.cpp](runtime/compiler/runtime/SymbolValidationManager.cpp)
- [runtime/compiler/runtime/SymbolValidationManager.hpp](runtime/compiler/runtime/SymbolValidationManager.hpp)
- [runtime/compiler/x/codegen/J9AheadOfTimeCompile.cpp](runtime/compiler/x/codegen/J9AheadOfTimeCompile.cpp)
- [runtime/compiler/x/codegen/J9AheadOfTimeCompile.hpp](runtime/compiler/x/codegen/J9AheadOfTimeCompile.hpp)
- [runtime/compiler/z/codegen/J9AheadOfTimeCompile.cpp](runtime/compiler/z/codegen/J9AheadOfTimeCompile.cpp)
- [runtime/compiler/z/codegen/J9AheadOfTimeCompile.hpp](runtime/compiler/z/codegen/J9AheadOfTimeCompile.hpp)

</details>



## Purpose and Overview

Ahead-of-Time (AOT) compilation is a key optimization feature in Eclipse OpenJ9 that allows Java methods to be compiled before they are executed and stored in a persistent cache. This is in contrast to Just-In-Time (JIT) compilation, which compiles methods during application execution. AOT compilation improves startup performance by eliminating the need to interpret or JIT-compile frequently used methods during application initialization.

This document describes the AOT compilation system in OpenJ9, including its architecture, relocation mechanism, validation process, and platform-specific implementations. For information about the JIT compilation pipeline, see [JIT Compiler System](#3) and [Compilation Pipeline](#3.1).

## Architecture

The AOT compilation system in OpenJ9 consists of several key components that work together to compile, store, relocate, and validate code across JVM instances.

```mermaid
graph TD
    subgraph "AOT Compilation System"
        AOTCompile["AheadOfTimeCompile"]
        RelocationRecord["RelocationRecord"]
        SymbolValidation["SymbolValidationManager"]
        SharedCache["SharedCache"]
    end

    subgraph "Platform-Specific Implementations"
        X86AOT["X86::AheadOfTimeCompile"]
        ARMAOT["ARM::AheadOfTimeCompile"]
        PowerAOT["Power::AheadOfTimeCompile"]
        ZAOT["Z::AheadOfTimeCompile"]
        ARM64AOT["ARM64::AheadOfTimeCompile"]
    end

    subgraph "JIT System"
        JIT["JIT Compiler"]
        CodeGen["CodeGenerator"]
    end

    AOTCompile --> SharedCache
    AOTCompile --> SymbolValidation
    AOTCompile --> RelocationRecord
    
    JIT --> AOTCompile
    CodeGen --> AOTCompile
    
    X86AOT --> AOTCompile
    ARMAOT --> AOTCompile
    PowerAOT --> AOTCompile
    ZAOT --> AOTCompile
    ARM64AOT --> AOTCompile
```

Sources:
- [runtime/compiler/codegen/J9AheadOfTimeCompile.hpp:47-133]()
- [runtime/compiler/x/codegen/J9AheadOfTimeCompile.hpp:44-63]()
- [runtime/compiler/z/codegen/J9AheadOfTimeCompile.hpp:45-62]()
- [runtime/compiler/p/codegen/J9AheadOfTimeCompile.hpp:50-66]()
- [runtime/compiler/arm/codegen/J9AheadOfTimeCompile.hpp:52-74]()
- [runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.hpp:45-69]()

### Key Components

1. **AheadOfTimeCompile**: The core class that manages the AOT compilation process, relocation generation, and interaction with the shared class cache.

2. **RelocationRecord**: Represents metadata needed to adjust compiled code references when loading from the shared cache into a new JVM instance.

3. **SymbolValidationManager**: Ensures that classes, methods, and other symbols used during compilation match those in the runtime environment.

4. **SharedCache**: Stores compiled code, class chains, and other metadata for reuse across JVM instances.

5. **Platform-Specific Implementations**: Specialized versions of AheadOfTimeCompile that handle architecture-specific relocation and code generation.

## Compilation and Storage Process

When a method is selected for AOT compilation, the JIT compiler compiles it and creates the necessary relocation information for later use.

```mermaid
sequenceDiagram
    participant JIT as "JIT Compiler"
    participant AOT as "AheadOfTimeCompile"
    participant SVM as "SymbolValidationManager"
    participant SCC as "Shared Class Cache"
    
    JIT->>AOT: Request compilation
    AOT->>SVM: Initialize validation records
    SVM->>AOT: Validation data
    AOT->>JIT: Compile method
    JIT->>AOT: Return compiled code
    AOT->>AOT: Process relocations
    AOT->>AOT: Initialize relocation headers
    AOT->>SCC: Store method with relocations
    SCC->>AOT: Return storage result
```

Sources:
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp:47-57]()
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp:143-153]()
- [runtime/compiler/runtime/SymbolValidationManager.cpp:62-136]()

The compilation process involves several key steps:

1. Method selection based on invocation count or other heuristics
2. JIT compilation of the selected method
3. Generation of relocation records for addresses and references
4. Storage of the compiled code and relocation information in the shared class cache

## Relocation Mechanism

The relocation mechanism is a critical part of AOT compilation, as it allows compiled code to be adjusted for different memory layouts across JVM instances.

### Relocation Record Structure

```mermaid
classDiagram
    class TR_RelocationRecord {
        +_record: TR_RelocationRecordBinaryTemplate*
        +_privateData: TR_RelocationRecordPrivateData
        +preparePrivateData()
        +applyRelocation()
        +applyRelocationAtAllOffsets()
    }
    
    class TR_RelocationRecordBinaryTemplate {
        +_type: uint8_t
        +_size: uint16_t
        +_flags: uint16_t
    }
    
    class TR_RelocationRecordGroup {
        +_group: TR_RelocationRecordBinaryTemplate*
        +applyRelocations()
        +firstRecord()
        +pastLastRecord()
    }
    
    TR_RelocationRecord --> TR_RelocationRecordBinaryTemplate
    TR_RelocationRecordGroup --> TR_RelocationRecordBinaryTemplate
    
    class TR_RelocationRecordHelperAddress
    class TR_RelocationRecordConstantPool
    class TR_RelocationRecordInlinedMethod
    class TR_RelocationRecordMethodAddress
    
    TR_RelocationRecord <|-- TR_RelocationRecordHelperAddress
    TR_RelocationRecord <|-- TR_RelocationRecordConstantPool
    TR_RelocationRecord <|-- TR_RelocationRecordInlinedMethod
    TR_RelocationRecord <|-- TR_RelocationRecordMethodAddress
```

Sources:
- [runtime/compiler/runtime/RelocationRecord.hpp:212-308]()
- [runtime/compiler/runtime/RelocationRecord.cpp:79-95]()
- [runtime/compiler/runtime/RelocationRecord.cpp:447-478]()

### Types of Relocations

The AOT system handles different types of relocations for various code elements:

1. **Helper Functions**: References to runtime helper functions
2. **Method Addresses**: References to method entry points
3. **Class References**: References to class objects
4. **Constant Pool**: References to constant pool entries
5. **Inlined Methods**: References to methods that have been inlined
6. **Field References**: References to static and instance fields

Each type of relocation requires specific handling during both storage and loading.

```mermaid
graph TD
    subgraph "Relocation Types"
        Helper["Helper Address"]
        Method["Method Address"]
        Class["Class Address"]
        CP["Constant Pool"]
        Inlined["Inlined Method"]
        Field["Field Reference"]
    end
    
    subgraph "Relocation Process"
        Initialize["Initialize Relocation Header"]
        Process["Process Relocations"]
        Apply["Apply Relocations"]
    end
    
    Initialize --> Helper
    Initialize --> Method
    Initialize --> Class
    Initialize --> CP
    Initialize --> Inlined
    Initialize --> Field
    
    Helper --> Process
    Method --> Process
    Class --> Process
    CP --> Process
    Inlined --> Process
    Field --> Process
    
    Process --> Apply
```

Sources:
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp:279-306]()
- [runtime/compiler/runtime/RelocationRecord.cpp:578-817]()

## Initialization of Relocation Records

When creating AOT compiled code, the system initializes relocation records with the necessary information for later adjustment:

```mermaid
flowchart TD
    Start["Start Initialization"] --> GetRuntime["Get Relocation Runtime"]
    GetRuntime --> GetTarget["Get Relocation Target"]
    GetTarget --> GetCursor["Get Relocation Data Cursor"]
    GetCursor --> GetKind["Get Target Kind"]
    GetKind --> GetSize["Get Relocation Data Size"]
    GetSize --> ZeroHeader["Zero-Initialize Header"]
    ZeroHeader --> CreateRecord["Create Relocation Record"]
    CreateRecord --> SetType["Set Record Type"]
    SetType --> SetSize["Set Record Size"]
    SetSize --> CheckWide["Check for Wide Offsets"]
    CheckWide --> Platform["Try Platform-Specific Initialization"]
    Platform -- Success --> Return["Return Cursor + Header Size"]
    Platform -- Failure --> Common["Initialize Common Header"]
    Common --> Return
```

Sources:
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp:279-306]()
- [runtime/compiler/p/codegen/J9AheadOfTimeCompile.cpp:62-318]()
- [runtime/compiler/x/codegen/J9AheadOfTimeCompile.cpp:68-93]()
- [runtime/compiler/z/codegen/J9AheadOfTimeCompile.cpp:72-100]()
- [runtime/compiler/arm/codegen/J9AheadOfTimeCompile.cpp:104-249]()
- [runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.cpp:41-82]()

The initialization process is critical for ensuring that all necessary information is captured for later relocation. Each platform (x86, ARM, PowerPC, z) has specific initialization logic for certain relocation types.

## Symbol Validation

Symbol validation is essential for ensuring that AOT-compiled code is valid for the current execution environment. The SymbolValidationManager handles this process.

```mermaid
classDiagram
    class SymbolValidationManager {
        -_symbolID: uint16_t
        -_valueToSymbolMap: Map
        -_symbolToValueTable: Vector
        -_alreadyGeneratedRecords: Set
        -_wellKnownClasses: Vector
        +defineGuaranteedID()
        +getSymbolIDFromValue()
        +validateWellKnownClasses()
        +isClassWorthRemembering()
        +addClassRecord()
    }
    
    class SymbolValidationRecord {
        +_kind: TR_ExternalRelocationTargetKind
        +isEqual()
        +isLessThan()
        +printFields()
    }
    
    class ClassValidationRecord {
        +isClassValidationRecord()
    }
    
    class ClassValidationRecordWithChain {
        +_class: TR_OpaqueClassBlock*
        +_classChainOffset: uintptr_t
    }
    
    SymbolValidationManager --> SymbolValidationRecord
    SymbolValidationRecord <|-- ClassValidationRecord
    ClassValidationRecord <|-- ClassValidationRecordWithChain
```

Sources:
- [runtime/compiler/runtime/SymbolValidationManager.hpp:94-391]()
- [runtime/compiler/runtime/SymbolValidationManager.cpp:62-136]()
- [runtime/compiler/runtime/SymbolValidationManager.cpp:204-291]()

### Well-Known Classes

The SymbolValidationManager maintains a list of "well-known" classes that are essential for validation:

```mermaid
flowchart TD
    subgraph "Well-Known Classes"
        Class["java/lang/Class"]
        Object["java/lang/Object"]
        Integer["java/lang/Integer"]
        Runnable["java/lang/Runnable"]
        String["java/lang/String"]
        StringBuilder["java/lang/StringBuilder"]
        System["java/lang/System"]
        Reference["java/lang/ref/Reference"]
        JITHelpers["com/ibm/jit/JITHelpers"]
    end
    
    Start["populateWellKnownClasses()"] --> FindClasses["Find System Classes"]
    FindClasses --> StoreSCC["Store in Shared Cache"]
    StoreSCC --> CreateChains["Create Class Chains"]
    CreateChains --> ValidateClasses["validateWellKnownClasses()"]
    ValidateClasses --> CheckLoaders["Check Loaders Compatibility"]
```

Sources:
- [runtime/compiler/runtime/SymbolValidationManager.cpp:204-291]()
- [runtime/compiler/runtime/SymbolValidationManager.cpp:338-387]()

## Platform-Specific Implementation

Each supported hardware architecture has a specialized implementation of the AOT compilation system to handle platform-specific code generation and relocation.

### Hierarchy and Specialization

```mermaid
classDiagram
    class J9_AheadOfTimeCompile {
        +getClassChainOffset()
        +offsetInSharedCacheFromPointer()
        +initializeAOTRelocationHeader()
        +initializeCommonAOTRelocationHeader()
        +initializePlatformSpecificAOTRelocationHeader()
    }
    
    class X86_AheadOfTimeCompile {
        +processRelocations()
        +initializePlatformSpecificAOTRelocationHeader()
    }
    
    class ARM_AheadOfTimeCompile {
        +processRelocations()
        +initializePlatformSpecificAOTRelocationHeader()
        +getRelocationList()
    }
    
    class Power_AheadOfTimeCompile {
        +processRelocations()
        +initializePlatformSpecificAOTRelocationHeader()
    }
    
    class Z_AheadOfTimeCompile {
        +processRelocations()
        +initializePlatformSpecificAOTRelocationHeader()
        +getRelocationList()
    }
    
    class ARM64_AheadOfTimeCompile {
        +processRelocations()
        +initializePlatformSpecificAOTRelocationHeader()
    }
    
    J9_AheadOfTimeCompile <|-- X86_AheadOfTimeCompile
    J9_AheadOfTimeCompile <|-- ARM_AheadOfTimeCompile
    J9_AheadOfTimeCompile <|-- Power_AheadOfTimeCompile
    J9_AheadOfTimeCompile <|-- Z_AheadOfTimeCompile
    J9_AheadOfTimeCompile <|-- ARM64_AheadOfTimeCompile
```

Sources:
- [runtime/compiler/x/codegen/J9AheadOfTimeCompile.cpp:46-93]()
- [runtime/compiler/z/codegen/J9AheadOfTimeCompile.cpp:52-100]()
- [runtime/compiler/p/codegen/J9AheadOfTimeCompile.cpp:46-318]()
- [runtime/compiler/arm/codegen/J9AheadOfTimeCompile.cpp:48-249]()
- [runtime/compiler/aarch64/codegen/J9AheadOfTimeCompile.cpp:30-82]()

Each platform-specific implementation typically handles:

1. Initialization of platform-specific relocation records
2. Processing of relocations during AOT compilation
3. Application of relocations when loading AOT-compiled code
4. Specialized handling for platform-unique features (e.g., trampolines on x86_64)

## Loading and Applying AOT-Compiled Code

When a JVM loads AOT-compiled code from the shared class cache, it applies relocations to adjust the code for the current execution environment.

```mermaid
sequenceDiagram
    participant JVM as "JVM"
    participant SCC as "Shared Class Cache"
    participant RG as "RelocationRecordGroup"
    participant RR as "RelocationRecord"
    participant SVM as "SymbolValidationManager"
    
    JVM->>SCC: Request compiled method
    SCC->>JVM: Return compiled code and relocations
    JVM->>RG: Apply relocations
    RG->>SVM: Validate well-known classes
    SVM->>RG: Validation result
    
    loop For Each Relocation Record
        RG->>RR: Create record from binary data
        RR->>RR: Prepare private data
        RR->>JVM: Apply relocation
    end
    
    JVM->>JVM: Execute relocated code
```

Sources:
- [runtime/compiler/runtime/RelocationRecord.cpp:497-540]()
- [runtime/compiler/runtime/RelocationRecord.cpp:252-257]()

The loading process involves:

1. Retrieving compiled code and relocation records from the shared class cache
2. Validating classes and symbols to ensure they match the current environment
3. Applying each relocation to adjust addresses and references
4. Making the relocated code available for execution

## AOT Compilation Benefits and Limitations

### Benefits

1. **Reduced Startup Time**: Eliminates the need to interpret or JIT-compile frequently used methods during application startup.
2. **Shared Across JVMs**: Compiled code can be shared across multiple JVM instances, saving memory and compilation time.
3. **Optimized Code**: AOT compilation can apply many of the same optimizations as JIT compilation.

### Limitations

1. **Class Validation Overhead**: Needs to validate that classes match between compilation and runtime.
2. **Limited Profile-Guided Optimizations**: Cannot apply some profile-based optimizations that JIT can.
3. **Storage Requirements**: Requires disk space for the shared class cache.

## Table of Relocation Types

The following table summarizes the main relocation types handled by the AOT compilation system:

| Relocation Type | Description | Header Size | Platform-Specific |
|-----------------|-------------|-------------|-------------------|
| TR_HelperAddress | Reference to a runtime helper function | Yes | Yes |
| TR_ConstantPool | Reference to a constant pool | Yes | No |
| TR_ClassAddress | Reference to a class object | Yes | Yes on some platforms |
| TR_MethodAddress | Reference to a method | Yes | Yes |
| TR_InlinedMethod | Reference to an inlined method | Yes | No |
| TR_DataAddress | Reference to a data item | Yes | Yes |
| TR_ClassChain | Reference to a class chain for validation | Yes | No |
| TR_PicTrampolines | Trampolines for polymorphic inline caches | Yes | x86_64 only |

Sources:
- [runtime/compiler/runtime/RelocationRecord.cpp:578-817]()
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp:320-766]()

## Integration with JITServer

For JITServer environments, additional serialization support is provided to handle AOT compilation across processes:

```mermaid
flowchart TD
    subgraph "AOT in JITServer"
        Client["JITClient"] --> Server["JITServer"]
        Server --> AOTCache["AOT Cache"]
        Server --> CompileMethod["Compile Method"]
        CompileMethod --> AddRecords["Add Serialization Records"]
        AddRecords --> CreateAOT["Create AOT Code"]
        CreateAOT --> SendToClient["Send to Client"]
        SendToClient --> StoreInSCC["Store in SCC"]
    end
```

Sources:
- [runtime/compiler/codegen/J9AheadOfTimeCompile.cpp:59-139]()
- [runtime/compiler/runtime/SymbolValidationManager.cpp:128-140]()
- [runtime/compiler/runtime/SymbolValidationManager.cpp:241-328]()

The JITServer environment requires additional handling for class chains, method records, and well-known classes to ensure proper serialization and deserialization between client and server.

---

# Page: JIT Runtime Support

# JIT Runtime Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/codert_vm/arm64nathelp.m4](runtime/codert_vm/arm64nathelp.m4)
- [runtime/codert_vm/armnathelp.m4](runtime/codert_vm/armnathelp.m4)
- [runtime/codert_vm/cnathelp.cpp](runtime/codert_vm/cnathelp.cpp)
- [runtime/codert_vm/pnathelp.m4](runtime/codert_vm/pnathelp.m4)
- [runtime/codert_vm/riscvnathelp.m4](runtime/codert_vm/riscvnathelp.m4)
- [runtime/codert_vm/xnathelp.m4](runtime/codert_vm/xnathelp.m4)
- [runtime/codert_vm/znathelp.m4](runtime/codert_vm/znathelp.m4)
- [runtime/compiler/runtime/Runtime.cpp](runtime/compiler/runtime/Runtime.cpp)
- [runtime/compiler/runtime/asmprotos.h](runtime/compiler/runtime/asmprotos.h)
- [runtime/jilgen/jilconsts.c](runtime/jilgen/jilconsts.c)

</details>



## Purpose and Scope

The JIT Runtime Support system provides the critical interface between JIT-compiled code and the OpenJ9 VM runtime. It enables compiled code to perform operations that require VM services, such as object allocation, exception handling, type checking, and method resolution. This support layer bridges the gap between optimized native code generated by the JIT and the underlying VM functionality.

This page focuses specifically on the runtime helper functions and supporting infrastructure that enable JIT-compiled code to interact with the VM. For information about the compilation pipeline itself, see [Compilation Pipeline](#3.1). For details about optimization techniques, see [Optimization Framework](#3.3).

## Architecture Overview

The JIT Runtime Support system serves as the integration layer between compiled code and VM services, providing well-defined entry points for common operations.

```mermaid
graph TD
    subgraph "JIT Runtime Support"
        RT["RuntimeHelperTable"] --> Helpers["Runtime Helper Functions"]
        Helpers --> FP["Fast Path Implementations"]
        Helpers --> SP["Slow Path Implementations"]
        Helpers --> DM["Dual-Mode Helpers"]
    end
    
    JIT["JIT Compiler"] --> RT
    CompiledCode["Compiled Methods"] --> Helpers
    Helpers --> VM["VM Services"]
    
    subgraph "Platform-Specific Implementations"
        X86["X86 Helpers"]
        ARM["ARM Helpers"]
        PPC["POWER Helpers"]
        Z["S390 Helpers"]
        ARM64["ARM64 Helpers"]
    end
    
    Helpers --> X86
    Helpers --> ARM
    Helpers --> PPC
    Helpers --> Z
    Helpers --> ARM64
```

Sources: [runtime/compiler/runtime/Runtime.cpp:149-206](), [runtime/compiler/runtime/asmprotos.h:23-190]()

## Runtime Helper Table

The core of the JIT Runtime Support system is the `TR_RuntimeHelperTable` which manages access to helper functions. This table maintains references to all available runtime helpers and provides methods to access them.

```mermaid
classDiagram
    class TR_RuntimeHelperTable {
        +_helpers[] : void*
        +_linkage[] : enum
        +translateAddress(void* a) : void*
        +getFunctionPointer(TR_RuntimeHelper h) : void*
        +getFunctionEntryPointOrConst(TR_RuntimeHelper h) : void*
    }
```

The helper table provides three primary methods:
- `translateAddress`: Handles platform-specific function pointer translations
- `getFunctionPointer`: Retrieves a function pointer for a given helper
- `getFunctionEntryPointOrConst`: Gets the actual entry point address for a helper

Sources: [runtime/compiler/runtime/Runtime.cpp:153-206]()

## Helper Implementation Types

The runtime helpers are implemented using different patterns based on their complexity and performance needs:

### 1. Fast Path Helpers

Fast path helpers are designed for operations that can be executed efficiently without complex VM interactions. They have minimal overhead and are optimized for the common case.

```mermaid
flowchart LR
    A["JIT Code"] --> B["Fast Path Helper"]
    B --> C["Simple VM Operation"]
    C --> D["Return to JIT Code"]
```

### 2. Slow Path Helpers

Slow path helpers handle complex operations that may require significant VM interaction, such as class loading, exception handling, or operations that may trigger garbage collection.

```mermaid
flowchart LR
    A["JIT Code"] --> B["Slow Path Helper"]
    B --> C["Build JIT Resolve Frame"]
    C --> D["VM Operation"]
    D --> E["Restore Frame"]
    E --> F["Return to JIT Code"]
```

### 3. Dual-Mode Helpers

Dual-mode helpers combine fast and slow paths. They first attempt a fast path implementation and fall back to a slow path if necessary. This approach optimizes for the common case while handling all scenarios correctly.

```mermaid
flowchart TD
    A["JIT Code"] --> B["Dual-Mode Helper"]
    B --> C{"Fast Path\nSuccess?"}
    C -->|Yes| D["Return to JIT Code"]
    C -->|No| E["Switch to Slow Path"]
    E --> F["Build JIT Resolve Frame"]
    F --> G["Complex VM Operation"]
    G --> H["Restore Frame"]
    H --> I["Return to JIT Code"]
```

Sources: [runtime/codert_vm/xnathelp.m4:25-162](), [runtime/codert_vm/arm64nathelp.m4:25-211]()

## Helper Categories

The JIT Runtime Support system provides helpers across several functional categories:

### Memory Allocation Helpers

These helpers manage object and array allocation in JIT-compiled code.

| Helper Name | Purpose |
|-------------|---------|
| jitNewObject | Allocates a new Java object |
| jitNewObjectNoZeroInit | Allocates without zeroing memory (optimization) |
| jitNewArray | Allocates a new array |
| jitANewArray | Allocates an array of objects |
| jitAMultiNewArray | Allocates a multi-dimensional array |
| jitNewValue | Allocates a value type (inline class) |

Sources: [runtime/codert_vm/cnathelp.cpp:489-636](), [runtime/compiler/runtime/asmprotos.h:89-103]()

### Type Checking Helpers

These helpers handle runtime type verification.

| Helper Name | Purpose |
|-------------|---------|
| jitCheckCast | Verifies an object can be cast to a specific type |
| jitInstanceOf | Tests if an object is an instance of a type |
| jitTypeCheckArrayStore | Verifies an object can be stored in an array |

Sources: [runtime/codert_vm/cnathelp.cpp:291-305](), [runtime/compiler/runtime/asmprotos.h:66-70]()

### Method Resolution and Invocation Helpers

These helpers support method lookup and calling.

| Helper Name | Purpose |
|-------------|---------|
| jitLookupInterfaceMethod | Resolves an interface method |
| jitResolveVirtualMethod | Resolves a virtual method |
| jitResolveStaticMethod | Resolves a static method |
| jitResolveSpecialMethod | Resolves a special method (constructor, private, etc.) |

Sources: [runtime/compiler/runtime/asmprotos.h:78-86](), [runtime/compiler/runtime/asmprotos.h:110-133]()

### Exception Handling Helpers

These helpers manage exception creation and throwing.

| Helper Name | Purpose |
|-------------|---------|
| jitThrowNullPointerException | Throws a NullPointerException |
| jitThrowArrayIndexOutOfBounds | Throws an ArrayIndexOutOfBoundsException |
| jitThrowClassCastException | Throws a ClassCastException |
| jitThrowCurrentException | Throws an already-set exception |

Sources: [runtime/codert_vm/cnathelp.cpp:385-449](), [runtime/compiler/runtime/asmprotos.h:137-150]()

### Synchronization Helpers

These helpers manage monitor operations for synchronized methods and blocks.

| Helper Name | Purpose |
|-------------|---------|
| jitMonitorEntry | Acquires a monitor for synchronized blocks |
| jitMonitorExit | Releases a monitor |
| jitMethodMonitorEntry | Acquires a monitor for synchronized methods |
| jitMethodMonitorExit | Releases a monitor for synchronized methods |

Sources: [runtime/compiler/runtime/asmprotos.h:84-88]()

### Memory Barrier and GC Support Helpers

These helpers support garbage collection and memory model requirements.

| Helper Name | Purpose |
|-------------|---------|
| jitWriteBarrierStore | Notifies GC of reference field updates |
| jitWriteBarrierStoreGenerational | Optimized for generational GC |
| jitReferenceArrayCopy | GC-aware array copying |

Sources: [runtime/compiler/runtime/asmprotos.h:159-167]()

## Platform-Specific Implementation

The JIT Runtime Support system includes platform-specific implementations for different architectures:

```mermaid
graph TD
    Core["Core Helper Definitions"] --> X86["X86 Implementation\n(xnathelp.m4)"]
    Core --> ARM["ARM Implementation\n(armnathelp.m4)"]
    Core --> PPC["POWER Implementation\n(pnathelp.m4)"]
    Core --> Z["S390 Implementation\n(znathelp.m4)"]
    Core --> ARM64["ARM64 Implementation\n(arm64nathelp.m4)"]
    
    subgraph "Implementation Patterns"
        FP["Fast Path Pattern"]
        SP["Slow Path Pattern"]
        DM["Dual-Mode Pattern"]
    end
    
    X86 --- FP
    X86 --- SP
    X86 --- DM
    ARM --- FP
    ARM --- SP
    ARM --- DM
    PPC --- FP
    PPC --- SP
    PPC --- DM
    Z --- FP
    Z --- SP
    Z --- DM
    ARM64 --- FP
    ARM64 --- SP
    ARM64 --- DM
```

Each architecture implements the same set of helpers but adapts calling conventions, register usage, and assembly code to match the platform's characteristics.

Sources: [runtime/codert_vm/xnathelp.m4](), [runtime/codert_vm/pnathelp.m4](), [runtime/codert_vm/armnathelp.m4](), [runtime/codert_vm/arm64nathelp.m4](), [runtime/codert_vm/znathelp.m4]()

## JIT-to-VM Interface

The JIT communicates with the VM through a carefully designed interface that handles transitions between compiled code and VM services.

### Stack Management

JIT helpers must properly manage transitions between the Java execution stack and the C stack used by VM functions. This involves:

1. Saving the current Java stack pointer
2. Switching to the C stack
3. Performing the VM operation
4. Restoring the Java stack state
5. Returning to JIT code

```mermaid
sequenceDiagram
    participant JIT as "JIT-Compiled Code"
    participant Helper as "Runtime Helper"
    participant VM as "VM Function"
    
    JIT->>Helper: Call helper
    Helper->>Helper: Save Java stack state
    Helper->>Helper: Switch to C stack
    Helper->>VM: Call VM function
    VM-->>Helper: Return result
    Helper->>Helper: Switch back to Java stack
    Helper->>Helper: Restore state
    Helper-->>JIT: Return to JIT code
```

Sources: [runtime/codert_vm/cnathelp.cpp:153-161](), [runtime/codert_vm/cnathelp.cpp:450-486]()

### JIT Resolve Frames

The JIT Runtime Support system uses special stack frames called "JIT Resolve Frames" to manage transitions between JIT code and VM operations. These frames:

1. Preserve the JIT execution state
2. Handle potential exceptions during VM operations
3. Support decompilation if needed
4. Provide proper context for VM operations

```mermaid
graph TD
    subgraph "JIT Stack Structure with Resolve Frame"
        JF["Java Frame"]
        RF["JIT Resolve Frame"]
        VM["VM Operation"]
    end
    
    JF --> RF --> VM
    VM --> |"return"| RF --> |"restore"| JF
```

Sources: [runtime/codert_vm/cnathelp.cpp:153-201]()

### Exception Handling

When VM operations throw exceptions, the JIT Runtime Support system:

1. Captures the exception in the VM thread structure
2. Unwinds the C stack
3. Returns to JIT code through a special path
4. Triggers the appropriate exception handler in JIT code

This mechanism allows JIT-compiled code to handle exceptions thrown during VM operations, maintaining Java's exception semantics.

Sources: [runtime/codert_vm/cnathelp.cpp:385-449]()

## Runtime Helper Registration

The JIT Runtime Support system initializes the helper table during JIT initialization, registering all available helpers with their function addresses:

```mermaid
flowchart LR
    Init["JIT Initialization"] --> RT["Initialize RuntimeHelperTable"]
    RT --> |"Register X86 Helpers"| A["X86 Helpers"]
    RT --> |"Register POWER Helpers"| B["POWER Helpers"]
    RT --> |"Register ARM Helpers"| C["ARM Helpers"]
    RT --> |"Register S390 Helpers"| D["S390 Helpers"]
    RT --> |"Register ARM64 Helpers"| E["ARM64 Helpers"]
```

Only the helpers for the current platform are registered, but the helper table provides a consistent interface regardless of platform.

Sources: [runtime/compiler/runtime/Runtime.cpp:149-206]()

## Conclusion

The JIT Runtime Support system provides the essential bridge between JIT-compiled code and VM services. Through its well-defined helper interface and platform-specific implementations, it enables JIT-compiled code to interact with the VM efficiently while maintaining proper semantics for operations like memory allocation, exception handling, and synchronization.

This system is critical for the JIT compiler's ability to generate efficient code that maintains Java's runtime guarantees and semantics, while leveraging the performance benefits of native execution.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/env/J9ObjectModel.cpp](runtime/compiler/env/J9ObjectModel.cpp)
- [runtime/compiler/env/J9ObjectModel.hpp](runtime/compiler/env/J9ObjectModel.hpp)
- [runtime/gc_base/GCExtensions.cpp](runtime/gc_base/GCExtensions.cpp)
- [runtime/gc_base/GCExtensions.hpp](runtime/gc_base/GCExtensions.hpp)
- [runtime/gc_base/IndexableObjectAllocationModel.cpp](runtime/gc_base/IndexableObjectAllocationModel.cpp)
- [runtime/gc_base/IndexableObjectAllocationModel.hpp](runtime/gc_base/IndexableObjectAllocationModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModel.cpp](runtime/gc_glue_java/ArrayletObjectModel.cpp)
- [runtime/gc_glue_java/ArrayletObjectModel.hpp](runtime/gc_glue_java/ArrayletObjectModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.cpp](runtime/gc_glue_java/ArrayletObjectModelBase.cpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.hpp](runtime/gc_glue_java/ArrayletObjectModelBase.hpp)
- [runtime/gc_glue_java/ObjectModel.hpp](runtime/gc_glue_java/ObjectModel.hpp)
- [runtime/gc_glue_java/ObjectModelDelegate.cpp](runtime/gc_glue_java/ObjectModelDelegate.cpp)
- [runtime/gc_glue_java/ObjectModelDelegate.hpp](runtime/gc_glue_java/ObjectModelDelegate.hpp)
- [runtime/gc_modron_startup/mmhelpers.cpp](runtime/gc_modron_startup/mmhelpers.cpp)
- [runtime/gc_modron_startup/mminit.cpp](runtime/gc_modron_startup/mminit.cpp)
- [runtime/gc_modron_startup/mmparse.cpp](runtime/gc_modron_startup/mmparse.cpp)
- [runtime/gc_modron_startup/mmparse.h](runtime/gc_modron_startup/mmparse.h)
- [runtime/gc_modron_startup/mmparseXXgc.cpp](runtime/gc_modron_startup/mmparseXXgc.cpp)
- [runtime/gc_modron_startup/mmparseXgc.cpp](runtime/gc_modron_startup/mmparseXgc.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.cpp](runtime/gc_realtime/ConfigurationRealtime.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.hpp](runtime/gc_realtime/ConfigurationRealtime.hpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp)
- [runtime/gc_vlhgc/EnvironmentVLHGC.hpp](runtime/gc_vlhgc/EnvironmentVLHGC.hpp)
- [runtime/oti/j9argscan.h](runtime/oti/j9argscan.h)
- [runtime/util_core/j9argscan.c](runtime/util_core/j9argscan.c)

</details>



The Eclipse OpenJ9 JVM memory management system provides efficient memory allocation, garbage collection, and memory optimization capabilities. This page describes the core architecture, components, and configuration options of the memory management subsystem within OpenJ9. For information about specific garbage collection algorithms, see [Garbage Collection](#4.1).

## Memory Management Architecture

OpenJ9's memory management system is built on a flexible architecture that supports different heap configurations, object models, and garbage collection strategies.

```mermaid
flowchart TD
    subgraph "Memory Management Core Components"
        MemoryMgr["Memory Manager"]
        HeapMgr["Heap Management"]
        GC["Garbage Collection"]
        ObjAlloc["Object Allocation"]
        ObjModel["Object Model"]
    end

    MemoryMgr --> HeapMgr
    MemoryMgr --> GC
    MemoryMgr --> ObjAlloc
    
    HeapMgr --> |"organizes"| MemSpaces["Memory Spaces"]
    MemSpaces --> |"contains"| MemSubSpaces["Memory SubSpaces"]
    
    ObjAlloc --> |"uses"| TLH["Thread Local Heaps"]
    ObjAlloc --> |"uses"| ObjModel
    
    GC --> |"implements"| GCPolicies["GC Policies"]
    GCPolicies --> Standard["Standard (gencon)"]
    GCPolicies --> Balanced["Balanced (vlhgc)"]
    GCPolicies --> Realtime["Metronome (rtgc)"]
    
    ObjModel --> RegularObj["Regular Objects"]
    ObjModel --> IndexableObj["Indexable Objects"]
    IndexableObj --> Arraylets["Arraylet Support"]
    ObjModel --> CompressedRefs["Compressed References"]
    
    HeapConfig["Heap Configuration"] --> HeapMgr
    HeapConfig --> GC
    
    VMThread["VM Threads"] --> ObjAlloc
    VMThread --> |"trigger"| GC
```

Diagram 1: Core Memory Management Architecture

Sources: [runtime/gc_modron_startup/mminit.cpp:40-100](). [runtime/gc_base/GCExtensions.hpp:40-100](). [runtime/gc_base/GCExtensions.cpp:40-100]().

The memory management system consists of the following major components:

1. **Heap Management**: Organizes memory into spaces and subspaces
2. **Object Model**: Defines how objects are represented in memory
3. **Object Allocation**: Provides mechanisms for allocating memory for objects
4. **Garbage Collection**: Reclaims unused memory

## Heap Organization

The OpenJ9 heap is organized into a hierarchical structure of memory spaces and subspaces, which provides the foundation for various garbage collection strategies.

```mermaid
flowchart TD
    Heap["Heap"] --> DefaultMemSpace["Default Memory Space"]
    Heap --> ClassMemSpace["Class Memory Space"]
    
    DefaultMemSpace --> |"can be divided into"| NewSpace["New Space (Nursery)"]
    DefaultMemSpace --> |"can be divided into"| OldSpace["Old Space (Tenure)"]
    
    NewSpace --> |"may contain"| SurvivorSpace["Survivor Space"]
    NewSpace --> |"may contain"| EdenSpace["Eden Space"]
    
    subgraph "Memory Space Implementation"
        MemSpace["MM_MemorySpace"]
        PhysArena["Physical Arena"]
        MemSubSpace["MM_MemorySubSpace"]
        PhysSubArena["Physical SubArena"]
        MemPool["Memory Pool"]
    end
    
    MemSpace --> |"contains"| PhysArena
    MemSpace --> |"contains"| MemSubSpace
    MemSubSpace --> |"uses"| PhysSubArena
    PhysSubArena --> |"manages"| MemPool
    
    Heap --> |"implemented by"| MemSpace
```

Diagram 2: Heap Organization

Sources: [runtime/gc_modron_startup/mminit.cpp:550-638](). [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:236-293]().

Key aspects of the heap organization:

1. **Memory Spaces**: Top-level division of the heap
   - Default Memory Space: Contains application objects
   - Class Memory Space: Contains class-related structures

2. **Memory SubSpaces**: Further division of spaces
   - New/Nursery Space: For recently allocated objects
   - Old/Tenure Space: For long-lived objects

3. **Physical Implementation**: 
   - Physical arenas manage the actual memory backing the logical spaces
   - Memory pools provide the actual storage for objects

## Object Model

OpenJ9's object model defines how different types of objects are represented in memory. It supports various object layouts and optimization techniques.

```mermaid
classDiagram
    class MM_ObjectModel {
        +initialize()
        +isIndexable()
        +getConsumedSizeInBytesWithHeader()
        +getHashcodeOffset()
        +initializeAllBytes()
        +calculateObjectSize()
    }
    
    class J9ObjectModel {
        -compressObjectReferences: bool
        -usesDiscontiguousArraylets: bool
        -arrayLetLeafSize: int32
        -arrayLetLeafLogSize: int32
        -readBarrierType: MM_GCReadBarrierType
        -writeBarrierType: MM_GCWriteBarrierType
        +sizeofReferenceField()
        +isHotReferenceFieldRequired()
        +elementSizeOfBooleanArray()
        +getSizeOfArrayElement()
    }
    
    class GC_ArrayletObjectModel {
        <<enumeration>> ArrayLayout {
            InlineContiguous
            Discontiguous
            Hybrid
            Illegal
        }
        +contiguousIndexableHeaderSize()
        +discontiguousIndexableHeaderSize()
        +getSpineSize()
        +numArraylets()
        +isInlineContiguousArraylet()
        +getArrayletPointer()
        +getArrayletDataAddress()
    }
    
    class MM_IndexableObjectAllocationModel {
        -numberOfIndexedFields: uint32
        -dataSize: uintptr_t
        -layout: ArrayLayout
        -isDataAdjacent: bool
        -alignSpineDataSection: bool
        -numberOfArraylets: uintptr_t
        +initializeAllocateDescription()
        +initializeIndexableObject()
    }
    
    MM_ObjectModel <|-- J9ObjectModel
    J9ObjectModel --> GC_ArrayletObjectModel
    GC_ArrayletObjectModel <-- MM_IndexableObjectAllocationModel
```

Diagram 3: Object Model Class Hierarchy

Sources: [runtime/compiler/env/J9ObjectModel.hpp:40-150](). [runtime/compiler/env/J9ObjectModel.cpp:50-150](). [runtime/gc_glue_java/ArrayletObjectModel.hpp:40-100](). [runtime/gc_base/IndexableObjectAllocationModel.hpp:40-70]().

Key aspects of the object model:

1. **Basic J9Object Structure**:
   - Object header containing class pointer, flags, etc.
   - Object body containing fields and data

2. **Indexable Objects (Arrays)**:
   - Various layouts supported:
     - **InlineContiguous**: Traditional array with contiguous elements
     - **Discontiguous**: Array elements stored in separate memory chunks (arraylets)
     - **Hybrid**: Combination of spine and arraylets

3. **Arraylet Support**:
   - Allows very large arrays that wouldn't fit in contiguous memory
   - Divides arrays into a spine and multiple leaf arraylets
   - Each arraylet has a fixed size (arraylet leaf size)

4. **Compressed References**:
   - Option to compress object references to save memory
   - Uses pointer compression techniques (shifting, encoding)

## Object Allocation

OpenJ9 employs sophisticated allocation techniques to optimize memory usage and performance.

```mermaid
flowchart TD
    VMThread["VM Thread"] --> |"requests"| Allocation["Object Allocation"]
    
    Allocation --> |"attempts"| TLH["Thread Local Heap (TLH)"]
    TLH --> |"if successful"| NewObject["New Object"]
    
    TLH --> |"if full"| RequestNew["Request New TLH"]
    RequestNew --> AllocationContext["Allocation Context"]
    AllocationContext --> |"provides"| NewTLH["New TLH"]
    NewTLH --> |"allocates"| NewObject
    
    RequestNew --> |"if fails"| GlobalAlloc["Global Allocation"]
    GlobalAlloc --> MemoryPool["Memory Pool"]
    MemoryPool --> |"provides memory"| NewObject
    
    GlobalAlloc --> |"if fails"| GCTrigger["Trigger GC"]
    GCTrigger --> |"after collection"| Retry["Retry Allocation"]
    
    Allocation --> |"for arrays"| IndexableAlloc["Indexable Allocation"]
    IndexableAlloc --> |"determines layout"| ArrayLayout["Choose Array Layout"]
    ArrayLayout --> |"contiguous"| ContiguousAlloc["Contiguous Allocation"]
    ArrayLayout --> |"discontiguous"| DiscontiguousAlloc["Arraylet Allocation"]
    
    ContiguousAlloc --> NewObject
    DiscontiguousAlloc --> |"allocate spine"| SpineAlloc["Spine Allocation"]
    DiscontiguousAlloc --> |"allocate leaves"| LeafAlloc["Leaf Allocation"]
    SpineAlloc --> |"connect to"| LeafAlloc
    LeafAlloc --> NewObject
```

Diagram 4: Object Allocation Process

Sources: [runtime/gc_base/IndexableObjectAllocationModel.cpp:40-135](). [runtime/gc_base/IndexableObjectAllocationModel.hpp:60-100]().

Key aspects of the allocation process:

1. **Thread Local Heaps (TLH)**:
   - Each thread has its own allocation area
   - Fast allocation without synchronization
   - TLH parameters configurable (size, increment)

2. **Allocation Contexts**:
   - Group threads into contexts for better locality
   - Manage TLH allocation and replenishment

3. **Indexable Object Allocation**:
   - Special handling for arrays
   - Layout selection based on array size and configuration
   - Support for arraylet allocation for large arrays

4. **Allocation Failure Handling**:
   - Trigger garbage collection when allocation fails
   - Expand heap if possible

## Memory Layout

OpenJ9 supports different memory layouts for objects, particularly for arrays, to optimize memory usage and performance.

```mermaid
flowchart TD
    subgraph "Regular Object Layout"
        Header1["Object Header"] --> ClassPtr1["Class Pointer"]
        Header1 --> Flags1["Flags"]
        Header1 --> OptHash1["Optional Hashcode"]
        Header1 --> Fields1["Object Fields"]
    end
    
    subgraph "Contiguous Array Layout"
        Header2["Array Header"] --> ClassPtr2["Class Pointer"]
        Header2 --> Flags2["Flags"]
        Header2 --> Length2["Array Length"]
        Header2 --> OptHash2["Optional Hashcode"]
        Header2 --> Elements2["Array Elements (Contiguous)"]
    end
    
    subgraph "Discontiguous Array Layout (Arraylets)"
        Header3["Array Spine"] --> ClassPtr3["Class Pointer"]
        Header3 --> Flags3["Flags"]
        Header3 --> Length3["Array Length"]
        Header3 --> DataAddr3["Data Address (Optional)"]
        Header3 --> OptHash3["Optional Hashcode"]
        Header3 --> Pointers3["Arraylet Pointers"]
        
        Pointers3 --> Leaf1["Arraylet Leaf 1"]
        Pointers3 --> Leaf2["Arraylet Leaf 2"]
        Pointers3 --> Leaf3["Arraylet Leaf 3"]
        Pointers3 --> LeafN["Arraylet Leaf N"]
    end
    
    subgraph "Hybrid Array Layout"
        Header4["Array Spine"] --> ClassPtr4["Class Pointer"]
        Header4 --> Flags4["Flags"]
        Header4 --> Length4["Array Length"]
        Header4 --> OptHash4["Optional Hashcode"]
        Header4 --> SpineData["Inline Data (Partial)"]
        Header4 --> Pointers4["Arraylet Pointers"]
        
        Pointers4 --> LeafA["Arraylet Leaf A"]
        Pointers4 --> LeafB["Arraylet Leaf B"]
    end
```

Diagram 5: Object Memory Layouts

Sources: [runtime/gc_glue_java/ArrayletObjectModel.hpp:100-220](). [runtime/gc_base/IndexableObjectAllocationModel.cpp:140-220]().

Key aspects of memory layouts:

1. **Regular Objects**:
   - Fixed header with class pointer and flags
   - Optional hashcode slot (for identity hashcode)
   - Object fields following the header

2. **Contiguous Arrays (InlineContiguous)**:
   - Traditional array layout
   - All elements stored contiguously after the header
   - Used for small to medium-sized arrays

3. **Discontiguous Arrays (Arraylets)**:
   - Spine containing header and pointers to arraylets
   - Each arraylet (leaf) contains a fixed-size chunk of the array
   - Enables very large arrays that wouldn't fit in contiguous memory
   - May include a data address field for optimization

4. **Hybrid Arrays**:
   - Combination of spine with inline data and external arraylets
   - Some data stored directly in the spine, rest in arraylets
   - Optimizes access to the first portion of the array

## Memory Management Configuration

OpenJ9 offers extensive configuration options to control memory management behavior.

| Category | Option | Description | Default |
|----------|--------|-------------|---------|
| **Heap Size** | -Xmx | Maximum heap size | 25% of physical memory |
| | -Xms | Initial heap size | Varies by policy |
| | -Xmn | Nursery size | Varies |
| | -Xmnx | Maximum nursery size | Varies |
| | -Xmos | Old space size | Varies |
| | -Xmox | Maximum old space size | Varies |
| | -XX:MaxRAMPercentage | Maximum heap as percentage of RAM | - |
| | -XX:InitialRAMPercentage | Initial heap as percentage of RAM | - |
| **GC Policy** | -Xgcpolicy:gencon | Generational concurrent GC | Default |
| | -Xgcpolicy:balanced | Balanced vertually concurrent GC | - |
| | -Xgcpolicy:metronome | Real-time GC | - |
| | -Xgcpolicy:optavgpause | Optimize for pause time | - |
| | -Xgcpolicy:optthruput | Optimize for throughput | - |
| **TLH Settings** | -Xgc:tlhInitialSize | Initial TLH size | 2KB |
| | -Xgc:tlhMaximumSize | Maximum TLH size | 1MB |
| | -Xgc:tlhMinimumSize | Minimum TLH size | 512B |
| **Arraylet Config** | -XX:+DiscontiguousArraylets | Enable arraylet support | Varies |
| | -Xgc:dnssExpectedRatio | Discontiguous nursery survival ratio | - |
| **Reference Processing** | -Xgc:referenceChainDepth | Reference processing depth | - |
| | -Xgc:maxSoftReferenceAge | Maximum age for soft references | 32 |

Sources: [runtime/gc_modron_startup/mmparse.cpp:50-150](). [runtime/gc_modron_startup/mmparseXgc.cpp:50-200](). [runtime/gc_modron_startup/mmparseXXgc.cpp:50-200]().

## Initialization and Lifecycle

The memory management system goes through a well-defined initialization and lifecycle process.

```mermaid
sequenceDiagram
    participant VM as "JVM"
    participant MM as "Memory Manager"
    participant Heap as "Heap"
    participant GC as "GC"
    participant Config as "Configuration"
    
    VM->>MM: Initialize GC Extensions
    MM->>Config: Create Configuration
    Config-->>MM: Configuration Instance
    
    MM->>Config: Initialize
    Config->>MM: Parse Memory Options
    
    MM->>Heap: j9gc_initialize_heap()
    Heap->>Heap: Create Memory Spaces
    Heap->>Heap: Set Up Memory SubSpaces
    Heap-->>MM: Initialized Heap
    
    MM->>GC: Create Global Collector
    GC-->>MM: Global Collector Instance
    
    MM->>GC: Initialize Environments
    GC-->>MM: Environment Pool
    
    VM->>MM: gcStartupHeapManagement()
    MM->>GC: Collector Startup
    MM->>GC: Start GC Threads
    
    Note over VM,GC: System Ready for Allocation
    
    VM->>MM: gcShutdownHeapManagement()
    MM->>GC: Wait for Finalizer Shutdown
    MM->>GC: Shutdown Threads
    MM->>GC: Collector Shutdown
    
    VM->>MM: gcCleanupHeapStructures()
    MM->>Heap: Clean Up Memory Spaces
    MM->>GC: Remove Hooks
```

Diagram 6: Memory Management Initialization and Lifecycle

Sources: [runtime/gc_modron_startup/mminit.cpp:150-550](). [runtime/gc_modron_startup/mminit.cpp:650-800]().

Key phases of memory management lifecycle:

1. **Initialization**:
   - Create and initialize GC extensions
   - Parse configuration options
   - Initialize heap and memory spaces
   - Create and initialize garbage collector

2. **Startup**:
   - Start garbage collection threads
   - Initialize finalizer support if enabled
   - Begin collector operations

3. **Runtime**:
   - Allocate objects
   - Perform garbage collection as needed
   - Expand/contract heap as needed

4. **Shutdown**:
   - Wait for finalizer to complete
   - Shut down GC threads
   - Clean up memory structures

## Compressed References

OpenJ9 implements compressed references to reduce memory footprint, particularly important for 64-bit systems.

```mermaid
flowchart TD
    subgraph "Compressed References Architecture"
        CR["Compressed References"] --> Compression["Compression Strategy"]
        CR --> CompressedHeap["Compressed Heap"]
        CR --> CompressionOps["Compression Operations"]
        
        Compression --> Shift["Shift-Based Compression"]
        Compression --> HeapBase["Heap Base Relative"]
        
        CompressedHeap --> HeapCeiling["Heap Ceiling (Max Size)"]
        HeapCeiling --> |"affects"| ShiftAmount["Shift Amount"]
        
        CompressionOps --> Compress["Compress References"]
        CompressionOps --> Decompress["Decompress References"]
        
        Shift --> 3Bit["3-bit Shift (8GB limit)"]
        Shift --> 4Bit["4-bit Shift (16GB limit)"]
        
        ShiftAmount --> |"determines"| MaxHeapSize["Maximum Heap Size"]
    end
```

Diagram 7: Compressed References System

Sources: [runtime/compiler/env/J9ObjectModel.cpp:180-230](). [runtime/gc_modron_startup/mmparseXXgc.cpp:245-270]().

Key aspects of compressed references:

1. **Implementation**:
   - 32-bit references used on 64-bit systems
   - Controlled by `-Xcompressedrefs` option
   - Enabled by default on 64-bit JVMs

2. **Compression Strategy**:
   - Shift-based compression (default)
   - References relative to heap base
   - Typically uses 3-bit shift (8GB heap limit)
   - Can use 4-bit shift for larger heaps

3. **Advantages**:
   - Reduced memory footprint (up to 40%)
   - Improved cache utilization
   - Lower memory bandwidth usage

4. **Limitations**:
   - Maximum heap size limited by compression scheme
   - Small CPU overhead for compression/decompression
   - Special handling required for JNI

## Specific Memory Management Features

### Thread Local Heaps (TLH)

Thread Local Heaps provide thread-local allocation areas to reduce contention and improve allocation performance.

| Feature | Description |
|---------|-------------|
| Purpose | Fast, lock-free allocation of objects |
| Configuration | Size controlled by tlhInitialSize, tlhMaximumSize, tlhMinimumSize |
| Refresh | New TLH requested when current one is exhausted |
| Optimization | Batch clearing option for performance |
| Allocation | Used for non-array and small array allocation |

Sources: [runtime/gc_modron_startup/mmparseXgc.cpp:60-110](). [runtime/gc_base/GCExtensions.hpp:85-90]().

### Arraylet Support

Arraylets allow OpenJ9 to manage very large arrays by splitting them into multiple chunks.

| Feature | Description |
|---------|-------------|
| Purpose | Support arrays larger than contiguous memory limits |
| Structure | Spine with pointers to multiple arraylet leaves |
| Leaf Size | Fixed size chunks (typically 2KB-64KB) |
| Layouts | InlineContiguous, Discontiguous, Hybrid |
| Access | Array index translated to leaf index + offset |
| Off-heap Option | Virtual Large Object Heap for very large arrays |

Sources: [runtime/gc_glue_java/ArrayletObjectModel.hpp:50-150](). [runtime/gc_base/IndexableObjectAllocationModel.cpp:60-120]().

### Heap Expansion and Contraction

OpenJ9 can dynamically adjust heap size based on memory pressure and application needs.

| Feature | Description |
|---------|-------------|
| Initial Size | Set by -Xms/InitialRAMPercentage |
| Maximum Size | Set by -Xmx/MaxRAMPercentage |
| Growth | Incremental expansion as needed |
| Contraction | Reducing heap size after GC when appropriate |
| Expansion Ratio | Controlled by allocationIncrement |
| Trigger | Expansion triggered by allocation failure or occupancy thresholds |

Sources: [runtime/gc_modron_startup/mminit.cpp:880-950](). [runtime/gc_base/GCExtensions.cpp:245-280]().

## Memory Management Relationships with Other Subsystems

Memory management interacts with several other JVM subsystems:

1. **JIT Compiler**: 
   - Object model information shared with JIT
   - Write barrier generation for GC support
   - Arraylet access code generation

2. **Class Loading System**:
   - Special handling for class memory
   - Support for class unloading

3. **Thread Management**:
   - Thread-local allocation support (TLH)
   - Thread stack scanning during GC

4. **JNI Interface**:
   - Object reference handling
   - Memory barrier support

Sources: [runtime/compiler/env/J9ObjectModel.hpp:100-150](). [runtime/gc_modron_startup/mminit.cpp:150-250]().

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/env/J9ObjectModel.cpp](runtime/compiler/env/J9ObjectModel.cpp)
- [runtime/compiler/env/J9ObjectModel.hpp](runtime/compiler/env/J9ObjectModel.hpp)
- [runtime/gc_base/GCExtensions.cpp](runtime/gc_base/GCExtensions.cpp)
- [runtime/gc_base/GCExtensions.hpp](runtime/gc_base/GCExtensions.hpp)
- [runtime/gc_base/IndexableObjectAllocationModel.cpp](runtime/gc_base/IndexableObjectAllocationModel.cpp)
- [runtime/gc_base/IndexableObjectAllocationModel.hpp](runtime/gc_base/IndexableObjectAllocationModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModel.cpp](runtime/gc_glue_java/ArrayletObjectModel.cpp)
- [runtime/gc_glue_java/ArrayletObjectModel.hpp](runtime/gc_glue_java/ArrayletObjectModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.cpp](runtime/gc_glue_java/ArrayletObjectModelBase.cpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.hpp](runtime/gc_glue_java/ArrayletObjectModelBase.hpp)
- [runtime/gc_glue_java/ObjectModel.hpp](runtime/gc_glue_java/ObjectModel.hpp)
- [runtime/gc_glue_java/ObjectModelDelegate.cpp](runtime/gc_glue_java/ObjectModelDelegate.cpp)
- [runtime/gc_glue_java/ObjectModelDelegate.hpp](runtime/gc_glue_java/ObjectModelDelegate.hpp)
- [runtime/gc_modron_startup/mmhelpers.cpp](runtime/gc_modron_startup/mmhelpers.cpp)
- [runtime/gc_modron_startup/mminit.cpp](runtime/gc_modron_startup/mminit.cpp)
- [runtime/gc_modron_startup/mmparse.cpp](runtime/gc_modron_startup/mmparse.cpp)
- [runtime/gc_modron_startup/mmparse.h](runtime/gc_modron_startup/mmparse.h)
- [runtime/gc_modron_startup/mmparseXXgc.cpp](runtime/gc_modron_startup/mmparseXXgc.cpp)
- [runtime/gc_modron_startup/mmparseXgc.cpp](runtime/gc_modron_startup/mmparseXgc.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.cpp](runtime/gc_realtime/ConfigurationRealtime.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.hpp](runtime/gc_realtime/ConfigurationRealtime.hpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp)
- [runtime/gc_vlhgc/EnvironmentVLHGC.hpp](runtime/gc_vlhgc/EnvironmentVLHGC.hpp)
- [runtime/oti/j9argscan.h](runtime/oti/j9argscan.h)
- [runtime/util_core/j9argscan.c](runtime/util_core/j9argscan.c)

</details>



The Eclipse OpenJ9 Garbage Collection (GC) system is responsible for automatic memory management within the Java Virtual Machine. It tracks object allocations, identifies objects that are no longer reachable by the application, and reclaims their memory. This page explains the architecture of the OpenJ9 GC system, different GC policies available, heap organization, and key algorithms used in the collection process.

For information about object allocation, see [Object Allocation](#4.2).

## GC Policies

OpenJ9 provides several garbage collection policies optimized for different workloads and requirements:

```mermaid
flowchart TD
    GCPolicy["GC Policies"]
    GCPolicy --> Gencon["gencon\n(Default Generational)"]
    GCPolicy --> Balanced["balanced\n(Variable Heap)"]
    GCPolicy --> Metronome["metronome\n(Real-time)"]
    GCPolicy --> OptAvgPause["optavgpause\n(Optimize Average Pause)"]
    GCPolicy --> OptThruput["optthruput\n(Optimize Throughput)"]

    subgraph "Key Characteristics"
        Gencon --- GenconFeatures["- Two-generation collector\n- Nursery + Tenured spaces\n- Fast allocation in nursery\n- Good for most applications"]
        Balanced --- BalancedFeatures["- Region-based collector\n- Incremental garbage collection\n- Good for large heaps\n- Consistent pause times"]
        Metronome --- MetronomeFeatures["- Real-time collector\n- Predictable pause times\n- Bounded pause guarantees\n- For time-critical applications"]
        OptAvgPause --- OptAvgPauseFeatures["- Focused on reducing pause times\n- Smaller scavenge areas\n- More frequent collections"]
        OptThruput --- OptThruputFeatures["- Maximize application throughput\n- Less frequent but longer GCs\n- Optimized for batch processing"]
    end
```

Sources:
- [runtime/gc_modron_startup/mmparse.cpp:415-450]()
- [runtime/gc_modron_startup/mmparseXgc.cpp:137-233]()
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:78-86]()
- [runtime/gc_realtime/ConfigurationRealtime.cpp:60-122]()

### Policy Selection and Configuration

GC policies can be selected using command-line options:

| Option | Description |
|--------|-------------|
| `-Xgcpolicy:gencon` | Default generational concurrent policy - good for most applications |
| `-Xgcpolicy:balanced` | Balanced garbage collection (region-based, incremental) |
| `-Xgcpolicy:metronome` | Real-time garbage collection (predictable pause times) |
| `-Xgcpolicy:optavgpause` | Optimize for average pause time |
| `-Xgcpolicy:optthruput` | Optimize for throughput |

Each policy can be further configured with additional options. For example:

```
-Xmn<size>            # Set nursery size (for generational collectors)
-Xmx<size>            # Set maximum heap size
-Xms<size>            # Set initial heap size
-Xgc:concurrentScavenge  # Enable concurrent scavenging (gencon only)
-XX:MaxRAMPercentage=<n> # Set maximum heap as percentage of physical memory
```

Sources:
- [runtime/gc_modron_startup/mmparse.cpp:55-78]()
- [runtime/gc_modron_startup/mmparseXgc.cpp:52-103]()
- [runtime/gc_modron_startup/mmparseXXgc.cpp:50-105]()

## Heap Architecture

The OpenJ9 GC system organizes memory into a hierarchy of components:

```mermaid
classDiagram
    class Heap {
        +getHeapBase()
        +getHeapTop()
        +allocateMemory()
    }
    
    class MemorySpace {
        +getDefaultMemorySubSpace()
        +getTenureMemorySubSpace()
    }
    
    class MemorySubSpace {
        +allocateObject()
        +expand()
        +contract()
        +getActiveMemorySize()
    }
    
    class MemoryPool {
        +allocateObject()
        +getActualFreeMemorySize()
    }
    
    class HeapRegionManager {
        +getRegionCount()
        +getTableRegionCount()
        +addressToRegionIndex()
    }
    
    class HeapRegionDescriptor {
        +getRegionType()
        +getSize()
        +getBase()
    }
    
    Heap "1" --> "1..*" MemorySpace
    MemorySpace "1" --> "1..*" MemorySubSpace
    MemorySubSpace --> "1" MemoryPool
    Heap --> "0..1" HeapRegionManager
    HeapRegionManager "1" --> "0..*" HeapRegionDescriptor
```

Sources:
- [runtime/gc_modron_startup/mminit.cpp:596-633]()
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:236-293]()
- [runtime/gc_base/GCExtensions.hpp:94-457]()

### Region-Based Memory Management

Some GC policies (balanced and metronome) use region-based memory management:

```mermaid
graph TB
    subgraph "Heap Regions"
        R1["Region 1\nType: Eden"]
        R2["Region 2\nType: Survivor"]
        R3["Region 3\nType: Old"]
        R4["Region 4\nType: Old"]
        R5["Region 5\nType: Free"]
        R6["Region 6\nType: Metadata"]
    end

    subgraph "Region Characteristics"
        RC1["Fixed size (e.g., 64KB, 512KB, 2MB)\nRegion states track usage\nAge tracking for promotion"]
    end

    AllocationContext["Allocation Context"]
    AllocationContext --> R1
    AllocationContext --> R2

    GlobalAllocationManager["Global Allocation Manager"]
    GlobalAllocationManager --> AllocationContext
```

Sources:
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:53-73]()
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:417-421]()
- [runtime/gc_realtime/ConfigurationRealtime.cpp:50-56]()

### Generational Collection

The default `gencon` policy uses a generational approach:

```mermaid
graph TD
    subgraph "Young Generation (Nursery)"
        Eden["Eden Space\n(New allocations)"]
        Survivor["Survivor Space\n(Objects that survived one GC)"]
    end

    subgraph "Old Generation (Tenured)"
        Old["Old Space\n(Long-lived objects)"]
    end

    NewAlloc["New Object Allocation"] --> Eden
    Eden -- "Minor GC\n(Scavenge)" --> Survivor
    Survivor -- "Promotion after\nseveral GCs" --> Old
    Old -- "Major GC\n(Global Collection)" --> Old
```

Sources:
- [runtime/gc_base/GCExtensions.cpp:89-103]()
- [runtime/gc_base/GCExtensions.hpp:317-326]()
- [runtime/gc_modron_startup/mminit.cpp:690-726]()

## Object Representation and Allocation

OpenJ9 has complex object models to handle different object types efficiently.

### Object Header Structure

Each Java object has a header containing key information:

```mermaid
graph LR
    subgraph "Object Header"
        cls["Class Pointer"] --> flg["Flags"]
        flg --> mon["Monitor/Hash Code"]
    end

    subgraph "Object Fields"
        fields["Instance Fields or Array Elements"]
    end
```

Sources:
- [runtime/compiler/env/J9ObjectModel.cpp:105-124]()
- [runtime/gc_glue_java/ObjectModel.hpp:27-57]()

### Array Layouts

OpenJ9 supports different array representations based on size and GC policy:

```mermaid
graph TD
    subgraph "Array Representations"
        C["Contiguous\n(Single block)"]
        D["Discontiguous\n(Arraylets)"]
        H["Hybrid\n(Spine + Leaves)"]
    end

    subgraph "Contiguous Array"
        CH["Header"] --> CD["Data (Continuous memory block)"]
    end

    subgraph "Discontiguous Array (Arraylets)"
        DH["Header"] --> DP["Pointer Array"]
        DP --> L1["Leaf 1"]
        DP --> L2["Leaf 2"]
        DP --> L3["Leaf 3"]
        DP --> L4["..."]
    end

    ArrayAlloc["Array Allocation Request"] --> |"Small size"| C
    ArrayAlloc --> |"Large size"| D
    ArrayAlloc --> |"Medium size\n(platform dependent)"| H
```

Sources:
- [runtime/gc_base/IndexableObjectAllocationModel.cpp:138-225]()
- [runtime/gc_glue_java/ArrayletObjectModel.hpp:142-212]()
- [runtime/gc_glue_java/ArrayletObjectModel.cpp:85-212]()

### Compressed References

OpenJ9 uses compressed references to reduce memory footprint on 64-bit platforms:

```mermaid
flowchart LR
    subgraph "Uncompressed 64-bit Reference"
        Addr64["Full 64-bit Memory Address"]
    end
    
    subgraph "Compressed 32-bit Reference"
        Addr32["32-bit Compressed Value"] --> Decompress["Decompression:\nBase + (Value << Shift)"]
        Decompress --> RealAddr["Full 64-bit Address"]
    end
```

Sources:
- [runtime/compiler/env/J9ObjectModel.cpp:68-76]()
- [runtime/compiler/env/J9ObjectModel.hpp:119-126]()
- [runtime/gc_base/GCExtensions.hpp:264-298]()

## Garbage Collection Algorithms

OpenJ9 implements multiple garbage collection algorithms:

### Mark and Sweep Collection

The basic global collection process:

```mermaid
flowchart TD
    Init["Initialize Collection"] --> Roots["Find Roots\n(Stack, global vars, etc.)"]
    Roots --> Mark["Mark Phase:\nTrace reachable objects"]
    Mark --> Sweep["Sweep Phase:\nReclaim unreachable objects"]
    Sweep --> Compact["Compact Phase:\n(Optional) Reduce fragmentation"]
    Compact --> End["Finalize Collection"]
```

Sources:
- [runtime/gc_modron_startup/mminit.cpp:665-683]()
- [runtime/gc_base/GCExtensions.hpp:137-149]()

### Generational Scavenging

The process used for nursery (young generation) collection:

```mermaid
flowchart TD
    InitScav["Initialize Scavenge"] --> ScanRoots["Scan Roots\n(Stacks, globals, remembered sets)"]
    ScanRoots --> CopyLive["Copy Live Objects\nto survivor space"]
    CopyLive --> UpdateRefs["Update References"]
    UpdateRefs --> RemSet["Update Remembered Sets"]
    RemSet --> FreeNursery["Free Nursery Space"]
```

Sources:
- [runtime/gc_modron_startup/mminit.cpp:146-207]()
- [runtime/gc_base/GCExtensions.hpp:115-121]()

### Write Barriers

OpenJ9 uses write barriers to track inter-generational references:

```mermaid
graph TD
    WriteRef["Write Reference\nparent[field] = child"] --> Barrier["Write Barrier Check"]
    Barrier --> |"parent in old gen,\nchild in new gen"| RecordRef["Record Reference\nin Remembered Set"]
    Barrier --> |"Otherwise"| Continue["Continue Execution"]
```

Sources:
- [runtime/compiler/env/J9ObjectModel.cpp:96-102]()
- [runtime/gc_modron_startup/mminit.cpp:172-206]()

## Special Features

### Concurrent Collection

Some GC policies support concurrent collection to reduce pause times:

```mermaid
graph TD
    subgraph "Application Threads"
        App["Java Application\nExecution"]
    end

    subgraph "GC Threads"
        Init["Initialize Concurrent GC"] --> Mark["Concurrent Marking"]
        Mark --> Remark["STW Remark Phase"]
        Remark --> Clean["Concurrent Cleanup"]
    end

    App <-.-> Mark
    App -- "Pauses" --> Remark
    App <-.-> Clean
```

Sources:
- [runtime/gc_modron_startup/mmparseXXgc.cpp:522-542]()
- [runtime/gc_base/GCExtensions.cpp:219-242]()

### Class Unloading

OpenJ9 provides different class unloading strategies:

| Policy | Description |
|--------|-------------|
| `noclassgc` | Disable class unloading |
| `classgc` | Enable class unloading on class loader changes |
| `alwaysclassgc` | Always try to unload classes during global collection |

Sources:
- [runtime/gc_modron_startup/mmparse.cpp:90-104]()
- [runtime/gc_base/GCExtensions.hpp:121-143]()

### String Deduplication

OpenJ9 can deduplicate String objects to reduce memory usage:

```mermaid
flowchart TD
    Alloc["String Allocation"] --> Check["Check String Table"]
    Check --> |"Match found"| Reuse["Reuse existing String content"]
    Check --> |"No match"| Add["Add to String Table"]
```

Sources:
- [runtime/gc_base/GCExtensions.hpp:98-108]()
- [runtime/gc_base/GCExtensions.hpp:211-217]()

## Integration with JVM

The GC system integrates with other JVM components:

```mermaid
flowchart TD
    GC["Garbage Collection System"] <--> JIT["JIT Compiler\n(Barriers, Object Layout)"]
    GC <--> Thread["Thread Management\n(Stack Scanning)"]
    GC <--> ClassLoad["Class Loading/Unloading"]
    GC <--> JNI["JNI\n(Native References)"]
    GC <--> Monitor["Monitor System\n(Object Locking)"]
```

Sources:
- [runtime/gc_modron_startup/mminit.cpp:475-497]()
- [runtime/gc_base/GCExtensions.cpp:128-142]()

### Initialization Flow

The GC system is initialized through a series of steps:

```mermaid
sequenceDiagram
    participant JVM as Java VM
    participant GCExt as GC Extensions
    participant Config as Configuration
    participant Heap as Heap
    participant Collector as Global Collector
    
    JVM->>GCExt: initialize()
    GCExt->>GCExt: Parse command line options
    GCExt->>Config: Create configuration
    Config->>Heap: createHeap()
    Config->>Collector: createCollectors()
    Collector-->>Config: Return collector instance
    Heap-->>Config: Return heap instance
    Config-->>GCExt: Return configured components
    GCExt->>JVM: startup complete
```

Sources:
- [runtime/gc_modron_startup/mminit.cpp:307-544]()
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:78-107]()
- [runtime/gc_modron_startup/mminit.cpp:682-688]()

## Performance Tuning

The GC system can be tuned through various options:

| Category | Options |
|----------|---------|
| **Heap Size** | `-Xms` (initial heap), `-Xmx` (maximum heap) |
| **Nursery Size** | `-Xmn` (nursery size), `-Xmns` (min nursery), `-Xmnx` (max nursery) |
| **Collection Behavior** | `-Xgc:concurrentScavenge`, `-Xgc:dynamicBreadthFirstScanOrdering` |
| **Verbosity** | `-verbose:gc`, `-Xgc:verboseFormat=<format>` |

Sources:
- [runtime/gc_modron_startup/mmparse.cpp:59-71]()
- [runtime/gc_modron_startup/mmparseXgc.cpp:59-114]()
- [runtime/gc_modron_startup/mmparseXXgc.cpp:723-858]()

## Memory Management for Special Objects

OpenJ9 provides special handling for certain object types:

### Large Objects

For large objects, OpenJ9 may use:
- Direct allocation in tenured space
- Special large object area (LOA)
- Off-heap allocation for very large arrays

Sources:
- [runtime/gc_base/IndexableObjectAllocationModel.cpp:76-116]()
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:176-193]()

### Continuation Objects

OpenJ9 provides special treatment for continuation objects introduced in Java 19+:

```mermaid
flowchart TD
    ContinObj["Continuation Object"] --> State["State Management"]
    State --> Active["Active\n(Has Java Stack)"]
    State --> Inactive["Inactive\n(No Stack)"]
    Active --> PreemptScan["Scan during\npreemption points"]
```

Sources:
- [runtime/gc_base/GCExtensions.hpp:242-248]()
- [runtime/gc_base/GCExtensions.cpp:296-392]()

### Thread-Local Heaps (TLH)

OpenJ9 uses thread-local allocation buffers to improve allocation performance:

```mermaid
flowchart LR
    Thread["Java Thread"] --> TLH["Thread-Local Heap\n(Allocation Buffer)"]
    TLH --> |"Buffer full"| Request["Request new TLH"]
    Request --> NewTLH["New TLH from\nMemory Space"]
```

Sources:
- [runtime/gc_modron_startup/mmparseXgc.cpp:59-108]()

## Conclusion

The OpenJ9 Garbage Collection system offers a flexible and tunable approach to memory management, with multiple collection policies optimized for different workloads. The combination of generational collection, region-based memory management, and concurrent collection algorithms helps balance throughput, pause times, and memory footprint.

---

# Page: Object Model and Allocation

# Object Model and Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/compile/J9Compilation.cpp](runtime/compiler/compile/J9Compilation.cpp)
- [runtime/compiler/compile/J9Compilation.hpp](runtime/compiler/compile/J9Compilation.hpp)
- [runtime/compiler/env/J9ClassEnv.cpp](runtime/compiler/env/J9ClassEnv.cpp)
- [runtime/compiler/env/J9ClassEnv.hpp](runtime/compiler/env/J9ClassEnv.hpp)
- [runtime/compiler/env/J9ObjectModel.cpp](runtime/compiler/env/J9ObjectModel.cpp)
- [runtime/compiler/env/J9ObjectModel.hpp](runtime/compiler/env/J9ObjectModel.hpp)
- [runtime/compiler/optimizer/EscapeAnalysis.cpp](runtime/compiler/optimizer/EscapeAnalysis.cpp)
- [runtime/compiler/optimizer/EscapeAnalysis.hpp](runtime/compiler/optimizer/EscapeAnalysis.hpp)
- [runtime/compiler/optimizer/EscapeAnalysisTools.cpp](runtime/compiler/optimizer/EscapeAnalysisTools.cpp)
- [runtime/compiler/optimizer/EscapeAnalysisTools.hpp](runtime/compiler/optimizer/EscapeAnalysisTools.hpp)
- [runtime/compiler/optimizer/JitProfiler.cpp](runtime/compiler/optimizer/JitProfiler.cpp)
- [runtime/compiler/optimizer/MonitorElimination.cpp](runtime/compiler/optimizer/MonitorElimination.cpp)
- [runtime/compiler/optimizer/PostEscapeAnalysis.cpp](runtime/compiler/optimizer/PostEscapeAnalysis.cpp)
- [runtime/compiler/optimizer/PostEscapeAnalysis.hpp](runtime/compiler/optimizer/PostEscapeAnalysis.hpp)
- [runtime/compiler/optimizer/PreEscapeAnalysis.cpp](runtime/compiler/optimizer/PreEscapeAnalysis.cpp)
- [runtime/compiler/optimizer/PreEscapeAnalysis.hpp](runtime/compiler/optimizer/PreEscapeAnalysis.hpp)
- [runtime/gc_base/GCExtensions.cpp](runtime/gc_base/GCExtensions.cpp)
- [runtime/gc_base/GCExtensions.hpp](runtime/gc_base/GCExtensions.hpp)
- [runtime/gc_base/IndexableObjectAllocationModel.cpp](runtime/gc_base/IndexableObjectAllocationModel.cpp)
- [runtime/gc_base/IndexableObjectAllocationModel.hpp](runtime/gc_base/IndexableObjectAllocationModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModel.cpp](runtime/gc_glue_java/ArrayletObjectModel.cpp)
- [runtime/gc_glue_java/ArrayletObjectModel.hpp](runtime/gc_glue_java/ArrayletObjectModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.cpp](runtime/gc_glue_java/ArrayletObjectModelBase.cpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.hpp](runtime/gc_glue_java/ArrayletObjectModelBase.hpp)
- [runtime/gc_glue_java/ObjectModel.hpp](runtime/gc_glue_java/ObjectModel.hpp)
- [runtime/gc_glue_java/ObjectModelDelegate.cpp](runtime/gc_glue_java/ObjectModelDelegate.cpp)
- [runtime/gc_glue_java/ObjectModelDelegate.hpp](runtime/gc_glue_java/ObjectModelDelegate.hpp)
- [runtime/gc_modron_startup/mmhelpers.cpp](runtime/gc_modron_startup/mmhelpers.cpp)
- [runtime/gc_modron_startup/mminit.cpp](runtime/gc_modron_startup/mminit.cpp)
- [runtime/gc_modron_startup/mmparse.cpp](runtime/gc_modron_startup/mmparse.cpp)
- [runtime/gc_modron_startup/mmparse.h](runtime/gc_modron_startup/mmparse.h)
- [runtime/gc_modron_startup/mmparseXXgc.cpp](runtime/gc_modron_startup/mmparseXXgc.cpp)
- [runtime/gc_modron_startup/mmparseXgc.cpp](runtime/gc_modron_startup/mmparseXgc.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.cpp](runtime/gc_realtime/ConfigurationRealtime.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.hpp](runtime/gc_realtime/ConfigurationRealtime.hpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp)
- [runtime/gc_vlhgc/EnvironmentVLHGC.hpp](runtime/gc_vlhgc/EnvironmentVLHGC.hpp)
- [runtime/oti/j9argscan.h](runtime/oti/j9argscan.h)
- [runtime/util_core/j9argscan.c](runtime/util_core/j9argscan.c)

</details>



This page provides an in-depth explanation of the Eclipse OpenJ9 JVM object model and memory allocation mechanisms. It describes how Java objects are represented in memory, their layout, and how the JVM allocates and manages them during execution. This page focuses on the internal implementation details rather than the Java language memory model specification. For information about the Garbage Collection subsystem that reclaims unused memory, see [Garbage Collection](#4.1).

## 1. Object Model Overview

The OpenJ9 object model defines how Java objects are represented in memory. It establishes the memory layout, including the object header structure, field alignment, and special handling for different object types.

```mermaid
classDiagram
    class "J9Object" {
        +objectHeader
        +fields[]
    }
    
    class "ObjectHeader" {
        +class pointer
        +flags
        +monitor
        +hashcode (optional)
    }
    
    class "J9IndexableObject" {
        +objectHeader
        +size
        +arrayElements[]
        +dataAddress (optional)
    }
    
    "J9Object" *-- "ObjectHeader"
    "J9IndexableObject" --|> "J9Object"
```

The object model is implemented primarily through the following components:

- `ObjectModel` - Base implementation of object representation
- `J9ObjectModel` - J9-specific object model implementation
- `ArrayletObjectModel` - Specialized model for array objects
- `ObjectModelDelegate` - Provides delegation for object model operations

Sources: [runtime/gc_glue_java/ObjectModel.hpp]()), [runtime/compiler/env/J9ObjectModel.hpp]()), [runtime/gc_glue_java/ArrayletObjectModel.hpp]())

## 2. Basic Object Structure

### 2.1 Object Header

Every Java object in OpenJ9 has a header containing metadata about the object:

```mermaid
graph TD
    subgraph "Object in Memory"
    Header["Object Header"]
    Fields["Object Fields"]
    end
    
    Header --> Class["Class Pointer: Points to J9Class"]
    Header --> Flags["Flags: age, remembered, finalize, etc."]
    Header --> LockInfo["Lock/Monitor Information"]
    Header --> HashCode["HashCode (optional)"]
    
    Fields --> Field1["Field 1"]
    Fields --> Field2["Field 2"]
    Fields --> FieldN["Field N..."]
```

The object header typically includes:

1. **Class Pointer**: Points to the J9Class structure representing the object's class
2. **Flags**: Contains bits for GC age, lock state, and other status information
3. **Monitor**: For thread synchronization on this object
4. **Optional HashCode**: When hashCode() is called on an object, the result may be stored in the object header

The header size varies depending on whether compressed references are enabled and the platform bit-width (32 vs 64-bit).

Sources: [runtime/gc_glue_java/ObjectModel.hpp:65-105]()), [runtime/compiler/env/J9ObjectModel.cpp:56-76]())

### 2.2 Field Layout

Fields in an object follow the header and are laid out according to these rules:

1. Fields are aligned based on their type (4-byte or 8-byte alignment)
2. Reference fields (object pointers) may be compressed when compressed references are enabled
3. The total object size is padded to maintain required object alignment (typically 8 bytes)

```mermaid
graph LR
    subgraph "Object Layout"
    Header["Header"]
    References["Reference Fields"]
    Primitives["Primitive Fields"]
    Padding["Alignment Padding"]
    end
    
    class Header,References,Primitives,Padding box
```

Sources: [runtime/compiler/env/J9ObjectModel.cpp:80-100]()), [runtime/gc_glue_java/ObjectModel.hpp:140-160]())

## 3. Specialized Object Representations

### 3.1 Indexable Objects (Arrays)

Arrays are represented as indexable objects with special handling:

```mermaid
classDiagram
    class "J9IndexableObject" {
        +objectHeader
        +size: number of elements
        +elementType
        +arrayData or dataAddress
    }
    
    class "ContiguousArray" {
        +arrayElements[]: inline with header
    }
    
    class "DiscontiguousArray" {
        +dataAddress: pointer to array data
        +arrayletLeaves[]: data fragments
    }
    
    "ContiguousArray" --|> "J9IndexableObject"
    "DiscontiguousArray" --|> "J9IndexableObject"
```

Arrays have additional complexity in their layout with two main representation approaches:

1. **Contiguous arrays**: Array elements are stored contiguously in memory after the header
2. **Discontiguous arrays (Arraylets)**: Array data is split across multiple non-contiguous memory blocks

Sources: [runtime/gc_base/IndexableObjectAllocationModel.cpp:40-60]()), [runtime/gc_glue_java/ArrayletObjectModel.hpp:50-70]())

### 3.2 Arraylets

Arraylets are a specialized representation for arrays that allows them to be stored discontiguously in memory. This is particularly useful for large arrays that might not fit in a contiguous memory block.

```mermaid
graph TD
    subgraph "Arraylet Structure"
    Spine["Spine Object"]
    Leaf1["Leaf 1"]
    Leaf2["Leaf 2"]
    LeafN["Leaf N..."]
    end
    
    Spine --> Leaf1
    Spine --> Leaf2
    Spine --> LeafN
    
    class Spine,Leaf1,Leaf2,LeafN box
```

An arraylet consists of:

1. **Spine**: Contains the object header and pointers to leaf objects
2. **Leaves**: Fixed-size chunks that contain the actual array elements
3. **Data Address**: In hybrid arraylets, small arrays might use a contiguous representation

The arraylet leaf size is configurable and affects performance characteristics.

Sources: [runtime/gc_glue_java/ArrayletObjectModel.hpp:100-150]()), [runtime/gc_base/IndexableObjectAllocationModel.cpp:80-120]())

### 3.3 Compressed References

OpenJ9 supports compressed references to reduce memory usage on 64-bit platforms:

```mermaid
graph TD
    subgraph "Compressed References"
    FullPointer["64-bit Reference"]
    CompressedPointer["32-bit Compressed Reference"]
    HeapBase["Heap Base Address"]
    end
    
    CompressedPointer -- "Shift + Add HeapBase" --> FullPointer
    FullPointer -- "Subtract HeapBase + Shift" --> CompressedPointer
    
    class FullPointer,CompressedPointer,HeapBase box
```

When compressed references are enabled:

1. Object references use 32 bits instead of 64 bits
2. Addresses are compressed by subtracting a base address and shifting
3. Addresses are decompressed by shifting and adding the base address back

This significantly reduces memory usage but requires additional computation for pointer access.

Sources: [runtime/compiler/env/J9ObjectModel.cpp:110-130]()), [runtime/gc_base/GCExtensions.hpp:95-130]())

## 4. Object Allocation

### 4.1 Allocation Paths

OpenJ9 provides several allocation mechanisms depending on object characteristics and runtime conditions:

```mermaid
flowchart TD
    Start["Allocation Request"] --> EscapeAnalysis{"Escape\nAnalysis\nResult?"}
    
    EscapeAnalysis -- "Non-escaping\nsmall object" --> StackAlloc["Stack Allocation"]
    EscapeAnalysis -- "Escaping or\nlarge object" --> HeapAlloc{"Heap\nAllocation\nPath"}
    
    HeapAlloc -- "Small object" --> TLH["Thread Local\nHeap (TLH)"]
    HeapAlloc -- "Medium-sized\nobject" --> GlobalHeap["Global Heap\nAllocation"]
    HeapAlloc -- "Large object" --> LOA["Large Object\nArea (LOA)"]
    
    HeapAlloc -- "Array object" --> ArrayAlloc{"Array\nAllocation"}
    ArrayAlloc -- "Small array" --> Contiguous["Contiguous\nAllocation"]
    ArrayAlloc -- "Large array" --> Discontiguous["Discontiguous\nArraylet Allocation"]
    
    TLH --> Success["Return Object Reference"]
    GlobalHeap --> Success
    LOA --> Success
    Contiguous --> Success
    Discontiguous --> Success
    StackAlloc --> Success
```

The allocation path depends on:

1. **Object size**: Different paths for small, medium, and large objects
2. **Object type**: Special handling for arrays and other indexable objects
3. **Escape analysis results**: Objects might be stack-allocated if they don't escape their creating method
4. **GC configuration**: Affects where objects are allocated

Sources: [runtime/gc_base/IndexableObjectAllocationModel.cpp:40-80]()), [runtime/compiler/optimizer/EscapeAnalysis.cpp:95-130]())

### 4.2 Thread Local Heaps (TLH)

TLH is a fast allocation mechanism where each thread gets a chunk of memory for object allocation:

```mermaid
graph TD
    subgraph "TLH Allocation"
    Thread["Thread"]
    TLH["Thread Local Heap"]
    TLHAllocPointer["Allocation Pointer"]
    TLHEnd["TLH End"]
    end
    
    Thread --> TLH
    TLH --> TLHAllocPointer
    TLH --> TLHEnd
    
    TLHAllocPointer -- "Bump Pointer\nAllocation" --> NewObject["New Object"]
    
    class Thread,TLH,TLHAllocPointer,TLHEnd,NewObject box
```

TLH allocation is typically implemented as a simple "bump pointer" allocation:

1. Thread gets a chunk of memory from the global heap (the TLH)
2. Thread allocates objects by incrementing a pointer
3. When the TLH is exhausted, a new TLH is acquired

This approach reduces contention between threads during allocation.

Sources: [runtime/gc_base/GCExtensions.cpp:140-180]()), [runtime/gc_base/GCExtensions.hpp:110-130]())

### 4.3 Stack Allocation via Escape Analysis

OpenJ9 implements escape analysis to determine when objects can be allocated on the stack:

```mermaid
flowchart TD
    EA["Escape Analysis"] --> CheckEscape{"Object\nEscapes?"}
    
    CheckEscape -- "No" --> CheckSize{"Size\nCheck"}
    CheckEscape -- "Yes" --> HeapAlloc["Heap Allocation"]
    
    CheckSize -- "Small enough" --> StackAlloc["Stack Allocation"]
    CheckSize -- "Too large" --> HeapAlloc
    
    StackAlloc --> Remove["Remove Synchronization\n(if applicable)"]
    
    class EA,CheckEscape,CheckSize,StackAlloc,HeapAlloc,Remove box
```

An object can be stack-allocated when:

1. It doesn't escape its allocating method
2. Its size is below a threshold (MAX_SIZE_FOR_ONE_CONTIGUOUS_OBJECT)
3. It's not a special class like weak/soft reference, finalizable, etc.

Stack allocation provides performance benefits by avoiding GC overhead and improving cache locality.

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:230-270]()), [runtime/compiler/optimizer/EscapeAnalysis.cpp:600-650]())

## 5. Object Model Implementation

### 5.1 Class Hierarchy

The object model implementation follows this class hierarchy:

```mermaid
classDiagram
    class "OMR::ObjectModel" {
        +getObjectHeaderSizeInBytes()
        +getHeaderSize()
        +getObjectSize()
    }
    
    class "J9::ObjectModel" {
        +initialize()
        +compressObjectReferences()
        +getHashcodeOffset()
    }
    
    class "GC_ObjectModel" {
        +getObjectHeaderSizeInBytes()
        +getObjectSize()
        +adjustSizeInBytes()
    }
    
    class "GC_ArrayletObjectModel" {
        +getArraySpinePointer()
        +getArrayletLeafPointer()
        +getArrayletLeafIndex()
    }
    
    "OMR::ObjectModel" <|-- "J9::ObjectModel"
    "J9::ObjectModel" <|-- "GC_ObjectModel"
    "GC_ObjectModel" <|-- "GC_ArrayletObjectModel"
```

This hierarchy provides flexibility in handling different object representations while maintaining consistent interfaces.

Sources: [runtime/compiler/env/J9ObjectModel.hpp:20-40]()), [runtime/gc_glue_java/ObjectModel.hpp:20-50]()), [runtime/gc_glue_java/ArrayletObjectModel.hpp:42-60]())

### 5.2 Integration with Garbage Collection

The object model integrates with the garbage collection system through:

1. **Object Scanning**: GC needs to know object layout to find all references
2. **Object Movement**: During compaction, objects are moved while preserving their structure
3. **Reference Updating**: When objects move, references to them must be updated

The object model provides methods to compute offsets, sizes, and reference locations to facilitate GC operations.

Sources: [runtime/gc_base/GCExtensions.hpp:190-230]()), [runtime/gc_glue_java/ObjectModel.hpp:190-220]())

## 6. Special Allocation Techniques

### 6.1 Escape Analysis and Stack Allocation

Escape analysis identifies objects that don't "escape" their creating method or thread:

```mermaid
flowchart TD
    Start["Escape Analysis\nInitialization"] --> FindCandidates["Find Allocation\nCandidates"]
    FindCandidates --> CheckDefs["Check Defs\nand Uses"]
    CheckDefs --> CheckEscape["Determine if\nObjects Escape"]
    CheckEscape --> LocalAlloc{"Can be\nStack Allocated?"}
    
    LocalAlloc -- "Yes" --> Transform["Transform to\nStack Allocation"]
    LocalAlloc -- "No" --> NoChange["Keep Heap\nAllocation"]
    
    class Start,FindCandidates,CheckDefs,CheckEscape,LocalAlloc,Transform,NoChange box
```

The escape analysis algorithm:

1. Identifies allocation sites (new operations)
2. Tracks all uses of allocated objects
3. Determines if objects escape their method or thread
4. Transforms suitable allocations to stack allocations

Stack allocation has size limitations and restrictions on object types.

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:450-550]()), [runtime/compiler/optimizer/EscapeAnalysis.cpp:600-650]())

### 6.2 Synchronization Removal

For objects that don't escape thread context, synchronization operations can be eliminated:

```mermaid
graph TD
    subgraph "Lock Elision"
    EA["Escape Analysis"]
    LocalObj["Thread-Local Object"]
    SyncOps["Synchronization Operations"]
    end
    
    EA --> LocalObj
    LocalObj --> SyncOps
    SyncOps -- "Remove" --> NoSyncOps["No Synchronization\nNeeded"]
    
    class EA,LocalObj,SyncOps,NoSyncOps box
```

Lock elision removes unnecessary synchronization operations when:

1. The object is thread-local (doesn't escape its creating thread)
2. No other thread can access the object
3. No "side effects" depend on the synchronization

This optimization improves performance by reducing lock/unlock operations.

Sources: [runtime/compiler/optimizer/EscapeAnalysis.cpp:110-150]()), [runtime/compiler/optimizer/MonitorElimination.cpp:10-50]())

## 7. Configuration and Tuning

Several configuration options affect the object model and allocation behavior:

| Configuration Option | Description | Impact |
|----------------------|-------------|--------|
| Compressed References | Enable/disable reference compression | Reduces memory footprint on 64-bit platforms |
| Arraylet Leaf Size | Size of arraylet leaf objects | Affects memory fragmentation and access performance |
| TLH Size | Size of Thread Local Heap chunks | Balances allocation speed vs. memory usage |
| EA Stack Allocation Size | Maximum size for stack allocation | Controls which objects can be stack-allocated |
| Object Alignment | Alignment requirements for objects | Affects memory layout and access efficiency |

These options can be tuned via command-line parameters to optimize for different workloads.

Sources: [runtime/gc_modron_startup/mmparseXgc.cpp:230-270]()), [runtime/gc_base/GCExtensions.hpp:95-130]())

## 8. Summary

The OpenJ9 object model and allocation system provides flexible memory management with several key features:

1. **Efficient Object Representation**: Compact header design and field layout
2. **Specialized Array Handling**: Arraylets for large arrays
3. **Memory Optimization**: Compressed references for 64-bit platforms
4. **Allocation Performance**: Thread-local heaps for fast allocation
5. **Advanced Optimization**: Escape analysis for stack allocation and lock elision

These mechanisms work together to provide efficient memory usage and performance across a wide range of Java applications.

Sources: [runtime/compiler/env/J9ObjectModel.cpp]()), [runtime/gc_glue_java/ObjectModel.hpp]()), [runtime/gc_base/IndexableObjectAllocationModel.cpp]()), [runtime/compiler/optimizer/EscapeAnalysis.cpp]())

---

# Page: Java Runtime Library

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

# Page: Core Classes Implementation

# Core Classes Implementation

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
- [runtime/include/vendor_version.h](runtime/include/vendor_version.h)
- [runtime/jcl/common/java_lang_Class.cpp](runtime/jcl/common/java_lang_Class.cpp)
- [runtime/jcl/common/sun_misc_Unsafe.cpp](runtime/jcl/common/sun_misc_Unsafe.cpp)
- [runtime/jcl/common/system.c](runtime/jcl/common/system.c)
- [runtime/jcl/common/vm_scar.c](runtime/jcl/common/vm_scar.c)
- [runtime/jcl/uma/se11_exports.xml](runtime/jcl/uma/se11_exports.xml)
- [runtime/jcl/uma/sun_misc_Unsafe_exports.xml](runtime/jcl/uma/sun_misc_Unsafe_exports.xml)
- [runtime/util/vmargs.c](runtime/util/vmargs.c)
- [runtime/vm/lookupmethod.c](runtime/vm/lookupmethod.c)
- [runtime/vm/visible.c](runtime/vm/visible.c)
- [runtime/vm/vmprops.c](runtime/vm/vmprops.c)
- [test/functional/Java8andUp/src/org/openj9/test/vmArguments/VmArgumentTests.java](test/functional/Java8andUp/src/org/openj9/test/vmArguments/VmArgumentTests.java)
- [test/functional/TestUtilities/src/org/openj9/test/util/HelloWorld.java](test/functional/TestUtilities/src/org/openj9/test/util/HelloWorld.java)

</details>



This document details the implementation of essential Java core classes in Eclipse OpenJ9 JVM. It focuses specifically on the foundational classes in the `java.lang` package and related classes that provide core Java runtime functionality. For information about the Method Handles implementation, see [Method Handles and Invocation](#5.2).

## Core Classes Overview

The core classes in OpenJ9 form the foundation of the Java runtime environment. These classes provide essential functionality that Java applications rely on, including runtime type representation, class loading, system resource access, and method invocation mechanisms.

```mermaid
classDiagram
    direction TB
    
    class "java.lang.Class" {
        +Type type
        +ClassLoader classLoader
        +Module module
        +getField()
        +getMethods()
        +forName()
    }
    
    class "java.lang.System" {
        +PrintStream out
        +PrintStream err
        +InputStream in
        +getProperty()
        +arraycopy()
        +currentTimeMillis()
    }
    
    class "java.lang.ClassLoader" {
        +ClassLoader parent
        +loadClass()
        +defineClass()
        +findResource()
    }
    
    class "java.lang.invoke.MethodHandle" {
        +MethodType type
        +invokeExact()
        +invoke()
        +asType()
    }
    
    class "java.lang.invoke.MethodType" {
        +Class<?> returnType
        +Class<?>[] parameterTypes
        +methodType()
        +appendParameterTypes()
    }
    
    class "jdk.internal.misc.Unsafe" {
        +allocateMemory()
        +getObjectVolatile()
        +compareAndSwapObject()
    }
    
    "java.lang.Class" <-- "java.lang.ClassLoader" : loads
    "java.lang.invoke.MethodHandle" --> "java.lang.invoke.MethodType" : references
    "java.lang.System" --> "java.lang.Class" : uses
    "java.lang.invoke.MethodHandle" ..> "jdk.internal.misc.Unsafe" : sometimes uses
    "java.lang.Class" ..> "jdk.internal.misc.Unsafe" : sometimes uses
```

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/Class.java), [jcl/src/java.base/share/classes/java/lang/System.java](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/System.java), [jcl/src/java.base/share/classes/java/lang/ClassLoader.java](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/ClassLoader.java), [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java), [jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java)

## Native Interface Bridge

Core Java classes rely heavily on native methods to interact with the VM. The JNI (Java Native Interface) bridge connects Java methods to their C/C++ implementations in the OpenJ9 codebase. This architecture is vital for enabling Java code to access low-level system resources and VM functionality.

```mermaid
flowchart LR
    subgraph "Java Layer"
        JClass["java.lang.Class"]
        JSystem["java.lang.System"]
        JClassLoader["java.lang.ClassLoader"]
        JMethodHandle["java.lang.invoke.MethodHandle"]
    end
    
    subgraph "JNI Bridge"
        JNI["JNI Native Methods"]
    end
    
    subgraph "C/C++ Implementation"
        ClassCPP["java_lang_Class.cpp"]
        SystemC["system.c"]
        UnsafeCPP["sun_misc_Unsafe.cpp"]
        VMProps["vmprops.c"]
        VMLookup["lookupmethod.c"]
    end
    
    JClass --> JNI
    JSystem --> JNI
    JClassLoader --> JNI
    JMethodHandle --> JNI
    
    JNI --> ClassCPP
    JNI --> SystemC
    JNI --> UnsafeCPP
    JNI --> VMProps
    JNI --> VMLookup
    
    subgraph "VM Services"
        GC["Garbage Collection"]
        ClassLoading["Class Loading"]
        JIT["JIT Compilation"]
        ThreadMgmt["Thread Management"]
    end
    
    ClassCPP --> ClassLoading
    SystemC --> GC
    UnsafeCPP --> ThreadMgmt
    VMLookup --> JIT
```

Sources: [runtime/jcl/common/java_lang_Class.cpp](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/java_lang_Class.cpp), [runtime/jcl/common/system.c](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/system.c), [runtime/jcl/common/sun_misc_Unsafe.cpp](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/sun_misc_Unsafe.cpp), [runtime/vm/vmprops.c](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/vmprops.c)

## Java.lang.Class Implementation

`java.lang.Class` is a foundational class that represents class metadata in Java. In OpenJ9, this class provides a Java-level interface to the VM's internal class structures, particularly the `J9Class` native structure.

### Key Functionality and Implementation

1. **Class Structure**: The `Class` object serves as a wrapper around the native VM representation of a class. It contains fields like `vmRef` which is a handle to the native `J9Class` structure.

2. **Reflection Services**: The class provides methods for reflective access to class members (fields, methods, constructors) with appropriate security checks.

3. **Class Loading**: Implementations of the `forName` family of methods that interact with the ClassLoader system to load new classes.

4. **Access Control**: Methods for checking visibility and access permissions for class members across packages and modules.

5. **Annotation Support**: Facilities to read and process annotations on classes, interfaces, and class members.

### Caching Optimization

OpenJ9's implementation of `java.lang.Class` makes extensive use of caching to improve performance:

```mermaid
flowchart TD
    Class["java.lang.Class"] --> ClassCache["Reflection Caches"]
    ClassCache --> ConstructorCache["Constructor Cache"]
    ClassCache --> MethodCache["Method Cache"]
    ClassCache --> FieldCache["Field Cache"]
    ClassCache --> AnnotationCache["Annotation Cache"]
    
    User["Application Code"] --> |"reflective access"| Class
    Class --> |"cache hit"| CachedResult["Cached Result"]
    Class --> |"cache miss"| VMAccess["VM Metadata Access"]
    VMAccess --> J9Class["Native J9Class Structure"]
    VMAccess --> |"compute & cache"| CachedResult
```

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java:191-254](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/Class.java)

### Class Loading Process

The class loading process begins with methods like `Class.forName()`, which delegates to native methods that interact with the VM's class loading subsystem:

```mermaid
sequenceDiagram
    participant App as Application
    participant ClassClass as java.lang.Class
    participant JNI as JNI Bridge
    participant VM as OpenJ9 VM
    participant ClassLoader as ClassLoader
    
    App->>ClassClass: forName(className)
    ClassClass->>JNI: forNameImpl(className, initialize, classLoader)
    JNI->>VM: findClassInClassloaderChain
    VM->>ClassLoader: loadClass(className)
    ClassLoader->>VM: defineClass()
    VM->>VM: initializeClass()
    VM-->>JNI: J9Class reference
    JNI-->>ClassClass: Class object
    ClassClass-->>App: Class object
```

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java:401-569](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/Class.java), [runtime/jcl/common/java_lang_Class.cpp:68-85](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/java_lang_Class.cpp)

## Java.lang.System Implementation

`java.lang.System` provides system-wide resources and operations, including standard I/O, system properties, and low-level operations like array copying.

### Initialization Flow

System initialization in OpenJ9 follows a multi-stage process:

```mermaid
flowchart TD
    Init["VM Initialization"] --> StaticInit["System static{} block"]
    StaticInit --> GetSysProp["getSysPropBeforePropertiesInitialized()"]
    StaticInit --> InitEncoding["Initialize encodings"]
    GetSysProp --> PlatformEnc["platform.encoding"]
    GetSysProp --> FileEnc["file.encoding"]
    GetSysProp --> OSEnc["os.encoding"]
    
    StaticInit --> AfterClinit["afterClinitInitialization()"]
    AfterClinit --> VMaccess["Set up VM access"]
    AfterClinit --> InitProps["Initialize system properties"]
    AfterClinit --> InitStdIO["Initialize standard I/O"]
    
    InitStdIO --> SetOut["setOut()"]
    InitStdIO --> SetErr["setErr()"]
    InitStdIO --> SetIn["setIn()"]
    
    AfterClinit --> CompleteInit["completeInitialization()"]
    CompleteInit --> Terminator["Terminator.setup()"]
    CompleteInit --> JFRInit["Initialize JFR if supported"]
```

Sources: [jcl/src/java.base/share/classes/java/lang/System.java:180-529](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/System.java), [runtime/jcl/common/system.c:54-146](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/system.c)

### System Properties

System properties provide configuration information to the JVM and applications. OpenJ9 initializes system properties from various sources:

1. **Platform-Dependent Properties**: Properties like `os.version`, `file.encoding`, and `os.encoding` are determined at VM startup.

2. **Command-Line Properties**: Properties specified with `-D` options on the command line.

3. **VM-Generated Properties**: Properties that reflect the VM's configuration, version, etc.

The initialization of some properties occurs very early to ensure they're available before the full properties system is ready:

```java
// In System.java static block
platformEncoding = getSysPropBeforePropertiesInitialized(sysPropID_PlatformEncoding);
String definedOSEncoding = getSysPropBeforePropertiesInitialized(sysPropID_OSEncoding);
String definedFileEncoding = getSysPropBeforePropertiesInitialized(sysPropID_FileEncoding);
```

Sources: [jcl/src/java.base/share/classes/java/lang/System.java:180-211](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/System.java), [runtime/vm/vmprops.c:63-121](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/vmprops.c)

## Java.lang.ClassLoader Implementation

The `ClassLoader` class is responsible for loading class definitions into the JVM. OpenJ9's implementation includes special features for parallelism, caching, and security.

### ClassLoader Hierarchy

```mermaid
classDiagram
    direction TB
    
    ClassLoader <|-- BootstrapClassLoader : implements
    ClassLoader <|-- PlatformClassLoader : implements
    ClassLoader <|-- AppClassLoader : implements
    ClassLoader <|-- UserClassLoader : implements
    
    class ClassLoader {
        +ClassLoader parent
        +loadClass()
        +defineClass()
        +findResource()
    }
    
    class BootstrapClassLoader {
        -loadBootstrap()
    }
    
    class PlatformClassLoader {
        -extensionSearchPath
    }
    
    class AppClassLoader {
        -applicationClassPath
    }
    
    class UserClassLoader {
        -customSearchPath
    }
    
    UserClassLoader --> AppClassLoader : parent
    AppClassLoader --> PlatformClassLoader : parent
    PlatformClassLoader --> BootstrapClassLoader : parent
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:89-164](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/ClassLoader.java)

### Class Loading Phases

The class loading process in OpenJ9 involves several steps:

```mermaid
flowchart TD
    LoadClass["loadClass()"] --> FindLoaded["findLoadedClass()"]
    FindLoaded -->|"class found"| ReturnClass["Return Class"]
    FindLoaded -->|"class not found"| ParentLoad["parent.loadClass()"]
    
    ParentLoad -->|"class found"| ReturnClass
    ParentLoad -->|"class not found"| FindClass["findClass()"]
    
    FindClass --> FindInJar["Find class in JARs"]
    FindInJar -->|"bytes found"| DefineClass["defineClass()"]
    FindInJar -->|"not found"| ThrowException["Throw ClassNotFoundException"]
    
    DefineClass --> NativeDefine["Native defineClassInternal()"]
    NativeDefine --> ClassVerify["Verify class bytecode"]
    ClassVerify --> Link["Link class"]
    Link --> CreateJ9Class["Create J9Class structure"]
    CreateJ9Class --> InitializeClass["Initialize static fields"]
    InitializeClass --> ReturnClass
```

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:323-377](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/ClassLoader.java)

### Parallel Capable ClassLoaders

OpenJ9 includes support for parallel-capable ClassLoaders that can load classes concurrently:

```java
// Register a ClassLoader as parallel-capable
static boolean registerAsParallelCapable() {
    // Sets a flag allowing concurrent class definition
    Class<?> caller = getCallerClass();
    parallelCapableCollection.put(caller, Boolean.TRUE);
    return true;
}
```

This enables multiple threads to define classes using the same ClassLoader instance without synchronization issues.

Sources: [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:167-169](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/ClassLoader.java)

## Unsafe and Low-Level Access

The `Unsafe` class (`sun.misc.Unsafe` in Java 8 and `jdk.internal.misc.Unsafe` in Java 9+) provides low-level operations that bypass normal Java memory safety and security restrictions.

### Memory and Object Operations

```mermaid
classDiagram
    direction TB
    
    class "Unsafe" {
        +long allocateMemory(long bytes)
        +void freeMemory(long address)
        +long objectFieldOffset(Field field)
        +Object getObject(Object o, long offset)
        +void putObject(Object o, long offset, Object x)
        +compareAndSwapObject()
        +getAndAddInt()
    }
    
    class "Memory Layout" {
        +Object Header
        +Reference Fields
        +Primitive Fields
    }
    
    class "Atomic Operations" {
        +CAS (Compare-And-Swap)
        +Volatile Read/Write
        +Memory Barriers
    }
    
    Unsafe --> "Memory Layout" : accesses
    Unsafe --> "Atomic Operations" : performs
```

Sources: [jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java:129-184](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/jdk/internal/misc/Unsafe.java), [runtime/jcl/common/sun_misc_Unsafe.cpp:119-135](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/sun_misc_Unsafe.cpp)

### Native Integration

The Unsafe implementation relies on native methods to interact directly with memory and VM operations. These methods are primarily implemented in `sun_misc_Unsafe.cpp` and expose VM capabilities like:

1. Direct memory allocation and manipulation
2. Atomic operations for concurrent programming
3. Object field access bypassing normal Java access control
4. Methods for creating classes and objects without constructors
5. Direct thread management operations

Sources: [runtime/jcl/common/sun_misc_Unsafe.cpp:48-85](https://github.com/eclipse-openj9/openj9/blob/master/runtime/jcl/common/sun_misc_Unsafe.cpp)

## Method Invocation Bridge

OpenJ9 includes specialized mechanisms for method invocation that bridge between Java and native code.

### Method Handle Implementation

Method Handles provide a lightweight, strongly-typed mechanism for method invocation. The key components include:

```mermaid
flowchart TD
    MethodHandle["MethodHandle"] --> MethodType["MethodType"]
    MethodHandle --> Lookup["MethodHandles.Lookup"]
    
    MethodHandle --> InvokeExact["invokeExact()"]
    MethodHandle --> Invoke["invoke()"]
    
    InvokeExact --> JNIBridge["JNI Bridge"]
    Invoke --> JNIBridge
    
    JNIBridge --> VMLookup["lookupmethod.c"]
    JNIBridge --> VMVisible["visible.c"]
    
    VMLookup --> JITCompile["JIT Compilation"]
    VMVisible --> AccessCheck["Access Checking"]
    
    MethodHandle --> Transformations["Method Handle Transformations"]
    Transformations --> AsType["asType()"]
    Transformations --> AsVarargsCollector["asVarargsCollector()"]
    Transformations --> BindTo["bindTo()"]
```

Sources: [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java:93-176](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java), [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandles.java:113-195](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/invoke/MethodHandles.java)

### VM Access Bridge

To provide a secure bridge between Java and VM facilities, OpenJ9 implements the `Access` class which implements the standard `JavaLangAccess` interface used internally by the JDK:

```java
// Implementation of JavaLangAccess for OpenJ9
final class Access implements JavaLangAccess {
    // Provides privileged access to classes from outside java.lang package
    
    // Access to Class internals
    public AnnotationType getAnnotationType(java.lang.Class<?> arg0) { 
        return arg0.getAnnotationType(); 
    }
    
    // Access to native constant pool
    public native ConstantPool getConstantPool(java.lang.Class<?> arg0);
    
    // Other access methods for internal JDK use
    // ...
}
```

Sources: [jcl/src/java.base/share/classes/java/lang/Access.java:98-162](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/Access.java)

## Security Considerations

Core classes implement various security mechanisms to ensure proper access control:

### Access Control

Access checking occurs in multiple layers:

1. **Java-Level Access Control**: Methods like `Class.checkMemberAccess()` verify access privileges according to Java's visibility rules.

2. **VM-Level Access Control**: Native implementations in `visible.c` enforce access control when accessing class members.

3. **SecurityManager Integration**: Many core methods check with the SecurityManager before permitting privileged operations.

```mermaid
flowchart TD
    AccessRequest["Member Access Request"] --> JavaCheck["Java-Level Check"]
    JavaCheck --> CheckSecurity["Security Manager Check"]
    CheckSecurity --> VMCheck["VM-Level Check"]
    
    JavaCheck -->|"Check Failed"| Exception["SecurityException"]
    CheckSecurity -->|"Check Failed"| Exception
    VMCheck -->|"Check Failed"| Exception
    
    VMCheck -->|"Check Passed"| AccessGranted["Access Granted"]
    
    subgraph "Java Layer"
        JavaCheck
        CheckSecurity
    end
    
    subgraph "Native Layer"
        VMCheck
    end
```

Sources: [jcl/src/java.base/share/classes/java/lang/Class.java:329-374](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/Class.java), [runtime/vm/visible.c:22-28](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/visible.c)

## Core Class Interdependencies

Core classes in OpenJ9 have complex interdependencies, which require careful initialization and management:

```mermaid
flowchart TB
    subgraph "Bootstrapping Phase"
        VMStart["VM Startup"]
        CreateBootLoader["Create Bootstrap ClassLoader"]
        InitializeSystem["Initialize System"]
        LoadCoreClasses["Load Core Classes"]
    end
    
    subgraph "Core Classes"
        direction LR
        Class["java.lang.Class"]
        Object["java.lang.Object"]
        String["java.lang.String"]
        System["java.lang.System"]
        Thread["java.lang.Thread"]
        ClassLoader["java.lang.ClassLoader"]
    end
    
    subgraph "Runtime Support"
        MethodType["MethodType"]
        MethodHandle["MethodHandle"]
        Unsafe["Unsafe"]
        Access["Access Bridge"]
    end
    
    VMStart --> CreateBootLoader
    CreateBootLoader --> LoadCoreClasses
    LoadCoreClasses --> Object
    LoadCoreClasses --> Class
    LoadCoreClasses --> String
    LoadCoreClasses --> Thread
    LoadCoreClasses --> System
    LoadCoreClasses --> ClassLoader
    
    Object --> Class
    Class --> ClassLoader
    ClassLoader --> System
    System --> String
    System --> InitializeSystem
    
    Class --> Unsafe
    Class --> MethodType
    MethodType --> MethodHandle
    System --> Access
```

Sources: [jcl/src/java.base/share/classes/java/lang/System.java:354-376](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/System.java), [jcl/src/java.base/share/classes/java/lang/ClassLoader.java:187-236](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/ClassLoader.java)

## Error Handling and Internationalization

OpenJ9 implements unified error handling across core classes with internationalized error messages:

### Message Handling

The core classes use a centralized mechanism for error message management:

```java
// Example from core class error handling
throw new IllegalArgumentException(com.ibm.oti.util.Msg.getString("K0553", "\"flags\""));
```

Error messages are stored in `ExternalMessages-MasterIndex.properties` and accessed via the `Msg` utility class.

Sources: [jcl/src/java.base/share/classes/com/ibm/oti/util/ExternalMessages-MasterIndex.properties:36-108](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/com/ibm/oti/util/ExternalMessages-MasterIndex.properties)

## Performance Optimizations

Several performance optimizations are implemented in the core classes:

1. **Reflection Caching**: Methods, constructors, and fields are cached to avoid repeated lookups.

2. **Lazy Initialization**: Many structures are initialized only when first needed.

3. **Custom JIT Thunks**: Method handles use specialized JIT-compiled thunks for frequent invocation patterns.

4. **Specialized Native Methods**: Performance-critical operations use specialized native implementations.

```java
// Example of performance optimization with invocation counting in MethodHandle
final void doCustomizationLogic() {
    if (++invocationCount > CUSTOM_THUNK_INVOCATION_COUNT) {
        requestCustomThunk();
        invocationCount = DONT_CHECK_FOR_A_WHILE_COUNT;
    }
}
```

Sources: [jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java:148-168](https://github.com/eclipse-openj9/openj9/blob/master/jcl/src/java.base/share/classes/java/lang/invoke/MethodHandle.java)

## Conclusion

The core classes in OpenJ9 provide the fundamental runtime services that Java applications depend on. Their implementation balances several requirements:

1. Java language specification compliance
2. Performance optimization
3. Security enforcement
4. Platform abstraction
5. VM integration

Through careful native integration, caching strategies, and lazy initialization, these classes deliver the expected Java functionality while enabling OpenJ9-specific optimizations.

---

# Page: Method Handles and Invocation

# Method Handles and Invocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/bcutil/ConstantPoolMap.cpp](runtime/bcutil/ConstantPoolMap.cpp)
- [runtime/bcutil/ConstantPoolMap.hpp](runtime/bcutil/ConstantPoolMap.hpp)
- [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp](runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp)
- [runtime/jcl/common/reflecthelp.c](runtime/jcl/common/reflecthelp.c)
- [runtime/jcl/uma/java_dyn_methodhandle_exports.xml](runtime/jcl/uma/java_dyn_methodhandle_exports.xml)
- [runtime/jcl/uma/java_dyn_methodhandle_objects.xml](runtime/jcl/uma/java_dyn_methodhandle_objects.xml)
- [runtime/jcl/uma/java_lang_invoke_MethodHandleNatives_exports.xml](runtime/jcl/uma/java_lang_invoke_MethodHandleNatives_exports.xml)
- [runtime/jcl/uma/se15_exports.xml](runtime/jcl/uma/se15_exports.xml)
- [runtime/jcl/uma/se7_objects.xml](runtime/jcl/uma/se7_objects.xml)
- [runtime/jcl/uma/se829_exports.xml](runtime/jcl/uma/se829_exports.xml)
- [runtime/jvmti/jvmtiClass.c](runtime/jvmti/jvmtiClass.c)
- [runtime/oti/util_api.h](runtime/oti/util_api.h)
- [runtime/util/hshelp.c](runtime/util/hshelp.c)
- [runtime/util/optinfo.c](runtime/util/optinfo.c)

</details>



This document provides a technical overview of method handles and invocation mechanisms in Eclipse OpenJ9. Method handles provide a low-level, type-safe mechanism for dynamic method invocation that serves as the foundation for language features like lambdas, default methods, and dynamic language support via invokedynamic.

For information about the Java Runtime Library in general, see [Java Runtime Library Overview](#5).

## Core Components

The method handle system consists of several interrelated components that work together to provide dynamic method invocation capabilities:

```mermaid
classDiagram
    class MethodHandle {
        +invokeExact()
        +invoke()
        +type: MethodType
    }
    
    class MemberName {
        +flags: int
        +name: String
        +type: Object
        +clazz: Class
        +vmindex: long
        +vmtarget: long
    }
    
    class MethodType {
        +rtype: Class
        +ptypes: Class[]
        +methodDescriptor(): String
    }
    
    class CallSite {
        +getTarget(): MethodHandle
        +setTarget(MethodHandle)
        -target: MethodHandle
    }
    
    MethodHandle --> MemberName : "references"
    MethodHandle --> MethodType : "has type"
    CallSite --> MethodHandle : "target"
    
    class MutableCallSite {
        +setTarget(MethodHandle)
    }
    
    MutableCallSite --|> CallSite
```

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:42-77](), [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:177-289]()

### MethodHandle

A `MethodHandle` is a typed, directly executable reference to a method, constructor, or field access. It provides a way to invoke methods dynamically while maintaining type safety. The key methods include:

- `invokeExact`: Invokes the method handle with exactly matching argument types
- `invoke`: Invokes the method handle with automatically converted argument types

### MemberName

A `MemberName` is an internal representation of a field or method reference in the VM. It contains the metadata needed to locate and invoke a method or access a field:

| Field | Description |
|-------|-------------|
| flags | Indicates member type (method, field, constructor) and access modifiers |
| name | Member name |
| type | Method type or field type |
| clazz | Declaring class |
| vmindex | VM-specific index (method table index for virtual methods) |
| vmtarget | VM-specific target (pointer to J9Method) |

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:106-157]()

### MethodType

`MethodType` represents the type signature of a method, including parameter types and return type. It's used to ensure type safety during method handle invocation.

### CallSite

A `CallSite` holds a `MethodHandle` that can be used as a function pointer, allowing for dynamic method dispatch. The target of a call site can be:

- Fixed (ConstantCallSite)
- Mutable (MutableCallSite)
- Volatile (VolatileCallSite)

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:796-843]()

## Method Handle Resolution and Creation

The process of creating and resolving method handles involves several steps:

```mermaid
flowchart TD
    A["Request MethodHandle"] --> B["Create MemberName"]
    B --> C["Initialize MemberName\n(fields, flags, etc)"]
    C --> D["Add to class member list"]
    D --> E["Set vmindex/vmtarget"]
    E --> F["Create MethodHandle"]
    
    subgraph "MemberName Initialization"
    G["From Field"] --> G1["Set field metadata"]
    H["From Method"] --> H1["Set method metadata"]
    I["From Constructor"] --> I1["Set constructor metadata"]
    end
    
    C --- G
    C --- H
    C --- I
```

1. **Member Initialization**: A `MemberName` object is created and initialized with information about the target member (method, field, or constructor).

2. **VM Metadata Setting**: The VM sets `vmindex` and `vmtarget` fields to point to the actual VM method/field representations.

3. **Member Tracking**: The VM maintains lists of `MemberName` objects for each class to handle class redefinition events.

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:176-289](), [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:104-157]()

### Polymorphic Method Detection

OpenJ9 identifies polymorphic methods with special handling:

```java
// Method names identified as polymorphic in MethodHandle class
"invoke"
"invokeBasic"
"linkToVirtual"
"linkToStatic"
"linkToSpecial"
"linkToInterface"
"linkToNative"
```

These methods have special bytecode handling for dynamic invocation.

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:64-84]()

## Method Handle Invocation

Method handle invocation follows a specialized path through the VM:

```mermaid
sequenceDiagram
    participant Caller
    participant MH as "MethodHandle"
    participant VM as "OpenJ9 VM"
    participant Target as "Target Method"
    
    Caller->>MH: invokeExact(args)
    MH->>VM: Process polymorphic signature
    VM->>VM: Check signature matching
    VM->>Target: Direct invocation via vmtarget
    Target->>VM: Return result
    VM->>MH: Process result
    MH->>Caller: Return result
```

The invocation process involves:

1. **Dispatch**: The VM identifies the invocation as a method handle call
2. **Type Checking**: For `invokeExact`, exact type matching is enforced
3. **Linking**: The VM links the call to the target method via `vmtarget`
4. **Execution**: The target method is executed with the provided arguments
5. **Result Handling**: The result is returned to the caller

Sources: [runtime/jcl/common/reflecthelp.c:213-234](), [runtime/jcl/uma/se829_exports.xml:39-40]()

### Invocation Types

Method handles support different invocation styles based on how they resolve against the target method:

| Type | Description |
|------|-------------|
| Virtual | Regular virtual dispatch based on receiver's actual type |
| Static | Direct invocation of static methods |
| Special | Non-virtual invocation of instance methods |
| Interface | Invocation of methods defined in interfaces |
| Constructor | Invocation that creates a new instance |

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:246-269]()

## CallSite Management

Call sites provide an indirection layer for method handle invocation:

```mermaid
flowchart TD
    A["Create CallSite"] --> B["Set initial target"]
    B --> C["Use in invocation"]
    C --> D["JIT compiles call"]
    
    E["Change target"] --> F["Update target reference"]
    F --> G["Is MutableCallSite?"]
    G -->|"Yes"| H["Invalidate JIT assumptions"]
    G -->|"No"| I["No JIT invalidation"]
    
    J["Is volatile?"] --> K["Memory barriers\nfor visibility"]
```

Key aspects of call site management:

1. **Creation**: Call sites are created with an initial target method handle
2. **Target Setting**: The target of mutable call sites can be changed
3. **JIT Integration**: When a mutable call site's target changes, related JIT assumptions must be invalidated
4. **Memory Visibility**: Volatile call sites use proper memory barriers for thread visibility

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:796-843]()

## Implementation of invokedynamic

The `invokedynamic` bytecode provides the foundation for dynamic language support. It works closely with method handles and call sites:

```mermaid
flowchart TD
    A["invokedynamic bytecode"] --> B["First execution?"]
    B -->|"Yes"| C["Run bootstrap method"]
    C --> D["Create CallSite"]
    D --> E["Cache CallSite"]
    E --> F["Get target MethodHandle"]
    B -->|"No"| F
    F --> G["Invoke target"]
```

The process involves:

1. **Bootstrap**: On first execution, the bootstrap method is invoked
2. **Call Site Creation**: The bootstrap method creates and returns a CallSite
3. **Caching**: The VM caches the CallSite for future invocations
4. **Invocation**: Subsequent executions use the CallSite's target MethodHandle

Sources: [runtime/bcutil/ConstantPoolMap.cpp:548-669](), [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:762-771]()

## Class Redefinition Handling

When classes are redefined (e.g., during debugging or hot code replacement), method handles need special handling:

1. **Member Tracking**: Each class maintains a list of associated MemberName objects
2. **Pruning**: Unreferenced MemberName objects are removed when needed via `markClassForMemberNamePruning`
3. **Updates**: During class redefinition, MemberName objects are updated to point to new methods/fields

Sources: [runtime/jcl/common/java_lang_invoke_MethodHandleNatives.cpp:105-157](), [runtime/jcl/uma/java_lang_invoke_MethodHandleNatives_exports.xml:43]()

## Internal VM Representation

The VM maintains special data structures to support method handles:

```mermaid
classDiagram
    class J9Class {
        +memberNames: J9MemberNameListNode*
        +classFlags: U32
    }
    
    class J9MemberNameListNode {
        +memberName: jobject
        +next: J9MemberNameListNode*
    }
    
    class J9Method {
        +bytecodes: U8*
        +methodFlags: U32
    }
    
    class J9JNIMethodID {
        +method: J9Method*
        +vTableIndex: UDATA
    }
    
    J9Class --> J9MemberNameListNode : "references"
    J9JNIMethodID --> J9Method : "references"
```

These data structures support:

1. **Method Handle Representation**: VM-level data structures for method handle components
2. **Efficient Invocation**: Direct access to methods via VM pointers
3. **Reflection Integration**: Connection with the reflection API via JNI IDs

Sources: [runtime/util/hshelp.c:336-430](), [runtime/jvmti/jvmtiClass.c:597-664]()

## Summary

Method Handles and invocation in OpenJ9 provide a powerful mechanism for dynamic method invocation with type safety. They serve as the foundation for modern Java language features and offer efficient dispatch for dynamic languages. The implementation features:

1. A clean separation between handle types and invocation mechanisms
2. Integration with the JIT compiler for optimized performance
3. Support for class redefinition and hot code replacement
4. Specialized handling for polymorphic signature methods
5. Efficient VM representation for fast execution

This architecture enables both flexibility for dynamic language support and performance for production applications while maintaining type safety guarantees.

---

# Page: Diagnostics and Monitoring

# Diagnostics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debugtools/DDR_VM/data/superset-constants.dat](debugtools/DDR_VM/data/superset-constants.dat)
- [doc/diagnostics/VMState.md](doc/diagnostics/VMState.md)
- [jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/format/ProcessorSection.java](jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/format/ProcessorSection.java)
- [jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/trace/format/api/ProcessorSection.java](jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/trace/format/api/ProcessorSection.java)
- [runtime/cfdumper/romdump.c](runtime/cfdumper/romdump.c)
- [runtime/codert_vm/CodertVMHelpers.cpp](runtime/codert_vm/CodertVMHelpers.cpp)
- [runtime/codert_vm/decomp.cpp](runtime/codert_vm/decomp.cpp)
- [runtime/codert_vm/jswalk.c](runtime/codert_vm/jswalk.c)
- [runtime/compiler/runtime/MethodMetaData.c](runtime/compiler/runtime/MethodMetaData.c)
- [runtime/compiler/runtime/MethodMetaData.h](runtime/compiler/runtime/MethodMetaData.h)
- [runtime/exelib/common/libargs.c](runtime/exelib/common/libargs.c)
- [runtime/jit_vm/cthelpers.cpp](runtime/jit_vm/cthelpers.cpp)
- [runtime/oti/j9arch.h](runtime/oti/j9arch.h)
- [runtime/oti/j9dump.h](runtime/oti/j9dump.h)
- [runtime/oti/j9port.h](runtime/oti/j9port.h)
- [runtime/oti/j9protos.h](runtime/oti/j9protos.h)
- [runtime/port/unix/j9sysinfo.c](runtime/port/unix/j9sysinfo.c)
- [runtime/rasdump/TextFileStream.cpp](runtime/rasdump/TextFileStream.cpp)
- [runtime/rasdump/TextFileStream.hpp](runtime/rasdump/TextFileStream.hpp)
- [runtime/rasdump/dmpagent.c](runtime/rasdump/dmpagent.c)
- [runtime/rasdump/dmpsup.c](runtime/rasdump/dmpsup.c)
- [runtime/rasdump/javadump.cpp](runtime/rasdump/javadump.cpp)
- [runtime/rasdump/rasdump_internal.h](runtime/rasdump/rasdump_internal.h)
- [runtime/rasdump/trigger.c](runtime/rasdump/trigger.c)
- [runtime/rastrace/trclog.c](runtime/rastrace/trclog.c)
- [runtime/tests/port/j9strTest.c](runtime/tests/port/j9strTest.c)
- [runtime/tests/port/si.c](runtime/tests/port/si.c)
- [runtime/tests/shared/CompiledMethodTest.cpp](runtime/tests/shared/CompiledMethodTest.cpp)
- [runtime/vm/exceptiondescribe.c](runtime/vm/exceptiondescribe.c)
- [runtime/vm/gphandle.c](runtime/vm/gphandle.c)
- [runtime/vm/ownedmonitors.c](runtime/vm/ownedmonitors.c)
- [runtime/vm/swalk.c](runtime/vm/swalk.c)

</details>



This document describes the diagnostic and monitoring capabilities available in Eclipse OpenJ9. These features help developers troubleshoot issues, analyze JVM behavior, and optimize application performance. For information about methods performance monitoring specifically, see [Performance Monitoring](#).

## Overview of Diagnostic Features

OpenJ9 provides several diagnostic mechanisms that capture different aspects of the JVM state:

| Feature | Description | Trigger Mechanism |
|---------|-------------|-------------------|
| Java Core Dumps | Text-based snapshots of JVM state (threads, memory, locks) | Events, user-requested, JVM crashes |
| Heap Dumps | Binary snapshots of Java heap objects and references | Events, thresholds, user-requested |
| System Dumps | OS-level core dumps for forensic analysis | Serious JVM errors, user-requested |
| JIT Dumps | Information about Just-In-Time compilation | JIT failures, specific options |
| Trace | Runtime event tracking | Configuration options |
| Verbose Output | Detailed logging of specific subsystems | Command-line options |

## Diagnostic Architecture

OpenJ9's diagnostic system is designed to be configurable, extensible, and minimally impactful to application performance. The architecture follows an event-driven model:

```mermaid
graph TD
    subgraph "Diagnostic System Architecture"
        JVMEvents["JVM Events (Exceptions, GC, etc.)"] --> EventHooks["Event Hooks"]
        UserRequests["User Requests"] --> EventHooks
        SystemSignals["System Signals (SIGSEGV, etc.)"] --> EventHooks
        
        EventHooks --> DumpAgents["Dump Agents"]
        DumpAgents --> |"configures"| DumpSettings["Dump Settings\n(filters, ranges, etc.)"]
        
        DumpAgents --> JavaDumpWriter["JavaCoreDumpWriter"]
        DumpAgents --> HeapDumpWriter["Heap Dump Writer"]
        DumpAgents --> SystemDumpWriter["System Dump Writer"]
        DumpAgents --> JITDumpWriter["JIT Dump Writer"]
        
        JavaDumpWriter --> |"writes"| JavaCoreDump["Java Core Dump"]
        HeapDumpWriter --> |"writes"| HeapDump["Heap Dump"]
        SystemDumpWriter --> |"writes"| SystemDump["System Dump"]
        JITDumpWriter --> |"writes"| JITDump["JIT Dump"]
    end
```

Sources: [runtime/rasdump/javadump.cpp:227-402](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:227-402), [runtime/rasdump/dmpsup.c:73-101](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/dmpsup.c:73-101), [runtime/rasdump/trigger.c:58-87](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:58-87)

## Dump Configuration

The `-Xdump` command-line option is used to configure dump agents. The syntax is:

```
-Xdump:what[:[events][,filter][,range][,priority][,request][,opts]]
```

Where:
- `what`: Type of dump (java, heap, system, snap, jit)
- `events`: Events that trigger the dump (gpf, abort, throw, catch, user, etc.)
- `filter`: Filter based on class name or exception
- `range`: Number of dumps to produce
- `priority`: Order in which dumps are produced
- `request`: Special requests (e.g., exclusive, compact)
- `opts`: Additional options specific to the dump type

### Default Dump Settings

OpenJ9 includes default dump agent settings, which provide basic diagnostic coverage without requiring configuration:

```mermaid
graph LR
    subgraph "Default Dump Settings"
        OOM["OutOfMemoryError"] --- |"triggers"| HeapDump["Heap Dump"]
        OOM --- |"triggers"| JavaDump["Java Dump"]
        OOM --- |"triggers"| SystemDump["System Dump"]
        
        GPF["General Protection Fault"] --- |"triggers"| JavaDump
        GPF --- |"triggers"| SystemDump
        
        Abort["Abort Signal"] --- |"triggers"| JavaDump
        Abort --- |"triggers"| SystemDump
    end
```

Sources: [runtime/rasdump/dmpsup.c:73-101](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/dmpsup.c:73-101)

## Java Core Dumps

Java core dumps provide a comprehensive textual view of the JVM state at the time of dump creation. Their content includes:

```mermaid
graph TD
    subgraph "Java Core Dump Sections"
        TITLE["1TISIGINFO - Title & Trigger Information"]
        PROC["1CICPUINFO - Processor Information"]
        ENV["1CIENVINFO - Environment Variables"]
        MEM["1MEMINFO - Memory Information"]
        MON["1LKMONITOR - Lock Information"]
        THREAD["1XMTHDINFO - Thread Information"]
        CLASS["1CLSSINFO - Class Information"]
        SHARED["1SCLTINFO - Shared Classes Information"]
    end
```

### Key Sections Overview

1. **Title Section**
   - Timestamp and reason for the dump
   - JVM version and build information

2. **Processor Section**
   - CPU type, architecture, and features
   - Number of cores and processors

3. **Environment Section**
   - System properties
   - Command-line arguments
   - Environment variables

4. **Memory Section**
   - Heap usage statistics
   - Memory manager information
   - Memory segments details

5. **Monitor Section**
   - Java monitor locks
   - System monitor locks
   - Potential deadlocks

6. **Thread Section**
   - Thread states and stacks
   - Native threads information
   - Thread synchronization details
   - Monitor ownership information

7. **Class Section**
   - Classloader information
   - Loaded classes
   - Class path information

Sources: [runtime/rasdump/javadump.cpp:227-402](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:227-402), [runtime/rasdump/javadump.cpp:604-835](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:604-835)

## Stack Walking and Trace Mechanism

A critical component of diagnostics is the ability to walk thread stacks to generate stack traces. OpenJ9 implements sophisticated stack walking for both interpreter and JIT-compiled code.

```mermaid
graph TD
    subgraph "Stack Walking Components"
        JVMEvent["Exception or Dump Request"] --> WalkStackFrames["walkStackFrames()"]
        
        WalkStackFrames --> InterpFrame["Walk Interpreter Frames"]
        WalkStackFrames --> JITFrame["Walk JIT Frames"]
        WalkStackFrames --> NativeFrame["Walk Native Frames"]
        
        InterpFrame --> FrameInfo["- Method\n- Bytecode Offset\n- Line Number"]
        JITFrame --> JITInfo["- Method\n- JIT PC\n- Inlined Methods"]
        NativeFrame --> NativeInfo["- Native Method\n- Library\n- Address"]
        
        FrameInfo --> Formatter["Stack Trace Formatter"]
        JITInfo --> Formatter
        NativeInfo --> Formatter
        
        Formatter --> Output["Stack Trace Output"]
    end
```

The stack walking system handles:

- **Interpreter frames**: Standard Java method frames executed by the interpreter
- **JIT frames**: Methods compiled by the JIT compiler, including inlined methods
- **Native frames**: JNI method implementations and VM internal frames
- **Special frames**: Method handle invocation, JSR 292 frames, etc.

Sources: [runtime/vm/swalk.c:124-146](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/swalk.c:124-146), [runtime/codert_vm/jswalk.c](https://github.com/eclipse-openj9/openj9/blob/master/runtime/codert_vm/jswalk.c), [runtime/vm/exceptiondescribe.c:357-444](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/exceptiondescribe.c:357-444)

## Dump Trigger Mechanism

OpenJ9 provides multiple ways to trigger dumps:

1. **Automatic triggers**:
   - JVM errors (crashes, OutOfMemoryError)
   - Runtime events (excessive GC, class loading issues)
   - Performance issues (slow monitor enter, allocation failure)

2. **Programmatic triggers**:
   - `com.ibm.jvm.Dump.JavaDump()` - Produces a Java dump
   - `com.ibm.jvm.Dump.HeapDump()` - Produces a heap dump
   - `com.ibm.jvm.Dump.SystemDump()` - Produces a system dump
   - `com.ibm.jvm.Dump.SnapDump()` - Produces a snap dump

3. **External triggers**:
   - `kill -3` signal on Unix/Linux (SIGQUIT)
   - CTRL+BREAK on Windows
   - Management tools via JMX

```mermaid
sequenceDiagram
    participant App as Java Application
    participant JVM as OpenJ9 JVM
    participant Hooks as Event Hooks
    participant Agents as Dump Agents
    participant Writer as Dump Writers
    
    Note over App,JVM: Normal Execution
    
    alt Exception Thrown
        App->>JVM: throw OutOfMemoryError
        JVM->>Hooks: Exception Throw Event
        Hooks->>Agents: Check if dump needed
        Agents->>Agents: Check filters and config
        Agents->>Writer: Request dump
    else User Request
        App->>JVM: com.ibm.jvm.Dump.JavaDump()
        JVM->>Hooks: User Requested Event
        Hooks->>Agents: Check if dump needed
        Agents->>Writer: Request dump
    else Signal
        JVM->>JVM: Receive SIGQUIT
        JVM->>Hooks: Signal Event
        Hooks->>Agents: Check if dump needed
        Agents->>Writer: Request dump
    end
    
    Writer->>JVM: Collect JVM state
    Writer->>Writer: Format and write dump
    Writer->>App: Continue execution
```

Sources: [runtime/rasdump/trigger.c:89-106](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:89-106), [runtime/rasdump/dmpagent.c:74-89](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/dmpagent.c:74-89)

## System Information Gathering

OpenJ9 collects detailed system information for diagnostics, including:

- **Hardware information**: CPU type, cache sizes, features
- **Operating system details**: Version, patches, configuration
- **Process information**: Process ID, user, memory limits
- **Memory utilization**: Physical memory, swap space, memory segments
- **Thread states**: JVM threads, native threads, synchronization

Sources: [runtime/port/unix/j9sysinfo.c:228-276](https://github.com/eclipse-openj9/openj9/blob/master/runtime/port/unix/j9sysinfo.c:228-276), [runtime/rasdump/javadump.cpp:844-877](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:844-877)

## Monitor Information

OpenJ9 tracks Java monitor usage and can report:

- **Monitor owners**: Threads holding locks
- **Waiting threads**: Threads waiting to acquire locks
- **Monitor contention**: High-contention monitors
- **Potential deadlocks**: Circular dependencies in lock acquisition

This information is valuable for diagnosing thread contention issues and deadlocks.

Sources: [runtime/vm/ownedmonitors.c](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/ownedmonitors.c), [runtime/rasdump/javadump.cpp:336-337](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:336-337)

## General Protection Fault Handling

OpenJ9 includes specialized handling for General Protection Faults (GPFs) and other serious errors:

1. **Signal handling**: Captures signals like SIGSEGV, SIGBUS, SIGILL
2. **Crash analysis**: Attempts to determine the cause of the crash
3. **Register state capture**: Records CPU register values at crash time
4. **Dump generation**: Produces dumps to aid post-mortem analysis

Sources: [runtime/vm/gphandle.c:47-56](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/gphandle.c:47-56), [runtime/rasdump/trigger.c:147-152](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:147-152)

## Integration with JVM Subsystems

The diagnostic system integrates with multiple JVM subsystems:

1. **Garbage Collection**: Tracks memory allocation/deallocation patterns
2. **JIT Compilation**: Records method compilation information
3. **Class Loading**: Monitors class loading/unloading activities
4. **Thread Management**: Observes thread creation/termination and states
5. **Lock Management**: Monitors lock acquisition/release patterns

Sources: [runtime/rasdump/trigger.c:89-106](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:89-106)

## Conclusion

OpenJ9's diagnostic and monitoring capabilities provide comprehensive tools for understanding JVM behavior, troubleshooting issues, and optimizing performance. Using the features described in this document, developers can:

- Generate various types of dumps for analysis
- Configure dump behavior based on specific events
- Capture detailed information about the JVM state
- Analyze thread stacks and lock contention
- Integrate with external monitoring tools

These capabilities help make OpenJ9 a robust platform for enterprise Java applications, providing the necessary visibility into JVM internals when problems occur.

---

# Page: JavaCore Dump

# JavaCore Dump

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debugtools/DDR_VM/data/superset-constants.dat](debugtools/DDR_VM/data/superset-constants.dat)
- [doc/diagnostics/VMState.md](doc/diagnostics/VMState.md)
- [jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/format/ProcessorSection.java](jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/format/ProcessorSection.java)
- [jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/trace/format/api/ProcessorSection.java](jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/trace/format/api/ProcessorSection.java)
- [runtime/cfdumper/romdump.c](runtime/cfdumper/romdump.c)
- [runtime/codert_vm/CodertVMHelpers.cpp](runtime/codert_vm/CodertVMHelpers.cpp)
- [runtime/codert_vm/decomp.cpp](runtime/codert_vm/decomp.cpp)
- [runtime/codert_vm/jswalk.c](runtime/codert_vm/jswalk.c)
- [runtime/compiler/runtime/MethodMetaData.c](runtime/compiler/runtime/MethodMetaData.c)
- [runtime/compiler/runtime/MethodMetaData.h](runtime/compiler/runtime/MethodMetaData.h)
- [runtime/exelib/common/libargs.c](runtime/exelib/common/libargs.c)
- [runtime/jit_vm/cthelpers.cpp](runtime/jit_vm/cthelpers.cpp)
- [runtime/oti/j9arch.h](runtime/oti/j9arch.h)
- [runtime/oti/j9dump.h](runtime/oti/j9dump.h)
- [runtime/oti/j9port.h](runtime/oti/j9port.h)
- [runtime/oti/j9protos.h](runtime/oti/j9protos.h)
- [runtime/port/unix/j9sysinfo.c](runtime/port/unix/j9sysinfo.c)
- [runtime/rasdump/TextFileStream.cpp](runtime/rasdump/TextFileStream.cpp)
- [runtime/rasdump/TextFileStream.hpp](runtime/rasdump/TextFileStream.hpp)
- [runtime/rasdump/dmpagent.c](runtime/rasdump/dmpagent.c)
- [runtime/rasdump/dmpsup.c](runtime/rasdump/dmpsup.c)
- [runtime/rasdump/javadump.cpp](runtime/rasdump/javadump.cpp)
- [runtime/rasdump/rasdump_internal.h](runtime/rasdump/rasdump_internal.h)
- [runtime/rasdump/trigger.c](runtime/rasdump/trigger.c)
- [runtime/rastrace/trclog.c](runtime/rastrace/trclog.c)
- [runtime/tests/port/j9strTest.c](runtime/tests/port/j9strTest.c)
- [runtime/tests/port/si.c](runtime/tests/port/si.c)
- [runtime/tests/shared/CompiledMethodTest.cpp](runtime/tests/shared/CompiledMethodTest.cpp)
- [runtime/vm/exceptiondescribe.c](runtime/vm/exceptiondescribe.c)
- [runtime/vm/gphandle.c](runtime/vm/gphandle.c)
- [runtime/vm/ownedmonitors.c](runtime/vm/ownedmonitors.c)
- [runtime/vm/swalk.c](runtime/vm/swalk.c)

</details>



JavaCore Dump is a diagnostic feature of the Eclipse OpenJ9 JVM that provides a detailed snapshot of the Java virtual machine's state at a specific point in time. It captures crucial runtime information like memory usage, thread stacks, locks, and system properties in a human-readable text format. This document explains how JavaCore dumps are generated, what they contain, and how they can be used for diagnosing Java applications issues.

For information about other diagnostic features like heap dumps or system dumps, see the Diagnostics and Monitoring section (page 6).

## Overview

JavaCore dumps provide a lightweight, human-readable alternative to full system dumps. They contain critical information about the JVM state without requiring extensive resources to generate or analyze. These dumps can be triggered automatically by various events or manually by user request.

```mermaid
flowchart TD
    subgraph "JavaCore Dump Generation Process"
        A["Trigger Event"] --> B["J9DMP_TRIGGER called"]
        B --> C["Locate Java dump agent"]
        C --> D["Create JavaCoreDumpWriter"]
        D --> E["Write dump sections"]
        E --> F["Close and notify user"]
    end

    subgraph "Trigger Types"
        T1["User requested\n(-Xdump:java)"] --> A
        T2["Exception\n(e.g., OutOfMemoryError)"] --> A
        T3["JVM Crash\n(GPF)"] --> A
        T4["Thread events\n(start/blocked)"] --> A
        T5["Abnormal termination\n(SIGABRT)"] --> A
    end
```

Sources:
[runtime/rasdump/javadump.cpp:450-576]()
[runtime/rasdump/trigger.c:214-242]()

## Architecture

The JavaCore dump facility is implemented as part of OpenJ9's Reliability, Availability, and Serviceability (RAS) infrastructure. The main component responsible for generating JavaCore dumps is the `JavaCoreDumpWriter` class, which handles the collection and formatting of JVM state information.

```mermaid
classDiagram
    class JavaCoreDumpWriter {
        -J9RASdumpContext* _Context
        -J9JavaVM* _VirtualMachine
        -J9PortLibrary* _PortLibrary
        -TextFileStream _OutputStream
        +JavaCoreDumpWriter(fileName, context, agent)
        +~JavaCoreDumpWriter()
        -writeHeader()
        -writeTitleSection()
        -writeProcessorSection()
        -writeEnvironmentSection()
        -writeMemorySection()
        -writeThreadSection()
        -writeClassSection()
        -writeSharedClassSection()
        -writeTrailer()
    }

    class TextFileStream {
        +open(fileName, bufferWrites)
        +writeCharacters(chars)
        +writeInteger(value)
        +close()
    }

    class J9RASdumpAgent {
        +dumpType
        +requestMask
        +prepState
        +dumpFn
    }

    class J9RASdumpContext {
        +javaVM
        +eventFlags
        +eventData
    }

    JavaCoreDumpWriter --> TextFileStream : uses
    JavaCoreDumpWriter --> J9RASdumpContext : references
    JavaCoreDumpWriter --> J9RASdumpAgent : references
```

Sources:
[runtime/rasdump/javadump.cpp:227-430]()
[runtime/rasdump/TextFileStream.cpp]()

## Dump Trigger Mechanism

JavaCore dumps can be triggered by various events in the JVM. The trigger mechanism is controlled by the RAS dump agents that are registered during JVM initialization.

```mermaid
flowchart LR
    subgraph "Event Sources"
        E1["JVM Events\n(GPF, OOM, etc.)"]
        E2["Hook Events\n(Thread events, GC, etc.)"]
        E3["User Requests\n(jcmd, SIGQUIT)"]
    end

    subgraph "Trigger Processing"
        T["J9DMP_TRIGGER"]
        F["Filter/Throttle"]
        A["J9RASdumpAgent"]
    end

    subgraph "Dump Generation"
        D["JavaCoreDumpWriter"]
        S["Section Writers"]
        O["Output File"]
    end

    E1 --> T
    E2 --> T
    E3 --> T
    T --> F
    F --> A
    A --> D
    D --> S
    S --> O
```

The trigger mechanism is governed by event flags and agent settings that determine when dumps should be generated:

| Event Flag | Description | Default Setting |
|------------|-------------|-----------------|
| `J9RAS_DUMP_ON_GP_FAULT` | Triggered on general protection fault | Enabled |
| `J9RAS_DUMP_ON_USER_REQUEST` | Triggered by explicit user request | Enabled |
| `J9RAS_DUMP_ON_ABORT_SIGNAL` | Triggered when the JVM receives SIGABRT | Enabled |
| `J9RAS_DUMP_ON_EXCEPTION_THROW` | Triggered when certain exceptions are thrown | Filtered |
| `J9RAS_DUMP_ON_EXCEPTION_SYSTHROW` | Triggered on system-thrown exceptions | Filtered |

Sources:
[runtime/rasdump/trigger.c:125-215]()
[runtime/rasdump/javadump.cpp:450-500]()
[runtime/rasdump/dmpsup.c:73-100]()

## Dump Content

A JavaCore dump file contains multiple sections, each providing different aspects of the JVM state at the time of the dump. The information is presented in a structured text format.

```mermaid
graph TD
    subgraph "JavaCore Dump Content"
        Root["JavaCore Dump File"]
        Title["TITLE Section\nTimestamp, Event Info"]
        Processor["PROCESSOR Section\nCPU Information"]
        Environment["ENVIRONMENT Section\nSystem Properties, Command Line"]
        Memory["MEMORY Section\nHeap Usage, GC Stats"]
        Monitor["LOCKS Section\nMonitor Information"]
        Thread["THREADS Section\nThread Stacks, States"]
        Class["CLASSES Section\nClass Loader Info"]
        SharedClass["SHARED CLASSES Section\nShared Cache Info"]
    end

    Root --> Title
    Root --> Processor
    Root --> Environment
    Root --> Memory
    Root --> Monitor
    Root --> Thread
    Root --> Class
    Root --> SharedClass
```

### Key Sections in a JavaCore Dump

1. **TITLE**: Contains dump timestamp, event trigger information, and JVM identification details.

2. **PROCESSOR**: Information about the system's processors and configuration.

3. **ENVIRONMENT**: System properties, command-line arguments, and environment variables.

4. **MEMORY**: Memory usage statistics, heap configuration, and garbage collection information.

5. **LOCKS**: Information about Java monitors, system monitors, and deadlocks.

6. **THREADS**: Detailed information about all Java threads, including:
   - Thread state
   - Stack traces
   - Owned monitors
   - Thread-waiting information
   - Thread CPU time

7. **CLASSES**: Class loader hierarchy and loaded classes information.

8. **SHARED CLASSES**: Shared class cache statistics and configuration (if enabled).

Sources:
[runtime/rasdump/javadump.cpp:504-556]()
[runtime/rasdump/javadump.cpp:604-835]()
[runtime/vm/exceptiondescribe.c:48-215]()

## Thread Information Collection

Thread information is one of the most valuable parts of a JavaCore dump. The thread section contains detailed information about each thread's state, stack trace, and monitor interactions.

```mermaid
flowchart TD
    subgraph "Thread Information Collection"
        W["writeThreadSection()"]
        T1["Collect Thread\nSummary"]
        T2["Iterate All\nThreads"]
        T3["For Each Thread"]
        T4["Write Thread\nInfo"]
        T5["Walk Stack\nFrames"]
        T6["Write Frame\nInfo"]
        T7["Collect Lock\nInfo"]
        TD["Detect\nDeadlocks"]
    end

    W --> T1
    W --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T4 --> T7
    W --> TD

    subgraph "Frame Walking"
        F1["Interpreter\nFrames"]
        F2["JIT Compiled\nFrames"]
        F3["Native\nFrames"]
    end

    T5 --> F1
    T5 --> F2
    T5 --> F3
```

The thread stack walking process is a core aspect of JavaCore dumps that relies on a complex mechanism for traversing different frame types:

1. **Interpreter frames**: Stack frames for bytecode methods
2. **JIT compiled frames**: Frames for methods compiled by the JIT compiler
3. **Native frames**: Frames for native methods

For each frame, the dump records information such as:
- Method name and signature
- Line number (if available)
- Source file information
- Bytecode offset

Sources:
[runtime/vm/swalk.c:124-246]()
[runtime/codert_vm/jswalk.c:117-160]()
[runtime/rasdump/javadump.cpp:334-363]()

## Generating JavaCore Dumps

JavaCore dumps can be generated in several ways:

1. **Automatically triggered dumps**:
   - When certain exceptions occur (e.g., OutOfMemoryError)
   - When the JVM crashes
   - When deadlocks are detected

2. **Manually triggered dumps**:
   - Using SIGQUIT/Ctrl+Break on Unix/Windows systems
   - Using the `jcmd` utility: `jcmd <pid> Dump.java`
   - Using JVM command-line options:
     ```
     -Xdump:java:events=user,file=javadump.%Y%m%d.%H%M%S.%pid.txt
     ```

### JavaCore Dump Configuration

The behavior of JavaCore dumps can be customized using the `-Xdump` option. The following table shows common configuration options:

| Option | Description | Example |
|--------|-------------|---------|
| `events` | Specifies events that trigger the dump | `-Xdump:java:events=gpf+user` |
| `file` | Output file name and path | `-Xdump:java:file=dump.%Y%m%d.%pid.txt` |
| `range` | Number of dumps to produce (minimum..maximum) | `-Xdump:java:range=1..5` |
| `filter` | Filter based on exception class | `-Xdump:java:filter=java/lang/OutOfMemoryError` |
| `request` | Special processing for dump | `-Xdump:java:request=exclusive+prepwalk` |

Sources:
[runtime/rasdump/dmpsup.c:73-100]()
[runtime/rasdump/trigger.c:250-325]()
[runtime/rasdump/dmpagent.c:391-450]()

## Core Dump File Format

JavaCore dump files use a text-based format with a hierarchical structure. Each line follows a specific format to organize the information:

```
NSECTION       Section name
NULL           ================
NCODE          Section content
```

Where:
- `N` is a number indicating the nesting level (0-9)
- `SECTION` indicates the section header
- `NULL` is used for separator lines
- Other codes represent specific types of information

Example of a JavaCore dump excerpt:

```
0SECTION       TITLE subcomponent dump routine
NULL           ===============================
1TICHARSET     UTF-8
1TISIGINFO     Dump Event "user" (00000040)
1TIDATETIME    Date: 2023/05/15 at 14:32:45:123
1TIFILENAME    Javacore filename: javadump.20230515.143245.123.txt

0SECTION       THREADS subcomponent dump routine
NULL           ===============================
1XMCURTHDINFO  Current Thread Details
3XMTHREADINFO      "main" J9VMThread:0x00007F1234567890, j9thread_t:0x00007F1234567900
```

Sources:
[runtime/rasdump/javadump.cpp:604-680]()
[runtime/rasdump/javadump.cpp:840-890]()

## Analyzing JavaCore Dumps

Analyzing JavaCore dumps can help identify various issues in Java applications:

1. **Thread-related issues**:
   - Deadlocks
   - Thread starvation
   - High CPU usage
   - Thread leaks

2. **Memory-related issues**:
   - Memory leaks
   - Excessive memory usage
   - Garbage collection problems

3. **Lock contention issues**:
   - Monitor contention
   - Lock waiting patterns

4. **System configuration problems**:
   - Incorrect JVM settings
   - Resource limitations

The following diagram shows the relationship between common issues and the JavaCore dump sections that help diagnose them:

```mermaid
graph LR
    subgraph "Common Issues"
        I1["Deadlocks"]
        I2["High CPU Usage"]
        I3["Memory Leaks"]
        I4["Thread Leaks"]
        I5["Lock Contention"]
    end

    subgraph "JavaCore Sections"
        S1["THREADS Section"]
        S2["LOCKS Section"]
        S3["MEMORY Section"]
        S4["ENVIRONMENT Section"]
    end

    I1 --> S1
    I1 --> S2
    I2 --> S1
    I3 --> S3
    I4 --> S1
    I5 --> S1
    I5 --> S2
```

Sources:
[runtime/rasdump/javadump.cpp:334-363]()
[runtime/vm/ownedmonitors.c]()

## Implementation Details

### Dump Generation Process

The dump generation process is handled primarily by the `JavaCoreDumpWriter` class. When a trigger occurs:

1. The constructor sets up the context and opens the output file
2. Each section is written in sequence using protected calls to ensure robustness
3. The file is closed and a notification is displayed

The `J9DMP_TRIGGER` macro initiates this process by finding the appropriate dump agent and calling its dump function.

### Thread Stack Walking

Thread stack walking is a crucial part of JavaCore dumps, providing detailed stack traces for all threads. The process involves:

1. **Frame identification**: Determining the type of each frame (interpreter, JIT, native)
2. **Frame traversal**: Walking through frames from newest to oldest
3. **Frame information extraction**: Extracting method, location, and context information
4. **Monitor information**: Collecting information about locks held by the thread

The implementation uses different approaches for different frame types:
- Interpreter frames are walked using `walkBytecodeFrame`
- JIT frames are walked using `jitWalkStackFrames`
- Special frames (JNI, etc.) have specific handling mechanisms

Sources:
[runtime/vm/swalk.c:124-246]()
[runtime/codert_vm/jswalk.c:117-160]()
[runtime/rasdump/javadump.cpp:450-576]()

## Conclusion

JavaCore dumps are a powerful diagnostic tool for analyzing JVM behavior and troubleshooting Java applications. They provide a comprehensive snapshot of the JVM state without requiring significant system resources. By understanding how to generate, configure, and analyze these dumps, developers and system administrators can more effectively diagnose and resolve issues in Java applications running on the OpenJ9 JVM.

Unlike heavier diagnostic options like system dumps, JavaCore dumps can be generated quickly and examined with standard text editors, making them ideal for first-level problem determination. They often contain enough information to diagnose many common issues without requiring more invasive diagnostic techniques.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [buildenv/jenkins/ARTIFACTORY.md](buildenv/jenkins/ARTIFACTORY.md)
- [buildenv/jenkins/README.md](buildenv/jenkins/README.md)
- [buildenv/jenkins/common/build.groovy](buildenv/jenkins/common/build.groovy)
- [buildenv/jenkins/common/pipeline-functions.groovy](buildenv/jenkins/common/pipeline-functions.groovy)
- [buildenv/jenkins/common/variables-functions.groovy](buildenv/jenkins/common/variables-functions.groovy)
- [buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy](buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy)
- [buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy](buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy)
- [buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy](buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy)
- [buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy](buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy)
- [buildenv/jenkins/jobs/infrastructure/promote_repo.groovy](buildenv/jenkins/jobs/infrastructure/promote_repo.groovy)
- [buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy](buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy](buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy)
- [buildenv/jenkins/variables/defaults.yml](buildenv/jenkins/variables/defaults.yml)
- [buildspecs/core.feature](buildspecs/core.feature)
- [buildspecs/j9.flags](buildspecs/j9.flags)
- [jcl/jpp_configuration.xml](jcl/jpp_configuration.xml)
- [runtime/bcutil/defineclass.c](runtime/bcutil/defineclass.c)
- [runtime/cmake/caches/aix_ppc-64.cmake](runtime/cmake/caches/aix_ppc-64.cmake)
- [runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake](runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake)
- [runtime/cmake/caches/common.cmake](runtime/cmake/caches/common.cmake)
- [runtime/cmake/caches/linux.cmake](runtime/cmake/caches/linux.cmake)
- [runtime/cmake/caches/linux_390-64.cmake](runtime/cmake/caches/linux_390-64.cmake)
- [runtime/cmake/caches/linux_390-64_cmprssptrs.cmake](runtime/cmake/caches/linux_390-64_cmprssptrs.cmake)
- [runtime/cmake/caches/linux_ppc-64_le.cmake](runtime/cmake/caches/linux_ppc-64_le.cmake)
- [runtime/cmake/caches/linux_x86-64.cmake](runtime/cmake/caches/linux_x86-64.cmake)
- [runtime/cmake/caches/osx_x86-64.cmake](runtime/cmake/caches/osx_x86-64.cmake)
- [runtime/cmake/caches/win_x86-64.cmake](runtime/cmake/caches/win_x86-64.cmake)
- [runtime/cmake/caches/win_x86.cmake](runtime/cmake/caches/win_x86.cmake)
- [runtime/cmake/caches/zos_390-64.cmake](runtime/cmake/caches/zos_390-64.cmake)
- [runtime/cmake/caches/zos_390-64_cmprssptrs.cmake](runtime/cmake/caches/zos_390-64_cmprssptrs.cmake)
- [runtime/cmake/options.cmake](runtime/cmake/options.cmake)
- [runtime/gc_glue_java/configure_includes/configure_common.mk.ftl](runtime/gc_glue_java/configure_includes/configure_common.mk.ftl)
- [runtime/include/j9cfg.h.ftl](runtime/include/j9cfg.h.ftl)
- [runtime/include/j9cfg.h.in](runtime/include/j9cfg.h.in)
- [runtime/jcl/common/mgmtruntime.c](runtime/jcl/common/mgmtruntime.c)
- [runtime/oti/j2sever.h](runtime/oti/j2sever.h)
- [runtime/tests/j9vm/jvmjni.c](runtime/tests/j9vm/jvmjni.c)
- [runtime/tests/j9vm/module.xml](runtime/tests/j9vm/module.xml)
- [runtime/vm/rasdump.c](runtime/vm/rasdump.c)

</details>



The Eclipse OpenJ9 Build System is a comprehensive infrastructure for compiling, testing, and distributing the OpenJ9 Java Virtual Machine across multiple platforms and JDK versions. This document outlines the architecture, configuration, and operation of the build system used to produce OpenJ9 binaries.

## Architecture Overview

The OpenJ9 build system consists of several integrated components that handle everything from source code management to artifact storage and testing.

```mermaid
graph TD
    Developer["Developer"] --> |"commits"| SCM["Source Code Management"]
    SCM --> |"triggers"| Jenkins["Jenkins CI/CD"]
    Jenkins --> |"runs"| BuildProcess["Build Process"]
    BuildProcess --> |"stores artifacts"| Artifactory["Artifactory"]
    BuildProcess --> |"provides SDK for"| TestProcess["Test Process"]
    TestProcess --> |"stores results"| Artifactory
    
    subgraph "Build Infrastructure"
        SCM
        Jenkins
        BuildProcess
        TestProcess
        Artifactory
    end
    
    subgraph "Build Process Components"
        BuildConfig["Build Configuration<br>(defaults.yml)"]
        BuildTools["Build Tools<br>(CMake/UMA)"]
        CompileTools["Compilers<br>(GCC, XLC, MSVC, etc)"]
    end
    
    BuildProcess --> BuildConfig
    BuildProcess --> BuildTools
    BuildProcess --> CompileTools
```

Sources: [buildenv/jenkins/variables/defaults.yml:22-548](), [buildenv/jenkins/common/build.groovy:21-513](), [buildenv/jenkins/README.md:21-125]()

## Build Configuration System

The build configuration is primarily controlled through YAML files that define variables for different platforms, JDK versions, and build types. The main configuration file is `defaults.yml`, which contains settings for all supported platforms and JDK versions.

### Configuration Hierarchy

```mermaid
flowchart TD
    DefaultsYml["defaults.yml"] --> Platforms["Platform Configurations"]
    DefaultsYml --> Repositories["Repository Settings"]
    DefaultsYml --> MiscSettings["Miscellaneous Settings"]
    
    Platforms --> LinuxPlatforms["Linux Platforms<br>(x86-64, ppc64le, s390x, aarch64)"]
    Platforms --> WindowsPlatforms["Windows Platforms<br>(x86-64, x86-32)"]
    Platforms --> MacPlatforms["Mac Platforms<br>(x86-64, aarch64)"]
    Platforms --> AixPlatform["AIX Platform<br>(ppc64)"]
    
    Repositories --> OpenJDKRepos["OpenJDK Repositories"]
    Repositories --> OpenJ9Repo["OpenJ9 Repository"]
    Repositories --> OMRRepo["OMR Repository"]
    
    MiscSettings --> ArtifactorySettings["Artifactory Settings"]
    MiscSettings --> BootJDK["Boot JDK Settings"]
    MiscSettings --> ExtraOptions["Extra Build Options"]
```

Sources: [buildenv/jenkins/variables/defaults.yml:22-164](), [buildenv/jenkins/common/variables-functions.groovy:22-201]()

### Platform Configuration

Each platform has a dedicated configuration section in `defaults.yml` that defines platform-specific settings such as:

- Boot JDK locations and versions
- Release configuration
- Node labels for Jenkins
- Extra configuration options
- Compiler settings

For example, the Linux x86-64 platform configuration includes:

```yaml
x86-64_linux:
  extends: ['boot_jdk_default', 'cuda_default', 'debuginfo', 'openjdk_reference_repo', 'openssl', 'openssl_bundle']
  boot_jdk:
    arch: 'x64'
    os: 'linux'
  release:
    all: 'linux-x86_64-server-release'
    8: 'linux-x86_64-normal-server-release'
    11: 'linux-x86_64-normal-server-release'
  node_labels:
    build:
      all: 'ci.role.build && hw.arch.x86 && sw.tool.docker'
    docker_image:
      8: 'adoptopenjdk/centos6_build_image:latest'
      11: 'adoptopenjdk/centos6_build_image:latest'
      all: 'adoptopenjdk/centos7_build_image:latest'
  build_env:
    vars:
      all: 'CC=/usr/local/gcc11/bin/gcc-11.2 CXX=/usr/local/gcc11/bin/g++-11.2'
```

Sources: [buildenv/jenkins/variables/defaults.yml:285-309]()

### Inheritance and Extension

The configuration system uses an inheritance mechanism through the `extends` property, allowing platforms to reuse common settings. For example, many platforms extend `boot_jdk_default` to inherit default boot JDK settings.

```mermaid
graph TD
    BaseConfig["Base Configuration"] --> CommonExtensions["Common Extensions"]
    CommonExtensions --> PlatformConfig["Platform Configuration"]
    
    subgraph "Extension Examples"
        BootJDKDefault["boot_jdk_default"]
        CudaDefault["cuda_default"]
        OpenSSL["openssl"]
        Debuginfo["debuginfo"]
    end
    
    CommonExtensions --> BootJDKDefault
    CommonExtensions --> CudaDefault
    CommonExtensions --> OpenSSL
    CommonExtensions --> Debuginfo
```

Sources: [buildenv/jenkins/variables/defaults.yml:150-164](), [buildenv/jenkins/common/variables-functions.groovy:152-167]()

## Build Process

The OpenJ9 build process consists of several key stages, orchestrated by Jenkins pipelines and implemented through Groovy scripts.

```mermaid
flowchart LR
    GetSource["get_source()"] --> Configure["configure()"]
    Configure --> Compile["build()"]
    Compile --> Test["Java Version Check"]
    Test --> Archive["archive_sdk()"]
```

Sources: [buildenv/jenkins/common/build.groovy:29-303](), [buildenv/jenkins/common/build.groovy:303-337](), [buildenv/jenkins/common/build.groovy:337-513]()

### Source Code Acquisition

The `get_source()` function in `build.groovy` retrieves the required source code from various repositories:

1. OpenJDK repository (platform and version specific)
2. OpenJ9 repository
3. Eclipse OMR repository (OpenJ9's runtime component)

This function handles authentication, dependency resolution for pull requests, and sets up the workspace for building.

Sources: [buildenv/jenkins/common/build.groovy:29-126]()

### Build Configuration and Compilation

The build configuration step (`configure()`) prepares the build environment by running the OpenJDK `configure` script with appropriate options. The compilation step (`build()`) runs the actual build commands, typically calling `make all`.

For example, in the build process:

```groovy
sh "${BUILD_ENV_CMD} bash configure ${freemarker_option} --with-boot-jdk=${BOOT_JDK} ${EXTRA_CONFIGURE_OPTIONS} && ${get_compile_command()}"
```

Sources: [buildenv/jenkins/common/build.groovy:303-337]()

### SDK Packaging and Archiving

The `archive_sdk()` function packages the built SDK into archives and uploads them to an Artifactory server for storage. This includes:

1. Main SDK archive
2. Test natives archive
3. Debug information archive (if available)
4. Javadoc archive (if requested)

Sources: [buildenv/jenkins/common/build.groovy:344-512]()

## Jenkins Pipeline Structure

The OpenJ9 build system uses a sophisticated Jenkins pipeline structure to orchestrate builds across multiple platforms and JDK versions.

```mermaid
graph TD
    PipelineAll["Pipeline-Build-Test-All.groovy"] --> PipelineJDK8Plat1["Pipeline-Build-Test-JDK8_Platform1"]
    PipelineAll --> PipelineJDK8Plat2["Pipeline-Build-Test-JDK8_Platform2"]
    PipelineAll --> PipelineJDK11Plat1["Pipeline-Build-Test-JDK11_Platform1"]
    PipelineAll --> PipelineJDK11Plat2["Pipeline-Build-Test-JDK11_Platform2"]
    
    PipelineJDK8Plat1 --> BuildJDK8Plat1["Build-JDK8_Platform1"]
    PipelineJDK8Plat1 --> TestSanityJDK8Plat1["Test-Sanity-JDK8_Platform1"]
    PipelineJDK8Plat1 --> TestExtendedJDK8Plat1["Test-Extended-JDK8_Platform1"]
    
    BuildJDK8Plat1 -.-> |"artifacts"| TestSanityJDK8Plat1
    BuildJDK8Plat1 -.-> |"artifacts"| TestExtendedJDK8Plat1
```

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:21-92](), [buildenv/jenkins/README.md:153-234]()

### Main Pipeline Components

1. **Pipeline-Build-Test-All**: The top-level pipeline job that coordinates builds across all platforms and JDK versions.

2. **Pipeline-Build-Test-JDK{version}_{platform}**: Individual pipelines for each JDK version and platform combination.

3. **Build-JDK{version}_{platform}**: Specific build jobs that compile the code for a given JDK version and platform.

4. **Test-{type}-JDK{version}_{platform}**: Test jobs that run different test suites (sanity, extended, etc.) against the built SDKs.

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:69-120](), [buildenv/jenkins/README.md:187-199]()

### Pipeline Generation

The build system dynamically generates pipeline jobs using a template system. The `Pipeline_Template.groovy` script defines the job template, which is instantiated for each platform and JDK version combination.

```mermaid
flowchart LR
    Template["Pipeline_Template.groovy"] --> JobGenerator["Job Generator"]
    JobGenerator --> Jobs["Platform/JDK Jobs"]
    Variables["variables-functions.groovy"] --> JobGenerator
    DefaultsYml["defaults.yml"] --> Variables
```

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy:21-70](), [buildenv/jenkins/common/variables-functions.groovy:210-246]()

## Supported Platforms and JDK Versions

The OpenJ9 build system supports a variety of platforms and JDK versions, as defined in the `SPECS` and `CURRENT_RELEASES` variables in `Pipeline-Build-Test-All.groovy`.

### JDK Versions

Current supported JDK versions include:
- JDK 8
- JDK 11
- JDK 17
- JDK 21
- JDK 24
- Next (development version)

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:69](), [buildenv/jenkins/README.md:87-90]()

### Platforms

The build system supports a wide range of platforms, including:

| Platform | Description | Architectures |
|----------|-------------|--------------|
| Linux | Various Linux distributions | x86-64, ppc64le, s390x, aarch64 |
| Windows | Windows OS | x86-64, x86-32 (JDK8 only) |
| macOS | Apple macOS | x86-64, aarch64 |
| AIX | IBM AIX | ppc64 |

Each platform may have additional variants, such as:
- With JITServer support
- With different compilers (GCC 11, etc.)
- Large heap variants
- Valhalla support

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:71-120](), [buildenv/jenkins/README.md:32-86]()

## Build System Integration with CMake

OpenJ9 uses CMake as one of its build tools, with platform-specific configurations defined in `.cmake` files.

```mermaid
graph TD
    CommonCMake["common.cmake"] --> PlatformCMake["Platform-specific .cmake"]
    PlatformCMake --> BuildFlags["Build Flags"]
    
    subgraph "Platform CMake Files"
        LinuxX86["linux_x86-64.cmake"]
        WindowsX86["win_x86-64.cmake"]
        AIX["aix_ppc-64.cmake"]
        LinuxS390["linux_390-64.cmake"]
        LinuxPPC["linux_ppc-64_le.cmake"]
        OSX["osx_x86-64.cmake"]
    end
```

Sources: [runtime/cmake/caches/common.cmake:21-95](), [runtime/cmake/caches/linux_x86-64.cmake:1-25](), [runtime/cmake/caches/win_x86-64.cmake:21-45]()

### CMake Configuration Options

The CMake build system includes a wide range of configuration options, defined in `options.cmake`. These options control various aspects of the build, such as:

- Garbage collection features
- JIT compiler features
- Interpreter features
- Platform-specific optimizations

For example:

```cmake
j9vm_shadowed_option(J9VM_GC_ALLOCATION_TAX "Enable allocation tax capabilities")
j9vm_shadowed_option(J9VM_GC_BATCH_CLEAR_TLH "Zero any TLH allocated")
j9vm_shadowed_option(J9VM_GC_COMBINATION_SPEC "Set on specs which implement LIR 16325: reduce memory footprint by combining multiple sidecars into the same set of libraries.")
```

Sources: [runtime/cmake/options.cmake:21-76](), [runtime/include/j9cfg.h.in:21-65]()

## Building OpenJ9

The OpenJ9 build process integrates with the OpenJDK build system. The build can be triggered through:

1. **Jenkins Pipeline**: For CI/CD builds and testing
2. **Manual Builds**: For development and testing
3. **Pull Request Builds**: For code review and contribution

### Pull Request Build Workflow

Pull request builds are initiated through GitHub comments and are processed by the Jenkins system:

```mermaid
sequenceDiagram
    Developer->>GitHub: Create PR
    Developer->>GitHub: Comment "Jenkins compile all jdk8,jdk11"
    GitHub->>Jenkins: Webhook Trigger
    Jenkins->>Jenkins: Parse comment
    Jenkins->>Jenkins: Trigger builds
    Jenkins->>GitHub: Update PR status
    Jenkins->>+Builder: Run build jobs
    Builder->>-Jenkins: Return results
    Jenkins->>GitHub: Post results
```

Sources: [buildenv/jenkins/README.md:87-108](), [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:99-120]()

## Artifactory Integration

The build system integrates with Artifactory for storing build artifacts. The `archive_sdk()` function in `build.groovy` handles the packaging and uploading of artifacts to Artifactory.

```mermaid
flowchart TD
    Build["Build Process"] --> |"SDK_FILENAME"| Packaging["Packaging"]
    Build --> |"TEST_FILENAME"| Packaging
    Build --> |"DEBUG_IMAGE_FILENAME"| Packaging
    
    Packaging --> |"upload_artifactory()"| Artifactory["Artifactory Server"]
    
    Artifactory --> BuildArtifacts["Build Artifacts Repository"]
```

Sources: [buildenv/jenkins/common/build.groovy:416-459](), [buildenv/jenkins/ARTIFACTORY.md:1-20]()

## Conclusion

The Eclipse OpenJ9 build system is a sophisticated infrastructure that supports building and testing the OpenJ9 JVM across multiple platforms and JDK versions. It leverages Jenkins for orchestration, CMake for build configuration, and Artifactory for artifact storage. The system is highly configurable through YAML files, allowing for easy adaptation to new platforms and JDK versions.

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:21-30](), [buildenv/jenkins/common/build.groovy:21-30](), [buildenv/jenkins/variables/defaults.yml:21-30]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildspecs/core.feature](buildspecs/core.feature)
- [buildspecs/j9.flags](buildspecs/j9.flags)
- [jcl/jpp_configuration.xml](jcl/jpp_configuration.xml)
- [runtime/bcutil/defineclass.c](runtime/bcutil/defineclass.c)
- [runtime/cmake/caches/aix_ppc-64.cmake](runtime/cmake/caches/aix_ppc-64.cmake)
- [runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake](runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake)
- [runtime/cmake/caches/common.cmake](runtime/cmake/caches/common.cmake)
- [runtime/cmake/caches/linux.cmake](runtime/cmake/caches/linux.cmake)
- [runtime/cmake/caches/linux_390-64.cmake](runtime/cmake/caches/linux_390-64.cmake)
- [runtime/cmake/caches/linux_390-64_cmprssptrs.cmake](runtime/cmake/caches/linux_390-64_cmprssptrs.cmake)
- [runtime/cmake/caches/linux_ppc-64_le.cmake](runtime/cmake/caches/linux_ppc-64_le.cmake)
- [runtime/cmake/caches/linux_x86-64.cmake](runtime/cmake/caches/linux_x86-64.cmake)
- [runtime/cmake/caches/osx_x86-64.cmake](runtime/cmake/caches/osx_x86-64.cmake)
- [runtime/cmake/caches/win_x86-64.cmake](runtime/cmake/caches/win_x86-64.cmake)
- [runtime/cmake/caches/win_x86.cmake](runtime/cmake/caches/win_x86.cmake)
- [runtime/cmake/caches/zos_390-64.cmake](runtime/cmake/caches/zos_390-64.cmake)
- [runtime/cmake/caches/zos_390-64_cmprssptrs.cmake](runtime/cmake/caches/zos_390-64_cmprssptrs.cmake)
- [runtime/cmake/options.cmake](runtime/cmake/options.cmake)
- [runtime/gc_glue_java/configure_includes/configure_common.mk.ftl](runtime/gc_glue_java/configure_includes/configure_common.mk.ftl)
- [runtime/include/j9cfg.h.ftl](runtime/include/j9cfg.h.ftl)
- [runtime/include/j9cfg.h.in](runtime/include/j9cfg.h.in)
- [runtime/jcl/common/mgmtruntime.c](runtime/jcl/common/mgmtruntime.c)
- [runtime/oti/j2sever.h](runtime/oti/j2sever.h)
- [runtime/tests/j9vm/jvmjni.c](runtime/tests/j9vm/jvmjni.c)
- [runtime/tests/j9vm/module.xml](runtime/tests/j9vm/module.xml)
- [runtime/vm/rasdump.c](runtime/vm/rasdump.c)

</details>



This page documents the build configuration options, flags, and platform-specific settings for the Eclipse OpenJ9 JVM. It covers how to configure various aspects of the OpenJ9 build process, including architecture-specific settings, garbage collection options, JIT compiler features, and other runtime capabilities.

For information about the CI/CD pipeline configuration, see [CI/CD Pipeline](#7.2).

## Build Systems Overview

OpenJ9 supports two primary build systems:

1. **CMake-based Build** - Modern build system using CMake
2. **UMA-based Build** (Unified Module Architecture) - Original build system used by OpenJ9

Most new development uses the CMake build system, but knowledge of both systems is important for understanding the full build process.

```mermaid
flowchart TB
    subgraph "Build Entry Points"
        cmake["CMake Build"]
        uma["UMA Build"]
    end

    subgraph "Configuration Files"
        flags["Build Flags (j9.flags)"]
        options["CMake Options (options.cmake)"]
        caches["Platform Cache Files (.cmake)"]
        jpp["JPP Configuration (jpp_configuration.xml)"]
        feature["Feature Files (.feature)"]
    end

    subgraph "Generated Files"
        j9cfg["j9cfg.h"]
        makefiles["Makefiles"]
        omrcfg["omrcfg.h"]
    end

    cmake --> options
    cmake --> caches
    uma --> flags
    uma --> feature
    
    options --> j9cfg
    caches --> j9cfg
    flags --> j9cfg
    
    j9cfg --> makefiles
    omrcfg --> makefiles
    
    jpp --> "JCL Configurations"
```

Sources: [buildspecs/j9.flags](), [runtime/cmake/options.cmake](), [runtime/cmake/caches/common.cmake]()

## Core Configuration Files

### Build Flags Definition

The `buildspecs/j9.flags` file defines all available build flags in an XML format. Each flag has:
- A unique identifier
- A description
- Optional precludes (flags that cannot be enabled if this flag is enabled)
- Optional requires (flags that must be enabled if this flag is enabled)

Example flag definition:

```xml
<flag id="gc_modronConcurrentMark">
    <description>Enable concurrent mark in Modron</description>
    <ifRemoved>DISABLE concurrent mark in Modron</ifRemoved>
    <requires>
        <require flag="gc_allocationTax"/>
        <require flag="gc_heapCardTable"/>
        <require flag="gc_modronGC"/>
        <require flag="gc_modronStandard"/>
    </requires>
</flag>
```

Sources: [buildspecs/j9.flags:462-470]()

### CMake Options

The `runtime/cmake/options.cmake` file defines options for the CMake build. These options control various aspects of the build, including:
- GC features
- JIT compiler options
- Interpreter behavior
- Platform-specific settings

Options are defined using the CMake `option()` function or custom functions like `j9vm_shadowed_option()`.

Sources: [runtime/cmake/options.cmake:22-165]()

### Platform-Specific Cache Files

Platform-specific settings are defined in CMake cache files located in `runtime/cmake/caches/`. These files set platform-specific options and include the common configuration.

For example, Linux x86-64 specific settings:

```cmake
set(J9VM_ARCH_X86 ON CACHE BOOL "")
set(J9VM_ENV_DATA64 ON CACHE BOOL "")
set(J9VM_ENV_HAS_FPU ON CACHE BOOL "")
set(J9VM_ENV_LITTLE_ENDIAN ON CACHE BOOL "")
set(J9VM_GC_SPARSE_HEAP_ALLOCATION ON CACHE BOOL "")
```

Sources: [runtime/cmake/caches/linux_x86-64.cmake:23-28](), [runtime/cmake/caches/win_x86-64.cmake](), [runtime/cmake/caches/aix_ppc-64.cmake]()

### Java Class Library Configuration

The `jcl/jpp_configuration.xml` file defines configurations for processing Java class libraries, including:
- Java version definitions
- Source file paths
- Preprocessor macros
- Dependencies between configurations

Sources: [jcl/jpp_configuration.xml:26-357]()

## Configuration Mechanism

```mermaid
flowchart TB
    BuildInitiation["Build Initiation"]
    
    subgraph "Platform Detection"
        PlatformArch["Architecture Detection"]
        PlatformOS["OS Detection"]
        PlatformBits["32/64-bit Detection"]
    end
    
    subgraph "Configuration Selection"
        LoadPlatformCache["Load Platform Cache"]
        LoadCommonCache["Load Common Cache"]
        MergeConfigs["Merge Configurations"]
    end
    
    subgraph "Code Generation"
        GenerateJ9cfg["Generate j9cfg.h"]
        ConfigureJCL["Configure JCL"]
        GenerateMakefiles["Generate Makefiles"]
    end
    
    BuildInitiation --> PlatformArch
    BuildInitiation --> PlatformOS
    BuildInitiation --> PlatformBits
    
    PlatformArch --> LoadPlatformCache
    PlatformOS --> LoadPlatformCache
    PlatformBits --> LoadPlatformCache
    
    LoadPlatformCache --> LoadCommonCache
    LoadCommonCache --> MergeConfigs
    
    MergeConfigs --> GenerateJ9cfg
    MergeConfigs --> ConfigureJCL
    MergeConfigs --> GenerateMakefiles
```

Sources: [runtime/cmake/caches/common.cmake](), [runtime/include/j9cfg.h.in](), [runtime/include/j9cfg.h.ftl]()

## Build Flags Categories

OpenJ9 uses a comprehensive set of build flags to control various aspects of the VM. These flags are organized into several categories:

### Architecture Flags

These flags define the target architecture for the build:

| Flag | Description |
|------|-------------|
| `arch_aarch64` | AArch64 (64-bit ARM) architecture |
| `arch_arm` | ARM architecture |
| `arch_power` | Power architecture |
| `arch_riscv` | RISC-V architecture |
| `arch_s390` | S390 architecture |
| `arch_x86` | x86 architecture |

Sources: [buildspecs/j9.flags:24-89]()

### Environment Flags

These flags define the runtime environment:

| Flag | Description |
|------|-------------|
| `env_data64` | 64-bit data model |
| `env_littleEndian` | Little-endian byte order |
| `env_hasFPU` | Target has floating-point unit |
| `env_sharedLibsUseGlobalTable` | Shared libraries use runtime table references |

Sources: [buildspecs/j9.flags:242-287]()

### Garbage Collection Flags

These flags control the behavior of the garbage collector:

| Flag | Description |
|------|-------------|
| `gc_modronGC` | Enable Modron GC |
| `gc_modronScavenger` | Enable scavenger in Modron |
| `gc_modronConcurrentMark` | Enable concurrent mark in Modron |
| `gc_compressedPointers` | Enable compressed object pointers |
| `gc_vlhgc` | Enable Very Large Heap Garbage Collector |

Sources: [buildspecs/j9.flags:288-601]()

### Interpreter Flags

These flags control the behavior of the Java bytecode interpreter:

| Flag | Description |
|------|-------------|
| `interp_debug_support` | Include debugging support |
| `interp_gpHandler` | Enable protection fault handling |
| `interp_jitOnByDefault` | Enable JIT compiler by default |
| `interp_jniSupport` | Enable JNI support |
| `interp_verbose` | Enable verbose reporting |

Sources: [buildspecs/j9.flags:85-182]()

### Feature Flags

These flags enable or disable specific VM features:

| Flag | Description |
|------|-------------|
| `opt_cuda` | CUDA support |
| `opt_jfr` | Java Flight Recorder support |
| `opt_jitserver` | JITServer support |
| `opt_valhalla_value_types` | Project Valhalla Value Types support |
| `opt_cracSupport` | CRaC (Coordinated Restore at Checkpoint) support |
| `opt_criuSupport` | CRIU (Checkpoint/Restore In Userspace) support |

Sources: [runtime/cmake/options.cmake:127-146]()

## Platform-Specific Build Configurations

OpenJ9 supports multiple platforms with platform-specific configurations. Each platform has its own CMake cache file with specific settings.

```mermaid
graph TD
    subgraph "Platform Cache Files"
        linux_x86_64["linux_x86-64.cmake"]
        win_x86_64["win_x86-64.cmake"]
        aix_ppc_64["aix_ppc-64.cmake"]
        linux_390_64["linux_390-64.cmake"]
        zos_390_64["zos_390-64.cmake"]
        osx_x86_64["osx_x86-64.cmake"]
        linux_ppc_64_le["linux_ppc-64_le.cmake"]
    end
    
    subgraph "Compressed References"
        linux_x86_64_cmprssptrs["linux_x86-64_cmprssptrs.cmake"]
        linux_390_64_cmprssptrs["linux_390-64_cmprssptrs.cmake"]
        aix_ppc_64_cmprssptrs["aix_ppc-64_cmprssptrs.cmake"]
        zos_390_64_cmprssptrs["zos_390-64_cmprssptrs.cmake"]
    end
    
    common["common.cmake"]
    linux["linux.cmake"]
    cmprssptrs["cmprssptrs.cmake"]
    
    linux_x86_64 --> linux
    linux_390_64 --> linux
    linux_ppc_64_le --> linux
    
    linux --> common
    win_x86_64 --> common
    aix_ppc_64 --> common
    zos_390_64 --> common
    osx_x86_64 --> common
    
    linux_x86_64_cmprssptrs --> cmprssptrs
    linux_x86_64_cmprssptrs --> linux_x86_64
    
    linux_390_64_cmprssptrs --> cmprssptrs
    linux_390_64_cmprssptrs --> linux_390_64
    
    aix_ppc_64_cmprssptrs --> cmprssptrs
    aix_ppc_64_cmprssptrs --> aix_ppc_64
    
    zos_390_64_cmprssptrs --> cmprssptrs
    zos_390_64_cmprssptrs --> zos_390_64
```

Sources: [runtime/cmake/caches/]()

### Common Platform Settings

Each platform configuration includes architecture-specific flags and environment settings:

| Platform | Architecture | 64-bit | Endianness | Other key settings |
|----------|--------------|--------|------------|-------------------|
| Linux x86-64 | `J9VM_ARCH_X86` | Yes | Little | NUMA support |
| Windows x86-64 | `J9VM_ARCH_X86` | Yes | Little | Top-down allocation |
| AIX PPC-64 | `J9VM_ARCH_POWER` | Yes | Big | Global table setup |
| Linux s390-64 | `J9VM_ARCH_S390` | Yes | Big | Runtime instrumentation |
| z/OS s390-64 | `J9VM_ARCH_S390` | Yes | Big | Call via table |
| macOS x86-64 | `J9VM_ARCH_X86` | Yes | Little | Double map support |
| Linux PPC-64 LE | `J9VM_ARCH_POWER` | Yes | Little | Global table setup |

Sources: [runtime/cmake/caches/linux_x86-64.cmake](), [runtime/cmake/caches/win_x86-64.cmake](), [runtime/cmake/caches/aix_ppc-64.cmake](), [runtime/cmake/caches/linux_390-64.cmake](), [runtime/cmake/caches/zos_390-64.cmake](), [runtime/cmake/caches/osx_x86-64.cmake](), [runtime/cmake/caches/linux_ppc-64_le.cmake]()

### Compressed References Configurations

Compressed references configurations are defined in separate cache files that include both the compressed references settings and the platform-specific settings:

```cmake
include("${CMAKE_CURRENT_LIST_DIR}/cmprssptrs.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/linux_390-64.cmake")
```

Sources: [runtime/cmake/caches/linux_390-64_cmprssptrs.cmake](), [runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake](), [runtime/cmake/caches/zos_390-64_cmprssptrs.cmake]()

## Java Class Library Configuration

OpenJ9 supports multiple Java versions through Java Class Library (JCL) configurations defined in `jcl/jpp_configuration.xml`. Each configuration specifies:

- Java version compliance
- Required source paths
- Preprocessor macros
- Dependencies on other configurations

```mermaid
graph TD
    subgraph "Java Versions"
        JAVA8["Java 8"]
        JAVA11["Java 11"]
        JAVA17["Java 17"]
        JAVA21["Java 21"]
        JAVA24["Java 24"]
        JAVA25["Java 25"]
    end
    
    subgraph "JCL Configurations"
        SIDECAR18SE["SIDECAR18-SE"]
        SIDECAR18SE_OPENJ9["SIDECAR18-SE-OPENJ9"]
        JAVA11CFG["JAVA11"]
        JAVA17CFG["JAVA17"]
        JAVA21CFG["JAVA21"]
        JAVA24CFG["JAVA24"]
        JAVA25CFG["JAVA25"]
    end
    
    JAVA8 --> SIDECAR18SE
    JAVA8 --> SIDECAR18SE_OPENJ9
    
    JAVA11 --> JAVA11CFG
    JAVA17 --> JAVA17CFG
    JAVA21 --> JAVA21CFG
    JAVA24 --> JAVA24CFG
    JAVA25 --> JAVA25CFG
    
    SIDECAR18SE_OPENJ9 --> SIDECAR18SE
    JAVA11CFG --> SIDECAR18SE
    JAVA17CFG --> JAVA11CFG
    JAVA21CFG --> JAVA17CFG
    JAVA24CFG --> JAVA21CFG
    JAVA25CFG --> JAVA24CFG
```

Sources: [jcl/jpp_configuration.xml:51-242]()

Each Java version configuration includes:

1. Java version compliance setting
2. Source paths for specific modules
3. Preprocessor macro definition for `JAVA_SPEC_VERSION`
4. Dependencies on previous version configurations

Example for Java 17:

```xml
<configuration
      label="JAVA17"
      outputpath="JAVA17/src"
      flags="OPENJDK_METHODHANDLES"
      dependencies="JAVA11"
      jdkcompliance="17">
    <classpathentry kind="src" path="src/java.base/share/classes"/>
    <!-- ... other class path entries ... -->
    <parameter name="macro:define" value="JAVA_SPEC_VERSION=17"/>
    <parameter name="msg:outputdir" value="java.base/share/classes/com/ibm/oti/util"/>
    <parameter name="jxerules:outputdir" value="java/lang"/>
</configuration>
```

Sources: [jcl/jpp_configuration.xml:131-158]()

## Java Version Detection and Configuration

Java version detection is handled through several mechanisms:

1. The `j9cfg.h` header defines `JAVA_SPEC_VERSION` based on the build configuration:

```c
#define JAVA_SPEC_VERSION ${JAVA_SPEC_VERSION}
#define JAVA_SPEC_VERSION_STRING "${JAVA_SPEC_VERSION}"
```

Sources: [runtime/include/j9cfg.h.in:45-46]()

2. The `j2sever.h` header defines constants for Java versions and macros to extract version information:

```c
#define J2SE_18   ( 8 << J2SE_JAVA_SPEC_VERSION_SHIFT)
#define J2SE_V11  (11 << J2SE_JAVA_SPEC_VERSION_SHIFT)
#define J2SE_V17  (17 << J2SE_JAVA_SPEC_VERSION_SHIFT)

#define J2SE_CURRENT_VERSION (JAVA_SPEC_VERSION << J2SE_JAVA_SPEC_VERSION_SHIFT)
```

Sources: [runtime/oti/j2sever.h:43-48]()

3. Code can check the Java version at runtime with macros like `J2SE_VERSION(javaVM)` or constants like `JAVA_SPEC_VERSION`:

```c
if (J2SE_VERSION(javaVM) < J2SE_V11) {
    return JNI_TRUE;
} else {
    return JNI_FALSE;
}
```

Sources: [runtime/jcl/common/mgmtruntime.c:71-76]()

## Advanced Configuration Options

### OMR Configuration

OpenJ9 integrates with the Eclipse OMR runtime, and many configuration options are passed to OMR:

```cmake
set(OMR_GC_CONCURRENT_SCAVENGER ON CACHE BOOL "")
set(OMR_GC_IDLE_HEAP_MANAGER ON CACHE BOOL "")
set(OMR_PORT_NUMA_SUPPORT ON CACHE BOOL "")
```

Sources: [runtime/cmake/caches/common.cmake:46-49]()

### Feature-Specific Configuration

Specific features can be controlled through dedicated configuration options:

#### CRIU Support

```cmake
set(J9VM_OPT_CRIU_SUPPORT "Enables support for CRIU Java APIs")
```

Sources: [runtime/cmake/options.cmake:128]()

#### JFR Support

```cmake
set(J9VM_OPT_JFR "Add support for JFR")
```

Sources: [runtime/cmake/options.cmake:136]()

#### Valhalla Value Types

```cmake
set(J9VM_OPT_VALHALLA_VALUE_TYPES "Enables support for Project Valhalla Value Object")
set(J9VM_OPT_VALHALLA_FLATTENABLE_VALUE_TYPES "Enables support for Project Valhalla Flattenable Value Types")
```

Sources: [runtime/cmake/options.cmake:145-146]()

## Summary

The OpenJ9 build configuration system provides a flexible way to control various aspects of the JVM build. Key components include:

1. **Build Flags**: Define features and behaviors of the VM
2. **CMake Options**: Modern configuration mechanism for the build
3. **Platform-Specific Settings**: Tailor the build to specific platforms
4. **Java Version Support**: Configure for different Java versions

Understanding these configuration options is essential for customizing OpenJ9 builds and developing new features.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [buildenv/jenkins/ARTIFACTORY.md](buildenv/jenkins/ARTIFACTORY.md)
- [buildenv/jenkins/README.md](buildenv/jenkins/README.md)
- [buildenv/jenkins/common/build.groovy](buildenv/jenkins/common/build.groovy)
- [buildenv/jenkins/common/pipeline-functions.groovy](buildenv/jenkins/common/pipeline-functions.groovy)
- [buildenv/jenkins/common/variables-functions.groovy](buildenv/jenkins/common/variables-functions.groovy)
- [buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy](buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy)
- [buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy](buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy)
- [buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy](buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy)
- [buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy](buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy)
- [buildenv/jenkins/jobs/infrastructure/promote_repo.groovy](buildenv/jenkins/jobs/infrastructure/promote_repo.groovy)
- [buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy](buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy](buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy)
- [buildenv/jenkins/variables/defaults.yml](buildenv/jenkins/variables/defaults.yml)

</details>



This document describes the Continuous Integration/Continuous Deployment (CI/CD) pipeline used in Eclipse OpenJ9. It covers the build and test infrastructure, pipeline structure, supported platforms, and how automated builds are configured and executed. For build configuration options themselves, see [Build Configuration](#7.1).

## Pipeline Overview

Eclipse OpenJ9's CI/CD pipeline is built on Jenkins and manages the automated building and testing of OpenJ9 across multiple platforms, architectures, and JDK versions. The pipeline supports both regular builds (nightly and release) and pull request verification.

### High-Level Architecture

The diagram below illustrates the high-level architecture of the OpenJ9 CI/CD pipeline:

```mermaid
flowchart TD
    subgraph "Source Repositories"
        OpenJ9["OpenJ9 Repository"]
        OMR["OMR Repository"]
        OpenJDK["OpenJDK Extensions Repository"]
    end
    
    subgraph "Jenkins Pipeline"
        Trigger["Build Trigger\n(PR/Scheduled)"]
        Pipeline["Pipeline-Build-Test-All"]
        BuildJobs["Build Jobs\n(Per Platform/JDK)"]
        TestJobs["Test Jobs\n(Sanity/Extended)"]
    end
    
    subgraph "Infrastructure"
        Artifactory["Artifactory\nBinary Storage"]
        BuildNodes["Build Nodes\n(Multiple Platforms)"]
        TestNodes["Test Nodes\n(Multiple Platforms)"]
    end
    
    OpenJ9 --> Trigger
    OMR --> Trigger
    OpenJDK --> Trigger
    
    Trigger --> Pipeline
    Pipeline --> BuildJobs
    BuildJobs --> TestJobs
    BuildJobs --> Artifactory
    Artifactory --> TestJobs
    
    BuildJobs --> BuildNodes
    TestJobs --> TestNodes
```

Sources:
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:23-67]()
- [buildenv/jenkins/README.md:23-26]()
- [buildenv/jenkins/ARTIFACTORY.md:22-27]()

## Pipeline Components

The pipeline consists of several key components that work together to provide a complete build and test workflow.

### Core Pipeline Jobs

```mermaid
classDiagram
    class Pipeline_Build_Test_All {
        +Orchestration pipeline
        +Manages all builds/tests
        +Supports multi-platform
        +Handles failure notifications
    }
    
    class Build_Job {
        +Platform specific
        +JDK version specific
        +Compiles OpenJ9
        +Archives artifacts
    }
    
    class Test_Job {
        +Multiple test types
        +Platform specific
        +Downloads build artifacts
        +Reports test results
    }
    
    Pipeline_Build_Test_All --> Build_Job : triggers
    Pipeline_Build_Test_All --> Test_Job : triggers
    Build_Job ..> Test_Job : provides artifacts
```

Sources:
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:68-121]()
- [buildenv/jenkins/README.md:184-201]()

### Key Pipeline Files and Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| Pipeline-Build-Test-All | Main orchestration pipeline | `buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy` |
| Build Jobs | Compile OpenJ9 for specific platform/JDK | `buildenv/jenkins/common/build.groovy` |
| Test Jobs | Execute test suites | Referenced in pipeline-functions.groovy |
| Variables Configuration | Default settings for builds | `buildenv/jenkins/variables/defaults.yml` |
| Pipeline Functions | Common pipeline utilities | `buildenv/jenkins/common/pipeline-functions.groovy` |
| Variables Functions | Processing variable settings | `buildenv/jenkins/common/variables-functions.groovy` |

Sources:
- [buildenv/jenkins/common/pipeline-functions.groovy:23-106]()
- [buildenv/jenkins/common/build.groovy:22-64]()
- [buildenv/jenkins/variables/defaults.yml:22-65]()

## Build Pipeline Workflow

The build pipeline follows a well-defined workflow that handles source code retrieval, compilation, artifact management, and test execution.

```mermaid
flowchart TD
    Start["Start Pipeline"] --> ParseVars["Parse Variables File"]
    ParseVars --> SetRepos["Set Repository Information"]
    SetRepos --> GenerateJobs["Generate Build/Test Jobs"]
    GenerateJobs --> |"For each platform/JDK"| Build["Run Build Job"]
    Build --> |"Archive artifacts"| Artifactory["Upload to Artifactory"]
    Build --> |"For each test type"| Test["Run Test Jobs"]
    Test --> Results["Report Results"]
    
    subgraph "Build Job Details"
        B_Start["Start Build"] --> B_GetSource["Get Source Code"]
        B_GetSource --> B_Configure["Configure Build"]
        B_Configure --> B_Compile["Compile OpenJ9"]
        B_Compile --> B_Archive["Archive SDK"]
    end
    
    Build -.- B_Start
```

Sources:
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:268-418]()
- [buildenv/jenkins/common/build.groovy:303-337]()
- [buildenv/jenkins/common/pipeline-functions.groovy:369-388]()

### Build Process Stages

1. **Variable Setup**: Loads configuration from `defaults.yml` or custom variable files
2. **Source Code Retrieval**: Clones OpenJ9, OMR, and OpenJDK repositories
3. **Build Configuration**: Configures the build based on platform and JDK version
4. **Compilation**: Compiles the codebase
5. **Artifact Management**: Archives the SDK and uploads to Artifactory
6. **Test Execution**: Triggers test jobs with the built artifacts

Sources:
- [buildenv/jenkins/common/build.groovy:29-127]()
- [buildenv/jenkins/common/build.groovy:303-337]()
- [buildenv/jenkins/common/build.groovy:344-513]()

## Supported Platforms and Configurations

The CI/CD pipeline supports a comprehensive matrix of platforms, architectures, and JDK versions.

### Platform Support Matrix

| Platform | Architecture | JDK Versions | Special Configurations |
|----------|--------------|--------------|------------------------|
| Linux | x86-64 | 8, 11, 17, 21, 24, next | JITServer, Valhalla, GCC11 |
| Linux | ppc64le | 8, 11, 17, 21, 24, next | JITServer, GCC11 |
| Linux | s390x | 8, 11, 17, 21, 24, next | JITServer, GCC11 |
| Linux | aarch64 | 8, 11, 17, 21, 24, next | JITServer, GCC11 |
| AIX | ppc64 | 8, 11, 17, 21, 24, next | - |
| Windows | x86-64 | 8, 11, 17, 21, 24, next | - |
| Windows | x86-32 | 8 | - |
| macOS | x86-64 | 8, 11, 17, 21, 24, next | - |
| macOS | aarch64 | 11, 17, 21, 24, next | - |

Sources:
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:69-120]()
- [buildenv/jenkins/variables/defaults.yml:211-548]()
- [buildenv/jenkins/README.md:32-86]()

## Pull Request Builds

The pipeline provides specialized handling for Pull Request (PR) builds, allowing contributors to validate their changes before merging.

```mermaid
flowchart TD
    PR["Pull Request\nCreated/Updated"] --> Comment["Comment with\nBuild Trigger"]
    Comment --> Parse["Parse Trigger Command"]
    Parse --> JobType{"Job Type?"}
    
    JobType -->|"Compile"| Compile["Compile-only Build"]
    JobType -->|"Test"| TestLevel{"Test Level?"}
    
    TestLevel -->|"Sanity"| Sanity["Sanity Tests"]
    TestLevel -->|"Extended"| Extended["Extended Tests"]
    
    Compile --> Result["Report Results\nto GitHub"]
    Sanity --> Result
    Extended --> Result
    
    subgraph "Trigger Examples"
        Trigger1["Jenkins compile all jdk8,jdk11"]
        Trigger2["Jenkins test sanity.functional zlinux jdk8,jdk11"]
        Trigger3["Jenkins test extended.functional,extended.system plinux jdk8"]
    end
```

Sources:
- [buildenv/jenkins/README.md:27-133]()
- [buildenv/jenkins/common/build.groovy:129-262]()

### PR Build Features

- **Trigger Command**: PR builds are triggered with comments like `Jenkins compile all jdk8,jdk11`
- **Platform Selection**: Specific platforms can be targeted (e.g., `zlinux`, `plinux`, `win`)
- **Test Levels**: Different test levels can be requested (sanity, extended)
- **Test Types**: Various test types can be run (functional, openjdk, system)
- **Dependent Changes**: PR builds can incorporate changes from dependent PRs
- **Status Reporting**: Build status is reported back to GitHub

Sources:
- [buildenv/jenkins/README.md:87-133]()
- [buildenv/jenkins/common/pipeline-functions.groovy:282-367]()

## Test Pipeline

The test pipeline consists of various test suites that verify the functionality and correctness of the built SDK.

### Test Categories

| Test Level | Test Type | Description | Execution Time |
|------------|-----------|-------------|---------------|
| Sanity | Functional | Basic functional tests | Short |
| Sanity | OpenJDK | OpenJDK compatibility tests | Short |
| Sanity | System | System-level tests | Medium |
| Extended | Functional | In-depth functional tests | Long |
| Extended | OpenJDK | Extended OpenJDK tests | Long |
| Extended | System | Extended system tests | Very Long |
| Special | Various | Special test cases | Various |

Sources:
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:430-447]() 
- [buildenv/jenkins/README.md:89-95]()

### Test Execution Flow

```mermaid
flowchart TD
    BuildComplete["Build Job Complete"] --> DownloadSDK["Download SDK from Artifactory"]
    DownloadSDK --> TestSetup["Set Up Test Environment"]
    TestSetup --> RunTests["Execute Tests"]
    RunTests --> ProcessResults["Process Test Results"]
    ProcessResults --> PublishResults["Publish Test Results"]
    
    subgraph "Test Parallelization"
        TestNode1["Test Node 1"]
        TestNode2["Test Node 2"]
        TestNode3["Test Node 3"]
        TestNode4["Test Node 4"]
    end
    
    RunTests -.- TestNode1
    RunTests -.- TestNode2
    RunTests -.- TestNode3
    RunTests -.- TestNode4
```

Sources:
- [buildenv/jenkins/common/pipeline-functions.groovy:222-255]()
- [buildenv/jenkins/common/pipeline-functions.groovy:430-447]()

## Artifact Management

Artifacts (built SDKs, test libraries) are managed through Artifactory, which provides storage and retrieval services for the pipeline.

### Artifactory Integration

```mermaid
flowchart TD
    Build["Build Job"] -->|"Upload SDK"| Upload["Upload to Artifactory"]
    Upload --> Store["Store in Repository"]
    Store --> Cleanup["Periodic Cleanup"]
    
    Test["Test Job"] -->|"Download SDK"| Download["Download from Artifactory"]
    Store --> Download
    
    subgraph "Artifactory Structure"
        Repo["ci-openj9 Repository"]
        JobFolders["Job-specific Folders"]
        BuildIds["Build ID Folders"]
    end
    
    Upload -.- Repo
    Repo --- JobFolders
    JobFolders --- BuildIds
```

Sources:
- [buildenv/jenkins/common/build.groovy:416-499]()
- [buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy:22-177]()
- [buildenv/jenkins/ARTIFACTORY.md:22-27]()

### Artifact Retention

- Artifacts are stored in Artifactory with a configured retention period
- Cleanup jobs automatically remove old artifacts
- Two cleanup modes exist:
  - TIME: Delete artifacts older than a specified number of days
  - COUNT: Keep a specific number of recent artifacts per job

Sources:
- [buildenv/jenkins/ARTIFACTORY.md:557-673]()
- [buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy:59-73]()
- [buildenv/jenkins/variables/defaults.yml:74-84]()

## Infrastructure and Maintenance

Several maintenance jobs support the CI/CD infrastructure to ensure it operates efficiently.

### Reference Repository Management

```mermaid
flowchart TD
    Update["Update-Reference-Repos Job"] -->|"On Build Nodes"| BuildNodes["Build Node Git Caches"]
    Update -->|"On Test Nodes"| TestNodes["Test Node Git Caches"]
    
    subgraph "Cached Repositories"
        OpenJ9Repo["OpenJ9"]
        OMRRepo["OMR"]
        OpenJDKRepos["OpenJDK Extensions"]
        AQATests["AQA Tests"]
    end
    
    BuildNodes --- OpenJ9Repo
    BuildNodes --- OMRRepo
    BuildNodes --- OpenJDKRepos
    TestNodes --- OpenJ9Repo
    TestNodes --- AQATests
```

Sources:
- [buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy:22-61]()
- [buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy:197-223]()

### Node Cleanup

- Regular cleanup of build and test nodes to free disk space
- Removal of temporary test artifacts
- Maintenance of shared memory on platforms like macOS

Sources:
- [buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy:22-61]()
- [buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy:124-170]()

## Pipeline Implementation Details

### Key Components and Files

The CI/CD pipeline is implemented through several key files and components:

1. **Pipeline-Build-Test-All.groovy**: Main orchestration pipeline that manages builds across platforms
2. **Pipeline_Template.groovy**: Template for individual pipeline jobs
3. **build.groovy**: Contains functions for building OpenJ9
4. **pipeline-functions.groovy**: Provides utilities for pipeline operations
5. **variables-functions.groovy**: Handles variable processing and configuration
6. **defaults.yml**: Default configuration for builds

Sources:
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:22-67]()
- [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy:22-49]()
- [buildenv/jenkins/common/build.groovy:22-64]()
- [buildenv/jenkins/common/pipeline-functions.groovy:22-137]()
- [buildenv/jenkins/common/variables-functions.groovy:22-197]()
- [buildenv/jenkins/variables/defaults.yml:22-65]()

### Configuration and Customization

The pipeline is highly configurable through parameters and YAML configuration. Key configuration areas include:

1. **Repository Configuration**: OpenJ9, OMR, and OpenJDK repository URLs and branches
2. **Platform Specifications**: Settings for each platform (Linux, Windows, AIX, macOS)
3. **Build Environment**: Compiler options, tools, and environment variables
4. **Test Configuration**: Test types, levels, and execution parameters
5. **Artifactory Settings**: Repository configuration and cleanup policies

Sources:
- [buildenv/jenkins/variables/defaults.yml:22-193]()
- [buildenv/jenkins/variables/defaults.yml:211-548]()
- [buildenv/jenkins/common/variables-functions.groovy:264-395]()

## Conclusion

Eclipse OpenJ9's CI/CD pipeline provides a comprehensive system for building and testing OpenJ9 across a wide range of platforms, architectures, and JDK versions. The pipeline supports both regular development through nightly/release builds and pull request verification, ensuring code quality and compatibility. The infrastructure is designed to be flexible, configurable, and maintainable, with dedicated jobs for artifact management and system maintenance.