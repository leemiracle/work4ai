<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 4 CPU Models · fetched 2026-11-19 -->

# CPU Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpu/BaseCPU.py](src/cpu/BaseCPU.py)
- [src/cpu/base.cc](src/cpu/base.cc)
- [src/cpu/base.hh](src/cpu/base.hh)
- [src/cpu/checker/cpu.hh](src/cpu/checker/cpu.hh)
- [src/cpu/checker/cpu_impl.hh](src/cpu/checker/cpu_impl.hh)
- [src/cpu/exec_context.hh](src/cpu/exec_context.hh)
- [src/cpu/inst_res.hh](src/cpu/inst_res.hh)
- [src/cpu/minor/exec_context.hh](src/cpu/minor/exec_context.hh)
- [src/cpu/minor/execute.cc](src/cpu/minor/execute.cc)
- [src/cpu/minor/stats.cc](src/cpu/minor/stats.cc)
- [src/cpu/minor/stats.hh](src/cpu/minor/stats.hh)
- [src/cpu/o3/O3CPU.py](src/cpu/o3/O3CPU.py)
- [src/cpu/o3/cpu.cc](src/cpu/o3/cpu.cc)
- [src/cpu/o3/cpu.hh](src/cpu/o3/cpu.hh)
- [src/cpu/o3/dyn_inst.cc](src/cpu/o3/dyn_inst.cc)
- [src/cpu/o3/dyn_inst.hh](src/cpu/o3/dyn_inst.hh)
- [src/cpu/simple/atomic.cc](src/cpu/simple/atomic.cc)
- [src/cpu/simple/atomic.hh](src/cpu/simple/atomic.hh)
- [src/cpu/simple/base.cc](src/cpu/simple/base.cc)
- [src/cpu/simple/base.hh](src/cpu/simple/base.hh)
- [src/cpu/simple/exec_context.hh](src/cpu/simple/exec_context.hh)
- [src/cpu/simple/timing.cc](src/cpu/simple/timing.cc)
- [src/cpu/simple/timing.hh](src/cpu/simple/timing.hh)

</details>



## Purpose and Scope

This document describes gem5's CPU model hierarchy, which provides multiple processor core implementations with varying levels of detail and accuracy. The CPU models range from simple functional models to detailed out-of-order superscalar processors. This page provides a high-level overview of the CPU architectures available in gem5, the common `BaseCPU` infrastructure, and the main CPU model categories.

For detailed explanations, see the child pages:
- [BaseCPU and CPU Class Hierarchy](#4.1)
- [Simple CPU Models](#4.2)
- [Out-of-Order (O3) CPU](#4.3)
- [ExecContext and CPU-ISA Interface](#4.4)
- [Minor CPU and Branch Prediction](#4.5)
- [KVM CPU and Hardware Virtualization](#4.6)

---

## CPU Model Class Hierarchy

gem5 organizes its CPU models in a class hierarchy, rooted at the abstract `BaseCPU` class. This hierarchy supports a range of CPU model complexities and simulation accuracies. 

### Overview Diagram: CPU Model Inheritance

```mermaid
classDiagram
    class BaseCPU {
        +int _cpuId
        +ThreadID numThreads
        +System* system
        +BaseMMU* mmu
        +vector~ThreadContext*~ threadContexts
        +activateContext(ThreadID)
        +suspendContext(ThreadID)
        +switchOut()
        +takeOverFrom(BaseCPU*)
    }
    
    class BaseSimpleCPU {
        +ThreadID curThread
        +BPredUnit* branchPred
        +vector~SimpleExecContext*~ threadInfo
        +list~ThreadID~ activeThreads
        +preExecute()
        +postExecute()
        +advancePC(Fault)
    }
    
    class AtomicSimpleCPU {
        +int width
        +EventFunctionWrapper tickEvent
        +tick()
        +readMem()
        +writeMem()
    }
    
    class TimingSimpleCPU {
        +EventFunctionWrapper fetchEvent
        +fetch()
        +completeDataAccess(PacketPtr)
    }
    
    class O3CPU {
        +Fetch fetch
        +Decode decode
        +Rename rename
        +IEW iew
        +Commit commit
        +ROB rob
        +tick()
    }
    
    class MinorCPU {
        +Pipeline pipeline
    }
    
    BaseCPU <|-- BaseSimpleCPU
    BaseCPU <|-- O3CPU
    BaseCPU <|-- MinorCPU
    BaseSimpleCPU <|-- AtomicSimpleCPU
    BaseSimpleCPU <|-- TimingSimpleCPU
```

---

## BaseCPU and CPU Class Hierarchy <a name="4.1"></a>

The `BaseCPU` class [src/cpu/base.hh:106-202]() is the abstract base class for all CPU implementations in gem5. It provides core functionality such as:

- CPU identification, thread management, and system integration
- Interfaces for accessing and controlling thread contexts
- Mechanisms for switching CPUs and handling CPU state transitions (`switchOut`, `takeOverFrom`) [src/cpu/base.cc:129-697]()
- Global statistics and tracing support

### Thread Contexts and System Integration

`BaseCPU` manages the hardware threads (`numThreads`), each with associated `ThreadContext` objects that abstract architectural states, including registers and PC. It also links to the global system object (`system`) and holds the MMU pointer (`mmu`).

The class provides essential interfaces that child classes override for their specific execution behaviors.

For comprehensive details, see [BaseCPU and CPU Class Hierarchy](#4.1).

**Sources:** [src/cpu/base.hh:106-202](), [src/cpu/base.cc:129-697]()

---

## Simple CPU Models <a name="4.2"></a>

Simple CPU models simulate in-order execution with modest complexity for fast simulations with reasonable accuracy.

### BaseSimpleCPU

The `BaseSimpleCPU` class [src/cpu/simple/base.hh:83-206]() derives from `BaseCPU` and implements a common infrastructure for simple CPU models, including:

- Thread management (`curThread`, `threadInfo`, `activeThreads`)
- Branch prediction interface (`branchPred`)
- Execution context through `SimpleExecContext`
- Managing current static instruction pointers and pipeline status

### AtomicSimpleCPU

The `AtomicSimpleCPU` model [src/cpu/simple/atomic.hh:74]() uses atomic memory accesses to simulate execution instantaneously. It does not model time delays in the memory system, focusing on functionality and simulation speed. It's ideal for fast-forwarding and cache warmup phases.

### TimingSimpleCPU

The `TimingSimpleCPU` model [src/cpu/simple/timing.hh:76]() is an in-order CPU that models memory latency and timing effects. It issues memory requests with timing and handles stalls accordingly but does not perform out-of-order or superscalar execution.

Both simple models share the base simple CPU infrastructure but differ mainly in their memory system interaction semantics.

For details, see [Simple CPU Models](#4.2).

**Sources:** [src/cpu/simple/base.hh:83-206](), [src/cpu/simple/atomic.cc:74-213](), [src/cpu/simple/timing.cc:63-215]()

---

## Out-of-Order (O3) CPU <a name="4.3"></a>

The `o3::CPU` class [src/cpu/o3/cpu.cc:73-179]() represents a detailed out-of-order superscalar CPU model featuring a traditional 5-stage pipeline:

- **Fetch**
- **Decode**
- **Rename**
- **Issue/Execute/Writeback (IEW)**
- **Commit**

These stages manage dynamically created instructions (`o3::DynInst`), reorder buffer (ROB), instruction queues, and a physical register file with renaming.

### O3CPU Pipeline and Core Components

```mermaid
graph LR
  subgraph O3CPU Pipeline Stages
    F["Fetch [fetch]"] --> D["Decode [decode]"]
    D --> R["Rename [rename]"]
    R --> I["IEW (Issue/Execute/Writeback) [iew]"]
    I --> C["Commit [commit]"]
  end

  subgraph O3CPU Core Structures
    ROB["ROB [rob]"]
    IQ["Instruction Queue (IQ)"]
    RF["Physical Register File [regFile]"]
  end

  R -.-> ROB
  I -.-> IQ
  I -.-> RF
```

- The pipeline stages communicate through various queues and buffers to allow out-of-order instruction execution.
- `DynInst` objects track instruction lifecycles, handle register renaming, and manage dependencies.
- The CPU supports only single-threaded execution in full system mode currently due to limitations in SMT support.

For a detailed breakdown, see [Out-of-Order (O3) CPU](#4.3).

**Sources:** [src/cpu/o3/cpu.cc:73-179](), [src/cpu/o3/cpu.hh:96-210](), [src/cpu/o3/dyn_inst.hh:75-150]()

---

## ExecContext and CPU-ISA Interface <a name="4.4"></a>

`ExecContext` [src/cpu/exec_context.hh:61-236]() is an abstract interface that enables CPU implementations to expose architectural registers, program counter, and memory access methods to ISA-specific code without dependency on CPU internals.

- Different CPU models implement ExecContext in their own ways (e.g., `SimpleExecContext` for simple CPUs, `o3::DynInst` for O3CPU).
- This abstraction facilitates flexible, ISA-agnostic instruction decoding and execution.
- Provides methods for reading/writing registers and memory as well as for PC state management.

For more information, see [ExecContext and CPU-ISA Interface](#4.4).

**Sources:** [src/cpu/exec_context.hh:61-236](), [src/cpu/simple/exec_context.hh:58-310](), [src/cpu/o3/dyn_inst.hh:75-180]()

---

## Minor CPU and Branch Prediction <a name="4.5"></a>

`MinorCPU` is a flexible in-order CPU model with a configurable pipeline structure suitable for exploring detailed in-order pipeline designs [src/cpu/minor/execute.cc:63-94]().

- It consists of multiple pipeline stages modeled using functional units (`FUPipeline`), which handle instruction issue, execution, and commit.
- Implements a shared branch prediction infrastructure that can be used across CPU models.
- Although detailed, it still trades some complexity for simulation speed compared to the O3 model.

For an in-depth view, see [Minor CPU and Branch Prediction](#4.5).

**Sources:** [src/cpu/minor/execute.cc:63-94](), [src/cpu/minor/execute.hh]()

---

## KVM CPU and Hardware Virtualization <a name="4.6"></a>

The KVM CPU models integrate Linux Kernel-based Virtual Machine (KVM) to accelerate simulation by executing code directly on the host CPU.

- This approach offers near-native execution speed, especially useful for full-system simulation.
- gem5 supports ARM KVM, x86 KVM, and integration with ARM Fast Models.
- KVM CPUs interact with gem5 via the `BaseCPU` interface.

For implementation details and usage, see [KVM CPU and Hardware Virtualization](#4.6).

**Sources:** [src/cpu/base.hh:106-202]() (interface base class used by KVM models)

---

# Summary

gem5 offers a rich set of CPU models, from fast simple CPUs (`AtomicSimpleCPU`, `TimingSimpleCPU`) to a sophisticated out-of-order CPU (`O3CPU`) with detailed pipeline stages and dynamic instruction management. Additionally, flexible in-order pipelined models (`MinorCPU`) and hardware-accelerated CPUs using KVM provide options tailored for different simulation accuracy and performance tradeoffs.

The common thread across these models is the `BaseCPU` class, which provides a uniform framework for thread management, system integration, and execution control, while the `ExecContext` interface decouples ISA-specific details from CPU core implementations.

For detailed architecture, usage, and configuration, please refer to the respective child pages.

---

**Sources:**  
[src/cpu/base.hh:106-202](), [src/cpu/base.cc:129-697](),  
[src/cpu/simple/base.hh:83-206](), [src/cpu/simple/atomic.cc:74-213](), [src/cpu/simple/timing.cc:63-215](),  
[src/cpu/o3/cpu.cc:73-179](), [src/cpu/o3/cpu.hh:96-210](), [src/cpu/o3/dyn_inst.hh:75-180](),  
[src/cpu/exec_context.hh:61-236](), [src/cpu/simple/exec_context.hh:58-310](), [src/cpu/minor/execute.cc:63-94]()

---

