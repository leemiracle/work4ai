<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-elements · page 6 Specialized Simulation Elements · fetched 2026-11-22 -->

# Specialized Simulation Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/balar/.gitignore](src/sst/elements/balar/.gitignore)
- [src/sst/elements/balar/Makefile.am](src/sst/elements/balar/Makefile.am)
- [src/sst/elements/balar/balarMMIO.cc](src/sst/elements/balar/balarMMIO.cc)
- [src/sst/elements/balar/balarMMIO.h](src/sst/elements/balar/balarMMIO.h)
- [src/sst/elements/balar/balar_packet.h](src/sst/elements/balar/balar_packet.h)
- [src/sst/elements/balar/configure.m4](src/sst/elements/balar/configure.m4)
- [src/sst/elements/balar/devNote.md](src/sst/elements/balar/devNote.md)
- [src/sst/elements/balar/dmaEngine.cc](src/sst/elements/balar/dmaEngine.cc)
- [src/sst/elements/balar/dmaEngine.h](src/sst/elements/balar/dmaEngine.h)
- [src/sst/elements/balar/testcpu/balarTestCPU.cc](src/sst/elements/balar/testcpu/balarTestCPU.cc)
- [src/sst/elements/balar/testcpu/balarTestCPU.h](src/sst/elements/balar/testcpu/balarTestCPU.h)
- [src/sst/elements/balar/tests/vectorAdd/.gitignore](src/sst/elements/balar/tests/vectorAdd/.gitignore)
- [src/sst/elements/balar/tests/vectorAdd/Makefile](src/sst/elements/balar/tests/vectorAdd/Makefile)
- [src/sst/elements/balar/util.cc](src/sst/elements/balar/util.cc)
- [src/sst/elements/balar/util.h](src/sst/elements/balar/util.h)
- [src/sst/elements/llyr/llyr.cc](src/sst/elements/llyr/llyr.cc)
- [src/sst/elements/llyr/llyr.h](src/sst/elements/llyr/llyr.h)
- [src/sst/elements/llyr/llyrHelpers.h](src/sst/elements/llyr/llyrHelpers.h)
- [src/sst/elements/llyr/llyrTypes.h](src/sst/elements/llyr/llyrTypes.h)
- [src/sst/elements/llyr/lsQueue.h](src/sst/elements/llyr/lsQueue.h)
- [src/sst/elements/llyr/mappers/llyrMapper.h](src/sst/elements/llyr/mappers/llyrMapper.h)
- [src/sst/elements/llyr/mappers/pyMapper.h](src/sst/elements/llyr/mappers/pyMapper.h)
- [src/sst/elements/llyr/mappers/simpleMapper.h](src/sst/elements/llyr/mappers/simpleMapper.h)
- [src/sst/elements/llyr/pes/complexPE.h](src/sst/elements/llyr/pes/complexPE.h)
- [src/sst/elements/llyr/pes/controlPE.h](src/sst/elements/llyr/pes/controlPE.h)
- [src/sst/elements/llyr/pes/dummyPE.h](src/sst/elements/llyr/pes/dummyPE.h)
- [src/sst/elements/llyr/pes/fpPE.h](src/sst/elements/llyr/pes/fpPE.h)
- [src/sst/elements/llyr/pes/intPE.h](src/sst/elements/llyr/pes/intPE.h)
- [src/sst/elements/llyr/pes/loadPE.h](src/sst/elements/llyr/pes/loadPE.h)
- [src/sst/elements/llyr/pes/logicPE.h](src/sst/elements/llyr/pes/logicPE.h)
- [src/sst/elements/llyr/pes/processingElement.h](src/sst/elements/llyr/pes/processingElement.h)
- [src/sst/elements/llyr/pes/storePE.h](src/sst/elements/llyr/pes/storePE.h)

</details>



This page provides an overview of specialized simulation components in SST-Elements that extend beyond the core CPU, memory, and network simulation capabilities. These components enable simulation of specialized hardware accelerators and unique computational architectures.

The specialized elements covered in this document include:
- Balar: A GPU simulation interface that connects SST with GPGPU-Sim
- Llyr: A dataflow architecture simulation framework

For information about CPU simulation elements, see [CPU Simulation Elements](#2). For network and communication elements, see [Network and Communication Elements](#4).

## Balar GPU Simulation Interface

Balar is a specialized component that enables GPU simulation within SST by interfacing with GPGPU-Sim, an external GPU simulator. It provides a bridge between SST's memory hierarchy and GPGPU-Sim's internal memory system, allowing for integrated CPU-GPU system simulation.

### Architecture Overview

```mermaid
graph TB
    subgraph "SST Simulation Environment"
        subgraph "CPU Components"
            VANADIS["Vanadis CPU"]
            TEST_CPU["BalarTestCPU"]
        end
        
        subgraph "Memory Hierarchy"
            L1["L1 Cache"]
            L2["L2 Cache"]
            MEM["Memory Controller"]
        end
        
        subgraph "Balar GPU Interface"
            MMIO["BalarMMIO<br/>MMIO Interface"]
            DMA["DMA Engine"]
            HANDLERS["BalarHandlers<br/>Request Handlers"]
        end
        
        subgraph "External GPU Simulator"
            GPGPUSIM["GPGPU-Sim"]
            GPU_CORES["GPU Cores"]
            GPU_MEM["GPU Memory System"]
        end
    end
    
    %% Connections
    VANADIS -- "CUDA API Calls" --> MMIO
    TEST_CPU -- "CUDA API Calls" --> MMIO
    MMIO -- "Memory Requests" --> L1
    L1 --> L2
    L2 --> MEM
    
    MMIO -- "DMA Requests" --> DMA
    DMA -- "Memory Transfers" --> MEM
    
    MMIO <-- "Callback Interface" --> GPGPUSIM
    MMIO -- "Memory Requests" --> GPU_CORES
    GPU_CORES --> GPU_MEM
    
    %% Component relationships
    MMIO -- "Uses" --> HANDLERS
```

Sources: [src/sst/elements/balar/balarMMIO.h](). [src/sst/elements/balar/balarMMIO.cc](). [src/sst/elements/balar/dmaEngine.h](). [src/sst/elements/balar/testcpu/balarTestCPU.h]().

### Key Components

#### BalarMMIO

The `BalarMMIO` component serves as the primary interface between SST and GPGPU-Sim. It provides a memory-mapped I/O interface that:

1. Receives CUDA API calls from CPU components
2. Translates these calls to GPGPU-Sim operations
3. Manages memory transfers between host and device
4. Handles callbacks from GPGPU-Sim when operations complete

```mermaid
classDiagram
    class BalarMMIO {
        +handleEvent(StandardMem::Request*)
        +handleGPUCache(StandardMem::Request*)
        +send_read_request_SST()
        +send_write_request_SST()
        +SST_callback_event_done()
        -mmio_iface: StandardMem*
        -gpu_to_cache_links: StandardMem**
        -pending_packets_per_stream: map
    }
    
    class BalarHandlers {
        +handle(StandardMem::Read*)
        +handle(StandardMem::Write*)
        +handle(StandardMem::ReadResp*)
        +handle(StandardMem::WriteResp*)
    }
    
    BalarMMIO --> BalarHandlers : uses
```

Sources: [src/sst/elements/balar/balarMMIO.h:56-225](). [src/sst/elements/balar/balarMMIO.cc:29-130]().

#### DMA Engine

The DMA Engine facilitates memory transfers between the host and GPU memory spaces:

- Handles large data transfers for CUDA memcpy operations
- Provides efficient movement of data between SST memory hierarchy and GPGPU-Sim
- Operates asynchronously to simulate realistic DMA behavior

```mermaid
graph TB
    subgraph "DMA Engine"
        DMA_CTRL["DMA Controller"]
        TRANSFER["Transfer Engine"]
        QUEUE["Request Queue"]
    end
    
    subgraph "Memory Interfaces"
        MMIO_IF["MMIO Interface"]
        MEM_IF["Memory Interface"]
    end
    
    DMA_CTRL --> QUEUE
    QUEUE --> TRANSFER
    TRANSFER --> MMIO_IF
    TRANSFER --> MEM_IF
    
    MMIO_IF -- "Control Registers" --> DMA_CTRL
    MEM_IF -- "Data Transfer" --> TRANSFER
```

Sources: [src/sst/elements/balar/dmaEngine.h:16-229](). [src/sst/elements/balar/dmaEngine.cc:27-100]().

#### BalarTestCPU

The `BalarTestCPU` component provides a testing framework for Balar:

- Generates CUDA API calls from trace files
- Verifies correctness of GPU operations
- Measures performance metrics
- Enables standalone testing without requiring a full CPU model

```mermaid
graph TB
    subgraph "BalarTestCPU"
        TRACE["CudaAPITraceParser"]
        HANDLER["mmioHandlers"]
        STATS["Statistics"]
    end
    
    TRACE -- "Generate CUDA Calls" --> CPU_CORE["CPU Core Logic"]
    CPU_CORE -- "Send to GPU" --> MEM_IF["Memory Interface"]
    MEM_IF -- "Responses" --> HANDLER
    HANDLER -- "Update" --> STATS
    
    MEM_IF -- "Connect to" --> BALAR["Balar GPU Interface"]
```

Sources: [src/sst/elements/balar/testcpu/balarTestCPU.h:47-169](). [src/sst/elements/balar/testcpu/balarTestCPU.cc:36-85]().

### CUDA API Flow

The following diagram illustrates how CUDA API calls flow through the Balar system:

```mermaid
sequenceDiagram
    participant CPU as CPU Component
    participant MMIO as BalarMMIO
    participant DMA as DMA Engine
    participant MEM as Memory Hierarchy
    participant GPGPU as GPGPU-Sim
    
    CPU->>MMIO: CUDA API Call
    MMIO->>GPGPU: Forward API Call
    
    alt Memory Transfer H2D
        MMIO->>DMA: Request H2D Transfer
        DMA->>MEM: Read Host Memory
        MEM-->>DMA: Data
        DMA->>GPGPU: Write Device Memory
        GPGPU-->>MMIO: H2D Transfer Complete
    end
    
    alt Kernel Execution
        GPGPU->>GPGPU: Execute Kernel
        GPGPU-->>MMIO: Kernel Complete
    end
    
    alt Memory Transfer D2H
        MMIO->>DMA: Request D2H Transfer
        DMA->>GPGPU: Read Device Memory
        GPGPU-->>DMA: Data
        DMA->>MEM: Write Host Memory
        MEM-->>DMA: Transfer Complete
        DMA-->>MMIO: D2H Transfer Complete
    end
    
    MMIO-->>CPU: API Call Complete
```

Sources: [src/sst/elements/balar/balarMMIO.cc:201-562](). [src/sst/elements/balar/testcpu/balarTestCPU.cc:293-367]().

### Memory System Integration

Balar integrates with SST's memory hierarchy to provide realistic memory system simulation:

- GPU memory requests are routed through SST's cache hierarchy
- Memory transfers use DMA for efficient data movement
- Coherence is maintained between CPU and GPU memory spaces

```mermaid
graph TB
    subgraph "CPU Side"
        CPU["CPU"]
        L1C["L1 Cache"]
        L2C["L2 Cache"]
    end
    
    subgraph "GPU Side"
        GPU["GPU Cores"]
        L1G["L1G Cache"]
        L2G["L2G Cache"]
    end
    
    subgraph "Shared Memory System"
        DIR["Directory Controller"]
        MEM["Memory Controller"]
        DRAM["DRAM"]
    end
    
    CPU --> L1C
    L1C --> L2C
    L2C --> DIR
    
    GPU --> L1G
    L1G --> L2G
    L2G --> DIR
    
    DIR --> MEM
    MEM --> DRAM
```

Sources: [src/sst/elements/balar/balarMMIO.cc:158-189](). [src/sst/elements/balar/balarMMIO.h:214-220]().

## Llyr Dataflow Simulation

Llyr is a specialized component for simulating dataflow architectures. It provides a flexible framework for modeling various dataflow computing paradigms, from coarse-grained to fine-grained dataflow systems.

### Architecture Overview

```mermaid
graph TB
    subgraph "Llyr Component"
        CONFIG["LlyrConfig"]
        MAPPER["LlyrMapper"]
        
        subgraph "Graphs"
            HW_GRAPH["Hardware Graph"]
            APP_GRAPH["Application Graph"]
            MAPPED_GRAPH["Mapped Graph"]
        end
        
        subgraph "Processing Elements"
            PE_INT["Integer PEs"]
            PE_FP["Floating Point PEs"]
            PE_LOGIC["Logic PEs"]
            PE_MEM["Memory PEs"]
            PE_CTRL["Control PEs"]
        end
        
        LS_QUEUE["Load/Store Queue"]
    end
    
    subgraph "Memory Interface"
        MEM_IF["StandardMem Interface"]
        CACHE["Cache Hierarchy"]
    end
    
    %% Connections
    CONFIG --> MAPPER
    MAPPER --> HW_GRAPH
    MAPPER --> APP_GRAPH
    MAPPER --> MAPPED_GRAPH
    
    MAPPED_GRAPH --> PE_INT
    MAPPED_GRAPH --> PE_FP
    MAPPED_GRAPH --> PE_LOGIC
    MAPPED_GRAPH --> PE_MEM
    MAPPED_GRAPH --> PE_CTRL
    
    PE_MEM --> LS_QUEUE
    LS_QUEUE --> MEM_IF
    MEM_IF --> CACHE
```

Sources: [src/sst/elements/llyr/llyr.h:39-165](). [src/sst/elements/llyr/llyr.cc:33-129]().

### Key Components

#### LlyrComponent

The main component that orchestrates the dataflow simulation:

- Constructs hardware and application graphs
- Maps application to hardware using a mapper
- Executes the dataflow computation
- Interfaces with the memory hierarchy

```mermaid
classDiagram
    class LlyrComponent {
        +init(phase: uint32_t)
        +setup()
        +finish()
        -tick(currentCycle: Cycle_t): bool
        -constructHardwareGraph(fileName: string)
        -constructSoftwareGraph(fileName: string)
        -doLoadStoreOps(numOps: uint32_t)
        -hardwareGraph_: LlyrGraph~opType~
        -applicationGraph_: LlyrGraph~AppNode~
        -mappedGraph_: LlyrGraph~ProcessingElement*~
        -llyr_mapper_: LlyrMapper*
        -configData_: LlyrConfig*
        -ls_queue_: LSQueue*
    }
    
    class LlyrMemHandlers {
        +handle(StandardMem::Read*)
        +handle(StandardMem::Write*)
        +handle(StandardMem::ReadResp*)
        +handle(StandardMem::WriteResp*)
    }
    
    LlyrComponent --> LlyrMemHandlers : uses
```

Sources: [src/sst/elements/llyr/llyr.h:39-165](). [src/sst/elements/llyr/llyr.cc:33-129]().

#### Processing Elements

Llyr includes various types of processing elements (PEs) that model different computational operations:

| PE Type | Description | Operations |
|---------|-------------|------------|
| IntPE | Integer arithmetic | ADD, SUB, MUL, DIV, REM |
| FpPE | Floating-point arithmetic | FADD, FSUB, FMUL, FDIV |
| LogicPE | Logical operations | AND, OR, XOR, NOT, SLL, SLR |
| LoadPE | Memory load operations | LD, LDADDR, STREAM_LD |
| StorePE | Memory store operations | ST, STADDR, STREAM_ST |
| ControlPE | Control flow operations | BUFFER, REPEATER, MERGE, SEL |
| ComplexPE | Complex operations | TSIN, TCOS, TTAN |

Each PE type implements the `ProcessingElement` interface with specialized behavior for its operation type.

```mermaid
classDiagram
    class ProcessingElement {
        <<abstract>>
        +doCompute(): bool
        +doSend(): bool
        +doReceive(data: LlyrData): bool
        +bindInputQueue(src: ProcessingElement*): uint32_t
        +bindOutputQueue(dst: ProcessingElement*): uint32_t
        #op_binding_: opType
        #processor_id_: uint32_t
        #pending_op_: bool
        #input_queues_: vector~LlyrQueue*~
        #output_queues_: vector~LlyrQueue*~
    }
    
    class IntProcessingElement {
        +doCompute(): bool
    }
    
    class FPProcessingElement {
        +doCompute(): bool
    }
    
    class LogicProcessingElement {
        +doCompute(): bool
    }
    
    class LoadProcessingElement {
        +doCompute(): bool
        +doReceive(data: LlyrData): bool
    }
    
    class StoreProcessingElement {
        +doCompute(): bool
        +doReceive(data: LlyrData): bool
    }
    
    ProcessingElement <|-- IntProcessingElement
    ProcessingElement <|-- FPProcessingElement
    ProcessingElement <|-- LogicProcessingElement
    ProcessingElement <|-- LoadProcessingElement
    ProcessingElement <|-- StoreProcessingElement
```

Sources: [src/sst/elements/llyr/pes/processingElement.h:54-576](). [src/sst/elements/llyr/pes/intPE.h:27-321](). [src/sst/elements/llyr/pes/fpPE.h:30-318](). [src/sst/elements/llyr/pes/logicPE.h:27-180](). [src/sst/elements/llyr/pes/loadPE.h:27-168](). [src/sst/elements/llyr/pes/storePE.h:29-214]().

#### Graph Mapping

Llyr uses a mapping system to map application graphs to hardware graphs:

- Hardware graph defines the available processing elements and their connections
- Application graph defines the computational dataflow
- Mapper assigns application nodes to hardware PEs
- Mapped graph represents the final execution plan

```mermaid
graph TB
    subgraph "Mapping Process"
        APP["Application Graph<br/>(Computation)"]
        HW["Hardware Graph<br/>(Resources)"]
        MAPPER["Mapper<br/>(Assignment)"]
        MAPPED["Mapped Graph<br/>(Execution)"]
    end
    
    APP --> MAPPER
    HW --> MAPPER
    MAPPER --> MAPPED
    
    subgraph "Mapper Types"
        SIMPLE["SimpleMapper<br/>(Basic Mapping)"]
        PY["PyMapper<br/>(Python-based Mapping)"]
    end
    
    MAPPER --- SIMPLE
    MAPPER --- PY
```

Sources: [src/sst/elements/llyr/mappers/llyrMapper.h:31-233](). [src/sst/elements/llyr/mappers/simpleMapper.h:28-233](). [src/sst/elements/llyr/mappers/pyMapper.h:45-233]().

### Dataflow Execution Model

Llyr implements a dataflow execution model where:

1. Processing elements (PEs) execute when all required inputs are available
2. Results are pushed to output queues
3. Connected PEs consume data from their input queues
4. Memory operations are handled through a load/store queue

```mermaid
sequenceDiagram
    participant PE1 as Source PE
    participant Q as Queue
    participant PE2 as Destination PE
    participant LSQ as Load/Store Queue
    participant MEM as Memory
    
    PE1->>Q: Push Data Token
    Q->>PE2: Data Available
    
    alt Memory Operation
        PE2->>LSQ: Request Memory Op
        LSQ->>MEM: Issue Memory Request
        MEM-->>LSQ: Memory Response
        LSQ-->>PE2: Return Data
    end
    
    PE2->>PE2: Process Data
    PE2->>Q: Push Result
```

Sources: [src/sst/elements/llyr/llyr.cc:215-286](). [src/sst/elements/llyr/pes/processingElement.h:215-350]().

### Memory System Integration

Llyr integrates with SST's memory hierarchy through the `StandardMem` interface:

- Load operations fetch data from memory
- Store operations write data to memory
- Memory requests are queued and managed through the LSQueue
- Memory responses are routed back to the requesting PE

```mermaid
graph TB
    subgraph "Llyr Component"
        PE_LD["Load PE"]
        PE_ST["Store PE"]
        LSQ["Load/Store Queue"]
        MEM_HANDLERS["LlyrMemHandlers"]
    end
    
    subgraph "Memory System"
        MEM_IF["StandardMem Interface"]
        CACHE["Cache Hierarchy"]
        MEM["Main Memory"]
    end
    
    PE_LD -- "Load Request" --> LSQ
    PE_ST -- "Store Request" --> LSQ
    
    LSQ -- "Issue Request" --> MEM_IF
    MEM_IF -- "Response" --> MEM_HANDLERS
    MEM_HANDLERS -- "Update" --> LSQ
    LSQ -- "Return Data" --> PE_LD
    
    MEM_IF -- "Memory Access" --> CACHE
    CACHE -- "Memory Access" --> MEM
```

Sources: [src/sst/elements/llyr/llyr.cc:288-365](). [src/sst/elements/llyr/lsQueue.h:1-100]().

## Comparison of Specialized Elements

| Feature | Balar | Llyr |
|---------|-------|------|
| **Architecture Type** | GPU | Dataflow |
| **External Dependencies** | GPGPU-Sim | None |
| **Memory Interface** | StandardMem | StandardMem |
| **Programming Model** | CUDA | Custom Dataflow |
| **Execution Model** | SIMT | Dataflow |
| **Primary Use Case** | CPU-GPU Heterogeneous Systems | Dataflow Accelerators |
| **Integration Method** | MMIO Interface | Direct Memory Interface |

Sources: [src/sst/elements/balar/balarMMIO.h:56-225](). [src/sst/elements/llyr/llyr.h:39-165]().

## Conclusion

The specialized simulation elements in SST provide capabilities for modeling advanced computing architectures beyond traditional CPUs:

- **Balar** enables integrated CPU-GPU simulation by connecting SST with GPGPU-Sim, allowing for realistic modeling of heterogeneous computing systems.

- **Llyr** provides a flexible framework for simulating dataflow architectures, supporting various computational models from coarse-grained to fine-grained dataflow.

These specialized elements extend SST's simulation capabilities to cover a broader range of modern computing architectures, enabling researchers to explore heterogeneous and specialized computing systems.

---

