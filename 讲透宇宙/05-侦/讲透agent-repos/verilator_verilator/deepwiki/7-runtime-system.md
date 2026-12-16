<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 7 Runtime System · fetched 2026-11-19 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



The Runtime System provides the infrastructure that supports generated simulation models during execution. This includes the core simulation context, threading support, external interfaces (VPI/DPI), tracing capabilities, and simulation lifecycle management. The runtime system bridges between the generated C++ code from Verilator's backend (see [Code Generation](#6)) and the actual execution environment where simulations run.

For information about the code generation that produces models using this runtime, see [Code Generation](#6). For details about the build system that integrates runtime libraries, see [Build System Integration](#8.1).

## Core Runtime Architecture

The runtime system is built around several key components that work together to provide a complete simulation environment:

```mermaid
graph TB
    subgraph "Generated Model"
        MODEL["VerilatedModel"]
        SYMS["VerilatedSyms"]
    end
    
    subgraph "Core Runtime (verilated.cpp/h)"
        CONTEXT["VerilatedContext"]
        CONTEXTIMPL["VerilatedContextImp"]
        MUTEX["VerilatedMutex"]
        RNG["VlRNG"]
    end
    
    subgraph "External Interfaces"
        VPI["VerilatedVpi<br/>(verilated_vpi.cpp)"]
        DPI["DPI Interface<br/>(verilated_dpi.cpp)"]
    end
    
    subgraph "Execution Support"
        THREADS["VlThreadPool<br/>(verilated_threads.cpp)"]
        MSGQUEUE["VerilatedEvalMsgQueue"]
        PROFILER["VlExecutionProfiler"]
    end
    
    subgraph "Tracing & Analysis"
        TRACEBASE["VerilatedTraceBaseC"]
        VCD["VerilatedVcdC"]
        FST["VerilatedFstC"]
        COV["VerilatedCovContext"]
    end
    
    subgraph "Utilities"
        SAVE["VerilatedSave"]
        SCOPE["VerilatedScope"]
        VAR["VerilatedVar"]
    end
    
    MODEL --> CONTEXT
    MODEL --> SYMS
    CONTEXT --> CONTEXTIMPL
    CONTEXT --> THREADS
    CONTEXT --> COV
    SYMS --> VPI
    SYMS --> SCOPE
    SCOPE --> VAR
    THREADS --> MSGQUEUE
    THREADS --> PROFILER
    TRACEBASE --> VCD
    TRACEBASE --> FST
    CONTEXT --> TRACEBASE
    CONTEXT --> SAVE
    
    CONTEXT -.-> MUTEX
    CONTEXT -.-> RNG
```

**Core Runtime Architecture Overview**

Sources: [include/verilated.h:1-100](), [include/verilated.cpp:1-100](), [include/verilated_imp.h:1-50]()

## Core Infrastructure

The `Verilated` static class, defined in [include/verilated.h](), provides global state management and utility functions for the Verilated runtime. It handles assertion reporting, global configuration, and thread-local storage for simulation contexts. The `verilated.cpp` file contains the implementation of these core routines, including user-overridable functions like `vl_finish()`, `vl_stop()`, and `vl_fatal()` for handling SystemVerilog system tasks [include/verilated.cpp:165-183](). The `verilatedos.h` header provides OS abstraction and compiler-specific pragmas for portability and optimization [include/verilatedos.h:32-162]().

For details, see [Core Infrastructure](#7.1).

Sources: [include/verilated.h:1-28](), [include/verilated.cpp:1-25](), [include/verilated.cpp:165-183](), [include/verilatedos.h:32-162]()

## Context and Model Classes

The simulation state and model hierarchy are managed by `VerilatedContext` and `VerilatedModel`. `VerilatedContext` holds global simulation state, including time, random number generators, and error flags [include/verilated.h:93-94](). `VerilatedModel` is the base class for the generated top-level module, providing an interface to interact with the simulation. `VerilatedSyms` manages the symbol table for the generated model, allowing hierarchical access to internal signals and scopes [include/verilated.h:30-32](). `VerilatedScope` provides a mechanism to navigate the design hierarchy at runtime [include/verilated.h:101](). The `EmitCSyms` class in the compiler is responsible for generating the C++ code that populates these symbol tables [src/V3EmitCSyms.cpp:34-36]().

For details, see [Context and Model Classes](#7.2).

Sources: [include/verilated.h:93-102](), [src/V3EmitCSyms.cpp:34-36]()

## Data Types

The `verilated_types.h` header defines C++ data types used to represent SystemVerilog constructs. This includes `CData`, `SData`, `IData`, `QData` for fixed-width integers, and `VlWide` for wide vectors [include/verilated.h:123-126](). It also defines `VlQueue`, `VlAssocArray`, `VlUnpacked` for SystemVerilog queues, associative arrays, and unpacked arrays, respectively. `VlRNG` and `VlRandC` support SystemVerilog randomization, while `VlProcess` and `VlEvent` manage concurrent processes and events.

For details, see [Data Types](#7.3).

Sources: [include/verilated.h:123-126]()

## Threading and Parallelism Support

The runtime provides comprehensive multi-threading support through thread pools and message passing:

```mermaid
graph TB
    subgraph "Thread Pool Management"
        THREADPOOL["VlThreadPool"]
        MTASKVERTEX["VlMTaskVertex"]
        EXECPROFILE["VlExecutionProfiler"]
    end
    
    subgraph "Message Passing"
        EVALMSGQUEUE["VerilatedEvalMsgQueue"]
        THREADMSGQUEUE["VerilatedThreadMsgQueue"]
        VERILATEDMSG["VerilatedMsg"]
    end
    
    subgraph "Synchronization"
        MTASKMUTEX["std::atomic<uint32_t>"]
        CONDITION["std::condition_variable_any"]
        YIELDS["s_yields counter"]
    end
    
    subgraph "Execution Control"
        SELFP["VlSelfP (void*)"]
        EXECFNP["VlExecFnp"]
        MTASKID["mtaskId()"]
    end
    
    THREADPOOL --> MTASKVERTEX
    THREADPOOL --> EXECPROFILE
    MTASKVERTEX --> MTASKMUTEX
    MTASKVERTEX --> YIELDS
    EVALMSGQUEUE --> CONDITION
    EVALMSGQUEUE --> VERILATEDMSG
    THREADMSGQUEUE --> VERILATEDMSG
    VERILATEDMSG --> MTASKID
    EXECFNP --> SELFP
```

**Threading Architecture and Message Passing**

The `verilated_threads.cpp/h` files implement the threading infrastructure. `VlThreadPool` manages worker threads, and `VlMTaskVertex` represents tasks in a dependency graph for parallel evaluation. Message passing between threads is handled by `VerilatedEvalMsgQueue` and `VerilatedThreadMsgQueue`, ensuring thread-safe communication and synchronization [include/verilated_imp.h:54-177](). `VerilatedMsg` encapsulates the callback to be executed [include/verilated_imp.h:55-81]().

For details, see [Threading and Parallelism](#7.4).

Sources: [include/verilated_imp.h:54-177](), [include/verilated_imp.h:55-81]()

## Timing Runtime

The `verilated_timing.cpp/h` files provide runtime support for SystemVerilog timing controls. This includes `VlCoroutineHandle` for managing coroutines generated from `always_ff` and `always_latch` blocks, `VlDelayScheduler` for `$monitor` and other delayed events, `VlTriggerScheduler` for event-driven scheduling, and `VlForkSync` for `fork/join` synchronization. These components ensure correct event ordering and timing behavior during simulation.

For details, see [Timing Runtime](#7.5).

Sources: [include/verilated.cpp:1-50]()

## VPI Interface

The `verilated_vpi.cpp/h` files implement the IEEE 1364 Verilog Procedural Interface (VPI). This allows external C/C++ code to interact with the Verilated model, querying and setting signal values, registering callbacks, and traversing the design hierarchy. The implementation provides `vpiHandle` objects for accessing simulation elements, such as `VerilatedVpio` [include/verilated_vpi.cpp:92-155](), and supports various VPI functions for introspection and control, including callback registration via `vpi_register_cb` [test_regress/t/t_vpi_var.cpp:180]() and namespace grouping in `VerilatedVpi` [include/verilated_vpi.h:41-70]().

For details, see [VPI Interface](#7.6).

Sources: [include/verilated_vpi.cpp:92-155](), [test_regress/t/t_vpi_var.cpp:180](), [include/verilated_vpi.h:41-70]()

## DPI Interface

The `verilated_dpi.cpp/h` files provide the runtime implementation for the SystemVerilog Direct Programming Interface (DPI). This enables direct calls between SystemVerilog and C/C++ code. It supports both `DPI-C import` (SystemVerilog calling C/C++) and `DPI-C export` (C/C++ calling SystemVerilog) functions, facilitating interoperability between the HDL model and external C/C++ functions.

For details, see [DPI Interface](#7.7).

Sources: [include/verilated.h:1-28]()

## Tracing Infrastructure

The runtime supports multiple trace formats through a unified tracing infrastructure:

```mermaid
graph TB
    subgraph "Trace Base Classes"
        TRACEBASE["VerilatedTraceBaseC"]
        TRACE["VerilatedTrace<T_Trace, T_Buffer>"]
        TRACEBUF["VerilatedTraceBuffer<T_Buffer>"]
    end
    
    subgraph "VCD Implementation"
        VCD["VerilatedVcd"]
        VCDBUF["VerilatedVcdBuffer"]
        VCDFILE["VerilatedVcdFile"]
    end
    
    subgraph "FST Implementation"  
        FST["VerilatedFst"]
        FSTBUF["VerilatedFstBuffer"]
        FSTWRITER["fst::Writer"]
    end
    
    subgraph "Trace Operations"
        DECLARE["decl*() methods"]
        EMIT["emit*() methods"]
        TIMECHANGE["emitTimeChange()"]
        FLUSH["flush()"]
    end
    
    TRACEBASE --> TRACE
    TRACE --> TRACEBUF
    TRACE --> VCD
    TRACE --> FST
    VCD --> VCDBUF
    VCD --> VCDFILE
    FST --> FSTBUF
    FST --> FSTWRITER
    
    TRACE --> DECLARE
    TRACE --> EMIT
    TRACE --> TIMECHANGE
    TRACE --> FLUSH
```

**Tracing System Architecture**

The tracing infrastructure, defined in `verilated_trace.h`, provides a generic framework for waveform dumping. `VerilatedVcdC` and `VerilatedFstC` are concrete implementations for VCD and FST formats, respectively [include/verilated_vcd_c.h:38-158](), [include/verilated_fst_c.h:38-60](). `VerilatedVcd` manages VCD file operations, including opening, writing, and rollover [include/verilated_vcd_c.cpp:78-191](). `VerilatedFst` uses the `fst::Writer` for FST output [include/verilated_fst_c.cpp:75-105](). This system manages trace buffer allocation, signal declaration, and efficient writing of waveform data, often utilizing offload worker threads for asynchronous I/O to minimize simulation performance impact.

For details, see [Tracing Infrastructure](#7.8).

Sources: [include/verilated_vcd_c.h:38-158](), [include/verilated_fst_c.h:38-60](), [include/verilated_vcd_c.cpp:78-191](), [include/verilated_fst_c.cpp:75-105]()

## Coverage Runtime

The `verilated_cov.cpp/h` files implement the runtime support for SystemVerilog functional coverage. `VerilatedCovContext` manages the collection and storage of coverage data, including coverage item registration and counter updates [include/verilated_cov.h:38-142](). `VerilatedCovImp` is the internal implementation class that handles the mapping of coverage items to unique keys and values [include/verilated_cov.cpp:101-181](). This system allows for the generation of coverage reports, providing insights into the tested aspects of the design.

For details, see [Coverage Runtime](#7.9).

Sources: [include/verilated_cov.h:38-142](), [include/verilated_cov.cpp:101-181]()

---

