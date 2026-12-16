<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 11 PANDA Extensions · fetched 2026-11-16 -->

# PANDA Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.objs](Makefile.objs)
- [Makefile.target](Makefile.target)
- [configure](configure)
- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
- [crypto/Makefile.objs](crypto/Makefile.objs)
- [crypto/random-platform.c](crypto/random-platform.c)
- [default-configs/sparc-softmmu.mak](default-configs/sparc-softmmu.mak)
- [docs/qemu-ga-ref.texi](docs/qemu-ga-ref.texi)
- [docs/qemu-qmp-ref.texi](docs/qemu-qmp-ref.texi)
- [docs/qemu_logo.pdf](docs/qemu_logo.pdf)
- [exec.c](exec.c)
- [hw/i386/kvmvapic.c](hw/i386/kvmvapic.c)
- [hw/net/vmware_utils.h](hw/net/vmware_utils.h)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/user/abitypes.h](include/exec/user/abitypes.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [include/qom/cpu.h](include/qom/cpu.h)
- [memory.c](memory.c)
- [qemu-doc.texi](qemu-doc.texi)
- [qemu-img-cmds.hx](qemu-img-cmds.hx)
- [qemu-img.c](qemu-img.c)
- [qemu-img.texi](qemu-img.texi)
- [qemu-options.hx](qemu-options.hx)
- [qemu-tech.texi](qemu-tech.texi)
- [qom/cpu.c](qom/cpu.c)
- [rules.mak](rules.mak)
- [softmmu_template.h](softmmu_template.h)
- [tcg/tci/README](tcg/tci/README)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/prom-env-test.c](tests/prom-env-test.c)
- [tests/tcg/README](tests/tcg/README)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [ui/spice-core.c](ui/spice-core.c)
- [user-exec.c](user-exec.c)
- [vl.c](vl.c)

</details>



PANDA (Platform for Architecture-Neutral Dynamic Analysis) extends QEMU with comprehensive dynamic analysis capabilities. This page explains the core extension mechanisms that PANDA adds to QEMU, focusing on the plugin architecture, callback system, record and replay functionality, and instrumentation capabilities.

## Core Architecture

PANDA extends QEMU by adding analysis capabilities at key points in the emulation process. It maintains the basic execution model of QEMU while introducing hooks and extensions that allow for sophisticated dynamic analysis.

```mermaid
flowchart TD
    subgraph "QEMU Core"
        QEMUCore["QEMU Emulation Core"]
        CPUExec["CPU Execution"]
        MemOps["Memory Operations"]
        TCG["TCG Translation"]
        Devices["Device Emulation"]
    end

    subgraph "PANDA Extensions"
        PANDACore["PANDA Core"]
        PluginSystem["Plugin System"]
        Callbacks["Callback Framework"]
        RecordReplay["Record & Replay"]
        LLVM["LLVM Support (Optional)"]
    end

    QEMUCore --- PANDACore
    CPUExec --- Callbacks
    MemOps --- Callbacks
    TCG --- Callbacks
    
    PANDACore --> PluginSystem
    PANDACore --> Callbacks
    PANDACore --> RecordReplay
    PANDACore --> LLVM
    
    subgraph "Analysis Plugins"
        TaintAnalysis["Taint Analysis"]
        CallstackAnalysis["Callstack Analysis"]
        MemoryAnalysis["Memory Analysis"]
        OSIntrospection["OS Introspection"]
    end
    
    PluginSystem --> TaintAnalysis
    PluginSystem --> CallstackAnalysis
    PluginSystem --> MemoryAnalysis
    PluginSystem --> OSIntrospection
```

Sources: [vl.c:151-167](), [exec.c:646-704](), [cpu-exec.c:37-48]()

## Plugin Architecture

The plugin architecture is the foundation of PANDA's extensibility. Plugins are dynamically loadable modules that implement specific analysis techniques using PANDA's callback interfaces.

```mermaid
flowchart LR
    subgraph "PANDA Core"
        PluginAPI["Plugin API"]
        PluginManager["Plugin Manager"]
        CallbackRegistration["Callback Registration"]
    end
    
    subgraph "Plugin Loading Process"
        LoadPlugin["panda_load_plugin()"]
        RegisterCallbacks["Register Callbacks"]
        InitPlugin["Plugin Initialization"]
        RunAnalysis["Run Analysis"]
        UnloadPlugin["panda_unload_plugins()"]
    end
    
    PluginManager -->|"Manages"| LoadPlugin
    LoadPlugin -->|"1. Load Plugin"| RegisterCallbacks
    RegisterCallbacks -->|"2. Register"| CallbackRegistration
    RegisterCallbacks -->|"3. Initialize"| InitPlugin
    InitPlugin -->|"4. Execute"| RunAnalysis
    RunAnalysis -.->|"5. Cleanup"| UnloadPlugin
    
    subgraph "Plugin Examples"
        Taint["Taint Analysis"]
        Syscalls["Syscall Tracing"]
        MemTrace["Memory Tracing"]
        CustomAnalysis["Custom Analysis"]
    end
    
    PluginAPI -.->|"Extends"| Taint
    PluginAPI -.->|"Extends"| Syscalls
    PluginAPI -.->|"Extends"| MemTrace
    PluginAPI -.->|"Extends"| CustomAnalysis
```

PANDA's plugin system is implemented with the following key functions:

- `panda_load_plugin`: Loads a plugin from disk and initializes it
- `panda_unload_plugins`: Unloads all registered plugins
- `panda_plugin_path`: Retrieves the path to a plugin

Plugins in PANDA are dynamically loadable modules (.so files) that register callbacks to intercept execution at various points. Each plugin typically focuses on a specific analysis capability.

Sources: [vl.c:153-155](), [Makefile.target:280-293](), [configure:269-284]()

## Callback System

The callback system is the central mechanism for extending QEMU's functionality in PANDA. It allows plugins to register callbacks at various points in the emulation process, enabling interception and analysis without modifying QEMU's core.

```mermaid
flowchart TD
    subgraph "QEMU Execution Points"
        BlockTranslation["Block Translation"]
        BlockExecution["Block Execution"]
        Instruction["Instruction Execution"]
        MemoryOp["Memory Operations"]
        ExceptionHandling["Exception Handling"]
        VirtualDevice["Virtual Device I/O"]
    end
    
    subgraph "PANDA Callback Types"
        BeforeBlockExec["before_block_exec"]
        AfterBlockExec["after_block_exec"]
        BeforeBlockTranslate["before_block_translate"]
        AfterBlockTranslate["after_block_translate"]
        MemoryRead["mem_read"]
        MemoryWrite["mem_write"]
        VMShutdown["vm_shutdown"]
        MachineInit["machine_init"]
    end
    
    BlockTranslation -->|"Intercept"| BeforeBlockTranslate
    BlockTranslation -->|"Intercept"| AfterBlockTranslate
    BlockExecution -->|"Intercept"| BeforeBlockExec
    BlockExecution -->|"Intercept"| AfterBlockExec
    MemoryOp -->|"Intercept"| MemoryRead
    MemoryOp -->|"Intercept"| MemoryWrite
    
    subgraph "Callback Registration"
        RegisterCallback["Register Callback"]
        CallbackDispatch["Callback Dispatcher"]
        InvokeCallback["Invoke Callback"]
    end
    
    BeforeBlockExec -->|"Triggers"| CallbackDispatch
    AfterBlockExec -->|"Triggers"| CallbackDispatch
    MemoryRead -->|"Triggers"| CallbackDispatch
    MemoryWrite -->|"Triggers"| CallbackDispatch
    
    CallbackDispatch -->|"Calls"| InvokeCallback
    RegisterCallback -->|"Adds to"| CallbackDispatch
```

The callback system is implemented in PANDA with the following functions:

- `panda_callbacks_after_machine_init`: Executes registered callbacks after the machine is initialized
- `panda_callbacks_pre_shutdown`: Executes registered callbacks before VM shutdown
- `panda_callbacks_main_loop_wait`: Executes registered callbacks during the main loop wait

Callbacks can be registered at various points in the execution flow, including:

- Before/after translation block execution
- Before/after translation block translation
- Memory read/write operations
- Machine initialization/shutdown
- Main loop iterations

Sources: [vl.c:157-159](), [cpu-exec.c:187-188](), [exec.c:646-704]()

## Record and Replay

Record and replay is a fundamental feature of PANDA that enables deterministic analysis. It records a VM execution trace and allows exact replay of that execution, making it possible to perform complex analyses consistently.

```mermaid
flowchart LR
    subgraph "Recording Phase"
        RecordStart["Start Recording"]
        NondeterministicEvents["Track Nondeterministic Events"]
        LogEvents["Log Events to Trace"]
        RecordStop["Stop Recording"]
    end
    
    subgraph "Replay Phase"
        ReplayStart["Start Replay"]
        LoadTrace["Load Execution Trace"]
        ReplayExecution["Replay Execution"]
        ReplayStop["Stop Replay"]
    end
    
    subgraph "Analysis During Replay"
        PluginAnalysis["Plugin Analysis"]
        TaintTracking["Taint Tracking"]
        InstructionTracing["Instruction Tracing"]
        CustomInstrumentation["Custom Instrumentation"]
    end
    
    RecordStart --> NondeterministicEvents
    NondeterministicEvents --> LogEvents
    LogEvents --> RecordStop
    
    RecordStop -.->|"Trace File"| LoadTrace
    
    ReplayStart --> LoadTrace
    LoadTrace --> ReplayExecution
    ReplayExecution --> ReplayStop
    
    ReplayExecution -->|"Enables"| PluginAnalysis
    PluginAnalysis --> TaintTracking
    PluginAnalysis --> InstructionTracing
    PluginAnalysis --> CustomInstrumentation
    
    subgraph "Recorded Events"
        Interrupts["Interrupts"]
        InputEvents["Input Events"]
        TimerEvents["Timer Events"]
        DeviceIO["Device I/O"]
    end
    
    NondeterministicEvents -->|"Captures"| Interrupts
    NondeterministicEvents -->|"Captures"| InputEvents
    NondeterministicEvents -->|"Captures"| TimerEvents
    NondeterministicEvents -->|"Captures"| DeviceIO
```

Record and replay in PANDA is implemented with the following key components:

- `rr_log_all.h`: Header file containing record and replay definitions
- `rr_log.h`: Core record and replay functionality
- Global variables like `replay_name` and `panda_snap_name` for managing recording state

The record and replay system works by:

1. Recording all non-deterministic events during execution (e.g., interrupts, device I/O)
2. Storing these events in a log file
3. During replay, the system reads the log file and reintroduces the recorded events at the same points in execution
4. This ensures that replay executes exactly the same instruction sequence as the recording

Sources: [vl.c:169-173](), [cpu-exec.c:187-188](), [panda/rr/rr_log_all.h]()

## LLVM Support

PANDA includes optional LLVM support which provides more sophisticated analysis capabilities by leveraging LLVM's intermediate representation (IR) and optimization framework.

```mermaid
flowchart TB
    subgraph "PANDA TCG/LLVM Integration"
        TCG["TCG (Tiny Code Generator)"]
        LLVMTranslator["TCG to LLVM Translator"]
        LLVMOptimization["LLVM Optimization"]
        LLVMExecution["LLVM JIT Execution"]
    end
    
    subgraph "Analysis Capabilities"
        DataflowAnalysis["Dataflow Analysis"]
        StaticAnalysis["Static Analysis on IR"]
        DynamicInstrumentation["Dynamic Instrumentation"]
        PreciseTaint["Precise Taint Tracking"]
    end
    
    TCG -->|"Translates to"| LLVMTranslator
    LLVMTranslator -->|"Generates"| LLVMOptimization
    LLVMOptimization -->|"Compiles"| LLVMExecution
    
    LLVMOptimization -->|"Enables"| DataflowAnalysis
    LLVMOptimization -->|"Enables"| StaticAnalysis
    LLVMExecution -->|"Supports"| DynamicInstrumentation
    LLVMExecution -->|"Supports"| PreciseTaint
    
    subgraph "Configuration"
        ConfigLLVM["CONFIG_LLVM flag"]
        GenerateLLVM["generate_llvm flag"]
        ExecuteLLVM["execute_llvm flag"]
    end
    
    ConfigLLVM -->|"Enables"| LLVMTranslator
    GenerateLLVM -->|"Controls"| LLVMTranslator
    ExecuteLLVM -->|"Controls"| LLVMExecution
```

LLVM support in PANDA is controlled by:

- `CONFIG_LLVM`: Configuration flag that enables LLVM support
- `generate_llvm`: Flag that controls whether LLVM IR is generated
- `execute_llvm`: Flag that controls whether LLVM execution is used

LLVM integration allows more sophisticated analyses by:

1. Translating TCG operations to LLVM IR
2. Applying LLVM optimizations to the IR
3. Instrumenting the IR for analysis
4. Using LLVM's JIT capabilities for execution

Sources: [cpu-exec.c:42-48](), [cpu-exec.c:204-217](), [configure:270-273]()

## Memory Instrumentation

PANDA provides comprehensive memory instrumentation capabilities, allowing precise tracking and analysis of all memory accesses within the guest system.

```mermaid
flowchart LR
    subgraph "Memory Access Types"
        ReadAccess["Read Access"]
        WriteAccess["Write Access"]
        Execution["Code Execution"]
    end
    
    subgraph "Memory Callbacks"
        MemRead["mem_read"]
        MemWrite["mem_write"]
        PhysMemAccess["phys_mem_access"]
        VirtMemAccess["virt_mem_access"]
    end
    
    subgraph "Analysis Capabilities"
        TaintPropagation["Taint Propagation"]
        UseDef["Use-Def Tracking"]
        ShadowMemory["Shadow Memory"]
        MemoryWatching["Memory Watching"]
    end
    
    ReadAccess -->|"Triggers"| MemRead
    WriteAccess -->|"Triggers"| MemWrite
    ReadAccess -->|"Triggers"| PhysMemAccess
    WriteAccess -->|"Triggers"| PhysMemAccess
    ReadAccess -->|"Triggers"| VirtMemAccess
    WriteAccess -->|"Triggers"| VirtMemAccess
    
    MemRead -->|"Enables"| TaintPropagation
    MemWrite -->|"Enables"| TaintPropagation
    MemRead -->|"Supports"| UseDef
    MemWrite -->|"Supports"| UseDef
    PhysMemAccess -->|"Supports"| ShadowMemory
    VirtMemAccess -->|"Supports"| MemoryWatching
```

Memory instrumentation in PANDA:

- Captures all memory read and write operations
- Provides physical and virtual memory address translations
- Enables taint tracking by following data flow through memory
- Allows monitoring specific memory regions for accesses

The memory callback system includes:

- Memory read/write callbacks at the TCG level
- Physical memory access callbacks
- Virtual memory access callbacks with address translation

Sources: [exec.c:646-704](), [memory.c:34-36](), [cputlb.c]()

## Putting It All Together: Analysis Workflow

A typical workflow for using PANDA for dynamic analysis involves:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PANDA as "PANDA System"
    participant Plugins as "Analysis Plugins"
    participant RecReplay as "Record/Replay"
    participant VM as "Guest VM"
    
    User->>PANDA: Start PANDA with target VM
    User->>PANDA: Load analysis plugins
    
    alt Recording Mode
        User->>RecReplay: Begin recording
        RecReplay->>VM: Start VM execution
        VM->>RecReplay: Generate execution trace
        VM-->>PANDA: VM execution completes
        RecReplay->>User: Save execution trace
    else Replay Mode
        User->>RecReplay: Load execution trace
        User->>Plugins: Configure analysis
        RecReplay->>VM: Replay execution
        VM->>Plugins: Trigger analysis callbacks
        Plugins->>Plugins: Perform analysis
        Plugins-->>User: Analysis results
    end
```

Sources: [vl.c:151-173](), [cpu-exec.c:187-198](), [memory.c:34-39]()

## Plugin Types and Examples

PANDA supports various types of plugins for different analysis purposes:

| Plugin Type | Purpose | Example Plugins |
|-------------|---------|----------------|
| Instrumentation | Basic instrumentation and monitoring | syscalls2, asidstory |
| Taint Analysis | Tracking information flow | taint2, tstringsearch |
| System Introspection | OS-level understanding | osi, wintrospection |
| Record/Replay | Managing execution recording | replaymovie |
| Memory Analysis | Analyzing memory access | memsavep, memstrings |
| Network Analysis | Analyzing network traffic | network, netstats |

Plugin development follows a consistent pattern:

1. Register callbacks for events of interest
2. Process data in callback handlers
3. Optionally expose plugin-specific APIs
4. Clean up resources when unloaded

Sources: [Makefile.target:280-297](), [vl.c:153-155]()

## Conclusion

PANDA Extensions provide a powerful framework for dynamic analysis by extending QEMU with a plugin architecture, comprehensive callback system, record and replay functionality, and fine-grained instrumentation capabilities. These extensions enable sophisticated analyses that would be difficult or impossible with standard QEMU, making PANDA a valuable tool for security researchers, reverse engineers, and system analysts.

For information about specific analysis techniques implemented using PANDA, see [Analysis Techniques](#11.3). For details about the plugin architecture, see [Plugin Architecture](#11.1). For more on record and replay functionality, see [Recording and Replay](#11.2).

---

