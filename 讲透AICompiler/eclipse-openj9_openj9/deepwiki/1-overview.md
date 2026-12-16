<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 1 Overview · fetched 2026-11-17 -->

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

