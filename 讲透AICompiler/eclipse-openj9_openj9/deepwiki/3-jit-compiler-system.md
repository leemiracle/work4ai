<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 3 JIT Compiler System · fetched 2026-11-17 -->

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

