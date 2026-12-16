<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-elements · page 2 CPU Simulation Elements · fetched 2026-11-22 -->

# CPU Simulation Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ariel/ariel_shmem.h](src/sst/elements/ariel/ariel_shmem.h)
- [src/sst/elements/ariel/arielcore.cc](src/sst/elements/ariel/arielcore.cc)
- [src/sst/elements/ariel/arielcore.h](src/sst/elements/ariel/arielcore.h)
- [src/sst/elements/ariel/arielcpu.cc](src/sst/elements/ariel/arielcpu.cc)
- [src/sst/elements/ariel/arielcpu.h](src/sst/elements/ariel/arielcpu.h)
- [src/sst/elements/ariel/arielevent.h](src/sst/elements/ariel/arielevent.h)
- [src/sst/elements/ariel/arielfenceev.h](src/sst/elements/ariel/arielfenceev.h)
- [src/sst/elements/ariel/arielflushev.h](src/sst/elements/ariel/arielflushev.h)
- [src/sst/elements/ariel/arielfrontend.h](src/sst/elements/ariel/arielfrontend.h)
- [src/sst/elements/ariel/frontend/pin3/fesimple.cc](src/sst/elements/ariel/frontend/pin3/fesimple.cc)
- [src/sst/elements/ariel/frontend/pin3/pin3frontend.cc](src/sst/elements/ariel/frontend/pin3/pin3frontend.cc)
- [src/sst/elements/ariel/frontend/pin3/pin3frontend.h](src/sst/elements/ariel/frontend/pin3/pin3frontend.h)
- [src/sst/elements/ariel/frontend/simple/fesimple.cc](src/sst/elements/ariel/frontend/simple/fesimple.cc)
- [src/sst/elements/vanadis/decoder/vdecoder.h](src/sst/elements/vanadis/decoder/vdecoder.h)
- [src/sst/elements/vanadis/decoder/vmipsdecoder.h](src/sst/elements/vanadis/decoder/vmipsdecoder.h)
- [src/sst/elements/vanadis/decoder/vriscv64decoder.h](src/sst/elements/vanadis/decoder/vriscv64decoder.h)
- [src/sst/elements/vanadis/inst/regfile.h](src/sst/elements/vanadis/inst/regfile.h)
- [src/sst/elements/vanadis/inst/vadd.h](src/sst/elements/vanadis/inst/vadd.h)
- [src/sst/elements/vanadis/inst/vaddi.h](src/sst/elements/vanadis/inst/vaddi.h)
- [src/sst/elements/vanadis/inst/vaddiu.h](src/sst/elements/vanadis/inst/vaddiu.h)
- [src/sst/elements/vanadis/inst/vand.h](src/sst/elements/vanadis/inst/vand.h)
- [src/sst/elements/vanadis/inst/vandi.h](src/sst/elements/vanadis/inst/vandi.h)
- [src/sst/elements/vanadis/inst/vbcmp.h](src/sst/elements/vanadis/inst/vbcmp.h)
- [src/sst/elements/vanadis/inst/vbcmpi.h](src/sst/elements/vanadis/inst/vbcmpi.h)
- [src/sst/elements/vanadis/inst/vbcmpil.h](src/sst/elements/vanadis/inst/vbcmpil.h)
- [src/sst/elements/vanadis/inst/vdivmod.h](src/sst/elements/vanadis/inst/vdivmod.h)
- [src/sst/elements/vanadis/inst/vfpsignlogic.h](src/sst/elements/vanadis/inst/vfpsignlogic.h)
- [src/sst/elements/vanadis/inst/vinst.h](src/sst/elements/vanadis/inst/vinst.h)
- [src/sst/elements/vanadis/inst/vinstall.h](src/sst/elements/vanadis/inst/vinstall.h)
- [src/sst/elements/vanadis/inst/vjl.h](src/sst/elements/vanadis/inst/vjl.h)
- [src/sst/elements/vanadis/inst/vjlr.h](src/sst/elements/vanadis/inst/vjlr.h)
- [src/sst/elements/vanadis/inst/vjr.h](src/sst/elements/vanadis/inst/vjr.h)
- [src/sst/elements/vanadis/inst/vjump.h](src/sst/elements/vanadis/inst/vjump.h)
- [src/sst/elements/vanadis/inst/vmulsplit.h](src/sst/elements/vanadis/inst/vmulsplit.h)
- [src/sst/elements/vanadis/inst/vscmp.h](src/sst/elements/vanadis/inst/vscmp.h)
- [src/sst/elements/vanadis/inst/vscmpi.h](src/sst/elements/vanadis/inst/vscmpi.h)
- [src/sst/elements/vanadis/inst/vsetreg.h](src/sst/elements/vanadis/inst/vsetreg.h)
- [src/sst/elements/vanadis/inst/vspeculate.h](src/sst/elements/vanadis/inst/vspeculate.h)
- [src/sst/elements/vanadis/lsq/vbasiclsq.h](src/sst/elements/vanadis/lsq/vbasiclsq.h)
- [src/sst/elements/vanadis/lsq/vlsq.h](src/sst/elements/vanadis/lsq/vlsq.h)
- [src/sst/elements/vanadis/lsq/vmemwriterec.h](src/sst/elements/vanadis/lsq/vmemwriterec.h)
- [src/sst/elements/vanadis/os/include/futex.h](src/sst/elements/vanadis/os/include/futex.h)
- [src/sst/elements/vanadis/os/include/process.h](src/sst/elements/vanadis/os/include/process.h)
- [src/sst/elements/vanadis/os/syscall/getaffinity.h](src/sst/elements/vanadis/os/syscall/getaffinity.h)
- [src/sst/elements/vanadis/os/syscall/getcpu.h](src/sst/elements/vanadis/os/syscall/getcpu.h)
- [src/sst/elements/vanadis/os/syscall/setaffinity.h](src/sst/elements/vanadis/os/syscall/setaffinity.h)
- [src/sst/elements/vanadis/os/vappruntimememory.h](src/sst/elements/vanadis/os/vappruntimememory.h)
- [src/sst/elements/vanadis/os/vnodeos.cc](src/sst/elements/vanadis/os/vnodeos.cc)
- [src/sst/elements/vanadis/os/vnodeos.h](src/sst/elements/vanadis/os/vnodeos.h)
- [src/sst/elements/vanadis/tests/basic_vanadis.py](src/sst/elements/vanadis/tests/basic_vanadis.py)
- [src/sst/elements/vanadis/tests/boom_vanadis-kingsley.py](src/sst/elements/vanadis/tests/boom_vanadis-kingsley.py)
- [src/sst/elements/vanadis/tests/no_rtr_vanadis.py](src/sst/elements/vanadis/tests/no_rtr_vanadis.py)
- [src/sst/elements/vanadis/tests/small/misc/openmp/mipsel/2core-2thread/vanadis.stdout.gold](src/sst/elements/vanadis/tests/small/misc/openmp/mipsel/2core-2thread/vanadis.stdout.gold)
- [src/sst/elements/vanadis/vanadis.cc](src/sst/elements/vanadis/vanadis.cc)
- [src/sst/elements/vanadis/vanadis.h](src/sst/elements/vanadis/vanadis.h)

</details>



This page provides an overview of the CPU simulation components within SST-Elements, focusing on the processor models that simulate instruction execution, pipeline stages, and CPU microarchitecture. The SST-Elements repository includes two primary CPU simulation elements: Vanadis and Ariel, each with different approaches to processor simulation.

## Purpose and Scope

This document covers:
- The Vanadis detailed CPU simulator with RISC-V and MIPS support
- The Ariel PIN-based CPU tracing frontend
- Core architectural components and execution models
- How these CPU models interact with memory hierarchy elements

For information about memory hierarchy components that connect to these CPU models, see [Memory Hierarchy Elements](#3).

## CPU Simulation Elements Overview

```mermaid
graph TB
    subgraph "SST CPU Simulation Elements"
        subgraph "Vanadis CPU"
            VANADIS["VanadisComponent<br/>Detailed CPU Simulator"]
            DECODER["VanadisDecoder<br/>ISA Decoders"]
            PIPELINE["Pipeline Stages<br/>Fetch/Decode/Issue/Execute/Retire"]
            ROB["Reorder Buffer<br/>Out-of-Order Execution"]
            LSQ["Load-Store Queue<br/>Memory Access"]
            FUNC_UNITS["Functional Units<br/>Integer/FP/Branch"]
        end

        subgraph "Ariel CPU"
            ARIEL["ArielCPU<br/>PIN-based Tracing"]
            FRONTEND["ArielFrontend<br/>PIN/PEBIL Interface"]
            TUNNEL["ArielTunnel<br/>Shared Memory Communication"]
            CORE["ArielCore<br/>Event Processing"]
        end

        subgraph "ISA Support"
            RISCV["RISC-V64 Decoder<br/>RV64GC Support"]
            MIPS["MIPS Decoder<br/>MIPS64 Support"]
        end

        subgraph "Memory Interface"
            STDMEM["StandardMem Interface<br/>Cache/Memory Connection"]
        end
    end

    %% Connections
    VANADIS --> DECODER
    DECODER --> RISCV
    DECODER --> MIPS
    VANADIS --> PIPELINE
    PIPELINE --> ROB
    PIPELINE --> LSQ
    PIPELINE --> FUNC_UNITS
    
    ARIEL --> FRONTEND
    FRONTEND --> TUNNEL
    ARIEL --> CORE
    
    LSQ --> STDMEM
    CORE --> STDMEM
```

Sources: [src/sst/elements/vanadis/vanadis.h:100-112](). [src/sst/elements/ariel/arielcpu.h:40-44](). [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-52](). [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-177]().

## Vanadis CPU Simulator

Vanadis is a detailed CPU simulator that models the microarchitecture of a processor, including pipeline stages, register files, and functional units. It supports both RISC-V64 and MIPS instruction set architectures.

### Architecture and Components

```mermaid
graph TB
    subgraph "Vanadis CPU Architecture"
        VCPU["VanadisComponent<br/>Core Controller"]
        
        subgraph "Pipeline Stages"
            FETCH["Fetch Stage"]
            DECODE["Decode Stage"]
            ISSUE["Issue Stage"]
            EXECUTE["Execute Stage"]
            RETIRE["Retire Stage"]
        end
        
        subgraph "Hardware Resources"
            REG_FILE["Register Files<br/>Integer/FP"]
            ROB["Reorder Buffer<br/>Out-of-Order Execution"]
            FU_INT["Integer Units<br/>ALU/DIV"]
            FU_FP["FP Units<br/>ADD/MUL/DIV"]
            FU_BR["Branch Units"]
            LSQ["Load-Store Queue"]
        end
        
        subgraph "Memory Interface"
            ICACHE["Instruction Cache Interface"]
            DCACHE["Data Cache Interface"]
        end
        
        subgraph "OS Interface"
            OS_LINK["OS Link<br/>System Calls"]
        end
    end
    
    %% Connections
    VCPU --> FETCH
    FETCH --> DECODE
    DECODE --> ISSUE
    ISSUE --> EXECUTE
    EXECUTE --> RETIRE
    
    FETCH --> ICACHE
    EXECUTE --> FU_INT
    EXECUTE --> FU_FP
    EXECUTE --> FU_BR
    EXECUTE --> LSQ
    LSQ --> DCACHE
    
    ISSUE --> REG_FILE
    ISSUE --> ROB
    RETIRE --> ROB
    
    VCPU --> OS_LINK
```

Sources: [src/sst/elements/vanadis/vanadis.cc:33-398](). [src/sst/elements/vanadis/vanadis.h:104-186]().

### Key Features

1. **Out-of-Order Execution**: Implements a reorder buffer (ROB) to support out-of-order execution with in-order retirement.
2. **Multiple ISA Support**: Includes decoders for both RISC-V64 and MIPS instruction sets.
3. **Configurable Pipeline**: Allows configuration of fetch, decode, issue, and retire widths.
4. **Hardware Multi-threading**: Supports multiple hardware threads per core.
5. **Functional Units**: Configurable number and latency of integer, floating-point, and branch units.

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hardware_threads` | Number of hardware threads per core | 1 |
| `physical_integer_registers` | Number of physical integer registers per thread | 128 |
| `physical_fp_registers` | Number of physical floating-point registers per thread | 128 |
| `reorder_slots` | Number of slots in the reorder buffer | 64 |
| `issues_per_cycle` | Maximum instructions issued per cycle | 2 |
| `retires_per_cycle` | Maximum instructions retired per cycle | 2 |
| `decodes_per_cycle` | Maximum instructions decoded per cycle | 2 |
| `integer_arith_units` | Number of integer arithmetic units | 2 |
| `integer_arith_cycles` | Cycles per integer arithmetic operation | 2 |
| `fp_arith_units` | Number of floating-point arithmetic units | 2 |
| `fp_arith_cycles` | Cycles per floating-point arithmetic operation | 8 |

Sources: [src/sst/elements/vanadis/vanadis.h:115-155](). [src/sst/elements/vanadis/vanadis.cc:286-342]().

### Instruction Pipeline

The Vanadis CPU implements a classic five-stage pipeline with support for out-of-order execution:

1. **Fetch**: Retrieves instructions from the instruction cache
2. **Decode**: Decodes instructions into micro-operations
3. **Issue**: Allocates physical registers and schedules instructions for execution
4. **Execute**: Performs the actual computation in functional units
5. **Retire**: Commits results and updates architectural state

```mermaid
sequenceDiagram
    participant Fetch
    participant Decode
    participant Issue
    participant Execute
    participant Retire
    
    Note over Fetch: Fetch instructions from I-cache
    Fetch->>Decode: Instruction bytes
    Note over Decode: Decode into micro-ops
    Decode->>Issue: Micro-operations
    Note over Issue: Register renaming<br/>Resource allocation
    Issue->>Execute: Ready instructions
    Note over Execute: ALU/FPU/Branch/Memory operations
    Execute->>Retire: Completed instructions
    Note over Retire: In-order retirement<br/>Architectural state update
```

Sources: [src/sst/elements/vanadis/vanadis.cc:490-793](). [src/sst/elements/vanadis/vanadis.h:196-217]().

### ISA Decoders

Vanadis supports multiple instruction set architectures through specialized decoder components:

#### RISC-V64 Decoder

The RISC-V64 decoder supports the RV64GC instruction set, including:
- Integer operations (RV64I)
- Multiplication and division (RV64M)
- Atomic operations (RV64A)
- Floating-point operations (RV64F, RV64D)
- Compressed instructions (RV64C)

```
VanadisRISCV64Decoder
├── Instruction decoding
├── Register mapping (35 int, 32 fp registers)
├── Floating-point mode: FP64
└── System call handling
```

Sources: [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-300](). [src/sst/elements/vanadis/decoder/vriscv64decoder.h:309-1000]().

#### MIPS Decoder

The MIPS decoder supports the MIPS64 instruction set, including:
- Integer operations
- Floating-point operations
- Branch and jump instructions
- Memory access instructions

```
VanadisMIPSDecoder
├── Instruction decoding
├── Register mapping (34 int, 34 fp registers)
├── Floating-point mode: FP32
└── System call handling
```

Sources: [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-297](). [src/sst/elements/vanadis/decoder/vmipsdecoder.h:433-1000]().

### Load-Store Queue

The Load-Store Queue (LSQ) manages memory operations, ensuring proper ordering and handling memory dependencies:

```mermaid
graph TB
    subgraph "Load-Store Queue"
        LSQ["VanadisLoadStoreQueue"]
        BASIC_LSQ["VanadisBasicLoadStoreQueue"]
        
        subgraph "Memory Operations"
            LOAD_ENTRY["Load Entries"]
            STORE_ENTRY["Store Entries"]
            FENCE_ENTRY["Fence Entries"]
        end
        
        subgraph "Memory Interface"
            MEM_IF["StandardMem Interface"]
        end
    end
    
    LSQ --> BASIC_LSQ
    BASIC_LSQ --> LOAD_ENTRY
    BASIC_LSQ --> STORE_ENTRY
    BASIC_LSQ --> FENCE_ENTRY
    BASIC_LSQ --> MEM_IF
```

Sources: [src/sst/elements/vanadis/lsq/vlsq.h:39-45](). [src/sst/elements/vanadis/lsq/vbasiclsq.h:38-73]().

## Ariel CPU Simulator

Ariel is a PIN-based CPU simulator that uses dynamic binary instrumentation to trace application execution and feed it into SST. It provides a lighter-weight alternative to detailed microarchitectural simulation.

### Architecture and Components

```mermaid
graph TB
    subgraph "Ariel CPU Architecture"
        ACPU["ArielCPU<br/>Main Component"]
        
        subgraph "Frontend"
            PIN["PIN Tool<br/>Binary Instrumentation"]
            TUNNEL["ArielTunnel<br/>Shared Memory"]
        end
        
        subgraph "Cores"
            CORE1["ArielCore 0"]
            CORE2["ArielCore 1"]
            COREN["ArielCore N"]
        end
        
        subgraph "Memory Management"
            MEMMGR["ArielMemoryManager"]
            MALLOC["Malloc Interception"]
        end
        
        subgraph "Memory Interface"
            CACHE_LINKS["StandardMem Interface"]
        end
    end
    
    %% Connections
    ACPU --> PIN
    PIN --> TUNNEL
    TUNNEL --> CORE1
    TUNNEL --> CORE2
    TUNNEL --> COREN
    
    ACPU --> MEMMGR
    MEMMGR --> MALLOC
    
    CORE1 --> CACHE_LINKS
    CORE2 --> CACHE_LINKS
    COREN --> CACHE_LINKS
```

Sources: [src/sst/elements/ariel/arielcpu.h:40-44](). [src/sst/elements/ariel/arielcpu.cc:31-100]().

### Key Features

1. **Dynamic Binary Instrumentation**: Uses PIN to instrument applications at runtime.
2. **Lightweight Simulation**: Focuses on memory access patterns rather than detailed pipeline simulation.
3. **Multi-core Support**: Simulates multiple cores with configurable parameters.
4. **Memory Allocation Tracking**: Intercepts and tracks memory allocations.
5. **Flexible Frontend**: Supports different instrumentation tools (PIN, PEBIL).

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `corecount` | Number of CPU cores to emulate | 1 |
| `maxissuepercycle` | Maximum requests per cycle, per core | 1 |
| `maxcorequeue` | Maximum queue depth per core | 64 |
| `maxtranscore` | Maximum pending transactions | 16 |
| `pipetimeout` | Read timeout between Ariel and traced application | 10 |
| `cachelinesize` | Line size of the attached caching structure | 64 |
| `arieltool` | Path to the Ariel PIN-tool shared library | "" |
| `executable` | Executable to trace | "" |

Sources: [src/sst/elements/ariel/arielcpu.h:46-63](). [src/sst/elements/ariel/arielcpu.cc:136-139]().

### Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PIN as "PIN Tool"
    participant Tunnel as "ArielTunnel"
    participant Core as "ArielCore"
    participant Cache as "Memory Hierarchy"
    
    App->>PIN: Execute instruction
    PIN->>Tunnel: Instrument memory access
    Tunnel->>Core: Send memory event
    Core->>Core: Process event
    Core->>Cache: Issue memory request
    Cache-->>Core: Memory response
    Core->>Core: Update statistics
```

Sources: [src/sst/elements/ariel/arielcore.cc:132-200](). [src/sst/elements/ariel/frontend/pin3/fesimple.cc:1-100]().

### ArielCore

Each ArielCore represents a single CPU core in the simulation:

```
ArielCore
├── Event processing
│   ├── Read events
│   ├── Write events
│   ├── Allocate events
│   └── Free events
├── Memory interface
│   ├── StandardMem requests
│   └── Response handling
└── Statistics tracking
```

Sources: [src/sst/elements/ariel/arielcore.h:68-133](). [src/sst/elements/ariel/arielcore.cc:28-111]().

### PIN Frontend

The PIN frontend uses dynamic binary instrumentation to trace application execution:

```
PIN Frontend
├── Instruction instrumentation
├── Memory access tracking
├── Function call tracing
└── Shared memory communication
```

Sources: [src/sst/elements/ariel/frontend/pin3/pin3frontend.cc:1-100](). [src/sst/elements/ariel/frontend/pin3/fesimple.cc:60-100]().

## Comparison of CPU Models

| Feature | Vanadis | Ariel |
|---------|---------|-------|
| **Simulation Approach** | Detailed microarchitectural | Trace-based |
| **ISA Support** | RISC-V64, MIPS | x86 (via PIN) |
| **Pipeline Modeling** | Explicit 5-stage pipeline | Implicit |
| **Out-of-Order Execution** | Yes | No |
| **Register Renaming** | Yes | No |
| **Functional Units** | Configurable | N/A |
| **Memory Access** | Load-Store Queue | Direct requests |
| **Simulation Speed** | Slower, more detailed | Faster, less detailed |
| **Use Case** | Microarchitecture research | Memory system research |

Sources: [src/sst/elements/vanadis/vanadis.h:104-186](). [src/sst/elements/ariel/arielcpu.h:40-63]().

## Integration with Memory Hierarchy

Both CPU models connect to the memory hierarchy using the StandardMem interface:

```mermaid
graph TB
    subgraph "CPU Models"
        VANADIS["Vanadis CPU"]
        ARIEL["Ariel CPU"]
    end
    
    subgraph "Memory Interface"
        STDMEM["StandardMem Interface"]
    end
    
    subgraph "Memory Hierarchy"
        L1I["L1 Instruction Cache"]
        L1D["L1 Data Cache"]
        L2["L2 Cache"]
        MM["Memory Controller"]
    end
    
    VANADIS -- "Instruction Fetch" --> STDMEM
    VANADIS -- "Load/Store" --> STDMEM
    ARIEL -- "Memory Access" --> STDMEM
    
    STDMEM --> L1I
    STDMEM --> L1D
    L1I --> L2
    L1D --> L2
    L2 --> MM
```

Sources: [src/sst/elements/vanadis/vanadis.cc:248-264](). [src/sst/elements/ariel/arielcpu.cc:191-204]().

## Example Configuration

The following is a simplified example of configuring a Vanadis CPU in an SST Python input file:

```python
# Create a Vanadis CPU core
cpu = sst.Component("cpu0", "vanadis.VanadisCPU")
cpu.addParams({
    "clock": "2.0GHz",
    "verbose": 0,
    "hardware_threads": 1,
    "physical_fp_registers": 168,
    "physical_integer_registers": 180,
    "integer_arith_cycles": 2,
    "integer_arith_units": 2,
    "fp_arith_cycles": 8,
    "fp_arith_units": 2,
    "reorder_slots": 64,
    "decodes_per_cycle": 2,
    "issues_per_cycle": 2,
    "retires_per_cycle": 2
})

# Configure the RISC-V decoder
decoder = cpu.setSubComponent("decoder", "vanadis.VanadisRISCV64Decoder", 0)
decoder.addParams({
    "decode_max_ins_per_cycle": 2,
    "uop_cache_entries": 1536,
    "predecode_cache_entries": 4
})

# Configure the load-store queue
lsq = cpu.setSubComponent("lsq", "vanadis.VanadisBasicLoadStoreQueue")
lsq.addParams({
    "verbose": 0,
    "address_mask": 0xFFFFFFFF,
    "max_stores": 8,
    "max_loads": 16
})
```

Sources: [src/sst/elements/vanadis/tests/basic_vanadis.py:340-365]().

## Summary

SST-Elements provides two complementary CPU simulation approaches:

1. **Vanadis**: A detailed microarchitectural simulator with RISC-V and MIPS support, featuring out-of-order execution, register renaming, and configurable functional units. Ideal for CPU architecture research.

2. **Ariel**: A lightweight, PIN-based tracing simulator that focuses on memory access patterns rather than detailed pipeline simulation. Better suited for memory system research where detailed CPU modeling is not required.

Both models integrate with the SST memory hierarchy through the StandardMem interface, allowing them to be used with various cache and memory components.

---

