<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 2 Core Engine · fetched 2026-11-16 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Engine/Engine.cpp](src/Engine/Engine.cpp)
- [src/Engine/Engine.h](src/Engine/Engine.h)
- [src/Engine/VM.cpp](src/Engine/VM.cpp)
- [src/ExecBlock/ExecBlock.cpp](src/ExecBlock/ExecBlock.cpp)
- [src/ExecBlock/ExecBlock.h](src/ExecBlock/ExecBlock.h)
- [src/ExecBlock/ExecBlockManager.cpp](src/ExecBlock/ExecBlockManager.cpp)
- [src/ExecBlock/ExecBlockManager.h](src/ExecBlock/ExecBlockManager.h)
- [test/API/VMTest.cpp](test/API/VMTest.cpp)

</details>



The Core Engine is the heart of QBDI's dynamic binary instrumentation framework. It orchestrates the entire DBI process from disassembly and patching to JIT compilation and execution of instrumented code. This system transforms native machine code into instrumented sequences that can be monitored and modified at runtime.

The Core Engine is responsible for managing the execution lifecycle, code caching, instrumentation rules, and callback systems. For information about the public API that wraps this engine, see [API Reference](#3). For details about specific instrumentation capabilities, see [Memory Access Instrumentation](#2.3) and [Instruction Analysis](#2.4).

## Architecture Overview

The Core Engine follows a layered architecture where the `Engine` class serves as the central coordinator, managing code translation through the `ExecBlockManager` and executing instrumented code via `ExecBlock` instances.

### Core Engine Components

```mermaid
graph TB
    subgraph "Public Interface"
        VM["VM<br/>Public API"]
    end
    
    subgraph "Core Engine"
        Engine["Engine<br/>Central Orchestrator"]
        EBM["ExecBlockManager<br/>Code Cache Manager"]
        EB["ExecBlock<br/>JIT Code Container"]
        Broker["ExecBroker<br/>Execution Transfer"]
    end
    
    subgraph "LLVM Integration"
        LLVMCPUs["LLVMCPUs<br/>Multi-arch Support"]
        PatchRules["PatchRuleAssembly<br/>Instruction Patching"]
    end
    
    subgraph "State Management"
        GPRState["GPRState<br/>General Purpose Registers"]
        FPRState["FPRState<br/>Floating Point Registers"]
        Context["Context<br/>Execution Context"]
    end
    
    VM --> Engine
    Engine --> EBM
    Engine --> Broker
    Engine --> LLVMCPUs
    Engine --> PatchRules
    Engine --> GPRState
    Engine --> FPRState
    EBM --> EB
    EB --> Context
    
    style Engine fill:#e1f5fe
    style EBM fill:#fff3e0
    style EB fill:#e8f5e8
```

**Sources:** [src/Engine/Engine.h:52-85](), [src/Engine/VM.cpp:155-167](), [src/ExecBlock/ExecBlockManager.h:75-91](), [src/ExecBlock/ExecBlock.h:101-127]()

## Execution Flow

The Core Engine implements a sophisticated execution model that alternates between native execution and instrumented execution based on configured address ranges.

### Basic Block Execution Lifecycle

```mermaid
graph TD
    Start["run(start, stop)"]
    CheckRange{"isInstrumented(pc)?"}
    
    subgraph "DBI Execution Path"
        CheckCache{"ExecBlock in cache?"}
        PatchBB["patch(pc)<br/>Disassemble & Create Patches"]
        Instrument["instrument()<br/>Apply InstrRules"]
        WriteEB["writeBasicBlock()<br/>JIT to ExecBlock"]
        Execute["ExecBlock.execute()<br/>Run Instrumented Code"]
    end
    
    subgraph "Native Execution Path"
        Transfer["execBroker.transferExecution()<br/>Run Native Code"]
    end
    
    GetPC["Get next PC from GPRState"]
    CheckStop{"PC == stop?"}
    
    Start --> CheckRange
    CheckRange -->|Yes| CheckCache
    CheckRange -->|No| Transfer
    
    CheckCache -->|Hit| Execute
    CheckCache -->|Miss| PatchBB
    PatchBB --> Instrument
    Instrument --> WriteEB
    WriteEB --> Execute
    
    Execute --> GetPC
    Transfer --> GetPC
    GetPC --> CheckStop
    CheckStop -->|No| CheckRange
    CheckStop -->|Yes| End["Return"]
    
    style PatchBB fill:#e8f5e8
    style Instrument fill:#fff3e0
    style Execute fill:#e1f5fe
```

**Sources:** [src/Engine/Engine.cpp:379-552](), [src/Engine/Engine.cpp:250-322](), [src/Engine/Engine.cpp:324-356]()

## Key Components

### Engine Class

The `Engine` class is the central orchestrator that coordinates all DBI operations. It maintains the execution state and manages the interaction between different subsystems.

**Primary Responsibilities:**
- **Execution Control**: Implements the main execution loop in `run()`
- **State Management**: Maintains current GPR/FPR state and execution context
- **Instrumentation**: Manages `InstrRule` instances and applies them during patching
- **Event Handling**: Processes VM events and triggers callbacks

**Key Members:**
- `llvmCPUs`: Multi-architecture LLVM backend support
- `blockManager`: Manages the cache of compiled `ExecBlock` instances
- `execBroker`: Handles transitions between instrumented and native code
- `instrRules`: Vector of instrumentation rules applied to patches
- `vmCallbacks`: VM-level event callbacks

**Sources:** [src/Engine/Engine.h:52-85](), [src/Engine/Engine.cpp:51-73]()

### ExecBlockManager

The `ExecBlockManager` implements a sophisticated caching system for compiled basic blocks, organized into memory regions for efficient lookup and management.

**Cache Architecture:**
- **Regions**: Contiguous address ranges that contain multiple `ExecBlock` instances
- **Sequence Cache**: Maps addresses to specific execution sequences within blocks
- **Instruction Cache**: Maps individual instruction addresses to their locations

```mermaid
graph TB
    subgraph "ExecBlockManager Cache Structure"
        EBM["ExecBlockManager"]
        
        subgraph "Region 1"
            R1["ExecRegion<br/>Range: [0x1000-0x2000]<br/>sequenceCache<br/>instCache"]
            EB1["ExecBlock 1"]
            EB2["ExecBlock 2"]
        end
        
        subgraph "Region 2"
            R2["ExecRegion<br/>Range: [0x3000-0x4000]<br/>sequenceCache<br/>instCache"]
            EB3["ExecBlock 3"]
        end
        
        EBM --> R1
        EBM --> R2
        R1 --> EB1
        R1 --> EB2
        R2 --> EB3
    end
    
    subgraph "Lookup Process"
        Addr["Address 0x1500"]
        SearchRegion["searchRegion()"]
        CheckCache["sequenceCache.find()"]
        GetBlock["Return ExecBlock"]
    end
    
    Addr --> SearchRegion
    SearchRegion --> CheckCache  
    CheckCache --> GetBlock
```

**Sources:** [src/ExecBlock/ExecBlockManager.h:55-73](), [src/ExecBlock/ExecBlockManager.cpp:114-173]()

### ExecBlock

An `ExecBlock` represents a JIT-compiled basic block with associated instrumentation. It manages both code and data in separate memory pages for security and performance.

**Memory Layout:**
- **Code Block**: RWX memory containing JIT-compiled instrumented instructions
- **Data Block**: RW memory containing execution context and shadow storage
- **Sequences**: Multiple execution sequences can exist within a single block

**Key Features:**
- **Memory Protection**: Alternates between RW (during compilation) and RX (during execution)
- **Shadow Storage**: Runtime data storage for instrumentation
- **Context Management**: Maintains CPU state during execution
- **Callback Integration**: Handles instruction-level callback invocation

**Sources:** [src/ExecBlock/ExecBlock.h:101-127](), [src/ExecBlock/ExecBlock.cpp:57-130]()

## Code Structure Mapping

The following table maps the core engine concepts to their primary implementation files:

| Component | Header File | Implementation | Key Classes |
|-----------|-------------|----------------|-------------|
| Main Engine | `src/Engine/Engine.h` | `src/Engine/Engine.cpp` | `Engine` |
| Code Cache | `src/ExecBlock/ExecBlockManager.h` | `src/ExecBlock/ExecBlockManager.cpp` | `ExecBlockManager`, `ExecRegion` |
| JIT Blocks | `src/ExecBlock/ExecBlock.h` | `src/ExecBlock/ExecBlock.cpp` | `ExecBlock` |
| Public API | `QBDI/VM.h` | `src/Engine/VM.cpp` | `VM` |

## Integration Points

The Core Engine integrates with several other QBDI subsystems:

- **Patch System**: Uses `PatchRuleAssembly` to generate instrumentation patches
- **LLVM Backend**: Leverages `LLVMCPUs` for disassembly and code generation  
- **Memory Management**: Interfaces with OS memory management for executable pages
- **Callback System**: Provides hooks for instruction and VM-level events

**Sources:** [src/Engine/Engine.cpp:51-73](), [src/ExecBlock/ExecBlockManager.cpp:50-64](), [src/ExecBlock/ExecBlock.cpp:57-130]()

---

