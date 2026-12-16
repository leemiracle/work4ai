<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 2 VM Core Architecture · fetched 2026-11-17 -->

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

