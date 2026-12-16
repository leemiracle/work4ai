# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to SpAtten, an efficient algorithm-architecture co-design for sparse attention in Large Language Models (LLMs). It explains the system's dual software/hardware architecture, key innovations, and major components.

For detailed setup instructions, see [Getting Started](#2). For software implementation details, see [Software Guide](#3). For hardware architecture documentation, see [Hardware Architecture](#4). For core concepts like token pruning and progressive quantization, see [Key Concepts](#1.2).

**Sources:** [README.md:1-22]()

## What is SpAtten?

SpAtten (Sparse Attention) is an algorithm-architecture co-design that improves LLM efficiency through dynamic sparsity. Unlike traditional weight pruning, SpAtten implements **cascade pruning** that selects important tokens and attention heads on-the-fly during inference, with no trainable weights in the attention mechanism.

The system addresses the computational and memory bottlenecks of attention mechanisms in transformer-based LLMs by leveraging three key insights:

1. **Token Sparsity**: Natural language contains significant redundancy—not all tokens in a sequence are equally important for generating the next token.
2. **Head Sparsity**: Different attention heads contribute varying levels of information, allowing less critical heads to be pruned.
3. **Quantization Opportunities**: Progressive quantization can trade computation for memory bandwidth by fetching high-order bits first and refining only when necessary.

SpAtten implements these concepts in two complementary forms:

- **SpAtten-LLM**: A software library (`spatten_llm`) that integrates with Hugging Face transformers to enable KV cache pruning during Llama inference
- **SpAtten Hardware**: An RTL-level accelerator design with specialized pipeline stages for token selection, progressive quantization, and attention computation

**Sources:** [README.md:10-21]()

## System Architecture Overview

SpAtten consists of three major subsystems that work together to demonstrate and evaluate sparse attention:

```mermaid
graph TB
    subgraph Software["Software Layer: spatten_llm"]
        LLAMA["run_spatten_llama.py<br/>Llama Inference Entry Point"]
        ENABLE["enable_spatten_llm()<br/>Monkey-patch Hugging Face"]
        PRUNE["KV Cache Pruning<br/>Token Selection Logic"]
        DATASET["data/mt_bench.jsonl<br/>Test Dataset"]
    end
    
    subgraph Hardware["Hardware Layer: Scala/SpinalHDL"]
        CONTROLLER["SpAttenController.scala<br/>Main Pipeline Orchestrator"]
        TOPK["TopK.scala<br/>Token/Head Selection Engine"]
        MATFETCH["MatrixFetcher.scala<br/>DRAM Interface with AXI4"]
        DOTPROD["DotProduct.scala<br/>Q*K Computation"]
        MULTVAL["MultiplyValue.scala<br/>Prob*V Computation"]
        REQUANT["RequantDecision.scala<br/>Progressive Quantization"]
        BUFFER["Buffer.scala + BufferManager.scala<br/>KV Storage Management"]
    end
    
    subgraph Simulation["Simulation Layer: Testing & Validation"]
        PYDRIVER["run_spatten_hardware.py<br/>Python Orchestration"]
        TESTHARNESS["TestSpAtten.scala<br/>Scala Test Harness"]
        VERILATOR["Verilator v4.218<br/>RTL Simulator"]
        RAMULATOR["Ramulator2<br/>DRAM Timing Model"]
        WORKLOAD["workloads/*.csv<br/>Layer Statistics"]
    end
    
    USER["User/Application"]
    DRAM["HBM2 Memory"]
    
    USER -->|"Inference Request"| LLAMA
    LLAMA --> ENABLE
    ENABLE --> PRUNE
    DATASET --> LLAMA
    
    CONTROLLER --> TOPK
    CONTROLLER --> MATFETCH
    CONTROLLER --> DOTPROD
    CONTROLLER --> MULTVAL
    CONTROLLER --> REQUANT
    CONTROLLER --> BUFFER
    
    MATFETCH <-->|"AXI4 Read"| DRAM
    
    WORKLOAD --> PYDRIVER
    PYDRIVER --> TESTHARNESS
    TESTHARNESS --> VERILATOR
    VERILATOR <-->|"DPI-C"| RAMULATOR
    RAMULATOR <--> DRAM
    
    PRUNE -.->|"Algorithm Concept"| TOPK
    PRUNE -.->|"Algorithm Concept"| REQUANT
```

**Diagram: SpAtten System Components and Their Relationships**

**Sources:** [README.md:37-102](), [run_spatten_llama.py:1-96](), [SpAttenController.scala:1-20](), [run_spatten_hardware.py:1-46]()

### Software Layer: spatten_llm

The software layer implements algorithm-level sparse attention optimizations for practical LLM inference. The main components are:

| Component | File | Purpose |
|-----------|------|---------|
| Entry Point | `run_spatten_llama.py` | Launches Llama chatbot with SpAtten optimizations |
| Core Library | `spatten_llm/` package | Provides `enable_spatten_llm()` for monkey-patching Hugging Face models |
| Pruning Logic | Inside `spatten_llm/` | Implements token importance scoring and KV cache management |
| Test Data | `data/mt_bench.jsonl` | MT-Bench dataset for evaluation |

The software uses attention scores collected during forward passes to rank token importance, then prunes the KV cache based on configurable thresholds (`start_size`, `important_size`, `recent_size`). This reduces memory footprint for long-context inference.

**Sources:** [README.md:37-55](), [run_spatten_llama.py:1-96](), [setup.py:1-6]()

### Hardware Layer: Accelerator Pipeline

The hardware layer is a specialized attention accelerator implemented in Scala using SpinalHDL. The design is synthesizable to RTL and optimized for memory bandwidth efficiency in generative LLM workloads.

```mermaid
graph LR
    subgraph Pipeline["SpAtten Hardware Pipeline"]
        REQ["Request Input"]
        
        STAGE1["Stage 1: Key Fetch<br/>MatrixFetcher + Buffer"]
        STAGE2["Stage 2: Q*K Compute<br/>DotProduct + Softmax"]
        STAGE3["Stage 3: Token Select<br/>TopK + QuickSelect"]
        STAGE4["Stage 4: Value Fetch<br/>MatrixFetcher + Buffer"]
        STAGE5["Stage 5: Prob*V<br/>MultiplyValue"]
        
        RESP["Response Output"]
        
        FEEDBACK["RequantDecision<br/>Confidence Check"]
    end
    
    REQ --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> STAGE4
    STAGE4 --> STAGE5
    STAGE5 --> RESP
    
    STAGE2 --> FEEDBACK
    FEEDBACK -.->|"Low Confidence:<br/>Fetch LSBs"| STAGE1
```

**Diagram: SpAtten Hardware Pipeline Stages**

Key hardware modules:

- **`SpAttenController`** [SpAttenController.scala:10-538](): Orchestrates the 5-stage pipeline and manages data flow between components
- **`TopK`** [TopK.scala:1-179](): Performs parallel top-k selection using QuickSelect algorithm for token/head pruning
- **`MatrixFetcher`** [MatrixFetcher.scala:1-300](): Handles AXI4-based DRAM reads with bitwidth conversion support
- **`DotProduct`** [DotProduct.scala:1-150](): Computes Q*K using Broadcast-Multiply-Reduce (BMR) primitives
- **`MultiplyValue`** [MultiplyValue.scala:1-120](): Computes attention probabilities × value matrix
- **`RequantDecision`** [RequantDecision.scala:1-80](): Implements progressive quantization logic—decides whether to refetch LSBs based on confidence
- **`Buffer`/`BufferManager`** [Buffer.scala:1-250](), [BufferManager.scala:1-180](): Manage on-chip storage for key/value matrices with multi-bank RAM

**Sources:** [README.md:91-102](), [SpAttenController.scala:1-538]()

### Simulation Layer: Validation Infrastructure

The simulation infrastructure bridges software concepts to cycle-accurate hardware evaluation:

```mermaid
graph TB
    subgraph Workflow["Simulation Workflow"]
        CSV["Workload CSV<br/>hardware/workloads/*.csv"]
        PYORCH["run_spatten_hardware.py<br/>Python Orchestration"]
        SBT["SBT Build System<br/>build.sbt"]
        TESTSCALA["TestSpAtten.scala<br/>Simulation Entry Point"]
        SPINAL["SpinalHDL Compiler<br/>Generates Verilog"]
        VERILOG["Generated Verilog RTL"]
        VERILT["Verilator<br/>C++ Model Generator"]
        EXEC["Simulation Executable"]
        RAMU["Ramulator2 + DPI<br/>Memory Timing"]
        RESULTS["summary.txt<br/>sram-stats.txt<br/>Performance Metrics"]
    end
    
    CSV --> PYORCH
    PYORCH --> SBT
    SBT --> TESTSCALA
    TESTSCALA --> SPINAL
    SPINAL --> VERILOG
    VERILOG --> VERILT
    VERILT --> EXEC
    EXEC <--> RAMU
    EXEC --> RESULTS
```

**Diagram: Hardware Simulation Build and Execution Flow**

The simulation layer uses:
- **Python driver** (`run_spatten_hardware.py`): Orchestrates build and execution
- **Scala test harness** (`TestSpAtten.scala`): Configures and drives the hardware simulation
- **Verilator**: Compiles RTL to cycle-accurate C++ model
- **Ramulator2**: Provides realistic HBM2 memory timing via DPI-C interface
- **CSV workloads**: Define per-layer attention parameters (sequence length, head count, dimensions)

**Sources:** [README.md:57-90](), [run_spatten_hardware.py:1-46](), [TestSpAtten.scala:1-200]()

## Key Innovations

SpAtten introduces four main algorithmic innovations implemented across both software and hardware:

| Innovation | Software Implementation | Hardware Implementation |
|-----------|-------------------------|-------------------------|
| **KV Token Pruning** | Rank tokens by attention scores, keep top-k + recent + start tokens | `TopK` engine with `QuickSelect` for parallel selection |
| **Head Pruning** | Remove unimportant attention heads during inference | Integrated into `TopK` for head dimension selection |
| **Progressive Quantization** | Not implemented in software | `RequantDecision` + `MatrixFetcher` MSB/LSB fetching |
| **Cascade Pruning** | Dynamic token selection per generation step | Pipeline architecture with feedback from `RequantDecision` |

For detailed explanations of these concepts, see [Key Concepts](#1.2).

**Sources:** [README.md:11-21]()

## Repository Structure

The codebase is organized into three main directories:

```
spatten/
├── spatten_llm/              # Python software library
│   ├── __init__.py
│   └── [pruning implementation]
├── spatten_hardware/
│   ├── hardware/             # Scala/SpinalHDL accelerator design
│   │   ├── src/main/scala/spatten/
│   │   │   ├── SpAttenController.scala
│   │   │   ├── TopK.scala
│   │   │   ├── MatrixFetcher.scala
│   │   │   └── [other components]
│   │   ├── workloads/        # CSV test workloads
│   │   ├── dpi/              # DPI-C bridge for Ramulator
│   │   └── third_party/ramulator2/
│   └── simulator/            # Fast behavior model (legacy)
├── data/                     # Test datasets (mt_bench.jsonl)
├── run_spatten_llama.py      # Software entry point
├── run_spatten_hardware.py   # Hardware simulation entry point
├── setup.py                  # Python package setup
└── build.sbt                 # Scala build configuration
```

**Sources:** [README.md:1-135](), [setup.py:1-6](), [build.sbt:1-20]()

## Configuration and Parameters

SpAtten uses configuration objects to parameterize both software and hardware:

### Software Configuration

Software pruning is controlled by three parameters passed to `enable_spatten_llm()`:
- `start_size`: Number of initial prompt tokens to always keep
- `important_size`: Number of high-importance tokens to keep (selected by attention scores)
- `recent_size`: Number of recent tokens to always keep

### Hardware Configuration

Hardware is parameterized via `SpAttenConfig` [TestSpAtten.scala:75-96]() which includes:
- Buffer sizes for key/value storage
- AXI4 bus configuration for DRAM interface
- BMR (Broadcast-Multiply-Reduce) array dimensions
- TopK selection parameters
- Progressive quantization thresholds

For detailed configuration documentation, see [Configuration System](#6.2).

**Sources:** [README.md:54-55](), [TestSpAtten.scala:75-96]()

## Getting Started

To begin using SpAtten:

1. **For software inference**: See [Software Installation](#2.1) and [Running SpAtten Llama Chatbot](#2.2)
2. **For hardware simulation**: See [Hardware Simulation Setup](#2.3) and [Running Hardware Simulations](#5.2)
3. **For development**: See [Development Guide](#6)

### Quick Start Commands

Software (Llama chatbot):
```bash
# Install dependencies
pip install torch transformers==4.33.0 accelerate
python setup.py develop

# Run chatbot with SpAtten enabled
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py --enable_spatten
```

Hardware simulation:
```bash
# Build Ramulator2 and DPI library
cd spatten_hardware/hardware/third_party/ramulator2
mkdir build && cd build && cmake .. && make

# Run simulation
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

**Sources:** [README.md:39-90]()

## System Requirements

- **Software**: Python 3.8+, PyTorch, Transformers 4.33.0, CUDA-capable GPU
- **Hardware Simulation**: Verilator v4.218, SBT, GCC/G++ 12+, CMake
- **Memory**: Sufficient RAM for LLM inference (software) or Verilator simulation (hardware)

**Sources:** [README.md:39-66]()

## Academic Context

SpAtten was published at HPCA 2021 and won the 1st Place Award at 2023 DAC University Demo. It has been featured on the MIT Homepage and MIT News for its contributions to efficient language model processing.

For citation information, see [License and Citation](#7.1).

**Sources:** [README.md:5-6, 13-16, 113-124]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_llama.py](run_spatten_llama.py)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

This document describes the dual software/hardware architecture of SpAtten, explaining how algorithmic optimizations for sparse attention (token pruning, head pruning, progressive quantization) are implemented in both a practical software library for LLM inference and a specialized hardware accelerator. The architecture consists of three main layers: the **software layer** (SpAtten-LLM), the **hardware layer** (SpAtten accelerator), and the **simulation infrastructure** that bridges them.

For details on the core optimization techniques, see [Key Concepts](#1.2). For step-by-step usage instructions, see [Getting Started](#2). For in-depth hardware implementation details, see [Hardware Architecture](#4).

---

## Dual-Layer Architecture Overview

SpAtten implements the same sparse attention algorithms at two levels: as a Python library for practical LLM inference and as a hardware accelerator for maximum efficiency. The simulation infrastructure allows validation of hardware behavior against software reference implementations.

```mermaid
graph TB
    subgraph Software["Software Layer (SpAtten-LLM)"]
        RunLlama["run_spatten_llama.py<br/>Inference Driver"]
        EnableFunc["enable_spatten_llm()<br/>Model Patching"]
        LlamaAttn["LlamaAttention<br/>Attention Module"]
        KVCache["KVCache<br/>Token Pruning Logic"]
    end
    
    subgraph Hardware["Hardware Layer (SpAtten Accelerator)"]
        Controller["SpAttenController<br/>Pipeline Orchestrator"]
        TopKEngine["TopK<br/>Token Selection"]
        MatFetch["MatrixFetcher<br/>DRAM Interface"]
        DotProd["DotProduct<br/>Q*K Computation"]
        RequantDec["RequantDecision<br/>Progressive Quantization"]
        MultiVal["MultiplyValue<br/>Prob*V Computation"]
    end
    
    subgraph Simulation["Simulation Infrastructure"]
        PyDriver["run_spatten_hardware.py<br/>Build Orchestration"]
        TestHarness["TestSpAtten.scala<br/>Test Driver"]
        Verilator["Verilator<br/>RTL Simulation"]
        Ramulator["Ramulator2<br/>Memory Simulation"]
    end
    
    subgraph Concepts["Shared Algorithmic Concepts"]
        TokenPrune["Token Pruning:<br/>Select top-k important tokens"]
        ProgQuant["Progressive Quantization:<br/>MSB-first, fetch LSB on demand"]
        HeadPrune["Head Pruning:<br/>Remove redundant attention heads"]
    end
    
    RunLlama --> EnableFunc
    EnableFunc --> LlamaAttn
    EnableFunc --> KVCache
    
    Controller --> TopKEngine
    Controller --> MatFetch
    Controller --> DotProd
    Controller --> RequantDec
    Controller --> MultiVal
    
    PyDriver --> TestHarness
    TestHarness --> Verilator
    Verilator --> Ramulator
    
    TokenPrune -.Algorithm.-> KVCache
    TokenPrune -.Algorithm.-> TopKEngine
    
    ProgQuant -.Algorithm.-> RequantDec
    
    HeadPrune -.Algorithm.-> KVCache
    
    PyDriver -.Validates.-> Controller
```

**Sources:** [README.md:10-17](), [README.md:91-102](), [run_spatten_llama.py:1-145](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:1-15]()

---

## Software Layer: SpAtten-LLM

The software layer implements token and head pruning for Transformer-based LLMs using PyTorch. It operates by patching Hugging Face's model implementations to enable dynamic KV cache pruning during inference.

### Key Software Components

| Component | File | Purpose |
|-----------|------|---------|
| `enable_spatten_llm()` | `spatten_llm/enable_spatten_llm.py` | Patches LlamaAttention to collect attention scores and enable pruning |
| `KVCache` | `spatten_llm/enable_spatten_llm.py` | Implements token pruning strategy (start + important + recent) |
| `spatten_inference()` | `run_spatten_llama.py:60-88` | Main inference loop with per-token pruning |
| `LlamaAttention` | Hugging Face Transformers | Attention module modified to expose attention scores |

### Software Execution Flow

```mermaid
graph LR
    Start["User Prompt"]
    Load["load()<br/>Load Llama Model"]
    Enable["enable_spatten_llm()<br/>Patch Model"]
    Tokenize["Tokenize Prompt"]
    FirstGen["greedy_generate()<br/>Generate First Token"]
    
    subgraph "Per-Token Loop"
        CollectScores["Collect attn_scores<br/>from LlamaAttention"]
        Prune["kv_cache.apply_token_pruning()<br/>Prune Low-Importance Tokens"]
        GenNext["greedy_generate()<br/>Generate Next Token"]
    end
    
    Output["Generated Response"]
    
    Start --> Load
    Load --> Enable
    Enable --> Tokenize
    Tokenize --> FirstGen
    FirstGen --> CollectScores
    CollectScores --> Prune
    Prune --> GenNext
    GenNext --> CollectScores
    GenNext --> Output
```

The software layer uses a three-part pruning strategy controlled by parameters `start_size`, `important_size`, and `recent_size`. After generating each token (except the first), it:
1. Collects attention scores from all attention layers
2. Ranks tokens by importance
3. Keeps start tokens (prompt prefix), most important tokens (by attention score), and recent tokens (temporal locality)
4. Prunes remaining tokens from the KV cache

**Sources:** [run_spatten_llama.py:60-88](), [README.md:51-55](), [README.md:14-16]()

---

## Hardware Layer: SpAtten Accelerator

The hardware layer is a specialized accelerator implemented in SpinalHDL (Scala) that performs sparse attention computation with hardware support for token pruning and progressive quantization. The design is optimized for memory bandwidth reduction during LLM inference.

### Core Hardware Pipeline

```mermaid
graph LR
    Req["SpAttenRequest"]
    
    subgraph "Key Processing"
        AllocKey["BufferManager<br/>Allocate Key Buffer"]
        FetchKey["MatrixFetcher<br/>Fetch Key Matrix"]
        WriteKey["Buffer.write_data<br/>Write to Key Buffer"]
        ReadKey["Buffer.read_data<br/>Read from Key Buffer"]
    end
    
    subgraph "Attention Computation"
        DotProd["DotProduct<br/>Q*K via BMR"]
        Softmax["Softmax<br/>Normalize (Passthrough)"]
        RequantDec["RequantDecision<br/>Check Confidence"]
    end
    
    subgraph "Token Selection"
        TopK["TopK<br/>QuickSelect + PrefixSum"]
    end
    
    subgraph "Value Processing"
        AllocVal["BufferManager<br/>Allocate Value Buffer"]
        FetchVal["MatrixFetcher<br/>Fetch Value Matrix"]
        WriteVal["Buffer.write_data<br/>Write to Value Buffer"]
        ReadVal["Buffer.read_data<br/>Read from Value Buffer"]
    end
    
    subgraph "Final Computation"
        MultiVal["MultiplyValue<br/>Attention*Value via BMR"]
    end
    
    Resp["SpAttenResponse"]
    
    Req --> AllocKey
    AllocKey --> FetchKey
    FetchKey --> WriteKey
    WriteKey --> ReadKey
    ReadKey --> DotProd
    DotProd --> Softmax
    Softmax --> RequantDec
    
    RequantDec -->|"Low Confidence"| FetchKey
    RequantDec -->|"High Confidence"| TopK
    
    TopK --> AllocVal
    AllocVal --> FetchVal
    FetchVal --> WriteVal
    WriteVal --> ReadVal
    ReadVal --> MultiVal
    MultiVal --> Resp
```

The pipeline implements five major stages orchestrated by `SpAttenController`:

1. **Key Matrix Fetching**: Loads pruned key vectors from DRAM via AXI4 bus
2. **Q\*K Computation**: Computes attention scores using the `DotProduct` unit with BMR (Broadcast-Multiply-Reduce)
3. **Progressive Quantization Decision**: `RequantDecision` checks if MSB-only computation has sufficient confidence; if not, fetches LSBs and recomputes
4. **Top-K Selection**: `TopK` engine selects most important tokens using QuickSelect algorithm
5. **Value Computation**: Fetches selected value vectors and computes weighted sum via `MultiplyValue`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-788](), [README.md:91-102]()

### Hardware Component Hierarchy

```mermaid
graph TD
    SpAttenController["SpAttenController<br/>spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala"]
    
    subgraph "Memory Management"
        BufferManager["BufferManager<br/>Allocation Logic"]
        Buffer["Buffer<br/>MultiBankRAM Wrapper"]
        MultiBankRAM["MultiBankRAM<br/>Banked SRAM"]
    end
    
    subgraph "Compute Units"
        DotProduct["DotProduct"]
        MultiplyValue["MultiplyValue"]
        BMR["BMR<br/>Broadcast-Multiply-Reduce"]
        ALUArray["ALUArray<br/>Parallel ALUs"]
        ReductionTree["ReductionTree<br/>Hierarchical Sum"]
    end
    
    subgraph "Selection Logic"
        TopK["TopK"]
        QuickSelect["QuickSelect<br/>K-th Element"]
        PrefixSum["PrefixSum<br/>Cumulative Sum"]
        ZeroEliminator["ZeroEliminator<br/>Compaction"]
    end
    
    subgraph "Memory Interface"
        MatrixFetcher["MatrixFetcher"]
        AXIDataLoader["AXIDataLoader<br/>DMA Engine"]
        Axi4ReadOnly["Axi4ReadOnly<br/>Bus Interface"]
    end
    
    subgraph "Decision Logic"
        RequantDecision["RequantDecision"]
        Softmax["Softmax<br/>Currently Passthrough"]
    end
    
    SpAttenController --> BufferManager
    SpAttenController --> Buffer
    SpAttenController --> DotProduct
    SpAttenController --> MultiplyValue
    SpAttenController --> TopK
    SpAttenController --> MatrixFetcher
    SpAttenController --> RequantDecision
    SpAttenController --> Softmax
    
    Buffer --> MultiBankRAM
    
    DotProduct --> BMR
    MultiplyValue --> BMR
    BMR --> ALUArray
    BMR --> ReductionTree
    
    TopK --> QuickSelect
    TopK --> PrefixSum
    TopK --> ZeroEliminator
    
    MatrixFetcher --> AXIDataLoader
    MatrixFetcher --> Axi4ReadOnly
```

**Key Hardware Abstractions:**

- **`SpAttenController`**: Top-level pipeline manager that instantiates and connects all stages [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-788]()
- **`Buffer` + `BufferManager`**: On-chip SRAM with banked access for high throughput, managed by first-in-first-out allocation [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala]()
- **`BMR` (Broadcast-Multiply-Reduce)**: Reusable compute primitive used by both `DotProduct` and `MultiplyValue` units
- **`TopK`**: Implements hardware-efficient top-k selection via QuickSelect algorithm [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:77-179]()
- **`MatrixFetcher`**: Manages all DRAM reads with bitwidth conversion for quantization [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala]()
- **`RequantDecision`**: Implements progressive quantization by checking confidence and triggering LSB refetch [spatten_hardware/hardware/src/main/scala/spatten/RequantDecision.scala]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-65](), [README.md:96-102]()

---

## Simulation Infrastructure

The simulation infrastructure enables cycle-accurate evaluation of the hardware accelerator with realistic memory timing. It uses a three-layer architecture spanning Python, Scala, and C++.

### Simulation Stack

```mermaid
graph TB
    CSV["Workload CSV<br/>hardware/workloads/*.csv"]
    
    subgraph "Python Layer"
        PyRun["run_spatten_hardware.py"]
        SBTCompile["subprocess: sbt compile"]
        VerilatorSetup["Verilator Configuration"]
    end
    
    subgraph "Scala/SpinalHDL Layer"
        TestSpAtten["TestSpAtten.scala<br/>Test Harness"]
        SpinalCompile["SpinalHDL.compile()<br/>Generate Verilog"]
        SimConfig["SimConfig<br/>withWave, optimized"]
        SpAttenController["SpAttenController<br/>Hardware Design"]
    end
    
    subgraph "Execution Layer"
        JavaVM["Java Virtual Machine"]
        Verilator["Verilator C++ Model"]
        DRAMSimDPI["DRAMSimDPIDriver.sv<br/>DPI-C Bridge"]
        Ramulator2["Ramulator2<br/>libramulator.so"]
    end
    
    subgraph "Outputs"
        Summary["summary.txt<br/>Performance Metrics"]
        SRAMStats["sram-stats.txt<br/>Buffer Statistics"]
        Waveform["spatten.fst<br/>Debug Waveform"]
    end
    
    CSV --> PyRun
    PyRun --> SBTCompile
    PyRun --> VerilatorSetup
    
    SBTCompile --> TestSpAtten
    TestSpAtten --> SpinalCompile
    TestSpAtten --> SimConfig
    SpinalCompile --> SpAttenController
    
    TestSpAtten --> JavaVM
    JavaVM --> Verilator
    Verilator <--> DRAMSimDPI
    DRAMSimDPI <--> Ramulator2
    
    Verilator --> Summary
    Verilator --> SRAMStats
    Verilator -.Optional.-> Waveform
```

### Simulation Workflow

1. **Python Orchestration**: `run_spatten_hardware.py` reads workload CSV, invokes SBT to compile Scala code, and configures Verilator
2. **Scala Compilation**: `TestSpAtten.scala` uses SpinalHDL to generate Verilog from `SpAttenController` and configures simulation parameters
3. **C++ Execution**: Verilator compiles the Verilog to a cycle-accurate C++ model
4. **Memory Simulation**: `DRAMSimDPIDriver.sv` bridges Verilator to Ramulator2 via DPI-C for realistic HBM2 timing
5. **Result Collection**: Simulation outputs performance metrics, SRAM access statistics, and optional waveforms

**Simulation Configuration Files:**

| File | Purpose |
|------|---------|
| `run_spatten_hardware.py` | Python build and run orchestrator |
| `TestSpAtten.scala` | Scala test harness and SpinalHDL configuration |
| `ramulator_config.yaml` | HBM2 memory timing parameters |
| `dpi/Makefile` | DPI-C library build configuration |
| `hardware/workloads/*.csv` | Per-layer attention workload specifications |

**Sources:** [README.md:57-90](), Diagram 4 from high-level overview

---

## Algorithm-to-Hardware Mapping

The following table shows how algorithmic concepts in the software layer map to hardware components in the accelerator:

| Algorithm (Software) | Implementation | Hardware Component | Implementation |
|----------------------|----------------|-------------------|----------------|
| **Token Pruning** | `KVCache.apply_token_pruning()` ranks tokens by attention scores, keeps top-k | `TopK.scala` | QuickSelect algorithm finds k-th largest element in parallel, PrefixSum computes selection indices |
| **Progressive Quantization** | Not implemented in software (hardware-specific optimization) | `RequantDecision.scala` | Checks confidence of MSB-only computation; if low, triggers LSB refetch via feedback to `MatrixFetcher` |
| **Head Pruning** | Implicit via pruning strategy (keeps important heads) | Not explicitly implemented | Could be added via head-wise TopK selection |
| **Q\*K Computation** | PyTorch `torch.matmul(Q, K.transpose())` | `DotProduct.scala` | Uses BMR (Broadcast-Multiply-Reduce) primitive with parallel ALU array and reduction tree |
| **Attention\*V** | PyTorch `torch.matmul(attn, V)` | `MultiplyValue.scala` | Uses same BMR primitive for weighted sum of value vectors |
| **Softmax** | PyTorch `torch.softmax(scores, dim=-1)` | `Softmax.scala` | Currently passthrough due to floating-point IP limitations in Verilator |

### Progressive Quantization Detail

Progressive quantization is a hardware-specific optimization not present in the software layer. It reduces DRAM bandwidth by:

1. **Initial Fetch**: `MatrixFetcher` loads only MSBs of key matrix from DRAM
2. **Initial Computation**: `DotProduct` computes Q\*K with reduced precision
3. **Confidence Check**: `RequantDecision` evaluates if results have sufficient confidence (threshold check)
4. **Conditional Refetch**: If confidence is low, `RequantDecision` triggers feedback loop to `MatrixFetcher` to load LSBs
5. **Recomputation**: `DotProduct` recomputes with full precision

This feedback mechanism is implemented via the `requantize_report` stream and `StageRequantizeOrRelease` in `SpAttenController`:

```mermaid
graph LR
    MatFetch["MatrixFetcher<br/>Fetch MSBs"]
    DotProd["DotProduct<br/>Compute Q*K"]
    RequantDec["RequantDecision<br/>Check Confidence"]
    
    MatFetch --> DotProd
    DotProd --> RequantDec
    
    RequantDec -->|"Confidence Low<br/>requantize_report"| MatFetch
    RequantDec -->|"Confidence OK"| Next["Continue to TopK"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:132-175](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406](), [README.md:21]()

---

## Configuration and Parameterization

Both software and hardware layers are highly configurable to support different model sizes and optimization strategies.

### Software Configuration

Parameters passed to `enable_spatten_llm()`:

- `start_size`: Number of initial prompt tokens to always keep (default: 0)
- `important_size`: Number of high-importance tokens selected by attention scores (default: 150)
- `recent_size`: Number of recent tokens to keep for temporal locality (default: 150)

### Hardware Configuration

The `SpAttenConfig` object (Scala implicit parameter) configures:

- `numMultipliers`: Parallelism of compute units (default: 64)
- `numSoftMaxUnit`: Number of parallel softmax units
- `numMatrixFetcherChannel`: DRAM fetch parallelism
- `numBufferLines`: On-chip buffer capacity
- `maxNumKey`: Maximum sequence length
- `sizeD`: Model dimension (e.g., 64 for dimension)
- `dramBusConfig`: AXI4 bus parameters (width, addressing)

**Sources:** [run_spatten_llama.py:109-115](), [run_spatten_llama.py:128-137]()

---

## Data Flow Summary

### Software Data Flow

```
User Prompt 
  → Tokenize 
  → Generate First Token 
  → [Loop: Collect Attention Scores → Prune KV Cache → Generate Next Token] 
  → Output Response
```

### Hardware Data Flow

```
SpAttenRequest 
  → Allocate Key Buffer 
  → Fetch Key Matrix (MSBs) 
  → Compute Q*K 
  → [Optional: Requantize with LSBs] 
  → TopK Selection 
  → Fetch Value Matrix 
  → Compute Attention*Value 
  → SpAttenResponse
```

The hardware pipeline is pipelined and can process multiple requests concurrently at different stages, managed by the streaming interfaces (`Stream[T]`) provided by SpinalHDL.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:75-788](), [run_spatten_llama.py:60-88]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page explains the four core algorithmic concepts that define SpAtten's approach to efficient attention computation:

1. **KV Token Pruning** - dynamically removing unimportant tokens from the key-value cache
2. **Head Pruning** - eliminating redundant attention heads
3. **Progressive Quantization** - adaptively fetching low-precision then high-precision data
4. **Cascade Pruning** - combining token and head pruning in a multi-stage pipeline

These concepts are implemented in both the software layer (for practical LLM inference) and the hardware accelerator (for maximum efficiency). For implementation details of the software system, see [Software Guide](#3). For hardware architecture details, see [Hardware Architecture](#4).

**Sources**: [README.md:10-22]()

---

## SpAtten's Four Optimization Strategies

SpAtten exploits multiple dimensions of sparsity in the attention mechanism to reduce both computation and memory access:

```mermaid
graph TB
    subgraph "Attention Mechanism"
        Q["Query (Q)<br/>shape: [seq_len, d]"]
        K["Key (K)<br/>shape: [seq_len, d]"]
        V["Value (V)<br/>shape: [seq_len, d]"]
    end
    
    subgraph "SpAtten Optimizations"
        TokenPrune["KV Token Pruning<br/>Prune unimportant tokens<br/>reduce seq_len"]
        HeadPrune["Head Pruning<br/>Remove redundant heads<br/>reduce num_heads"]
        ProgQuant["Progressive Quantization<br/>MSB-first computation<br/>reduce bitwidth"]
        Cascade["Cascade Pruning<br/>Combined token + head<br/>multi-stage pipeline"]
    end
    
    subgraph "Benefits"
        CompReduce["Computation Reduction<br/>Fewer Q*K and Prob*V ops"]
        MemReduce["Memory Reduction<br/>Less DRAM traffic"]
        LatReduce["Latency Reduction<br/>Faster inference"]
    end
    
    K --> TokenPrune
    V --> TokenPrune
    Q --> HeadPrune
    K --> HeadPrune
    V --> HeadPrune
    
    K --> ProgQuant
    V --> ProgQuant
    
    TokenPrune --> Cascade
    HeadPrune --> Cascade
    ProgQuant --> Cascade
    
    Cascade --> CompReduce
    Cascade --> MemReduce
    Cascade --> LatReduce
```

**Diagram 1: SpAtten Optimization Strategy Overview**

**Sources**: [README.md:11-21]()

---

## KV Token Pruning

### Concept

KV token pruning exploits the redundancy in natural language by identifying and removing tokens that contribute minimally to the final attention output. This is fundamentally different from weight pruning—there are no trainable weights in attention, so tokens are pruned dynamically based on their importance scores computed during inference.

The key insight is that in long sequences, many tokens (especially in the middle) have low attention scores and can be safely discarded without significantly affecting output quality.

### Token Importance Scoring

Token importance is determined by attention scores from previous layers. Each token's importance is the sum of attention probabilities it receives across all attention heads:

```
importance(token_i) = Σ(softmax(Q*K^T)[j, i]) for all query positions j
```

### Software Implementation

In the software implementation, token pruning follows a three-part strategy:

| Component | Description | Parameter |
|-----------|-------------|-----------|
| **Start Tokens** | Always keep the first N tokens (prompt context) | `start_size` |
| **Important Tokens** | Keep top-K tokens by attention score | `important_size` |
| **Recent Tokens** | Keep the last M tokens (recent context) | `recent_size` |

```mermaid
graph LR
    subgraph "Token Pruning Strategy"
        AllTokens["All KV Cache Tokens<br/>seq_len tokens"]
        
        Start["Start Tokens<br/>[0:start_size]<br/>Always kept"]
        Middle["Middle Tokens<br/>[start_size:-recent_size]<br/>Candidates for pruning"]
        Recent["Recent Tokens<br/>[-recent_size:]<br/>Always kept"]
        
        Score["Compute Importance<br/>collect_attention_scores()"]
        TopK["Select Top-K<br/>argsort importance"]
        
        Final["Pruned KV Cache<br/>start + important + recent"]
    end
    
    AllTokens --> Start
    AllTokens --> Middle
    AllTokens --> Recent
    
    Middle --> Score
    Score --> TopK
    
    Start --> Final
    TopK --> Final
    Recent --> Final
```

**Diagram 2: Software Token Pruning Strategy**

The implementation in `run_spatten_llama.py` collects attention scores after each token generation:

- `collect_attention_scores()` aggregates attention weights from all `LlamaAttention` modules [run_spatten_llama.py:49-63]()
- `prune_kv_cache()` selects tokens to keep based on the three-part strategy [run_spatten_llama.py:65-85]()
- Pruning occurs only after the first token to preserve the full prompt context [run_spatten_llama.py:81]()

**Sources**: [README.md:11](), [run_spatten_llama.py:49-85]()

### Hardware Implementation

The hardware accelerator implements token pruning using a specialized `TopK` engine that ranks tokens by attention scores in real-time:

```mermaid
graph TB
    subgraph "Hardware Token Pruning Pipeline"
        Scores["Attention Scores<br/>from DotProduct+Softmax"]
        
        subgraph "TopK Engine"
            QuickSelect["QuickSelect<br/>Find k-th largest<br/>O(n) average"]
            Threshold["Threshold Value<br/>scores >= k-th"]
            Selector["Token Selector<br/>emit indices > threshold"]
            PrefixSum["PrefixSum<br/>compute output positions"]
        end
        
        Indices["Selected Token Indices<br/>to MatrixFetcher"]
        Metadata["Token Count<br/>actual_nnz"]
    end
    
    Scores --> QuickSelect
    QuickSelect --> Threshold
    Threshold --> Selector
    Selector --> PrefixSum
    
    PrefixSum --> Indices
    PrefixSum --> Metadata
```

**Diagram 3: Hardware TopK Engine for Token Selection**

Key hardware components:

- **QuickSelect**: Implements parallel k-th element selection [spatten_hardware/hardware/src/main/scala/spatten/utils/QuickSelect.scala]()
- **TopK**: Orchestrates selection and generates output indices [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:77-179]()
- **ZeroEliminator**: Compacts sparse indices for efficient processing [spatten_hardware/hardware/src/main/scala/spatten/utils/ZeroEliminator.scala]()

The `TopK` engine operates in multiple stages:
1. **Partition**: QuickSelect partitions scores around the k-th element
2. **Filter**: Select all scores >= threshold
3. **Prefix Sum**: Compute output positions for compaction
4. **Emit**: Output selected token indices to fetch value matrix

**Sources**: [README.md:98](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:77-179]()

---

## Head Pruning

### Concept

Head pruning removes entire attention heads that contribute little to the final output. Modern LLMs use multi-head attention with 32-64 heads, but often only a subset are active for a given query.

Unlike token pruning which operates on the sequence dimension, head pruning operates on the head dimension:

```
Standard: [batch, num_heads, seq_len, head_dim]
Pruned:   [batch, kept_heads, seq_len, head_dim]  where kept_heads < num_heads
```

### Head Importance Scoring

Head importance is determined by the maximum attention score within each head:

```
importance(head_h) = max(softmax(Q*K^T)[h, :, :])
```

Heads with consistently low maximum scores across the sequence can be pruned.

### Implementation

Head pruning uses the same `TopK` engine as token pruning but operates on a different dimension:

```mermaid
graph TB
    subgraph "Head Pruning Flow"
        QK["Q*K Computation<br/>all heads"]
        HeadScores["Per-Head Max Scores<br/>shape: [num_heads]"]
        TopKHeads["TopK Engine<br/>select important heads"]
        HeadMask["Head Selection Mask<br/>boolean [num_heads]"]
        
        FetchV["MatrixFetcher<br/>fetch only selected heads"]
        ProbV["Prob*V Computation<br/>only kept heads"]
    end
    
    QK --> HeadScores
    HeadScores --> TopKHeads
    TopKHeads --> HeadMask
    HeadMask --> FetchV
    FetchV --> ProbV
```

**Diagram 4: Head Pruning Data Flow**

The hardware implementation reuses the `TopK` module for both token and head pruning by configuring it with different input dimensions. The controller determines which pruning mode to use based on the pipeline stage:

- Token pruning: operates on `[seq_len]` dimension after softmax [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:300-350]()
- Head pruning: operates on `[num_heads]` dimension to select active heads

**Sources**: [README.md:11](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:1-179]()

---

## Progressive Quantization

### Concept

Progressive quantization trades additional computation for reduced memory bandwidth by fetching data in multiple passes with increasing precision:

1. **Pass 1 (MSB-only)**: Fetch and compute using only most significant bits (e.g., 4-bit)
2. **Confidence Check**: Evaluate whether results are reliable
3. **Pass 2 (Full precision)**: If confidence is low, fetch LSBs and recompute with full precision (e.g., 8-bit)

This exploits the observation that many attention computations have clear winners even with low precision, avoiding the need to fetch full precision for all data.

### Confidence Metric

The `RequantDecision` module evaluates confidence using the ratio between the maximum score and second-maximum score:

```
confidence = score_max / score_2nd_max

if confidence > threshold:
    # High confidence, accept MSB-only result
    proceed to next stage
else:
    # Low confidence, fetch LSBs and recompute
    fetch LSBs and repeat Q*K computation
```

```mermaid
graph TB
    subgraph "Progressive Quantization Pipeline"
        FetchMSB["MatrixFetcher<br/>fetch_bitwidth=4<br/>MSB only"]
        QK_MSB["DotProduct<br/>Q*K with 4-bit"]
        Softmax_MSB["Softmax<br/>generate scores"]
        
        ConfCheck["RequantDecision<br/>check score_max/score_2nd"]
        
        Decision{"Confidence<br/>High?"}
        
        FetchLSB["MatrixFetcher<br/>fetch_bitwidth=4<br/>LSB only"]
        QK_Full["DotProduct<br/>Q*K with 8-bit<br/>MSB+LSB"]
        Softmax_Full["Softmax<br/>recompute scores"]
        
        Continue["Proceed to TopK<br/>and Value fetch"]
    end
    
    FetchMSB --> QK_MSB
    QK_MSB --> Softmax_MSB
    Softmax_MSB --> ConfCheck
    ConfCheck --> Decision
    
    Decision -->|"Yes"| Continue
    Decision -->|"No"| FetchLSB
    
    FetchLSB --> QK_Full
    QK_Full --> Softmax_Full
    Softmax_Full --> Continue
```

**Diagram 5: Progressive Quantization Control Flow**

### Hardware Implementation

The hardware implements progressive quantization through a feedback loop in the main controller:

**Key Components**:

| Component | Role | Location |
|-----------|------|----------|
| `RequantDecision` | Confidence evaluation | [spatten_hardware/hardware/src/main/scala/spatten/RequantDecision.scala]() |
| `MatrixFetcher.Config.fetchBitWidth` | Controls bits per fetch | [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:20-30]() |
| `SpAttenController` feedback | Routes recompute requests | [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:200-250]() |

The progressive quantization flow:
1. Initial fetch uses `fetchBitWidth = inputBitWidth / 2` (MSB half)
2. `RequantDecision` module evaluates confidence after softmax
3. If `needRequant` signal asserts, controller refetches with LSBs
4. `DotProduct` recomputes with full precision (MSB ++ LSB)

**Sources**: [README.md:21](), [spatten_hardware/hardware/src/main/scala/spatten/RequantDecision.scala](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:200-250]()

---

## Cascade Pruning

### Concept

Cascade pruning combines token pruning and head pruning in a multi-stage pipeline, where each stage progressively refines which data to fetch and compute:

```
Stage 1: Compute Q*K for all tokens/heads with MSB-only
         ↓
Stage 2: Progressive quantization decision (fetch LSBs if needed)
         ↓
Stage 3: Token pruning (TopK on sequence dimension)
         ↓
Stage 4: Head pruning (TopK on head dimension)
         ↓
Stage 5: Fetch and compute Prob*V for only selected tokens and heads
```

The cascade structure avoids wasteful computation and memory access by making increasingly refined decisions about what data is important.

### Cascade Pipeline Architecture

```mermaid
graph TB
    subgraph "Cascade Pruning Pipeline"
        Input["Query + Key Matrix<br/>all tokens, all heads"]
        
        Stage1["Stage 1: Q*K Computation<br/>DotProduct<br/>MSB-only, all tokens"]
        
        Stage2["Stage 2: Progressive Quant<br/>RequantDecision<br/>fetch LSBs if needed"]
        
        Stage3["Stage 3: Token Selection<br/>TopK Engine<br/>keep top-k tokens"]
        
        Stage4["Stage 4: Head Selection<br/>TopK Engine<br/>keep top-m heads"]
        
        Stage5["Stage 5: Value Fetch<br/>MatrixFetcher<br/>only selected indices"]
        
        Stage6["Stage 6: Prob*V<br/>MultiplyValue<br/>sparse computation"]
        
        Output["Attention Output<br/>reduced memory + compute"]
    end
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6
    Stage6 --> Output
    
    Stage2 -.refetch.-> Stage1
```

**Diagram 6: Cascade Pruning Pipeline Stages**

### Hardware Implementation Details

The `SpAttenController` orchestrates the cascade pipeline by managing state transitions between stages:

**Pipeline Stages in Code**:

```
// Pseudo-code representation of controller states
enum State {
  IDLE,
  FETCH_KEY,           // Stage 1: Fetch key matrix
  COMPUTE_QK,          // Stage 1: Q*K dot product
  REQUANT_CHECK,       // Stage 2: Confidence evaluation
  TOKEN_SELECTION,     // Stage 3: TopK for tokens
  HEAD_SELECTION,      // Stage 4: TopK for heads (if enabled)
  FETCH_VALUE,         // Stage 5: Fetch value matrix (sparse)
  COMPUTE_PROBV,       // Stage 6: Prob*V computation
  EMIT_RESULT
}
```

The controller maintains several queues to pipeline multiple requests:
- `keyBufferAllocQueue`: Manages key buffer allocation
- `valueBufferAllocQueue`: Manages value buffer allocation
- `topKQueue`: Holds requests waiting for token/head selection
- `valueMatrixFetchQueue`: Queues value fetches for selected indices

Each queue enables concurrent processing of different stages for different requests, maximizing hardware utilization.

**Sources**: [README.md:21](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:75-538]()

---

## Algorithmic vs. Hardware Implementations

The following table summarizes how each concept is implemented across the software and hardware layers:

| Concept | Software Implementation | Hardware Implementation |
|---------|------------------------|------------------------|
| **KV Token Pruning** | `collect_attention_scores()` + `prune_kv_cache()` with start/important/recent strategy | `TopK` engine with `QuickSelect` for real-time ranking |
| **Head Pruning** | Not implemented in current software | `TopK` engine operating on head dimension |
| **Progressive Quantization** | Not applicable (uses full FP precision) | `RequantDecision` + `MatrixFetcher` with bitwidth control |
| **Cascade Pruning** | Sequential pruning after each token | Multi-stage pipeline in `SpAttenController` |

**Key Differences**:

1. **Granularity**: Software prunes at token boundaries between LLM layers; hardware prunes within a single attention operation
2. **Precision**: Software uses floating-point; hardware uses quantized integer arithmetic
3. **Timing**: Software pruning is inter-token; hardware pruning is intra-token with pipelined stages
4. **Scope**: Software focuses on KV cache management; hardware optimizes DRAM bandwidth and computation

Despite these differences, both implementations embody the same core algorithmic principles: exploiting sparsity in tokens, heads, and precision to reduce resource consumption.

**Sources**: [run_spatten_llama.py:49-85](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:75-538]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page provides an overview of how to set up and run SpAtten for the first time. SpAtten offers two main usage paths: (1) **software-based LLM inference** using the `spatten_llm` Python package for running optimized Llama models, and (2) **hardware simulation** for cycle-accurate performance evaluation of the SpAtten accelerator. 

For detailed installation steps, see [Software Installation](#2.1). For running the Llama chatbot, see [Running SpAtten Llama Chatbot](#2.2). For hardware simulation environment setup, see [Hardware Simulation Setup](#2.3).

## Setup Overview

SpAtten provides two independent usage modes, each with different prerequisites and setup procedures:

```mermaid
graph TB
    START["SpAtten Repository"]
    
    subgraph SOFTWARE["Software Path: LLM Inference"]
        SW_PREREQ["Prerequisites:<br/>- Python 3.8<br/>- CUDA-capable GPU<br/>- conda/pip"]
        SW_SETUP["Setup:<br/>1. Create conda environment<br/>2. Install PyTorch & transformers<br/>3. Install spatten_llm package"]
        SW_RUN["Run:<br/>run_spatten_llama.py"]
        SW_OUT["Output:<br/>Interactive Llama chatbot<br/>with KV cache pruning"]
    end
    
    subgraph HARDWARE["Hardware Path: RTL Simulation"]
        HW_PREREQ["Prerequisites:<br/>- Verilator v4.218<br/>- SBT (Scala)<br/>- GCC/G++ >= 12, CMake"]
        HW_SETUP["Setup:<br/>1. Build Ramulator2<br/>2. Build DPI interface<br/>3. Prepare workload CSV"]
        HW_RUN["Run:<br/>run_spatten_hardware.py"]
        HW_OUT["Output:<br/>Performance metrics<br/>in summary.txt"]
    end
    
    START --> SOFTWARE
    START --> HARDWARE
    
    SW_PREREQ --> SW_SETUP
    SW_SETUP --> SW_RUN
    SW_RUN --> SW_OUT
    
    HW_PREREQ --> HW_SETUP
    HW_SETUP --> HW_RUN
    HW_RUN --> HW_OUT
```

**Sources:** [README.md:39-88]()

## Prerequisites Comparison

The following table summarizes the prerequisites for each usage path:

| Component | Software Path | Hardware Path |
|-----------|--------------|---------------|
| **Python** | 3.8 | 3.x (for orchestration) |
| **CUDA/GPU** | Required for inference | Not required |
| **Verilator** | Not required | v4.218 (specific version) |
| **Scala/SBT** | Not required | Required for Scala compilation |
| **C/C++ Compiler** | Not required | gcc/g++ >= 12 |
| **CMake** | Not required | Required for Ramulator2 |
| **PyTorch** | Required (latest) | Not required |
| **Transformers** | 4.33.0 | Not required |
| **Disk Space** | ~5 GB (model weights) | ~10 GB (build artifacts) |

**Sources:** [README.md:41-67]()

## Software Setup Flow

The software path enables running the SpAtten-optimized Llama inference with dynamic KV cache pruning:

```mermaid
graph TB
    START_SW["Start Software Setup"]
    
    CONDA_CREATE["conda create -yn spatten python=3.8<br/>(Create isolated environment)"]
    CONDA_ACTIVATE["conda activate spatten<br/>(Activate environment)"]
    
    INSTALL_TORCH["pip install torch torchvision torchaudio<br/>(Install PyTorch framework)"]
    INSTALL_DEPS["pip install transformers==4.33.0<br/>accelerate datasets evaluate<br/>wandb scikit-learn scipy sentencepiece<br/>(Install ML dependencies)"]
    
    INSTALL_SPATTEN["python setup.py develop<br/>(Install spatten_llm package)"]
    
    VERIFY_SW["Verify: import spatten_llm"]
    
    READY_RUN["Ready to run:<br/>run_spatten_llama.py"]
    
    START_SW --> CONDA_CREATE
    CONDA_CREATE --> CONDA_ACTIVATE
    CONDA_ACTIVATE --> INSTALL_TORCH
    INSTALL_TORCH --> INSTALL_DEPS
    INSTALL_DEPS --> INSTALL_SPATTEN
    INSTALL_SPATTEN --> VERIFY_SW
    VERIFY_SW --> READY_RUN
```

### Software Setup Commands

```bash
# Step 1: Create and activate conda environment
conda create -yn spatten python=3.8
conda activate spatten

# Step 2: Install PyTorch and dependencies
pip install torch torchvision torchaudio
pip install transformers==4.33.0 accelerate datasets evaluate wandb scikit-learn scipy sentencepiece

# Step 3: Install spatten_llm package in development mode
python setup.py develop

# Step 4: Verify installation
python -c "import spatten_llm; print('SpAtten software installation successful')"
```

**Sources:** [README.md:41-49](), [setup.py:1-6]()

## Hardware Setup Flow

The hardware path enables cycle-accurate RTL simulation of the SpAtten accelerator:

```mermaid
graph TB
    START_HW["Start Hardware Setup"]
    
    CHECK_VERILATOR["Check Verilator v4.218<br/>(Required for RTL simulation)"]
    CHECK_SBT["Check SBT installed<br/>(Required for Scala build)"]
    CHECK_COMPILER["Check gcc/g++ >= 12<br/>and cmake<br/>(Required for C/C++ builds)"]
    
    BUILD_RAMULATOR["cd spatten_hardware/hardware/<br/>third_party/ramulator2<br/>mkdir build && cd build<br/>cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo<br/>make<br/>(Build Ramulator2 memory simulator)"]
    
    BUILD_DPI["cd hardware/dpi<br/>make<br/>(Build DPI-C bridge library)"]
    
    PREPARE_WORKLOAD["Prepare workload CSV<br/>(Example: hardware/workloads/<br/>summary-gpt2-small-wikitext2-per8.csv)"]
    
    VERIFY_HW["Verify: Check for<br/>libramulator.so and<br/>libDRAMSimDPI.so"]
    
    READY_SIM["Ready to run:<br/>run_spatten_hardware.py"]
    
    START_HW --> CHECK_VERILATOR
    START_HW --> CHECK_SBT
    START_HW --> CHECK_COMPILER
    
    CHECK_VERILATOR --> BUILD_RAMULATOR
    CHECK_SBT --> BUILD_RAMULATOR
    CHECK_COMPILER --> BUILD_RAMULATOR
    
    BUILD_RAMULATOR --> BUILD_DPI
    BUILD_DPI --> PREPARE_WORKLOAD
    PREPARE_WORKLOAD --> VERIFY_HW
    VERIFY_HW --> READY_SIM
```

### Hardware Setup Commands

```bash
# Step 1: Verify prerequisites
verilator --version  # Should show v4.218
sbt --version        # Should show SBT 1.x
gcc --version        # Should be >= 12
cmake --version      # Should be >= 3.x

# Step 2: Build Ramulator2 memory simulator
cd spatten_hardware/hardware/third_party/ramulator2
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make
cd ../../../..

# Step 3: Build DPI-C interface library
cd hardware/dpi
make
cd ../..

# Step 4: Verify build artifacts
ls spatten_hardware/hardware/third_party/ramulator2/build/libramulator.so
ls spatten_hardware/hardware/dpi/libDRAMSimDPI.so

# Step 5: Run simulation with example workload
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

**Sources:** [README.md:61-88]()

## File System Layout

After successful setup, your repository should contain the following key files and directories:

```mermaid
graph TD
    ROOT["Repository Root"]
    
    ROOT --> SW_FILES["Software Files"]
    ROOT --> HW_FILES["Hardware Files"]
    ROOT --> CONFIG["Configuration Files"]
    
    SW_FILES --> SETUP["setup.py<br/>(Package definition)"]
    SW_FILES --> RUN_LLAMA["run_spatten_llama.py<br/>(Llama inference entry point)"]
    SW_FILES --> SPATTEN_LLM["spatten_llm/<br/>(Python package source)"]
    
    HW_FILES --> RUN_HW["run_spatten_hardware.py<br/>(Simulation orchestrator)"]
    HW_FILES --> HW_DIR["spatten_hardware/hardware/"]
    
    HW_DIR --> SCALA_SRC["src/main/scala/spatten/<br/>(SpinalHDL source)"]
    HW_DIR --> TEST_SCALA["src/test/scala/<br/>(TestSpAtten.scala)"]
    HW_DIR --> DPI_DIR["dpi/<br/>(DPI-C bridge, Makefile)"]
    HW_DIR --> RAMULATOR["third_party/ramulator2/<br/>(Memory simulator)"]
    HW_DIR --> WORKLOADS["workloads/<br/>(CSV workload files)"]
    
    CONFIG --> BUILD_SBT["spatten_hardware/hardware/<br/>build.sbt"]
    CONFIG --> RAM_CONFIG["spatten_hardware/hardware/<br/>ramulator_config.yaml"]
```

**Sources:** [README.md:58-100](), [setup.py:1-6]()

## Quick Start Commands Summary

### Software Quick Start

```bash
# Run SpAtten Llama chatbot (requires GPU)
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py --enable_spatten
```

This command launches an interactive Llama chatbot with SpAtten optimizations enabled. The `--enable_spatten` flag activates KV cache token pruning during inference.

**Sources:** [README.md:52-55]()

### Hardware Quick Start

```bash
# Run hardware simulation with example workload
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv

# Check results
cat spatten.workdir/summary.txt
```

This command compiles the SpAtten RTL design, generates Verilog, runs Verilator simulation with Ramulator2 memory model, and produces performance metrics.

**Sources:** [README.md:85-89]()

## Verification Steps

After setup, verify your installation with the following checks:

### Software Verification

| Check | Command | Expected Output |
|-------|---------|-----------------|
| Python environment | `conda info --envs \| grep spatten` | Shows active spatten environment |
| spatten_llm package | `python -c "import spatten_llm"` | No errors |
| Transformers version | `python -c "import transformers; print(transformers.__version__)"` | `4.33.0` |
| CUDA availability | `python -c "import torch; print(torch.cuda.is_available())"` | `True` (if GPU present) |

### Hardware Verification

| Check | Command | Expected Output |
|-------|---------|-----------------|
| Verilator version | `verilator --version` | `Verilator 4.218` |
| SBT installed | `sbt sbtVersion` | Shows version info |
| Ramulator2 library | `ls spatten_hardware/hardware/third_party/ramulator2/build/libramulator.so` | File exists |
| DPI library | `ls spatten_hardware/hardware/dpi/libDRAMSimDPI.so` | File exists |
| Workload files | `ls hardware/workloads/*.csv` | Shows CSV files |

**Sources:** [README.md:41-88]()

## Understanding the Outputs

### Software Output
When running `run_spatten_llama.py`, you will see:
- Model loading progress (downloading weights if first run)
- Interactive prompt for entering questions
- Generated responses with SpAtten optimizations applied
- Performance metrics (tokens/second, memory usage)

### Hardware Output
When running `run_spatten_hardware.py`, the simulation creates a working directory `spatten.workdir/` containing:

| File | Description |
|------|-------------|
| `summary.txt` | Overall performance metrics (cycles, latency, throughput) |
| `sram-stats.txt` | Buffer access statistics and utilization |
| `spatten.fst` | Waveform file (if enabled, for debugging) |

**Sources:** [README.md:52-89]()

## Troubleshooting Common Issues

### Software Issues

**Issue:** `ImportError: No module named spatten_llm`
- **Solution:** Run `python setup.py develop` from repository root

**Issue:** CUDA out of memory
- **Solution:** Reduce batch size or use smaller model variant

**Issue:** Transformers version mismatch
- **Solution:** `pip install transformers==4.33.0 --force-reinstall`

### Hardware Issues

**Issue:** Verilator assertion failures on startup
- **Solution:** Ensure you're using exactly v4.218, not a newer version (see [README.md:64]())

**Issue:** `libramulator.so: cannot open shared object file`
- **Solution:** Rebuild Ramulator2 from scratch, check cmake output for errors

**Issue:** SBT compilation fails
- **Solution:** Check Java version (needs Java 8 or 11), verify network connectivity for dependency downloads

**Sources:** [README.md:61-88]()

## Next Steps

After completing the setup, proceed to:

- **[Software Installation](#2.1)** - Detailed installation instructions and dependency explanations
- **[Running SpAtten Llama Chatbot](#2.2)** - In-depth tutorial on using the software inference
- **[Hardware Simulation Setup](#2.3)** - Comprehensive guide to hardware simulation environment

For understanding the system architecture before running simulations, see:
- **[Overview](#1)** - High-level system architecture and key concepts
- **[Software Guide](#3)** - Learn about KV cache optimization and token pruning strategies
- **[Hardware Architecture](#4)** - Understand the accelerator pipeline and components
- **[Simulation and Testing](#5)** - Advanced simulation configuration and workload generation

**Sources:** [README.md:1-135]()

---

# Page: Software Installation

# Software Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides step-by-step instructions for installing the SpAtten-LLM software package, which enables efficient inference for Llama models using sparse attention with token pruning and head pruning. The installation process sets up the Python environment, required dependencies, and the `spatten_llm` package for use with Hugging Face Transformers.

For instructions on running the installed software, see [Running SpAtten Llama Chatbot](#2.2). For hardware simulation setup, see [Hardware Simulation Setup](#2.3).

## Installation Overview

The SpAtten software installation creates a standalone Python environment with the `spatten_llm` package and its dependencies. The installation process uses conda for environment management and pip for package installation.

**Installation Flow Diagram**

```mermaid
graph TD
    Start["Start Installation"]
    CondaCreate["conda create -yn spatten python=3.8"]
    CondaActivate["conda activate spatten"]
    TorchInstall["pip install torch torchvision torchaudio"]
    DepsInstall["pip install transformers==4.33.0<br/>accelerate datasets evaluate<br/>wandb scikit-learn scipy sentencepiece"]
    SetupPy["python setup.py develop"]
    Verify["Verify: import spatten_llm"]
    End["Installation Complete"]
    
    Start --> CondaCreate
    CondaCreate --> CondaActivate
    CondaActivate --> TorchInstall
    TorchInstall --> DepsInstall
    DepsInstall --> SetupPy
    SetupPy --> Verify
    Verify --> End
```

**Sources:** [README.md:39-49]()

## Prerequisites

Before beginning installation, ensure the following tools are available on your system:

| Tool | Purpose | Version Requirement |
|------|---------|---------------------|
| `conda` | Python environment management | Any recent version (Miniconda or Anaconda) |
| `pip` | Python package installer | Included with conda Python |
| CUDA Toolkit | GPU acceleration (optional) | Compatible with PyTorch |

## Step-by-Step Installation

### Step 1: Create Conda Environment

Create a new conda environment named `spatten` with Python 3.8:

```bash
conda create -yn spatten python=3.8
```

The `-y` flag automatically confirms the installation, and `-n` specifies the environment name.

**Sources:** [README.md:42]()

### Step 2: Activate Environment

Activate the newly created environment:

```bash
conda activate spatten
```

All subsequent installations will occur within this isolated environment.

**Sources:** [README.md:43]()

### Step 3: Install PyTorch

Install PyTorch and related vision/audio packages:

```bash
pip install torch torchvision torchaudio
```

This installs the latest stable PyTorch version. The command automatically selects CPU or CUDA-enabled versions based on system configuration. For specific CUDA versions, consult the [PyTorch installation guide](https://pytorch.org/get-started/locally/).

**Sources:** [README.md:45]()

### Step 4: Install Core Dependencies

Install the required dependencies for SpAtten-LLM and model execution:

```bash
pip install transformers==4.33.0 accelerate datasets evaluate wandb scikit-learn scipy sentencepiece
```

**Dependency Table**

| Package | Version | Purpose |
|---------|---------|---------|
| `transformers` | 4.33.0 | Hugging Face model interface and Llama implementation |
| `accelerate` | Latest | Distributed training and mixed precision support |
| `datasets` | Latest | Dataset loading and preprocessing |
| `evaluate` | Latest | Model evaluation metrics |
| `wandb` | Latest | Experiment tracking and logging |
| `scikit-learn` | Latest | Machine learning utilities |
| `scipy` | Latest | Scientific computing functions |
| `sentencepiece` | Latest | Tokenization for Llama models |

**Note:** The `transformers` version is pinned to 4.33.0 for compatibility with the SpAtten-LLM implementation.

**Sources:** [README.md:46]()

### Step 5: Install SpAtten-LLM Package

Install the `spatten_llm` package in development mode:

```bash
python setup.py develop
```

This command installs the package in editable mode, allowing modifications to the source code to take effect immediately without reinstallation.

**Sources:** [README.md:48]()

## Package Structure

The `setup.py` file defines the `spatten_llm` package structure using setuptools:

**Package Configuration Diagram**

```mermaid
graph TD
    SetupPy["setup.py"]
    SetuptoolsSetup["setuptools.setup()"]
    FindPackages["find_packages()"]
    SpAttenLLM["spatten_llm package<br/>version 0.0.1"]
    
    SetupPy --> SetuptoolsSetup
    SetuptoolsSetup --> FindPackages
    FindPackages --> SpAttenLLM
    
    SpAttenLLM --> SubPackages["Auto-discovered<br/>sub-packages"]
```

The `find_packages()` function automatically discovers all Python packages in the directory tree, eliminating the need for manual package enumeration.

**Sources:** [setup.py:1-6]()

**Package Installation Parameters**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | `"spatten_llm"` | Package identifier for import statements |
| `version` | `"0.0.1"` | Initial release version |
| `packages` | `find_packages()` | Auto-discovered package list |

## Post-Installation Verification

After installation completes, verify the setup by importing the package:

```bash
python -c "import spatten_llm; print('Installation successful')"
```

If the import succeeds without errors, the installation is complete and the package is ready for use.

## Installation Context within SpAtten System

**Software Package Context Diagram**

```mermaid
graph TB
    subgraph "Python Environment: spatten"
        PyTorch["torch<br/>torchvision<br/>torchaudio"]
        Transformers["transformers==4.33.0"]
        SpAttenPkg["spatten_llm<br/>(from setup.py)"]
        SupportLibs["accelerate<br/>datasets<br/>evaluate<br/>wandb<br/>scikit-learn<br/>scipy<br/>sentencepiece"]
    end
    
    subgraph "Source Code"
        SetupPy["setup.py"]
        SourceTree["spatten_llm/<br/>source tree"]
    end
    
    subgraph "User Applications"
        RunSpAttenLlama["run_spatten_llama.py"]
        CustomCode["Custom inference<br/>scripts"]
    end
    
    SetupPy --> SpAttenPkg
    SourceTree --> SpAttenPkg
    
    SpAttenPkg --> RunSpAttenLlama
    SpAttenPkg --> CustomCode
    
    PyTorch --> SpAttenPkg
    Transformers --> SpAttenPkg
    SupportLibs --> SpAttenPkg
```

The `spatten_llm` package integrates with Hugging Face's `transformers` library to provide sparse attention optimizations. Applications like `run_spatten_llama.py` import and use the package to enable SpAtten features in Llama models.

**Sources:** [README.md:39-56](), [setup.py:1-6]()

## Installation Directory Structure

After installation, the package structure follows this layout:

```
spatten/  (conda environment root)
├── lib/
│   └── python3.8/
│       └── site-packages/
│           ├── spatten_llm/  (installed package)
│           ├── transformers/  (Hugging Face)
│           ├── torch/  (PyTorch)
│           └── ...
└── ...
```

When installed in development mode using `python setup.py develop`, the `spatten_llm` directory contains a symlink to the source tree rather than a copy, enabling immediate code changes during development.

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| `conda: command not found` | Install Miniconda or Anaconda |
| PyTorch CUDA version mismatch | Install PyTorch with specific CUDA version from pytorch.org |
| `transformers` version conflict | Use `pip install --force-reinstall transformers==4.33.0` |
| Import error for `spatten_llm` | Ensure `python setup.py develop` completed successfully |
| CUDA out of memory during inference | Reduce batch size or use CPU-only mode |

## Next Steps

After successful installation:

1. **Run the Llama chatbot:** See [Running SpAtten Llama Chatbot](#2.2) for instructions on using the installed package
2. **Explore the API:** See [API Reference](#3.3) for detailed documentation of `spatten_llm` functions
3. **Understand optimization strategies:** See [Token Pruning Strategy](#3.2) for details on how SpAtten reduces computation

**Sources:** [README.md:39-56]()

---

# Page: Running SpAtten Llama Chatbot

# Running SpAtten Llama Chatbot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/mt_bench.jsonl](data/mt_bench.jsonl)
- [run_spatten_llama.py](run_spatten_llama.py)

</details>



This page provides a practical guide for running the SpAtten-optimized Llama chatbot using the `run_spatten_llama.py` script. The chatbot demonstrates SpAtten's KV cache token pruning capabilities during multi-turn conversational inference. For software installation instructions, see [2.1](#2.1). For algorithmic details on KV cache optimization, see [3.1](#3.1).

## Basic Usage

The chatbot can be launched with a single command after completing the installation steps:

```bash
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py --enable_spatten
```

This command runs the chatbot with SpAtten optimizations enabled using default pruning parameters. The script will automatically download the MT-Bench dataset if not present and begin interactive inference.

**Sources:** [README.md:51-55]()

## Command-Line Arguments

The `run_spatten_llama.py` script accepts several command-line arguments to control model selection and pruning behavior:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name_or_path` | str | `"lmsys/vicuna-13b-v1.3"` | HuggingFace model identifier or local path to the Llama model |
| `--data_root` | str | `"data/"` | Directory containing or where to download the MT-Bench dataset |
| `--enable_spatten` | flag | False | Enable SpAtten KV cache pruning (currently unused in code logic) |
| `--start_size` | int | 0 | Number of initial tokens to always keep in KV cache |
| `--important_size` | int | 150 | Number of high-importance tokens to retain based on attention scores |
| `--recent_size` | int | 150 | Number of most recent tokens to always keep |
| `--pdb` | flag | False | Drop into Python debugger at startup |

**Note:** The conditional at [run_spatten_llama.py:109-117]() shows that SpAtten is always enabled regardless of the `--enable_spatten` flag. This appears to be a development artifact where `if 1:` forces activation.

**Sources:** [run_spatten_llama.py:128-144]()

## Script Architecture

The script consists of three main functional components that work together to enable SpAtten-optimized inference:

```mermaid
graph TB
    subgraph "run_spatten_llama.py Components"
        MAIN["main()<br/>[91-125]"]
        GREEDY["greedy_generate()<br/>[18-57]"]
        SPATTEN_INF["spatten_inference()<br/>[60-88]"]
    end
    
    subgraph "External Dependencies"
        ENABLE["enable_spatten_llm()<br/>spatten_llm module"]
        LOAD["load()<br/>spatten_llm.utils"]
        LLAMA_ATT["LlamaAttention<br/>transformers library"]
        TOKENIZER["Tokenizer"]
        MODEL["Llama Model"]
    end
    
    subgraph "Data Sources"
        MT_BENCH["mt_bench.jsonl<br/>data/"]
        DOWNLOAD["download_url()<br/>FastChat repo"]
    end
    
    MAIN --> LOAD
    LOAD --> MODEL
    LOAD --> TOKENIZER
    
    MAIN --> MT_BENCH
    MT_BENCH -.Not Found.-> DOWNLOAD
    DOWNLOAD --> MT_BENCH
    
    MAIN --> ENABLE
    ENABLE --> SPATTEN_INF
    
    SPATTEN_INF --> GREEDY
    SPATTEN_INF --> LLAMA_ATT
    GREEDY --> MODEL
    GREEDY --> TOKENIZER
    
    style SPATTEN_INF fill:#f9f9f9
    style GREEDY fill:#f9f9f9
    style MAIN fill:#f9f9f9
```

**Component Descriptions:**

- **`main()`**: Entry point that loads the model, downloads MT-Bench data if needed, enables SpAtten, and initiates inference [run_spatten_llama.py:91-125]()
- **`spatten_inference()`**: Multi-turn conversation handler that applies KV cache pruning between prompts [run_spatten_llama.py:60-88]()
- **`greedy_generate()`**: Token-by-token greedy generation with streaming output [run_spatten_llama.py:18-57]()
- **`enable_spatten_llm()`**: Activates SpAtten hooks in the model and returns a KV cache manager object [run_spatten_llama.py:110-115]()

**Sources:** [run_spatten_llama.py:1-145]()

## Inference Flow

The inference process follows a multi-stage pipeline that processes multiple conversation turns while progressively pruning the KV cache:

```mermaid
graph TD
    START["Script Start"] --> LOAD_MODEL["Load Model<br/>load()"]
    LOAD_MODEL --> CHECK_DATA{"MT-Bench<br/>Data Exists?"}
    CHECK_DATA -->|No| DOWNLOAD_DATA["download_url()<br/>FastChat question.jsonl"]
    CHECK_DATA -->|Yes| PARSE_DATA["Parse JSONL<br/>load_jsonl()"]
    DOWNLOAD_DATA --> PARSE_DATA
    
    PARSE_DATA --> ENABLE_SPATTEN["enable_spatten_llm()<br/>Returns kv_cache object"]
    ENABLE_SPATTEN --> SPATTEN_INF["spatten_inference()<br/>Loop over prompts"]
    
    SPATTEN_INF --> FIRST_TURN{"idx == 0<br/>First Turn?"}
    FIRST_TURN -->|Yes| TOKENIZE1["Tokenize Prompt"]
    FIRST_TURN -->|No| COLLECT_SCORES["Collect Attention Scores<br/>from LlamaAttention.attn_scores"]
    
    COLLECT_SCORES --> PRUNE["kv_cache.apply_token_pruning()<br/>Prune based on importance"]
    PRUNE --> PRINT_STATS["Print Pruning Statistics"]
    PRINT_STATS --> TOKENIZE2["Tokenize Prompt"]
    
    TOKENIZE1 --> GREEDY["greedy_generate()"]
    TOKENIZE2 --> GREEDY
    
    GREEDY --> GEN_LOOP["Generation Loop"]
    GEN_LOOP --> FORWARD["model() forward pass"]
    FORWARD --> ARGMAX["argmax() next token"]
    ARGMAX --> DECODE["tokenizer.decode()"]
    DECODE --> PRINT_TOKEN["Print Token<br/>Streaming"]
    PRINT_TOKEN --> CHECK_EOS{"EOS Token?"}
    CHECK_EOS -->|No| GEN_LOOP
    CHECK_EOS -->|Yes| UPDATE_KV["Update past_key_values"]
    
    UPDATE_KV --> MORE_PROMPTS{"More<br/>Prompts?"}
    MORE_PROMPTS -->|Yes| SPATTEN_INF
    MORE_PROMPTS -->|No| END["End"]
    
    style PRUNE fill:#f9f9f9
    style COLLECT_SCORES fill:#f9f9f9
    style GREEDY fill:#f9f9f9
```

**Key Flow Characteristics:**

1. **First Turn Handling:** The first prompt (idx=0) is processed without pruning to establish the initial conversation context [run_spatten_llama.py:71-83]()

2. **Attention Score Collection:** Between turns, attention scores are extracted from all `LlamaAttention` modules via the `attn_scores` attribute [run_spatten_llama.py:74-77]()

3. **Token Pruning:** The `kv_cache.apply_token_pruning()` method removes low-importance tokens based on the configured `start_size`, `important_size`, and `recent_size` parameters [run_spatten_llama.py:79]()

4. **Streaming Generation:** The `greedy_generate()` function implements streaming by decoding and printing partial outputs as tokens are generated [run_spatten_llama.py:38-56]()

5. **KV Cache Accumulation:** The `past_key_values` tensor accumulates across turns, containing the entire conversation history (post-pruning) [run_spatten_llama.py:62, 85-87]()

**Sources:** [run_spatten_llama.py:60-88](), [run_spatten_llama.py:18-57](), [run_spatten_llama.py:91-125]()

## Data Format and Processing

The script uses the MT-Bench dataset, which provides multi-turn conversation prompts for evaluation:

```mermaid
graph LR
    subgraph "MT-Bench Data Pipeline"
        REMOTE["FastChat GitHub<br/>question.jsonl"]
        LOCAL["data/mt_bench.jsonl"]
        PARSED["List of Dicts<br/>[{'question_id', 'category', 'turns'}]"]
        PROMPTS["Flat List of Prompts<br/>['prompt1', 'prompt2', ...]"]
    end
    
    REMOTE -->|download_url| LOCAL
    LOCAL -->|load_jsonl| PARSED
    PARSED -->|Extract 'turns'| PROMPTS
    PROMPTS --> INFERENCE["spatten_inference()"]
    
    style PROMPTS fill:#f9f9f9
```

Each entry in the MT-Bench dataset contains:
- `question_id`: Unique identifier
- `category`: Topic category (e.g., "writing", "reasoning", "coding")
- `turns`: List of 1-2 prompts forming a conversation

The script flattens all turns from all samples into a single prompt list at [run_spatten_llama.py:105-107]().

**Sources:** [run_spatten_llama.py:94-107](), [data/mt_bench.jsonl:1-80]()

## Understanding Output

During execution, the script produces several types of output:

### Prompt Echo
Each prompt is prefixed with `"USER: "` and suffixed with `"\n\nASSISTANT: "` before being printed [run_spatten_llama.py:65-66]():
```
USER: Compose an engaging travel blog post about a recent trip to Hawaii

ASSISTANT: [model response follows]
```

### Streaming Response
Generated tokens are printed incrementally as complete words become available [run_spatten_llama.py:49-52](), providing real-time feedback during generation.

### Pruning Statistics
For all turns except the first, pruning statistics are printed:
```python
N pruned token this round: 42, cumulative: 127
```

This output appears at [run_spatten_llama.py:83]() and shows:
- **this round**: Number of tokens pruned before the current turn
- **cumulative**: Total tokens pruned across all previous turns

These statistics help track the KV cache size reduction achieved by SpAtten throughout the conversation.

**Sources:** [run_spatten_llama.py:65-66](), [run_spatten_llama.py:49-56](), [run_spatten_llama.py:78-83]()

## Integration with SpAtten-LLM Library

The script relies on the `spatten_llm` package for core functionality:

```mermaid
graph TB
    subgraph "run_spatten_llama.py"
        SCRIPT["Main Script"]
    end
    
    subgraph "spatten_llm Package"
        UTILS["spatten_llm.utils"]
        ENABLE["spatten_llm.enable_spatten_llm"]
        
        subgraph "Utils Functions"
            LOAD_FUNC["load()"]
            DOWNLOAD_FUNC["download_url()"]
            LOADJSONL_FUNC["load_jsonl()"]
        end
        
        subgraph "Enable Functions"
            ENABLE_FUNC["enable_spatten_llm()"]
            KVCACHE["KVCache Class"]
        end
    end
    
    subgraph "External Libraries"
        TRANSFORMERS["transformers<br/>LlamaAttention"]
    end
    
    SCRIPT --> LOAD_FUNC
    SCRIPT --> DOWNLOAD_FUNC
    SCRIPT --> LOADJSONL_FUNC
    SCRIPT --> ENABLE_FUNC
    
    ENABLE_FUNC --> KVCACHE
    ENABLE_FUNC --> TRANSFORMERS
    
    style ENABLE_FUNC fill:#f9f9f9
    style KVCACHE fill:#f9f9f9
```

The key integration point is `enable_spatten_llm()` at [run_spatten_llama.py:110-115](), which:
1. Registers hooks in all `LlamaAttention` modules to capture attention scores
2. Returns a `KVCache` management object
3. Configures pruning thresholds based on command-line arguments

For detailed information about the `enable_spatten_llm()` implementation and the KV cache pruning strategy, see [3.1](#3.1) and [3.2](#3.2).

**Sources:** [run_spatten_llama.py:14-15](), [run_spatten_llama.py:110-115]()

## Example Session

A typical session processes MT-Bench prompts sequentially:

| Turn | Action | KV Cache Size | Pruned Tokens |
|------|--------|---------------|---------------|
| 0 | Process first prompt (no pruning) | 245 tokens | 0 |
| 1 | Generate response | 356 tokens | 0 |
| 1 | Prune before next prompt | 300 tokens (kept: start_size + important_size + recent_size) | 56 |
| 2 | Process second prompt | 378 tokens | 56 cumulative |
| 2 | Generate response | 489 tokens | 56 cumulative |
| 2 | Prune before third prompt | 300 tokens | 189 cumulative |

This pattern repeats for all prompts in the dataset, with the cumulative pruning count increasing as more turns are processed.

**Sources:** [run_spatten_llama.py:71-83]()

---

# Page: Hardware Simulation Setup

# Hardware Simulation Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_hardware.py](run_spatten_hardware.py)
- [spatten_hardware/hardware/build.sbt](spatten_hardware/hardware/build.sbt)

</details>



## Purpose and Scope

This document covers the setup of the SpAtten hardware simulation environment, which enables cycle-accurate performance evaluation of the SpAtten accelerator. The simulation environment consists of multiple components working together: Verilator for RTL simulation, Ramulator2 for memory timing modeling, SBT for Scala/SpinalHDL compilation, and a Python orchestrator for managing the workflow.

For information about actually running simulations after setup, see [Running Hardware Simulations](#5.2). For details about the simulation infrastructure architecture, see [Simulation Infrastructure](#5.1).

**Sources:** [README.md:57-89](), [run_spatten_hardware.py:1-62]()

---

## Prerequisites Overview

The SpAtten hardware simulation requires several interdependent components, each serving a specific role in the simulation pipeline:

| Component | Version | Purpose |
|-----------|---------|---------|
| Verilator | v4.218 | Converts RTL (Verilog) to cycle-accurate C++ simulator |
| SBT | 1.8.3+ | Scala Build Tool for compiling SpinalHDL hardware descriptions |
| Java | 8+ | Runtime for executing Scala/SpinalHDL compilation and simulation |
| GCC/G++ | 12+ | Compiles Verilator-generated C++ and Ramulator2 library |
| CMake | 3.10+ | Builds Ramulator2 memory simulator |
| Python | 3.8+ | Orchestrates build process and simulation execution |

**Important Note on Verilator Version:** Verilator v4.218 is required due to a known [issue #4424](https://github.com/verilator/verilator/issues/4424) in later versions that causes random assertion failures during simulation startup.

**Sources:** [README.md:61-66](), [run_spatten_hardware.py:24-28](), [spatten_hardware/hardware/build.sbt:5-6]()

---

## System Architecture

The following diagram shows how the simulation components interact during the build and execution process:

```mermaid
graph TB
    subgraph "Development Environment"
        PYTHON["run_spatten_hardware.py<br/>Python Orchestrator"]
        SBT["SBT Build Tool"]
        CMAKE["CMake"]
    end
    
    subgraph "Source Code"
        SCALA["SpinalHDL Scala Sources<br/>*.scala files"]
        RAMULATOR_SRC["Ramulator2 C++ Sources<br/>third_party/ramulator2"]
        DPI_SRC["DPI Bridge C++ Sources<br/>dpi/DRAMSimDPIDriver.cpp"]
        RAMULATOR_CONFIG["ramulator_config.yaml<br/>HBM2 Configuration"]
    end
    
    subgraph "Build Artifacts"
        JAR["spatten-assembly-1.0.jar<br/>Compiled Scala/SpinalHDL"]
        RAMULATOR_LIB["libramulator.so<br/>Compiled Memory Simulator"]
        DPI_LIB["libDRAMSimDPI.so<br/>Compiled DPI Bridge"]
    end
    
    subgraph "Runtime Environment"
        JAVA["Java VM"]
        VERILATOR["Verilator C++ Model"]
    end
    
    subgraph "Working Directory"
        WORKDIR["spatten.workdir/<br/>Execution Workspace"]
    end
    
    PYTHON -->|"Invokes"| SBT
    PYTHON -->|"Creates/Manages"| WORKDIR
    
    SBT -->|"Compiles"| SCALA
    SCALA -->|"Produces"| JAR
    
    CMAKE -->|"Builds"| RAMULATOR_SRC
    RAMULATOR_SRC -->|"Produces"| RAMULATOR_LIB
    
    CMAKE -->|"Builds"| DPI_SRC
    DPI_SRC -->|"Produces"| DPI_LIB
    
    PYTHON -->|"Copies/Links"| JAR
    PYTHON -->|"Links"| DPI_LIB
    PYTHON -->|"Links"| RAMULATOR_LIB
    PYTHON -->|"Links"| RAMULATOR_CONFIG
    
    JAR --> WORKDIR
    DPI_LIB --> WORKDIR
    RAMULATOR_LIB --> WORKDIR
    RAMULATOR_CONFIG --> WORKDIR
    
    WORKDIR -->|"Executed by"| JAVA
    JAVA -->|"Generates RTL"| VERILATOR
    VERILATOR -->|"Calls via DPI-C"| DPI_LIB
    DPI_LIB -->|"Invokes"| RAMULATOR_LIB
```

**Sources:** [run_spatten_hardware.py:4-46](), [README.md:70-88]()

---

## Detailed Installation Steps

### Step 1: Install Verilator v4.218

Verilator must be built from source to ensure version v4.218 is installed:

```bash
# Clone Verilator repository
git clone https://github.com/verilator/verilator.git
cd verilator
git checkout v4.218

# Install prerequisites (Ubuntu/Debian)
sudo apt-get install git perl python3 make autoconf g++ flex bison ccache
sudo apt-get install libgoogle-perftools-dev numactl perl-doc
sudo apt-get install libfl2 libfl-dev zlibc zlib1g zlib1g-dev

# Build and install
autoconf
./configure
make -j$(nproc)
sudo make install
```

Verify installation:
```bash
verilator --version
# Should output: Verilator 4.218 2022-01-17
```

**Sources:** [README.md:62-64]()

### Step 2: Install SBT (Scala Build Tool)

SBT is required to compile the SpinalHDL hardware descriptions:

```bash
# Ubuntu/Debian
echo "deb https://repo.scala-sbt.org/scalasbt/debian all main" | sudo tee /etc/apt/sources.list.d/sbt.list
echo "deb https://repo.scala-sbt.org/scalasbt/debian /" | sudo tee /etc/apt/sources.list.d/sbt_old.list
curl -sL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x2EE0EA64E40A89B84B2DF73499E82A75642AC823" | sudo apt-key add
sudo apt-get update
sudo apt-get install sbt

# macOS
brew install sbt
```

Verify installation:
```bash
sbt --version
# Should output: sbt version 1.8.3 or higher
```

**Sources:** [README.md:65](), [run_spatten_hardware.py:25]()

### Step 3: Install Java Development Kit

SBT and the simulation harness require Java 8 or later:

```bash
# Ubuntu/Debian
sudo apt-get install openjdk-11-jdk

# macOS
brew install openjdk@11
```

Verify installation:
```bash
java -version
javac -version
```

**Sources:** [run_spatten_hardware.py:25]()

### Step 4: Install C++ Build Tools

GCC/G++ version 12 or later and CMake are required for building Ramulator2:

```bash
# Ubuntu/Debian
sudo apt-get install build-essential cmake
sudo apt-get install gcc-12 g++-12

# macOS
brew install cmake gcc@12
```

Verify installation:
```bash
gcc --version  # Should be 12.0 or higher
cmake --version  # Should be 3.10 or higher
```

**Sources:** [README.md:66]()

### Step 5: Build Ramulator2 Memory Simulator

Ramulator2 provides cycle-accurate DRAM timing simulation:

```bash
cd spatten_hardware/hardware/third_party/ramulator2
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make -j$(nproc)
cd ../../../..
```

This produces `libramulator.so` in the `build` directory. The library simulates HBM2 memory with realistic timing constraints based on the configuration in `ramulator_config.yaml`.

**Sources:** [README.md:70-78]()

### Step 6: Build DPI Interface Bridge

The DPI (Direct Programming Interface) bridge connects Verilator's SystemVerilog simulation to Ramulator2's C++ library:

```bash
cd spatten_hardware/hardware/dpi
make
cd ../../..
```

This compiles `DRAMSimDPIDriver.cpp` and produces `libDRAMSimDPI.so`, which Verilator loads at runtime to handle memory transactions.

**Sources:** [README.md:79-84]()

---

## Build System Details

The following diagram shows the complete build and linking process:

```mermaid
graph LR
    subgraph "Scala Compilation (SBT)"
        SCALA_SRC["Scala Sources<br/>src/main/scala/**/*.scala"]
        BUILD_SBT["build.sbt<br/>Build Configuration"]
        SPINAL_DEPS["SpinalHDL 1.9.3<br/>Dependencies"]
        
        BUILD_SBT -->|"Defines dependencies"| SPINAL_DEPS
        SCALA_SRC -->|"Compiled with"| SPINAL_DEPS
        SCALA_SRC -->|"Produces"| JAR_OUTPUT["spatten-assembly-1.0.jar"]
    end
    
    subgraph "Ramulator2 Build (CMake)"
        RAMULATOR_CMAKE["CMakeLists.txt"]
        RAMULATOR_CPP["Ramulator2 C++ Sources"]
        RAMULATOR_CONFIG_SRC["ramulator_config.yaml"]
        
        RAMULATOR_CMAKE -->|"Configures"| RAMULATOR_CPP
        RAMULATOR_CPP -->|"Produces"| RAMULATOR_SO["libramulator.so"]
        RAMULATOR_CONFIG_SRC -->|"Used at runtime"| RAMULATOR_SO
    end
    
    subgraph "DPI Bridge Build (Make)"
        DPI_MAKEFILE["dpi/Makefile"]
        DPI_CPP["DRAMSimDPIDriver.cpp"]
        DPI_SV["DRAMSimDPIDriver.sv"]
        
        DPI_MAKEFILE -->|"Compiles"| DPI_CPP
        DPI_CPP -->|"Produces"| DPI_SO["libDRAMSimDPI.so"]
        DPI_SV -->|"SystemVerilog interface"| DPI_SO
    end
    
    subgraph "Python Orchestration"
        PY_SCRIPT["run_spatten_hardware.py"]
        WORKDIR_OUT["spatten.workdir/"]
        
        PY_SCRIPT -->|"Invokes sbt assembly"| BUILD_SBT
        PY_SCRIPT -->|"Creates"| WORKDIR_OUT
        PY_SCRIPT -->|"Copies"| JAR_OUTPUT
        PY_SCRIPT -->|"Links"| DPI_SO
        PY_SCRIPT -->|"Links"| RAMULATOR_SO
        PY_SCRIPT -->|"Links"| RAMULATOR_CONFIG_SRC
        
        JAR_OUTPUT --> WORKDIR_OUT
        DPI_SO --> WORKDIR_OUT
        RAMULATOR_SO --> WORKDIR_OUT
        RAMULATOR_CONFIG_SRC --> WORKDIR_OUT
    end
```

**Sources:** [run_spatten_hardware.py:30-46](), [spatten_hardware/hardware/build.sbt:1-21](), [README.md:70-84]()

### Build Configuration Files

The build process relies on several configuration files:

#### build.sbt Configuration

The SBT build file [spatten_hardware/hardware/build.sbt:1-21]() defines:
- **Project name**: `spatten`
- **Scala version**: `2.13.12`
- **SpinalHDL version**: `1.9.3`
- **Dependencies**: SpinalHDL core/lib, scala-csv, scalatest
- **Assembly merge strategy**: Discards META-INF conflicts to create fat JAR

#### Python Orchestrator Logic

The `SpAtten` class in [run_spatten_hardware.py:4-46]() implements:

1. **`__init__`**: Creates working directory and triggers compilation
2. **`__check`**: Verifies `java`, `sbt`, and `verilator` are in PATH
3. **`__compile`**: 
   - Invokes `sbt assembly` to build JAR
   - Copies JAR to working directory
   - Creates symbolic links for `ramulator_config.yaml`, `dpi/`, and `third_party/` directories

4. **`simulate`**: Executes simulation with appropriate environment variables and Java system properties

**Sources:** [run_spatten_hardware.py:4-46](), [spatten_hardware/hardware/build.sbt:1-21]()

---

## Verification

After completing installation, verify the setup by running the provided example workload:

```bash
python3 run_spatten_hardware.py spatten_hardware/hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

This command performs the following operations:

1. Creates `spatten.workdir/` directory
2. Compiles Scala sources to `spatten-assembly-1.0.jar`
3. Links necessary libraries and configuration files
4. Executes the SpAtten simulation with the GPT-2 small workload
5. Generates results in `spatten.workdir/summary.txt`

**Expected output structure:**
```
spatten.workdir/
├── spatten-assembly-1.0.jar
├── ramulator_config.yaml -> ../spatten_hardware/hardware/ramulator_config.yaml
├── dpi -> ../spatten_hardware/hardware/dpi
├── third_party -> ../spatten_hardware/hardware/third_party
├── summary.txt
└── sram-stats.txt
```

If the simulation completes successfully, `summary.txt` will contain performance metrics including total cycles, DRAM bandwidth utilization, and SRAM access statistics.

**Sources:** [README.md:85-89](), [run_spatten_hardware.py:13-22]()

---

## Working Directory Structure

The Python orchestrator creates and manages a working directory that serves as the execution environment for simulations:

```mermaid
graph TB
    subgraph "spatten.workdir/ Structure"
        JAR["spatten-assembly-1.0.jar<br/>(Copied from build output)"]
        CONFIG["ramulator_config.yaml<br/>(Symlink to hardware/)"]
        DPI_DIR["dpi/<br/>(Symlink containing libDRAMSimDPI.so)"]
        THIRD_PARTY["third_party/<br/>(Symlink containing Ramulator2)"]
        
        subgraph "Runtime Generated"
            SUMMARY["summary.txt<br/>(Performance metrics)"]
            SRAM_STATS["sram-stats.txt<br/>(Buffer access statistics)"]
            WAVEFORM["*.fst<br/>(Optional waveform traces)"]
        end
    end
    
    JAR -.->|"Executed by"| JAVA_EXEC["java -cp ... spatten.sim.TestSpAtten"]
    CONFIG -.->|"Read by"| RAMULATOR_RT["Ramulator2 Runtime"]
    DPI_DIR -.->|"Loaded by"| VERILATOR_RT["Verilator Runtime"]
    THIRD_PARTY -.->|"Contains"| RAMULATOR_RT
    
    JAVA_EXEC -->|"Generates"| SUMMARY
    JAVA_EXEC -->|"Generates"| SRAM_STATS
    JAVA_EXEC -->|"Optionally generates"| WAVEFORM
```

The working directory isolates each simulation run and preserves build artifacts. The Python script creates symbolic links rather than copying large directories to save disk space and ensure consistency with source files.

**Sources:** [run_spatten_hardware.py:30-46]()

---

## Command-Line Options

The `run_spatten_hardware.py` script accepts several parameters for configuring the simulation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `taskfile` | str | (required) | Path to workload CSV file defining attention operations |
| `--num_bufline` | int | 2048 | Number of buffer lines for key/value storage |
| `--topk_parallelism` | int | 16 | Parallelism of TopK selection engine |
| `--num_multipliers` | int | 64 | Number of parallel multipliers in BMR units |
| `--bandwidth_downsample` | int | 8 | DRAM bandwidth downsampling factor for sensitivity analysis |
| `--select_iteration` | int | -1 | Run only a specific iteration (-1 for all) |
| `--with_waveform` | flag | false | Enable FST waveform generation for debugging |

These parameters are passed to the Java runtime as system properties (e.g., `-Dspatten.withWaveform=1`) and used during SpinalHDL elaboration and simulation.

**Example with custom parameters:**
```bash
python3 run_spatten_hardware.py \
    hardware/workloads/custom-workload.csv \
    --num_bufline 4096 \
    --topk_parallelism 32 \
    --with_waveform
```

**Sources:** [run_spatten_hardware.py:13-22](), [run_spatten_hardware.py:49-62]()

---

## Troubleshooting Common Issues

### Issue: "Dependency X is not available"

**Cause:** The Python script checks for `java`, `sbt`, and `verilator` in the system PATH.

**Solution:** Ensure all three tools are installed and accessible:
```bash
which java
which sbt
which verilator
```

**Sources:** [run_spatten_hardware.py:24-28]()

### Issue: "Failed to compile SpAtten source code"

**Cause:** SBT compilation failure, often due to missing dependencies or incompatible Scala version.

**Solution:** 
1. Verify SBT version: `sbt --version` (should be 1.8.3+)
2. Check Java version: `java -version` (should be 8+)
3. Manually run compilation to see detailed errors:
   ```bash
   cd spatten_hardware/hardware
   sbt clean compile
   ```

**Sources:** [run_spatten_hardware.py:37-39]()

### Issue: Verilator random assertion failures

**Cause:** Known bug in Verilator versions after v4.218.

**Solution:** Downgrade to Verilator v4.218 as documented in the installation steps.

**Sources:** [README.md:62-64]()

### Issue: "Cannot find libramulator.so" at runtime

**Cause:** Ramulator2 not built or DPI library not built.

**Solution:** Follow Steps 5 and 6 to build both libraries. Verify they exist:
```bash
ls spatten_hardware/hardware/third_party/ramulator2/build/libramulator.so
ls spatten_hardware/hardware/dpi/libDRAMSimDPI.so
```

**Sources:** [run_spatten_hardware.py:19](), [README.md:70-84]()

---

## Next Steps

Once the simulation environment is set up and verified:

1. **Create custom workloads**: See [Workload Generation](#5.3) for details on CSV format
2. **Run simulations**: See [Running Hardware Simulations](#5.2) for usage patterns
3. **Analyze results**: See [Performance Analysis](#5.4) for interpreting output files
4. **Modify hardware**: See [Development Guide](#6) for extending the design

**Sources:** [README.md:57-103]()

---

# Page: Software Guide

# Software Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_llama.py](run_spatten_llama.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the SpAtten software implementation for efficient LLM inference with dynamic token pruning. The software layer implements algorithm-level optimizations that reduce memory footprint and computation during text generation by selectively pruning unimportant tokens from the KV cache.

This guide covers:
- The Python `spatten_llm` package architecture and integration with Hugging Face transformers
- Token pruning mechanisms and strategies
- The inference pipeline and how pruning decisions are made
- API usage and configuration parameters

For hardware accelerator implementation details, see [Hardware Architecture](#4). For initial setup and running the software, see [Getting Started](#2).

**Sources:** [README.md:1-17](), [README.md:37-56]()

---

## Software Architecture Overview

The SpAtten software implementation is built as a Python package that extends Hugging Face's transformers library with KV cache pruning capabilities. The architecture consists of three primary layers:

**Diagram: SpAtten Software Architecture**

```mermaid
graph TB
    subgraph "User Application Layer"
        SCRIPT["run_spatten_llama.py<br/>Main Execution Script"]
        CONFIG["Configuration<br/>start_size, important_size, recent_size"]
    end
    
    subgraph "spatten_llm Package"
        ENABLE["enable_spatten_llm()<br/>Initialization Function"]
        UTILS["utils Module<br/>load(), download_url(), load_jsonl()"]
        KVCACHE["KVCache Class<br/>apply_token_pruning()"]
    end
    
    subgraph "Transformers Integration"
        LLAMAMODEL["LlamaForCausalLM<br/>Hugging Face Model"]
        LLAMAATTN["LlamaAttention<br/>attn_scores Collection"]
        TOKENIZER["LlamaTokenizer<br/>Text Processing"]
    end
    
    subgraph "Inference Pipeline"
        GENERATE["greedy_generate()<br/>Token Generation Loop"]
        INFERENCE["spatten_inference()<br/>Multi-Turn Orchestration"]
        PRUNE["Token Pruning Logic<br/>Score-Based Selection"]
    end
    
    SCRIPT --> CONFIG
    SCRIPT --> UTILS
    SCRIPT --> ENABLE
    SCRIPT --> INFERENCE
    
    ENABLE --> KVCACHE
    ENABLE --> LLAMAMODEL
    
    INFERENCE --> GENERATE
    INFERENCE --> PRUNE
    INFERENCE --> LLAMAATTN
    
    GENERATE --> LLAMAMODEL
    GENERATE --> TOKENIZER
    
    PRUNE --> KVCACHE
    PRUNE --> LLAMAATTN
```

The software implements a hook-based approach where `enable_spatten_llm()` modifies the model to collect attention scores during inference, and `spatten_inference()` applies pruning between generation rounds based on these scores.

**Sources:** [run_spatten_llama.py:1-16](), [run_spatten_llama.py:91-124]()

---

## Core Components

### Main Execution Script

The primary entry point is `run_spatten_llama.py`, which orchestrates model loading, dataset processing, and multi-turn inference with token pruning.

**Diagram: run_spatten_llama.py Execution Flow**

```mermaid
graph LR
    subgraph "main() Function"
        A["Parse Arguments<br/>model_name_or_path, data_root<br/>start_size, important_size, recent_size"]
        B["load()<br/>Load Model & Tokenizer"]
        C["load_jsonl()<br/>Load MT-Bench Dataset"]
        D["enable_spatten_llm()<br/>Initialize KV Cache Pruning"]
        E["spatten_inference()<br/>Run Multi-Turn Generation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

| Function | Location | Purpose |
|----------|----------|---------|
| `main()` | [run_spatten_llama.py:91-124]() | Orchestrates entire execution pipeline |
| `load()` | [run_spatten_llama.py:14]() | Loads pre-trained model and tokenizer from spatten_llm.utils |
| `load_jsonl()` | [run_spatten_llama.py:14]() | Parses MT-Bench prompts from JSONL format |
| `enable_spatten_llm()` | [run_spatten_llama.py:15](), [run_spatten_llama.py:110-115]() | Configures KV cache with pruning parameters |

**Sources:** [run_spatten_llama.py:91-144]()

---

## Inference Pipeline

The inference pipeline implements token-by-token generation with periodic KV cache pruning. The pruning occurs between conversation turns to manage memory as the context grows.

**Diagram: spatten_inference() Pipeline**

```mermaid
graph TB
    START["spatten_inference()<br/>Entry Point"]
    INIT["Initialize past_key_values = None<br/>n_token_pruned_cumulative = 0"]
    
    subgraph "Per-Prompt Loop"
        PROMPT["Format Prompt<br/>USER: {prompt} ASSISTANT:"]
        TOKENIZE["tokenizer()<br/>Convert to input_ids"]
        
        CHECKIDX{"idx > 0?<br/>Is this after first prompt?"}
        
        subgraph "Token Pruning Block"
            COLLECT["Collect attn_scores<br/>from all LlamaAttention modules"]
            CALCSPACE["Calculate space_needed<br/>seq_len + max_gen_len"]
            APPLYPRUN["kv_cache.apply_token_pruning()<br/>past_key_values, space_needed, attn_score_all"]
            COUNTTOK["Count Pruned Tokens<br/>n_token_prev - n_token_remained"]
        end
        
        GENERATE["greedy_generate()<br/>Generate Response Tokens"]
    end
    
    OUTPUT["Return past_key_values<br/>with pruned KV cache"]
    
    START --> INIT
    INIT --> PROMPT
    PROMPT --> TOKENIZE
    TOKENIZE --> CHECKIDX
    
    CHECKIDX -->|Yes| COLLECT
    CHECKIDX -->|No| GENERATE
    
    COLLECT --> CALCSPACE
    CALCSPACE --> APPLYPRUN
    APPLYPRUN --> COUNTTOK
    COUNTTOK --> GENERATE
    
    GENERATE --> PROMPT
    PROMPT --> OUTPUT
```

**Key Implementation Details:**

1. **Attention Score Collection** [run_spatten_llama.py:74-77]():
   ```python
   attn_score_all = []
   for m in model.modules():
       if isinstance(m, LlamaAttention):
           attn_score_all.append(m.attn_scores)
   ```
   Iterates through all model modules to extract attention scores from each `LlamaAttention` layer.

2. **Pruning Trigger** [run_spatten_llama.py:71-83]():
   Pruning only occurs when `idx > 0`, meaning the first prompt is never pruned. This preserves the initial context while managing memory for subsequent turns.

3. **Space Calculation** [run_spatten_llama.py:72]():
   ```python
   space_needed = seq_len + max_gen_len
   ```
   Determines how much KV cache space is required for the next generation round.

4. **Pruning Statistics** [run_spatten_llama.py:78-83]():
   Tracks both per-round and cumulative token pruning to monitor efficiency:
   ```python
   n_token_pruned = n_token_prev - n_token_remained
   n_token_pruned_cumulative += n_token_pruned
   ```

**Sources:** [run_spatten_llama.py:60-88]()

---

## Token Generation

The `greedy_generate()` function implements the core token-by-token generation loop with KV cache reuse.

**Diagram: greedy_generate() Execution**

```mermaid
graph TB
    ENTRY["greedy_generate()<br/>input_ids, past_key_values, max_gen_len"]
    
    FIRSTPASS["model(input_ids, past_key_values, use_cache=True)<br/>Initial Forward Pass"]
    GETLOGITS["outputs.logits[:, -1, :].argmax()<br/>Select Most Likely Token"]
    INITLIST["generated_ids = [pred_token_idx]<br/>pos = 0"]
    
    subgraph "Generation Loop (max_gen_len-1 iterations)"
        FORWARD["model(pred_token_idx, past_key_values)<br/>Forward Pass with Single Token"]
        PREDICT["argmax(logits[:, -1, :])<br/>Get Next Token"]
        DECODE["tokenizer.decode(generated_ids)<br/>Convert to Text"]
        PRINT["Print Generated Words<br/>Incremental Output"]
        CHECKEOS{"pred_token_idx ==<br/>eos_token_id?"}
    end
    
    RETURN["Return past_key_values<br/>Updated KV Cache"]
    
    ENTRY --> FIRSTPASS
    FIRSTPASS --> GETLOGITS
    GETLOGITS --> INITLIST
    INITLIST --> FORWARD
    
    FORWARD --> PREDICT
    PREDICT --> DECODE
    DECODE --> PRINT
    PRINT --> CHECKEOS
    
    CHECKEOS -->|No| FORWARD
    CHECKEOS -->|Yes| RETURN
```

**Key Features:**

| Feature | Implementation | Location |
|---------|---------------|----------|
| **KV Cache Reuse** | `use_cache=True` enables past_key_values reuse across tokens | [run_spatten_llama.py:23](), [run_spatten_llama.py:33]() |
| **Greedy Decoding** | `argmax()` selects highest probability token | [run_spatten_llama.py:26](), [run_spatten_llama.py:36]() |
| **Incremental Output** | Prints words as they complete, not token-by-token | [run_spatten_llama.py:49-52]() |
| **EOS Detection** | Stops generation when end-of-sequence token appears | [run_spatten_llama.py:54-55]() |

The function maintains the `past_key_values` tuple throughout generation, which contains the cached key and value tensors for all previous tokens. This cache is pruned by `spatten_inference()` between conversation turns.

**Sources:** [run_spatten_llama.py:18-57]()

---

## Configuration and API

### enable_spatten_llm API

The primary API for enabling SpAtten optimizations is the `enable_spatten_llm()` function, which configures the KV cache pruning strategy.

**Function Signature:**
```python
enable_spatten_llm(
    model,
    start_size: int,
    important_size: int, 
    recent_size: int
) -> KVCache
```

**Parameters:**

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `model` | `LlamaForCausalLM` | The Hugging Face model to augment with SpAtten | Required |
| `start_size` | `int` | Number of initial tokens to always keep (e.g., system prompt) | `0` |
| `important_size` | `int` | Number of high-attention-score tokens to preserve | `150` |
| `recent_size` | `int` | Number of most recent tokens to keep (local context) | `150` |

**Usage Example** [run_spatten_llama.py:110-115]():
```python
kv_cache = enable_spatten_llm(
    model, 
    start_size=args.start_size, 
    important_size=args.important_size,
    recent_size=args.recent_size
)
```

**Return Value:**
The function returns a `KVCache` object with an `apply_token_pruning()` method that performs the actual pruning during inference.

**Sources:** [run_spatten_llama.py:110-117](), [README.md:41-49]()

---

## Pruning Strategy Implementation

The token pruning strategy balances three competing objectives: maintaining important context (high attention scores), preserving recent information (recency bias), and keeping fixed context (start tokens).

**Diagram: Token Selection Strategy**

```mermaid
graph LR
    subgraph "Token Categories"
        START["Start Tokens<br/>0 to start_size<br/>Always Kept"]
        IMPORTANT["Important Tokens<br/>Top important_size by attn_score<br/>High Relevance"]
        RECENT["Recent Tokens<br/>Last recent_size tokens<br/>Local Context"]
        PRUNED["Pruned Tokens<br/>Low attention scores<br/>Removed from KV Cache"]
    end
    
    subgraph "Selection Process"
        SCORES["attn_scores from<br/>all LlamaAttention layers"]
        RANK["Rank Tokens<br/>by Importance"]
        SELECT["Union of<br/>START + IMPORTANT + RECENT"]
    end
    
    SCORES --> RANK
    RANK --> START
    RANK --> IMPORTANT
    RANK --> RECENT
    START --> SELECT
    IMPORTANT --> SELECT
    RECENT --> SELECT
    
    RANK --> PRUNED
```

**Pruning Algorithm Flow:**

1. **Attention Score Aggregation** [run_spatten_llama.py:74-77]():
   - Collects `attn_scores` from all `LlamaAttention` modules in the model
   - Each layer contributes its own importance assessment
   - Scores are aggregated across layers to determine overall token importance

2. **Category-Based Selection:**
   - **Start tokens**: First `start_size` tokens are unconditionally kept (typically for system prompts)
   - **Important tokens**: Top `important_size` tokens ranked by aggregated attention scores
   - **Recent tokens**: Last `recent_size` tokens to maintain local context

3. **Cache Update** [run_spatten_llama.py:79]():
   ```python
   past_key_values = kv_cache.apply_token_pruning(
       past_key_values, 
       space_needed, 
       attn_score_all
   )
   ```
   The `apply_token_pruning()` method modifies the `past_key_values` tuple in-place, removing unselected tokens.

4. **Statistics Tracking** [run_spatten_llama.py:78-83]():
   ```python
   n_token_prev = past_key_values[0][0].size(2)
   # ... pruning ...
   n_token_remained = past_key_values[0][0].size(2)
   n_token_pruned = n_token_prev - n_token_remained
   ```

**Sources:** [run_spatten_llama.py:71-83](), [README.md:11-21]()

---

## Integration with Transformers

SpAtten integrates seamlessly with Hugging Face's transformers library by hooking into the attention mechanism at runtime.

**Diagram: Transformers Integration Points**

```mermaid
graph TB
    subgraph "Hugging Face Model"
        LLAMAMODEL["LlamaForCausalLM"]
        
        subgraph "Attention Layers"
            LAYER0["LlamaAttention Layer 0"]
            LAYER1["LlamaAttention Layer 1"]
            LAYERN["LlamaAttention Layer N"]
        end
        
        KV["past_key_values<br/>Tuple of (key, value) tensors<br/>Shape: (batch, heads, seq_len, head_dim)"]
    end
    
    subgraph "SpAtten Augmentation"
        HOOK["Attention Score Collection<br/>Added to LlamaAttention.forward()"]
        KVCACHE["KVCache Object<br/>apply_token_pruning()"]
    end
    
    LLAMAMODEL --> LAYER0
    LLAMAMODEL --> LAYER1
    LLAMAMODEL --> LAYERN
    
    LAYER0 --> HOOK
    LAYER1 --> HOOK
    LAYERN --> HOOK
    
    LAYER0 --> KV
    LAYER1 --> KV
    LAYERN --> KV
    
    HOOK --> KVCACHE
    KV --> KVCACHE
    KVCACHE --> KV
```

**Integration Mechanism:**

1. **Attention Score Injection:**
   - SpAtten modifies `LlamaAttention` modules to store attention scores in `m.attn_scores`
   - These scores are collected after each forward pass [run_spatten_llama.py:74-77]()

2. **KV Cache Format:**
   - `past_key_values` is a tuple with one entry per layer
   - Each entry is `(key_tensor, value_tensor)`
   - Tensor shape: `(batch_size, num_heads, sequence_length, head_dim)`
   - Pruning modifies the `sequence_length` dimension [run_spatten_llama.py:78-80]()

3. **Non-Intrusive Design:**
   - No modifications to core transformer code required
   - Works with standard Hugging Face checkpoints
   - Pruning is optional and can be disabled by passing `kv_cache=None` [run_spatten_llama.py:116-117]()

**Sources:** [run_spatten_llama.py:16](), [run_spatten_llama.py:74-83]()

---

## Dataset and Evaluation

### MT-Bench Integration

SpAtten uses MT-Bench, a multi-turn conversation benchmark, for evaluation and demonstration.

**Dataset Loading Process:**

```mermaid
graph LR
    CHECK{"mt_bench.jsonl<br/>exists?"}
    DOWNLOAD["download_url()<br/>Fetch from FastChat repo"]
    RENAME["Rename question.jsonl<br/>to mt_bench.jsonl"]
    LOAD["load_jsonl()<br/>Parse JSONL"]
    EXTRACT["Extract turns<br/>from each sample"]
    PROMPTS["List of prompts<br/>for inference"]
    
    CHECK -->|No| DOWNLOAD
    CHECK -->|Yes| LOAD
    DOWNLOAD --> RENAME
    RENAME --> LOAD
    LOAD --> EXTRACT
    EXTRACT --> PROMPTS
```

**Implementation Details:**

1. **Automatic Download** [run_spatten_llama.py:97-102]():
   - If `data/mt_bench.jsonl` doesn't exist, downloads from FastChat repository
   - URL: `https://raw.githubusercontent.com/lm-sys/FastChat/main/fastchat/llm_judge/data/mt_bench/question.jsonl`

2. **Data Structure** [run_spatten_llama.py:104-107]():
   ```python
   list_data = load_jsonl(test_filepath)
   prompts = []
   for sample in list_data:
       prompts += sample["turns"]
   ```
   Each sample contains multiple turns, which are flattened into a single prompt list.

3. **Prompt Formatting** [run_spatten_llama.py:65]():
   ```python
   prompt = "USER: " + prompt + "\n\nASSISTANT: "
   ```
   Follows instruction-following format for chat models.

**Sources:** [run_spatten_llama.py:94-107](), [README.md:51-55]()

---

## Command-Line Interface

The software provides a flexible CLI for configuring SpAtten parameters and model selection.

**Argument Reference:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name_or_path` | `str` | `"lmsys/vicuna-13b-v1.3"` | Hugging Face model identifier or local path |
| `--data_root` | `str` | `"data/"` | Directory containing MT-Bench dataset |
| `--enable_spatten` | `flag` | `False` | Enable SpAtten optimizations (currently unused in code) |
| `--start_size` | `int` | `0` | Number of initial tokens to preserve |
| `--important_size` | `int` | `150` | Number of important tokens to keep |
| `--recent_size` | `int` | `150` | Number of recent tokens to keep |
| `--pdb` | `flag` | `False` | Launch Python debugger on startup |

**Usage Examples:**

```bash
# Default configuration (Vicuna-13B, 150 important + 150 recent)
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py

# Custom pruning strategy: 50 start + 100 important + 50 recent
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py \
    --start_size 50 \
    --important_size 100 \
    --recent_size 50

# Different model
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py \
    --model_name_or_path meta-llama/Llama-2-7b-chat-hf
```

**Sources:** [run_spatten_llama.py:127-144](), [README.md:51-55]()

---

## Package Structure

The `spatten_llm` package provides modular utilities for model loading, data handling, and KV cache management.

**Module Organization:**

```mermaid
graph TB
    subgraph "spatten_llm Package"
        INIT["__init__.py<br/>Package Initialization"]
        
        subgraph "Core Modules"
            ENABLE["enable_spatten_llm.py<br/>enable_spatten_llm() function<br/>KVCache class"]
            UTILS["utils.py<br/>load() - Model loading<br/>download_url() - Data fetching<br/>load_jsonl() - JSON parsing"]
        end
    end
    
    subgraph "External Dependencies"
        TORCH["torch<br/>PyTorch Deep Learning"]
        TRANSFORMERS["transformers<br/>Hugging Face Models"]
        TQDM["tqdm<br/>Progress Bars"]
    end
    
    INIT --> ENABLE
    INIT --> UTILS
    
    ENABLE --> TORCH
    ENABLE --> TRANSFORMERS
    UTILS --> TORCH
    UTILS --> TRANSFORMERS
    UTILS --> TQDM
```

**Key Exports:**

| Module | Exports | Purpose |
|--------|---------|---------|
| `spatten_llm.enable_spatten_llm` | `enable_spatten_llm()`, `KVCache` | Main API for enabling pruning |
| `spatten_llm.utils` | `load()`, `download_url()`, `load_jsonl()` | Utility functions for model and data handling |

**Package Installation** [README.md:41-49]():
```bash
conda create -yn spatten python=3.8
conda activate spatten
pip install torch torchvision torchaudio
pip install transformers==4.33.0 accelerate datasets evaluate wandb scikit-learn scipy sentencepiece
python setup.py develop
```

**Sources:** [run_spatten_llama.py:14-16](), [README.md:41-49]()

---

## Relationship to Hardware Implementation

The software implementation serves as both a practical tool and a specification for the hardware accelerator.

**Software-Hardware Correspondence:**

```mermaid
graph LR
    subgraph "Software (spatten_llm)"
        SW_PRUNE["KVCache.apply_token_pruning()<br/>Python Implementation"]
        SW_SCORES["Attention Score Collection<br/>from LlamaAttention"]
        SW_CONFIG["Configuration<br/>start_size, important_size, recent_size"]
    end
    
    subgraph "Hardware (SpAttenController)"
        HW_TOPK["TopK Engine<br/>QuickSelect + PrefixSum"]
        HW_DOTPROD["DotProduct Unit<br/>Q*K Computation"]
        HW_REQUANT["RequantDecision<br/>Progressive Quantization"]
    end
    
    SW_PRUNE -.Concept.-> HW_TOPK
    SW_SCORES -.Concept.-> HW_DOTPROD
    SW_CONFIG -.Concept.-> HW_TOPK
```

The software demonstrates the algorithmic benefits of token pruning, while the hardware (documented in [Hardware Architecture](#4)) implements these concepts with specialized pipeline stages for maximum throughput and energy efficiency.

**Key Differences:**

| Aspect | Software | Hardware |
|--------|----------|----------|
| **Pruning Trigger** | Between conversation turns | Every attention computation |
| **Score Computation** | Uses full-precision floating point | Progressive quantization (MSB-first) |
| **Memory** | Standard GPU DRAM | Specialized buffers + HBM2 |
| **Parallelism** | Limited by GPU utilization | Custom TopK engine with parallel sorting |

**Sources:** [README.md:91-102](), [run_spatten_llama.py:71-83]()

---

# Page: KV Cache Optimization

# KV Cache Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_llama.py](run_spatten_llama.py)

</details>



## Purpose and Scope

This page explains how SpAtten manages the Key-Value (KV) cache during LLM inference with dynamic token pruning. It covers the software implementation of KV cache optimization in the `spatten_llm` package, including attention score collection, pruning decisions, and cache manipulation strategies.

For details on the token pruning strategy and selection algorithm, see [Token Pruning Strategy](#3.2). For the hardware implementation of similar optimizations, see [Hardware Architecture](#4).

**Sources**: [README.md:11-21](), [run_spatten_llama.py:1-145]()

---

## KV Cache Fundamentals

In autoregressive language models like Llama, the KV cache stores previously computed key and value tensors from all attention layers to avoid redundant computation during token generation. Each new token only needs to compute its own key and value vectors, then attend to all previously cached tokens.

```mermaid
graph LR
    subgraph "Generation Step t"
        Q_t["Q[t]<br/>(Current Query)"]
        K_cache["K Cache<br/>[0...t-1]"]
        V_cache["V Cache<br/>[0...t-1]"]
        K_t["K[t]<br/>(New Key)"]
        V_t["V[t]<br/>(New Value)"]
    end
    
    Q_t -->|"Attend to all"| K_cache
    K_t -->|"Append"| K_cache
    V_t -->|"Append"| V_cache
    K_cache -->|"Select tokens"| V_cache
```

**Memory Growth Problem**: The KV cache grows linearly with sequence length. For a model with `L` layers, hidden dimension `d`, and sequence length `n`, the memory requirement is `2 × L × n × d` values. In long conversations or multi-turn dialogues, this can quickly exhaust GPU memory.

**Sources**: [README.md:20-34](), [run_spatten_llama.py:19-57]()

---

## SpAtten's Dynamic KV Cache Management

SpAtten addresses the memory growth problem by dynamically pruning unimportant tokens from the KV cache between generation rounds. The key insight is that not all tokens in the conversation history contribute equally to generating the next token—many tokens become less relevant as the conversation progresses.

### KV Cache Structure in Llama

The KV cache is stored as `past_key_values`, a tuple of tuples with structure:
```
past_key_values[layer_idx][0] = key tensor   # Shape: [batch, num_heads, seq_len, head_dim]
past_key_values[layer_idx][1] = value tensor # Shape: [batch, num_heads, seq_len, head_dim]
```

**Sources**: [run_spatten_llama.py:19-26](), [run_spatten_llama.py:61-88]()

---

## Token Pruning Mechanism

SpAtten implements a selective token pruning mechanism that runs between conversation turns. The pruning process follows these steps:

```mermaid
graph TB
    Start["Start New Turn<br/>(idx > 0)"]
    CalcSpace["Calculate Space Needed<br/>space_needed = seq_len + max_gen_len"]
    CollectScores["Collect Attention Scores<br/>from all LlamaAttention modules"]
    PruneCache["Apply Token Pruning<br/>kv_cache.apply_token_pruning()"]
    UpdateCache["Update past_key_values<br/>with pruned cache"]
    Generate["Generate Response<br/>greedy_generate()"]
    
    Start --> CalcSpace
    CalcSpace --> CollectScores
    CollectScores --> PruneCache
    PruneCache --> UpdateCache
    UpdateCache --> Generate
```

**Diagram: Token Pruning Flow Between Conversation Turns**

### Attention Score Collection

During each generation step, SpAtten collects attention scores from all `LlamaAttention` modules. These scores indicate how much the model "attends to" each token in the sequence when generating new tokens.

```python
attn_score_all = []
for m in model.modules():
    if isinstance(m, LlamaAttention):
        attn_score_all.append(m.attn_scores)
```

The attention scores (`m.attn_scores`) are computed during the forward pass and stored as an attribute in each attention layer. These scores are used to rank token importance.

**Sources**: [run_spatten_llama.py:71-83]()

### Pruning Invocation

Pruning only occurs between conversation turns (when `idx > 0`), not during the initial prompt processing. This ensures the full context is available for the first response:

```python
if kv_cache is not None and idx > 0:
    space_needed = seq_len + max_gen_len
    
    attn_score_all = []
    for m in model.modules():
        if isinstance(m, LlamaAttention):
            attn_score_all.append(m.attn_scores)
    
    n_token_prev = past_key_values[0][0].size(2)
    past_key_values = kv_cache.apply_token_pruning(past_key_values, space_needed, attn_score_all)
    n_token_remained = past_key_values[0][0].size(2)
    n_token_pruned = n_token_prev - n_token_remained
```

The `space_needed` parameter accounts for both the new prompt length and the maximum generation length, ensuring sufficient space for the upcoming generation.

**Sources**: [run_spatten_llama.py:71-83]()

---

## Pruning Strategy Parameters

SpAtten's pruning strategy is controlled by three configurable parameters that determine which tokens to retain:

| Parameter | Purpose | Default | Description |
|-----------|---------|---------|-------------|
| `start_size` | Initial Context | 0 | Number of initial tokens to always keep (e.g., system prompt) |
| `important_size` | High-Attention Tokens | 150 | Number of tokens with highest attention scores to keep |
| `recent_size` | Recent Context | 150 | Number of most recent tokens to keep |

```mermaid
graph TB
    subgraph "Token Selection Strategy"
        KVCache["KV Cache<br/>[0...n-1]"]
        
        subgraph "Retained Tokens"
            Start["Start Tokens<br/>[0...start_size-1]"]
            Important["Important Tokens<br/>Top important_size by attention"]
            Recent["Recent Tokens<br/>[n-recent_size...n-1]"]
        end
        
        Pruned["Pruned Tokens<br/>(discarded)"]
    end
    
    KVCache --> Start
    KVCache --> Important
    KVCache --> Recent
    KVCache --> Pruned
```

**Diagram: Three-Way Token Retention Strategy**

### Configuration

The pruning parameters are configured when enabling SpAtten:

```python
kv_cache = enable_spatten_llm(
    model, 
    start_size=args.start_size,       # Default: 0
    important_size=args.important_size, # Default: 150
    recent_size=args.recent_size       # Default: 150
)
```

This configuration creates a `KVCache` object that manages pruning across all layers and conversation turns.

**Sources**: [run_spatten_llama.py:110-115](), [run_spatten_llama.py:134-136]()

---

## Implementation Architecture

```mermaid
graph TB
    subgraph "spatten_inference Function"
        MainLoop["For each prompt in conversation"]
        CheckIdx{"idx > 0?"}
        PrepPrompt["Prepare prompt with USER/ASSISTANT format"]
        Tokenize["Tokenize prompt to input_ids"]
        CollectScores["Collect attention scores from all layers"]
        ApplyPruning["kv_cache.apply_token_pruning()"]
        Generate["greedy_generate()"]
    end
    
    subgraph "enable_spatten_llm Module"
        EnableFunc["enable_spatten_llm()"]
        CreateCache["Create KVCache object"]
        ConfigCache["Configure start/important/recent sizes"]
    end
    
    subgraph "LlamaAttention (Modified)"
        Forward["forward() with attention scoring"]
        StoreScores["Store m.attn_scores attribute"]
    end
    
    MainLoop --> CheckIdx
    CheckIdx -->|"No"| PrepPrompt
    CheckIdx -->|"Yes"| CollectScores
    CollectScores --> ApplyPruning
    ApplyPruning --> PrepPrompt
    PrepPrompt --> Tokenize
    Tokenize --> Generate
    Generate -->|"Updates"| Forward
    Forward --> StoreScores
    StoreScores -->|"Next iteration"| CollectScores
    
    EnableFunc --> CreateCache
    CreateCache --> ConfigCache
    ConfigCache -->|"Returns"| MainLoop
```

**Diagram: KV Cache Optimization Implementation Architecture**

### Key Functions and Data Flow

1. **`enable_spatten_llm(model, start_size, important_size, recent_size)`**: Initializes the KV cache management system with specified pruning parameters. Returns a `KVCache` object.

2. **`spatten_inference(model, tokenizer, prompts, kv_cache, max_gen_len)`**: Main inference loop that:
   - Iterates through conversation prompts
   - Collects attention scores after each generation
   - Applies token pruning before processing the next prompt
   - Tracks cumulative pruned tokens

3. **`greedy_generate(model, tokenizer, input_ids, past_key_values, max_gen_len)`**: Token generation function that:
   - Takes current input and past KV cache
   - Generates tokens autoregressively
   - Returns updated `past_key_values` for next iteration

**Sources**: [run_spatten_llama.py:18-88](), [run_spatten_llama.py:110-124]()

---

## Pruning Statistics and Monitoring

SpAtten tracks pruning statistics to provide visibility into cache optimization effectiveness:

```python
n_token_prev = past_key_values[0][0].size(2)
past_key_values = kv_cache.apply_token_pruning(past_key_values, space_needed, attn_score_all)
n_token_remained = past_key_values[0][0].size(2)
n_token_pruned = n_token_prev - n_token_remained
n_token_pruned_cumulative += n_token_pruned
print(f"N pruned token this round: {n_token_pruned}, cumulative: {n_token_pruned_cumulative}")
```

The statistics track:
- **Per-round pruning**: Tokens removed in the current pruning operation
- **Cumulative pruning**: Total tokens removed across all conversation turns
- **Cache size**: Remaining tokens in the KV cache

This provides insight into memory savings and helps tune pruning parameters for specific workloads.

**Sources**: [run_spatten_llama.py:78-83]()

---

## Integration with Multi-Turn Conversations

SpAtten is designed for multi-turn conversational AI applications, where maintaining conversation history is important but full retention is memory-prohibitive:

```mermaid
sequenceDiagram
    participant User
    participant SpattenInference as spatten_inference
    participant KVCache
    participant Model as Llama Model
    
    User->>SpattenInference: Turn 0 (Initial Prompt)
    SpattenInference->>Model: Generate with no pruning
    Model-->>SpattenInference: Response + KV Cache
    
    User->>SpattenInference: Turn 1 (Follow-up)
    SpattenInference->>Model: Collect attention scores
    Model-->>SpattenInference: attn_score_all
    SpattenInference->>KVCache: apply_token_pruning()
    KVCache-->>SpattenInference: Pruned past_key_values
    SpattenInference->>Model: Generate with pruned cache
    Model-->>SpattenInference: Response + Updated Cache
    
    User->>SpattenInference: Turn 2 (Follow-up)
    SpattenInference->>Model: Collect attention scores
    Model-->>SpattenInference: attn_score_all
    SpattenInference->>KVCache: apply_token_pruning()
    KVCache-->>SpattenInference: Pruned past_key_values
    SpattenInference->>Model: Generate with pruned cache
```

**Diagram: Multi-Turn Conversation with KV Cache Pruning**

The conversation format uses a specific template:
```python
prompt = "USER: " + prompt + "\n\nASSISTANT: "
```

This consistent formatting helps the model understand the multi-turn dialogue structure while SpAtten maintains only the most relevant history tokens.

**Sources**: [run_spatten_llama.py:61-88](), [run_spatten_llama.py:65]()

---

## Usage Example

Here's a complete example of using KV cache optimization with SpAtten:

```bash
# Enable SpAtten with custom pruning parameters
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py \
    --enable_spatten \
    --start_size 4 \
    --important_size 200 \
    --recent_size 100 \
    --model_name_or_path lmsys/vicuna-13b-v1.3
```

The command-line arguments control:
- `--enable_spatten`: Activates KV cache optimization
- `--start_size`: Number of initial system/prompt tokens to preserve
- `--important_size`: Budget for high-attention tokens across the conversation
- `--recent_size`: Number of recent tokens to maintain for contextual continuity

Without `--enable_spatten`, the system runs standard Llama inference with full KV cache retention.

**Sources**: [run_spatten_llama.py:127-144](), [README.md:51-55]()

---

## Memory Efficiency Benefits

SpAtten's KV cache optimization provides significant memory savings in long conversations:

| Scenario | KV Cache Size (tokens) | Memory Reduction |
|----------|----------------------|------------------|
| Standard (5 turns, 100 tokens/turn) | 500 | Baseline |
| SpAtten (important=150, recent=150) | ~300 | 40% reduction |
| Standard (10 turns, 100 tokens/turn) | 1000 | Baseline |
| SpAtten (important=150, recent=150) | ~300 | 70% reduction |

The memory savings increase with conversation length, as SpAtten maintains a bounded cache size while standard approaches grow linearly.

**Key Trade-off**: SpAtten trades some context retention for memory efficiency. The pruning parameters should be tuned based on:
- Task requirements (how much history is needed)
- Memory constraints
- Model size and computational budget

**Sources**: [README.md:11-21](), [run_spatten_llama.py:71-83]()

---

## Relationship to Hardware Implementation

The software KV cache optimization serves as both a practical tool and a specification for the hardware accelerator. The hardware implementation (see [Hardware Architecture](#4)) realizes these same pruning concepts with specialized modules:

- **Software token pruning** → **Hardware TopK engine** (see [TopK Engine](#4.2.2))
- **Attention score collection** → **Hardware DotProduct + scoring** (see [Compute Units](#4.2.4))
- **Cache management** → **Hardware buffer allocation** (see [Buffer Management](#4.2.5))

The hardware pipeline implements token selection, progressive quantization, and efficient memory access to achieve these optimizations at the RTL level.

**Sources**: [README.md:91-102]()

---

# Page: Token Pruning Strategy

# Token Pruning Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_llama.py](run_spatten_llama.py)

</details>



## Purpose and Scope

This page details the token pruning strategy used in SpAtten-LLM to dynamically reduce KV cache size during inference. The strategy determines which tokens to retain and which to prune based on their importance scores, maintaining model quality while significantly reducing memory footprint for long sequences. 

For information about the overall KV cache optimization system and how the cache is managed, see [KV Cache Optimization](#3.1). For API details and function signatures, see [API Reference](#3.3). For hardware implementation of token selection, see [TopK Engine](#4.2.2).

---

## Overview

SpAtten's token pruning strategy operates on the principle that **not all tokens in a sequence contribute equally to the quality of generated outputs**. The strategy maintains three categories of tokens in the KV cache:

1. **Start tokens** - Initial tokens from the prompt that provide crucial context
2. **Important tokens** - Tokens with the highest attention scores across layers
3. **Recent tokens** - Most recently generated tokens for local coherence

This three-component approach ensures both global context preservation and local coherence while pruning redundant intermediate tokens.

**Sources**: [README.md:11-21](), [run_spatten_llama.py:110-115]()

---

## Pruning Strategy Architecture

The following diagram shows how the three-component pruning strategy organizes tokens in the KV cache:

```mermaid
graph LR
    subgraph "KV Cache Structure"
        START["Start Tokens<br/>(size: start_size)<br/>Indices: [0, start_size)"]
        IMPORTANT["Important Tokens<br/>(size: important_size)<br/>Selected by attention scores"]
        RECENT["Recent Tokens<br/>(size: recent_size)<br/>Indices: [-recent_size, -1]"]
        PRUNED["Pruned Tokens<br/>(discarded)"]
    end
    
    subgraph "Original Sequence"
        T0["Token 0"]
        T1["Token 1"]
        TDOTS["..."]
        TN["Token N"]
    end
    
    T0 --> START
    T1 --> START
    TDOTS --> IMPORTANT
    TDOTS --> PRUNED
    TN --> RECENT
    
    START -.Always Kept.-> OUTPUT["Retained KV Cache"]
    IMPORTANT -.Top-K Selection.-> OUTPUT
    RECENT -.Always Kept.-> OUTPUT
    PRUNED -.Discarded.-> DISCARD["Memory Freed"]
```

**Diagram**: Three-component token retention strategy showing how tokens from the original sequence are categorized and either retained or pruned.

**Sources**: [run_spatten_llama.py:110-115](), [README.md:11-21]()

---

## Configuration Parameters

The pruning strategy is controlled by three key parameters:

| Parameter | Type | Purpose | Default Value | Location |
|-----------|------|---------|---------------|----------|
| `start_size` | `int` | Number of initial tokens to always retain | 0 | [run_spatten_llama.py:134]() |
| `important_size` | `int` | Number of high-importance tokens to retain | 150 | [run_spatten_llama.py:135]() |
| `recent_size` | `int` | Number of recent tokens to always retain | 150 | [run_spatten_llama.py:136]() |

These parameters are passed to `enable_spatten_llm()` during initialization and determine the maximum KV cache size:

```
max_cache_size = start_size + important_size + recent_size
```

**Sources**: [run_spatten_llama.py:110-115](), [run_spatten_llama.py:134-136]()

---

## Attention Score Collection

Token importance is determined by collecting attention scores from all `LlamaAttention` modules in the model. The following diagram shows the score collection process:

```mermaid
graph TB
    subgraph "Model Architecture"
        INPUT["Input Tokens"]
        
        subgraph "Layer 0"
            ATTN0["LlamaAttention<br/>Layer 0"]
            SCORES0["attn_scores[0]"]
        end
        
        subgraph "Layer 1"
            ATTN1["LlamaAttention<br/>Layer 1"]
            SCORES1["attn_scores[1]"]
        end
        
        subgraph "Layer N"
            ATTNN["LlamaAttention<br/>Layer N"]
            SCORESN["attn_scores[N]"]
        end
    end
    
    COLLECTOR["Score Collection Loop<br/>isinstance(m, LlamaAttention)"]
    AGGREGATE["attn_score_all<br/>(list of tensors)"]
    PRUNE["apply_token_pruning()<br/>Select tokens to keep"]
    
    INPUT --> ATTN0
    ATTN0 --> SCORES0
    ATTN0 --> ATTN1
    ATTN1 --> SCORES1
    ATTN1 --> ATTNN
    ATTNN --> SCORESN
    
    SCORES0 --> COLLECTOR
    SCORES1 --> COLLECTOR
    SCORESN --> COLLECTOR
    
    COLLECTOR --> AGGREGATE
    AGGREGATE --> PRUNE
```

**Diagram**: Attention score collection from all LlamaAttention modules for token importance ranking.

The score collection code iterates through all model modules:

```python
attn_score_all = []
for m in model.modules():
    if isinstance(m, LlamaAttention):
        attn_score_all.append(m.attn_scores)
```

Each `LlamaAttention` module stores its attention scores in the `attn_scores` attribute, which accumulates attention weights across all attention heads. These scores indicate how much each token was attended to during the forward pass.

**Sources**: [run_spatten_llama.py:74-77](), [run_spatten_llama.py:15-16]()

---

## Pruning Decision Flow

The following diagram shows the complete pruning decision process during multi-turn inference:

```mermaid
graph TD
    START["Start Generation<br/>past_key_values from previous turn"]
    CHECK_IDX{"idx > 0?<br/>(Not first prompt)"}
    
    CALC_SPACE["Calculate space_needed<br/>= seq_len + max_gen_len"]
    
    GET_PREV_SIZE["n_token_prev<br/>= past_key_values[0][0].size(2)"]
    
    COLLECT["Collect attention scores<br/>from all LlamaAttention modules"]
    
    APPLY_PRUNE["kv_cache.apply_token_pruning()<br/>past_key_values, space_needed, attn_score_all"]
    
    CALC_PRUNED["n_token_remained<br/>= past_key_values[0][0].size(2)<br/>n_token_pruned<br/>= n_token_prev - n_token_remained"]
    
    GENERATE["greedy_generate()<br/>Generate next tokens"]
    
    END["Continue to next prompt"]
    
    START --> CHECK_IDX
    CHECK_IDX -->|"Yes"| CALC_SPACE
    CHECK_IDX -->|"No<br/>(First prompt)"| GENERATE
    
    CALC_SPACE --> GET_PREV_SIZE
    GET_PREV_SIZE --> COLLECT
    COLLECT --> APPLY_PRUNE
    APPLY_PRUNE --> CALC_PRUNED
    CALC_PRUNED --> GENERATE
    GENERATE --> END
```

**Diagram**: Token pruning decision flow showing when and how pruning occurs during multi-turn conversations.

Key observations:

1. **Pruning is skipped on the first prompt** (`idx == 0`) to preserve the initial context
2. **Space requirement** is calculated as `seq_len + max_gen_len` to ensure room for new generation
3. **Pruning statistics** are tracked: tokens pruned per round and cumulative total
4. **Past key values** are modified in-place by `apply_token_pruning()`

**Sources**: [run_spatten_llama.py:71-87]()

---

## Token Selection Algorithm

The `apply_token_pruning()` function implements the core selection logic using the three-component strategy:

```mermaid
graph TB
    INPUT["Input:<br/>past_key_values<br/>space_needed<br/>attn_score_all"]
    
    CHECK_SIZE{"current_size <= space_needed?"}
    NO_PRUNE["Return unchanged<br/>No pruning needed"]
    
    AGGREGATE["Aggregate attention scores<br/>across all layers"]
    
    SPLIT["Split into 3 regions:<br/>1. Start: [0, start_size)<br/>2. Middle: [start_size, -recent_size)<br/>3. Recent: [-recent_size, -1]"]
    
    RANK["Rank middle region tokens<br/>by aggregated attention scores"]
    
    TOPK["Select top important_size<br/>tokens from middle region"]
    
    COMBINE["Combine:<br/>start_tokens +<br/>important_tokens +<br/>recent_tokens"]
    
    CONSTRUCT["Reconstruct past_key_values<br/>with selected tokens only"]
    
    OUTPUT["Output:<br/>Pruned past_key_values"]
    
    INPUT --> CHECK_SIZE
    CHECK_SIZE -->|"Yes"| NO_PRUNE
    CHECK_SIZE -->|"No"| AGGREGATE
    AGGREGATE --> SPLIT
    SPLIT --> RANK
    RANK --> TOPK
    TOPK --> COMBINE
    COMBINE --> CONSTRUCT
    CONSTRUCT --> OUTPUT
```

**Diagram**: Token selection algorithm showing how tokens are categorized and the top-k important tokens are selected from the middle region.

The algorithm ensures:
- **Start tokens** are always preserved (indices 0 to `start_size-1`)
- **Recent tokens** are always preserved (last `recent_size` tokens)
- **Important tokens** are selected from the middle region based on top-k attention scores
- **All other tokens** in the middle region are discarded

**Sources**: [run_spatten_llama.py:79](), [README.md:11-21]()

---

## Multi-Turn Context Management

During multi-turn conversations, the pruning strategy must balance retaining conversation history with managing memory growth:

```mermaid
graph LR
    subgraph "Turn 1"
        PROMPT1["Prompt 1<br/>(80 tokens)"]
        GEN1["Generated 1<br/>(50 tokens)"]
        TOTAL1["Total: 130 tokens"]
    end
    
    subgraph "Turn 2 (Before Pruning)"
        PREV["Previous 130 tokens"]
        PROMPT2["Prompt 2<br/>(30 tokens)"]
        TOTAL2["Total: 160 tokens"]
    end
    
    subgraph "Pruning Decision"
        SPACE["space_needed<br/>= 30 + 64<br/>= 94 tokens"]
        COMPARE{"160 > 94?"}
        PRUNE_OP["Prune to ~300 tokens<br/>(start+important+recent)"]
    end
    
    subgraph "Turn 2 (After Pruning)"
        KEPT["Kept: 300 tokens<br/>(sufficient for generation)"]
        GEN2["Generate response"]
        TOTAL3["Total: 300 + ~50 tokens"]
    end
    
    PROMPT1 --> GEN1
    GEN1 --> TOTAL1
    TOTAL1 --> PREV
    PREV --> TOTAL2
    PROMPT2 --> TOTAL2
    
    TOTAL2 --> SPACE
    SPACE --> COMPARE
    COMPARE -->|"Yes"| PRUNE_OP
    PRUNE_OP --> KEPT
    KEPT --> GEN2
    GEN2 --> TOTAL3
```

**Diagram**: Example of KV cache growth and pruning across multiple conversation turns.

The pruning maintains a roughly constant cache size after the first turn, preventing unbounded memory growth while preserving critical context.

**Sources**: [run_spatten_llama.py:62-87]()

---

## Pruning Statistics and Monitoring

The implementation tracks pruning effectiveness through cumulative statistics:

| Metric | Description | Code Location |
|--------|-------------|---------------|
| `n_token_prev` | Token count before pruning | [run_spatten_llama.py:78]() |
| `n_token_remained` | Token count after pruning | [run_spatten_llama.py:80]() |
| `n_token_pruned` | Tokens removed this round | [run_spatten_llama.py:81]() |
| `n_token_pruned_cumulative` | Total tokens pruned across all rounds | [run_spatten_llama.py:63,82]() |

These statistics are printed after each pruning operation:

```python
print(f"N pruned token this round: {n_token_pruned}, cumulative: {n_token_pruned_cumulative}")
```

This provides visibility into memory savings achieved by the pruning strategy.

**Sources**: [run_spatten_llama.py:78-83]()

---

## Integration with Generation Loop

The pruning strategy is tightly integrated with the generation loop in the `spatten_inference()` function:

```mermaid
sequenceDiagram
    participant User
    participant spatten_inference
    participant kv_cache
    participant LlamaAttention
    participant greedy_generate
    
    User->>spatten_inference: Multiple prompts
    
    loop For each prompt (idx)
        alt idx == 0 (First prompt)
            spatten_inference->>greedy_generate: No pruning
        else idx > 0 (Subsequent prompts)
            spatten_inference->>spatten_inference: Calculate space_needed
            spatten_inference->>LlamaAttention: Collect attn_scores
            LlamaAttention-->>spatten_inference: attn_score_all
            spatten_inference->>kv_cache: apply_token_pruning()
            kv_cache-->>spatten_inference: Pruned past_key_values
            spatten_inference->>spatten_inference: Print statistics
        end
        
        spatten_inference->>greedy_generate: Generate tokens
        greedy_generate-->>spatten_inference: Updated past_key_values
    end
    
    spatten_inference-->>User: All responses generated
```

**Diagram**: Sequence diagram showing integration of token pruning within the generation loop for multi-turn conversations.

**Sources**: [run_spatten_llama.py:61-87]()

---

## Relationship to Hardware Implementation

The software pruning strategy serves as the algorithmic foundation for the hardware TopK engine. While the software uses Python-based sorting and selection, the hardware implements a specialized QuickSelect-based top-k selector for low-latency, high-throughput token selection.

Key correspondences:

| Software Component | Hardware Component | Purpose |
|-------------------|-------------------|---------|
| Attention score aggregation | DotProduct + Softmax units | Compute token importance |
| Top-k token selection | TopK engine with QuickSelect | Select important tokens |
| Token index management | Rebatch + PrefixSum | Reorder selected tokens |
| KV cache reconstruction | MatrixFetcher + Buffers | Fetch only selected KV pairs |

For details on the hardware implementation, see [TopK Engine](#4.2.2).

**Sources**: [README.md:92-101]()

---

## Summary

The token pruning strategy implements a three-component approach (start + important + recent) to dynamically reduce KV cache size while maintaining generation quality. By collecting attention scores across all model layers and selecting the most important tokens, SpAtten achieves significant memory savings for long-context inference without requiring model retraining.

**Key Implementation Points**:
- Pruning occurs only after the first prompt (`idx > 0`)
- Attention scores are collected from all `LlamaAttention` modules
- The `apply_token_pruning()` function performs the actual selection
- Statistics track pruning effectiveness across conversation turns
- Configuration parameters (`start_size`, `important_size`, `recent_size`) control the cache size budget

**Sources**: [run_spatten_llama.py:61-115](), [README.md:11-21]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_spatten_llama.py](run_spatten_llama.py)
- [setup.py](setup.py)

</details>



This page documents the public Python API for the `spatten_llm` package. The API provides functions to enable SpAtten optimizations for Llama-based language models using token pruning strategies during inference.

For conceptual information about how KV cache optimization works, see [KV Cache Optimization](#3.1). For details on the token pruning strategy and parameter tuning, see [Token Pruning Strategy](#3.2). For a practical tutorial on using the API, see [Running SpAtten Llama Chatbot](#2.2).

## Package Structure

The `spatten_llm` package is organized into two main modules:

```mermaid
graph TB
    PKG["spatten_llm<br/>Python Package"]
    
    ENABLE["spatten_llm.enable_spatten_llm<br/>Core API Module"]
    UTILS["spatten_llm.utils<br/>Utility Module"]
    
    ENABLE_FUNC["enable_spatten_llm()<br/>Main Configuration Function"]
    
    LOAD["load()<br/>Model/Tokenizer Loader"]
    DOWNLOAD["download_url()<br/>Dataset Downloader"]
    LOADJSONL["load_jsonl()<br/>JSONL File Reader"]
    
    PKG --> ENABLE
    PKG --> UTILS
    
    ENABLE --> ENABLE_FUNC
    
    UTILS --> LOAD
    UTILS --> DOWNLOAD
    UTILS --> LOADJSONL
```

**Sources:** [setup.py:1-6](), [run_spatten_llama.py:14-15]()

## Core API

### enable_spatten_llm()

The primary function for enabling SpAtten optimizations on a Hugging Face Llama model.

#### Function Signature

```python
def enable_spatten_llm(
    model,
    start_size: int,
    important_size: int,
    recent_size: int
) -> KVCache
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `transformers.PreTrainedModel` | The Hugging Face Llama model to optimize. Must contain `LlamaAttention` modules. |
| `start_size` | `int` | Number of initial prompt tokens to always retain in KV cache. These tokens are never pruned. |
| `important_size` | `int` | Number of high-importance tokens to retain based on attention scores. Selected dynamically per pruning iteration. |
| `recent_size` | `int` | Number of most recent tokens to retain. Ensures temporal locality in the cache. |

#### Returns

| Type | Description |
|------|-------------|
| `KVCache` | A KV cache manager object that implements the token pruning strategy. Used internally during inference. |

#### Usage Pattern

The typical usage pattern integrates `enable_spatten_llm()` with the model inference loop:

```mermaid
graph LR
    LOAD["Load Model<br/>transformers API"]
    ENABLE["enable_spatten_llm()<br/>Configure Pruning"]
    INFER["Inference Loop<br/>Generate Tokens"]
    PRUNE["Automatic Pruning<br/>kv_cache.apply_token_pruning()"]
    
    LOAD --> ENABLE
    ENABLE --> INFER
    INFER --> PRUNE
    PRUNE --> INFER
    
    KVCACHE["KVCache Object<br/>Returned by enable_spatten_llm()"]
    ENABLE -.returns.-> KVCACHE
    KVCACHE -.used by.-> PRUNE
```

#### Example

```python
from spatten_llm.enable_spatten_llm import enable_spatten_llm
from spatten_llm.utils import load

# Load model
model, tokenizer = load("lmsys/vicuna-13b-v1.3")

# Enable SpAtten with specific pruning parameters
kv_cache = enable_spatten_llm(
    model,
    start_size=0,         # Don't reserve initial tokens
    important_size=150,   # Keep top 150 important tokens
    recent_size=150       # Keep 150 most recent tokens
)

# Use model with automatic pruning (shown in next section)
```

#### Behavior Details

When `enable_spatten_llm()` is called:

1. **Model Hooks Installed**: The function registers forward hooks on all `LlamaAttention` modules to collect attention scores during inference
2. **KVCache Object Created**: Returns a cache manager that stores pruning configuration
3. **Transparent Integration**: No changes to model weights or architecture; pruning occurs dynamically during generation

**Sources:** [run_spatten_llama.py:110-115](), [run_spatten_llama.py:15]()

### KVCache Object

The `KVCache` object returned by `enable_spatten_llm()` manages token pruning during inference.

#### apply_token_pruning()

Internal method called during inference to prune KV cache based on attention scores.

```python
def apply_token_pruning(
    past_key_values,
    space_needed: int,
    attn_score_all: List[Tensor]
) -> Tuple[Tuple[Tensor, Tensor], ...]
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `past_key_values` | `Tuple[Tuple[Tensor, Tensor], ...]` | Current KV cache from model. Shape: `(num_layers, 2, batch, num_heads, seq_len, head_dim)` |
| `space_needed` | `int` | Total cache size required for next generation step (current sequence + max generation length) |
| `attn_score_all` | `List[Tensor]` | Attention scores from all `LlamaAttention` modules, used to rank token importance |

#### Returns

Pruned `past_key_values` with reduced sequence length dimension, retaining only `start_size + important_size + recent_size` tokens.

#### Integration Example

```python
# During multi-turn conversation inference
for idx, prompt in enumerate(prompts):
    input_ids = tokenizer(prompt, return_tensors="pt").input_ids
    
    # Apply pruning before processing next prompt (skip first prompt)
    if kv_cache is not None and idx > 0:
        space_needed = input_ids.shape[1] + max_gen_len
        
        # Collect attention scores from all layers
        attn_score_all = []
        for m in model.modules():
            if isinstance(m, LlamaAttention):
                attn_score_all.append(m.attn_scores)
        
        # Prune KV cache
        past_key_values = kv_cache.apply_token_pruning(
            past_key_values, 
            space_needed, 
            attn_score_all
        )
    
    # Generate with pruned cache
    outputs = model(
        input_ids=input_ids,
        past_key_values=past_key_values,
        use_cache=True
    )
```

**Sources:** [run_spatten_llama.py:71-83]()

## Utility Functions

### load()

Loads a Hugging Face Llama model and its tokenizer.

#### Function Signature

```python
def load(model_name_or_path: str) -> Tuple[PreTrainedModel, PreTrainedTokenizer]
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_name_or_path` | `str` | Hugging Face model identifier (e.g., `"lmsys/vicuna-13b-v1.3"`) or local path |

#### Returns

| Type | Description |
|------|-------------|
| `Tuple[PreTrainedModel, PreTrainedTokenizer]` | Loaded model and tokenizer objects |

#### Example

```python
from spatten_llm.utils import load

model, tokenizer = load("lmsys/vicuna-13b-v1.3")
```

**Sources:** [run_spatten_llama.py:14](), [run_spatten_llama.py:93]()

### download_url()

Downloads a file from a URL to a specified directory.

#### Function Signature

```python
def download_url(url: str, output_dir: str) -> None
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | `str` | URL of the file to download |
| `output_dir` | `str` | Directory path where the file will be saved |

#### Example

```python
from spatten_llm.utils import download_url

download_url(
    "https://raw.githubusercontent.com/.../question.jsonl",
    "data/"
)
```

**Sources:** [run_spatten_llama.py:14](), [run_spatten_llama.py:98-101]()

### load_jsonl()

Loads data from a JSONL (JSON Lines) file.

#### Function Signature

```python
def load_jsonl(filepath: str) -> List[Dict]
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Path to the JSONL file |

#### Returns

| Type | Description |
|------|-------------|
| `List[Dict]` | List of dictionaries, one per line in the JSONL file |

#### Example

```python
from spatten_llm.utils import load_jsonl

data = load_jsonl("data/mt_bench.jsonl")
for sample in data:
    prompts = sample["turns"]
```

**Sources:** [run_spatten_llama.py:14](), [run_spatten_llama.py:104]()

## Complete Inference Workflow

The following diagram shows how API functions interact during a complete SpAtten inference session:

```mermaid
graph TB
    subgraph "Setup Phase"
        IMPORT["Import API<br/>from spatten_llm.enable_spatten_llm import enable_spatten_llm<br/>from spatten_llm.utils import load"]
        LOADMODEL["load(model_name_or_path)<br/>Returns: model, tokenizer"]
        ENABLE["enable_spatten_llm(model, start_size, important_size, recent_size)<br/>Returns: kv_cache"]
    end
    
    subgraph "Inference Phase"
        TOKENIZE["tokenizer(prompt)<br/>Returns: input_ids"]
        GENERATE["model(input_ids, past_key_values, use_cache=True)<br/>Returns: outputs with updated past_key_values"]
        
        subgraph "Pruning Decision"
            CHECK{"idx > 0?<br/>Skip first prompt"}
            COLLECT["Collect attn_scores<br/>from LlamaAttention modules"]
            PRUNE["kv_cache.apply_token_pruning(past_key_values, space_needed, attn_score_all)<br/>Returns: pruned past_key_values"]
        end
    end
    
    IMPORT --> LOADMODEL
    LOADMODEL --> ENABLE
    ENABLE --> TOKENIZE
    
    TOKENIZE --> CHECK
    CHECK -->|"Yes"| COLLECT
    CHECK -->|"No"| GENERATE
    COLLECT --> PRUNE
    PRUNE --> GENERATE
    GENERATE --> TOKENIZE
```

**Sources:** [run_spatten_llama.py:14-15](), [run_spatten_llama.py:60-87]()

## Parameter Configuration Guide

### Pruning Strategy Parameters

The three size parameters (`start_size`, `important_size`, `recent_size`) control the token retention strategy:

| Parameter | Typical Range | Impact |
|-----------|---------------|--------|
| `start_size` | 0-10 | Higher values preserve more prompt context but reduce cache efficiency |
| `important_size` | 50-200 | Primary knob for quality-memory tradeoff. Higher values improve accuracy but use more memory |
| `recent_size` | 50-200 | Controls temporal locality. Higher values help with coherence in long sequences |

#### Total Cache Size Formula

```
total_tokens_retained = start_size + important_size + recent_size
```

#### Configuration Examples

```mermaid
graph LR
    subgraph "Aggressive Pruning"
        AG["start_size=0<br/>important_size=50<br/>recent_size=50<br/>Total: 100 tokens"]
    end
    
    subgraph "Balanced Pruning"
        BAL["start_size=0<br/>important_size=150<br/>recent_size=150<br/>Total: 300 tokens"]
    end
    
    subgraph "Conservative Pruning"
        CONS["start_size=10<br/>important_size=300<br/>recent_size=200<br/>Total: 510 tokens"]
    end
    
    AG -.higher memory savings.-> BAL
    BAL -.higher accuracy.-> CONS
```

**Sources:** [run_spatten_llama.py:112-114](), [run_spatten_llama.py:134-136]()

## Command-Line Interface

The `run_spatten_llama.py` script provides a CLI wrapper around the API:

```bash
python run_spatten_llama.py \
    --model_name_or_path lmsys/vicuna-13b-v1.3 \
    --data_root data/ \
    --start_size 0 \
    --important_size 150 \
    --recent_size 150
```

### CLI Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name_or_path` | `str` | `"lmsys/vicuna-13b-v1.3"` | Hugging Face model identifier or path |
| `--data_root` | `str` | `"data/"` | Directory for MT-Bench dataset |
| `--start_size` | `int` | `0` | Number of initial tokens to preserve |
| `--important_size` | `int` | `150` | Number of important tokens to keep |
| `--recent_size` | `int` | `150` | Number of recent tokens to retain |
| `--pdb` | `flag` | `False` | Enable Python debugger on startup |

**Sources:** [run_spatten_llama.py:128-144]()

## Installation

Install the package from the repository root:

```bash
pip install -e .
```

This installs the `spatten_llm` package in editable mode, making all API functions importable.

**Sources:** [setup.py:1-6]()

## Type Annotations Summary

```python
from typing import Tuple, List, Dict
import torch
from torch import Tensor
from transformers import PreTrainedModel, PreTrainedTokenizer

# Core API
def enable_spatten_llm(
    model: PreTrainedModel,
    start_size: int,
    important_size: int,
    recent_size: int
) -> KVCache: ...

# Utility functions
def load(model_name_or_path: str) -> Tuple[PreTrainedModel, PreTrainedTokenizer]: ...
def download_url(url: str, output_dir: str) -> None: ...
def load_jsonl(filepath: str) -> List[Dict]: ...

# KVCache internal method
class KVCache:
    def apply_token_pruning(
        self,
        past_key_values: Tuple[Tuple[Tensor, Tensor], ...],
        space_needed: int,
        attn_score_all: List[Tensor]
    ) -> Tuple[Tuple[Tensor, Tensor], ...]: ...
```

**Sources:** [run_spatten_llama.py:14-15](), [run_spatten_llama.py:60-87](), [run_spatten_llama.py:110-115]()

---

# Page: Hardware Architecture

# Hardware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the SpAtten hardware accelerator architecture. It describes the high-level design principles, component organization, and pipeline structure of the RTL implementation. The hardware is designed to efficiently execute sparse attention computation with dynamic token pruning, head pruning, and progressive quantization for large language models.

For step-by-step instructions on running hardware simulations, see [Simulation and Testing](#5). For detailed documentation of individual components and their implementations, see [Core Components](#4.2). For understanding the software algorithms that inspired this hardware design, see [Software Guide](#3).

## Overview

The SpAtten hardware accelerator is implemented in Scala using SpinalHDL, a hardware description library that generates Verilog for simulation and synthesis. The design is centered around the `SpAttenController` class [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-790](), which orchestrates a multi-stage pipeline that processes attention computation requests.

### Design Philosophy

The hardware architecture is driven by three core principles:

1. **Memory-Centric Optimization**: Minimize DRAM bandwidth consumption through selective fetching of Key/Value tokens based on attention scores
2. **Progressive Refinement**: Use MSB-first computation with optional LSB fetching to trade computation for memory access
3. **Dynamic Adaptation**: Support runtime-determined pruning decisions through specialized TopK selection hardware

### System Configuration

The hardware is parameterized through the `SpAttenConfig` object, which controls key architectural parameters:

| Parameter | Configuration Field | Description |
|-----------|-------------------|-------------|
| Matrix Dimensions | `sizeD`, `maxNumKey` | Dimension size (typically 64) and maximum sequence length |
| Parallelism | `numMultipliers`, `numSoftMaxUnit` | Number of parallel multipliers and softmax units |
| Memory | `numBufferLines`, `numMatrixFetcherChannel` | On-chip buffer capacity and DRAM access parallelism |
| Quantization | `widthQuantValue`, `maxFusedMatrix` | Bit-width for quantized values and matrix fusion degree |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-13](), [README.md:91-96]()

## High-Level Architecture

The following diagram shows the major hardware subsystems and their relationships:

```mermaid
graph TB
    subgraph "SpAtten Hardware Accelerator"
        CTRL["SpAttenController<br/>(Main Orchestrator)"]
        
        subgraph "Memory Subsystem"
            KEYBUF["buffer_key<br/>(Key Buffer)"]
            VALBUF["buffer_val<br/>(Value Buffer)"]
            KEYMGR["keybuf_alloc_inst<br/>(BufferManager)"]
            VALMGR["valbuf_alloc_inst<br/>(BufferManager)"]
            MATFETCH["mat_fetcher_inst<br/>(MatrixFetcher)"]
        end
        
        subgraph "Computation Subsystem"
            DOTPROD["dotproduct_inst<br/>(DotProduct - Q*K)"]
            SOFTMAX["softmax_inst<br/>(Softmax)"]
            MULTVAL["multvalue_inst<br/>(MultiplyValue - Prob*V)"]
        end
        
        subgraph "Selection Subsystem"
            TOPK["topk_inst<br/>(TopK)"]
            REQUANT["requant_inst<br/>(RequantDecision)"]
        end
        
        subgraph "External Interface"
            DRAMBUS["io.bus<br/>(AXI4 Read Channels)"]
            REQ["io.req<br/>(Request Stream)"]
            RESP["io.resp<br/>(Response Stream)"]
        end
    end
    
    REQ --> CTRL
    CTRL --> RESP
    
    CTRL --> KEYMGR
    CTRL --> VALMGR
    CTRL --> KEYBUF
    CTRL --> VALBUF
    CTRL --> MATFETCH
    CTRL --> DOTPROD
    CTRL --> SOFTMAX
    CTRL --> MULTVAL
    CTRL --> TOPK
    CTRL --> REQUANT
    
    MATFETCH --> DRAMBUS
    
    KEYMGR --> KEYBUF
    VALMGR --> VALBUF
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-48](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353-789]()

## Component Organization

### Hierarchical Structure

The SpAtten hardware follows a hierarchical component organization. The `SpAttenController` instantiates and coordinates specialized functional units:

```mermaid
graph TD
    SPATTEN["SpAttenController"]
    
    BUFMGR_K["keybuf_alloc_inst<br/>(BufferManager)"]
    BUFMGR_V["valbuf_alloc_inst<br/>(BufferManager)"]
    BUF_K["buffer_key<br/>(Buffer)"]
    BUF_V["buffer_val<br/>(Buffer)"]
    
    MATFETCH["mat_fetcher_inst<br/>(MatrixFetcher)"]
    DOTPROD["dotproduct_inst<br/>(DotProduct)"]
    MULTVAL["multvalue_inst<br/>(MultiplyValue)"]
    SOFTMAX["softmax_inst<br/>(Softmax)"]
    TOPK["topk_inst<br/>(TopK)"]
    REQUANT["requant_inst<br/>(RequantDecision)"]
    
    SCOREBUF["score_buf<br/>(MultiPortRAMFactory)"]
    
    SPATTEN --> BUFMGR_K
    SPATTEN --> BUFMGR_V
    SPATTEN --> BUF_K
    SPATTEN --> BUF_V
    SPATTEN --> MATFETCH
    SPATTEN --> DOTPROD
    SPATTEN --> MULTVAL
    SPATTEN --> SOFTMAX
    SPATTEN --> TOPK
    SPATTEN --> REQUANT
    SPATTEN --> SCOREBUF
```

**Component Instantiation Locations**:
- `keybuf_alloc_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45]()
- `mat_fetcher_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46]()
- `buffer_key`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:197]()
- `buffer_val`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:655]()
- `dotproduct_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353]()
- `softmax_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:371]()
- `requant_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:386]()
- `topk_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]()
- `multvalue_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:765]()

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45-46](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:197](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353-765]()

### Stage-Based Pipeline

The controller organizes computation into stages using the `Stage` abstraction. Each stage represents a pipeline stage with defined input/output streams:

| Stage Class | Purpose | Key Component |
|------------|---------|---------------|
| `stageAllocKeyBuffer` | Allocate buffer space for incoming keys | `keybuf_alloc_inst` |
| `stageRequantizeOrRelease` | Handle requantization requests or release buffers | Request FIFO |
| `stagePrepareWriteKeyBuffer` | Configure buffer write operations | `buffer_key` write ports |
| `stagePrepareReadKeyBuffer` | Configure buffer read operations | `buffer_key` read port |
| `stageDotProduct` | Compute Q*K attention scores | `dotproduct_inst` |
| `stageSoftmax` | Normalize attention scores | `softmax_inst` |
| `stageRequantDecision` | Decide if LSB fetching needed | `requant_inst` |
| `stageRequantBuffer` | Buffer requests during requantization | Request FIFO |
| `stageRebatch` | Adjust batching for value processing | Part ID counter |
| `stageTopK` | Select top-K tokens/heads | `topk_inst` |
| `stageAllocValBuffer` | Allocate buffer space for values | `valbuf_alloc_inst` |
| `stagePrepareWriteValBuffer` | Configure value buffer writes | `buffer_val` write ports |
| `stageFetchValMat` | Fetch value matrix from DRAM | `mat_fetcher_inst` |
| `stagePrepareReadValBuffer` | Configure value buffer reads | `buffer_val` read port |
| `stageMultiplyValue` | Compute final attention output | `multvalue_inst` |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-129](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:140-175](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:245-786]()

## Pipeline Data Flow

The following diagram illustrates the complete data flow through the SpAtten pipeline, showing how a request transforms through each stage:

```mermaid
graph TB
    START["io.req<br/>(SpAttenRequest)"]
    
    ALLOC_KEY["stageAllocKeyBuffer<br/>Allocate Key Buffer Space"]
    REQUANT_OR_REL["stageRequantizeOrRelease<br/>Handle Requantization Loop"]
    
    FORK1["StreamFork(4)"]
    
    PREP_WRITE_KEY["stagePrepareWriteKeyBuffer<br/>Configure Write Ports"]
    FETCH_KEY["areaFetchKeyMat<br/>Fetch Keys from DRAM"]
    PREP_READ_KEY["stagePrepareReadKeyBuffer<br/>Configure Read Port"]
    DOTPROD_STAGE["stageDotProduct<br/>Compute Q*K Scores"]
    
    SOFTMAX_STAGE["stageSoftmax<br/>Normalize Scores"]
    REQUANT_DEC["stageRequantDecision<br/>Check Confidence"]
    REQUANT_BUF["stageRequantBuffer<br/>Buffer During Requant"]
    REBATCH["stageRebatch<br/>Adjust Batching"]
    
    RELOAD_IDX["areaReloadIndexes<br/>Restore Token Indices"]
    ADJ_LEN["stageAdjustFragmentLen<br/>Adjust Fragment Length"]
    TOPK_STAGE["stageTopK<br/>Select Top-K Tokens"]
    
    ALLOC_VAL["stageAllocValBuffer<br/>Allocate Value Buffer"]
    FORK2["StreamFork(4)"]
    
    PREP_WRITE_VAL["stagePrepareWriteValBuffer<br/>Configure Write Ports"]
    FETCH_VAL["stageFetchValMat<br/>Fetch Values from DRAM"]
    PREP_READ_VAL["stagePrepareReadValBuffer<br/>Configure Read Port"]
    MULTVAL_STAGE["stageMultiplyValue<br/>Compute Prob*V"]
    
    END["io.resp<br/>(SpAttenResponse)"]
    
    START --> ALLOC_KEY
    ALLOC_KEY --> REQUANT_OR_REL
    REQUANT_OR_REL --> FORK1
    
    FORK1 --> PREP_WRITE_KEY
    FORK1 --> FETCH_KEY
    FORK1 --> PREP_READ_KEY
    FORK1 --> DOTPROD_STAGE
    
    FETCH_KEY -.Write.-> PREP_WRITE_KEY
    PREP_READ_KEY -.Read.-> DOTPROD_STAGE
    
    DOTPROD_STAGE --> SOFTMAX_STAGE
    SOFTMAX_STAGE --> REQUANT_DEC
    
    REQUANT_DEC -.Requant Needed.-> REQUANT_OR_REL
    
    REQUANT_DEC --> REQUANT_BUF
    REQUANT_BUF --> REBATCH
    REBATCH --> RELOAD_IDX
    RELOAD_IDX --> ADJ_LEN
    ADJ_LEN --> TOPK_STAGE
    
    TOPK_STAGE --> ALLOC_VAL
    ALLOC_VAL --> FORK2
    
    FORK2 --> PREP_WRITE_VAL
    FORK2 --> FETCH_VAL
    FORK2 --> PREP_READ_VAL
    FORK2 --> MULTVAL_STAGE
    
    FETCH_VAL -.Write.-> PREP_WRITE_VAL
    PREP_READ_VAL -.Read.-> MULTVAL_STAGE
    
    MULTVAL_STAGE --> END
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-789](), [README.md:91-102]()

## Request and Response Format

### Input Request Structure

The hardware receives requests through the `io.req` stream interface. Each request is wrapped in a `Fragment` to support transaction boundaries:

**`SpAttenRequest` Bundle** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:16]():
- `query`: Query vector (Q) for attention computation
- `metadata`: `SpAttenRequestMetadata` containing:
  - `key_base_addr`, `val_base_addr`: DRAM addresses for Key and Value matrices
  - `key_requant_base_addr`: DRAM address for LSB bits of keys (progressive quantization)
  - `key_fetch_num`, `val_fetch_num`: Number of tokens to fetch
  - `size_d`: Dimension size (head dimension)
  - `profile_key`, `profile_val`: Quantization profiles (`QuantProfile` with `bit_count` and `fused_mat`)
  - `thres_requantize`: Confidence threshold for requantization decision
  - `topk_latency`: Latency parameter for TopK operation

The `Fragment` wrapper includes a `last` signal to indicate the final fragment of a multi-part request.

### Output Response Structure

The hardware produces results through the `io.resp` stream interface:

**`SpAttenResponse` Bundle** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:17]():
- `results`: Computed attention output vector (weighted sum of Values)
- `metadata`: Echo back of request metadata for tracking

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:14-18]()

## Key Architectural Features

### 1. Dynamic Buffer Management

The hardware uses two separate buffer managers (`BufferManager`) for Key and Value storage. These managers implement dynamic allocation and deallocation:

- **Allocation**: When a request arrives, the manager allocates contiguous buffer lines
- **Release**: After computation completes, buffer space is freed for reuse
- **Batching**: Multiple requests can be in-flight, with `batch_id` preventing conflicts

The `BufferManager` configuration [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45]():
```scala
new BufferManager(
    BufferManager.Config(numBufferLines, 16),  // Total lines, max in-flight allocations
    Fragment(SpAttenRequest(config)),          // Context type
    NoData                                      // No additional metadata
)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:621]()

### 2. Score Buffer for Index Tracking

The `score_buf` is a multi-port RAM that stores token indices after matrix fetching [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:20-33]():

```scala
case class ScoreBufferLine() extends Bundle {
    val indexes   = Vec(UInt(log2Up(maxNumKey) bits), numMatrixFetcherChannel)
    val num_index = UInt(log2Up(numMatrixFetcherChannel + 1) bits)
}
val score_buf = new MultiPortRAMFactory(ScoreBufferLine(), numBufferLines)
```

This buffer solves a critical problem: after fetching pruned tokens from DRAM, the hardware needs to remember which token indices were fetched to properly associate attention scores with value vectors during the TopK selection phase.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:20-33](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:526-559]()

### 3. Progressive Quantization Loop

The hardware implements a feedback loop for progressive quantization [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:137-175]():

1. Initially fetch only MSBs of keys (high bits) [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:303]()
2. Compute Q*K with MSBs only
3. `RequantDecision` checks if confidence exceeds threshold [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406]()
4. If confidence is low, fetch LSBs (low bits) and recompute
5. Requantization requests have `is_requantize` flag set to `True`

The requantization profile uses only 4 bits [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39]():
```scala
val requantBitCount = 4
val requant_profile = QuantProfile(config)
requant_profile.bit_count := requantBitCount
requant_profile.fused_mat := 1
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:137-175](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406](), [README.md:21]()

### 4. Matrix Fusion for Bandwidth Efficiency

The hardware supports "fused matrix" mode where multiple lower-bit-width matrices are fetched in parallel using multiple buffer write ports [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:219-236]():

```scala
when (getProfile(from.req.metadata).fused_mat =/= 1) {
    to.start_addr := (from.buf_addr + numLines(from.req.metadata) * portId).resized
    to.addr_inc   := 1
    to.size       := numLines(from.req.metadata).resized
}
```

This allows the hardware to fetch, for example, two 4-bit matrices in parallel instead of one 8-bit matrix, improving DRAM bandwidth utilization.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:201-242]()

### 5. Stream-Based Data Flow

The entire pipeline uses SpinalHDL's `Stream` abstraction for data flow control. Key stream operations include:

- **Fork**: `StreamFork` splits a stream into multiple consumers [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199]()
- **Arbiter**: `StreamArbiterFactory` merges multiple streams with priority [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147]()
- **Demux**: `StreamDemux` routes stream to different paths [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:151-155]()
- **Join**: `StreamJoin` synchronizes multiple streams [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:767]()
- **Transform**: `.translateInto()` converts stream payload types [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:85-92]()

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:85-92](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:151-155](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199]()

## Memory Interface

The hardware interfaces with external DRAM through multiple AXI4 read-only channels:

```scala
val io = new Bundle {
    val bus  = Vec(master(Axi4ReadOnly(dramBusConfig)), numMatrixFetcherChannel)
    val req  = slave Stream(Fragment(SpAttenRequest(config)))
    val resp = master Stream(SpAttenResponse(config))
}
```

The `MatrixFetcher` component [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46]() manages all DRAM accesses:
- Converts token indices to DRAM addresses
- Handles bit-width conversion (fetching only MSBs or full precision)
- Issues parallel requests across multiple AXI4 channels
- Interfaces with Ramulator2 memory simulator via DPI for cycle-accurate timing

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:14-18](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46-47](), [README.md:79-89]()

## Configuration Modes

### TopK Engine Selection

The hardware supports two TopK implementations [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]():

1. **Production Mode** (`useDummyTopK = false`): Uses full `TopK` with `QuickSelect` algorithm
2. **Dummy Mode** (`useDummyTopK = true`): Uses `TopKDummy` with configurable latency for testing

The dummy mode allows fast functional verification without the complexity of the full selection algorithm.

### Softmax Implementation

The current implementation uses a passthrough Softmax [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:371]() due to Verilator limitations with floating-point IP. The module interface is preserved for future implementation with proper normalization.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:368-381](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]()

## Summary

The SpAtten hardware architecture implements a sophisticated multi-stage pipeline optimized for sparse attention computation in LLMs. Key innovations include:

1. **Dynamic memory management** with separate Key/Value buffer managers
2. **Progressive quantization** with confidence-based LSB fetching
3. **Hardware TopK selection** for dynamic token pruning
4. **Matrix fusion** for bandwidth-efficient quantized operations
5. **Stream-based composition** for clean pipeline structure

The architecture is fully parameterized through `SpAttenConfig`, allowing exploration of different design points for various model sizes and hardware constraints. All components are described in Scala using SpinalHDL, generating synthesizable Verilog with cycle-accurate simulation through Verilator and Ramulator2.

For details on individual components, see [Core Components](#4.2). For information on the pipeline stages and data flow, see [Pipeline Overview](#4.1). For memory system details, see [Memory System](#4.3).

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:1-790](), [README.md:57-102]()

---

# Page: Pipeline Overview

# Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

This document describes the multi-stage hardware pipeline architecture of the SpAtten accelerator. The pipeline orchestrates the complete attention computation from receiving a request containing a query vector to outputting the final attention result. The pipeline implements progressive quantization, dynamic token selection via TopK, and efficient buffer management to minimize DRAM traffic.

For details on individual hardware components (TopK engine, matrix fetcher, compute units), see [Core Components](#4.2). For information on the buffer allocation strategy, see [Buffer Management](#4.2.5). For the progressive quantization mechanism, see [Progressive Quantization](#4.4).

## High-Level Pipeline Architecture

The SpAtten hardware pipeline consists of 16 named stages orchestrated by the `SpAttenController`. Each stage performs a specific function in the attention computation, with data flowing through SpinalHDL `Stream` interfaces that provide automatic flow control and backpressure handling.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-18](), [README.md:91-96]()

### Pipeline Stage Overview

```mermaid
graph TD
    REQ["io.req<br/>SpAttenRequest Stream"]
    
    S1["StageAllocKeyBuffer<br/>Allocate buffer space"]
    S2["StageRequantizeOrRelease<br/>Handle requantization"]
    S3["StagePrepareWriteKeyBuffer<br/>Configure buffer writes"]
    S4["areaFetchKeyMat<br/>Fetch key matrix from DRAM"]
    S5["StagePrepareReadKeyBuffer<br/>Configure buffer reads"]
    S6["StageDotProduct<br/>Compute Q*K scores"]
    S7["StageSoftmax<br/>Normalize scores"]
    S8["StageRequantDecision<br/>Check confidence"]
    S9["StageRequantBuffer<br/>Buffer during requant"]
    S10["StageRebatch<br/>Adjust part_id"]
    S11["StageTopK<br/>Select top-k tokens"]
    S12["StageAllocValBuffer<br/>Allocate buffer space"]
    S13["StagePrepareWriteValBuffer<br/>Configure buffer writes"]
    S14["StageFetchValMat<br/>Fetch value matrix"]
    S15["StagePrepareReadValBuffer<br/>Configure buffer reads"]
    S16["StageMultiplyValue<br/>Compute Prob*V"]
    
    RESP["io.resp<br/>SpAttenResponse Stream"]
    
    REQ --> S1
    S1 --> S2
    S2 --> S3
    S2 --> S4
    S2 --> S5
    S2 --> S6
    S6 --> S7
    S7 --> S8
    S8 -.Requantize Feedback.-> S2
    S8 --> S9
    S9 --> S10
    S10 --> S11
    S11 --> S12
    S12 --> S13
    S12 --> S14
    S12 --> S15
    S12 --> S16
    S16 --> RESP
    
    style S8 stroke-width:3px
    style S11 stroke-width:3px
```

The diagram shows the primary data flow through the pipeline. Note the critical feedback path from `StageRequantDecision` back to `StageRequantizeOrRelease`, which implements progressive quantization by re-fetching matrices with higher precision when confidence is low.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-787]()

## Pipeline Stages in Detail

### Stage 1: Key Buffer Allocation (StageAllocKeyBuffer)

**Purpose:** Allocate buffer lines for storing the key matrix using the `BufferManager`.

**Inputs:** `io.req` - Stream of `Fragment(SpAttenRequest)`

**Outputs:** Stream of `RequestEx` with allocated buffer address and handle

The stage computes the number of buffer lines needed based on `key_fetch_num`, `size_d`, and the quantization profile's `fused_mat` parameter. For the first fragment in a batch (`isFirst`), it requests buffer allocation; subsequent fragments in the same batch reuse the previously allocated address.

The stage maintains a `batch_id` counter that increments when a complete batch finishes, and a `part_id` counter for tracking sub-parts when `fused_mat > 1`.

**Key Logic:**
- Buffer size calculation: `(keymatNumLines(metadata) * metadata.profile_key.fused_mat).resized` [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:87]()
- Only allocates on first fragment: `when (input.isFirst)` [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:86]()
- Tracks batch progression via counters [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:96-109]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-129]()

### Stage 2: Requantization or Release (StageRequantizeOrRelease)

**Purpose:** Manage requantization feedback loop and buffer deallocation.

**Inputs:** 
- New requests from `StageAllocKeyBuffer`
- Requantization requests from `requantize_report` stream
- Buffer release decisions from downstream

**Outputs:** Stream of `RequestEx` to continue processing

This stage implements a 16-deep FIFO (`req_fifo`) to queue requests while requantization decisions are pending. When `requantize_report.need_requantize` is true, the request is re-injected into the pipeline with `is_requantize = True`. Otherwise, if it's the last fragment in a batch, the buffer is released via `keybuf_alloc_inst.io.release_req`.

The stage uses a `StreamArbiterFactory.lowerFirst` arbiter to prioritize requantization requests over new requests, ensuring low latency for the feedback path.

**Key Logic:**
- FIFO halts when less than half full to ensure requantize requests can always be written [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:144]()
- Demux on `need_requantize` flag [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:151-155]()
- Re-inject requantize requests with modified flag [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:164-167]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:140-175]()

### Stage 3-4: Key Matrix Fetch Pipeline

**Stages:** `StagePrepareWriteKeyBuffer` and `areaFetchKeyMat`

The input stream is forked 4 ways at [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199]() to enable concurrent operations. Fork(0) and Fork(1) handle buffer write preparation and matrix fetching.

#### StagePrepareWriteKeyBuffer (Fork 0)

Configures write requests for all buffer write ports (`maxFusedMatrix` ports). For requantization, it writes only the LSBs by setting an appropriate bit mask. The write address calculation differs based on whether `fused_mat > 1` (batch mode) or `fused_mat == 1` (sequential mode).

**Key Logic:**
- Different addressing modes for fused vs. non-fused [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:214-228]()
- Bit mask for requantization writes only LSBs [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:230-232]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:245-250]()

#### areaFetchKeyMat (Fork 1)

Reads pruned key indexes from `score_buf` (a multi-port RAM initialized with shuffled indexes) and generates fetch requests to `MatrixFetcher`. The stage serializes the request into fragments containing `numMatrixFetcherChannel` addresses per fragment.

The fetched data is then written to the key buffer via `buffer_key.io.write_data` ports.

**Key Logic:**
- Deserialize into fragments with `numMatrixFetcherChannel` addresses [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:273-280]()
- Read indexes from score buffer [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:290]()
- Generate addresses: `index * key_vector_size + base_addr` [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:301]()
- Select between normal and requantization profiles [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:296-298]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:269-318]()

### Stage 5-6: Key Matrix Read and Dot Product

#### StagePrepareReadKeyBuffer (Fork 2)

Configures read requests from the key buffer. The read address is computed based on `buf_addr`, `part_id`, and `fused_mat` settings.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:340-344]()

#### StageDotProduct (Fork 3)

Reads key matrix data from `buffer_key.io.read_data(0)` and computes attention scores using the `DotProduct` component. The dot product is computed between the query vector (`input.req.query`) and each key vector from the buffer.

The stage synchronizes the input request with buffer data, asserting that `input.ready` only when `input_buffer.fire && input_buffer.last`.

**Key Logic:**
- Synchronize request and buffer data [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:351]()
- Pass query and key to DotProduct unit [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:355-363]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:347-366]()

### Stage 7-8: Softmax and Requantization Decision

#### StageSoftmax

Currently a passthrough stage that forwards attention scores to the `Softmax` component. The actual softmax computation is implemented as a dummy operation in this version due to floating-point IP limitations in Verilator.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:368-381]()

#### StageRequantDecision

Feeds attention scores to the `RequantDecision` component, which evaluates whether the confidence of the current computation (using MSBs only) is sufficient. If the maximum attention score is below `thres_requantize`, the stage signals that requantization is needed.

The output is forked: one path sends the requantization report back to `StageRequantizeOrRelease`, and the other path continues to the next stage.

**Key Logic:**
- Fork response for requantization feedback [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:395]()
- Generate requantization report only for non-tail fragments and non-requantized requests [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:399-403]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406]()

### Stage 9-10: Requantization Buffer and Rebatch

#### StageRequantBuffer

Manages a large FIFO (`sizeRequantBuffer = numBufferLines * 16`) to buffer requests that arrive while earlier requests are being requantized. This prevents head-of-line blocking when one request needs requantization.

The stage maintains two counters:
- `need_requant_counter`: Tracks how many requests ahead need requantization
- `finish_requant_counter`: Tracks how many requantizations have completed

A buffered request can only proceed when all requantizations it depends on have completed: `requant_fifo.io.pop.haltWhen(requant_fifo.io.pop.num_requant_before_this > finish_requant_counter)`.

**Key Logic:**
- Large buffer to prevent blocking [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:413-420]()
- Track requantization dependencies [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:422-426]()
- Conditional halt based on completion [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:450]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:409-462]()

#### StageRebatch

Adjusts the `part_id` field to prepare for value matrix processing, which may have a different `fused_mat` setting than the key matrix. In BERT mode (both `fused_mat == 1`), the batch info is preserved. Otherwise, it's recalculated based on `profile_val.fused_mat`.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:472-507]()

### Stage 11: TopK Selection

The core pruning stage that selects the top-k important tokens based on attention scores. Before entering the TopK engine, the stage reloads index information from `score_buf` (which was lost during the matrix fetcher stage).

#### areaReloadIndexes

Reconstructs the mapping between attention scores and token indexes by reading from `score_buf` synchronously with the score stream.

**Key Logic:**
- Counter for tracking position in score buffer [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:529-542]()
- Reconstruct score-index pairs [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:546-558]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:526-559]()

#### StageAdjustFragmentLen

Adjusts the fragment length (`to.fragment.len`) to handle the case where `key_fetch_num` is not a multiple of `numSoftMaxUnit`. It throws away excess scores and marks the adjusted fragment as the last one.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:561-585]()

#### StageTopK

Instantiates either `TopK` or `TopKDummy` based on `useDummyTopK` flag [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523](). The stage includes a bypass path for cases where `val_fetch_num >= key_fetch_num` (no pruning needed).

The stage tracks the number of in-flight transactions to ensure proper ordering when mixing bypassed and TopK-processed requests.

**Key Logic:**
- Bypass condition check [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:591]()
- In-flight transaction tracking [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:601-605]()
- Arbiter for bypass and TopK paths [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:610-612]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:588-613]()

### Stage 12-14: Value Buffer Pipeline

The value buffer pipeline mirrors the key buffer pipeline with similar stages for allocation, write preparation, fetching, and read preparation.

#### StageAllocValBuffer

Allocates buffer space for value matrices. Unlike key buffers, value buffers are released immediately after use via the `valbuf_release_request` stream generated in `StageMultiplyValue`.

**Key Logic:**
- Allocate only on first fragment with `part_id == 0` [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:624-627]()
- Reuse address for subsequent parts [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:637-646]()
- Immediate release on last fragment [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:648-651]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:617-652]()

#### StagePrepareWriteValBuffer and StageFetchValMat

These stages are analogous to their key buffer counterparts, but operate on value matrices. `StageFetchValMat` includes a "slowdown" mechanism to convert from `numSoftMaxUnit`-wide streams to `numMatrixFetcherChannel`-wide fetch requests.

**Key Logic (StageFetchValMat):**
- Slowdown buffer accumulates indexes [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:672-711]()
- Calculate value vector addresses from pruned indexes [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:713-726]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:657-736]()

### Stage 15-16: Value Read and Multiply

#### StagePrepareReadValBuffer

Prepares read operations from the value buffer, similar to key buffer reads.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:738-747]()

#### StageMultiplyValue

The final computation stage that multiplies attention probabilities with value vectors using the `MultiplyValue` component. The stage synchronizes the pruned attention scores (from TopK output) with value matrix data read from the buffer.

The output is forked:
- Fork 1: Generates value buffer release requests
- Fork 2: Produces the final `SpAttenResponse` with attention results

**Key Logic:**
- Synchronize scores and values [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:767-773]()
- Queue input to handle timing [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:750]()
- Generate response [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:781-784]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:749-785]()

## Data Structures and Context

### RequestEx Bundle

The pipeline stages communicate via the `RequestEx` bundle, which extends the original `SpAttenRequest` with pipeline-specific metadata:

```scala
case class RequestEx() extends Bundle {
    val req               = SpAttenRequest(config)
    val is_last_in_batch  = Bool
    val is_requantize     = Bool
    val buf_addr          = genBufAddr()
    val alloc_handle      = cloneOf(keybuf_alloc_inst.io.alloc_handle)
    val batch_id          = genBatchId()
    val part_id           = genPartId()
}
```

**Fields:**
- `req`: Original request with query vector, metadata, and addresses
- `is_last_in_batch`: Indicates when to release buffers
- `is_requantize`: Marks requantization passes (uses LSBs, different profile)
- `buf_addr`: Allocated buffer starting address
- `alloc_handle`: Handle for buffer deallocation
- `batch_id`: Unique ID for buffer tag matching (range: 0 to `numBufferLines`)
- `part_id`: Sub-batch index when `fused_mat > 1`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:66-74]()

### Buffer Tag System

Both key and value buffers use a tagging system to match reads with writes across pipeline stages:

```scala
case class BufferTag() extends Bundle {
    val batch_id      = genBatchId()
    val is_requantize = Bool
}
```

Tags are attached during buffer write preparation and verified during reads. The comparison function `(x: BufferTag, y: BufferTag) => x === y` for key buffers and `x.batch_id === y.batch_id` for value buffers ensures correct data association.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:177-196](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:655]()

## Stream Fork and Arbiter Patterns

The pipeline makes extensive use of SpinalHDL stream utilities:

### Fork Patterns

**4-way Fork (Key Buffer Operations):**
```
output_alloc_key_forked = StreamFork(stageRequantizeOrRelease.output, 4)
  ├─ Fork(0) → StagePrepareWriteKeyBuffer
  ├─ Fork(1) → areaFetchKeyMat
  ├─ Fork(2) → StagePrepareReadKeyBuffer
  └─ Fork(3) → StageDotProduct
```

This enables concurrent buffer write preparation, matrix fetching, buffer read preparation, and computation.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199]()

### Arbiter Patterns

**Priority Arbiter (Requantization vs. New Requests):**
```scala
StreamArbiterFactory.lowerFirst.transactionLock.onArgs(input_requantize, input_new)
```

Lower indices have higher priority, so `input_requantize` (index 0) is always serviced before `input_new` (index 1), minimizing requantization latency.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147]()

## Pipeline Flow Diagram with Code Entities

```mermaid
graph TB
    subgraph Input["Input Interface"]
        REQ["io.req<br/>Fragment(SpAttenRequest)"]
    end
    
    subgraph KeyPath["Key Matrix Path"]
        BM_KEY["keybuf_alloc_inst<br/>BufferManager"]
        BUF_KEY["buffer_key<br/>Buffer[SInt, BufferTag]"]
        MF_KEY["mat_fetcher_inst<br/>MatrixFetcher"]
        DP["dotproduct_inst<br/>DotProduct"]
    end
    
    subgraph Decision["Progressive Quantization"]
        SM["softmax_inst<br/>Softmax"]
        RD["requant_inst<br/>RequantDecision"]
        REQ_REPORT["requantize_report<br/>Stream[RequantizeReport]"]
        REQ_FIFO["req_fifo<br/>StreamFifo depth=16"]
    end
    
    subgraph Selection["Token Selection"]
        SCORE_BUF["score_buf<br/>MultiPortRAMFactory"]
        TK["topk_inst<br/>TopK/TopKDummy"]
    end
    
    subgraph ValuePath["Value Matrix Path"]
        BM_VAL["valbuf_alloc_inst<br/>BufferManager"]
        BUF_VAL["buffer_val<br/>Buffer[SInt, BufferTag]"]
        MF_VAL["mat_fetcher_inst<br/>MatrixFetcher"]
        MV["multvalue_inst<br/>MultiplyValue"]
    end
    
    subgraph Output["Output Interface"]
        RESP["io.resp<br/>SpAttenResponse"]
    end
    
    REQ --> BM_KEY
    BM_KEY --> REQ_FIFO
    REQ_FIFO --> MF_KEY
    MF_KEY --> BUF_KEY
    BUF_KEY --> DP
    DP --> SM
    SM --> RD
    
    RD --> REQ_REPORT
    REQ_REPORT -.Feedback.-> REQ_FIFO
    
    RD --> SCORE_BUF
    SCORE_BUF --> TK
    
    TK --> BM_VAL
    BM_VAL --> MF_VAL
    MF_VAL --> BUF_VAL
    BUF_VAL --> MV
    
    MV --> RESP
    MV -.Release.-> BM_VAL
    
    style RD stroke-width:3px
    style TK stroke-width:3px
```

This diagram shows the major component instances and their interconnections in the `SpAttenController`. Note how `mat_fetcher_inst` is shared between key and value paths via `StageMatFetcherManager`'s arbiter.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45-47](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:197](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:371](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:386](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:655](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:765]()

## Timing and Latency Considerations

### Pipeline Depth

The pipeline has approximately 16 named stages, but the actual latency depends on:
- Number of key vectors to process (`key_fetch_num`)
- Whether requantization is triggered
- TopK computation latency (configurable via `topk_latency` in metadata)
- DRAM access latency modeled by Ramulator2

### Backpressure and Flow Control

SpinalHDL's `Stream` abstraction provides automatic backpressure through the `valid`/`ready` handshake. Key throttling points:
- `StageRequantizeOrRelease`: Halts when FIFO is more than half full
- `StageRequantBuffer`: Large FIFO prevents head-of-line blocking
- Buffer write/read ports: Can stall if buffer banks are busy

### Concurrent Request Processing

The pipeline supports multiple in-flight requests at different stages. The `batch_id` and `part_id` system ensures correct data association even when requests overtake each other (e.g., a bypassed TopK request may complete before an earlier TopK computation).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:601-605]()

## Configuration Parameters

Key parameters affecting the pipeline behavior (from `SpAttenConfig`):

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `numBufferLines` | Number of buffer lines for key/value storage | 128 |
| `numMatrixFetcherChannel` | Parallel fetch channels | 8 |
| `numMultipliers` | Width of compute arrays (also buffer line size) | 64 |
| `numSoftMaxUnit` | Number of parallel softmax/TopK lanes | 4 |
| `maxFusedMatrix` | Maximum fused batches for quantization | 2 |
| `maxBatchSize` | Maximum part_id range | 16 |
| `maxNumKey` | Maximum key sequence length | 2048 |
| `sizeD` | Embedding dimension | 64 |
| `useDummyTopK` | Use dummy TopK for testing | false |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:12](), [README.md:91-101]()

## Summary

The SpAtten pipeline implements a sophisticated streaming architecture that:

1. **Progressively quantizes** via MSB-first computation with LSB refinement
2. **Dynamically prunes** tokens using TopK selection on attention scores  
3. **Manages buffers** efficiently with separate allocation for key and value matrices
4. **Minimizes DRAM traffic** by only fetching selected key-value pairs
5. **Handles feedback** through the requantization loop without stalling the pipeline
6. **Processes concurrently** by leveraging stream-based flow control and buffer tagging

The pipeline is parameterized through `SpAttenConfig` and can be adapted to different model sizes and hardware configurations.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:1-790](), [README.md:91-101]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

This page provides an overview of the main hardware components that comprise the SpAtten accelerator. It describes the component hierarchy, data flow relationships, and functional categories. For detailed documentation of specific components, see:

- [SpAttenController](#4.2.1) - Main pipeline orchestrator
- [TopK Engine](#4.2.2) - Token and head selection
- [Matrix Fetcher](#4.2.3) - DRAM interface
- [Compute Units](#4.2.4) - Arithmetic units
- [Buffer Management](#4.2.5) - Memory allocation

For the overall pipeline architecture, see [Pipeline Overview](#4.1).

**Sources:** [README.md:96-102]()

## Component Overview

The SpAtten hardware accelerator is implemented as a collection of specialized components orchestrated by `SpAttenController`. Components are organized into five functional categories:

| Category | Components | Purpose |
|----------|-----------|---------|
| **Pipeline Orchestration** | `SpAttenController` | Coordinates all pipeline stages and component interactions |
| **Memory Management** | `Buffer`, `BufferManager`, `MultiBankRAM` | Manages on-chip storage for keys and values |
| **Compute Units** | `DotProduct`, `MultiplyValue`, `BMR`, `Softmax` | Performs attention arithmetic operations |
| **Selection & Pruning** | `TopK`, `QuickSelect`, `RequantDecision` | Implements cascade pruning and progressive quantization |
| **Data Movement** | `MatrixFetcher`, `AXIDataLoader` | Handles DRAM access and data alignment |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-48]()

## Component Hierarchy

The following diagram shows the instantiation hierarchy of SpAtten components. `SpAttenController` instantiates the primary components, which in turn instantiate sub-components.

```mermaid
graph TD
    SpAttenController["SpAttenController"]
    
    subgraph "Memory Management Layer"
        BufferManager_K["BufferManager<br/>(Key Allocator)"]
        BufferManager_V["BufferManager<br/>(Value Allocator)"]
        Buffer_K["Buffer<br/>(Key Storage)"]
        Buffer_V["Buffer<br/>(Value Storage)"]
        MultiBankRAM["MultiBankRAM"]
    end
    
    subgraph "Compute Layer"
        DotProduct["DotProduct"]
        MultiplyValue["MultiplyValue"]
        BMR1["BMR<br/>(in DotProduct)"]
        BMR2["BMR<br/>(in MultiplyValue)"]
        Softmax["Softmax"]
    end
    
    subgraph "Selection Layer"
        TopK["TopK"]
        QuickSelect["QuickSelect"]
        RequantDecision["RequantDecision"]
    end
    
    subgraph "Data Movement Layer"
        MatrixFetcher["MatrixFetcher"]
        AXIDataLoader["AXIDataLoader"]
    end
    
    SpAttenController --> BufferManager_K
    SpAttenController --> BufferManager_V
    SpAttenController --> Buffer_K
    SpAttenController --> Buffer_V
    SpAttenController --> DotProduct
    SpAttenController --> MultiplyValue
    SpAttenController --> Softmax
    SpAttenController --> TopK
    SpAttenController --> RequantDecision
    SpAttenController --> MatrixFetcher
    
    Buffer_K --> MultiBankRAM
    Buffer_V --> MultiBankRAM
    
    DotProduct --> BMR1
    MultiplyValue --> BMR2
    
    TopK --> QuickSelect
    
    MatrixFetcher --> AXIDataLoader
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45-48](), [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala](), [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala]()

## Data Flow Between Components

The following diagram illustrates how data flows through the core components during attention computation. Each arrow represents a SpinalHDL `Stream` connection carrying data between components.

```mermaid
graph LR
    Request["SpAttenRequest<br/>(io.req)"]
    
    subgraph "Stage 1: Key Buffer Allocation"
        BufMgr_K["BufferManager<br/>(keybuf_alloc_inst)"]
    end
    
    subgraph "Stage 2: Key Matrix Loading"
        MatFetch1["MatrixFetcher<br/>(mat_fetcher_inst)"]
        BufK_Write["Buffer.write_data<br/>(buffer_key)"]
    end
    
    subgraph "Stage 3: Q*K Computation"
        BufK_Read["Buffer.read_data<br/>(buffer_key)"]
        DP["DotProduct<br/>(dotproduct_inst)"]
    end
    
    subgraph "Stage 4: Normalization & Decision"
        SM["Softmax<br/>(softmax_inst)"]
        RQ["RequantDecision<br/>(requant_inst)"]
    end
    
    subgraph "Stage 5: Token Selection"
        TK["TopK<br/>(topk_inst)"]
    end
    
    subgraph "Stage 6: Value Buffer Allocation"
        BufMgr_V["BufferManager<br/>(valbuf_alloc_inst)"]
    end
    
    subgraph "Stage 7: Value Matrix Loading"
        MatFetch2["MatrixFetcher<br/>(mat_fetcher_inst)"]
        BufV_Write["Buffer.write_data<br/>(buffer_val)"]
    end
    
    subgraph "Stage 8: Attention Output"
        BufV_Read["Buffer.read_data<br/>(buffer_val)"]
        MV["MultiplyValue<br/>(multvalue_inst)"]
    end
    
    Response["SpAttenResponse<br/>(io.resp)"]
    
    Request --> BufMgr_K
    BufMgr_K --> MatFetch1
    MatFetch1 --> BufK_Write
    BufK_Write --> BufK_Read
    BufK_Read --> DP
    DP --> SM
    SM --> RQ
    RQ --> TK
    TK --> BufMgr_V
    BufMgr_V --> MatFetch2
    MatFetch2 --> BufV_Write
    BufV_Write --> BufV_Read
    BufV_Read --> MV
    MV --> Response
    
    RQ -.Requant Loop.-> BufMgr_K
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:78-787]()

## Pipeline Orchestration

### SpAttenController

The `SpAttenController` class is the top-level component that implements the entire SpAtten pipeline. It inherits from `Component` and `Stageable`, enabling the use of SpinalHDL's stage-based design pattern.

**Key Responsibilities:**
- Instantiates all sub-components
- Defines pipeline stages using the `Stage` abstraction
- Manages data routing between components via `Stream` connections
- Implements progressive quantization feedback loop
- Handles batch and part ID generation for multi-matrix operations

**I/O Interface:**
```scala
val io = new Bundle {
    val bus  = Vec(master(Axi4ReadOnly(dramBusConfig)), numMatrixFetcherChannel)
    val req  = slave Stream(Fragment(SpAttenRequest(config)))
    val resp = master Stream(SpAttenResponse(config))
}
```

The controller exposes:
- `bus`: Multiple AXI4 read-only channels to DRAM (one per matrix fetcher channel)
- `req`: Input stream accepting fragmented attention requests
- `resp`: Output stream producing attention results

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-18]()

### Stage Implementation

`SpAttenController` defines the pipeline using nested `Stage` objects. Each stage is implemented as an anonymous class extending `StageComponent`:

```scala
val stageAllocKeyBuffer = new Stage("StageAllocKeyBuffer") { ... }
val stageDotProduct = new Stage("StageDotProduct") { ... }
val stageTopK = new Stage("StageTopK") { ... }
```

Stages communicate through `stageIn()` and `stageOut()` methods, which create registered boundaries between pipeline stages. The `stageDrive()` method connects outputs to module inputs.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:76-787]()

## Memory Management Components

### Buffer and BufferManager

The `Buffer` class implements multi-port, multi-bank SRAM storage for keys and values. The `BufferManager` class handles dynamic allocation and deallocation of buffer space.

**Buffer Configuration:**
- Line size: `numMultipliers` elements (default 64)
- Number of lines: `numBufferLines` (default 128)
- Write ports: `maxFusedMatrix` (default 6 for multi-matrix fusion)
- Read ports: 1
- Banks: `maxFusedMatrix` (enables parallel writes)

**Buffer Instances:**
```scala
val buffer_key = new Buffer((x: BufferTag, y: BufferTag) => x === y)(buffer_config)
val buffer_val = new Buffer((x: BufferTag, y: BufferTag) => x.batch_id === y.batch_id)(buffer_config)
```

Key and value buffers use different tag comparison functions. Key buffer requires exact tag match, while value buffer only checks `batch_id` for more flexible reuse.

**BufferManager Instances:**
```scala
val keybuf_alloc_inst = new BufferManager(
    BufferManager.Config(numBufferLines, 16), 
    Fragment(SpAttenRequest(config)), 
    NoData)
```

The buffer manager provides allocation and release streams:
- `alloc_req` / `alloc_resp`: Request buffer space and receive start address
- `release_req` / `release_resp`: Free previously allocated space

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:182-197](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](), [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala]()

### MultiBankRAM

`Buffer` internally uses `MultiBankRAM` to implement banked memory structure. Banking enables multiple simultaneous writes when matrices are fused (e.g., 6-bit quantization allows 6 matrices to be processed in parallel).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala]()

## Compute Units

### DotProduct

The `DotProduct` component computes Q×K^T, producing attention scores. It uses the BMR (Broadcast-Multiply-Reduce) primitive for efficient computation.

**Instantiation:**
```scala
val dotproduct_inst = new DotProduct(RequestEx())
```

**Input Stream:**
- `query`: Query vector (from request)
- `key`: Key matrix line (from buffer)
- `size_d`: Dimension size

**Output Stream:**
- `results`: Vector of attention scores

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353-366](), [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala]()

### MultiplyValue

The `MultiplyValue` component computes the final attention output by multiplying attention probabilities with values (Prob×V). It also uses the BMR primitive.

**Instantiation:**
```scala
val multvalue_inst = new MultiplyValue(RequestEx())
```

**Input Stream:**
- `scores`: Attention probabilities (from TopK)
- `values`: Value matrix (from buffer)
- `size_d`: Dimension size

**Output Stream:**
- `results`: Final attention output vector

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:765-785](), [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala]()

### BMR (Broadcast-Multiply-Reduce)

BMR is a reusable primitive used by both `DotProduct` and `MultiplyValue`. It performs broadcast, element-wise multiplication, and tree reduction in a single unit.

**Components:**
- `Broadcast`: Replicates input across multiple lanes
- `ALUArray`: Parallel multipliers
- `ReductionTree`: Hierarchical sum reduction

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](), [README.md:99-100]()

### Softmax

The `Softmax` component normalizes attention scores. In the current implementation, it acts as a passthrough due to floating-point IP limitations in Verilator.

**Instantiation:**
```scala
val softmax_inst = new Softmax(RequestEx())
```

**Note:** The component includes `StreamStatistics` for computing max and sum, but the actual exponential and division operations are not implemented in the RTL simulation.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:368-381](), [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala]()

## Selection and Pruning Components

### TopK Engine

The `TopK` component implements cascade pruning by selecting the top-K highest attention scores. It uses hardware-optimized algorithms for parallel selection.

**Instantiation:**
```scala
val topk_inst = if (useDummyTopK) { 
    new TopKDummy(...)
} else {
    new TopK(...)
}
```

The implementation can use either a dummy version (for testing) or the full hardware version. The configuration specifies:
- Element type: `TopKElement()` containing score and index
- Comparison function: `(x, y) => x.score > y.score`
- Input width: `numSoftMaxUnit` elements per cycle
- Maximum sequence length: `maxNumKey`

**Sub-components:**
- `QuickSelect`: Finds the K-th largest element efficiently
- `PrefixSum`: Computes cumulative counts
- `ZeroEliminator`: Compacts valid elements

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:509-523](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala](), [README.md:98]()

### RequantDecision

The `RequantDecision` component implements progressive quantization by analyzing attention score confidence. When confidence is low (high uncertainty), it triggers requantization by fetching LSBs.

**Instantiation:**
```scala
val requant_inst = new RequantDecision(RequestEx())
```

**Input Stream:**
- `data`: Attention scores
- `threshold`: Confidence threshold (from request metadata)
- `context`: Request context

**Output Stream:**
- `need_requant`: Boolean indicating whether LSBs are needed
- `data`: Passed-through attention scores

**Requantization Loop:**
When `need_requant` is true and the request is not already a requantization, the system:
1. Generates a requantization report
2. Releases the current buffer allocation
3. Re-injects the request into the pipeline with `is_requantize` flag set
4. Fetches LSBs using `requant_profile` (4-bit LSBs)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-40](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406](), [spatten_hardware/hardware/src/main/scala/spatten/RequantDecision.scala](), [README.md:101]()

## Data Movement Components

### MatrixFetcher

The `MatrixFetcher` component manages all DRAM accesses, loading key and value matrices from external memory. It handles bitwidth conversion, alignment, and parallel channel management.

**Instantiation:**
```scala
val mat_fetcher_inst = new MatrixFetcher(MatrixFetcherContext())(config)
(mat_fetcher_inst.io.bus, io.bus).zipped.foreach { _ >> _ }
```

The context includes an `is_value_req` flag to distinguish key vs. value requests.

**Request Format:**
```scala
to.fragment.addr      := Vec(...)  // Multiple addresses for parallel channels
to.fragment.profile   := ...       // Quantization profile
to.fragment.high_bits := ...       // MSB vs. LSB selection
to.fragment.size_d    := ...       // Vector dimension
to.fragment.num_addr  := ...       // Number of valid addresses
```

**Response Demultiplexing:**
The controller demultiplexes responses based on `is_value_req`:
```scala
val resp_demux = StreamDemux(mat_fetcher_resp, 
    mat_fetcher_resp.context.is_value_req.asUInt, 2)
val resp_key = resp_demux(0)
val resp_val = resp_demux(1)
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46-47](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:252-266](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala](), [README.md:99]()

### AXIDataLoader

`AXIDataLoader` is used internally by `MatrixFetcher` to implement DMA-style data transfers over the AXI4 bus. It handles burst transactions and converts between AXI4 format and internal stream format.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala]()

## Component Communication Pattern

The following table summarizes the primary `Stream` connections between components:

| Source Component | Destination Component | Data Type | Purpose |
|-----------------|----------------------|-----------|---------|
| `SpAttenController.io.req` | `BufferManager` (key) | `SpAttenRequest` | Initiate key buffer allocation |
| `BufferManager` (key) | `MatrixFetcher` | Addresses + metadata | Request key matrix load |
| `MatrixFetcher` | `Buffer` (key) | Matrix data | Write keys to buffer |
| `Buffer` (key) | `DotProduct` | Key vectors | Provide keys for Q×K |
| `DotProduct` | `Softmax` | Attention scores | Normalize scores |
| `Softmax` | `RequantDecision` | Normalized scores | Check confidence |
| `RequantDecision` | `TopK` | Scores + decision | Select top-K tokens |
| `RequantDecision` | `BufferManager` (key) | Requant signal | Trigger LSB fetch (loop) |
| `TopK` | `BufferManager` (value) | Selected indices | Allocate value buffer |
| `BufferManager` (value) | `MatrixFetcher` | Addresses + metadata | Request value matrix load |
| `MatrixFetcher` | `Buffer` (value) | Matrix data | Write values to buffer |
| `Buffer` (value) | `MultiplyValue` | Value vectors | Provide values for Prob×V |
| `TopK` + `Buffer` (value) | `MultiplyValue` | Scores + values | Compute final output |
| `MultiplyValue` | `SpAttenController.io.resp` | `SpAttenResponse` | Output attention results |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:78-787]()

## Configuration Management

All components receive configuration through an implicit `SpAttenConfig` parameter:

```scala
class SpAttenController(implicit config: SpAttenConfig) extends Component {
    import config._
    // Access config parameters like numMultipliers, sizeD, etc.
}
```

Key configuration parameters used by components:
- `numMultipliers`: Parallelism degree (default 64)
- `sizeD`: Attention dimension (default 64)
- `numBufferLines`: Buffer capacity (default 128)
- `maxFusedMatrix`: Multi-matrix fusion degree (default 6)
- `numMatrixFetcherChannel`: DRAM channels (default 16)
- `maxNumKey`: Maximum sequence length (default 1024)

For detailed configuration documentation, see [Configuration System](#6.2).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenConfig.scala]()

---

# Page: SpAttenController

# SpAttenController

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

The `SpAttenController` is the top-level orchestrator for the SpAtten hardware accelerator pipeline. It coordinates the complete attention computation workflow from request input through token selection and final output generation. This component instantiates and wires together all specialized units (matrix fetchers, compute engines, buffers, TopK selector) and implements the multi-stage pipeline logic including progressive quantization and requantization feedback loops.

For details on individual compute units coordinated by this controller, see [Compute Units](#4.2.4). For the TopK selection engine, see [TopK Engine](#4.2.2). For buffer management implementation, see [Buffer Management](#4.2.5).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:1-790]()

---

## Architecture Overview

The `SpAttenController` implements a **streaming multi-stage pipeline** using SpinalHDL's `Stageable` pattern. It processes attention requests sequentially through distinct pipeline stages, with each stage performing a specific task and passing results to the next stage via Stream interfaces.

### Component Hierarchy

```mermaid
graph TB
    SpAttenController["SpAttenController<br/>(Top-Level Orchestrator)"]
    
    subgraph "Memory Management"
        KeyBufMgr["keybuf_alloc_inst<br/>BufferManager"]
        ValBufMgr["valbuf_alloc_inst<br/>BufferManager"]
        KeyBuf["buffer_key<br/>Buffer[SInt, BufferTag]"]
        ValBuf["buffer_val<br/>Buffer[SInt, BufferTag]"]
    end
    
    subgraph "Data Movement"
        MatFetch["mat_fetcher_inst<br/>MatrixFetcher"]
        ScoreBuf["score_buf<br/>MultiPortRAMFactory"]
    end
    
    subgraph "Compute Engines"
        DotProd["dotproduct_inst<br/>DotProduct"]
        Softmax["softmax_inst<br/>Softmax"]
        MultVal["multvalue_inst<br/>MultiplyValue"]
    end
    
    subgraph "Selection & Decision"
        TopK["topk_inst<br/>TopK or TopKDummy"]
        RequantDec["requant_inst<br/>RequantDecision"]
    end
    
    SpAttenController --> KeyBufMgr
    SpAttenController --> ValBufMgr
    SpAttenController --> KeyBuf
    SpAttenController --> ValBuf
    SpAttenController --> MatFetch
    SpAttenController --> ScoreBuf
    SpAttenController --> DotProd
    SpAttenController --> Softmax
    SpAttenController --> MultVal
    SpAttenController --> TopK
    SpAttenController --> RequantDec
    
    MatFetch -.AXI4 Read.-> DRAM["io.bus<br/>(DRAM Interface)"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-47]()

### I/O Interface

The controller exposes three main interfaces:

| Port | Direction | Type | Purpose |
|------|-----------|------|---------|
| `io.bus` | Master | `Vec[Axi4ReadOnly]` | AXI4 read channels for DRAM access (size: `numMatrixFetcherChannel`) |
| `io.req` | Slave | `Stream[Fragment[SpAttenRequest]]` | Input stream of attention requests |
| `io.resp` | Master | `Stream[SpAttenResponse]` | Output stream of attention results |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:14-18]()

---

## Pipeline Stages

The pipeline consists of **15 named stages** that process requests from input to output. The stages are implemented using SpinalHDL's `StageComponent` pattern, which provides automatic flow control and backpressure management.

### Stage Flow Diagram

```mermaid
graph LR
    Input["io.req<br/>(Input)"]
    
    S1["stageAllocKeyBuffer<br/>Allocate Key Buffer"]
    S2["stageRequantizeOrRelease<br/>Requant Decision"]
    S3["stagePrepareWriteKeyBuffer<br/>Setup Key Write"]
    S4["areaFetchKeyMat<br/>Fetch Keys from DRAM"]
    S5["stagePrepareReadKeyBuffer<br/>Setup Key Read"]
    S6["stageDotProduct<br/>Q*K Computation"]
    S7["stageSoftmax<br/>Score Normalization"]
    S8["stageRequantDecision<br/>Check Confidence"]
    S9["stageRequantBuffer<br/>Buffer Requant Requests"]
    S10["stageRebatch<br/>Adjust Batch IDs"]
    S11["areaReloadIndexes<br/>Restore Index Info"]
    S12["stageAdjustFragmentLen<br/>Adjust Fragment Length"]
    S13["stageTopK<br/>Select Top-K Tokens"]
    S14["stageAllocValBuffer<br/>Allocate Value Buffer"]
    S15["stagePrepareWriteValBuffer<br/>Setup Value Write"]
    S16["stageFetchValMat<br/>Fetch Values from DRAM"]
    S17["stagePrepareReadValBuffer<br/>Setup Value Read"]
    S18["stageMultiplyValue<br/>Attention*Value"]
    
    Output["io.resp<br/>(Output)"]
    
    Input --> S1
    S1 --> S2
    S2 --> S3
    S2 --> S4
    S2 --> S5
    S2 --> S6
    S4 --> KeyBuf["Key Buffer Write"]
    KeyBuf --> S6
    S6 --> S7
    S7 --> S8
    S8 -.Requant Feedback.-> S2
    S8 --> S9
    S9 --> S10
    S10 --> S11
    S11 --> S12
    S12 --> S13
    S13 --> S14
    S14 --> S15
    S14 --> S16
    S14 --> S17
    S14 --> S18
    S16 --> ValBuf["Value Buffer Write"]
    ValBuf --> S18
    S18 --> Output
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:76-787]()

---

## Key Data Structures

### RequestEx

The `RequestEx` bundle extends the base `SpAttenRequest` with additional pipeline metadata:

```scala
case class RequestEx() extends Bundle {
    val req               = SpAttenRequest(config)
    val is_last_in_batch  = Bool
    val is_requantize     = Bool
    val buf_addr          = genBufAddr()
    val alloc_handle      = cloneOf(keybuf_alloc_inst.io.alloc_resp.handle)
    val batch_id          = genBatchId()
    val part_id           = genPartId()
}
```

| Field | Type | Purpose |
|-------|------|---------|
| `req` | `SpAttenRequest` | Original request with query vector and metadata |
| `is_last_in_batch` | `Bool` | Indicates last fragment when `fused_mat > 1` |
| `is_requantize` | `Bool` | Marks requests that are re-executing with higher precision |
| `buf_addr` | Buffer address | Starting address in key/value buffer |
| `alloc_handle` | Allocation handle | Handle for buffer deallocation |
| `batch_id` | Counter | Unique ID to track requests through pipeline |
| `part_id` | Counter | Part index when matrix is split across multiple batches |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:66-74]()

### BufferTag

The `BufferTag` is attached to buffer lines to track ownership:

```scala
case class BufferTag() extends Bundle {
    val batch_id      = genBatchId()
    val is_requantize = Bool
}
```

This tag enables correct matching of read operations to previously written data, especially important when multiple requests are in-flight.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:177-180]()

### ScoreBufferLine

The score buffer stores pruned token indexes for each request:

```scala
case class ScoreBufferLine() extends Bundle {
    val indexes   = Vec(UInt(log2Up(maxNumKey) bits), numMatrixFetcherChannel)
    val num_index = UInt(log2Up(numMatrixFetcherChannel + 1) bits)
}
```

This buffer is initialized with shuffled sequences and read during key/value matrix fetching to determine which specific tokens to load from DRAM.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:20-33]()

---

## Detailed Stage Descriptions

### Stage 1: stageAllocKeyBuffer

**Purpose:** Allocate buffer space for the key matrix and assign batch/part IDs to requests.

**Key Logic:**
- Calculates required buffer lines using `keymatNumLines()` helper function
- Only allocates space for first fragment in a batch (`input.isFirst`)
- Assigns monotonically increasing `batch_id` counters
- Tracks `part_id` for multi-part batches when `fused_mat > 1`

```mermaid
graph LR
    Input["io.req<br/>(SpAttenRequest)"]
    Alloc["BufferManager<br/>Allocation"]
    Counter1["batch_id<br/>Counter"]
    Counter2["part_id<br/>Counter"]
    Output["RequestEx<br/>(with buf_addr)"]
    
    Input --> Alloc
    Alloc --> Counter1
    Alloc --> Counter2
    Counter1 --> Output
    Counter2 --> Output
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-129]()

### Stage 2: stageRequantizeOrRelease

**Purpose:** Handle requantization feedback and buffer deallocation using a FIFO to manage request ordering.

**Key Logic:**
- Uses a `StreamFifo` with depth 16 to buffer requests
- Joins FIFO output with `requantize_report` stream from later stage
- Demultiplexes to either release buffer or requantize
- Released buffers are only deallocated when `is_last_in_batch` is true
- Requantize requests loop back into the pipeline with `is_requantize = True`

**Requantization Feedback Loop:**
```mermaid
graph TB
    NewReq["New Requests<br/>(from stageAllocKeyBuffer)"]
    FIFO["StreamFifo<br/>(depth=16)"]
    Report["requantize_report<br/>(from stageRequantDecision)"]
    Join["StreamJoin"]
    Demux["StreamDemux<br/>(need_requantize)"]
    Release["Release Buffer<br/>(to BufferManager)"]
    Requant["Requantize Path<br/>(loop back)"]
    Output["To stagePrepareWriteKeyBuffer"]
    
    NewReq --> FIFO
    FIFO --> Join
    Report --> Join
    Join --> Demux
    Demux -->|0| Release
    Demux -->|1| Requant
    Requant --> NewReq
    Demux --> Output
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:140-175]()

### Stage 3-4: Key Matrix Fetching Pipeline

**Stage 3: stagePrepareWriteKeyBuffer**
- Configures write ports for the key buffer
- Sets up addressing based on whether it's initial fetch or requantization
- For requantization: writes to interleaved addresses with `addr_inc = maxFusedMatrix`
- For normal: writes sequentially or in fused batches depending on `fused_mat`

**Stage 4: areaFetchKeyMat**
- Reads pruned indexes from `score_buf` using a counter
- Converts indexes to DRAM addresses: `index * key_vector_size + base_addr`
- Handles both initial fetch (`high_bits = True`) and requantization (`high_bits = False`)
- Streams fetched data directly to key buffer write ports

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:201-249](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:269-318]()

### Stage 5-6: Dot Product Computation

**Stage 5: stagePrepareReadKeyBuffer**
- Configures read port for key buffer based on `buf_addr` and `part_id`
- Reads entire key matrix sequentially

**Stage 6: stageDotProduct**
- Instantiates `DotProduct` component
- Streams key vectors from buffer and pairs with query vector
- Computes `Q * K^T` for all key vectors
- Produces stream of attention scores

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:340-366]()

### Stage 7-8: Softmax and Requantization Decision

**Stage 7: stageSoftmax**
- Currently a **passthrough** (dummy implementation) due to Verilator floating-point limitations
- In full implementation, would normalize scores using softmax function

**Stage 8: stageRequantDecision**
- Uses `RequantDecision` component to check confidence of attention scores
- Compares scores against `thres_requantize` threshold
- Generates `requantize_report` with `need_requantize` flag
- Reports only for head of transaction (`throwWhen(isTail)`)
- Prevents re-requantization by checking `!context.is_requantize`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:368-406]()

### Stage 9: stageRequantBuffer

**Purpose:** Manage requests that are waiting for earlier requantization operations to complete.

**Complex Ordering Logic:**
- Maintains two counters: `need_requant_counter` and `finish_requant_counter`
- Buffers normal requests in FIFO when requantization is pending
- Each buffered request stores `num_requant_before_this` to track ordering
- FIFO output is halted until all preceding requantizations complete
- Ensures **correct ordering** when mixing requantized and normal requests

```mermaid
graph TB
    Input["Input Stream"]
    NeedReq["need_requant_counter<br/>(increments on requant)"]
    FIFO["StreamFifo<br/>(sizeRequantBuffer)"]
    FinishReq["finish_requant_counter<br/>(increments when requant completes)"]
    Arb["StreamArbiter<br/>(prioritize requant)"]
    Output["Output Stream"]
    
    Input --> NeedReq
    Input -->|Normal Requests| FIFO
    Input -->|Requant Requests| Arb
    FIFO -->|Halt until counter matches| Arb
    FinishReq -.Controls FIFO halt.-> FIFO
    Arb --> Output
    Output --> FinishReq
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:409-462]()

### Stage 10: stageRebatch

**Purpose:** Adjust `part_id` and `is_last_in_batch` flags for value matrix processing when quantization profiles differ between keys and values.

**Key Logic:**
- Uses a `part_id` counter that cycles based on `profile_val.fused_mat`
- In BERT mode (both profiles have `fused_mat = 1`), preserves original batch info
- In other modes, recomputes batch boundaries based on value matrix splitting

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:472-507]()

### Stages 11-13: TopK Selection Pipeline

**Stage 11: areaReloadIndexes**
- Reloads token indexes from `score_buf` (lost during earlier matrix fetch)
- Pairs each score with its corresponding token index
- Uses nested counters to track position within score buffer

**Stage 12: stageAdjustFragmentLen**
- Adjusts fragment length (`len`) to not exceed `key_fetch_num`
- Marks final fragment as `last = True`
- Filters out fragments beyond valid data range

**Stage 13: stageTopK**
- Instantiates TopK engine (either `TopK` or `TopKDummy` based on `useDummyTopK` flag)
- Handles special case where `val_fetch_num >= key_fetch_num` (skip TopK)
- Tracks in-flight transactions to prevent ordering issues
- Produces stream of top-K scored token indexes

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:526-613]()

### Stages 14-17: Value Matrix Processing

**Stage 14: stageAllocValBuffer**
- Allocates buffer space for value matrix
- Only allocates on first fragment with `part_id = 0`
- Reuses allocation handle across multiple parts
- Accepts release requests from final stage

**Stage 15: stagePrepareWriteValBuffer**
- Configures write ports for value buffer (similar to key buffer)

**Stage 16: stageFetchValMat**
- Implements "slowdown" mechanism because TopK produces `numSoftMaxUnit` indexes per cycle but MatrixFetcher needs `numMatrixFetcherChannel` addresses
- Accumulates indexes across multiple cycles before issuing fetch
- Converts indexes to DRAM addresses for value vectors
- Streams fetched data to value buffer

**Stage 17: stagePrepareReadValBuffer**
- Configures read port for value buffer

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:617-747]()

### Stage 18: stageMultiplyValue

**Purpose:** Final stage that computes `Attention_Scores * Value_Matrix` and produces output.

**Key Logic:**
- Joins TopK output (scores) with value buffer output (value vectors)
- Instantiates `MultiplyValue` component
- Forks response to generate buffer release request
- Translates internal `RequestEx` format to output `SpAttenResponse` format

**Synchronization:**
- Uses `StreamJoin.arg()` to ensure scores and values arrive together
- Includes queue with depth `numMatrixFetcherChannel / numSoftMaxUnit * maxFusedMatrix * 8` for buffering

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:749-787]()

---

## Component Instantiation and Configuration

### Matrix Fetcher

The controller instantiates a single `MatrixFetcher` shared between key and value fetches:

```scala
val mat_fetcher_inst = new MatrixFetcher(MatrixFetcherContext())(config)
(mat_fetcher_inst.io.bus, io.bus).zipped.foreach { _ >> _ }
```

Context includes `is_value_req` flag to distinguish request types. The `stageMatFetcherManager` stage multiplexes and demultiplexes requests/responses.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46-266]()

### Buffer Components

Two `Buffer` instances are created with identical configuration but separate tags:

| Buffer | Purpose | Tag Comparison |
|--------|---------|----------------|
| `buffer_key` | Store key matrix | Exact match on `BufferTag` |
| `buffer_val` | Store value matrix | Match only `batch_id` field |

Buffer configuration parameters:
- `sizeLine`: `numMultipliers` (elements per line)
- `numLines`: `numBufferLines` (total capacity)
- `numWritePorts`: `maxFusedMatrix` (parallel write channels)
- `numReadPorts`: 1 (single read port)
- `numBanks`: `maxFusedMatrix` (banking for conflict-free access)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:182-197](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:655]()

### TopK Engine Selection

The controller supports two TopK implementations via compile-time flag:

```scala
val topk_inst = if (useDummyTopK) { 
    new TopKDummy(TopK.Config(...))
} else {
    new TopK(TopK.Config(...))
}
```

Configuration specifies:
- Element type: `TopKElement()` (score + index)
- Context type: `RequestEx()`
- Array dimensions: `numSoftMaxUnit` × `maxNumKey`
- Comparison functions for sorting

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:509-523]()

---

## Helper Functions and Utilities

### Buffer Size Calculation

Two helper functions compute required buffer lines:

```scala
private def keymatNumLines(metadata: SpAttenRequestMetadata) = {
    val num_vector_per_buf_line = numMultipliers / sizeD
    val num_lines_raw = (metadata.key_fetch_num + num_vector_per_buf_line - 1) / num_vector_per_buf_line
    (num_lines_raw + maxFusedMatrix - 1) / maxFusedMatrix * maxFusedMatrix
}
```

Logic:
1. Calculate vectors per line based on buffer width and dimension
2. Compute raw line count with ceiling division
3. Round up to multiple of `maxFusedMatrix` for alignment

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:55-64]()

### Reusable Buffer Preparation

The `prepareWriteBuffer()` and `prepareReadBuffer()` functions are **higher-order** functions that generate buffer configuration logic:

```scala
private def prepareWriteBuffer(
    self: StageImplementation,
    input: Stream[RequestEx], 
    buffer: Buffer[SInt, BufferTag, NoData, NoData],
    numLines: (SpAttenRequestMetadata) => UInt,
    getProfile: (SpAttenRequestMetadata) => QuantProfile) = new Area { ... }
```

These functions abstract the pattern of:
1. Forking input stream across write ports
2. Computing addresses based on requantization mode
3. Setting write masks for selective bit updates
4. Consuming write responses

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:201-242](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:320-337]()

---

## Stream Flow Control Patterns

### StreamFork and StreamDemux

The controller extensively uses stream utilities:

```scala
val output_alloc_key_forked = StreamFork(stageRequantizeOrRelease.output, 4)
```

This creates **4 independent streams** from single source:
- Fork 0 → `stagePrepareWriteKeyBuffer`
- Fork 1 → `areaFetchKeyMat`
- Fork 2 → `stagePrepareReadKeyBuffer`
- Fork 3 → `stageDotProduct`

All forks must be ready before source advances.

**StreamDemux** routes based on condition:
```scala
val input_demuxed = StreamDemux(input, input_should_skip_topk.asUInt, 2)
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:592]()

### StreamArbiter for Priority Merging

Arbiters combine multiple streams with priority policies:

```scala
val input = StreamArbiterFactory.lowerFirst.transactionLock.onArgs(input_requantize, input_new)
```

- `lowerFirst`: Lower index has priority
- `transactionLock`: Lock arbiter during multi-cycle transactions
- Used for requantization feedback (prioritize requant over new requests)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147]()

---

## Configuration Parameters

The `SpAttenController` uses implicit `SpAttenConfig` for parameterization:

| Parameter | Usage |
|-----------|-------|
| `numMatrixFetcherChannel` | Number of parallel DRAM read channels, size of AXI4 bus vector |
| `numBufferLines` | Capacity of key/value buffers |
| `numMultipliers` | Width of buffer lines, compute array width |
| `maxFusedMatrix` | Maximum batch size for fused matrix operations |
| `numSoftMaxUnit` | Width of softmax processing array |
| `sizeD` | Default attention head dimension |
| `maxNumKey` | Maximum number of key tokens |
| `maxBatchSize` | Maximum number of parts when matrix is split |
| `widthQuantValue` | Bit width of quantized values |
| `dramBusConfig` | AXI4 bus configuration |
| `useDummyTopK` | Boolean flag to select TopK implementation |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12]()

---

## Debugging and Assertions

The controller includes numerous assertions for correctness:

- Buffer overflow detection: `assert(!need_requant_counter.willOverflow)`
- Dimension validation: `assert(!input.valid || input.metadata.size_d === sizeD)`
- Batch consistency: `assert(fused_mat === 1 || fused_mat === part_id.value + 1)`
- Synchronization: `assert(input.last === input_buffer.last)`
- Counter validity: `assert(num_onfly_transaction =/= num_onfly_transaction.maxValue)`

These assertions fire during simulation if invariants are violated.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:83](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:104](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:425-426](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:759](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:605]()

---

## Performance Considerations

### Pipeline Parallelism

The controller achieves high throughput through:
1. **Multiple in-flight requests**: Each stage can process different requests simultaneously
2. **Forked streams**: Independent paths process same data for different purposes
3. **Buffer banking**: `maxFusedMatrix` banks enable parallel writes without conflicts

### Backpressure Handling

The `haltWhen()` construct provides **explicit backpressure**:
- `input_new.haltWhen(req_fifo.io.availability < depthReqFIFO / 2)` prevents FIFO overflow
- `requant_fifo.io.pop.haltWhen(num_requant_before_this > finish_requant_counter)` enforces ordering

### Memory Bandwidth Optimization

The progressive quantization scheme reduces memory traffic:
1. Initial fetch loads only MSBs (high bits) of quantized values
2. If confidence is low, requantization fetches LSBs
3. Selective write with `mask` updates only needed bits

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:144](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:450](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:230-232]()

---

## Summary

The `SpAttenController` implements a sophisticated 18-stage pipeline that:
- Manages buffer allocation/deallocation for key and value matrices
- Implements progressive quantization with requantization feedback
- Coordinates matrix fetching, dot product, softmax, and TopK selection
- Handles complex ordering requirements when mixing normal and requantized requests
- Provides extensive configurability through implicit config parameters
- Uses SpinalHDL stream abstractions for clean pipeline composition

The controller serves as the central orchestrator that connects all specialized hardware units into a cohesive attention computation engine optimized for token-pruned inference.

---

# Page: TopK Engine

# TopK Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala](spatten_hardware/hardware/src/main/scala/spatten/TopK.scala)

</details>



## Purpose and Scope

The TopK Engine is a hardware component that dynamically selects the top-k most important elements from a stream of data based on their scores. In the SpAtten architecture, it determines which tokens and heads should be retained during attention computation, implementing the cascade pruning strategy in hardware. This page documents the implementation, configuration, and internal architecture of the TopK module.

For information about how TopK fits into the overall attention pipeline, see [Pipeline Overview](#4.1). For details on the QuickSelect algorithm used internally, see [Utility Components](#4.5).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:1-226](), [README.md:98-98]()

---

## Overview

The TopK Engine receives a stream of scored elements (e.g., attention probabilities) and outputs only the top-k elements based on a comparison function. Unlike traditional sorting, TopK uses a selection algorithm to find the k-th largest element efficiently, then filters all elements based on this threshold. This approach is more hardware-efficient than full sorting when k << n.

### Key Characteristics

| Property | Description |
|----------|-------------|
| **Algorithm** | QuickSelect-based selection + PrefixSum-based filtering |
| **Parallelism** | Configurable parallel processing width |
| **Latency Model** | Supports both dummy (cycle-accurate) and real implementation |
| **Data Flow** | Streaming interface with fragmented transactions |
| **Capacity** | Handles data sets larger than parallelism via streaming |

The TopK engine is critical for implementing SpAtten's dynamic token and head pruning, where attention scores are computed for all tokens/heads first, then only the most important ones are selected for subsequent computation stages.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:6-25](), [README.md:98-99]()

---

## System Architecture

```mermaid
graph TB
    subgraph "TopK Engine Architecture"
        INPUT["Input Stream<br/>(Fragment[Request])"]
        
        subgraph "TopKDummy Variant"
            DUMMY_FIFO["StreamFifo<br/>(capacity/parallelism)"]
            DUMMY_CYCLE["Cycle Counter<br/>(funcGetCycle)"]
            DUMMY_FILTER["Filter & Truncate<br/>(based on target)"]
        end
        
        subgraph "TopK Real Implementation"
            FORK["StreamFork<br/>(3-way)"]
            
            subgraph "Path 1: K-th Element Selection"
                QS["QuickSelect<br/>(finds k-th element)"]
            end
            
            subgraph "Path 2: Data Buffering"
                DATA_FIFO["Data FIFO<br/>(capacity/parallelism)"]
            end
            
            subgraph "Path 3: Context Preservation"
                CTX_FIFO["Context FIFO<br/>(depth=2)"]
            end
            
            COMPARE["Compare with K<br/>(funcComp, funcEqual)"]
            PSUM["PrefixSum<br/>(equal elements)"]
            ZE["ZeroEliminator<br/>(compact output)"]
        end
        
        OUTPUT["Output Stream<br/>(Fragment[Response])"]
    end
    
    INPUT --> DUMMY_FIFO
    DUMMY_FIFO --> DUMMY_CYCLE
    DUMMY_CYCLE --> DUMMY_FILTER
    DUMMY_FILTER --> OUTPUT
    
    INPUT --> FORK
    FORK --> QS
    FORK --> DATA_FIFO
    FORK --> CTX_FIFO
    
    QS --> COMPARE
    DATA_FIFO --> COMPARE
    COMPARE --> PSUM
    PSUM --> ZE
    CTX_FIFO --> ZE
    ZE --> OUTPUT
    
    style QS fill:#f9f9f9
    style PSUM fill:#f9f9f9
    style ZE fill:#f9f9f9
```

The TopK engine has two implementation variants:

1. **TopKDummy**: A simplified implementation that uses precomputed cycle counts to model TopK latency without performing actual selection. Used for fast simulation when cycle-accurate TopK behavior is not critical.

2. **TopK**: The full implementation that performs actual top-k selection using a multi-stage pipeline involving QuickSelect, comparison, prefix sum, and zero elimination.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:35-88](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:91-226]()

---

## Configuration and Interfaces

### Configuration

The TopK engine is configured via the `TopK.Config` case class:

```scala
case class Config[T <: Data, TContext <: Data](
    genT: HardType[T],           // Element data type
    genContext: HardType[TContext], // Context data type
    parallelism: Int,             // Parallel processing width
    capacity: Int,                // Maximum dataset size
    funcComp: (T, T) => Bool,     // Comparison function (greater-than)
    funcEqual: (T, T) => Bool     // Equality function
)
```

| Parameter | Purpose |
|-----------|---------|
| `genT` | Hardware type for scored elements (e.g., attention probabilities) |
| `genContext` | Hardware type for associated context data passed through pipeline |
| `parallelism` | Number of elements processed per cycle |
| `capacity` | Maximum total elements across all fragments |
| `funcComp` | Function defining "greater than" relationship |
| `funcEqual` | Function defining equality between elements |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:7-13]()

### Request Interface

```scala
case class Request[T <: Data, TContext <: Data](config: Config[T, TContext]) extends Bundle {
    val data    = Vec(config.genT(), config.parallelism)      // Parallel data elements
    val len     = UInt(log2Up(config.parallelism + 1) bits)   // Valid elements in this fragment
    val target  = UInt(log2Up(config.capacity) bits)          // Number of elements to keep (k)
    val context = config.genContext()                          // User context
}
```

The request is sent as a `Stream[Fragment[Request]]`, where:
- Multiple fragments can be sent to process datasets larger than `parallelism`
- `len` specifies how many elements in `data` are valid (≤ parallelism)
- `target` specifies k (the number of top elements to select)
- `last` signal in Fragment indicates the final fragment of a dataset

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:14-19]()

### Response Interface

```scala
case class Response[T <: Data, TContext <: Data](config: Config[T, TContext]) extends Bundle {
    val data    = Vec(config.genT(), config.parallelism)      // Selected elements
    val len     = UInt(log2Up(config.parallelism + 1) bits)   // Valid elements in this fragment
    val context = config.genContext()                          // Echoed user context
}
```

The response is sent as a `Stream[Fragment[Response]]`, containing only the top-k elements:
- Elements are output in fragments of up to `parallelism` elements each
- Total number of elements across all fragments equals `target` (or less if input had fewer)
- Elements are not necessarily sorted, only filtered

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:20-24]()

---

## TopKDummy Implementation

The `TopKDummy` class provides a cycle-accurate behavioral model without implementing actual selection logic. This is useful for system-level simulations where TopK latency matters but internal behavior does not.

```mermaid
graph LR
    INPUT["io.req<br/>(Fragment[Request])"]
    FIFO["StreamFifo<br/>(depth=capacity/parallelism)"]
    CYCLE["Cycle Counter<br/>(halts until funcGetCycle)"]
    TRUNC["Truncate Logic<br/>(sum_len vs target)"]
    OUTPUT["io.resp<br/>(Fragment[Response])"]
    
    INPUT --> FIFO
    FIFO --> CYCLE
    CYCLE --> TRUNC
    TRUNC --> OUTPUT
```

### Operation

1. **Buffering**: All request fragments are stored in a FIFO [TopK.scala:49-55]()
2. **Latency Modeling**: On first fragment, waits for `funcGetCycle(context)` cycles before producing output [TopK.scala:67-75]()
3. **Truncation**: Accumulates `len` across fragments in `sum_len` and truncates output when `sum_len >= target + 1` [TopK.scala:57-86]()
4. **Passthrough**: Data passes through unchanged; no actual selection is performed

The `funcGetCycle` parameter is typically derived from software profiling or analytical models of QuickSelect latency.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:37-88]()

---

## TopK Real Implementation

The full `TopK` class implements actual top-k selection using a four-stage pipeline.

### Stage Breakdown

```mermaid
graph TB
    subgraph "Stage 1: Fork and QuickSelect"
        INPUT["Input Request"]
        FORK["3-way StreamFork"]
        QS["QuickSelect<br/>(finds k-th element)"]
        DFIFO["Data FIFO"]
        CFIFO["Context FIFO"]
        
        INPUT --> FORK
        FORK -->|"Path 1"| QS
        FORK -->|"Path 2"| DFIFO
        FORK -->|"Path 3"| CFIFO
    end
    
    subgraph "Stage 2: Compare with K"
        WAIT["Wait for QuickSelect<br/>result"]
        COMP["Compare each element:<br/>less_than_k, equal_to_k"]
        
        DFIFO --> WAIT
        QS --> COMP
        WAIT --> COMP
    end
    
    subgraph "Stage 3: Prefix Sum"
        PSUM["PrefixSum on<br/>equal_to_k flags"]
        
        COMP --> PSUM
    end
    
    subgraph "Stage 4: Zero Elimination"
        KEEP["Calculate keep_data:<br/>less_than_k OR<br/>(equal_to_k AND psum <= keep_equal_num)"]
        ZE["ZeroEliminator<br/>(compact data)"]
        MERGE["Merge with context"]
        OUTPUT["Output Response"]
        
        PSUM --> KEEP
        KEEP --> ZE
        CFIFO --> MERGE
        ZE --> MERGE
        MERGE --> OUTPUT
    end
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:123-224]()

### Stage 1: Fork and QuickSelect

The input stream is forked into three paths [TopK.scala:123-146]():

| Path | Destination | Purpose |
|------|-------------|---------|
| 0 | QuickSelect | Find k-th largest element |
| 1 | Data FIFO | Buffer data until QuickSelect completes |
| 2 | Context FIFO | Preserve context for output |

The QuickSelect instance is configured with:
```scala
val quickSelectConfig = QuickSelect.Config(
    genT, 
    parallelism, 
    capacity, 
    parallelism * 2,  // Internal buffer depth
    funcComp          // Comparison function
)
```

QuickSelect processes all input fragments and outputs:
- `result`: The k-th largest element value
- `num_less`: Count of elements strictly less than result
- `target`: Echo of input target parameter

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:113-146]()

### Stage 2: Compare with K

Data from the FIFO is compared against the k-th element from QuickSelect [TopK.scala:148-166]():

```scala
to.fragment.less_than_k(i) := funcComp(from.fragment.data(i), quickselect_inst.io.resp.result) && in_range
to.fragment.equal_to_k(i)  := funcEqual(from.fragment.data(i), quickselect_inst.io.resp.result) && in_range
```

For each element, two boolean flags are generated:
- `less_than_k`: Element is strictly greater than k-th element (using `funcComp`)
- `equal_to_k`: Element equals k-th element (using `funcEqual`)

The stage also computes `keep_equal_num = target - num_less`, which determines how many elements equal to k should be kept to exactly reach the target count.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:148-166]()

### Stage 3: Prefix Sum

A PrefixSum module computes cumulative counts of elements equal to k [TopK.scala:168-188]():

```scala
prefixsum_inst.io.req << input.translateInto(...) { (to, from) => 
    to.data := Vec(from.fragment.equal_to_k.map(_.asUInt.resize(log2Up(parallelism + 1))))
    to.context := from
}
```

For each position i, `equal_prefix_sum(i)` contains the count of equal elements from position 0 to i (inclusive). This is used to determine which of the equal elements to keep.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:168-188]()

### Stage 4: Zero Elimination

The final stage uses ZeroEliminator to compact the output [TopK.scala:190-224]():

```scala
to.fragment.keep_data(i) := 
    from.fragment.less_than_k(i) || 
    (from.fragment.equal_to_k(i) && from.fragment.equal_prefix_sum(i) + cnt_equal_to_k <= from.fragment.keep_equal_num)
```

Elements are kept if:
1. They are strictly greater than k-th element, OR
2. They equal k-th element AND their cumulative position is within `keep_equal_num`

A register `cnt_equal_to_k` tracks the cumulative count of equal elements across fragments. The ZeroEliminator compacts the sparse vector into a dense output with no gaps.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:190-224]()

---

## Integration with SpAttenController

The TopK engine is instantiated in the SpAttenController to select important tokens after attention scores are computed. Here's how it's used:

```mermaid
graph LR
    SOFTMAX["Softmax<br/>(attention scores)"]
    REBATCH["Rebatch<br/>(adjust part_id)"]
    TOPK["TopK Engine<br/>(select top-k tokens)"]
    VALBUF["Value Buffer<br/>Allocation"]
    
    SOFTMAX --> REBATCH
    REBATCH --> TOPK
    TOPK --> VALBUF
    
    Note["TopK filters tokens<br/>based on attention<br/>probabilities"]
    TOPK -.-> Note
```

### Typical Configuration in SpAtten

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Element Type | `SInt(16 bits)` | Fixed-point attention scores |
| Parallelism | 16-64 | Matches memory bus width |
| Capacity | 2048-8192 | Maximum sequence length |
| Comparison | `(a, b) => a > b` | Select highest scores |

The TopK output determines which value vectors to fetch from DRAM, implementing the sparse attention pattern that gives SpAtten its efficiency.

**Sources:** [README.md:98-99](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala]()

---

## Performance Considerations

### Latency

| Stage | Latency |
|-------|---------|
| QuickSelect | O(n) average, varies with data distribution |
| Compare | 1 cycle (pipelined) |
| PrefixSum | log₂(parallelism) cycles |
| ZeroEliminator | 1-2 cycles (pipelined) |

Total latency depends primarily on QuickSelect, which uses a randomized algorithm with average O(n) comparisons but worst-case O(n²). The TopKDummy variant allows modeling different latency profiles.

### Throughput

Once the pipeline is full, the TopK engine can process one fragment per cycle (after initial QuickSelect latency). The ZeroEliminator may produce multiple output fragments from a single input fragment if the output density is high.

### Resource Utilization

- **FIFO Depth**: `capacity/parallelism` fragments for data, 2 entries for context
- **QuickSelect**: Dominates resource usage with internal buffers of `parallelism * 2` elements
- **PrefixSum**: Requires log₂(parallelism) adder stages
- **ZeroEliminator**: Parallel routing network scaled by parallelism

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:49](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:113-118]()

---

## Summary

The TopK Engine is a critical component for implementing dynamic sparsity in SpAtten. Its key design features include:

1. **Streaming Interface**: Handles datasets larger than available parallelism via fragmented transactions
2. **Selection Algorithm**: Uses QuickSelect for O(n) average-case k-th element finding
3. **Exact Semantics**: Handles ties correctly via prefix sum and counting
4. **Dual Implementation**: Supports both behavioral (TopKDummy) and structural (TopK) variants
5. **Pipeline Architecture**: Four-stage design enables high throughput after initial latency

The module's generic design (parameterized by type T and comparison functions) makes it reusable for different data types and selection criteria beyond attention scores.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:1-226](), [README.md:98-99]()

---

# Page: Matrix Fetcher

# Matrix Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala](spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala)

</details>



## Purpose and Scope

The `MatrixFetcher` component is responsible for loading key and value matrices from DRAM and preparing them for computation in the SpAtten pipeline. It handles bitwidth conversion, data alignment, and supports multiple quantization profiles for progressive quantization. This document covers the internal architecture of the MatrixFetcher component, including its multi-stage pipeline and data transformation logic.

For information about how the MatrixFetcher integrates into the overall SpAtten pipeline, see [Pipeline Overview](#4.1). For details on the progressive quantization strategy that drives MSB/LSB fetching, see [Progressive Quantization](#4.4). For AXI4 bus configuration and DRAM timing simulation, see [Memory System](#4.3).

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:1-364](), [README.md:99-99]()

---

## Overview

The `MatrixFetcher` is a complex, multi-stage streaming component that transforms DRAM-aligned data into computation-aligned vectors. It processes requests that specify DRAM addresses, quantization profiles, and context information, then outputs matrices formatted for the `DotProduct` or `MultiplyValue` units.

The component addresses several key challenges:
- **Variable bitwidth**: Keys and values may be quantized to 4-bit, 6-bit, or 8-bit, with potential MSB-only or full-precision fetches
- **Alignment mismatch**: DRAM transactions are 32-byte aligned, but computation requires specific bit alignments based on quantization profile
- **Parallel channels**: Multiple DRAM channels operate concurrently to maximize bandwidth
- **Request fragmentation**: Large matrices may need splitting into multiple DRAM transactions

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:27-52](), [README.md:99-99]()

---

## Architecture

The MatrixFetcher implements a four-stage pipeline:

```mermaid
graph LR
    REQ["Request Input<br/>(addr, size_d, profile)"]
    
    SPLIT["Stage 1:<br/>StageSplitRequest<br/>Fragment large requests"]
    LOAD["Stage 2:<br/>StageLoadData<br/>AXI4 DRAM reads"]
    REALIGN["Stage 3:<br/>StageRealign<br/>Unaligned pop FIFO"]
    CONVERT["Stage 4:<br/>StageBitwidthConvert<br/>Quantization unpacking"]
    
    RESP["Response Output<br/>(data vectors)"]
    
    REQ --> SPLIT
    SPLIT --> LOAD
    LOAD --> REALIGN
    REALIGN --> CONVERT
    CONVERT --> RESP
    
    DRAM[("DRAM<br/>(HBM2)")]
    LOAD <--> DRAM
```

Each stage handles a specific aspect of data transformation, connected via SpinalHDL `Stream(Fragment(...))` interfaces for pipelined operation with flow control.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:63-363]()

---

## Request and Response Interface

### Request Bundle

The `MatrixFetcher.Request` bundle specifies what data to fetch:

| Field | Type | Description |
|-------|------|-------------|
| `addr` | `Vec[UInt]` | DRAM addresses for each channel (up to `numMatrixFetcherChannel`) |
| `num_addr` | `UInt` | Number of valid addresses in this request (≤ `numMatrixFetcherChannel`) |
| `high_bits` | `Bool` | True if fetching MSBs (for progressive quantization), false for LSBs |
| `size_d` | `UInt` | Dimension size (number of elements to fetch per address) |
| `profile` | `QuantProfile` | Quantization configuration (`bit_count`, `fused_mat`) |
| `context` | Generic | User-defined context passed through pipeline |

The request uses a fragmented stream protocol where `last=true` indicates the final fragment of a logical request. Multiple addresses can be fetched in parallel across channels, with `num_addr` indicating how many are valid.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:8-17]()

### Response Bundle

The `MatrixFetcher.Response` bundle contains fetched data:

| Field | Type | Description |
|-------|------|-------------|
| `data` | `Vec[Vec[SFix]]` | Matrix data organized as [maxFusedMatrix][numMultipliers] |
| `high_bits` | `Bool` | Indicates if this is MSB or LSB data |
| `profile` | `QuantProfile` | Quantization profile used |
| `context` | Generic | Original context from request |

The data is organized to match the computation unit's requirements: up to `maxFusedMatrix` matrices, each with `numMultipliers` parallel elements.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:18-24]()

---

## Pipeline Stage Details

### Stage 1: Request Splitting

The `stageSplitRequest` stage handles requests that exceed the DRAM transaction size by fragmenting them into multiple sub-requests.

```mermaid
graph TB
    INPUT["Input Request<br/>size_d elements"]
    
    CALC["Calculate num_fragments<br/>based on profile"]
    GENERATE["Generate Fragments<br/>Adjust addresses"]
    
    FRAG1["Fragment 0<br/>addr[k]"]
    FRAG2["Fragment 1<br/>addr[k] + 32B"]
    FRAGN["Fragment N-1<br/>addr[k] + (N-1)*32B"]
    
    INPUT --> CALC
    CALC --> GENERATE
    GENERATE --> FRAG1
    GENERATE --> FRAG2
    GENERATE --> FRAGN
    
    OUTPUT["Fragmented Requests<br/>Each fits in 1 transaction"]
    
    FRAG1 --> OUTPUT
    FRAG2 --> OUTPUT
    FRAGN --> OUTPUT
```

The fragmentation calculation depends on the quantization profile:

```
num_fragments = (bit_count * fused_mat * size_d) / (transaction_length * 8)
```

Where `transaction_length = 32 bytes`. For example, a request with 8-bit quantization, 1 fused matrix, and `size_d=64` requires `8 * 1 * 64 / 256 = 2` fragments.

Address computation for fragment `j` of channel `k`:
```
new_addr[k] = original_addr[(k + j * numChannel) / num_fragments] + 
              transaction_length * ((k + j * numChannel) % num_fragments)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:63-172]()

### Stage 2: Data Loading

The `stageLoadData` stage performs actual DRAM reads using `AXIDataLoader` instances, one per channel:

```mermaid
graph TB
    INPUT["Split Request<br/>Fragmented"]
    
    ADDRFIFO0["Address FIFO 0<br/>Depth 16"]
    ADDRFIFO1["Address FIFO 1"]
    ADDRFIFO2["Address FIFO 2"]
    ADDRFIFO3["Address FIFO 3"]
    
    LOADER0["AXIDataLoader 0"]
    LOADER1["AXIDataLoader 1"]
    LOADER2["AXIDataLoader 2"]
    LOADER3["AXIDataLoader 3"]
    
    RESPFIFO0["Response FIFO 0<br/>Depth 64"]
    RESPFIFO1["Response FIFO 1<br/>Depth 64"]
    RESPFIFO2["Response FIFO 2<br/>Depth 64"]
    RESPFIFO3["Response FIFO 3<br/>Depth 64"]
    
    SYNC["Synchronize Responses"]
    OUTPUT["LoadDataResults<br/>256-bit data[4]"]
    
    INPUT --> ADDRFIFO0
    INPUT --> ADDRFIFO1
    INPUT --> ADDRFIFO2
    INPUT --> ADDRFIFO3
    
    ADDRFIFO0 --> LOADER0
    ADDRFIFO1 --> LOADER1
    ADDRFIFO2 --> LOADER2
    ADDRFIFO3 --> LOADER3
    
    LOADER0 --> RESPFIFO0
    LOADER1 --> RESPFIFO1
    LOADER2 --> RESPFIFO2
    LOADER3 --> RESPFIFO3
    
    RESPFIFO0 --> SYNC
    RESPFIFO1 --> SYNC
    RESPFIFO2 --> SYNC
    RESPFIFO3 --> SYNC
    
    SYNC --> OUTPUT
    
    AXI["AXI4 Read Bus<br/>to DRAM"]
    LOADER0 -.-> AXI
    LOADER1 -.-> AXI
    LOADER2 -.-> AXI
    LOADER3 -.-> AXI
```

Key aspects:
- **Parallel channels**: Typically 4 channels (`numMatrixFetcherChannel=4`) for bandwidth
- **Deep response FIFOs**: 64-entry depth accommodates DRAM latency variations
- **Synchronization**: All channel responses must arrive before proceeding
- **Padding handling**: Channels beyond `num_addr` are marked as padding

The `context_fifo` (depth 16) stores request metadata separately, pushed only on the first fragment (`isFirst=true`) to avoid duplication across fragments.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:192-260]()

### Stage 3: Realignment

The `stageRealign` stage uses `FIFOUnalignedPop` to handle width mismatch between DRAM transaction width and computation requirements:

```mermaid
graph LR
    WRITE["Push Side<br/>256 bits/cycle<br/>(32B * 8 / gcdRWWidth per element)"]
    
    UFIFO["FIFOUnalignedPop<br/>Variable pop width"]
    
    READ["Pop Side<br/>Variable width<br/>(profile-dependent)"]
    
    WRITE --> UFIFO
    UFIFO --> READ
    
    PROFILE["Quantization Profile<br/>determines pop width"]
    PROFILE -.-> UFIFO
```

The GCD (greatest common divisor) of all possible read/write widths is computed to determine the element granularity:

```scala
gcdRWWidth = gcd(all possible read widths, write width)
```

For supported profiles (4-bit/1-fused, 6-bit/2-fused, 8-bit/1-fused) and `numMultipliers=16`, `maxFusedMatrix=8`:
- Possible read widths: 512 bits, 768 bits, 1024 bits
- Write width: 1024 bits (4 channels × 256 bits)
- `gcdRWWidth = 256 bits`

The pop width is set based on the profile:
```
num_pop = (bit_count * numMultipliers * maxFusedMatrix) / gcdRWWidth
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:262-331]()

### Stage 4: Bitwidth Conversion

The `stageBitwidthConvert` stage unpacks quantized data and positions bits correctly based on whether MSBs or LSBs are being fetched:

```mermaid
graph TB
    INPUT["Realigned Data<br/>Packed bits"]
    
    EXTRACT["Extract Elements<br/>Per profile layout"]
    
    BRANCH{"high_bits?"}
    
    MSB["Position as MSBs<br/>resizeLeft"]
    LSB["Position as LSBs<br/>resize"]
    
    OUTPUT["Response<br/>SFix vectors"]
    
    INPUT --> EXTRACT
    EXTRACT --> BRANCH
    BRANCH -->|True| MSB
    BRANCH -->|False| LSB
    MSB --> OUTPUT
    LSB --> OUTPUT
```

Element extraction follows a specific indexing pattern to account for fused matrices:

```
idxFrom = j * fused_mat + 
          (i / fused_mat) * (numMultipliers * fused_mat) + 
          (i % fused_mat)
```

Where:
- `i` indexes `maxFusedMatrix` (0-7)
- `j` indexes `numMultipliers` (0-15)

For `high_bits=true`, data is left-aligned (MSBs) using `resizeLeft`. For `high_bits=false`, data is right-aligned (LSBs) using `resize`.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:333-363]()

---

## Supported Quantization Profiles

The MatrixFetcher supports specific quantization configurations optimized for hardware efficiency:

| bit_count | fused_mat | Description | Total bits | Transaction usage |
|-----------|-----------|-------------|------------|-------------------|
| 4 | 1 | 4-bit single matrix | 512 bits | 2 elements per 256-bit |
| 6 | 2 | 6-bit dual-fused | 768 bits | 3 elements per 256-bit |
| 8 | 1 | 8-bit single matrix | 1024 bits | 4 elements per 256-bit |

These profiles are defined in `supportedProfiles` array. The hardware asserts if an unsupported profile is used.

**Fused matrices**: Multiple matrices are interleaved in memory for efficient access when computing attention across multiple heads simultaneously. The `fused_mat` parameter indicates how many matrices are packed together.

**Progressive quantization flow**:
1. Initial fetch: `high_bits=true`, `bit_count=4` (MSBs only)
2. If confidence low: `high_bits=false`, `bit_count=4` (LSBs)
3. Combined result: 8-bit precision

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:36-52](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:84-103]()

---

## Data Flow Example

Consider a request with profile `(8, 1)`, `size_d=32`, 4 channels:

```mermaid
graph TB
    REQ["Request:<br/>4 addresses<br/>size_d=32<br/>8-bit, 1-fused"]
    
    SPLIT["No splitting needed<br/>(8*1*32 = 256 bytes = 1 txn)"]
    
    LOAD0["AXI Load Ch0:<br/>32B @ addr[0]"]
    LOAD1["AXI Load Ch1:<br/>32B @ addr[1]"]
    LOAD2["AXI Load Ch2:<br/>32B @ addr[2]"]
    LOAD3["AXI Load Ch3:<br/>32B @ addr[3]"]
    
    COMBINE["Combine:<br/>128B total<br/>1024 bits"]
    
    REALIGN["Realign:<br/>Pop 1024 bits<br/>(4 * 256-bit elements)"]
    
    UNPACK["Unpack 8-bit values:<br/>128 elements<br/>(16 multipliers * 8 matrices)"]
    
    RESP["Response:<br/>data[8][16]"]
    
    REQ --> SPLIT
    SPLIT --> LOAD0
    SPLIT --> LOAD1
    SPLIT --> LOAD2
    SPLIT --> LOAD3
    
    LOAD0 --> COMBINE
    LOAD1 --> COMBINE
    LOAD2 --> COMBINE
    LOAD3 --> COMBINE
    
    COMBINE --> REALIGN
    REALIGN --> UNPACK
    UNPACK --> RESP
```

The 128 bytes from DRAM are reorganized into a `[8][16]` array where:
- First index `[i]` represents fused matrix (0-7, though only index 0 used for single matrix)
- Second index `[j]` represents parallel multiplier (0-15)

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:27-363]()

---

## Integration Points

### SpAttenController Integration

The MatrixFetcher is instantiated twice in `SpAttenController`:
- `key_fetcher`: Loads key matrices for attention score computation
- `value_fetcher`: Loads value matrices for final attention output

**Sources**: [README.md:96-101]()

### AXI4 Bus Interface

Each MatrixFetcher channel uses an `Axi4ReadOnly` bus configured via `config.dramBusConfig`. The buses connect to the DRAM simulation layer (Ramulator2 via DPI) during testing.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:31-31]()

### Context Flow

The generic `TContext` type allows upstream components to thread arbitrary metadata through the MatrixFetcher. This enables correlation of responses with original requests without external tracking.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:8-8](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:174-182]()

---

## Performance Characteristics

### Throughput

Maximum throughput achieved when:
- All channels active (`num_addr = numMatrixFetcherChannel`)
- Requests don't require splitting
- DRAM can sustain 4 × 32B per cycle (128 GB/s at 250 MHz)

### Latency

Total latency breakdown:
- **Request splitting**: 1 cycle (combinational)
- **Address FIFO**: Variable (typically 1 cycle when not full)
- **AXI transaction**: ~100-300 cycles (DRAM latency dependent)
- **Response FIFO**: 1 cycle
- **Realignment**: 1-2 cycles
- **Bitwidth conversion**: 1 cycle (combinational)

Deep FIFOs (16 for addresses, 64 for responses) allow pipelining multiple requests to hide latency.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:203-204]()

---

## Component Dependencies

The MatrixFetcher uses several utility components:

| Component | Purpose | Reference |
|-----------|---------|-----------|
| `AXIDataLoader` | AXI4 read transaction generator | See [Memory System](#4.3) |
| `FIFOUnalignedPop` | Variable-width FIFO | See [Utility Components](#4.5) |
| `StreamFifo` | Standard streaming FIFO | SpinalHDL library |
| `QuantProfile` | Quantization parameters bundle | Configuration System |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:197-197](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:288-288]()

---

# Page: Compute Units

# Compute Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](spatten_hardware/hardware/src/main/scala/spatten/BMR.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala](spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala](spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala](spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala)

</details>



This page documents the computational units that perform arithmetic operations in the SpAtten hardware accelerator. These units implement the core mathematical operations of the attention mechanism: query-key dot products, score normalization, and attention-weighted value aggregation.

For information about the overall hardware pipeline and how these units are orchestrated, see [SpAttenController](#4.2.1). For memory access operations, see [Matrix Fetcher](#4.2.3).

## Overview

The SpAtten accelerator includes three primary compute units that implement the attention calculation:

| Component | Operation | Input | Output | Implementation |
|-----------|-----------|-------|--------|----------------|
| `DotProduct` | Q·K computation | Query vector + Key matrix | Attention scores | BMR with addition reduction |
| `Softmax` | Score normalization | Raw scores | Normalized probabilities | Currently passthrough (dummy) |
| `MultiplyValue` | Attention·V computation | Scores + Value matrix | Weighted aggregation | BMR with accumulation |

These units share a common underlying primitive called **BMR** (Broadcast-Multiply-Reduce) that provides a configurable pattern for parallel multiply-accumulate operations. The BMR primitive is instantiated with different configurations for dot product versus value multiplication, enabling hardware reuse while supporting different dataflow patterns.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:1-62](), [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:1-67](), [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:1-136]()

## BMR Primitive: Broadcast-Multiply-Reduce

### Architecture

The BMR primitive implements a three-stage pipeline that broadcasts inputs, performs parallel multiplications, and hierarchically reduces results. This pattern is fundamental to both dot product and weighted sum operations.

```mermaid
graph TB
    subgraph "BMR Three-Stage Pipeline"
        INPUT["BMR.Request<br/>src1[sizeIn]<br/>src2[numMultipliers]<br/>num_broadcast"]
        
        subgraph Stage1["Stage 1: Broadcast"]
            BROADCAST["Broadcast Component<br/>Replicate src1 elements"]
            REVBIT1["Optional Bit-Reversal<br/>Permutation"]
        end
        
        subgraph Stage2["Stage 2: Parallel Multiply"]
            ALUARRAY["ALUArray<br/>numMultipliers ALUs<br/>aluName operation"]
        end
        
        subgraph Stage3["Stage 3: Hierarchical Reduce"]
            REVBIT2["Optional Bit-Reversal<br/>Permutation"]
            REDTREE["ReductionTree<br/>Apply reduceFunc"]
        end
        
        OUTPUT["BMR.Response<br/>results[sizeOut]"]
    end
    
    INPUT --> BROADCAST
    BROADCAST --> REVBIT1
    REVBIT1 --> ALUARRAY
    ALUARRAY --> REVBIT2
    REVBIT2 --> REDTREE
    REDTREE --> OUTPUT
    
    style BROADCAST fill:#f9f9f9
    style ALUARRAY fill:#f9f9f9
    style REDTREE fill:#f9f9f9
```

**Diagram: BMR Three-Stage Pipeline Architecture**

The BMR configuration determines the behavior of each stage:

- **`numMultipliers`**: Total number of parallel ALUs (must be power of 2)
- **`minBroadcast`**: Minimum broadcast factor (determines `sizeIn = numMultipliers / minBroadcast`)
- **`maxBroadcast`**: Maximum broadcast factor (determines `sizeOut`)
- **`aluName`**: ALU operation (e.g., `"FixedMult"` for multiplication)
- **`reduceFunc`**: Reduction function (e.g., addition: `(x, y) => x + y`)
- **`useRevbit`**: Enable bit-reversal permutation for data reordering

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:8-33]()

### Stage Details

#### Stage 1: Broadcast

The broadcast stage replicates elements from `src1` according to `num_broadcast`. The `Broadcast` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-93]() handles dynamic broadcast factors between `minBroadcast` and `maxBroadcast`.

When `useRevbit=true`, a bit-reversal permutation is applied [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:59-65, 75-80]() to reorder data elements. This is used by `MultiplyValue` to achieve the correct data layout for reduction.

#### Stage 2: ALU Array

The `ALUArray` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:95-111]() instantiates `numMultipliers` parallel ALUs that execute the configured operation (typically fixed-point multiplication). Each ALU computes `src1[i] ⊗ src2[i]` where ⊗ is the specified operation.

#### Stage 3: Reduction Tree

The `ReductionTree` [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:113-134]() hierarchically applies the `reduceFunc` to produce the final output. For addition reduction, this implements a tree-adder structure that sums groups of multiplier results.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-136]()

## DotProduct Unit

The `DotProduct` component computes attention scores by calculating dot products between a query vector and multiple key vectors.

### Configuration

```mermaid
graph LR
    subgraph "DotProduct BMR Configuration"
        CONFIG["BMR.Config<br/>numMultipliers<br/>minBroadcast = numMultipliers/sizeD<br/>maxBroadcast = numMultipliers/minD<br/>useRevbit = false<br/>aluName = FixedMult<br/>reduceFunc = addition"]
    end
    
    subgraph "Request Flow"
        REQ["DotProduct.Request<br/>query[sizeD]<br/>key[numMultipliers]<br/>size_d"]
        BMRREQ["BMR.Request<br/>src1 ← query<br/>src2 ← key<br/>num_broadcast ← numMultipliers/sizeD"]
    end
    
    subgraph "Response Flow"
        BMRRESP["BMR.Response<br/>results[numMultipliers/minD]"]
        RESP["DotProduct.Response<br/>results[numSoftMaxUnit]"]
    end
    
    REQ --> BMRREQ
    CONFIG --> BMRREQ
    BMRREQ --> BMRRESP
    BMRRESP --> RESP
```

**Diagram: DotProduct BMR Configuration and Dataflow**

### Operation

The dot product operation computes `Q·K^T` where:
- Query `Q` is a vector of dimension `sizeD`
- Keys `K` form a matrix with `numMultipliers` elements (representing multiple key vectors)

The BMR configuration broadcasts each query element to match against multiple key elements, multiplies them, and reduces by summation to produce dot products. The output dimension is `numSoftMaxUnit`, which equals `numMultipliers/minD`.

**Key Implementation Detail:** The `num_broadcast` parameter is hardcoded to `numMultipliers/sizeD` [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:51](), though the comment notes it should ideally use the dynamic `size_d` value to support variable embedding dimensions.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:22-62]()

## Softmax Unit

The `Softmax` component is responsible for normalizing attention scores into probabilities. However, the current implementation is a **dummy passthrough** module due to floating-point IP limitations in Verilator simulation.

### Current Implementation

```scala
// Lines 17-34 of Softmax.scala
io.resp.translateFrom(io.req) { (to, from) => 
    to.fragment.results := from.fragment.data
    to.fragment.context := from.fragment.context
    to.last := from.last
}
```

The current implementation simply copies input data to output without any transformation [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:30-34](). The component accepts `Vec(genFix(), numSoftMaxUnit)` as input and produces the same structure as output.

### Planned Implementation

The file contains a commented-out implementation [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:35-195]() that would perform true softmax computation:

```mermaid
graph TB
    INPUT["Input Data<br/>data[numSoftMaxUnit]"]
    
    subgraph "Softmax Pipeline (Commented Out)"
        FINDMAX["Stage 1: Find Maximum<br/>StreamStatistics with Max"]
        SUBTRACT["Stage 2: Subtract Max<br/>Stabilize for exponent"]
        EXPLUT["Stage 3: Exponent LUT<br/>Split into top/bottom bits"]
        MULT["Stage 4: Multiply<br/>Combine exp parts"]
        SUM["Stage 5: Compute Sum<br/>StreamStatistics with Add"]
        DIV["Stage 6: Divide<br/>Normalize by sum"]
    end
    
    OUTPUT["Output Probabilities<br/>results[numSoftMaxUnit]"]
    CURRENT["Current: Direct Passthrough"]
    
    INPUT --> FINDMAX
    FINDMAX --> SUBTRACT
    SUBTRACT --> EXPLUT
    EXPLUT --> MULT
    MULT --> SUM
    SUM --> DIV
    DIV --> OUTPUT
    
    INPUT -.Actual.-> CURRENT
    CURRENT -.Implementation.-> OUTPUT
    
    style CURRENT fill:#f9f9f9
```

**Diagram: Softmax Implementation (Planned vs. Current)**

The commented implementation includes:
- **`StreamStatistics`** helper for computing max/sum over streaming data
- **Exponent LUTs** for computing e^x using table lookup
- **ALUArray** for parallel arithmetic operations

**Area/Power Consideration:** External area and power numbers are used to evaluate the cost of softmax in the overall design, even though the functional implementation is disabled [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:18-19]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:1-196]()

## MultiplyValue Unit

The `MultiplyValue` component performs the final attention computation by multiplying normalized attention scores with value vectors to produce the weighted output.

### Architecture

```mermaid
graph TB
    INPUT["MultiplyValue.Request<br/>scores[numSoftMaxUnit]<br/>values[numMultipliers]<br/>size_d"]
    
    subgraph "BMR Stage"
        BMRCONFIG["BMR.Config<br/>minBroadcast = minD<br/>maxBroadcast = sizeD<br/>useRevbit = true"]
        BMR["BMR Instance<br/>src1 ← scores<br/>src2 ← values<br/>num_broadcast ← size_d"]
        BMROUT["BMR Output<br/>partial_results[sizeD]"]
    end
    
    subgraph "Accumulation Stage"
        SUMREGS["Sum Registers<br/>sum[sizeD]"]
        ACCUM["Accumulator Logic<br/>sum[i] += partial_results[i]"]
        LASTCHECK{"context.last?"}
    end
    
    OUTPUT["MultiplyValue.Response<br/>results[sizeD]"]
    
    INPUT --> BMR
    BMRCONFIG --> BMR
    BMR --> BMROUT
    BMROUT --> ACCUM
    ACCUM --> SUMREGS
    SUMREGS --> ACCUM
    ACCUM --> LASTCHECK
    LASTCHECK -->|Yes| OUTPUT
    LASTCHECK -->|No| SUMREGS
    
    style BMR fill:#f9f9f9
    style ACCUM fill:#f9f9f9
```

**Diagram: MultiplyValue Architecture with BMR and Accumulation**

### Configuration Differences from DotProduct

The `MultiplyValue` BMR configuration differs critically from `DotProduct`:

| Parameter | DotProduct | MultiplyValue | Reason |
|-----------|------------|---------------|--------|
| `minBroadcast` | `numMultipliers/sizeD` | `minD` | Different broadcast pattern |
| `maxBroadcast` | `numMultipliers/minD` | `sizeD` | Different reduction pattern |
| `useRevbit` | `false` | `true` | Requires data reordering for correct reduction |
| `src1` | Query vector | Attention scores | Different operands |
| `src2` | Key vectors | Value vectors | Different operands |

The `useRevbit=true` setting is essential for `MultiplyValue` [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:34]() because it ensures the broadcast and reduction stages operate on the correct data layout for computing weighted sums across the embedding dimension.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:31-45]()

### Accumulation Mechanism

The accumulation stage [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:47-66]() maintains running sums across multiple input fragments:

```scala
// Simplified from lines 50-60
val sum = Vec(Reg(genFix()) init(0), sizeD)

when (input.fire) {
    for (i <- 0 until sizeD) {
        when (input.context.last) {
            sum(i) := 0  // Reset on last fragment
        } otherwise {
            sum(i) := sum(i) + input.results(i)  // Accumulate
        }
    }
}
```

This accumulation is necessary because the attention computation may process keys/values in multiple batches (fragments). Each fragment contributes a partial sum, and the final result is only output when `context.last=true` [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:62]().

The output combines the accumulated sum with the current fragment's result: `output = sum + partial_results` [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:63]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:47-67]()

## Data Type Considerations

All compute units operate on fixed-point arithmetic using `genFix()` from the global `SpAttenConfig`. The fixed-point representation enables:

- Hardware-efficient multiply-accumulate operations
- Deterministic simulation in Verilator
- Area/power advantages over floating-point

The softmax unit's passthrough implementation is a direct consequence of this choice, as true softmax requires exponential and division operations that are challenging in fixed-point. The external evaluation approach allows the design to proceed with fixed-point arithmetic while accounting for the cost of softmax through separate analysis.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:10-19](), [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:6-16](), [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:7-14]()

---

# Page: Buffer Management

# Buffer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala](spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala)

</details>



## Purpose and Scope

This document describes the buffer management system in the SpAtten hardware accelerator, which provides temporary storage for key and value matrices during attention computation. The buffer management system consists of two main components: `BufferManager` for allocation/deallocation of buffer regions, and `Buffer` for actual data storage with multi-ported access.

For information about how buffers are accessed during computation, see [Compute Units](#4.2.4). For details on how data is loaded into buffers from DRAM, see [Matrix Fetcher](#4.2.3).

---

## System Overview

The buffer management system implements a two-level hierarchy to efficiently manage temporary storage of key and value matrices in the SpAtten pipeline. The system prevents memory fragmentation while supporting concurrent allocation, access, and deallocation operations.

### Component Hierarchy

```mermaid
graph TB
    subgraph SpAttenController["SpAttenController Pipeline"]
        MATFETCH["MatrixFetcher"]
        DOTPROD["DotProduct"]
        MULTVAL["MultiplyValue"]
    end
    
    subgraph BufferManagement["Buffer Management System"]
        BUFMGR_K["BufferManager (Key)"]
        BUFMGR_V["BufferManager (Value)"]
        BUF_K["Buffer (Key)"]
        BUF_V["Buffer (Value)"]
    end
    
    subgraph Storage["Physical Storage"]
        MBRAM_K["MultiBankRAM (Key Data)"]
        MBRAM_V["MultiBankRAM (Value Data)"]
    end
    
    MATFETCH -->|"alloc_req/alloc_resp"| BUFMGR_K
    MATFETCH -->|"alloc_req/alloc_resp"| BUFMGR_V
    MATFETCH -->|"write_req/write_data"| BUF_K
    MATFETCH -->|"write_req/write_data"| BUF_V
    
    DOTPROD -->|"read_req/read_data"| BUF_K
    MULTVAL -->|"read_req/read_data"| BUF_V
    
    DOTPROD -->|"release_req"| BUFMGR_K
    MULTVAL -->|"release_req"| BUFMGR_V
    
    BUF_K --> MBRAM_K
    BUF_V --> MBRAM_V
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](), [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala](), [README.md:100]()

The system separates concerns into two components:

| Component | Responsibility | Key Features |
|-----------|---------------|--------------|
| `BufferManager` | Allocation/deallocation of buffer regions | Handle-based tracking, circular buffer management, prevents fragmentation |
| `Buffer` | Multi-ported data storage and access | Tag matching, rollback support, banked RAM for parallelism |

---

## BufferManager: Allocation and Deallocation

The `BufferManager` component [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:33-187]() manages allocation and deallocation of buffer space using a handle-based system. It maintains a circular buffer structure with head/tail pointers to track available space.

### Configuration Parameters

```mermaid
graph LR
    CONFIG["BufferManager.Config"]
    
    CONFIG --> CAPACITY["capacity: Int<br/>Total buffer size in lines"]
    CONFIG --> MAXREQ["maxReq: Int<br/>Maximum concurrent requests"]
    
    CAPACITY --> GENSIZE["genSize(): UInt<br/>log2Up(capacity+1) bits"]
    CAPACITY --> GENADDR["genAddr(): UInt<br/>log2Up(capacity) bits"]
    MAXREQ --> GENHANDLE["genHandle(): UInt<br/>log2Up(maxReq) bits"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:8-12]()

### State Management

The `BufferManager` maintains several key state variables [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:58-66]():

| State Variable | Type | Purpose |
|----------------|------|---------|
| `tags` | `Mem(Tag(), maxReq)` | Metadata for each allocated region |
| `tags_diff` | `MultiPortRAM(TagDiff(), maxReq)` | Release status tracking |
| `tags_head/tail` | `Counter(0 until maxReq)` | Circular queue of allocation handles |
| `tags_occupancy` | `UInt` | Number of active allocations |
| `buf_head/tail` | `UInt` | Circular buffer space pointers |
| `buf_occupancy` | `UInt` | Currently allocated buffer space |

### Allocation Flow

```mermaid
graph TB
    ALLOC_REQ["io.alloc_req<br/>(size, context)"]
    
    CHECK_SPACE{"Space available?<br/>tags_occupancy < maxReq<br/>buf_occupancy + size <= capacity"}
    
    WRITE_TAG["Write Tag to tags[tags_tail]:<br/>- released_diff<br/>- start_addr = buf_tail<br/>- size"]
    
    UPDATE_STATE["Update State:<br/>- tags_tail++<br/>- buf_tail += size<br/>- tags_occupancy++<br/>- buf_occupancy += size"]
    
    ALLOC_RESP["io.alloc_resp<br/>(start_addr, size, handle, context)"]
    
    STALL["Stall request"]
    
    ALLOC_REQ --> CHECK_SPACE
    CHECK_SPACE -->|Yes| WRITE_TAG
    CHECK_SPACE -->|No| STALL
    WRITE_TAG --> UPDATE_STATE
    UPDATE_STATE --> ALLOC_RESP
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:96-123]()

The allocation process:
1. Checks if sufficient space exists (`buf_occupancy + size <= capacity`) and handle slots are available (`tags_occupancy < maxReq`)
2. Writes a `Tag` entry containing `start_addr`, `size`, and `released_diff` to `tags[tags_tail]` [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:102-106]()
3. Increments `tags_tail` and `buf_tail`, updates occupancy counters
4. Returns `handle` (equal to `tags_tail` before increment) for later deallocation

### Deallocation and Recycling

The `BufferManager` uses a two-phase release mechanism to support concurrent operations:

```mermaid
graph TB
    subgraph Release["Release Phase"]
        REL_REQ["io.release_req<br/>(handle)"]
        REL_RESP["io.release_resp<br/>(handle)"]
        FLIP_BIT["Flip released_diff bit<br/>in tags_diff[handle]"]
        
        REL_REQ --> FLIP_BIT
        FLIP_BIT --> REL_RESP
    end
    
    subgraph Recycle["Recycle Phase (Background)"]
        CHECK_HEAD["Check tags_head:<br/>released_diff XOR match?"]
        RECLAIM["Reclaim space:<br/>- tags_head++<br/>- buf_head += size<br/>- occupancy--"]
        
        CHECK_HEAD -->|Released| RECLAIM
        CHECK_HEAD -->|Not Released| WAIT["Wait"]
    end
    
    FLIP_BIT -.Marks for recycling.-> CHECK_HEAD
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:125-184]()

The release mechanism works as follows:

1. **Release Phase** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:125-167](): Client requests release via `io.release_req` with a handle. The manager flips the `released_diff` bit in `tags_diff[handle]`, marking the region for recycling.

2. **Recycle Phase** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:169-184](): Background logic continuously checks if `tags[tags_head].released_diff XOR tags_diff[tags_head].released_diff` is true, indicating the head allocation has been released. When true, it reclaims the space by incrementing `buf_head` and `tags_head`.

This design ensures in-order recycling (preventing fragmentation) while allowing out-of-order releases.

---

## Buffer: Multi-Ported Storage

The `Buffer` component [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:52-285]() provides multi-ported read/write access to stored data with tag-based validation and rollback support.

### Buffer Configuration

```mermaid
graph TB
    CONFIG["Buffer.Config[T, TTag, TWriteContext, TReadContext]"]
    
    CONFIG --> TYPE["Type Parameters:<br/>- genT: Data element type<br/>- genTag: Tag type for validation<br/>- genWriteContext: Write metadata<br/>- genReadContext: Read metadata"]
    
    CONFIG --> SIZE["Size Parameters:<br/>- sizeLine: Elements per line<br/>- numLines: Total lines<br/>- numBanks: Banking factor"]
    
    CONFIG --> PORTS["Port Configuration:<br/>- numWritePorts<br/>- numReadPorts"]
    
    CONFIG --> INIT["Optional Initialization:<br/>- initT: Initial data<br/>- initTag: Initial tags"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:7-23]()

### Internal Architecture

The `Buffer` uses separate RAM instances for data bits and tags to support efficient multi-port access:

```mermaid
graph TB
    subgraph BufferInternal["Buffer Internal Structure"]
        WRITE_PORTS["Write Ports<br/>(write_req, write_data)"]
        READ_PORTS["Read Ports<br/>(read_req, read_data)"]
        
        subgraph DataRAMs["Data RAMs (per bit)"]
            RAM_BIT0["MultiBankRAM[0]<br/>(LSB)"]
            RAM_BITN["MultiBankRAM[n-1]<br/>(MSB)"]
        end
        
        TAG_RAM["MultiBankRAM<br/>(Tags)"]
        
        WRITE_PORTS -->|"Bit-sliced write"| RAM_BIT0
        WRITE_PORTS -->|"Bit-sliced write"| RAM_BITN
        WRITE_PORTS -->|"Tag write"| TAG_RAM
        
        TAG_RAM -->|"Tag validation"| READ_PORTS
        RAM_BIT0 -->|"Data assembly"| READ_PORTS
        RAM_BITN -->|"Data assembly"| READ_PORTS
    end
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-88]()

The buffer creates:
- One `MultiBankRAM` instance per data bit [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-83]()
- One `MultiBankRAM` instance for tags [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:85-88]()
- All RAMs operate in lockstep mode for consistent read/write operations

### Write Path

```mermaid
graph TB
    WRITE_REQ["io.write_req[portId]<br/>(start_addr, size, addr_inc, mask, tag)"]
    WRITE_DATA["io.write_data[portId]<br/>(data[sizeLine], last)"]
    
    OFFSET_REG["offset: Reg<br/>(tracks current position)"]
    SIZE_COUNTER["size: Counter<br/>(counts written lines)"]
    
    FORK["StreamFork<br/>(widthOf(genT) + 1 streams)"]
    
    BIT_RAMS["Data RAMs<br/>(bit-sliced writes)"]
    TAG_RAM["Tag RAM<br/>(tag writes)"]
    
    WRITE_REQ --> OFFSET_REG
    WRITE_DATA --> SIZE_COUNTER
    WRITE_DATA --> FORK
    
    FORK -->|"Per-bit data"| BIT_RAMS
    FORK -->|"Tag"| TAG_RAM
    
    OFFSET_REG -->|"start_addr + offset"| BIT_RAMS
    OFFSET_REG -->|"start_addr + offset"| TAG_RAM
    
    SIZE_COUNTER -->|"last signal"| WRITE_REQ
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:90-147]()

The write path [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:90-147]():
1. Maintains `offset` and `size` registers to track write progress [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:95-108]()
2. Forks the write data stream to each bit-sliced RAM and the tag RAM [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:112]()
3. Writes data with mask support [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:118-122]() and corresponding tags [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:131-136]()
4. Increments offset by `addr_inc` on each write [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:105]()
5. Completes when `last` flag is set on `write_data` [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:101-107]()

### Read Path with Tag Validation

The read path implements a sophisticated three-stage pipeline with tag validation and rollback support:

```mermaid
graph TB
    subgraph StageGenReq["Stage 1: Generate Requests"]
        READ_REQ["io.read_req[portId]<br/>(start_addr, size, tag)"]
        SIZE_CTR["size: Counter<br/>(iterate through addresses)"]
        GEN_REQ["Generated Request:<br/>- addr = start_addr + size<br/>- tag<br/>- rollback_flag<br/>- last"]
    end
    
    subgraph StageSendReq["Stage 2: Send Requests (with Rollback)"]
        FIFO["Request FIFO<br/>(depth=16)"]
        HEAD_COMMIT["head_commit<br/>(recycled entries)"]
        HEAD_ISSUE["head_issue<br/>(issued entries)"]
        ROLLBACK_FLAG["rollback_flag<br/>(toggle on mismatch)"]
        
        FORK_SEND["StreamFork to RAMs"]
    end
    
    subgraph StageResp["Stage 3: Response & Validation"]
        TAG_CHECK["Tag Match:<br/>rollback_flag match?<br/>tag match?"]
        NEED_ROLLBACK["need_rollback<br/>decision"]
        READ_DATA["io.read_data[portId]<br/>(data, context, last)"]
    end
    
    READ_REQ --> SIZE_CTR
    SIZE_CTR --> GEN_REQ
    GEN_REQ --> FIFO
    
    FIFO --> HEAD_ISSUE
    HEAD_ISSUE --> FORK_SEND
    FORK_SEND --> TAG_CHECK
    
    TAG_CHECK -->|Match| READ_DATA
    TAG_CHECK -->|Mismatch| NEED_ROLLBACK
    
    NEED_ROLLBACK -->|Rollback| ROLLBACK_FLAG
    ROLLBACK_FLAG -->|Update| HEAD_ISSUE
    
    READ_DATA -->|Commit| HEAD_COMMIT
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:149-284]()

#### Stage 1: Request Generation [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:150-178]()

Generates sequential read requests by iterating through addresses from `start_addr` to `start_addr + size - 1`. Each request includes the read tag and a `last` flag.

#### Stage 2: Request Buffering with Rollback [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:180-243]()

Implements a speculative issue mechanism:
- Maintains a FIFO of pending requests [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:196]()
- Tracks `head_commit` (confirmed valid), `head_issue` (speculatively issued), and `tail` (next free) pointers [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:188-191]()
- On tag mismatch, rolls back `head_issue` to `head_commit` and toggles `rollback_flag` [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:209-215]()
- Forks requests to all bit-sliced data RAMs and tag RAM [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:224-242]()

#### Stage 3: Response Validation [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:245-284]()

Performs tag validation on responses:
1. Checks `rollback_flag` matches between request and current state [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:257]()
2. Validates tag using `funcMatchTag` callback [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:258]()
3. On mismatch, triggers rollback via `input_need_rollback` signal [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:266-269]()
4. Discards mismatched responses [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:277]()
5. Assembles bit-sliced data back into elements [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:279]()

This rollback mechanism allows the buffer to handle concurrent writes to the same address space, ensuring read consistency even when tags are updated mid-read.

---

## Integration with Pipeline

The buffer management system integrates with the SpAtten pipeline through well-defined interfaces:

### Matrix Fetcher Integration

```mermaid
graph LR
    MATFETCH["MatrixFetcher"]
    
    subgraph Allocation["Allocation Phase"]
        ALLOC["1. alloc_req<br/>(size)"]
        RESP["2. alloc_resp<br/>(start_addr, handle)"]
    end
    
    subgraph Writing["Writing Phase"]
        WRITE_REQ["3. write_req<br/>(start_addr, size, tag)"]
        WRITE_DATA["4. write_data<br/>(data vectors)"]
    end
    
    MATFETCH --> ALLOC
    ALLOC --> RESP
    RESP --> WRITE_REQ
    WRITE_REQ --> WRITE_DATA
```

The `MatrixFetcher` [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala]():
1. Requests buffer allocation before fetching from DRAM
2. Receives `start_addr` and `handle` for the allocated region
3. Streams fetched data into the buffer via `write_req`/`write_data`
4. Passes the `handle` to compute units for later deallocation

### Compute Unit Integration

```mermaid
graph LR
    COMPUTE["DotProduct / MultiplyValue"]
    
    subgraph Reading["Reading Phase"]
        READ_REQ["1. read_req<br/>(start_addr, size, tag)"]
        READ_DATA["2. read_data<br/>(data vectors)"]
    end
    
    subgraph Release["Release Phase"]
        RELEASE["3. release_req<br/>(handle)"]
    end
    
    COMPUTE --> READ_REQ
    READ_REQ --> READ_DATA
    READ_DATA --> COMPUTE
    COMPUTE --> RELEASE
```

Compute units (`DotProduct`, `MultiplyValue`):
1. Read data from buffers using `start_addr` and `size` provided by upstream stages
2. Provide a `tag` for validation (e.g., request ID)
3. Release the buffer via `handle` once computation completes

---

## Configuration in SpAttenController

The `SpAttenController` [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala]() instantiates separate buffer management systems for keys and values:

| Buffer System | Purpose | Typical Size |
|--------------|---------|--------------|
| Key Buffer | Stores key matrices for Q*K computation | Determined by `config.buffer.key` |
| Value Buffer | Stores value matrices for Prob*V computation | Determined by `config.buffer.value` |

Both systems use the same `Buffer` and `BufferManager` components but with independent allocation state, allowing concurrent key and value operations without interference.

**Sources:** [README.md:100](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala]()

---

## Key Design Features

The buffer management system implements several important design patterns:

| Feature | Implementation | Benefit |
|---------|---------------|----------|
| **Circular Buffer Management** | Head/tail pointers with wraparound [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:61-83]() | Prevents fragmentation, maximizes utilization |
| **Handle-Based Allocation** | Return opaque handles instead of raw addresses [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:20]() | Allows out-of-order release with in-order recycling |
| **Tag-Based Validation** | Each buffer line has an associated tag [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:85-88]() | Detects stale reads from concurrent writes |
| **Rollback Support** | Speculative issue with rollback on tag mismatch [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:180-243]() | Maintains consistency without blocking |
| **Bit-Sliced Storage** | Separate RAM per data bit [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-83]() | Enables efficient multi-port access via banking |
| **Mask-Based Writes** | Per-bit write masks [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:29]() | Supports partial updates (e.g., progressive quantization) |

These features enable efficient, concurrent buffer operations while maintaining data consistency across the multi-stage SpAtten pipeline.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](), [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv](spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv)
- [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp](spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp)
- [spatten_hardware/hardware/ramulator_config.yaml](spatten_hardware/hardware/ramulator_config.yaml)

</details>



This document describes the memory system architecture of the SpAtten hardware accelerator, focusing on the DRAM interface, DPI bridge for simulation, and integration with the Ramulator2 memory simulator. The memory system is responsible for transferring key and value matrices between off-chip DRAM and on-chip buffers during attention computation.

For information about the Matrix Fetcher component that initiates memory requests, see [Matrix Fetcher](#4.2.3). For details on buffer management and on-chip storage, see [Buffer Management](#4.2.5).

## Memory System Architecture

The SpAtten memory system consists of three layers: the hardware AXI4 interface, the DPI bridge for simulation, and the Ramulator2 memory timing model.

### System Overview Diagram

```mermaid
graph TB
    subgraph "SpAtten Hardware (RTL)"
        MATFETCH["MatrixFetcher"]
        AXI4LOADER["AXIDataLoader<br/>DMA Engine"]
        AXI4IF["AXI4 Read Interface<br/>256-bit data width"]
    end
    
    subgraph "Simulation Bridge (DPI-C)"
        DPIDRIVER["DRAMSimDPIDriver.sv<br/>SystemVerilog Module"]
        DPIC["DPI-C Interface<br/>C Function Calls"]
    end
    
    subgraph "Memory Simulator (C++)"
        DPIOBJ["DRAMSimDPIDriver<br/>C++ Object"]
        FRONTEND["Ramulator Frontend<br/>Request Handler"]
        MEMSYS["Memory System<br/>Timing Model"]
        MEMCONTENT["Memory Content<br/>std::map storage"]
    end
    
    subgraph "Configuration"
        RAMCONFIG["ramulator_config.yaml<br/>HBM2 Parameters"]
    end
    
    MATFETCH --> AXI4LOADER
    AXI4LOADER --> AXI4IF
    AXI4IF -->|"dram_req/resp<br/>valid/ready/payload"| DPIDRIVER
    
    DPIDRIVER -->|"DRAMSimDPIDriverPushRequest<br/>DRAMSimDPIDriverPopResponse<br/>DRAMSimDPIDriverTick"| DPIC
    
    DPIC --> DPIOBJ
    DPIOBJ --> FRONTEND
    FRONTEND --> MEMSYS
    DPIOBJ --> MEMCONTENT
    
    RAMCONFIG -.loads.-> MEMSYS
    
    style DPIDRIVER fill:#ffcccc
    style DPIOBJ fill:#ccccff
    style MEMSYS fill:#ccffcc
```

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv:1-98](), [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:12-120]()

The memory system uses a three-layer architecture to enable realistic DRAM simulation during hardware verification. The hardware layer generates memory requests via AXI4, the DPI bridge translates between SystemVerilog and C++, and Ramulator2 models realistic HBM2 memory timing.

## DRAM Interface Protocol

The SpAtten hardware interfaces with DRAM through a custom protocol implemented by the `DRAMSimDPIDriver` module. This protocol provides a simplified request-response interface that is bridged to the full Ramulator2 memory system.

### Request-Response Protocol Diagram

```mermaid
sequenceDiagram
    participant HW as "Hardware (AXI4DataLoader)"
    participant DPI as "DRAMSimDPIDriver.sv"
    participant CPP as "DRAMSimDPIDriver C++"
    participant RAM as "Ramulator2"
    
    Note over HW,RAM: Request Phase
    HW->>DPI: dram_req_valid=1<br/>addr, data, is_write
    
    alt DPI Ready (no pending request)
        DPI->>CPP: DRAMSimDPIDriverPushRequest()
        alt CPP Accepts (< MAX_PENDING_REQS)
            CPP->>RAM: receive_external_requests()
            CPP-->>DPI: return 0 (success)
            DPI-->>HW: dram_req_ready=1
        else CPP Queue Full
            CPP-->>DPI: return -1 (retry)
            Note over DPI: Store in pending_req
            DPI-->>HW: dram_req_ready=0
        end
    else DPI Has Pending Request
        DPI-->>HW: dram_req_ready=0
    end
    
    Note over HW,RAM: Response Phase
    RAM->>CPP: Callback when complete
    CPP->>CPP: Read/Write memContent
    DPI->>CPP: DRAMSimDPIDriverPopResponse()
    CPP-->>DPI: return 0 + addr, data, is_write
    DPI->>HW: dram_resp_valid=1
    HW->>DPI: dram_resp_ready=1
    
    Note over HW,RAM: Every Cycle
    DPI->>CPP: DRAMSimDPIDriverTick()
    CPP->>RAM: memorysystem->tick()
```

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv:48-81](), [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:40-89]()

### Interface Signal Specification

The DPI driver exposes the following interface to the hardware:

| Signal | Direction | Width | Description |
|--------|-----------|-------|-------------|
| `dram_req_valid` | Input | 1 | Request valid signal |
| `dram_req_ready` | Output | 1 | Ready to accept request (asserted when no pending request) |
| `dram_req_payload_addr` | Input | addressWidth | Memory address (must be aligned to dataWidth/8) |
| `dram_req_payload_data` | Input | dataWidth | Write data (256 bits in SpAtten configuration) |
| `dram_req_payload_is_write` | Input | 1 | Write (1) or Read (0) operation |
| `dram_resp_valid` | Output | 1 | Response valid signal |
| `dram_resp_ready` | Input | 1 | Hardware ready to accept response |
| `dram_resp_payload_addr` | Output | addressWidth | Response address (echoed from request) |
| `dram_resp_payload_data` | Output | dataWidth | Read data (undefined for writes) |
| `dram_resp_payload_is_write` | Output | 1 | Write (1) or Read (0) indicator |

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv:9-19]()

The interface uses a ready-valid handshake protocol. The driver can buffer one pending request and one pending response internally to smooth out timing mismatches between the hardware and Ramulator2.

## DPI Bridge Architecture

The DPI (Direct Programming Interface) bridge enables co-simulation of the RTL hardware (simulated by Verilator) with the Ramulator2 DRAM simulator (written in C++). This bridge is critical for obtaining realistic memory timing during hardware simulation.

### DPI-C Function Interface

The SystemVerilog module imports five C functions via DPI-C:

```
DRAMSimDPIDriverCreate(dataWidth, seed, obj) -> int
```
Creates a new DRAMSimDPIDriver C++ object. Returns 0 on success. The `obj` parameter is an output that receives a handle to the created object.

```
DRAMSimDPIDriverDestroy(obj) -> void
```
Destroys the C++ object identified by `obj`. Called automatically in the `final` block.

```
DRAMSimDPIDriverPushRequest(obj, addr, data, is_write) -> int
```
Attempts to push a memory request to Ramulator2. Returns 0 on success, non-zero if the request queue is full (maximum `MAX_PENDING_REQS = 16` concurrent requests).

```
DRAMSimDPIDriverPopResponse(obj, addr, data, is_write) -> int
```
Attempts to pop a completed response from Ramulator2. Returns 0 on success with output parameters filled, non-zero if no response is available.

```
DRAMSimDPIDriverTick(obj) -> int
```
Advances the Ramulator2 memory system by one clock cycle. Must be called every cycle to maintain timing accuracy.

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv:22-27](), [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:125-154]()

### DPI Bridge State Machine

The `DRAMSimDPIDriver` SystemVerilog module implements two independent pipelines for requests and responses:

```mermaid
stateDiagram-v2
    [*] --> Idle: Reset
    
    state "Request Pipeline" as ReqPipe {
        Idle --> TryDirect: dram_req_valid
        TryDirect --> Idle: PushRequest succeeds
        TryDirect --> Pending: PushRequest fails
        Pending --> Pending: PushRequest fails
        Pending --> Idle: PushRequest succeeds
        
        note right of Pending: pending_req_valid=1<br/>dram_req_ready=0
        note right of Idle: pending_req_valid=0<br/>dram_req_ready=1
    }
    
    state "Response Pipeline" as RespPipe {
        [*] --> NoResponse
        NoResponse --> HasResponse: PopResponse succeeds
        HasResponse --> NoResponse: dram_resp_ready
        HasResponse --> HasResponse: !dram_resp_ready
        
        note right of NoResponse: pending_resp_valid=0
        note right of HasResponse: pending_resp_valid=1<br/>dram_resp_valid=1
    }
```

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv:48-81]()

The request pipeline stores a pending request when Ramulator2's queue is full (`pending_req_valid`). The response pipeline stores a response until the hardware is ready to accept it (`pending_resp_valid`). Both pipelines operate independently and can hold data simultaneously.

## Ramulator2 Integration

The C++ implementation of `DRAMSimDPIDriver` wraps the Ramulator2 memory simulator to provide realistic memory timing.

### C++ Driver Architecture

```mermaid
graph TB
    subgraph "DRAMSimDPIDriver C++ Object"
        PUSH["pushRequest()<br/>Enqueue to Ramulator"]
        POP["popResponse()<br/>Dequeue completed"]
        TICK["tick()<br/>Advance memory system"]
        READ["readMemory()<br/>Get/Initialize data"]
        WRITE["writeMemory()<br/>Store data"]
        
        PENDING["numPendingReqs<br/>Size: MAX_PENDING_REQS=16"]
        COMPLETED["completedReqs<br/>std::queue"]
        MEMCONTENT["memContent<br/>std::map<addr, data>"]
        RNG["rng<br/>std::mt19937"]
    end
    
    subgraph "Ramulator2 Objects"
        FRONTEND["frontend<br/>IFrontEnd*"]
        MEMSYS["memorysystem<br/>IMemorySystem*"]
    end
    
    PUSH --> PENDING
    PUSH --> FRONTEND
    FRONTEND -->|"callback"| READ
    FRONTEND -->|"callback"| WRITE
    READ --> MEMCONTENT
    WRITE --> MEMCONTENT
    READ --> COMPLETED
    WRITE --> COMPLETED
    POP --> COMPLETED
    TICK --> MEMSYS
    
    READ -.initialize with random data.-> RNG
    
    style PENDING fill:#ffcccc
    style COMPLETED fill:#ccffcc
    style MEMCONTENT fill:#ccccff
```

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:12-120]()

### Memory Content Management

The C++ driver maintains memory content in a `std::map<addr_t, std::vector<svBitVecVal>>`. Memory is initialized lazily on first read:

- **Read Operations**: If the address has not been written, the driver generates random data using `std::mt19937` with the configured seed. This ensures deterministic behavior across simulation runs while avoiding the need to pre-initialize large memory spaces.

- **Write Operations**: Data is stored in the map, overwriting any previous content or random initialization.

- **Alignment**: All accesses must be aligned to `dataWidth / 8` bytes (32 bytes for 256-bit data width). Unaligned accesses throw an exception.

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:91-102]()

### Request Handling Flow

When a request is pushed to the driver:

1. The driver checks if `numPendingReqs < MAX_PENDING_REQS` (16 concurrent requests maximum).
2. It creates a `RequestContext` containing the address, data, and operation type.
3. It calls `frontend->receive_external_requests()` with a completion callback.
4. Ramulator2 processes the request according to its timing model.
5. When complete, the callback fires:
   - For writes: call `writeMemory()` to update `memContent`
   - For reads: call `readMemory()` to retrieve/generate data
   - Push the `RequestContext` with result data to `completedReqs` queue
6. The driver returns the response when `popResponse()` is called.

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:40-85]()

## Memory Configuration

SpAtten uses Ramulator2 to simulate HBM2 (High Bandwidth Memory 2) memory with realistic timing characteristics. The memory system is configured via YAML.

### Ramulator2 Configuration Structure

```mermaid
graph TB
    subgraph "ramulator_config.yaml"
        FRONTEND_CONFIG["Frontend<br/>impl: GEM5"]
        
        subgraph "MemorySystem"
            MEMSYS_CONFIG["impl: GenericDRAM<br/>clock_ratio: 1"]
            
            subgraph "DRAM"
                DRAM_IMPL["impl: HBM2"]
                DRAM_ORG["Organization<br/>preset: HBM2_8Gb<br/>density: 8192 Mb"]
                DRAM_TIMING["Timing<br/>preset: HBM2_2Gbps"]
            end
            
            subgraph "Controller"
                CTRL_IMPL["impl: Generic"]
                SCHEDULER["Scheduler<br/>impl: FRFCFS"]
                REFRESH["RefreshManager<br/>impl: AllBank"]
                PLUGIN["TraceRecorder<br/>path: ./trace/dram.trace"]
            end
            
            ADDRMAPPER["AddrMapper<br/>impl: RoBaRaCoCh"]
        end
    end
    
    FRONTEND_CONFIG --> MEMSYS_CONFIG
    MEMSYS_CONFIG --> DRAM_IMPL
    MEMSYS_CONFIG --> CTRL_IMPL
    MEMSYS_CONFIG --> ADDRMAPPER
    
    DRAM_IMPL --> DRAM_ORG
    DRAM_IMPL --> DRAM_TIMING
    
    CTRL_IMPL --> SCHEDULER
    CTRL_IMPL --> REFRESH
    CTRL_IMPL --> PLUGIN
```

**Sources:** [spatten_hardware/hardware/ramulator_config.yaml:1-31]()

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Frontend** | GEM5 | Request handling interface |
| **Memory Type** | HBM2 | High Bandwidth Memory 2 technology |
| **Organization** | HBM2_8Gb | 8 Gigabit density per die |
| **Timing Preset** | HBM2_2Gbps | 2 Gbps data rate per pin |
| **Clock Ratio** | 1 | Memory clock = processor clock |
| **Scheduler** | FRFCFS | First-Ready First-Come-First-Serve |
| **Refresh** | AllBank | Refresh all banks simultaneously |
| **Address Mapping** | RoBaRaCoCh | Row-Bank-Rank-Column-Channel mapping |

**Sources:** [spatten_hardware/hardware/ramulator_config.yaml:1-31]()

The configuration uses HBM2 at 2 Gbps, providing high bandwidth suitable for the matrix-heavy workloads in attention computation. The FRFCFS scheduler prioritizes requests whose rows are already open in DRAM, reducing row activation overhead.

### Address Mapping Schemes

Ramulator2 supports multiple address mapping schemes (commented alternatives in the configuration):

- **RoBaRaCoCh** (default): Row-Bank-Rank-Column-Channel - Standard mapping
- **ChRaBaRoCo**: Channel-Rank-Bank-Row-Column - Alternative for different access patterns  
- **MOP4CLXOR**: Memory Operation Aware mapping with XOR - Advanced optimization for specific workloads

The default RoBaRaCoCh mapping is suitable for most memory access patterns in SpAtten.

**Sources:** [spatten_hardware/hardware/ramulator_config.yaml:27-30]()

## Memory Access Patterns

The SpAtten hardware generates memory accesses through the `MatrixFetcher` component (see [Matrix Fetcher](#4.2.3)), which uses the `AXIDataLoader` to issue read requests to DRAM.

### Typical Access Pattern

1. **Request Initiation**: `MatrixFetcher` calculates the DRAM address for a matrix slice based on the attention head, sequence position, and quantization parameters.

2. **AXI4 Transaction**: `AXIDataLoader` converts the request into an AXI4 read transaction and sends it to the DPI bridge.

3. **DPI Bridge**: The `DRAMSimDPIDriver` module receives the request and forwards it to the C++ driver via `DRAMSimDPIDriverPushRequest()`.

4. **Ramulator2 Simulation**: Ramulator2 models the request through the memory hierarchy (channel routing, bank activation, column access, data transfer) with cycle-accurate timing.

5. **Response**: When the memory operation completes, the data is returned through the response queue, back through the DPI bridge, to the hardware.

6. **Buffer Write**: The fetched data is written to the appropriate buffer (Key or Value) for use in attention computation.

### Performance Characteristics

The memory system is designed to support the high-bandwidth requirements of attention computation:

- **Data Width**: 256 bits (32 bytes) per transaction
- **Concurrent Requests**: Up to 16 pending requests via the DPI driver
- **HBM2 Bandwidth**: The HBM2_2Gbps configuration provides high aggregate bandwidth across multiple channels

The simulation accurately models memory latency, which is critical for evaluating the effectiveness of SpAtten's token pruning strategy - by fetching fewer tokens, the accelerator reduces both memory traffic and latency.

**Sources:** [spatten_hardware/hardware/dpi/DRAMSimDPIDriver.sv:1-98](), [spatten_hardware/hardware/dpi/DRAMSimDPIDriverRamulator2.cpp:14-14]()

## DPI Library Build Process

The DPI bridge requires compiling the C++ code into a shared library that Verilator can link against. This is handled by a Makefile in the `dpi/` directory.

The build process:
1. Compiles `DRAMSimDPIDriverRamulator2.cpp` with Ramulator2 headers
2. Links against the Ramulator2 library
3. Produces `libDRAMSimDPIDriver.so` (or `.dylib` on macOS)
4. The simulation test harness passes this library path to Verilator via the `-LDFLAGS` option

For details on the complete simulation build process, see [Simulation Infrastructure](#5.1).

**Sources:** Diagram sources reference the Makefile mentioned in high-level overview

---

This memory system design enables SpAtten to accurately simulate real-world memory performance during hardware verification while maintaining the flexibility to experiment with different memory configurations and access patterns through simple YAML parameter changes.

---

# Page: Progressive Quantization

# Progressive Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

This document describes the **progressive quantization** mechanism in the SpAtten hardware accelerator. Progressive quantization is a memory optimization technique that initially fetches only the Most Significant Bits (MSBs) of key matrices to compute attention scores, and only fetches the Least Significant Bits (LSBs) and recomputes if the confidence in the MSB-only results is low. This trades additional computation for reduced memory bandwidth, which is often the bottleneck in attention computation.

This page focuses on the hardware implementation of progressive quantization in the attention pipeline. For the overall hardware pipeline architecture, see [Pipeline Overview](#4.1). For the requantization decision logic specifically, see [Core Components](#4.2).

**Sources:** [README.md:21](), [README.md:101]()

---

## Design Rationale

### Memory-Computation Tradeoff

Progressive quantization exploits the observation that in many cases, attention scores computed with reduced precision (MSBs only) are sufficient to identify the most important tokens. By fetching fewer bits initially, the memory bandwidth requirement is reduced proportionally.

The key insight is that **memory bandwidth, not computation, is typically the bottleneck** in attention mechanisms for large language models. Progressive quantization allows the hardware to:

1. **Optimistically assume** that MSB-only computation will be sufficient (common case)
2. **Verify confidence** in the results using a threshold-based decision
3. **Fall back** to full-precision computation only when necessary (rare case)

### Quantization Strategy

```mermaid
graph TB
    subgraph "Bit Allocation Strategy"
        FULLKEY["Full Precision Key<br/>(e.g., 8 bits)"]
        MSBONLY["MSB-Only<br/>(high_bits = true)"]
        LSBONLY["LSB-Only<br/>(requant_profile)"]
        
        FULLKEY -->|"First Pass"| MSBONLY
        FULLKEY -->|"Requant Pass"| LSBONLY
        
        MSBONLY -->|"Upper bits<br/>(e.g., bits 7-4)"| COMPUTE1["Initial Computation"]
        LSBONLY -->|"Lower bits<br/>(requantBitCount=4)<br/>(e.g., bits 3-0)"| COMPUTE2["Recomputation"]
        
        COMPUTE1 --> DECISION["Confidence Check"]
        DECISION -->|"Low Confidence"| COMPUTE2
        DECISION -->|"High Confidence"| CONTINUE["Continue Pipeline"]
        COMPUTE2 --> CONTINUE
    end
    
    style DECISION fill:#f9f9f9
    style COMPUTE2 fill:#f9f9f9
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39](), [README.md:21]()

---

## Progressive Quantization Flow

### High-Level Flow Diagram

```mermaid
sequenceDiagram
    participant REQ as "Request Input"
    participant ALLOC as "StageAllocKeyBuffer"
    participant REQREL as "StageRequantizeOrRelease"
    participant FETCH as "MatrixFetcher"
    participant KEYBUF as "Key Buffer"
    participant DOT as "DotProduct"
    participant SOFT as "Softmax"
    participant RDEC as "RequantDecision"
    participant RBUF as "StageRequantBuffer"
    
    REQ->>ALLOC: "New request"
    ALLOC->>REQREL: "RequestEx(is_requantize=False)"
    REQREL->>FETCH: "Fetch keys (high_bits=True)"
    FETCH->>KEYBUF: "Write MSBs"
    KEYBUF->>DOT: "Read MSB keys"
    DOT->>SOFT: "Q*K scores"
    SOFT->>RDEC: "Normalized scores"
    
    alt Confidence High
        RDEC->>RBUF: "need_requant=False"
        RBUF->>REQ: "Continue to TopK"
    else Confidence Low
        RDEC->>REQREL: "RequantizeReport(need_requantize=True)"
        REQREL->>FETCH: "Fetch keys (requant_profile, LSBs)"
        FETCH->>KEYBUF: "Write LSBs (masked)"
        KEYBUF->>DOT: "Read full-precision keys"
        DOT->>SOFT: "Recomputed Q*K scores"
        SOFT->>RDEC: "Recomputed scores"
        RDEC->>RBUF: "need_requant=False (is_requantize=True)"
        RBUF->>REQ: "Continue to TopK"
    end
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:75-406]()

---

## Key Components and Data Structures

### RequestEx Bundle

The `RequestEx` bundle tracks whether a request is a requantization pass:

| Field | Type | Description |
|-------|------|-------------|
| `req` | `SpAttenRequest` | Original request with query and metadata |
| `is_last_in_batch` | `Bool` | Whether this is the last fragment in a batch |
| `is_requantize` | `Bool` | **True if this is a requantization pass** |
| `buf_addr` | `genBufAddr()` | Buffer start address |
| `alloc_handle` | Handle | Buffer allocation handle |
| `batch_id` | `genBatchId()` | Batch identifier for tracking |
| `part_id` | `genPartId()` | Partition ID for fused matrices |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:66-74]()

### Requant Profile Configuration

```mermaid
graph LR
    subgraph "Quantization Profiles"
        METAKEY["metadata.profile_key<br/>(Request-specific profile)"]
        REQUANT["requant_profile<br/>(Fixed LSB profile)"]
        
        METAKEY -->|"is_requantize=False"| SELECT["Profile Selection"]
        REQUANT -->|"is_requantize=True"| SELECT
        
        SELECT --> MATFETCH["MatrixFetcher"]
    end
    
    REQUANT -.->|"bit_count = 4"| CONFIG["requantBitCount"]
    REQUANT -.->|"fused_mat = 1"| CONFIG
    
    style REQUANT fill:#f9f9f9
    style CONFIG fill:#f9f9f9
```

The `requant_profile` is configured with:
- `bit_count := 4` (fetch 4 LSBs)
- `fused_mat := 1` (no matrix fusion during requantization)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:295-298]()

---

## Pipeline Stages for Progressive Quantization

### Stage 1: StageRequantizeOrRelease

This stage implements the **requantization feedback loop**, arbitrating between new requests and requantization requests.

```mermaid
graph TB
    subgraph "StageRequantizeOrRelease"
        INPUT_NEW["input_new<br/>(from StageAllocKeyBuffer)"]
        INPUT_REQ["input_requantize<br/>(feedback from RequantDecision)"]
        
        ARB["StreamArbiter<br/>(lowerFirst.transactionLock)"]
        
        FIFO["StreamFifo<br/>(RequestEx, depth=16)"]
        
        REQREP["requantize_report<br/>(from RequantDecision)"]
        
        JOIN["StreamJoin"]
        
        DEMUX["StreamDemux<br/>(by need_requantize)"]
        
        RELEASE["release_req<br/>(to BufferManager)"]
        REQUANT["requantize_req<br/>(feedback to input_requantize)"]
        
        OUTPUT["output<br/>(continue pipeline)"]
        
        INPUT_NEW --> ARB
        INPUT_REQ --> ARB
        
        ARB --> FIFO
        FIFO --> JOIN
        REQREP --> JOIN
        
        JOIN --> DEMUX
        
        DEMUX -->|"need_requantize=0"| RELEASE
        DEMUX -->|"need_requantize=1"| REQUANT
        
        REQUANT --> INPUT_REQ
        
        ARB --> OUTPUT
    end
    
    style REQUANT fill:#f9f9f9
    style INPUT_REQ fill:#f9f9f9
```

**Key Implementation Details:**
- Input is halted when FIFO has less than 50% availability to ensure requantization requests can always be enqueued
- `StreamArbiterFactory.lowerFirst` prioritizes requantization requests over new requests
- Requests are buffered in FIFO until `RequantDecision` reports whether requantization is needed
- When `need_requantize=True`, the request is fed back through the pipeline with `is_requantize := True`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:140-175]()

### Stage 2: Matrix Fetching with Quantization Profile Selection

The matrix fetcher selects between normal profile and requant profile based on `is_requantize`:

```mermaid
graph TB
    subgraph "Key Matrix Fetching Logic"
        INPUT["RequestEx<br/>(is_requantize flag)"]
        
        PROFILE_SEL{{"profile = Mux(<br/>is_requantize,<br/>requant_profile,<br/>metadata.profile_key)"}}
        
        ADDR_SEL{{"base_addr = Mux(<br/>is_requantize,<br/>key_requant_base_addr,<br/>key_base_addr)"}}
        
        HIGHBITS{{"high_bits = <br/>!is_requantize"}}
        
        MATFETCH["MatrixFetcher.io.req"]
        
        INPUT --> PROFILE_SEL
        INPUT --> ADDR_SEL
        INPUT --> HIGHBITS
        
        PROFILE_SEL --> MATFETCH
        ADDR_SEL --> MATFETCH
        HIGHBITS --> MATFETCH
    end
    
    style PROFILE_SEL fill:#f9f9f9
    style HIGHBITS fill:#f9f9f9
```

**Key Fields:**
- `profile`: Uses `requant_profile` (4-bit LSBs) when requantizing, otherwise uses request-specific `profile_key`
- `base_addr`: Uses separate `key_requant_base_addr` for LSB storage
- `high_bits`: Set to `False` during requantization to fetch LSBs instead of MSBs

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:295-307]()

### Stage 3: Buffer Write with Bit Masking

When writing requantized LSBs to the key buffer, only the lower bits are updated:

```mermaid
graph TB
    subgraph "Buffer Write Masking"
        INPUT["RequestEx<br/>(is_requantize)"]
        
        MASK_CALC{{"mask = Mux(<br/>is_requantize,<br/>B(widthQuantValue bits,<br/>(requantBitCount-1 downto 0) -> true),<br/>B(widthQuantValue bits, default -> true))"}}
        
        BUFWRITE["Buffer.io.write_req"]
        
        INPUT --> MASK_CALC
        MASK_CALC --> BUFWRITE
    end
    
    MSB_EXPLAIN["MSBs (already written)<br/>preserved"]
    LSB_EXPLAIN["LSBs (bits 3-0)<br/>overwritten with requant data"]
    
    MASK_CALC -.->|"is_requantize=True"| LSB_EXPLAIN
    MASK_CALC -.->|"is_requantize=False"| MSB_EXPLAIN
    
    style MASK_CALC fill:#f9f9f9
```

**Bit Masking Strategy:**
- **Normal write** (`is_requantize=False`): All bits are written (mask = all 1s)
- **Requantization write** (`is_requantize=True`): Only lower `requantBitCount` bits are written (mask = lower 4 bits set to 1)
- The MSBs from the first pass are preserved in the buffer
- The LSBs are combined with MSBs to form the full-precision key

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:230-235]()

### Stage 4: RequantDecision

The `RequantDecision` module evaluates confidence and signals whether requantization is needed:

```mermaid
graph TB
    subgraph "StageRequantDecision"
        INPUT["Softmax output<br/>(attention scores)"]
        
        REQINST["RequantDecision<br/>module instance"]
        
        FORK["StreamFork2"]
        
        REPORT["Report Stream<br/>(to StageRequantizeOrRelease)"]
        
        OUTPUT["Output Stream<br/>(to StageRequantBuffer)"]
        
        INPUT --> REQINST
        REQINST --> FORK
        
        FORK -->|"_1"| REPORT
        FORK -->|"_2"| OUTPUT
    end
    
    REPORT -->|"need_requantize &&<br/>!is_requantize"| FEEDBACK["Feedback Loop"]
    
    style REQINST fill:#f9f9f9
    style REPORT fill:#f9f9f9
```

**Important Logic:**
- Compares attention scores against `metadata.thres_requantize` threshold
- Sets `need_requant` flag if confidence is below threshold
- **Only signals requantization if `!is_requantize`** (prevents infinite loop)
- Filters out tail fragments (`.throwWhen(isTail)`) when sending reports

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406]()

### Stage 5: StageRequantBuffer

This stage buffers normal requests while requantization is in progress:

```mermaid
graph TB
    subgraph "StageRequantBuffer"
        INPUT["Input from<br/>RequantDecision"]
        
        CLASSIFY{{"Classify Request Type"}}
        
        NEED_REQ["input_need_requantize<br/>(need_requant && !is_requantize)"]
        IS_REQ["input_is_requantize<br/>(is_requantize)"]
        IS_NORM["input_is_normal<br/>(!both)"]
        
        COUNTER_NEED["need_requant_counter<br/>(increment on need_requant)"]
        COUNTER_FINISH["finish_requant_counter<br/>(increment on is_requantize)"]
        
        FIFO["StreamFifo<br/>(BufferedRequest, depth=numBufferLines*16)"]
        
        HALT{{"Halt FIFO output<br/>if num_requant_before_this ><br/>finish_requant_counter"}}
        
        ARB["StreamArbiter<br/>(lowerFirst)"]
        
        OUTPUT["Output<br/>(to Rebatch)"]
        
        INPUT --> CLASSIFY
        CLASSIFY --> NEED_REQ
        CLASSIFY --> IS_REQ
        CLASSIFY --> IS_NORM
        
        NEED_REQ -.->|"Dropped"| X["X"]
        IS_NORM --> COUNTER_NEED
        IS_REQ --> COUNTER_FINISH
        
        IS_NORM --> FIFO
        FIFO --> HALT
        
        HALT --> ARB
        IS_REQ --> ARB
        
        ARB --> OUTPUT
    end
    
    COUNTER_NEED -.->|"Track pending<br/>requantizations"| HALT
    COUNTER_FINISH -.->|"Track completed<br/>requantizations"| HALT
    
    style HALT fill:#f9f9f9
    style COUNTER_NEED fill:#f9f9f9
    style COUNTER_FINISH fill:#f9f9f9
```

**Buffering Strategy:**
- Requests that **need requantization** are dropped (will be re-injected via feedback loop)
- **Normal requests** are buffered in FIFO with `num_requant_before_this` counter value
- **Requantization requests** bypass the FIFO (higher priority in arbiter)
- Normal requests are halted until all preceding requantizations complete
- Counters track: (1) how many requantizations are pending, (2) how many have completed
- When a normal request's `num_requant_before_this` equals `finish_requant_counter`, it can proceed

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:409-462]()

---

## Configuration Parameters

### Requantization Configuration

| Parameter | Location | Value | Description |
|-----------|----------|-------|-------------|
| `requantBitCount` | [SpAttenController.scala:35]() | `4` | Number of LSB bits to fetch during requantization |
| `requant_profile.bit_count` | [SpAttenController.scala:38]() | `requantBitCount` | Profile bit count (4 bits) |
| `requant_profile.fused_mat` | [SpAttenController.scala:39]() | `1` | No matrix fusion during requantization |
| `thres_requantize` | Request metadata | Variable | Confidence threshold; if max score difference < threshold, requantize |
| `key_requant_base_addr` | Request metadata | Variable | DRAM base address for LSB storage |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39]()

### Memory Layout

```mermaid
graph TB
    subgraph "DRAM Organization"
        KEYMSB["Key Matrix MSBs<br/>(key_base_addr)<br/>e.g., bits 7-4"]
        KEYLSB["Key Matrix LSBs<br/>(key_requant_base_addr)<br/>e.g., bits 3-0"]
        
        VALMSB["Value Matrix<br/>(val_base_addr)<br/>(no requantization)"]
    end
    
    FETCH1["First Pass:<br/>Fetch from key_base_addr"] --> KEYMSB
    FETCH2["Requant Pass:<br/>Fetch from key_requant_base_addr"] --> KEYLSB
    
    KEYMSB -.->|"Combined in<br/>Key Buffer"| FULLKEY["Full Precision Key"]
    KEYLSB -.->|"Via masked write"| FULLKEY
    
    style KEYLSB fill:#f9f9f9
    style FETCH2 fill:#f9f9f9
```

**Memory Requirements:**
- MSBs and LSBs are stored at separate DRAM base addresses
- `key_base_addr`: Stores upper bits (typically bits 7-4 for 8-bit quantization)
- `key_requant_base_addr`: Stores lower bits (bits 3-0)
- Value matrices are not progressively quantized in current implementation

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:295-298]()

---

## Control Flow Summary

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> AllocKeyBuffer: "New Request"
    
    AllocKeyBuffer --> FetchMSB: "is_requantize=False"
    FetchMSB --> BufferWriteMSB: "high_bits=True"
    BufferWriteMSB --> DotProduct1: "MSB-only keys"
    DotProduct1 --> Softmax1
    Softmax1 --> RequantDecision
    
    RequantDecision --> ContinuePipeline: "High Confidence<br/>need_requant=False"
    RequantDecision --> FetchLSB: "Low Confidence<br/>need_requant=True"
    
    FetchLSB --> BufferWriteLSB: "is_requantize=True<br/>high_bits=False"
    BufferWriteLSB --> DotProduct2: "Full-precision keys"
    DotProduct2 --> Softmax2
    Softmax2 --> RequantCheck: "is_requantize=True"
    RequantCheck --> ContinuePipeline: "need_requant ignored<br/>(no further requant)"
    
    ContinuePipeline --> TopK
    TopK --> ValueFetch
    ValueFetch --> MultiplyValue
    MultiplyValue --> [*]: "Response"
    
    note right of FetchLSB
        Feedback loop via
        StageRequantizeOrRelease
    end note
    
    note right of RequantCheck
        Prevent infinite loop:
        is_requantize=True means
        already requantized
    end note
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:75-462]()

---

## Performance Implications

### Memory Bandwidth Savings

**Best Case (No Requantization):**
- Fetch only MSBs (e.g., 4 bits instead of 8 bits)
- **50% memory bandwidth reduction** for key matrices
- No recomputation overhead

**Worst Case (Requantization Required):**
- Fetch MSBs first: 4 bits
- Fetch LSBs second: 4 bits
- Total: 8 bits (same as baseline)
- Additional overhead: Recomputation of Q*K and softmax
- Memory bandwidth is the same as full-precision, but computation is doubled

**Trade-off Analysis:**
The effectiveness depends on the **requantization rate**:
- If requantization is rare (<10%), significant bandwidth savings
- If requantization is frequent (>50%), overhead may outweigh benefits
- Threshold tuning (`thres_requantize`) is critical for optimal performance

### Latency Impact

| Scenario | Latency Impact |
|----------|----------------|
| **No Requantization** | Minimal (confidence check overhead only) |
| **With Requantization** | 2x computation for Q*K stage, buffering delay for subsequent requests |
| **Subsequent Requests** | Buffered in `StageRequantBuffer` until requantization completes |

**Sources:** [README.md:21](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:409-462]()

---

## Usage and Integration

### Request Metadata Configuration

To enable progressive quantization, the request metadata must include:

| Field | Description | Example Value |
|-------|-------------|---------------|
| `profile_key.bit_count` | MSB bit count for first pass | `4` (fetch upper 4 bits) |
| `key_base_addr` | DRAM address for MSBs | `0x1000000` |
| `key_requant_base_addr` | DRAM address for LSBs | `0x2000000` |
| `thres_requantize` | Confidence threshold | `0.1` (10% confidence gap) |

### Integration with Other Optimizations

Progressive quantization works alongside other SpAtten optimizations:

1. **Token Pruning (TopK):** Progressive quantization occurs **before** TopK selection
   - Confidence check uses all tokens, not just pruned ones
   - This ensures TopK selection is based on accurate scores

2. **Head Pruning:** Each head can have independent quantization profiles

3. **Matrix Fusion:** During requantization, `fused_mat=1` (no fusion) for simplicity

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:295-298](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:37-39]()

---

## Limitations and Future Work

### Current Limitations

1. **Fixed Bit Count:** `requantBitCount=4` is hardcoded; not configurable per request
2. **Keys Only:** Progressive quantization applies only to key matrices, not value matrices
3. **Single Requantization:** Only one requantization pass is supported (no progressive refinement)
4. **Threshold Selection:** `thres_requantize` must be manually tuned; no adaptive mechanism

### Potential Enhancements

1. **Adaptive Thresholding:** Dynamically adjust threshold based on historical requantization rates
2. **Multi-Level Quantization:** Support more than 2 levels (e.g., 8-bit → 6-bit → 4-bit)
3. **Value Matrix Requantization:** Extend progressive quantization to value matrices
4. **Per-Head Thresholds:** Allow different confidence thresholds for different attention heads

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39]()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](spatten_hardware/hardware/src/main/scala/spatten/BMR.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala](spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala)

</details>



## Purpose and Scope

This page documents reusable utility components in the SpAtten hardware accelerator that provide fundamental operations used across multiple pipeline stages. These components abstract common patterns like data broadcasting, parallel arithmetic, and hierarchical reduction into modular, parameterized building blocks.

For high-level pipeline orchestration, see [SpAttenController](#4.2.1). For application-specific components like TopK selection and matrix fetching, see [TopK Engine](#4.2.2) and [Matrix Fetcher](#4.2.3). For complete system architecture context, see [Hardware Architecture](#4).

## Overview

The SpAtten hardware architecture employs several reusable utility components that implement fundamental operations:

| Component | Purpose | Primary Users |
|-----------|---------|---------------|
| **BMR** (Broadcast-Multiply-Reduce) | Configurable compute primitive for vector operations | DotProduct, MultiplyValue |
| **Broadcast** | Data replication with dynamic copy count | BMR, general data distribution |
| **ReductionTree** | Hierarchical reduction for parallel aggregation | BMR |
| **ALUArray** | Parallel arithmetic logic units | BMR |
| **ZeroEliminator** | Compact non-zero elements | TopK |
| **StreamStatistics** | Calculate max/sum for normalization | Softmax |
| **FIFOUnalignedPop** | Handle misaligned data reads | MatrixFetcher |

This document focuses on **BMR** and **Broadcast** as the most critical reusable compute primitives, with references to other components where relevant.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala]()

## BMR: Broadcast-Multiply-Reduce

### Purpose

`BMR` (Broadcast-Multiply-Reduce) is a parameterized compute primitive that implements the common pattern of:
1. **Broadcast**: Replicate input data elements
2. **Multiply**: Perform parallel arithmetic operations  
3. **Reduce**: Aggregate results hierarchically

This pattern appears in both attention score computation (Q·K) and value multiplication (Prob·V), making BMR a fundamental building block for the attention pipeline.

### Architecture

**BMR Three-Stage Pipeline**

```mermaid
graph TB
    INPUT["BMR.Request<br/>src1, src2, num_broadcast"]
    
    subgraph "Stage_1_Broadcast"
        REVBIT1["revbit (optional)<br/>Reorder input"]
        BROADCAST["Broadcast<br/>Replicate src1"]
    end
    
    subgraph "Stage_2_ALU"
        ALUARRAY["ALUArray<br/>numMultipliers parallel ALUs"]
    end
    
    subgraph "Stage_3_Reduce"
        REVBIT2["revbit (optional)<br/>Reorder for reduction"]
        REDTREE["ReductionTree<br/>Hierarchical aggregation"]
    end
    
    OUTPUT["BMR.Response<br/>results, context"]
    
    INPUT --> REVBIT1
    REVBIT1 --> BROADCAST
    BROADCAST --> ALUARRAY
    ALUARRAY --> REVBIT2
    REVBIT2 --> REDTREE
    REDTREE --> OUTPUT
```

Data flows through broadcast (replication), ALU array (parallel computation), and reduction tree (aggregation). Optional `revbit` operations optimize memory access patterns by reordering elements.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:35-136]()

### Configuration

The `BMR.Config` case class parameterizes the entire component:

| Parameter | Type | Description |
|-----------|------|-------------|
| `genT` | `HardType[T]` | Data type for computation (e.g., `SInt`, `UInt`) |
| `genContext` | `HardType[TContext]` | Context data type passed through pipeline |
| `numMultipliers` | `Int` | Number of parallel ALUs (must be power of 2) |
| `minBroadcast` | `Int` | Minimum broadcast factor |
| `maxBroadcast` | `Int` | Maximum broadcast factor |
| `useRevbit` | `Boolean` | Enable bit-reversed indexing for memory optimization |
| `aluName` | `String` | ALU operation name (e.g., "mult", "add") |
| `reduceFunc` | `(T, T) => T` | Reduction function (e.g., addition for sum) |

Derived sizes:
- `sizeIn = numMultipliers / minBroadcast`: Input vector size
- `sizeOut = maxBroadcast`: Output vector size

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:9-21]()

### Request/Response Protocol

**BMR.Request** structure [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:23-28]():
- `src1`: First operand vector (will be broadcast), size `sizeIn`
- `src2`: Second operand vector (full width), size `numMultipliers`
- `num_broadcast`: Dynamic broadcast factor (must be power of 2)
- `context`: User-defined context data passed through pipeline

**BMR.Response** structure [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:29-32]():
- `results`: Computed results, size `sizeOut`
- `context`: Original context data returned unchanged

The component uses SpinalHDL `Stream` interfaces for request/response, enabling automatic flow control with backpressure.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:23-32](), [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:39-42]()

### Stage 1: Broadcast

**Broadcast Stage Data Flow**

```mermaid
graph LR
    INPUT["src1[sizeIn]"]
    REVBIT_CHECK{useRevbit?}
    REVBIT_IN["Revbit Reorder"]
    BROADCAST_COMP["Broadcast Component"]
    REVBIT_OUT["Revbit Reorder"]
    OUTPUT["broadcasted[numMultipliers]"]
    
    INPUT --> REVBIT_CHECK
    REVBIT_CHECK -->|Yes| REVBIT_IN
    REVBIT_CHECK -->|No| BROADCAST_COMP
    REVBIT_IN --> BROADCAST_COMP
    BROADCAST_COMP --> REVBIT_OUT
    REVBIT_OUT --> OUTPUT
```

The broadcast stage replicates `src1` elements to match the `numMultipliers` width. When `useRevbit` is enabled, the `revbit` function [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:59-65]() performs bit-reversed indexing to optimize memory access patterns for certain workloads by transforming sequential access into strided access or vice versa.

The stage instantiates a `Broadcast` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:71]() with parameters matching the BMR configuration. The `num_broadcast` request field controls the dynamic broadcast factor.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-93]()

### Stage 2: ALU Array

**Parallel ALU Execution**

```mermaid
graph TB
    subgraph inputs
        SRC1_BROADCAST["src1 (broadcast)<br/>[numMultipliers]"]
        SRC2["src2<br/>[numMultipliers]"]
    end
    
    subgraph ALU_Array
        ALU_0["ALU[0]"]
        ALU_1["ALU[1]"]
        ALU_dot["..."]
        ALU_N["ALU[N-1]"]
    end
    
    subgraph outputs
        RESULT["mult_result<br/>[numMultipliers]"]
    end
    
    SRC1_BROADCAST --> ALU_0
    SRC1_BROADCAST --> ALU_1
    SRC1_BROADCAST --> ALU_dot
    SRC1_BROADCAST --> ALU_N
    
    SRC2 --> ALU_0
    SRC2 --> ALU_1
    SRC2 --> ALU_dot
    SRC2 --> ALU_N
    
    ALU_0 --> RESULT
    ALU_1 --> RESULT
    ALU_dot --> RESULT
    ALU_N --> RESULT
```

The ALU array performs parallel arithmetic operations. Each ALU independently processes corresponding elements from the broadcast and `src2` vectors.

The `ALUArray` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:98]() instantiates `numMultipliers` parallel ALUs configured by `aluName`. The component converts between SpinalHDL's type-safe data types and raw `Bits` for the ALU interface [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:101-102](), then converts results back [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:107]().

Common operations:
- `"mult"`: Multiplication for Q·K and Prob·V
- `"add"`: Addition for accumulation

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:95-111]()

### Stage 3: Reduction Tree

**Hierarchical Reduction Structure**

```mermaid
graph TB
    INPUT["mult_result[numMultipliers]"]
    
    subgraph Reduction_Levels
        REVBIT{useRevbit?}
        REVBIT_REORDER["Revbit Reorder"]
        L1["Level 1<br/>Pairwise reduction"]
        L2["Level 2<br/>Continue reduction"]
        LDOT["..."]
        LOUT["Output Level<br/>Generate maxBroadcast results"]
    end
    
    OUTPUT["results[maxBroadcast]"]
    
    INPUT --> REVBIT
    REVBIT -->|Yes| REVBIT_REORDER
    REVBIT -->|No| L1
    REVBIT_REORDER --> L1
    L1 --> L2
    L2 --> LDOT
    LDOT --> LOUT
    LOUT --> OUTPUT
```

The reduction stage aggregates ALU outputs hierarchically. Optional `revbit` reordering [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:122-125]() optimizes the reduction access pattern before the tree.

The `ReductionTree` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:116-119]() accepts:
- Input data vector of size `numMultipliers`
- Dynamic `num_output` parameter (equals `num_broadcast` from request)
- Custom `reduceFunc` (e.g., addition for sum reduction)

The reduction is configurable to produce up to `maxBroadcast` outputs by stopping reduction at appropriate tree levels. This enables the same hardware to support variable output sizes.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:113-135]()

### Usage Example

**BMR Usage in SpAtten Pipeline**

```mermaid
graph TB
    subgraph DotProduct_Component
        DP_BMR["BMR<br/>aluName='mult'<br/>reduceFunc=(+)"]
        DP_IN["Query vector Q"]
        DP_IN2["Key matrix row K"]
        DP_OUT["Attention score"]
    end
    
    subgraph MultiplyValue_Component
        MV_BMR["BMR<br/>aluName='mult'<br/>reduceFunc=(+)"]
        MV_IN["Attention prob"]
        MV_IN2["Value vector V"]
        MV_OUT["Attention output"]
    end
    
    DP_IN --> DP_BMR
    DP_IN2 --> DP_BMR
    DP_BMR --> DP_OUT
    
    MV_IN --> MV_BMR
    MV_IN2 --> MV_BMR
    MV_BMR --> MV_OUT
```

BMR is instantiated in `DotProduct` and `MultiplyValue` components with different configurations:

**DotProduct Usage**:
- Computes Q·K for attention scores
- `aluName = "mult"` for element-wise multiplication
- `reduceFunc = (_ + _)` for sum reduction
- Broadcasts query vector, multiplies with key matrix rows, reduces to scalar scores

**MultiplyValue Usage**:
- Computes Prob·V for attention output
- `aluName = "mult"` for element-wise multiplication  
- `reduceFunc = (_ + _)` for weighted sum
- Broadcasts attention probabilities, multiplies with value vectors, reduces to output

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala]()

## Broadcast Component

### Purpose

The `Broadcast` component replicates input vector elements with a dynamically configurable broadcast factor. It serves as a sub-component of BMR and can be used independently for general data distribution needs.

### Architecture

**Broadcast Component Structure**

```mermaid
graph TB
    INPUT["BroadcastInput<br/>data[size/minCopy]<br/>copy<br/>context"]
    
    subgraph Two_Level_Design
        CALC["Calculate Groups<br/>groupSize = size/maxCopy<br/>groupCount = maxCopy/minCopy"]
        MUX["BroadcastImplMux<br/>Per-group multiplexing"]
        REPLICATE["MinCopy Replication<br/>Duplicate groups"]
    end
    
    OUTPUT["BroadcastOutput<br/>data[size]<br/>context"]
    
    INPUT --> CALC
    CALC --> MUX
    MUX --> REPLICATE
    REPLICATE --> OUTPUT
```

Input is organized into groups, multiplexed based on the copy factor, then replicated to achieve the minimum copy guarantee. This two-level approach balances hardware efficiency with runtime flexibility.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:53-98]()

### Configuration Parameters

The `Broadcast` constructor [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:53-54]() accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `genValue` | `HardType[T]` | Element data type |
| `genContext` | `HardType[TContext]` | Context data type |
| `size` | `Int` | Output vector size (must be power of 2) |
| `minCopy` | `Int` | Minimum broadcast factor (must be power of 2) |
| `maxCopy` | `Int` | Maximum broadcast factor (must be power of 2) |

Constraints enforced via `require` [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:63-68]():
- All sizes must be powers of 2
- `1 ≤ minCopy ≤ size`
- `1 ≤ maxCopy ≤ size`
- `minCopy ≤ maxCopy`

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:53-69]()

### Request/Response Protocol

**BroadcastInput** [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:44-48]() contains:
- `data`: Input vector of size `size / minCopy`
- `copy`: Dynamic broadcast factor (must be power of 2)
- `context`: User context data

**BroadcastOutput** [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:49-50]() contains:
- `data`: Output vector of size `size`
- `context`: Original context data

The component includes a hardware assertion [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:70]() verifying that `copy` is a power of 2 when valid.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:44-51](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:70]()

### Implementation Strategy

**Two-Level Broadcast Strategy**

```mermaid
graph TB
    INPUT["Input<br/>size/minCopy elements"]
    
    subgraph Level_1_Grouping
        G0["Group 0<br/>groupSize elements"]
        G1["Group 1<br/>groupSize elements"]
        Gdot["..."]
        Gn["Group N<br/>groupSize elements"]
    end
    
    subgraph Level_2_Mux
        MUX0["Mux Logic<br/>Select based on copy"]
    end
    
    subgraph Level_3_Replicate
        REP0["Replica 0"]
        REP1["Replica 1"]
        REPdot["..."]
        REPm["Replica minCopy-1"]
    end
    
    OUTPUT["Output<br/>size elements"]
    
    INPUT --> G0
    INPUT --> G1
    INPUT --> Gdot
    INPUT --> Gn
    
    G0 --> MUX0
    G1 --> MUX0
    Gdot --> MUX0
    Gn --> MUX0
    
    MUX0 --> REP0
    MUX0 --> REP1
    MUX0 --> REPdot
    MUX0 --> REPm
    
    REP0 --> OUTPUT
    REP1 --> OUTPUT
    REPdot --> OUTPUT
    REPm --> OUTPUT
```

The broadcast uses a two-level approach:

1. **Group-based multiplexing** [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:73-84](): Divide output into `groupCount = maxCopy / minCopy` groups of `groupSize = size / maxCopy` elements each. Use `BroadcastImplMux` to handle dynamic copy within groups based on `copy >> log2Up(minCopy)`.

2. **Static minCopy replication** [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:86-92](): Replicate the entire group structure `minCopy` times to guarantee minimum broadcast factor.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:72-93]()

### Multiplexer Implementation

The `BroadcastImplMux` [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:16-36]() implements the core selection logic using a registered output with switch-case multiplexing:

```scala
switch (io.copy) {
    for (j <- 0 until log2Up(size + 1)) { 
        is (1 << j) {
            output(i) := io.input(i % (size / (1 << j)))
        }
    }
}
```

For each output position `i`, the multiplexer selects from `io.input(i % (size / copy))`, effectively replicating input elements `copy` times across the output vector. The switch-case structure generates efficient hardware for power-of-2 copy factors.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:16-36]()

### Clock Enable Optimization

The broadcast implementation runs in a `ClockEnableArea` [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:72]():

```scala
val areaImpl = new ClockEnableArea(io.output.isFree) { ... }
```

This optimization gates the clock to broadcast logic when the output is not ready (`io.output.isFree == false`), reducing dynamic power consumption. The component automatically delays `valid` and `context` signals [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:96-97]() to match the implementation's cycle count (1 cycle for `BroadcastImplMux`).

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:72-98]()

## ReductionTree

The `ReductionTree` component (referenced in [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:116-119]()) implements hierarchical aggregation of vector elements. While the full implementation is not detailed in the provided files, its interface includes:

**Configuration**:
- `genT`: Element data type
- `genContext`: Context data type  
- Input size (power of 2, equals `numMultipliers` in BMR)
- Maximum output count (`maxBroadcast` in BMR)
- Minimum broadcast factor (`minBroadcast` in BMR)
- Reduction function (`reduceFunc`)

**Operation**:
- Takes input vector `data` and dynamic `num_output` parameter
- Performs tree-based reduction using the configured function
- Produces `num_output` results by stopping reduction at appropriate tree levels

The hierarchical structure provides O(log N) depth compared to O(N) for sequential reduction, enabling high-throughput parallel aggregation critical for meeting attention computation performance targets.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:116-119]()

## ALUArray

The `ALUArray` component (referenced in [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:98]()) instantiates parallel arithmetic logic units. Interface includes:

**Constructor Parameters**:
- Context type (template parameter)
- ALU operation name (string)
- Operand bit width (integer)
- Number of parallel ALUs (integer)

**I/O Ports**:
- `input`: Stream with `src1` vector, `src2` vector, and context
- `output`: Stream with `result` vector and context

**Operation**:
- Accepts two input vectors as `Bits` representations
- Performs specified operation on corresponding elements in parallel
- Produces result vector, also as `Bits`

Common ALU operations used in SpAtten:
- **"mult"**: Multiplication for Q·K and Prob·V attention computations
- **"add"**: Addition for accumulation in reduction operations
- Custom operations as needed for specific compute patterns

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:98-110]()

## Other Utility Components

### ZeroEliminator

Used in the TopK engine to compact non-zero elements, removing invalid entries before selection. This component streams through data and eliminates zero-valued elements, producing a denser output vector that reduces computation in subsequent stages.

**Primary Use**: TopK token selection (see [TopK Engine](#4.2.2))

### StreamStatistics

Calculates running statistics (maximum, sum) for streaming data, used in the Softmax normalization pipeline. While Softmax is currently a passthrough in Verilator simulations due to floating-point IP limitations, `StreamStatistics` provides the necessary infrastructure for full normalization when integrated with floating-point ALUs.

**Primary Use**: Softmax computation (see [Compute Units](#4.2.4))

### FIFOUnalignedPop

Handles misaligned data reads from FIFO buffers, particularly useful in the MatrixFetcher when data boundaries don't align with FIFO word boundaries. This component enables efficient streaming data loads from DRAM despite alignment mismatches, improving memory bandwidth utilization.

**Primary Use**: Matrix data fetching (see [Matrix Fetcher](#4.2.3))

Sources: High-level system architecture overview

## Design Patterns

### Stream-Based Composition

**Stream Interface Flow Control**

```mermaid
graph LR
    PRODUCER["Producer<br/>(e.g. BMR)"]
    
    subgraph Stream_Signals
        VALID["valid"]
        READY["ready"]
        PAYLOAD["payload"]
    end
    
    CONSUMER["Consumer<br/>(e.g. TopK)"]
    
    PRODUCER -->|"assert when data ready"| VALID
    PRODUCER -->|"send data"| PAYLOAD
    CONSUMER -->|"assert when can accept"| READY
    
    VALID --> CONSUMER
    PAYLOAD --> CONSUMER
    READY --> PRODUCER
```

All utility components use SpinalHDL's `Stream` interface for standardized flow control. The Stream protocol provides:
- **Valid/ready handshake**: Producer asserts `valid` when data available; consumer asserts `ready` when able to accept
- **Backpressure**: Downstream stalls automatically propagate upstream
- **Composability**: Components connect via standardized interfaces without custom glue logic

BMR example [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:40-42]():
```scala
val io = new Bundle {
    val req  = slave Stream(Request(config))
    val resp = master Stream(Response(config))
}
```

Broadcast example [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:58-61]():
```scala
val io = new Bundle {
    val input  = slave  Stream(BroadcastInput(...))
    val output = master Stream(BroadcastOutput(...))
}
```

This pattern enables reusability—the same components work in different pipeline contexts without modification.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:39-42](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:58-61]()

### Context Propagation

Utility components pass user-defined context data through their pipelines unchanged:

```scala
// BMR example
case class Request[T <: Data, TContext <: Data](...) {
    val context = config.genContext()
}
case class Response[T <: Data, TContext <: Data](...) {
    val context = config.genContext()
}
```

This pattern allows upper-level components to attach metadata (e.g., request IDs, buffer addresses, part IDs) that flows through computation stages without modification. The context emerges at the output synchronized with the computed results, enabling proper result routing and state management.

Context examples:
- **BMR**: Passes through request metadata [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:27-31]()
- **Broadcast**: Passes through caller context [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:41-42]()

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:27-31](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:39-51]()

### Power-of-2 Constraints

All size parameters require power-of-2 values:
- Simplifies address generation (shift instead of division/modulo)
- Enables efficient multiplexer trees (binary tree structure)
- Matches memory banking structures (naturally aligns with SRAM organization)
- Facilitates bit manipulation (bit-reversal, masking operations)

Broadcast constraints [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:63-68]():
```scala
require(isPow2(size))
require(isPow2(minCopy))
require(isPow2(maxCopy))
```

BMR constraints [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:44]():
```scala
require(isPow2(numMultipliers))
```

Runtime assertions enforce power-of-2 for dynamic parameters [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:70]():
```scala
assert(!io.input.valid || (io.input.copy & (io.input.copy - 1)) === 0)
```

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:63-70](), [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:44]()

## Performance Characteristics

### Latency

| Component | Latency | Notes |
|-----------|---------|-------|
| **BMR** | 3+ cycles | Broadcast (1) + ALU (1-2) + Reduction (log₂ depth) |
| **Broadcast** | 1 cycle | Single-cycle multiplexing [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:35]() |
| **ReductionTree** | log₂(N) cycles | Hierarchical aggregation depth |
| **ALUArray** | 1-2 cycles | Depends on ALU complexity (multiplication typically 2 cycles) |

### Throughput

All components operate at full pipeline throughput (one transaction per cycle) when:
- Downstream is ready (no backpressure via `ready` signal)
- Input data arrives continuously (`valid` asserted)
- Clock gating is active for power efficiency

The Stream interface automatically handles stalls through the valid/ready handshake, allowing components to operate at maximum efficiency regardless of pipeline irregularities. When backpressure occurs, components naturally stall without losing data or requiring explicit buffering.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:95-97](), [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:39-42]()

## Summary

The utility components form the foundation of SpAtten's hardware architecture:

1. **BMR** provides a configurable, reusable compute primitive for vector operations, used extensively in attention score computation (DotProduct) and value multiplication (MultiplyValue).

2. **Broadcast** enables efficient data replication with dynamic copy factors, optimizing memory bandwidth utilization through a two-level design.

3. **ReductionTree**, **ALUArray**, and other utilities compose into higher-level operations while maintaining clean abstraction boundaries through Stream interfaces.

4. **Design patterns** (Stream composition, context propagation, power-of-2 constraints) enable modular development with independent verification.

These components demonstrate SpAtten's modular design philosophy: complex operations decompose into reusable, well-tested primitives connected via standardized interfaces. This approach enables flexible configuration, efficient hardware synthesis, and independent component testing while maintaining high performance.

Sources: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala]()

---

# Page: Simulation and Testing

# Simulation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_hardware.py](run_spatten_hardware.py)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



This section describes the hardware simulation infrastructure for SpAtten, which enables cycle-accurate performance evaluation of the RTL design. The simulation system bridges software-generated workloads to hardware execution, validating the accelerator design and measuring performance metrics like latency, bandwidth utilization, and buffer access patterns.

For software-level LLM inference testing (without hardware simulation), see [Running SpAtten Llama Chatbot](#2.2). For workload generation from LLM inference, see [Workload Generation](#5.3). For interpreting simulation results, see [Performance Analysis](#5.4).

**Sources:** [README.md:58-89](), [run_spatten_hardware.py:1-62](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:1-271]()

---

## Overview

The SpAtten simulation infrastructure uses a three-layer architecture that separates concerns between workload orchestration, hardware description, and cycle-accurate execution:

```mermaid
graph TB
    subgraph Layer1["Python Orchestration Layer"]
        PYDRIVER["run_spatten_hardware.py<br/>SpAtten class"]
        COMPILE_CHECK["Dependency checks:<br/>java, sbt, verilator"]
        SBT_BUILD["SBT assembly build"]
        SYMLINKS["Symlink resources:<br/>ramulator_config.yaml,<br/>dpi/, third_party/"]
    end
    
    subgraph Layer2["Scala Test Harness Layer"]
        TESTMAIN["TestSpAtten.main()"]
        CSV_PARSE["CSV workload parsing<br/>CSVReader"]
        REQ_TRANSFORM["Request transformation:<br/>quantization adjustments,<br/>pruning constraints"]
        SPINAL_CONFIG["SpinalHDL compile config:<br/>SimConfig.withFstWave"]
        DUT_INST["SpAttenSim DUT instantiation"]
    end
    
    subgraph Layer3["Execution Environment"]
        VERILATOR["Verilator RTL simulator<br/>cycle-accurate"]
        DPI_BRIDGE["DRAMSimDPIDriver.sv<br/>DPI-C interface"]
        RAMULATOR["Ramulator2<br/>HBM2 timing model"]
        STIMULUS["Request stimulus generation"]
        RESPONSE["Response collection"]
    end
    
    subgraph Outputs["Simulation Outputs"]
        SUMMARY["summary.txt<br/>total cycles, config"]
        SRAMSTATS["sram-stats.txt<br/>buffer access stats"]
        WAVEFORM["FST waveform<br/>(optional)"]
    end
    
    PYDRIVER --> COMPILE_CHECK
    COMPILE_CHECK --> SBT_BUILD
    SBT_BUILD --> SYMLINKS
    SYMLINKS --> TESTMAIN
    
    TESTMAIN --> CSV_PARSE
    CSV_PARSE --> REQ_TRANSFORM
    REQ_TRANSFORM --> SPINAL_CONFIG
    SPINAL_CONFIG --> DUT_INST
    
    DUT_INST --> VERILATOR
    VERILATOR --> DPI_BRIDGE
    DPI_BRIDGE --> RAMULATOR
    
    DUT_INST --> STIMULUS
    STIMULUS --> VERILATOR
    VERILATOR --> RESPONSE
    
    RESPONSE --> SUMMARY
    RESPONSE --> SRAMSTATS
    VERILATOR -.optional.-> WAVEFORM
```

**Diagram: Three-Layer Simulation Architecture**

The architecture enables:
- **Easy workload modification** at the Python/CSV level without recompiling hardware
- **Hardware design iteration** in Scala with SpinalHDL's type-safe abstractions
- **Accurate performance measurement** with cycle-accurate RTL simulation and realistic DRAM timing

**Sources:** [run_spatten_hardware.py:4-46](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-150]()

---

## Key Components

### Python Orchestrator: SpAtten Class

The `SpAtten` class in [run_spatten_hardware.py:4-46]() manages the build process and simulation execution:

```mermaid
graph LR
    INIT["SpAtten.__init__()"]
    CHECK["__check():<br/>verify java, sbt, verilator"]
    COMPILE["__compile():<br/>sbt assembly"]
    JAR["Copy JAR to workdir"]
    SYMLINK["Symlink dpi/, ramulator_config.yaml"]
    SIMULATE["simulate():<br/>run java command"]
    
    INIT --> CHECK
    CHECK --> COMPILE
    COMPILE --> JAR
    JAR --> SYMLINK
    SYMLINK --> SIMULATE
```

**Diagram: SpAtten Class Build Flow**

| Method | Purpose |
|--------|---------|
| `__init__(workdir)` | Initialize working directory (default: `spatten.workdir/`) |
| `__check()` | Verify dependencies: `java`, `sbt`, `verilator` |
| `__compile()` | Run `sbt assembly` to build JAR, symlink resources |
| `simulate(taskfile, ...)` | Execute simulation with configuration parameters |

**Sources:** [run_spatten_hardware.py:4-46]()

### Scala Test Harness: TestSpAtten

The `TestSpAtten` object in [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-271]() is the main entry point for hardware simulation. It performs several critical functions:

1. **Configuration parsing** from command-line arguments [TestSpAtten.scala:34-42]()
2. **CSV workload loading** and request transformation [TestSpAtten.scala:54-100]()
3. **DUT compilation** with SpinalHDL [TestSpAtten.scala:122-149]()
4. **Stimulus generation** and response collection [TestSpAtten.scala:166-266]()

```mermaid
graph TB
    ARGS["Command line args:<br/>taskfile, numBufferLines,<br/>topKParallelism, numMultipliers"]
    CSV["Load CSV workload"]
    TRANSFORM["Transform requests"]
    
    subgraph Transformations
        QUANT_ADJ["Quantization adjustment:<br/>10/12-bit → 8-bit + requant"]
        PRUNE_ADJ["Pruning adjustment:<br/>force options"]
        ALIGN["Alignment:<br/>fetch_num rounded to 8"]
    end
    
    CONFIG["Create SpAttenConfig"]
    COMPILE["Compile DUT with SimConfig"]
    SIM["Run doSimUntilVoid"]
    
    ARGS --> CSV
    CSV --> TRANSFORM
    TRANSFORM --> QUANT_ADJ
    TRANSFORM --> PRUNE_ADJ
    TRANSFORM --> ALIGN
    QUANT_ADJ --> CONFIG
    PRUNE_ADJ --> CONFIG
    ALIGN --> CONFIG
    CONFIG --> COMPILE
    COMPILE --> SIM
```

**Diagram: TestSpAtten Request Transformation Flow**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:19-100]()

### Request Transformation Logic

The test harness applies several transformations to CSV workload data before simulation [TestSpAtten.scala:58-99]():

| Transformation | Purpose | Logic |
|----------------|---------|-------|
| Quantization mapping | Map 10/12-bit to 8-bit | If `quant_key_bit` ∈ {10, 12}, set to 8 and enable `if_requant` |
| Pruning enforcement | Testing modes | `FORCE_NO_PRUNING`: use full sentence length; `FORCE_LOCAL_PRUNING`: align key/val fetch counts |
| Fetch alignment | Hardware constraint | Round `key_fetch_num` and `val_fetch_num` to multiples of 8 |
| Requantization threshold | Progressive quantization | Set `thres_requantize` to max (enable) or min (disable) based on `if_requant` flag |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:63-99]()

### Verilator and Ramulator2 Integration

The execution layer uses Verilator for RTL simulation and Ramulator2 for DRAM timing via DPI-C:

```mermaid
graph TB
    SPINALHDL["SpinalHDL generates Verilog"]
    SIMCONFIG["SimConfig compilation flags"]
    
    subgraph VerilatorSetup["Verilator Compilation"]
        VERILOG["Generated Verilog files"]
        DPI_SV["DRAMSimDPIDriver.sv"]
        DPI_SO["DRAMSimDPIDriverRamulator2.so"]
        CPP["Verilator C++ model"]
    end
    
    subgraph RuntimeExecution["Runtime Execution"]
        JAVA["Java VM executes simulation"]
        VERILATOR_SIM["Verilator simulation loop"]
        DPI_CALL["DPI-C function calls"]
        RAMULATOR_SIM["Ramulator2 memory simulation"]
    end
    
    SPINALHDL --> VERILOG
    SIMCONFIG --> DPI_SV
    SIMCONFIG --> DPI_SO
    
    VERILOG --> CPP
    DPI_SV --> CPP
    CPP --> VERILATOR_SIM
    
    JAVA --> VERILATOR_SIM
    VERILATOR_SIM --> DPI_CALL
    DPI_CALL --> RAMULATOR_SIM
    DPI_CALL --> DPI_SO
```

**Diagram: Verilator and Ramulator2 Integration**

The DPI bridge is compiled separately [README.md:79-83]() and linked during Verilator compilation [TestSpAtten.scala:132-133]().

**Sources:** [README.md:62-83](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:122-149]()

---

## Simulation Configuration

### Command-Line Parameters

The `run_spatten_hardware.py` script accepts the following parameters [run_spatten_hardware.py:50-59]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `taskfile` | str | *required* | Path to CSV workload file |
| `--num_bufline` | int | 2048 | Number of buffer lines for key/value buffers |
| `--topk_parallelism` | int | 16 | Parallelism of TopK selection engine |
| `--num_multipliers` | int | 64 | Number of parallel multipliers in BMR units |
| `--bandwidth_downsample` | int | 8 | DRAM bandwidth downsampling factor (for scaled experiments) |
| `--select_iteration` | int | -1 | Select specific iteration from CSV (-1 = all) |
| `--with_waveform` | flag | false | Enable FST waveform generation for debugging |

**Sources:** [run_spatten_hardware.py:50-59]()

### Java System Properties

Additional configuration via Java system properties [TestSpAtten.scala:44-52]():

| Property | Type | Purpose |
|----------|------|---------|
| `spatten.requestLimit` | int | Limit total number of requests processed (for debugging) |
| `spatten.selectIteration` | int | Filter to specific iteration_id from CSV |
| `spatten.withWaveform` | boolean | Enable waveform generation (set to "1") |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-52]()

### SpinalHDL SimConfig

The test harness configures SpinalHDL compilation [TestSpAtten.scala:122-149]():

```mermaid
graph LR
    BASE["SimConfig"]
    WAVE{"with_waveform?"}
    FST["SimConfig.withFstWave"]
    SPINAL["SpinalConfig:<br/>bitVectorWidthMax=32768,<br/>SYNC reset"]
    OPT["allOptimisation"]
    FLAGS["Simulator flags:<br/>-Wno-UNSIGNED,<br/>--threads 8"]
    DPI["Add DRAMSimDPIDriver.sv<br/>Link ramulator SO"]
    COMPILE["compile(SpAttenSim)"]
    
    BASE --> WAVE
    WAVE -->|yes| FST
    WAVE -->|no| SPINAL
    FST --> SPINAL
    SPINAL --> OPT
    OPT --> FLAGS
    FLAGS --> DPI
    DPI --> COMPILE
```

**Diagram: SimConfig Build Pipeline**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:122-149]()

---

## Simulation Execution Workflow

### Request Stimulus Generation

The test harness generates request stimulus from CSV data [TestSpAtten.scala:166-203]():

```mermaid
graph TB
    CSVDATA["CSV request data"]
    METADATA["Build request metadata"]
    
    subgraph MetadataFields["Request Metadata Fields"]
        PROFILE["profile_key.bit_count<br/>profile_val.bit_count"]
        SIZE["size_d = 64"]
        FETCH["key_fetch_num (aligned to 8)<br/>val_fetch_num (aligned to 8)"]
        ADDR["key_base_addr<br/>key_requant_base_addr<br/>val_base_addr"]
        UNIV["universal_id (request ID)"]
        REQUANT["thres_requantize"]
        TOPK["topk_latency (calculated)"]
    end
    
    QUERY["Randomize query vector"]
    VALID["Set io.req.valid"]
    LAST["Set io.req.last"]
    WAIT["Wait for io.req.ready"]
    
    CSVDATA --> METADATA
    METADATA --> PROFILE
    METADATA --> SIZE
    METADATA --> FETCH
    METADATA --> ADDR
    METADATA --> UNIV
    METADATA --> REQUANT
    METADATA --> TOPK
    
    PROFILE --> QUERY
    SIZE --> QUERY
    FETCH --> QUERY
    ADDR --> QUERY
    UNIV --> QUERY
    REQUANT --> QUERY
    TOPK --> QUERY
    
    QUERY --> VALID
    VALID --> LAST
    LAST --> WAIT
```

**Diagram: Request Stimulus Generation**

Key addressing scheme [TestSpAtten.scala:182-184]():
- `key_base_addr = 0xAB10000 + 0x10000 * request_id`
- `key_requant_base_addr = 0xAB20000 + 0x10000 * request_id`
- `val_base_addr = 0xCD10000 + 0x10000 * request_id`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:166-203]()

### Response Collection

A parallel thread monitors response output [TestSpAtten.scala:208-252]():

```mermaid
graph TB
    FORK["fork response collection thread"]
    WAIT["Wait for io.resp.valid"]
    CHECK{"Response received?"}
    COUNT["Increment response counter"]
    LOG["Log: universal_id, count"]
    DONE{"All responses?"}
    WRITE_SUMMARY["Write summary.txt"]
    WRITE_SRAM["Write sram-stats.txt"]
    SUCCESS["simSuccess()"]
    
    FORK --> WAIT
    WAIT --> CHECK
    CHECK -->|no| WAIT
    CHECK -->|yes| COUNT
    COUNT --> LOG
    LOG --> DONE
    DONE -->|no| WAIT
    DONE -->|yes| WRITE_SUMMARY
    WRITE_SUMMARY --> WRITE_SRAM
    WRITE_SRAM --> SUCCESS
```

**Diagram: Response Collection Flow**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:208-252]()

### SRAM Access Statistics

The test harness instruments SRAM instances to track access patterns [TestSpAtten.scala:136-147]():

```mermaid
graph TB
    KEYBUF["Key Buffer MultiBankRAM"]
    VALBUF["Value Buffer MultiBankRAM"]
    RESPFIFO["Response FIFOs in MatrixFetcher"]
    
    subgraph Instrumentation["Instrumentation via simPublic()"]
        READ_CNT["count_read counter"]
        WRITE_CNT["count_write counter"]
        PARAMS["depth, width parameters"]
    end
    
    KEYBUF --> READ_CNT
    KEYBUF --> WRITE_CNT
    VALBUF --> READ_CNT
    VALBUF --> WRITE_CNT
    RESPFIFO --> READ_CNT
    RESPFIFO --> WRITE_CNT
    
    READ_CNT --> PARAMS
    WRITE_CNT --> PARAMS
    PARAMS --> SRAMSTATS["Write to sram-stats.txt"]
```

**Diagram: SRAM Instrumentation**

The counters track accesses for:
- **Key buffer** (`buffer_key.data_ram_insts`) [TestSpAtten.scala:136-139]()
- **Value buffer** (`buffer_val.data_ram_insts`) [TestSpAtten.scala:140-143]()
- **Response FIFOs** (`mat_fetcher_inst.stageLoadData.subareaRespFifoCounters`) [TestSpAtten.scala:144-147]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:136-147, 224-249]()

---

## Workload CSV Format

### CSV Structure

The CSV workload file contains per-request statistics extracted from LLM inference. Each row represents one attention computation. Required columns [TestSpAtten.scala:54-72]():

| Column | Type | Description |
|--------|------|-------------|
| `iteration_id` | int | Generation iteration number (filters requests) |
| `sentence_length_L` | int | Total sequence length |
| `key_fetch_num` | int | Number of keys to fetch (after pruning) |
| `value_fetch_num` | int | Number of values to fetch (after pruning) |
| `quant_key_bit` | int | Key quantization bitwidth (-1, 6, 8, 10, 12, 32) |
| `quant_value_bit` | int | Value quantization bitwidth (-1, 6, 8, 10, 12, 32) |
| `if_requant` | bool | Whether to enable progressive quantization |

### Example CSV Entry

```csv
iteration_id,sentence_length_L,key_fetch_num,value_fetch_num,quant_key_bit,quant_value_bit,if_requant
0,512,128,96,8,8,false
1,513,130,98,10,8,true
```

**Sources:** [README.md:67](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:54-72]()

### Request Filtering

The test harness filters CSV rows [TestSpAtten.scala:54-57]():

```mermaid
graph LR
    CSV["All CSV rows"]
    VALID{"iteration_id<br/>is integer?"}
    SELECT{"selectIteration<br/>matches?"}
    LIMIT{"Within<br/>requestLimit?"}
    USE["Use in simulation"]
    
    CSV --> VALID
    VALID -->|yes| SELECT
    VALID -->|no| DISCARD1[Discard]
    SELECT -->|yes| LIMIT
    SELECT -->|no| DISCARD2[Discard]
    LIMIT -->|yes| USE
    LIMIT -->|no| DISCARD3[Discard]
```

**Diagram: CSV Request Filtering**

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:54-56]()

---

## Simulation Outputs

### summary.txt

The primary performance metric file, written on simulation completion [TestSpAtten.scala:217-222]():

**Format:**
```
<taskfile>,<total_cycles>,<num_buffer_lines>,<topk_parallelism>
```

**Example:**
```
hardware/workloads/summary-gpt2-small-wikitext2-per8.csv,1234567,2048,16
```

This file is **appended** to allow accumulation of results from multiple runs.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-222]()

### sram-stats.txt

Buffer access statistics for each SRAM instance [TestSpAtten.scala:224-249]():

**Format:**
```
<buffer_type> 0 0 <width> <total_bits> 1 <read_bandwidth_bps> <write_bandwidth_bps>
```

**Example:**
```
KEYBUF 0 0 256 524288 1 125000000 83333333
VALBUF 0 0 256 524288 1 110000000 75000000
RESPFIFO 0 0 512 16384 1 250000000 250000000
```

Bandwidth calculation [TestSpAtten.scala:231]():
```
bandwidth_bps = access_count * width * 1e9 / simulation_cycles
```

The file tracks three buffer types:
- **KEYBUF**: Key buffer banks [TestSpAtten.scala:226-232]()
- **VALBUF**: Value buffer banks [TestSpAtten.scala:233-239]()
- **RESPFIFO**: MatrixFetcher response FIFOs [TestSpAtten.scala:240-246]()

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:224-249]()

### FST Waveform (Optional)

When `--with_waveform` is enabled, Verilator generates an FST (Fast Signal Trace) waveform file in the working directory [TestSpAtten.scala:116-122]():

```mermaid
graph LR
    FLAG["--with_waveform flag"]
    SIMCONFIG["SimConfig.withFstWave"]
    VERILATOR["Verilator --trace"]
    FST["dump.fst file"]
    GTKWAVE["View with GTKWave"]
    
    FLAG --> SIMCONFIG
    SIMCONFIG --> VERILATOR
    VERILATOR --> FST
    FST --> GTKWAVE
```

**Diagram: Waveform Generation Flow**

**Warning:** Waveform generation significantly slows simulation (10-100x) and produces large files. Use only for debugging specific issues.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:116-122]()

---

## Complete Simulation Flow

Putting it all together, here is the end-to-end simulation execution flow:

```mermaid
graph TB
    START["User invokes:<br/>python run_spatten_hardware.py workload.csv"]
    
    subgraph PythonLayer["Python Layer (run_spatten_hardware.py)"]
        CHECK["Check dependencies"]
        SBT["Run sbt assembly"]
        JAR["Copy JAR to workdir"]
        LINK["Symlink dpi/, ramulator_config.yaml"]
        JAVA["Execute java command"]
    end
    
    subgraph ScalaLayer["Scala Layer (TestSpAtten.scala)"]
        PARSE["Parse command args"]
        CSV["Load CSV workload"]
        TRANSFORM["Transform requests"]
        COMPILE_DUT["Compile SpAttenSim with SpinalHDL"]
        INSTRUMENT["Instrument SRAM counters"]
    end
    
    subgraph SimLayer["Simulation Layer"]
        FORK_RESP["Fork response collection thread"]
        STIMULUS["Generate request stimulus"]
        VERILATOR["Verilator RTL simulation"]
        DPI["DPI-C calls to Ramulator2"]
        COLLECT["Collect responses"]
    end
    
    subgraph OutputLayer["Output Layer"]
        CHECK_DONE{"All responses<br/>collected?"}
        SUMMARY["Write summary.txt"]
        SRAM["Write sram-stats.txt"]
        WAVE["Write dump.fst (optional)"]
        SUCCESS["simSuccess()"]
    end
    
    START --> CHECK
    CHECK --> SBT
    SBT --> JAR
    JAR --> LINK
    LINK --> JAVA
    
    JAVA --> PARSE
    PARSE --> CSV
    CSV --> TRANSFORM
    TRANSFORM --> COMPILE_DUT
    COMPILE_DUT --> INSTRUMENT
    
    INSTRUMENT --> FORK_RESP
    INSTRUMENT --> STIMULUS
    STIMULUS --> VERILATOR
    VERILATOR --> DPI
    VERILATOR --> COLLECT
    
    FORK_RESP --> COLLECT
    COLLECT --> CHECK_DONE
    CHECK_DONE -->|no| COLLECT
    CHECK_DONE -->|yes| SUMMARY
    SUMMARY --> SRAM
    SRAM --> WAVE
    WAVE --> SUCCESS
```

**Diagram: Complete End-to-End Simulation Flow**

**Sources:** [run_spatten_hardware.py:4-62](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-271]()

---

## Common Simulation Scenarios

### Basic Simulation Run

```bash
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

This uses default parameters: 2048 buffer lines, parallelism 16, 64 multipliers.

**Sources:** [README.md:85-89]()

### Custom Hardware Configuration

```bash
python3 run_spatten_hardware.py workload.csv \
    --num_bufline 4096 \
    --topk_parallelism 32 \
    --num_multipliers 128
```

Tests larger buffer and increased parallelism for performance scaling studies.

**Sources:** [run_spatten_hardware.py:53-56]()

### Bandwidth Scaling Study

```bash
python3 run_spatten_hardware.py workload.csv --bandwidth_downsample 4
```

Reduces DRAM bandwidth by 4x to study memory-bound behavior.

**Sources:** [run_spatten_hardware.py:56]()

### Debug Specific Iteration

```bash
python3 run_spatten_hardware.py workload.csv \
    --select_iteration 5 \
    --with_waveform
```

Simulates only iteration 5 from CSV and generates waveform for debugging.

**Sources:** [run_spatten_hardware.py:57-58]()

### Request Limit for Quick Testing

```bash
python3 run_spatten_hardware.py workload.csv
# In Java properties:
env -Dspatten.requestLimit=10 java ...
```

Limits to first 10 requests for rapid iteration during development.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-47]()

---

## Troubleshooting

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing dependencies | `RuntimeError: Dependency X is not available` | Install required tools: `java`, `sbt`, `verilator` [run_spatten_hardware.py:24-28]() |
| Verilator assertion failure | Random crash on startup | Use Verilator v4.218 (known issue with latest versions) [README.md:62-64]() |
| Ramulator not found | `cannot open shared object file` | Build ramulator2 in `third_party/ramulator2/build` [README.md:70-78]() |
| DPI library missing | Link error during simulation | Run `make` in `hardware/dpi/` [README.md:79-83]() |
| CSV parse error | `CSVReader` exception | Verify CSV has header row and all required columns [TestSpAtten.scala:54-57]() |
| Simulation hangs | No output, high CPU | Check waveform with `--with_waveform` to debug stalls |

**Sources:** [README.md:61-83](), [run_spatten_hardware.py:24-28]()

### Debug Workflow

```mermaid
graph TB
    ISSUE["Simulation issue"]
    CHECK_DEPS{"Dependencies<br/>installed?"}
    INSTALL["Install missing tools"]
    CHECK_BUILD{"DPI/Ramulator<br/>built?"}
    BUILD["Build third-party libs"]
    LIMIT["Add --requestLimit=1"]
    WAVE["Enable --with_waveform"]
    GTKWAVE["Inspect waveform in GTKWave"]
    FIX["Identify and fix issue"]
    
    ISSUE --> CHECK_DEPS
    CHECK_DEPS -->|no| INSTALL
    CHECK_DEPS -->|yes| CHECK_BUILD
    INSTALL --> CHECK_BUILD
    CHECK_BUILD -->|no| BUILD
    CHECK_BUILD -->|yes| LIMIT
    BUILD --> LIMIT
    LIMIT --> WAVE
    WAVE --> GTKWAVE
    GTKWAVE --> FIX
```

**Diagram: Debug Workflow**

**Sources:** [README.md:61-89](), [run_spatten_hardware.py:24-28]()

---

## Performance Metrics

### Interpreting Results

The simulation produces several key performance metrics:

| Metric | Source | Calculation | Interpretation |
|--------|--------|-------------|----------------|
| **Total Latency** | summary.txt | Total simulation cycles | End-to-end execution time for workload |
| **Throughput** | summary.txt | requests / total_cycles | Requests processed per cycle |
| **Buffer Bandwidth** | sram-stats.txt | access_count × width × 1e9 / cycles | Read/write bandwidth in bits/sec |
| **Buffer Utilization** | sram-stats.txt | Compare to peak bandwidth | Percentage of available bandwidth used |
| **DRAM Bandwidth** | Ramulator2 logs | Via DPI-C callbacks | Memory subsystem bottleneck analysis |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-249]()

### Example Analysis

Given `summary.txt`:
```
workload.csv,1000000,2048,16
```

- **Latency**: 1,000,000 cycles at 1 GHz = 1 ms
- **Throughput**: If 100 requests, then 0.1 requests/cycle = 100M requests/sec

Given `sram-stats.txt`:
```
KEYBUF 0 0 256 524288 1 128000000 64000000
```

- **Key buffer**: 256-bit width, 524288 total bits = 2048 entries
- **Read bandwidth**: 128 Mb/s
- **Write bandwidth**: 64 Mb/s (2:1 read/write ratio is expected for attention)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-249]()

---

# Page: Simulation Infrastructure

# Simulation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_spatten_hardware.py](run_spatten_hardware.py)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



## Purpose and Scope

This document describes the simulation infrastructure used to validate the SpAtten hardware accelerator. The infrastructure uses a three-layer architecture to bridge high-level workload descriptions (CSV files) to cycle-accurate hardware simulation with realistic memory timing. 

For details on how to run simulations, see [Running Hardware Simulations](#5.2). For workload CSV format and generation, see [Workload Generation](#5.3). For interpreting simulation results, see [Performance Analysis](#5.4).

**Sources:** [run_spatten_hardware.py:1-62](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:1-271]()

---

## Three-Layer Architecture Overview

The simulation infrastructure consists of three distinct layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Python Orchestration"]
        PY_SPATTEN["SpAtten class<br/>(run_spatten_hardware.py)"]
        PY_CHECK["Dependency checking<br/>java, sbt, verilator"]
        PY_COMPILE["SBT compilation<br/>sbt assembly"]
        PY_SETUP["Setup workdir<br/>JAR + symlinks"]
    end
    
    subgraph Layer2["Layer 2: Scala Test Harness"]
        SCALA_MAIN["TestSpAtten.main()<br/>(TestSpAtten.scala)"]
        CSV_READ["CSV workload parsing<br/>CSVReader"]
        REQ_TRANSFORM["Request transformation<br/>quantization adjustments"]
        SPINALHDL["SpinalHDL compilation<br/>SpAttenSim generation"]
        SIMCONFIG["SimConfig setup<br/>waveform, optimization flags"]
    end
    
    subgraph Layer3["Layer 3: Execution Environment"]
        JAVAVM["Java VM<br/>execute JAR"]
        VERILATOR["Verilator simulator<br/>cycle-accurate RTL"]
        DPI_DRIVER["DRAMSimDPIDriver.sv<br/>DPI-C bridge"]
        RAMULATOR["Ramulator2<br/>HBM2 memory timing"]
    end
    
    subgraph Outputs["Output Artifacts"]
        SUMMARY["summary.txt"]
        SRAMSTATS["sram-stats.txt"]
        WAVEFORM["waveform.fst"]
    end
    
    PY_SPATTEN --> PY_CHECK
    PY_CHECK --> PY_COMPILE
    PY_COMPILE --> PY_SETUP
    PY_SETUP --> SCALA_MAIN
    
    SCALA_MAIN --> CSV_READ
    CSV_READ --> REQ_TRANSFORM
    REQ_TRANSFORM --> SPINALHDL
    REQ_TRANSFORM --> SIMCONFIG
    SPINALHDL --> JAVAVM
    SIMCONFIG --> JAVAVM
    
    JAVAVM --> VERILATOR
    VERILATOR --> DPI_DRIVER
    DPI_DRIVER --> RAMULATOR
    
    VERILATOR --> SUMMARY
    VERILATOR --> SRAMSTATS
    VERILATOR -.optional.-> WAVEFORM
```

**Layer 1 (Python)** handles build orchestration, dependency validation, and parameter passing. It compiles the Scala hardware description into a JAR file and sets up the working directory.

**Layer 2 (Scala)** reads CSV workloads, transforms requests based on quantization settings, and uses SpinalHDL to generate Verilog RTL. It also configures the simulation environment (waveform generation, optimization flags, threading).

**Layer 3 (Execution)** runs the actual cycle-accurate simulation using Verilator, with realistic DRAM timing provided by Ramulator2 via DPI-C integration.

**Sources:** [run_spatten_hardware.py:4-46](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-150]()

---

## Python Orchestration Layer

### SpAtten Class

The `SpAtten` class in [run_spatten_hardware.py:4-47]() provides the main Python API for running hardware simulations. It manages the build process and simulation invocation.

```mermaid
graph LR
    INIT["SpAtten.__init__()"]
    CHECK["__check()"]
    COMPILE["__compile()"]
    SIMULATE["simulate()"]
    
    INIT --> CHECK
    CHECK --> COMPILE
    COMPILE --> SIMULATE
    
    CHECK -.validates.-> DEPS["java, sbt, verilator"]
    COMPILE -.runs.-> SBT["sbt assembly"]
    COMPILE -.creates.-> WORKDIR["spatten.workdir/"]
    SIMULATE -.executes.-> JAVA["java -cp spatten-assembly-1.0.jar"]
```

**Sources:** [run_spatten_hardware.py:4-47]()

### Initialization and Build Process

The `__init__` method sets up the working directory (default: `./spatten.workdir`) and triggers compilation:

| Step | Method | Action |
|------|--------|--------|
| 1 | `__check()` | Validates that `java`, `sbt`, and `verilator` are available in PATH |
| 2 | `__compile()` | Runs `sbt assembly` to compile Scala code into JAR |
| 3 | `__compile()` | Copies JAR to workdir and creates symlinks for `ramulator_config.yaml`, `dpi/`, `third_party/` |

The compilation process builds a fat JAR (`spatten-assembly-1.0.jar`) containing all dependencies at [run_spatten_hardware.py:34-43]().

**Sources:** [run_spatten_hardware.py:24-46]()

### Simulation Invocation

The `simulate()` method at [run_spatten_hardware.py:13-21]() invokes the Java simulation with hardware configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `taskfile` | str | Path to CSV workload file |
| `num_bufline` | int | Number of buffer lines for key/value buffers |
| `topk_parallelism` | int | Parallelism level for TopK engine |
| `num_multipliers` | int | Number of parallel multipliers in compute units |
| `bandwidth_downsample` | int | DRAM bandwidth scaling factor |
| `select_iteration` | int | Run only specific iteration (-1 for all) |
| `with_waveform` | bool | Enable FST waveform generation |

The method constructs a Java command with system properties and executes it in the workdir:

```
java -Dspatten.withWaveform=1 -Dspatten.selectIteration=5 \
  -cp spatten-assembly-1.0.jar spatten.sim.TestSpAtten \
  'taskfile.csv' 2048 16 64 8
```

**Sources:** [run_spatten_hardware.py:13-21](), [run_spatten_hardware.py:49-62]()

---

## Scala Test Harness Layer

### TestSpAtten Object Structure

The `TestSpAtten` object at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:16-271]() serves as the main entry point for hardware simulation. It orchestrates CSV parsing, request generation, SpinalHDL compilation, and simulation execution.

```mermaid
graph TB
    MAIN["TestSpAtten.main()"]
    
    subgraph Parsing["CSV Parsing & Configuration"]
        READ_CSV["CSVReader.open()<br/>Parse workload CSV"]
        PARSE_ARGS["Parse command-line args<br/>numBufferLines, topKParallelism, etc."]
        PARSE_SYSPROPS["Parse system properties<br/>requestLimit, selectIteration, withWaveform"]
        TRANSFORM_REQS["Transform CSV rows to requests<br/>Handle quantization, pruning flags"]
    end
    
    subgraph Config["Hardware Configuration"]
        CREATE_AXICONFIG["Create Axi4Config<br/>32-bit addr, 256-bit data"]
        CREATE_SPATTENCONFIG["Create SpAttenConfig<br/>numBufferLines, numMultipliers"]
        SCALEDOWN["SpAttenConfigScaledownDRAMOnly<br/>bandwidth_downsample ratio"]
    end
    
    subgraph Compilation["SpinalHDL Compilation"]
        SIMCONFIG["SimConfig setup<br/>withFstWave, optimization flags"]
        SPINALCONFIG["SpinalConfig<br/>bitVectorWidthMax=32768"]
        ADD_DPI["addRtl DRAMSimDPIDriver.sv<br/>addSimulatorFlag -LDFLAGS"]
        COMPILE["compile(SpAttenSim)"]
    end
    
    subgraph Simulation["Simulation Execution"]
        FORK_STIMULUS["clockDomain.forkStimulus<br/>1000ps period"]
        FORK_RESP["fork: response monitor<br/>wait for all responses"]
        SEND_REQS["Send requests from CSV<br/>nextCSVReq()"]
        WRITE_OUTPUTS["Write summary.txt<br/>Write sram-stats.txt"]
    end
    
    MAIN --> READ_CSV
    MAIN --> PARSE_ARGS
    MAIN --> PARSE_SYSPROPS
    READ_CSV --> TRANSFORM_REQS
    
    PARSE_ARGS --> CREATE_AXICONFIG
    PARSE_ARGS --> CREATE_SPATTENCONFIG
    CREATE_SPATTENCONFIG --> SCALEDOWN
    
    PARSE_SYSPROPS --> SIMCONFIG
    SIMCONFIG --> SPINALCONFIG
    SPINALCONFIG --> ADD_DPI
    ADD_DPI --> COMPILE
    
    COMPILE --> FORK_STIMULUS
    FORK_STIMULUS --> FORK_RESP
    FORK_STIMULUS --> SEND_REQS
    FORK_RESP --> WRITE_OUTPUTS
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:19-271]()

### CSV Workload Parsing

The test harness reads CSV files using the `scala-csv` library at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:34-100](). Each CSV row represents one attention computation request with the following key fields:

| CSV Field | Purpose | Transformation |
|-----------|---------|----------------|
| `iteration_id` | Iteration number for filtering | Used with `selectIteration` filter |
| `quant_key_bit` | Key quantization bitwidth | Normalized to 8/32 bits |
| `quant_value_bit` | Value quantization bitwidth | Normalized to 8/32 bits |
| `key_fetch_num` | Number of keys to fetch | Aligned to 8-element boundary |
| `value_fetch_num` | Number of values to fetch | Aligned to 8-element boundary |
| `if_requant` | Enable progressive quantization | Maps to `thres_requantize` threshold |
| `sentence_length_L` | Total sequence length | Used for pruning calculations |

The transformation logic at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:58-100]() includes several optional flags for testing:

- `FORCE_NO_PRUNING`: Fetches entire sequence (sets fetch_num = sentence_length_L)
- `FORCE_LOCAL_PRUNING`: Adjusts key/value fetch ratios for local pruning
- `FORCE_8B_QUANTIZATION`: Forces 8-bit quantization, disables requantization
- `FORCE_NO_QUANTIZATION`: Uses 32-bit (no quantization)

Quantization bitwidths of 10 or 12 are normalized to 8-bit with requantization enabled at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:75-87]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:34-100]()

### Hardware Configuration

The hardware configuration is created at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:102-109]():

```scala
val config = SpAttenConfigScaledownDRAMOnly(
    SpAttenConfig(
        dramBusConfig = axiConfig, 
        numBufferLines = numBufferLines,
        numMultipliers = numMultipliers
    ), 
    ratio = bandwidthDownsample
)
```

The `Axi4Config` at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:20-32]() specifies a 32-bit address space with 256-bit data bus. Most AXI4 optional features are disabled for simplicity (no burst, lock, cache, QoS).

The `SpAttenConfigScaledownDRAMOnly` wrapper applies bandwidth downsampling by scaling DRAM timing parameters, allowing faster simulation of lower-bandwidth scenarios.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:20-32](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:102-109]()

### SpinalHDL Compilation and SimConfig

The `SimConfig` at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:122-149]() configures the Verilator simulation environment:

| Configuration | Setting | Purpose |
|---------------|---------|---------|
| Waveform | `SimConfig.withFstWave` | Generate FST waveform if `spatten.withWaveform=1` |
| Bit Vector Width | `bitVectorWidthMax = 32768` | Support wide vectors (e.g., 128×256-bit query) |
| Reset Type | `SYNC` | Synchronous reset for all clock domains |
| Optimization | `allOptimisation` | Enable Verilator optimization passes |
| Threading | `--threads 8` | Multi-threaded simulation |
| Trace Threading | `--trace-threads 2` | Parallel waveform writing |
| DPI Integration | `-L${cwd}/dpi/ -l:DRAMSimDPIDriverRamulator2.so` | Link Ramulator2 DPI library |

The compilation process generates Verilog from the `SpAttenSim` component and builds a Verilator C++ model. The DPI SystemVerilog file `DRAMSimDPIDriver.sv` is added at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:132]() to interface with Ramulator2.

Additionally, internal counters are made public for SRAM statistics collection at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:136-148]():
- Key/value buffer read/write counters
- Response FIFO read/write counters

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:122-149]()

---

## Execution Layer

### Simulation Control Flow

The simulation execution uses SpinalSim's clock domain management and concurrent process forking:

```mermaid
graph TB
    START["doSimUntilVoid"]
    
    subgraph MainThread["Main Thread"]
        FORK_CLK["clockDomain.forkStimulus(1000ps)"]
        INIT_SIGNALS["io.req.valid = false<br/>io.resp.ready = true"]
        SEND_LOOP["Loop: Send requests<br/>for i in 0 until reqs.size"]
        WAIT_READY["Wait until req.ready"]
        NEXT_REQ["nextCSVReq(i)<br/>Populate request fields"]
        FINAL_INVALID["io.req.valid = false"]
    end
    
    subgraph RespThread["Response Monitor Fork"]
        RESP_WAIT["Wait for io.resp.valid"]
        RESP_COUNT["Increment cntPop<br/>Print response ID"]
        RESP_CHECK{"cntPop < reqs.size?"}
        WRITE_SUMMARY["Write summary.txt<br/>time, numBufferLines, topKParallelism"]
        WRITE_SRAM["Write sram-stats.txt<br/>buffer access counters"]
        SIM_SUCCESS["simSuccess()"]
    end
    
    START --> FORK_CLK
    FORK_CLK --> INIT_SIGNALS
    INIT_SIGNALS --> SEND_LOOP
    SEND_LOOP --> WAIT_READY
    WAIT_READY --> NEXT_REQ
    NEXT_REQ --> SEND_LOOP
    SEND_LOOP --> FINAL_INVALID
    
    FORK_CLK -.fork.-> RESP_WAIT
    RESP_WAIT --> RESP_COUNT
    RESP_COUNT --> RESP_CHECK
    RESP_CHECK -->|Yes| RESP_WAIT
    RESP_CHECK -->|No| WRITE_SUMMARY
    WRITE_SUMMARY --> WRITE_SRAM
    WRITE_SRAM --> SIM_SUCCESS
```

The main thread at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:254-266]() sends requests sequentially, waiting for `io.req.ready` before each request. The forked response monitor at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:208-252]() runs concurrently, counting responses and terminating simulation when all responses are received.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:151-267]()

### Request Generation

The `nextCSVReq()` function at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:166-203]() populates the hardware request interface from CSV data:

| Field | Source | Notes |
|-------|--------|-------|
| `query` | Randomized | Query vector Q (not used in simulation) |
| `metadata.profile_key.bit_count` | `req.quant_key_bit` | 6, 8, or 32 bits |
| `metadata.profile_key.fused_mat` | Derived | 2 for 6-bit, 1 otherwise |
| `metadata.profile_val.bit_count` | `req.quant_val_bit` | 6, 8, or 32 bits |
| `metadata.size_d` | Fixed | 64 (head dimension) |
| `metadata.key_fetch_num` | `req.key_fetch_num` | Aligned to 8-element boundary |
| `metadata.val_fetch_num` | `req.val_fetch_num` | Aligned to 8-element boundary |
| `metadata.key_base_addr` | Computed | 0xAB10000 + 0x10000 * id |
| `metadata.key_requant_base_addr` | Computed | 0xAB20000 + 0x10000 * id |
| `metadata.val_base_addr` | Computed | 0xCD10000 + 0x10000 * id |
| `metadata.thres_requantize` | `req.if_requant` | Max value if true, min otherwise |
| `metadata.topk_latency` | Computed | `topKLatency(key_fetch_num, val_fetch_num, topKParallelism)` |
| `metadata.universal_id` | Sequential | Request ID for tracking |

For 6-bit quantization (fused matrices), requests are batched into pairs with `io.req.last` indicating the final part at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:194-202]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:166-203]()

### Verilator and Ramulator2 Integration

The simulation uses Verilator for cycle-accurate RTL simulation and Ramulator2 for realistic DRAM timing. The integration occurs through DPI-C:

```mermaid
graph LR
    VERILATOR["Verilator<br/>C++ RTL Simulator"]
    DPI_SV["DRAMSimDPIDriver.sv<br/>SystemVerilog DPI module"]
    DPI_CPP["DRAMSimDPIDriverRamulator2.so<br/>C++ shared library"]
    RAMULATOR["Ramulator2<br/>HBM2 memory simulator"]
    
    VERILATOR <-->|"DPI function calls"| DPI_SV
    DPI_SV <-->|"import/export DPI"| DPI_CPP
    DPI_CPP <-->|"Ramulator2 API"| RAMULATOR
    
    YAML["ramulator_config.yaml<br/>HBM2 timing parameters"]
    YAML -.configures.-> RAMULATOR
```

The `DRAMSimDPIDriver.sv` module (linked at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:132]()) exposes DPI functions for memory initialization, read/write operations, and cycle stepping. The shared library (`-l:DRAMSimDPIDriverRamulator2.so`) implements these functions using Ramulator2 APIs, configured via `ramulator_config.yaml`.

The clock domain is forked with a 1000ps (1ns) period at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:157](), providing a 1 GHz simulation clock.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:132-133](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:157]()

---

## Output Generation

### Summary Statistics

The simulation generates `summary.txt` at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-222]() with the following format:

```
<taskfile>,<total_cycles>,<numBufferLines>,<topKParallelism>
```

This single-line summary captures the total execution time in clock cycles and the key hardware configuration parameters. The file is opened in append mode, allowing multiple simulation runs to be aggregated.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:217-222]()

### SRAM Access Statistics

The `sram-stats.txt` file at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:224-249]() records detailed buffer access patterns:

```
<BUFFER_TYPE> 0 0 <width> <total_bits> 1 <read_bw> <write_bw>
```

Each line represents one SRAM bank with the following fields:

| Field | Description | Calculation |
|-------|-------------|-------------|
| `BUFFER_TYPE` | Buffer identifier | `KEYBUF`, `VALBUF`, or `RESPFIFO` |
| `width` | Data width in bits | From hardware configuration |
| `total_bits` | Total capacity | `depth * width` |
| `read_bw` | Read bandwidth (bits/sec) | `count_read * width * 1e9 / total_cycles` |
| `write_bw` | Write bandwidth (bits/sec) | `count_write * width * 1e9 / total_cycles` |

The statistics are collected from counter values made public during compilation at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:136-148](). These counters track:
- Key buffer multi-bank RAM read/write accesses
- Value buffer multi-bank RAM read/write accesses
- Matrix fetcher response FIFO read/write accesses

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:224-249]()

### Optional Waveform Output

When `--with_waveform` is enabled (or `-Dspatten.withWaveform=1`), the simulation generates `waveform.fst` using the Fast Signal Trace format. This is configured at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:116-122]():

```scala
val withWaveform = System.getProperty("spatten.withWaveform") == "1"
val simCompiled = (if (withWaveform) SimConfig.withFstWave else SimConfig)
```

The FST format provides compressed waveform storage suitable for debugging hardware behavior. Waveforms can be viewed using GTKWave or other compatible viewers.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:116-122]()

---

## Key Implementation Details

### System Property Configuration

The test harness supports several Java system properties for runtime configuration:

| Property | Default | Purpose |
|----------|---------|---------|
| `spatten.requestLimit` | `Int.MaxValue` | Limit number of requests processed |
| `spatten.selectIteration` | -1 | Process only specific iteration ID from CSV |
| `spatten.withWaveform` | "0" | Enable FST waveform generation |

These properties are parsed at [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-52]() and passed through the Python layer at [run_spatten_hardware.py:15-18]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-52](), [run_spatten_hardware.py:15-18]()

### Working Directory Structure

The Python layer creates a working directory with the following structure:

```
spatten.workdir/
├── spatten-assembly-1.0.jar      # Compiled Scala code
├── ramulator_config.yaml         # Symlink to HBM2 configuration
├── dpi/                          # Symlink to DPI library sources
│   ├── DRAMSimDPIDriver.sv
│   └── DRAMSimDPIDriverRamulator2.so
├── third_party/                  # Symlink to Ramulator2 libraries
│   └── ramulator2/
├── summary.txt                   # Generated after simulation
└── sram-stats.txt               # Generated after simulation
```

The JAR is copied while other files are symlinked at [run_spatten_hardware.py:43-46]() to avoid duplication.

**Sources:** [run_spatten_hardware.py:30-46]()

### Error Handling

The infrastructure includes error handling at multiple levels:

1. **Dependency validation** at [run_spatten_hardware.py:24-28](): Checks for `java`, `sbt`, `verilator` availability
2. **Compilation verification** at [run_spatten_hardware.py:37-41](): Validates JAR file existence after build
3. **Simulation execution** at [run_spatten_hardware.py:20-21](): Checks return value and raises `RuntimeError` on failure

**Sources:** [run_spatten_hardware.py:20-21](), [run_spatten_hardware.py:24-28](), [run_spatten_hardware.py:37-41]()

---

# Page: Running Hardware Simulations

# Running Hardware Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_hardware.py](run_spatten_hardware.py)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



This page provides a step-by-step guide for executing hardware simulations of the SpAtten accelerator. It covers the complete workflow from building prerequisites through running simulations with various configurations to collecting results. For information about the simulation infrastructure architecture, see [Simulation Infrastructure](#5.1). For creating custom workloads, see [Workload Generation](#5.3). For analyzing simulation outputs, see [Performance Analysis](#5.4).

## Prerequisites

Before running hardware simulations, the following dependencies must be installed and accessible in your PATH:

| Dependency | Version Requirement | Purpose |
|------------|-------------------|---------|
| Verilator | v4.218 (recommended) | RTL simulation engine |
| SBT | Any recent version | Scala build tool |
| Java | JDK 8 or later | Running compiled simulation |
| GCC/G++ | >= 12 | Building Ramulator2 and DPI library |
| CMake | Any recent version | Building Ramulator2 |

**Important**: Verilator versions newer than v4.218 have a known issue (verilator/verilator#4424) that may cause random assertion failures on simulation startup. Use v4.218 as recommended in [README.md:62-64]().

**Sources**: [README.md:61-66](), [run_spatten_hardware.py:24-28]()

## Initial Build Process

Before running any simulations, two components must be built: Ramulator2 memory simulator and the DPI bridge interface.

### Building Ramulator2

Ramulator2 provides cycle-accurate DRAM timing simulation integrated via DPI-C:

```bash
cd spatten_hardware/hardware/third_party/ramulator2
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make
```

This builds the Ramulator2 shared library that will be linked with Verilator during simulation.

**Sources**: [README.md:70-78]()

### Building DPI Interface

The DPI interface (`DRAMSimDPIDriver`) connects Verilator's SystemVerilog simulation to Ramulator2's C++ API:

```bash
cd spatten_hardware/hardware/dpi
make
```

This produces `DRAMSimDPIDriverRamulator2.so`, which is loaded dynamically during simulation.

**Sources**: [README.md:79-84]()

## Basic Simulation Workflow

```mermaid
flowchart TB
    USER["User invokes<br/>python run_spatten_hardware.py"]
    
    INIT["SpAtten.__init__()"]
    CHECK["__check()<br/>Verify dependencies exist"]
    COMPILE["__compile()<br/>SBT assembly"]
    JAR["spatten-assembly-1.0.jar<br/>created in workdir"]
    SYMLINK["Create symlinks<br/>dpi/, ramulator_config.yaml"]
    
    SIMULATE["simulate() method"]
    JAVA["Launch Java VM with<br/>spatten.sim.TestSpAtten"]
    
    TESTSPAT["TestSpAtten.main()"]
    READCSV["CSVReader.open()<br/>Read workload file"]
    TRANSFORM["Transform CSV rows<br/>to request objects"]
    SPINALHDL["SpinalHDL compile<br/>Generate Verilog"]
    VERILATOR["Verilator compilation<br/>Create C++ model"]
    
    DOSIM["doSimUntilVoid"]
    STIMULUS["clockDomain.forkStimulus<br/>Drive clock"]
    FORK_RESP["Fork: Wait for responses"]
    FEED_REQ["Main: Feed requests<br/>from CSV data"]
    
    COMPLETE["All responses received"]
    WRITE_SUMMARY["Write summary.txt"]
    WRITE_SRAM["Write sram-stats.txt"]
    WAVE["Optional: FST waveform"]
    
    USER --> INIT
    INIT --> CHECK
    CHECK --> COMPILE
    COMPILE --> JAR
    JAR --> SYMLINK
    SYMLINK --> SIMULATE
    
    SIMULATE --> JAVA
    JAVA --> TESTSPAT
    
    TESTSPAT --> READCSV
    READCSV --> TRANSFORM
    TRANSFORM --> SPINALHDL
    SPINALHDL --> VERILATOR
    VERILATOR --> DOSIM
    
    DOSIM --> STIMULUS
    STIMULUS --> FORK_RESP
    STIMULUS --> FEED_REQ
    
    FORK_RESP --> COMPLETE
    FEED_REQ --> COMPLETE
    COMPLETE --> WRITE_SUMMARY
    COMPLETE --> WRITE_SRAM
    COMPLETE --> WAVE
```

**Sources**: [run_spatten_hardware.py:5-46](), [TestSpAtten.scala:19-270]()

## Running a Simulation

The primary interface for running simulations is `run_spatten_hardware.py`:

```bash
python run_spatten_hardware.py <taskfile> [options]
```

### Required Arguments

- **taskfile**: Path to CSV workload file containing per-layer attention statistics. Example workload files are provided in `hardware/workloads/`.

### Optional Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num_bufline` | int | 2048 | Number of buffer lines for key/value storage |
| `--topk_parallelism` | int | 16 | Parallelism of TopK selection engine |
| `--num_multipliers` | int | 64 | Number of parallel multipliers in compute units |
| `--bandwidth_downsample` | int | 8 | DRAM bandwidth scaling factor |
| `--select_iteration` | int | -1 | Select specific iteration from workload (-1 = all) |
| `--with_waveform` | flag | false | Enable FST waveform generation |

**Sources**: [run_spatten_hardware.py:49-62](), [TestSpAtten.scala:34-42]()

### Example Usage

Basic simulation with default parameters:
```bash
python run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

Simulation with custom buffer size and waveform generation:
```bash
python run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv \
    --num_bufline 4096 \
    --with_waveform
```

Simulate only the 5th iteration from workload:
```bash
python run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv \
    --select_iteration 5
```

**Sources**: [README.md:85-89]()

## Simulation Execution Flow

```mermaid
sequenceDiagram
    participant PY as run_spatten_hardware.py
    participant SBT as SBT Build System
    participant JVM as Java VM
    participant TEST as TestSpAtten.scala
    participant SPINAL as SpinalHDL Compiler
    participant VER as Verilator Simulation
    participant RAM as Ramulator2 DPI
    
    PY->>SBT: sbt assembly
    SBT-->>PY: spatten-assembly-1.0.jar
    
    PY->>JVM: java -cp spatten-assembly-1.0.jar<br/>spatten.sim.TestSpAtten
    JVM->>TEST: main(args)
    
    TEST->>TEST: CSVReader.open(taskfile)
    TEST->>TEST: Parse CSV rows to requests
    
    TEST->>SPINAL: SimConfig.compile(SpAttenSim)
    SPINAL->>SPINAL: Generate Verilog from Scala
    SPINAL->>VER: Invoke verilator compilation
    VER-->>SPINAL: C++ simulation model
    
    TEST->>VER: doSimUntilVoid
    VER->>VER: clockDomain.forkStimulus()
    
    loop For each request
        TEST->>VER: io.req.valid = true<br/>nextCSVReq(i)
        VER->>RAM: AXI4 read request (DPI-C)
        RAM-->>VER: DRAM read response
        VER->>VER: Process through pipeline
        VER->>TEST: io.resp.valid = true
    end
    
    TEST->>TEST: Write summary.txt
    TEST->>TEST: Write sram-stats.txt
    TEST->>VER: simSuccess()
```

**Sources**: [run_spatten_hardware.py:13-21](), [TestSpAtten.scala:151-267]()

## Working Directory Structure

The `SpAtten` class creates a working directory (`spatten.workdir` by default) with the following structure:

```
spatten.workdir/
├── spatten-assembly-1.0.jar       # Compiled Scala/SpinalHDL code
├── dpi/ -> ../hardware/dpi/        # Symbolic link to DPI library
├── third_party/ -> ../hardware/third_party/  # Symbolic link to Ramulator2
├── ramulator_config.yaml -> ../hardware/ramulator_config.yaml
├── summary.txt                     # Performance results (created after simulation)
├── sram-stats.txt                  # Buffer access statistics (created after simulation)
└── SpAttenSim.fst                  # Waveform file (if --with_waveform enabled)
```

**Sources**: [run_spatten_hardware.py:5-46]()

## Request Transformation

The Scala test harness (`TestSpAtten.scala`) transforms CSV workload data into hardware request objects. Each CSV row represents one attention computation with the following key fields:

### CSV to Request Mapping

```mermaid
graph LR
    CSV["CSV Row Fields"]
    
    QUANT_K["quant_key_bit"]
    QUANT_V["quant_value_bit"]
    KEY_FETCH["key_fetch_num"]
    VAL_FETCH["value_fetch_num"]
    REQUANT["if_requant"]
    ITER["iteration_id"]
    
    TRANSFORM["Request Transformation<br/>Lines 57-100"]
    
    META["SpAttenRequest.metadata"]
    PROFILE_K["profile_key.bit_count"]
    PROFILE_V["profile_val.bit_count"]
    FETCH_K["key_fetch_num (aligned)"]
    FETCH_V["val_fetch_num (aligned)"]
    THRESH["thres_requantize"]
    
    CSV --> QUANT_K
    CSV --> QUANT_V
    CSV --> KEY_FETCH
    CSV --> VAL_FETCH
    CSV --> REQUANT
    CSV --> ITER
    
    QUANT_K --> TRANSFORM
    QUANT_V --> TRANSFORM
    KEY_FETCH --> TRANSFORM
    VAL_FETCH --> TRANSFORM
    REQUANT --> TRANSFORM
    ITER --> TRANSFORM
    
    TRANSFORM --> META
    META --> PROFILE_K
    META --> PROFILE_V
    META --> FETCH_K
    META --> FETCH_V
    META --> THRESH
```

### Transformation Rules

The transformation applies several adjustments to raw CSV data:

1. **Quantization normalization** [TestSpAtten.scala:75-87]():
   - `quant_key_bit` or `quant_val_bit` of -1, 10, or 12 → normalized to 8-bit
   - Sets `if_requant = true` for progressive quantization

2. **Alignment requirements** [TestSpAtten.scala:180-181]():
   - `key_fetch_num` and `val_fetch_num` rounded up to multiples of 8

3. **Batch handling for 6-bit quantization** [TestSpAtten.scala:194-202]():
   - Two matrices fused into single request
   - Uses `batch_part_id` to track fused pairs

4. **Filtering by iteration** [TestSpAtten.scala:49-56]():
   - If `--select_iteration` specified, only processes that iteration
   - Controlled via `-Dspatten.selectIteration` system property

**Sources**: [TestSpAtten.scala:54-100](), [TestSpAtten.scala:166-202]()

## Configuration Parameters

### SpAttenConfig Construction

The simulation creates a scaled-down configuration object that adjusts DRAM bandwidth:

```scala
val config = SpAttenConfigScaledownDRAMOnly(
    SpAttenConfig(
        dramBusConfig = axiConfig,
        numBufferLines = numBufferLines,    // From command line
        numMultipliers = numMultipliers     // From command line
    ),
    ratio = bandwidthDownsample            // From command line
)
```

This is instantiated in [TestSpAtten.scala:102-109]().

### Verilator Compilation Flags

The simulation uses specific Verilator flags for optimal performance:

| Flag | Purpose |
|------|---------|
| `-Wno-UNSIGNED` | Suppress unsigned comparison warnings |
| `--threads 8` | Enable 8-thread parallel simulation |
| `--trace-threads 2` | Use 2 threads for waveform tracing |
| `-LDFLAGS -L${cwd}/dpi/` | Link path for DPI library |
| `-LDFLAGS -l:DRAMSimDPIDriverRamulator2.so` | Link Ramulator2 DPI library |

**Sources**: [TestSpAtten.scala:122-134]()

## System Properties for Fine Control

Additional simulation behavior can be controlled via Java system properties passed through the Python script:

### spatten.withWaveform

Enables FST waveform generation for debugging:

```python
# In run_spatten_hardware.py line 16
if with_waveform:
    options += " -Dspatten.withWaveform=1 "
```

Checked in Scala: [TestSpAtten.scala:116-120]()

### spatten.selectIteration

Filters workload to single iteration:

```python
# In run_spatten_hardware.py line 17-18
if select_iteration >= 0:
    options += f" -Dspatten.selectIteration={select_iteration} "
```

Checked in Scala: [TestSpAtten.scala:49-52]()

### spatten.requestLimit

Limits total number of requests processed (useful for testing):

```scala
val requestLimit = Try(System.getProperty("spatten.requestLimit").toInt)
    .getOrElse(Int.MaxValue)
```

Applied in [TestSpAtten.scala:44-47]()

**Sources**: [run_spatten_hardware.py:14-18](), [TestSpAtten.scala:44-52, 116-120]()

## Output Files

### summary.txt

Single-line CSV format containing aggregated performance metrics:

```
<taskfile>,<total_cycles>,<num_bufferlines>,<topk_parallelism>
```

Written in [TestSpAtten.scala:217-222](). The total cycle count represents end-to-end simulation time for all requests.

### sram-stats.txt

Per-buffer access statistics for key buffer, value buffer, and response FIFOs:

```
KEYBUF 0 0 <width> <total_bits> 1 <read_bw> <write_bw>
VALBUF 0 0 <width> <total_bits> 1 <read_bw> <write_bw>
RESPFIFO 0 0 <width> <total_bits> 1 <read_bw> <write_bw>
```

Where bandwidths are in bits per second (simulated time). Written in [TestSpAtten.scala:224-249]().

### SpAttenSim.fst (optional)

FST waveform file for detailed signal-level debugging, generated only when `--with_waveform` is specified. Can be viewed with GTKWave or similar waveform viewers.

**Sources**: [TestSpAtten.scala:217-249]()

## Memory Access Tracking

The simulation instruments key buffers to count read/write accesses:

```mermaid
graph TB
    DUT["SpAttenSim DUT"]
    
    KEYBUF["buffer_key.data_ram_insts"]
    VALBUF["buffer_val.data_ram_insts"]
    RESPFIFO["mat_fetcher_inst.stageLoadData<br/>.subareaRespFifoCounters"]
    
    COUNT_R["count_read.value<br/>(simPublic)"]
    COUNT_W["count_write.value<br/>(simPublic)"]
    
    COLLECT["Collect at simulation end"]
    SRAMSTATS["Write sram-stats.txt"]
    
    DUT --> KEYBUF
    DUT --> VALBUF
    DUT --> RESPFIFO
    
    KEYBUF --> COUNT_R
    KEYBUF --> COUNT_W
    VALBUF --> COUNT_R
    VALBUF --> COUNT_W
    RESPFIFO --> COUNT_R
    RESPFIFO --> COUNT_W
    
    COUNT_R --> COLLECT
    COUNT_W --> COLLECT
    
    COLLECT --> SRAMSTATS
```

Signals marked `simPublic()` are accessible from the Scala testbench even though they're internal to the Verilog module. This instrumentation is set up in [TestSpAtten.scala:136-148]() and collected in [TestSpAtten.scala:224-249]().

**Sources**: [TestSpAtten.scala:136-148, 224-249]()

## Debugging Options

### Compile-Time Debug Flags

In [TestSpAtten.scala:58-61](), several force flags can be manually enabled for testing:

```scala
val FORCE_NO_PRUNING       = false  // Disable all token pruning
val FORCE_LOCAL_PRUNING    = false  // Force local V pruning only
val FORCE_8B_QUANTIZATION  = false  // Force 8-bit quantization
val FORCE_NO_QUANTIZATION  = false  // Disable quantization (32-bit)
```

These must be modified in source code and recompiled.

### Waveform Debugging

Enable waveform generation to trace all signals:

```bash
python run_spatten_hardware.py workload.csv --with_waveform
```

The resulting `SpAttenSim.fst` can be opened in GTKWave:

```bash
gtkwave spatten.workdir/SpAttenSim.fst
```

**Warning**: Waveform generation significantly increases simulation time and disk usage. Only use for debugging specific issues.

**Sources**: [TestSpAtten.scala:58-61, 116-120]()

## Troubleshooting

### Assertion Failures on Startup

**Symptom**: Random assertion failures immediately after simulation starts.

**Cause**: Verilator version > v4.218 has a known threading issue.

**Solution**: Use Verilator v4.218 exactly as specified in prerequisites.

**Reference**: [README.md:62-64]()

### Dependency Not Found

**Symptom**: `RuntimeError: Dependency X is not available`

**Cause**: Missing prerequisite in PATH.

**Solution**: Install the missing dependency and ensure it's in your PATH. The check occurs in [run_spatten_hardware.py:24-28]().

### Compilation Failure

**Symptom**: `RuntimeError: Failed to compile SpAtten source code`

**Cause**: SBT compilation error, possibly due to missing dependencies or incompatible Scala version.

**Solution**: Check that all Scala dependencies in `build.sbt` are accessible. The build process is in [run_spatten_hardware.py:37-39]().

### Simulation Hangs

**Symptom**: Simulation runs indefinitely without producing results.

**Cause**: Request/response handshake deadlock or incorrectly formatted workload.

**Solution**: Enable waveform generation to debug the pipeline state. Check that CSV workload has valid data for all required fields.

**Sources**: [run_spatten_hardware.py:20-28, 37-39]()

---

# Page: Workload Generation

# Workload Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/mt_bench.jsonl](data/mt_bench.jsonl)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



## Purpose and Scope

This document describes how to create and transform workloads for hardware simulation in SpAtten. Workloads are defined in CSV format and contain per-request statistics that drive the hardware simulation. The transformation pipeline converts high-level workload parameters into hardware-compatible request metadata.

For information about running simulations with these workloads, see [Running Hardware Simulations](#5.2). For analyzing the results of workload execution, see [Performance Analysis](#5.4). For the overall simulation infrastructure, see [Simulation Infrastructure](#5.1).

---

## CSV Workload Format

Hardware simulations consume workloads defined in CSV files. Each row represents a single attention computation request with associated metadata.

### Required CSV Columns

The following table describes the expected columns in a workload CSV file:

| Column Name | Type | Description |
|------------|------|-------------|
| `iteration_id` | Integer | Iteration or sequence position identifier |
| `quant_key_bit` | Integer | Key quantization bitwidth (8, 10, 12, or -1 for special handling) |
| `quant_value_bit` | Integer | Value quantization bitwidth (8, 10, 12, or -1 for special handling) |
| `sentence_length_L` | Integer | Total sequence length (L) |
| `key_fetch_num` | Integer | Number of key tokens to fetch (after pruning) |
| `value_fetch_num` | Integer | Number of value tokens to fetch (after pruning) |
| `if_requant` | Boolean | Whether progressive quantization (requantization) is enabled |

### Special Quantization Values

- **-1**: Indicates default 8-bit quantization with requantization enabled
- **10 or 12**: Automatically converted to 8-bit with requantization enabled
- **6**: Special mode for fused matrix handling with batched requests

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:34-100]()

---

## Request Transformation Pipeline

The CSV workload undergoes multiple transformation stages before becoming hardware requests. This allows testing different scenarios and ensures hardware compatibility.

### Transformation Flow Diagram

```mermaid
graph TB
    CSV["CSV File<br/>(args[0])"]
    
    subgraph "CSV Parsing Stage"
        READ["CSVReader.open<br/>allWithHeaders()"]
        FILTER["Filter by iteration_id"]
    end
    
    subgraph "Force Flag Application"
        CHECK_PRUNE["FORCE_NO_PRUNING?"]
        CHECK_LOCAL["FORCE_LOCAL_PRUNING?"]
        CHECK_8B["FORCE_8B_QUANTIZATION?"]
        CHECK_32B["FORCE_NO_QUANTIZATION?"]
    end
    
    subgraph "Quantization Normalization"
        QNORM["Normalize quant_*_bit<br/>-1/10/12 → 8-bit<br/>Update if_requant"]
    end
    
    subgraph "Hardware Request Generation"
        METADATA["Populate RequestMetadata<br/>profile_key/val<br/>fetch_nums<br/>addresses"]
        BATCHING["Handle 6-bit batching<br/>Set batch_part_id<br/>Set last flag"]
    end
    
    OUTPUT["Hardware Request<br/>io.req"]
    
    CSV --> READ
    READ --> FILTER
    FILTER --> CHECK_PRUNE
    CHECK_PRUNE --> CHECK_LOCAL
    CHECK_LOCAL --> CHECK_8B
    CHECK_8B --> CHECK_32B
    CHECK_32B --> QNORM
    QNORM --> METADATA
    METADATA --> BATCHING
    BATCHING --> OUTPUT
```

### Force Flags for Testing

The transformation stage supports several compile-time flags for testing specific scenarios:

```scala
val FORCE_NO_PRUNING       = false  // Set key/val_fetch_num = sentence_length_L
val FORCE_LOCAL_PRUNING    = false  // Adjust fetch_num for local pruning simulation
val FORCE_8B_QUANTIZATION  = false  // Override to 8-bit, disable requantization
val FORCE_NO_QUANTIZATION  = false  // Override to 32-bit full precision
```

These flags are defined at [TestSpAtten.scala:58-61]() and can be modified to test different hardware behaviors.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:54-100, 166-203]()

---

## Quantization Transformation Logic

The quantization bitwidth from the CSV undergoes normalization to ensure hardware compatibility.

### Quantization Decision Table

| Input `quant_*_bit` | Output Bitwidth | `if_requant` | Notes |
|---------------------|-----------------|--------------|-------|
| -1 | 8 | true | Default quantized mode with progressive requantization |
| 10 | 8 | true | Downsampled to 8-bit with requantization |
| 12 | 8 | true | Downsampled to 8-bit with requantization |
| 8 | 8 | (unchanged) | Native 8-bit mode |
| 6 | 6 | (unchanged) | Special fused matrix mode |
| 32 | 32 | (unchanged) | Full precision mode (rare) |

When `FORCE_8B_QUANTIZATION` is enabled, all bitwidths are set to 8 and `if_requant` is disabled. When `FORCE_NO_QUANTIZATION` is enabled, all bitwidths are set to 32.

### Quantization Transformation Diagram

```mermaid
graph LR
    subgraph "Input Bitwidth"
        IN_NEG1["-1"]
        IN_10["10/12"]
        IN_8["8"]
        IN_6["6"]
    end
    
    subgraph "Normalization"
        NORM["Quantization<br/>Normalizer"]
    end
    
    subgraph "Output Configuration"
        OUT_8_REQ["8-bit + requant"]
        OUT_8["8-bit"]
        OUT_6["6-bit (fused)"]
    end
    
    IN_NEG1 --> NORM
    IN_10 --> NORM
    IN_8 --> NORM
    IN_6 --> NORM
    
    NORM --> OUT_8_REQ
    NORM --> OUT_8
    NORM --> OUT_6
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:74-99]()

---

## Hardware Request Metadata Population

After transformation, CSV data is converted into hardware request metadata structures.

### Request Metadata Fields

```scala
// From CSV to Hardware Metadata
metadata.profile_key.bit_count      // ← quant_key_bit (normalized)
metadata.profile_key.fused_mat      // ← 2 if 6-bit, else 1
metadata.profile_val.bit_count      // ← quant_val_bit (normalized)
metadata.profile_val.fused_mat      // ← 2 if 6-bit, else 1
metadata.size_d                     // ← Fixed at 64 (head dimension)
metadata.key_fetch_num              // ← Rounded to 8x multiple
metadata.val_fetch_num              // ← Rounded to 8x multiple
metadata.key_base_addr              // ← 0xAB10000 + 0x10000 * request_id
metadata.key_requant_base_addr      // ← 0xAB20000 + 0x10000 * request_id
metadata.val_base_addr              // ← 0xCD10000 + 0x10000 * request_id
metadata.thres_requantize           // ← Max if if_requant, else Min
metadata.topk_latency               // ← Calculated from fetch numbers
metadata.universal_id               // ← Request ID for tracking
```

### Fetch Number Alignment

Fetch numbers are rounded up to 8-element boundaries for hardware efficiency:

```scala
metadata.key_fetch_num = (req.key_fetch_num + 7) / 8 * 8
metadata.val_fetch_num = (req.val_fetch_num + 7) / 8 * 8
```

This ensures that matrix fetches align with hardware parallelism (8-way for TopK operations).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:172-201]()

---

## Special Handling: 6-bit Quantization and Batching

When using 6-bit quantization, multiple requests are batched together as a single fused matrix operation.

### 6-bit Batching Logic

```mermaid
graph TB
    REQ["Request with<br/>quant_key_bit=6"]
    
    CHECK{"batch_part_id<br/>% 2 == 1?"}
    
    PART0["Part 0:<br/>last=false<br/>topk_latency calculated"]
    PART1["Part 1:<br/>last=true<br/>topk_latency=0"]
    
    INCREMENT["batch_part_id++"]
    RESET["batch_part_id=0"]
    
    REQ --> CHECK
    CHECK -->|No| PART0
    CHECK -->|Yes| PART1
    PART0 --> INCREMENT
    PART1 --> RESET
```

For 6-bit requests:
- `fused_mat = 2` indicates two matrices are fused
- First request in pair has `last = false`
- Second request in pair has `last = true` and `topk_latency = 0`
- Only the first request's TopK latency is used

For non-6-bit requests:
- `fused_mat = 1` (single matrix)
- `last = true` always
- `batch_part_id` resets to 0

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:194-202]()

---

## Workload Generation Strategies

### Strategy 1: Software-Driven Workload

Generate workloads from actual LLM inference runs using the SpAtten-LLM software layer:

1. Run SpAtten Llama inference with profiling enabled
2. Collect per-layer attention statistics (sequence lengths, pruning decisions, quantization choices)
3. Export statistics to CSV format with required columns
4. Use exported CSV as hardware simulation workload

This approach ensures workloads reflect real-world LLM behavior.

### Strategy 2: Synthetic Workload

Create synthetic workloads for stress testing or specific scenario evaluation:

```python
import csv

# Example: Generate workload with varying sequence lengths
workload = []
for iteration in range(100):
    seq_len = 512 + iteration * 8  # Growing sequence
    prune_ratio = 0.3  # Keep 30% of tokens
    
    workload.append({
        'iteration_id': iteration,
        'quant_key_bit': 8,
        'quant_value_bit': 8,
        'sentence_length_L': seq_len,
        'key_fetch_num': int(seq_len * prune_ratio),
        'value_fetch_num': int(seq_len * prune_ratio),
        'if_requant': 'True'
    })

# Write to CSV
with open('synthetic_workload.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=workload[0].keys())
    writer.writeheader()
    writer.writerows(workload)
```

### Strategy 3: Parametric Sweep

Create workloads that sweep over parameter ranges for design space exploration:

| Parameter | Range | Purpose |
|-----------|-------|---------|
| `sentence_length_L` | 128, 256, 512, 1024, 2048 | Test scaling behavior |
| `key_fetch_num / sentence_length_L` | 0.1, 0.3, 0.5, 0.7, 1.0 | Test pruning ratios |
| `quant_key_bit` | 8, 10, 12, -1 | Test quantization modes |
| `if_requant` | True, False | Test progressive quantization |

---

## Custom Workload Creation

### Step-by-Step Guide

**Step 1: Define CSV Structure**

Create a CSV file with the required column headers:

```csv
iteration_id,quant_key_bit,quant_value_bit,sentence_length_L,key_fetch_num,value_fetch_num,if_requant
```

**Step 2: Populate Request Rows**

Add rows with desired parameters. Example for testing progressive quantization:

```csv
iteration_id,quant_key_bit,quant_value_bit,sentence_length_L,key_fetch_num,value_fetch_num,if_requant
0,8,8,512,256,256,False
1,-1,8,512,256,256,True
2,10,8,512,256,256,True
```

**Step 3: Validate Constraints**

Ensure the following constraints are met:
- `0 < key_fetch_num <= sentence_length_L`
- `0 < val_fetch_num <= sentence_length_L`
- `quant_*_bit` is one of: 6, 8, 10, 12, 32, or -1
- All required columns are present

**Step 4: Run Simulation**

Pass the CSV file as the first argument to the simulation:

```bash
python run_spatten_hardware.py custom_workload.csv \
    --num-buffer-lines 1024 \
    --topk-parallelism 8 \
    --num-multipliers 64
```

### Example: Testing No-Pruning Baseline

To create a workload that tests full attention without pruning:

```csv
iteration_id,quant_key_bit,quant_value_bit,sentence_length_L,key_fetch_num,value_fetch_num,if_requant
0,8,8,512,512,512,False
1,8,8,1024,1024,1024,False
2,8,8,2048,2048,2048,False
```

Alternatively, modify `FORCE_NO_PRUNING = true` in [TestSpAtten.scala:58]() to override any pruning values in the CSV.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:34-100]()

---

## Workload Filtering and Selection

### Iteration Selection

The simulation supports filtering requests by iteration ID:

```bash
# Run only requests from iteration 5
java -Dspatten.selectIteration=5 -jar simulation.jar workload.csv ...
```

This filters the CSV to include only rows where `iteration_id == 5`. The filtering logic is at [TestSpAtten.scala:49-56]().

### Request Limiting

Limit the total number of requests processed:

```bash
# Process only first 100 requests
java -Dspatten.requestLimit=100 -jar simulation.jar workload.csv ...
```

This slices the request array to the first N elements after filtering. The limiting logic is at [TestSpAtten.scala:44-47, 100]().

### Combined Filtering

Both options can be used together for fine-grained control:

```bash
# Process 50 requests from iteration 3
java -Dspatten.selectIteration=3 -Dspatten.requestLimit=50 ...
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-56, 100]()

---

## Address Space Layout

The simulation assigns memory addresses to each request's key/value matrices and requantization data.

### Address Allocation Scheme

```mermaid
graph TB
    subgraph "DRAM Address Space"
        KEY_BASE["Key Base Region<br/>0xAB10000"]
        REQUANT_BASE["Requant Base Region<br/>0xAB20000"]
        VAL_BASE["Value Base Region<br/>0xCD10000"]
    end
    
    subgraph "Per-Request Allocation"
        KEY_REQ["Key Matrix<br/>base + 0x10000 * req_id"]
        REQUANT_REQ["Requant Data<br/>base + 0x10000 * req_id"]
        VAL_REQ["Value Matrix<br/>base + 0x10000 * req_id"]
    end
    
    KEY_BASE --> KEY_REQ
    REQUANT_BASE --> REQUANT_REQ
    VAL_BASE --> VAL_REQ
```

Each request is allocated 64KB (0x10000 bytes) for:
- **Key matrix**: Starting at `0xAB10000 + request_id * 0x10000`
- **Requantization data**: Starting at `0xAB20000 + request_id * 0x10000`
- **Value matrix**: Starting at `0xCD10000 + request_id * 0x10000`

This layout is defined at [TestSpAtten.scala:182-184]() and ensures no overlap between requests.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:182-184]()

---

## TopK Latency Estimation

The `topk_latency` metadata field provides a cycle-accurate estimate for TopK selection operations.

### Latency Model

The latency model is defined in the `TopKLatencyModel` object and calculates cycles based on:
- `key_fetch_num`: Number of key tokens to rank
- `val_fetch_num`: Number of value tokens to select (K)
- `topKParallelism`: Hardware parallelism parameter

For 6-bit fused requests, only the first part computes the TopK latency; the second part sets it to 0 (since they share the same TopK operation).

### Usage in Metadata

```scala
// Non-fused request (most cases)
metadata.topk_latency = topKLatency(req.key_fetch_num, req.val_fetch_num, topKParallelism)

// Fused 6-bit request, part 0
metadata.topk_latency = topKLatency(req.key_fetch_num, req.val_fetch_num, topKParallelism)

// Fused 6-bit request, part 1
metadata.topk_latency = 0  // Reuses part 0's TopK result
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:17, 196-200]()

---

## Summary

This page covered the complete workload generation pipeline for SpAtten hardware simulation:

1. **CSV Format**: Defined required columns and their meanings
2. **Transformation Pipeline**: Described how CSV data is normalized and converted to hardware requests
3. **Force Flags**: Explained testing scenarios with compile-time overrides
4. **Quantization Handling**: Detailed bitwidth normalization and requantization logic
5. **Metadata Population**: Mapped CSV fields to hardware request metadata
6. **6-bit Batching**: Explained special handling for fused matrix operations
7. **Generation Strategies**: Provided approaches for creating workloads (software-driven, synthetic, parametric)
8. **Custom Creation**: Step-by-step guide for creating custom workloads
9. **Filtering**: Described iteration selection and request limiting
10. **Address Layout**: Documented memory address allocation scheme

For next steps, see [Running Hardware Simulations](#5.2) to execute these workloads and [Performance Analysis](#5.4) to interpret the results.

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_spatten_hardware.py](run_spatten_hardware.py)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



## Purpose and Scope

This document explains how to interpret and analyze the performance results from SpAtten hardware simulations. It covers the output metrics generated by the simulation infrastructure, bandwidth analysis techniques, and guidelines for identifying performance bottlenecks. For information on running simulations, see [Running Hardware Simulations](#5.2). For details on the simulation infrastructure itself, see [Simulation Infrastructure](#5.1).

## Overview of Performance Metrics

The SpAtten simulation infrastructure generates multiple performance artifacts to enable comprehensive analysis of the hardware accelerator's behavior. The primary outputs include:

| Output File | Content | Purpose |
|------------|---------|---------|
| `summary.txt` | Cycle count, configuration parameters | Overall performance summary |
| `sram-stats.txt` | SRAM access statistics | Buffer utilization analysis |
| `*.fst` (optional) | Waveform traces | Detailed debugging and timing analysis |

The simulation tracks performance at multiple granularities:
- **System-level**: Total cycle count, throughput (requests/cycle)
- **Memory-level**: DRAM bandwidth utilization, access patterns
- **Component-level**: SRAM read/write bandwidth, buffer occupancy

**Sources**: [TestSpAtten.scala:217-249]()

## Performance Metrics Collection Architecture

```mermaid
graph TB
    subgraph "Simulation Execution"
        REQ["Request Stream<br/>(CSV workload)"]
        SPATTEN["SpAttenSim<br/>(Hardware DUT)"]
        RESP["Response Handler<br/>(tracks completion)"]
    end
    
    subgraph "Counter Infrastructure"
        KEYBUF_CTR["Key Buffer Counters<br/>count_read, count_write"]
        VALBUF_CTR["Value Buffer Counters<br/>count_read, count_write"]
        FIFO_CTR["FIFO Counters<br/>(stageLoadData)"]
        SIMTIME["simTime()<br/>(cycle counter)"]
    end
    
    subgraph "Output Generation"
        SUMMARY["summary.txt<br/>taskfile,cycles,buflines,topk_p"]
        SRAMSTATS["sram-stats.txt<br/>type,width,depth,bw_read,bw_write"]
        WAVEFORM["waveform.fst<br/>(optional debug)"]
    end
    
    REQ --> SPATTEN
    SPATTEN --> RESP
    
    SPATTEN --> KEYBUF_CTR
    SPATTEN --> VALBUF_CTR
    SPATTEN --> FIFO_CTR
    
    RESP --> SIMTIME
    SIMTIME --> SUMMARY
    
    KEYBUF_CTR --> SRAMSTATS
    VALBUF_CTR --> SRAMSTATS
    FIFO_CTR --> SRAMSTATS
    SIMTIME --> SRAMSTATS
    
    SPATTEN -.with_waveform.-> WAVEFORM
```

**Diagram**: Performance data flow from hardware simulation to output files. Counters are instrumented at key buffer locations to track access patterns, and simulation time provides the baseline for bandwidth calculations.

**Sources**: [TestSpAtten.scala:136-149, 208-252]()

## Summary Output Format

The `summary.txt` file provides high-level performance metrics in CSV format. Each line represents one simulation run with the following fields:

```
<taskfile>,<cycle_count>,<num_buffer_lines>,<topk_parallelism>
```

### Field Descriptions

| Field | Description | Example |
|-------|-------------|---------|
| `taskfile` | Path to the workload CSV file | `workloads/llama_layer0.csv` |
| `cycle_count` | Total simulation cycles (at 1ns period) | `45823901` |
| `num_buffer_lines` | Buffer size configuration (lines) | `2048` |
| `topk_parallelism` | TopK engine parallelism | `16` |

The cycle count is captured when all responses have been received [TestSpAtten.scala:213-219](), making it a true end-to-end latency measurement including all pipeline stages and DRAM access delays.

### Interpreting Cycle Counts

The total cycle count includes:
1. **Pipeline fill time**: Initial latency to fill the 5-stage pipeline
2. **Computation cycles**: Q*K dot products, softmax, attention*V
3. **DRAM access cycles**: Matrix fetcher stalls waiting for memory
4. **Buffer allocation cycles**: Time spent in BufferManager allocation
5. **TopK selection cycles**: Token/head pruning latency
6. **Pipeline drain time**: Final stages completing after last request

To calculate throughput:
```
Throughput (req/cycle) = num_requests / cycle_count
Throughput (req/sec) = num_requests / (cycle_count * clock_period_ns) * 1e9
```

**Sources**: [TestSpAtten.scala:217-222]()

## SRAM Statistics Format

The `sram-stats.txt` file provides detailed access statistics for all on-chip SRAM structures. Each line follows this format:

```
<type> <bank_id> <port_id> <width_bits> <capacity_bits> <num_banks> <read_bw_bps> <write_bw_bps>
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `type` | String | SRAM type: `KEYBUF`, `VALBUF`, or `RESPFIFO` |
| `bank_id` | Int | Bank identifier (always 0 in current implementation) |
| `port_id` | Int | Port identifier (always 0 in current implementation) |
| `width_bits` | Int | Data width in bits |
| `capacity_bits` | Int | Total capacity (depth × width) |
| `num_banks` | Int | Number of parallel banks (always 1) |
| `read_bw_bps` | Long | Read bandwidth in bits/second |
| `write_bw_bps` | Long | Write bandwidth in bits/second |

### Bandwidth Calculation

The bandwidth values are calculated using the formula:

```scala
bandwidth_bps = (access_count * width_bits * 1e9) / total_cycles
```

Where:
- `access_count`: Total read or write operations on the SRAM
- `width_bits`: Data width per access
- `1e9`: Conversion factor (assumes 1ns clock period)
- `total_cycles`: Total simulation cycles

This gives bandwidth in bits per second assuming a 1GHz clock (1ns period) [TestSpAtten.scala:231, 238, 245]().

**Sources**: [TestSpAtten.scala:224-249]()

## Buffer Access Pattern Analysis

### Key Buffer Statistics

The Key Buffer stores fetched key matrices during the Q*K computation phase. Multiple SRAM instances are tracked independently:

```mermaid
graph LR
    subgraph "Key Buffer SRAM Hierarchy"
        KEYBUF["buffer_key"]
        
        subgraph "data_ram_insts"
            DATARAM0["MultiBankRAM[0]"]
            DATARAM1["MultiBankRAM[1]"]
            DATARAM_N["MultiBankRAM[n]"]
        end
        
        subgraph "Each MultiBankRAM"
            RAM0["ram_insts[0]<br/>count_read, count_write"]
            RAM1["ram_insts[1]"]
            RAM_M["ram_insts[m]"]
        end
    end
    
    KEYBUF --> DATARAM0
    KEYBUF --> DATARAM1
    KEYBUF --> DATARAM_N
    
    DATARAM0 --> RAM0
    DATARAM0 --> RAM1
    DATARAM0 --> RAM_M
```

**Diagram**: Key buffer SRAM hierarchy showing nested structure of data RAM instances and individual RAM banks.

The simulation iterates through all instances to collect statistics [TestSpAtten.scala:226-232]():

```scala
dut.spatten_inst.controller_inst.buffer_key.data_ram_insts.foreach { 
  _.ram_insts.foreach { inst => 
    val cntRead  = inst.areaCounter.count_read.value.toBigInt
    val cntWrite = inst.areaCounter.count_write.value.toBigInt
    // Calculate bandwidth...
  }
}
```

### Typical Access Patterns

**Write Phase** (Matrix Fetcher → Buffer):
- Burst writes when DotProduct unit needs new key data
- Write bandwidth correlates with key matrix size and quantization bitwidth
- Higher bandwidth when processing larger `key_fetch_num` values

**Read Phase** (Buffer → DotProduct):
- Streaming reads for Q*K computation
- Read pattern depends on BMR (Broadcast-Multiply-Reduce) dataflow
- Multiple reads per key element if query vector is large

### Value Buffer Statistics

Similar to Key Buffer, but accessed during the attention*V multiplication phase. Value Buffer typically shows:
- **Lower write bandwidth** than Key Buffer (accessed only after TopK selection)
- **Read bandwidth** proportional to selected token count, not total sequence length
- **Asymmetric R/W ratio** due to pruning effects

**Sources**: [TestSpAtten.scala:226-239]()

## FIFO Statistics Analysis

### Response FIFO Counters

The MatrixFetcher component contains response FIFOs that buffer data coming from DRAM before writing to the main buffers:

```scala
dut.spatten_inst.controller_inst.mat_fetcher_inst
  .stageLoadData.subareaRespFifoCounters.foreach { area => 
    val cntRead  = area.count_read.value.toBigInt
    val cntWrite = area.count_write.value.toBigInt
  }
```

These FIFOs absorb DRAM latency variability and AXI burst characteristics. High utilization indicates:
- **Write-heavy**: DRAM responses arriving faster than buffer can consume
- **Read-heavy**: Buffer consumption faster than DRAM can supply (starvation)

### Identifying Bottlenecks from FIFO Stats

| Observation | Interpretation | Action |
|-------------|----------------|--------|
| Write BW >> Read BW | FIFO filling up, potential overflow risk | Increase downstream processing speed |
| Read BW >> Write BW | FIFO underutilized, DRAM-bound | Increase DRAM bandwidth or reduce latency |
| Both high | Good balance, FIFO serving its purpose | No action needed |
| Both low | Workload may not stress this path | Check if component is actually used |

**Sources**: [TestSpAtten.scala:240-246]()

## Bandwidth Downsample Analysis

The simulation supports a `bandwidth_downsample` parameter to model reduced DRAM bandwidth [run_spatten_hardware.py:56](), [TestSpAtten.scala:38, 108]().

### Configuration Impact

```mermaid
graph TB
    subgraph "Normal Bandwidth (downsample=1)"
        REQ1["Request Rate"]
        PROC1["Processing Rate<br/>(compute-bound)"]
        DRAM1["DRAM Bandwidth<br/>(full)"]
        RESULT1["Balanced Performance"]
    end
    
    subgraph "Reduced Bandwidth (downsample=8)"
        REQ2["Request Rate<br/>(same)"]
        PROC2["Processing Rate<br/>(compute-bound)"]
        DRAM2["DRAM Bandwidth<br/>(1/8 original)"]
        RESULT2["Memory-Bound<br/>(cycles increase)"]
    end
    
    REQ1 --> PROC1
    PROC1 --> DRAM1
    DRAM1 --> RESULT1
    
    REQ2 --> PROC2
    PROC2 --> DRAM2
    DRAM2 --> RESULT2
```

**Diagram**: Impact of bandwidth downsampling on system performance. Higher downsample ratios shift the bottleneck from compute to memory.

The downsample ratio is applied in the configuration:

```scala
val config = SpAttenConfigScaledownDRAMOnly(
  SpAttenConfig(...),
  ratio = bandwidthDownsample
)
```

This scales down DRAM bandwidth while keeping compute throughput constant, allowing analysis of memory-bound vs. compute-bound scenarios.

### Bandwidth Sensitivity Analysis

To perform bandwidth sensitivity analysis:

1. Run the same workload with different `bandwidth_downsample` values (e.g., 1, 2, 4, 8)
2. Plot cycle count vs. downsample ratio
3. Identify the transition point from compute-bound to memory-bound

**Linear scaling**: Cycle count proportional to downsample → memory-bound workload  
**Sublinear scaling**: Cycle count increases slowly → compute-bound workload  
**No scaling**: Cycle count constant → buffer hiding all memory latency

**Sources**: [run_spatten_hardware.py:56](), [TestSpAtten.scala:38, 102-109]()

## Request-Level Performance Tracking

The simulation tracks individual request completion with timestamps:

```scala
fork {
  var cntPop = 0
  while (cntPop < reqs.size) {
    dut.clockDomain.waitSampling()
    if (dut.io.resp.valid.toBoolean) {
      println(s"${simTime()}: Got response ${dut.io.resp.metadata.universal_id.toBigInt} (${cntPop})")
      cntPop += 1
    }
  }
}
```

Each response includes `universal_id` [TestSpAtten.scala:185]() to correlate output with input requests.

### Console Output Format

```
<cycle_time>: Got response <universal_id> (<sequence_number>) of <total_requests> reqs
```

Example:
```
45000000: Got response 0 (0) of 100 reqs
45120000: Got response 1 (1) of 100 reqs
45823901: Got response 99 (99) of 100 reqs
```

This enables:
- **Per-request latency analysis**: Time between request issue and response
- **Out-of-order tracking**: Detecting if responses arrive in different order
- **Throughput analysis**: Time delta between consecutive responses

**Sources**: [TestSpAtten.scala:208-216]()

## Configuration Parameter Impact

### Buffer Size Impact

The `num_bufline` parameter directly affects:

| Metric | Impact of Increasing Buffer Size |
|--------|----------------------------------|
| SRAM capacity | Linear increase (more on-chip storage) |
| Buffer miss rate | Decreases (more data can be cached) |
| Total cycles | May decrease (fewer DRAM fetches) |
| Power | Increases (larger SRAM arrays) |

Trade-off: Larger buffers improve performance but increase area and power.

### TopK Parallelism Impact

The `topk_parallelism` parameter affects the TopK selection engine:

| Parallelism | Selection Latency | Hardware Cost |
|------------|------------------|---------------|
| 1 | O(N) serial comparisons | Minimal |
| 16 | ~O(N/16) with parallel partitioning | 16x comparators |
| 32 | ~O(N/32) with parallel partitioning | 32x comparators |

The `topk_latency` field in metadata stores the expected latency [TestSpAtten.scala:196, 200]() based on the token count and parallelism.

### Multiplier Count Impact

The `num_multipliers` parameter configures the BMR (Broadcast-Multiply-Reduce) units:

- **DotProduct Unit**: Uses multipliers for Q*K computation
- **MultiplyValue Unit**: Uses multipliers for attention*V computation
- **Throughput**: Higher multiplier count → higher compute throughput
- **Resource**: Each multiplier costs DSP blocks or area

**Sources**: [TestSpAtten.scala:35-42, 102-109](), [run_spatten_hardware.py:53-56]()

## Waveform Analysis

When enabled via `--with_waveform` flag [run_spatten_hardware.py:58](), the simulation generates FST waveform files for detailed signal-level debugging.

### Enabling Waveform Generation

```bash
python run_spatten_hardware.py workload.csv --with_waveform
```

This sets the `spatten.withWaveform` system property [run_spatten_hardware.py:16]() which configures SpinalSim:

```scala
val simCompiled = (if (withWaveform) SimConfig.withFstWave else SimConfig)
```

### Waveform Use Cases

1. **Pipeline stall analysis**: Identify which stage is blocking progress
2. **Handshake debugging**: Verify Stream valid/ready protocol compliance
3. **Buffer allocation debugging**: Track BufferManager state transitions
4. **DRAM transaction tracing**: Observe AXI4 read requests and responses
5. **TopK algorithm verification**: Inspect QuickSelect partitioning behavior

**Warning**: Waveform generation significantly increases simulation time and disk usage. Only enable for debugging specific issues, not for performance benchmarking.

**Sources**: [run_spatten_hardware.py:15-16, 58](), [TestSpAtten.scala:116-122]()

## Performance Optimization Guidelines

### Compute-Bound Workloads

**Symptoms**:
- Cycle count insensitive to `bandwidth_downsample`
- High SRAM read/write bandwidth on Key/Value buffers
- Low RESPFIFO utilization

**Optimizations**:
- Increase `num_multipliers` to boost compute throughput
- Increase `topk_parallelism` to reduce selection overhead
- Consider pipelining or parallel BMR instances

### Memory-Bound Workloads

**Symptoms**:
- Cycle count scales linearly with `bandwidth_downsample`
- High RESPFIFO write bandwidth, lower read bandwidth
- Low compute unit utilization (inferred from low SRAM access rates)

**Optimizations**:
- Increase DRAM bandwidth (reduce `bandwidth_downsample`)
- Increase buffer size (`num_bufline`) to improve hit rate
- Optimize workload for better temporal locality
- Enable progressive quantization to reduce data transfer

### Buffer Thrashing

**Symptoms**:
- High SRAM write bandwidth but low effective reuse
- Frequent buffer allocation/deallocation (requires waveform analysis)
- Cycle count increases with sequence length

**Optimizations**:
- Increase `num_bufline` to reduce evictions
- Adjust pruning strategy to reduce working set size
- Consider workload batching to improve spatial locality

**Sources**: [TestSpAtten.scala:102-109](), [run_spatten_hardware.py:53-56]()

## Iteration Selection for Focused Analysis

The simulation supports analyzing specific iterations from multi-iteration workloads using the `--select_iteration` flag [run_spatten_hardware.py:57]():

```bash
python run_spatten_hardware.py workload.csv --select_iteration 5
```

This filters the CSV workload to only simulate requests matching `iteration_id == 5` [TestSpAtten.scala:49-56]().

### Use Cases

1. **Progressive debugging**: Focus on specific problematic iteration
2. **Steady-state analysis**: Skip warmup iterations, analyze later ones
3. **Comparative analysis**: Run multiple simulations for different iterations
4. **Waveform debugging**: Reduce trace size by selecting single iteration

**Sources**: [run_spatten_hardware.py:57](), [TestSpAtten.scala:49-56]()

## Example Performance Analysis Workflow

```mermaid
graph TB
    START["Start: Run baseline simulation"]
    SUMMARY["Collect summary.txt<br/>(cycle count)"]
    SRAM["Collect sram-stats.txt<br/>(bandwidth stats)"]
    
    DECISION{"Identify<br/>bottleneck"}
    
    COMPUTE["Compute-bound"]
    MEMORY["Memory-bound"]
    BUFFER["Buffer-bound"]
    
    OPT_COMPUTE["Increase multipliers<br/>or TopK parallelism"]
    OPT_MEMORY["Increase DRAM BW<br/>or buffer size"]
    OPT_BUFFER["Increase num_bufline"]
    
    VERIFY["Re-run simulation<br/>with new config"]
    END["Document results"]
    
    START --> SUMMARY
    START --> SRAM
    
    SUMMARY --> DECISION
    SRAM --> DECISION
    
    DECISION --> COMPUTE
    DECISION --> MEMORY
    DECISION --> BUFFER
    
    COMPUTE --> OPT_COMPUTE
    MEMORY --> OPT_MEMORY
    BUFFER --> OPT_BUFFER
    
    OPT_COMPUTE --> VERIFY
    OPT_MEMORY --> VERIFY
    OPT_BUFFER --> VERIFY
    
    VERIFY --> END
```

**Diagram**: Recommended workflow for performance analysis and optimization. The cycle involves measurement, bottleneck identification, configuration adjustment, and verification.

**Sources**: [TestSpAtten.scala:217-249](), [run_spatten_hardware.py:13-21, 53-56]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [spatten_hardware/hardware/build.sbt](spatten_hardware/hardware/build.sbt)

</details>



## Purpose and Scope

This guide provides resources for developers extending or modifying the SpAtten codebase. It covers the multi-language build system (Python, Scala, C++), the configuration management approach, and best practices for adding new hardware components. For information about running existing simulations, see [Simulation and Testing](#5). For details on existing hardware components, see [Hardware Architecture](#4).

---

## Build System Overview

SpAtten uses a multi-layer build system reflecting its software-hardware co-design architecture. The system coordinates three independent build processes: Python packaging for the LLM software, Scala/SBT compilation for hardware description, and C++ compilation for the DPI bridge.

### Build System Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        SETUPPY["setup.py"]
        FINDPKG["find_packages()"]
        PIPDIST["pip install -e ."]
        SPATTENPKG["spatten_llm package"]
    end
    
    subgraph "Scala/SpinalHDL Layer"
        BUILDSBT["build.sbt"]
        SBTPROPS["project/build.properties"]
        SBTCOMPILE["sbt compile"]
        SBTASSEMBLY["sbt assembly"]
        JARFILE["spatten.jar"]
        VERILOG["Generated Verilog"]
    end
    
    subgraph "C++ DPI Layer"
        MAKEFILE["dpi/Makefile"]
        DPISRC["DRAMSimDPIDriver.cpp"]
        RAMULATOR["Ramulator2 library"]
        DPISO["libDRAMSimDPIDriver.so"]
    end
    
    SETUPPY --> FINDPKG
    FINDPKG --> PIPDIST
    PIPDIST --> SPATTENPKG
    
    BUILDSBT --> SBTCOMPILE
    BUILDSBT --> SBTASSEMBLY
    SBTPROPS --> BUILDSBT
    SBTCOMPILE --> VERILOG
    SBTASSEMBLY --> JARFILE
    
    MAKEFILE --> DPISRC
    MAKEFILE --> RAMULATOR
    DPISRC --> DPISO
    RAMULATOR --> DPISO
```

**Sources**: [setup.py:1-6](), [spatten_hardware/hardware/build.sbt:1-21](), README.md build instructions

### Python Package Build

The Python software layer is packaged using standard setuptools. The package definition is minimal, relying on automatic package discovery.

**Package Structure**:
| Component | Purpose |
|-----------|---------|
| `setup.py` | Package metadata and dependencies |
| `find_packages()` | Auto-discovers `spatten_llm/` directory |
| `spatten_llm/` | Main package containing KV cache optimization code |

**Build Commands**:
```bash
# Development installation (editable mode)
pip install -e .

# This allows modification of spatten_llm code without reinstallation
```

The package name is `spatten_llm` with version `0.0.1` [setup.py:3-4](). The editable installation mode (`-e`) is recommended for development as it creates a symbolic link rather than copying files, allowing real-time code changes without reinstallation.

**Sources**: [setup.py:1-6]()

### Scala/SBT Build System

The hardware description layer uses SBT (Scala Build Tool) with SpinalHDL for HDL generation. The build configuration specifies dependencies and compilation settings.

**Build Configuration**:

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"spatten"` | Project identifier |
| `scalaVersion` | `"2.13.12"` | Scala language version |
| `spinalVersion` | `"1.9.3"` | SpinalHDL framework version |
| `fork` | `true` | Run in separate JVM for memory isolation |

**Key Dependencies** [spatten_hardware/hardware/build.sbt:8-14]():

```mermaid
graph LR
    SPATTEN["SpAtten Project"]
    SPINALCORE["spinalhdl-core_2.13"]
    SPINALLIB["spinalhdl-lib_2.13"]
    SPINALPLUGIN["spinalhdl-idsl-plugin_2.13"]
    SCALACSV["scala-csv_2.13"]
    SCALATEST["scalatest_2.13"]
    
    SPATTEN --> SPINALCORE
    SPATTEN --> SPINALLIB
    SPATTEN --> SPINALPLUGIN
    SPATTEN --> SCALACSV
    SPATTEN --> SCALATEST
```

- **spinalhdl-core**: Core HDL generation framework
- **spinalhdl-lib**: Standard library components (Stream, Flow, AXI4)
- **spinalhdl-idsl-plugin**: Compiler plugin enabling SpinalHDL syntax
- **scala-csv**: CSV parsing for workload files
- **scalatest**: Unit testing framework

**Build Commands**:
```bash
cd spatten_hardware/hardware

# Compile Scala code
sbt compile

# Generate JAR with dependencies (for simulation)
sbt assembly

# Run tests
sbt test

# Clean build artifacts
sbt clean
```

**Assembly Strategy**: The build uses a custom merge strategy [spatten_hardware/hardware/build.sbt:16-19]() to handle duplicate META-INF files from dependencies. Files in META-INF are discarded, while other conflicts use the first occurrence.

**Sources**: [spatten_hardware/hardware/build.sbt:1-21](), project/build.properties

### DPI Library Build

The DPI (Direct Programming Interface) layer bridges Verilator simulations to Ramulator2 memory simulator. This C++ library must be compiled separately.

**Build Process**:
```bash
cd spatten_hardware/hardware/dpi

# Build DPI shared library
make

# Output: libDRAMSimDPIDriver.so
```

**Key Components**:
| File | Purpose |
|------|---------|
| `Makefile` | Build instructions for DPI library |
| `DRAMSimDPIDriver.cpp` | C++ implementation of DPI callbacks |
| `DRAMSimDPIDriver.sv` | SystemVerilog DPI imports |
| Ramulator2 headers | Memory simulator interface |

The DPI library provides functions callable from Verilog simulation that interact with Ramulator2's memory timing model. It is loaded dynamically by Verilator during simulation.

**Sources**: dpi/Makefile, dpi/DRAMSimDPIDriver.cpp, dpi/DRAMSimDPIDriver.sv

---

## Configuration System

SpAtten uses a hierarchical configuration system where a master `SpAttenConfig` object is passed implicitly throughout the Scala hardware design. This ensures consistent parameterization across all components.

### Configuration Hierarchy

```mermaid
graph TD
    MASTER["SpAttenConfig"]
    AXI4["axi4Config<br/>Axi4Config"]
    BUFFER["bufferConfig<br/>Buffer.Config"]
    BMR["bmrConfig<br/>BMR.Config"]
    TOPK["topKConfig<br/>TopK.Config"]
    
    MATFETCH["MatrixFetcher"]
    DOTPROD["DotProduct"]
    MULTVAL["MultiplyValue"]
    TOPKENGINE["TopK Engine"]
    KEYBUF["Key Buffer"]
    VALBUF["Value Buffer"]
    CONTROLLER["SpAttenController"]
    
    MASTER --> AXI4
    MASTER --> BUFFER
    MASTER --> BMR
    MASTER --> TOPK
    
    AXI4 --> MATFETCH
    BUFFER --> KEYBUF
    BUFFER --> VALBUF
    BMR --> DOTPROD
    BMR --> MULTVAL
    TOPK --> TOPKENGINE
    
    MASTER -.implicit.-> CONTROLLER
    CONTROLLER --> MATFETCH
    CONTROLLER --> DOTPROD
    CONTROLLER --> MULTVAL
    CONTROLLER --> TOPKENGINE
    CONTROLLER --> KEYBUF
    CONTROLLER --> VALBUF
```

**Sources**: SpAttenController.scala, SpAttenConfig.scala, Diagram 6 from overview

### SpAttenConfig Structure

The master configuration object contains sub-configurations and global parameters. It is typically passed as an implicit parameter in SpinalHDL component constructors.

**Typical Configuration Parameters**:

| Category | Parameter | Type | Purpose |
|----------|-----------|------|---------|
| **Dimensions** | `d_model` | Int | Model dimension (e.g., 4096) |
| | `d_k` | Int | Key/query dimension per head |
| | `d_v` | Int | Value dimension per head |
| | `n_heads` | Int | Number of attention heads |
| **Quantization** | `kv_bitwidth` | Int | Bits for K/V storage (e.g., 8) |
| | `score_bitwidth` | Int | Bits for attention scores |
| **Pruning** | `max_k_tokens` | Int | Maximum tokens to select |
| | `max_k_heads` | Int | Maximum heads to compute |
| **Memory** | `key_buffer_size` | Int | Key buffer capacity (bytes) |
| | `value_buffer_size` | Int | Value buffer capacity (bytes) |
| **AXI4** | `data_width` | Int | AXI4 bus width (bits) |
| | `address_width` | Int | AXI4 address width |

### Component-Specific Configurations

Each major component has its own configuration case class:

**Buffer.Config**:
- Buffer size parameters
- Number of banks for parallel access
- Read/write port configuration

**BMR.Config**:
- Number of ALU array elements
- Reduction tree depth
- Arithmetic precision settings

**TopK.Config**:
- QuickSelect partition size
- PrefixSum parameters
- Comparison bitwidth

**Usage Pattern**:
```scala
// Configuration is typically passed implicitly
class MyComponent(implicit config: SpAttenConfig) extends Component {
  // Access sub-configurations
  val axi4Config = config.axi4Config
  val bufferConfig = config.bufferConfig
  
  // Instantiate sub-components with implicit config
  val matrixFetcher = new MatrixFetcher()  // Receives config implicitly
}
```

This pattern ensures that all components receive consistent configuration without explicit parameter passing at each level of the hierarchy.

**Sources**: SpAttenConfig.scala, component definition files

### Simulation Configuration

Simulation parameters are configured separately from hardware parameters:

**Ramulator2 Configuration** (`ramulator_config.yaml`):
- Memory type (HBM2, DDR4, etc.)
- Channel/rank/bank organization
- Timing parameters (tCL, tRCD, tRP, etc.)
- Bandwidth specifications

**SimConfig** (Scala, in test harness):
- Waveform generation (enable/disable FST output)
- Optimization flags (compilation speed vs. runtime speed)
- Clock frequency for simulation

These configurations are loaded at simulation time and do not affect the hardware generation itself.

**Sources**: ramulator_config.yaml, TestSpAtten.scala SimConfig usage

---

## Adding New Components

This section provides a tutorial for implementing new hardware components using SpinalHDL, following established patterns in the SpAtten codebase.

### Component Structure Template

SpinalHDL components follow a consistent structure. Here's the typical organization:

```mermaid
graph TB
    subgraph "Component Definition Pattern"
        COMPANION["Companion Object<br/>IO bundles and Config"]
        CONFIGCASE["case class Config<br/>Component parameters"]
        IOBUNDLE["case class IO extends Bundle<br/>Input/output ports"]
        COMPONENT["class MyComponent extends Component<br/>Implementation"]
        LOGIC["Hardware Logic<br/>Combinational/Sequential"]
    end
    
    COMPANION --> CONFIGCASE
    COMPANION --> IOBUNDLE
    COMPONENT --> CONFIGCASE
    COMPONENT --> IOBUNDLE
    COMPONENT --> LOGIC
```

**Example Component Structure**:

```scala
// File: MyComponent.scala

import spinal.core._
import spinal.lib._
import spinal.lib.bus.amba4.axi._

// Companion object with nested definitions
object MyComponent {
  // Configuration case class
  case class Config(
    dataWidth: Int,
    bufferDepth: Int
  )
  
  // IO bundle definition
  case class IO(config: Config) extends Bundle with IMasterSlave {
    val input = Stream(Bits(config.dataWidth bits))
    val output = Stream(Bits(config.dataWidth bits))
    
    override def asMaster(): Unit = {
      master(output)
      slave(input)
    }
  }
}

// Component implementation
class MyComponent(config: MyComponent.Config)(implicit spAttenConfig: SpAttenConfig) 
  extends Component {
  
  val io = MyComponent.IO(config)
  
  // Hardware implementation
  // ...
}
```

**Sources**: Example derived from DotProduct.scala, MultiplyValue.scala, TopK.scala patterns

### Stream Interface Conventions

SpAtten components communicate using SpinalHDL's `Stream` interface for handshaking. Understanding Stream semantics is crucial for adding components.

**Stream Protocol**:

| Signal | Direction | Purpose |
|--------|-----------|---------|
| `valid` | Source → Sink | Data is available |
| `ready` | Sink → Source | Sink can accept data |
| `payload` | Source → Sink | Data to transfer |

**Transfer occurs when**: `valid && ready` in the same cycle.

```mermaid
sequenceDiagram
    participant Source
    participant Stream
    participant Sink
    
    Source->>Stream: Set valid=1, payload=data
    Note over Stream: Wait for ready
    Sink->>Stream: Set ready=1
    Note over Stream: Transfer occurs<br/>(valid && ready)
    Source->>Stream: May set valid=0 or new data
```

**Common Stream Operations**:

```scala
// Queue/buffer a stream (adds FIFO)
val buffered = input.queue(depth = 8)

// Conditional routing
val (streamA, streamB) = input.fork2()
when(condition) {
  streamA.ready := True
  streamB.ready := False
}

// Stream transformation
val transformed = input.map(x => x + 1)

// Stream combiner
val combined = StreamArbiter(Seq(streamA, streamB))
```

**Best Practices**:
- Never assign to both `valid` and `ready` of the same stream in one component
- Use `.valid` and `.ready` instead of `.fire` for clock-enable logic
- Pipeline long combinational paths with `.stage()` or `.s2mPipe()`

**Sources**: SpinalHDL documentation, Stream usage in MatrixFetcher.scala, TopK.scala

### Register-Transfer Level (RTL) Patterns

SpAtten components use common RTL patterns that should be followed for consistency:

**Pattern 1: Pipelined Computation**

Many components use area declarations for sub-stages:

```scala
val stage1 = new Area {
  val input = inputStream
  val result = /* computation */
  val output = Stream(ResultType)
  output.payload := result
  output.valid := input.valid
  input.ready := output.ready
}

val stage2 = new Area {
  val input = stage1.output.stage()  // Pipeline register
  // Next stage computation
}
```

**Pattern 2: State Machine with Stream Control**

Components with complex control flow use `StateMachine`:

```scala
val fsm = new StateMachine {
  val IDLE: State = new State with EntryPoint
  val PROCESS: State = new State
  val DONE: State = new State
  
  IDLE.whenIsActive {
    when(inputStream.valid) {
      goto(PROCESS)
    }
  }
  
  PROCESS.whenIsActive {
    // Processing logic
    when(finished) {
      goto(DONE)
    }
  }
  
  DONE.whenIsActive {
    outputStream.valid := True
    when(outputStream.ready) {
      goto(IDLE)
    }
  }
}
```

**Pattern 3: Resource Allocation/Deallocation**

Buffer management uses explicit allocation tracking:

```scala
val allocator = new Area {
  val freeList = Vec(Reg(Bool()) init True, numBuffers)
  val allocRequest = Stream(UInt(log2Up(numBuffers) bits))
  
  allocRequest.valid := freeList.orR  // Any free buffer
  allocRequest.payload := OHToUInt(freeList)
  
  when(allocRequest.fire) {
    freeList(allocRequest.payload) := False
  }
  
  when(deallocRequest.fire) {
    freeList(deallocRequest.payload) := True
  }
}
```

**Sources**: BufferManager.scala patterns, TopK.scala state machines, SpAttenController.scala pipeline structure

### Testing New Components

Each component should have a corresponding test in the test suite:

**Test Structure**:

```scala
// File: src/test/scala/spatten/MyComponentTest.scala

import org.scalatest.funsuite.AnyFunSuite
import spinal.core._
import spinal.core.sim._

class MyComponentTest extends AnyFunSuite {
  test("MyComponent basic functionality") {
    SimConfig
      .withWave  // Generate waveform for debugging
      .compile(new MyComponent(MyComponent.Config(dataWidth = 32)))
      .doSim { dut =>
        // Initialize
        dut.clockDomain.forkStimulus(period = 10)
        dut.io.input.valid #= false
        dut.io.output.ready #= true
        dut.clockDomain.waitSampling()
        
        // Test case 1: Send data
        dut.io.input.valid #= true
        dut.io.input.payload #= 0x12345678
        dut.clockDomain.waitSampling()
        
        // Verify output
        assert(dut.io.output.valid.toBoolean)
        val result = dut.io.output.payload.toLong
        assert(result == expectedValue)
      }
  }
}
```

**Running Tests**:
```bash
sbt test                    # Run all tests
sbt "testOnly *MyComponentTest"  # Run specific test
```

**Sources**: src/test/scala/spatten/ test files, TestSpAtten.scala integration test patterns

### Integration into SpAttenController

After creating a component, integrate it into the pipeline:

**Integration Steps**:

1. **Add to SpAttenConfig**: Include component-specific configuration

2. **Instantiate in SpAttenController**:
```scala
val myComponent = new MyComponent(MyComponent.Config(...))
```

3. **Connect to pipeline**: Link input/output streams to adjacent stages

4. **Update control logic**: Modify FSM to incorporate new component in request processing

5. **Buffer allocation**: If component needs memory, integrate with BufferManager

6. **Test integration**: Run full-system simulation with component enabled

**Example Connection Pattern**:
```scala
// In SpAttenController
val stage_N = new Area {
  val input = previousStage.output
  val component = new MyComponent(config)
  component.io.input << input
  val output = component.io.output
}

val stage_N_plus_1 = new Area {
  val input = stage_N.output.stage()  // Pipeline register
  // Next stage
}
```

**Sources**: [SpAttenController.scala:75-538]() pipeline organization

---

## Code Organization

Understanding the codebase structure is essential for navigation and contribution.

### Directory Structure

```mermaid
graph TB
    ROOT["spatten/"]
    
    HWROOT["spatten_hardware/hardware/"]
    SRC["src/main/scala/spatten/"]
    TEST["src/test/scala/spatten/"]
    DPI["dpi/"]
    
    SWROOT["spatten_llm/"]
    
    DATA["data/"]
    SCRIPTS["scripts/"]
    
    ROOT --> HWROOT
    ROOT --> SWROOT
    ROOT --> DATA
    ROOT --> SCRIPTS
    
    HWROOT --> SRC
    HWROOT --> TEST
    HWROOT --> DPI
    
    SRC --> CONTROLLER["SpAttenController.scala<br/>Pipeline orchestration"]
    SRC --> TOPK["TopK.scala<br/>Selection engine"]
    SRC --> MATFETCH["MatrixFetcher.scala<br/>DRAM interface"]
    SRC --> COMPUTE["DotProduct.scala<br/>MultiplyValue.scala<br/>BMR.scala"]
    SRC --> BUFFER["Buffer.scala<br/>BufferManager.scala"]
    SRC --> UTILS["Util components"]
    
    SWROOT --> KVCACHE["KV cache optimization"]
    SWROOT --> HOOKS["Model modification hooks"]
    
    DATA --> MTBENCH["mt_bench.jsonl"]
    DATA --> WORKLOADS["Workload CSVs"]
```

**Key Directories**:

| Path | Contents |
|------|----------|
| `spatten_hardware/hardware/` | All hardware-related code |
| `spatten_hardware/hardware/src/main/scala/spatten/` | Hardware component implementations |
| `spatten_hardware/hardware/src/test/scala/spatten/` | Unit and integration tests |
| `spatten_hardware/hardware/dpi/` | DPI bridge C++ code |
| `spatten_llm/` | Python software for LLM optimization |
| `data/` | Datasets and workload definitions |
| `scripts/` | Helper scripts for building and running |

**Sources**: Repository root directory structure

### File Naming Conventions

SpAtten follows consistent naming patterns:

**Hardware Files (Scala)**:
- Component definitions: `ComponentName.scala` (PascalCase)
- Test files: `ComponentNameTest.scala`
- Utility collections: `Utils.scala`, `Helpers.scala`

**Software Files (Python)**:
- Modules: `module_name.py` (snake_case)
- Scripts: `run_*.py` or `generate_*.py`

**Configuration Files**:
- Build: `build.sbt`, `setup.py`, `Makefile`
- Simulation: `ramulator_config.yaml`
- Data: `workload_*.csv`, `*.jsonl`

### Component Dependency Graph

Understanding component dependencies helps identify which files need modification when changing interfaces:

```mermaid
graph LR
    CONFIG["SpAttenConfig"]
    CONTROLLER["SpAttenController"]
    
    TOPK["TopK"]
    QUICKSELECT["QuickSelect"]
    PREFIXSUM["PrefixSum"]
    ZEROELIM["ZeroEliminator"]
    
    MATFETCH["MatrixFetcher"]
    AXILOADER["AXIDataLoader"]
    
    DOTPROD["DotProduct"]
    MULTVAL["MultiplyValue"]
    BMR["BMR"]
    BROADCAST["Broadcast"]
    ALUARRAY["ALUArray"]
    REDTREE["ReductionTree"]
    
    BUFMGR["BufferManager"]
    BUFFER["Buffer"]
    MULTIBANKRAM["MultiBankRAM"]
    
    CONFIG --> CONTROLLER
    
    CONTROLLER --> TOPK
    CONTROLLER --> MATFETCH
    CONTROLLER --> DOTPROD
    CONTROLLER --> MULTVAL
    CONTROLLER --> BUFMGR
    CONTROLLER --> BUFFER
    
    TOPK --> QUICKSELECT
    TOPK --> PREFIXSUM
    TOPK --> ZEROELIM
    
    MATFETCH --> AXILOADER
    
    DOTPROD --> BMR
    MULTVAL --> BMR
    BMR --> BROADCAST
    BMR --> ALUARRAY
    BMR --> REDTREE
    
    BUFMGR --> BUFFER
    BUFFER --> MULTIBANKRAM
```

**Dependency Rules**:
- Low-level utilities (BMR, MultiBankRAM) have no dependencies on other SpAtten components
- Mid-level components (TopK, MatrixFetcher) depend only on utilities
- SpAttenController depends on all components but no component depends on it
- Configuration flows top-down via implicit parameters

**Sources**: Inferred from import statements across component files

---

## Development Workflow

### Typical Development Cycle

```mermaid
graph LR
    MODIFY["Modify Component<br/>in Scala"]
    UNITTEST["Run Unit Tests<br/>sbt test"]
    COMPILE["Compile to Verilog<br/>sbt compile"]
    INTSIM["Run Integration Sim<br/>run_spatten_hardware.py"]
    DEBUG["Debug with Waveforms<br/>.fst viewer"]
    COMMIT["Commit Changes"]
    
    MODIFY --> UNITTEST
    UNITTEST -->|Tests Pass| COMPILE
    UNITTEST -->|Tests Fail| MODIFY
    COMPILE --> INTSIM
    INTSIM -->|Issues Found| DEBUG
    DEBUG --> MODIFY
    INTSIM -->|Success| COMMIT
```

**Recommended Steps**:

1. **Modify code**: Edit component in `src/main/scala/spatten/`

2. **Unit test**: Run component-specific tests with `sbt "testOnly *ComponentTest"`
   - Fast feedback loop
   - Isolates component behavior

3. **Compile check**: Run `sbt compile` to verify Scala compilation
   - Catches syntax/type errors
   - Faster than full simulation

4. **Integration test**: Run full pipeline simulation
   ```bash
   python scripts/run_spatten_hardware.py \
     --csv data/workload.csv \
     --config custom_config.yaml
   ```

5. **Debug issues**: If simulation fails or produces incorrect results:
   - Enable waveform generation in SimConfig
   - Open `.fst` file in GTKWave or similar viewer
   - Trace signal values through pipeline stages

6. **Performance validation**: Check `summary.txt` and `sram-stats.txt`
   - Verify throughput and latency metrics
   - Ensure buffer utilization is reasonable

7. **Commit**: Once tests pass and results are validated

**Sources**: Development practice inferred from test infrastructure

### Common Development Tasks

**Task: Change a configuration parameter**

1. Modify parameter in `SpAttenConfig` definition
2. Update dependent component logic if parameter affects behavior
3. Recompile: `sbt compile`
4. Run tests to verify backward compatibility

**Task: Add a new pipeline stage**

1. Create new component file (see Component Structure Template)
2. Write unit test in `src/test/scala/spatten/`
3. Add instantiation in `SpAttenController`
4. Connect input/output streams
5. Update FSM if stage introduces new states
6. Run integration simulation

**Task: Optimize an existing component**

1. Profile current performance using `sram-stats.txt` and `summary.txt`
2. Identify bottleneck (memory bandwidth, computation latency, etc.)
3. Modify component implementation
4. Run regression tests to ensure correctness
5. Compare performance metrics before/after

**Task: Debug a simulation failure**

1. Enable waveform: Set `withWave` in SimConfig
2. Run simulation to generate `.fst` file
3. Open waveform viewer
4. Search for component name to find signals
5. Trace backward from incorrect output to find error source
6. Add assertions or debug prints if needed

**Sources**: Common practices in hardware development

### Debugging Tips

**Enable Verbose Output**:
- Add `.report(SimSpinalConfig)` to SpinalHDL compilation
- Use `println()` in Scala simulation code (appears in Java console)
- Instrument components with debug signals visible in waveforms

**Common Issues**:

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| Deadlock (simulation hangs) | Stream handshaking error | Check `ready`/`valid` connections; ensure no circular dependencies |
| Incorrect output | Logic error or timing | Use waveforms to trace data through pipeline |
| Compilation error | Type mismatch or import issue | Check implicit parameter passing; verify imports |
| Simulation crash | Out-of-bounds access | Add bounds checking; verify buffer sizes |
| Low throughput | Pipeline stalls or buffer full | Check buffer sizes; verify backpressure handling |

**Waveform Analysis**:
- Focus on `valid` and `ready` signals to understand pipeline flow
- Look for `fire` signals (valid && ready) to confirm transfers
- Check FSM states to verify control flow
- Examine buffer allocation/deallocation to detect memory leaks

**Sources**: Debugging practices from simulation infrastructure

---

## Contributing Guidelines

### Code Style

**Scala Style**:
- Use 4-space indentation
- PascalCase for class names, camelCase for variables/methods
- Prefer `val` over `var` for immutability
- Use meaningful names that reflect hardware function

**Python Style**:
- Follow PEP 8 guidelines
- Use type hints for function signatures
- Document functions with docstrings

### Documentation

When adding components, include:
- Inline comments for complex logic
- Scaladoc/docstrings for public interfaces
- ASCII art diagrams for complex FSMs or dataflow
- Update relevant wiki pages

### Version Control

**Commit Message Format**:
```
[Component] Brief description

Detailed explanation of changes:
- What was changed
- Why it was changed
- Impact on other components
```

**Example**:
```
[TopK] Optimize QuickSelect partition algorithm

- Reduce comparison count by using median-of-three pivot
- Add early exit for small arrays
- Improves TopK latency by 15% on average workloads
```

**Sources**: Standard software engineering practices

---

This guide provides the foundation for extending SpAtten. For specific implementation details, refer to existing components as examples and consult the [Hardware Architecture](#4) section for component-level documentation. For questions about simulation setup, see [Simulation and Testing](#5).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [spatten_hardware/hardware/build.sbt](spatten_hardware/hardware/build.sbt)
- [spatten_hardware/hardware/dpi/Makefile](spatten_hardware/hardware/dpi/Makefile)
- [spatten_hardware/hardware/project/build.properties](spatten_hardware/hardware/project/build.properties)

</details>



## Purpose and Scope

This document explains the multi-language build system used in SpAtten to compile and package three distinct components: the Python software library (`spatten_llm`), the Scala hardware description (SpinalHDL), and the C++ DPI bridge for memory simulation. The build system coordinates dependencies across Python, Scala/Java, and C++ toolchains to produce executable software, synthesizable hardware, and simulation infrastructure.

For information about the configuration parameters used during builds, see [Configuration System](#6.2). For details on running simulations that use the built artifacts, see [Running Hardware Simulations](#5.2).

---

## Build System Architecture

The SpAtten build system is partitioned by language and purpose, with each subsystem using its native toolchain:

```mermaid
graph TB
    subgraph "Python Build System"
        SETUP["setup.py"]
        SETUPTOOLS["setuptools"]
        FINDPKGS["find_packages()"]
        PYDIST["spatten_llm package"]
    end
    
    subgraph "Scala Build System"
        BUILDSBT["build.sbt"]
        BUILDPROPS["project/build.properties"]
        SBT["SBT 1.8.3"]
        SCALA["Scala 2.13.12"]
        SPINAL_DEPS["SpinalHDL 1.9.3<br/>core, lib, plugin"]
        SCALA_LIBS["scala-csv 1.3.10<br/>scalatest 3.2.12"]
        JAR["spatten.jar"]
    end
    
    subgraph "C++ Build System"
        MAKEFILE["dpi/Makefile"]
        DPICPP["DRAMSimDPIDriverRamulator2.cpp"]
        RAMLIB["libramulator.a"]
        DPISO["DRAMSimDPIDriverRamulator2.so"]
    end
    
    SETUP --> SETUPTOOLS
    SETUPTOOLS --> FINDPKGS
    FINDPKGS --> PYDIST
    
    BUILDSBT --> SBT
    BUILDPROPS --> SBT
    SBT --> SCALA
    BUILDSBT --> SPINAL_DEPS
    BUILDSBT --> SCALA_LIBS
    SCALA --> JAR
    SPINAL_DEPS --> JAR
    SCALA_LIBS --> JAR
    
    MAKEFILE --> DPICPP
    MAKEFILE --> RAMLIB
    DPICPP --> DPISO
    RAMLIB --> DPISO
```

**Sources**: [setup.py:1-6](), [spatten_hardware/hardware/build.sbt:1-21](), [spatten_hardware/hardware/dpi/Makefile:1-8](), [spatten_hardware/hardware/project/build.properties:1]()

---

## Python Package Build

The Python component builds the `spatten_llm` package containing the KV cache optimization software for Llama models.

### Package Configuration

The build is configured in `setup.py`:

```python
from setuptools import setup, find_packages
setup(
    name="spatten_llm",
    version="0.0.1",
    packages=find_packages(),
)
```

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"spatten_llm"` | Package identifier for pip installation |
| `version` | `"0.0.1"` | Package version (initial release) |
| `packages` | `find_packages()` | Auto-discover Python packages in directory tree |

The `find_packages()` function automatically discovers all Python packages (directories with `__init__.py`) in the source tree, eliminating the need to manually list package names.

### Installation

The package is installed in editable mode during development:

```bash
pip install -e .
```

This creates a link to the source directory, allowing code changes to take effect without reinstallation.

**Sources**: [setup.py:1-6]()

---

## Scala Hardware Build

The hardware description and simulation harness are built using SBT (Scala Build Tool), which manages Scala compilation, dependency resolution, and JAR packaging.

### Build Configuration Structure

```mermaid
graph LR
    BUILDPROPS["project/build.properties<br/>SBT version"]
    BUILDSBT["build.sbt<br/>Project definition"]
    IVYCACHE["~/.ivy2/cache<br/>Dependency cache"]
    TARGETDIR["target/<br/>Build outputs"]
    
    BUILDPROPS --> BUILDSBT
    BUILDSBT --> IVYCACHE
    BUILDSBT --> TARGETDIR
```

### SBT Project Definition

The [build.sbt:1-21]() file defines the project configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"spatten"` | Project identifier |
| `version` | `"1.0"` | Project version |
| `scalaVersion` | `"2.13.12"` | Scala language version |
| `spinalVersion` | `"1.9.3"` | SpinalHDL framework version |
| `fork` | `true` | Run tests in separate JVM |

### Dependencies

The build requires three categories of dependencies:

**SpinalHDL Framework** (lines 8-11):
- `spinalhdl-core_2.13`: Core HDL constructs (Hardware, Bundle, Component)
- `spinalhdl-lib_2.13`: Standard library (Stream, AXI4, memory primitives)
- `spinalhdl-idsl-plugin_2.13`: Compiler plugin for internal DSL

**Utility Libraries** (line 12):
- `scala-csv_2.13`: CSV parsing for workload files

**Testing Framework** (line 13):
- `scalatest_2.13`: Test runner and assertions (test scope only)

### Assembly Configuration

The `assemblyMergeStrategy` (lines 16-19) resolves conflicts when multiple JARs contain the same file:
- `META-INF/*` files are discarded to avoid signature conflicts
- All other conflicts use the first occurrence

### SBT Version Pinning

The [project/build.properties:1]() file pins SBT to version `1.8.3`, ensuring reproducible builds across different developer environments.

**Sources**: [spatten_hardware/hardware/build.sbt:1-21](), [spatten_hardware/hardware/project/build.properties:1]()

---

## DPI Library Build

The DPI (Direct Programming Interface) library bridges Verilator's C++ simulation to Ramulator2's memory timing model.

### Makefile Configuration

The [dpi/Makefile:1-8]() uses standard C++ compilation:

```makefile
CXXFLAGS := -O2 -g -std=c++20 \
  -I$(shell dirname $(shell which verilator))/../share/verilator/include/vltstd/ \
  -I../third_party/ramulator2/src/ \
  -I../third_party/ramulator2/ext/spdlog/include/ \
  -I../third_party/ramulator2/ext/yaml-cpp/include/

LDFLAGS := -L../third_party/ramulator2/ -lramulator
```

| Flag | Purpose |
|------|---------|
| `-O2` | Enable optimizations for faster simulation |
| `-g` | Include debug symbols for troubleshooting |
| `-std=c++20` | Use C++20 standard (required by Ramulator2) |
| `-fPIC` | Generate position-independent code for shared library |
| `-shared` | Create shared library (`.so`) output |

### Include Paths

The build requires headers from multiple sources:

```mermaid
graph TB
    DPI["DRAMSimDPIDriverRamulator2.cpp"]
    
    VERILATOR_INC["Verilator includes<br/>vltstd/"]
    RAM_SRC["Ramulator2 source<br/>ramulator2/src/"]
    SPDLOG["spdlog logging<br/>ext/spdlog/include/"]
    YAML["yaml-cpp config<br/>ext/yaml-cpp/include/"]
    
    DPI --> VERILATOR_INC
    DPI --> RAM_SRC
    DPI --> SPDLOG
    DPI --> YAML
```

The Verilator include path is dynamically determined by querying the `verilator` executable location, ensuring compatibility with different Verilator installations.

### Build Target

The Makefile produces `DRAMSimDPIDriverRamulator2.so`, a shared library loaded by Verilator at runtime:

```bash
make -C dpi
```

This library must be built before running simulations, as Verilator loads it via `$DPI` system functions to intercept memory operations.

**Sources**: [spatten_hardware/hardware/dpi/Makefile:1-8]()

---

## Build Workflow

The following diagram shows the complete build process from source to executable artifacts:

```mermaid
graph TB
    subgraph "Developer Actions"
        EDIT_PY["Edit Python source<br/>spatten_llm/*.py"]
        EDIT_SCALA["Edit Scala HDL<br/>src/main/scala/*.scala"]
        EDIT_DPI["Edit DPI driver<br/>dpi/*.cpp"]
    end
    
    subgraph "Build Commands"
        PIP["pip install -e ."]
        SBT_COMPILE["sbt compile"]
        SBT_TEST["sbt test"]
        SBT_ASSEMBLY["sbt assembly"]
        MAKE_DPI["make -C dpi"]
    end
    
    subgraph "Build Artifacts"
        PY_PKG["spatten_llm package<br/>importable"]
        SCALA_CLASSES["target/scala-2.13/classes/<br/>.class files"]
        TEST_REPORT["target/test-reports/<br/>test results"]
        FAT_JAR["target/scala-2.13/<br/>spatten-assembly-1.0.jar"]
        DPI_LIB["dpi/DRAMSimDPIDriverRamulator2.so"]
    end
    
    subgraph "Execution"
        RUN_SW["run_spatten_llama.py<br/>Software inference"]
        RUN_SIM["run_spatten_hardware.py<br/>Hardware simulation"]
    end
    
    EDIT_PY --> PIP
    EDIT_SCALA --> SBT_COMPILE
    EDIT_SCALA --> SBT_TEST
    EDIT_SCALA --> SBT_ASSEMBLY
    EDIT_DPI --> MAKE_DPI
    
    PIP --> PY_PKG
    SBT_COMPILE --> SCALA_CLASSES
    SBT_TEST --> TEST_REPORT
    SBT_ASSEMBLY --> FAT_JAR
    MAKE_DPI --> DPI_LIB
    
    PY_PKG --> RUN_SW
    FAT_JAR --> RUN_SIM
    DPI_LIB --> RUN_SIM
```

### Build Order Requirements

For successful simulation, the components must be built in this order:

1. **Ramulator2 library** (`libramulator.a`): Required before DPI library
2. **DPI library** (`DRAMSimDPIDriverRamulator2.so`): Required before simulation
3. **Scala hardware** (compiled classes or JAR): Required for simulation
4. **Python package** (optional): Only needed for software inference

### Common Build Commands

| Command | Purpose | Output |
|---------|---------|--------|
| `pip install -e .` | Install Python package in development mode | `spatten_llm` package |
| `sbt compile` | Compile Scala sources | `.class` files in `target/` |
| `sbt test` | Run Scala unit tests | Test reports |
| `sbt assembly` | Build fat JAR with all dependencies | `spatten-assembly-1.0.jar` |
| `make -C dpi` | Build DPI shared library | `DRAMSimDPIDriverRamulator2.so` |
| `make -C dpi clean` | Remove DPI build artifacts | - |

**Sources**: [setup.py:1-6](), [spatten_hardware/hardware/build.sbt:1-21](), [spatten_hardware/hardware/dpi/Makefile:1-8]()

---

## Version Management

### Version Pinning Strategy

SpAtten uses explicit version pinning to ensure reproducible builds:

| Component | Version | File | Rationale |
|-----------|---------|------|-----------|
| SBT | 1.8.3 | `project/build.properties` | Recent stable release |
| Scala | 2.13.12 | `build.sbt` | Compatible with SpinalHDL 1.9.3 |
| SpinalHDL | 1.9.3 | `build.sbt` | Latest stable HDL framework |
| scala-csv | 1.3.10 | `build.sbt` | CSV parsing for workloads |
| scalatest | 3.2.12 | `build.sbt` | Test framework |
| C++ standard | C++20 | `dpi/Makefile` | Required by Ramulator2 |

### Dependency Resolution

SBT resolves Scala dependencies from Maven Central and local Ivy cache:

```mermaid
graph LR
    BUILD["build.sbt<br/>libraryDependencies"]
    IVY["Ivy resolver"]
    MAVEN["Maven Central"]
    LOCAL["~/.ivy2/cache"]
    CLASSPATH["Runtime classpath"]
    
    BUILD --> IVY
    IVY --> MAVEN
    IVY --> LOCAL
    MAVEN --> LOCAL
    LOCAL --> CLASSPATH
```

The first build downloads dependencies to `~/.ivy2/cache/`, subsequent builds reuse cached artifacts.

### Scala Version Compatibility

The `_2.13` suffix in dependency names (e.g., `spinalhdl-core_2.13`) indicates binary compatibility. All dependencies must use the same Scala binary version (2.13.x) to avoid runtime errors.

**Sources**: [spatten_hardware/hardware/build.sbt:5-14](), [spatten_hardware/hardware/project/build.properties:1](), [spatten_hardware/hardware/dpi/Makefile:1]()

---

## Integration with Simulation

The built artifacts are consumed by the simulation infrastructure:

```mermaid
graph TB
    subgraph "Build Artifacts"
        CLASSES["Scala classes<br/>target/scala-2.13/classes/"]
        DPISO["DPI library<br/>DRAMSimDPIDriverRamulator2.so"]
    end
    
    subgraph "Simulation Entry Point"
        PYDRIVER["run_spatten_hardware.py"]
    end
    
    subgraph "Scala Simulation"
        SBT_RUN["sbt run"]
        TESTHARNESS["TestSpAtten.scala<br/>main()"]
        SPINALHDL["SpinalHDL<br/>generateVerilog()"]
    end
    
    subgraph "Verilator Execution"
        VERILATOR["Verilator simulator"]
        DPILOAD["dlopen() DPI library"]
        RAMULATOR["Ramulator2<br/>memory timing"]
    end
    
    CLASSES --> TESTHARNESS
    
    PYDRIVER --> SBT_RUN
    SBT_RUN --> TESTHARNESS
    TESTHARNESS --> SPINALHDL
    SPINALHDL --> VERILATOR
    
    DPISO --> DPILOAD
    VERILATOR --> DPILOAD
    DPILOAD --> RAMULATOR
```

The Python orchestrator [run_spatten_hardware.py]() invokes `sbt run`, which:
1. Loads compiled Scala classes from `target/`
2. Executes `TestSpAtten.main()`
3. Generates Verilog via SpinalHDL
4. Compiles Verilog with Verilator
5. Runs simulation with DPI library for memory access

**Sources**: [spatten_hardware/hardware/build.sbt:1-21](), [spatten_hardware/hardware/dpi/Makefile:1-8]()

---

## Build Troubleshooting

### Common Build Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| SBT version mismatch | `error: sbt version not compatible` | Check `project/build.properties` matches installed SBT |
| Scala version conflict | `NoSuchMethodError` at runtime | Verify all dependencies use `_2.13` suffix |
| SpinalHDL plugin error | `cannot find implicit value` | Ensure `compilerPlugin` dependency is loaded |
| DPI library not found | `undefined symbol` in Verilator | Run `make -C dpi` before simulation |
| Ramulator2 missing | `cannot find -lramulator` | Build Ramulator2 library first |
| Python import error | `ModuleNotFoundError: spatten_llm` | Run `pip install -e .` from repository root |

### Clean Build

To perform a clean build and remove all artifacts:

```bash
# Clean Python artifacts
pip uninstall -y spatten_llm
rm -rf build/ dist/ *.egg-info

# Clean Scala artifacts  
sbt clean

# Clean DPI library
make -C dpi clean
```

**Sources**: [setup.py:1-6](), [spatten_hardware/hardware/build.sbt:16-19](), [spatten_hardware/hardware/dpi/Makefile:7-8]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/ramulator_config.yaml](spatten_hardware/hardware/ramulator_config.yaml)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala](spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala)

</details>



## Purpose and Scope

The configuration system in SpAtten provides a centralized, type-safe mechanism for parameterizing hardware components and simulation environments. This page documents how configuration objects are structured, instantiated, and propagated throughout the hardware design. For build system details (SBT, Python packaging), see [Build System](#6.1). For guidance on using configurations when adding new components, see [Adding New Components](#6.3).

---

## Configuration Architecture Overview

The SpAtten configuration system uses Scala's implicit parameter pattern to thread configuration values through the hardware component hierarchy without explicit passing. This enables flexible parameterization while maintaining clean component interfaces.

```mermaid
graph TD
    CLI["Command Line Args<br/>numBufferLines, numMultipliers, etc"]
    TESTHARNESS["TestSpAtten.scala<br/>Main Entry Point"]
    SPATTENCONFIG["SpAttenConfig<br/>Master Hardware Configuration"]
    AXI4CONFIG["Axi4Config<br/>Bus Parameters"]
    RAMCONFIG["ramulator_config.yaml<br/>DRAM Timing Model"]
    
    CONTROLLER["SpAttenController<br/>implicit config"]
    MATFETCH["MatrixFetcher<br/>implicit config"]
    BUFFER["Buffer<br/>explicit Buffer.Config"]
    BMR["BMR<br/>explicit BMR.Config"]
    TOPK["TopK<br/>explicit TopK.Config"]
    BUFMGR["BufferManager<br/>explicit Config"]
    
    CLI --> TESTHARNESS
    TESTHARNESS --> AXI4CONFIG
    TESTHARNESS --> SPATTENCONFIG
    TESTHARNESS --> RAMCONFIG
    
    AXI4CONFIG --> SPATTENCONFIG
    SPATTENCONFIG --> CONTROLLER
    SPATTENCONFIG --> MATFETCH
    
    CONTROLLER --> BUFFER
    CONTROLLER --> BMR
    CONTROLLER --> TOPK
    CONTROLLER --> BUFMGR
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12](), [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:102-109]()

---

## SpAttenConfig: Master Hardware Configuration

`SpAttenConfig` is the root configuration object that defines all hardware parameters for the SpAtten accelerator. It is passed implicitly through the component hierarchy, making hardware parameters accessible throughout the design without cluttering component interfaces.

### Key Configuration Parameters

| Parameter | Type | Description | Default/Typical Value |
|-----------|------|-------------|-----------------------|
| `dramBusConfig` | `Axi4Config` | AXI4 bus configuration for DRAM interface | 32-bit addr, 256-bit data |
| `numBufferLines` | `Int` | Number of buffer lines in key/value buffers | 32, 64, 128 (configurable) |
| `numMultipliers` | `Int` | Number of parallel multipliers in compute units | 512, 1024 (configurable) |
| `numMatrixFetcherChannel` | `Int` | Number of parallel fetch channels | Derived from multipliers |
| `sizeD` | `Int` | Fixed dimension size for attention computation | 64 |
| `maxNumKey` | `Int` | Maximum number of keys supported | 32768 |
| `maxBatchSize` | `Int` | Maximum batch size for fused operations | 2 |
| `maxFusedMatrix` | `Int` | Maximum number of fused matrices | 2 |
| `widthQuantValue` | `Int` | Bit width for quantized values | 32 |
| `numSoftMaxUnit` | `Int` | Number of parallel softmax units | 8 |

### Implicit Parameter Pattern

SpAtten uses Scala's implicit parameter mechanism to automatically propagate configuration:

```mermaid
graph LR
    TESTSPATTEN["TestSpAtten.scala<br/>implicit config created"]
    SPATTEN["SpAttenSim<br/>implicit config: SpAttenConfig"]
    CONTROLLER["SpAttenController<br/>implicit config: SpAttenConfig"]
    MATFETCH["MatrixFetcher<br/>implicit config: SpAttenConfig"]
    DOTPROD["DotProduct<br/>implicit config: SpAttenConfig"]
    
    TESTSPATTEN -->|"implicit parameter"| SPATTEN
    SPATTEN -->|"implicit parameter"| CONTROLLER
    CONTROLLER -->|"implicit parameter"| MATFETCH
    CONTROLLER -->|"implicit parameter"| DOTPROD
```

Components declare implicit config parameters in their class signatures:

```scala
class SpAttenController(implicit config: SpAttenConfig) extends Component
```

And access config values using import:

```scala
import config._
// Now can use numBufferLines, numMultipliers, etc. directly
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12]()

---

## Configuration Instantiation

### Hardware Configuration

The hardware configuration is instantiated in the test harness with command-line parameters:

```mermaid
graph TB
    ARGS["Command Line Arguments<br/>args0: CSV file<br/>args1: numBufferLines<br/>args2: topKParallelism<br/>args3: numMultipliers<br/>args4: bandwidthDownsample"]
    
    AXI4["Axi4Config<br/>32-bit addr, 256-bit data<br/>useId=false, useBurst=false"]
    
    BASE["SpAttenConfig<br/>dramBusConfig=axiConfig<br/>numBufferLines=args1<br/>numMultipliers=args3"]
    
    SCALED["SpAttenConfigScaledownDRAMOnly<br/>wraps base config<br/>ratio=bandwidthDownsample"]
    
    ARGS --> AXI4
    ARGS --> BASE
    AXI4 --> BASE
    BASE --> SCALED
```

The instantiation occurs in TestSpAtten:

- Lines 20-32: Construct `Axi4Config` with specific feature flags
- Lines 34-38: Parse command-line arguments for hardware parameters  
- Lines 102-109: Create `SpAttenConfig` and wrap with `SpAttenConfigScaledownDRAMOnly` for bandwidth scaling

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:20-109]()

### AXI4 Bus Configuration

The AXI4 configuration specifies which optional AXI4 signals are used:

| Signal Group | Enabled | Purpose |
|--------------|---------|---------|
| `useId` | false | Transaction ID not needed |
| `useRegion` | false | Memory regions not used |
| `useBurst` | false | Single-beat transactions only |
| `useLock` | false | Atomic operations not used |
| `useCache` | false | Cache hints not used |
| `useSize` | false | Transfer size not used |
| `useQos` | false | Quality of service not used |
| `useLen` | false | Burst length not used |
| `useLast` | true | Last signal for burst end |
| `useResp` | false | Response codes not checked |
| `useProt` | false | Protection attributes not used |
| `useStrb` | false | Write strobes not used |

This minimal configuration reduces bus complexity while maintaining necessary functionality for DRAM reads.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:20-32]()

---

## Component-Specific Configuration Objects

While `SpAttenConfig` provides global parameters, individual components define their own configuration case classes for component-specific settings.

### Configuration Hierarchy

```mermaid
graph TD
    SPATTEN["SpAttenConfig<br/>Global Hardware Params"]
    
    BUFCONFIG["Buffer.Config<br/>sizeLine, numLines<br/>numWritePorts, numReadPorts<br/>numBanks, initT, initTag"]
    
    BMRCONFIG["BMR.Config<br/>numInputs, widthResult<br/>widthInput, signed"]
    
    TOPKCONFIG["TopK.Config<br/>T, Context, maxLen, maxTarget<br/>greaterThan, equalTo"]
    
    BUFMGRCONFIG["BufferManager.Config<br/>numLines, maxQueuedRequests<br/>RequestT, RespContextT"]
    
    MATFETCHCTX["MatrixFetcherContext<br/>is_value_req"]
    
    SPATTEN -.implicit.-> BUFCONFIG
    SPATTEN -.implicit.-> BMRCONFIG
    SPATTEN -.implicit.-> TOPKCONFIG
    
    BUFCONFIG --> |constructed in| CONTROLLER["SpAttenController"]
    BMRCONFIG --> |constructed in| CONTROLLER
    TOPKCONFIG --> |constructed in| CONTROLLER
    BUFMGRCONFIG --> |constructed in| CONTROLLER
    MATFETCHCTX --> |constructed in| CONTROLLER
```

### Buffer Configuration

Buffer configuration is explicitly constructed in SpAttenController for key and value buffers:

The `buffer_config` case class defines buffer structure (lines 182-196):
- `sizeLine`: Number of elements per buffer line (from `numMultipliers`)
- `numLines`: Total number of buffer lines (from `numBufferLines`)
- `numWritePorts`: Parallel write ports (`maxFusedMatrix`)
- `numReadPorts`: Parallel read ports (1)
- `numBanks`: Memory banking factor (`maxFusedMatrix`)
- `initT`: Optional initialization function for data
- `initTag`: Optional initialization function for tags

The tag type `BufferTag` (lines 177-180) includes:
- `batch_id`: Identifies which batch owns the buffer line
- `is_requantize`: Indicates if this is a requantization request

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:177-196]()

### BufferManager Configuration

BufferManager tracks buffer allocation/deallocation. Configuration instantiated at line 45:

```scala
BufferManager.Config(numBufferLines, 16)
```

Parameters:
- `numLines`: Total buffer lines to manage
- `maxQueuedRequests`: Maximum pending allocation requests (16)

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45]()

### TopK Configuration

TopK selection engine configuration (lines 511-523):

```scala
TopK.Config(
    TopKElement(),           // Element type (score + index)
    RequestEx(),             // Context type
    numSoftMaxUnit,          // Input parallelism (8)
    maxNumKey,               // Maximum sequence length (32768)
    (x, y) => x.score > y.score,  // Comparison function
    (x, y) => x.score === y.score // Equality function
)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]()

---

## Configuration Access Patterns

### Global Configuration Access

Components access global configuration through implicit parameter import:

```mermaid
graph LR
    COMPONENT["Component Class"]
    IMPLICIT["implicit config: SpAttenConfig"]
    IMPORT["import config._"]
    ACCESS["Use: numBufferLines<br/>numMultipliers<br/>sizeD, etc."]
    
    COMPONENT --> IMPLICIT
    IMPLICIT --> IMPORT
    IMPORT --> ACCESS
```

### Local Configuration Construction

Components construct local configuration objects using global parameters:

Example from SpAttenController (lines 182-196):

```scala
val buffer_config = Buffer.Config(
    genFix(),                    // Data type
    BufferTag(),                 // Tag type
    NoData, NoData,              // Context types
    sizeLine = numMultipliers,   // From global config
    numLines = numBufferLines,   // From global config
    numWritePorts = maxFusedMatrix,  // From global config
    // ... other parameters
)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:182-196]()

---

## Simulation Configuration

### Ramulator2 Memory Configuration

DRAM simulation parameters are specified in YAML format for Ramulator2:

```mermaid
graph TD
    YAML["ramulator_config.yaml"]
    
    FRONTEND["Frontend: GEM5"]
    MEMSYS["MemorySystem: GenericDRAM<br/>clock_ratio: 1"]
    
    DRAM["DRAM: HBM2<br/>preset: HBM2_8Gb<br/>density: 8192<br/>timing: HBM2_2Gbps"]
    
    CTRL["Controller: Generic<br/>Scheduler: FRFCFS<br/>RefreshManager: AllBank"]
    
    TRACE["TraceRecorder Plugin<br/>path: ./trace/dram.trace"]
    
    MAPPER["AddrMapper: RoBaRaCoCh"]
    
    YAML --> FRONTEND
    YAML --> MEMSYS
    MEMSYS --> DRAM
    MEMSYS --> CTRL
    MEMSYS --> MAPPER
    CTRL --> TRACE
```

Key configuration sections:
- **DRAM Organization**: HBM2 with 8Gb density (line 9-12)
- **Timing Model**: HBM2 at 2Gbps (line 13-14)
- **Scheduler**: First-Ready First-Come-First-Serve (line 19)
- **Address Mapping**: Row-Bank-Rank-Column-Channel (line 28)

**Sources**: [spatten_hardware/hardware/ramulator_config.yaml:1-31]()

### Runtime Configuration Flags

Additional configuration through Java system properties:

| Property | Purpose | Example |
|----------|---------|---------|
| `spatten.requestLimit` | Limit number of requests processed | `Int.MaxValue` (default) |
| `spatten.selectIteration` | Select specific iteration from CSV | `-1` (all iterations) |
| `spatten.withWaveform` | Enable FST waveform generation | `"1"` to enable |

These are checked at lines 44-52 and 116 in TestSpAtten.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:44-52, 116]()

---

## Configuration Flow Through Pipeline

The following diagram shows how configuration flows from instantiation through the multi-stage hardware pipeline:

```mermaid
graph TB
    subgraph "Configuration Instantiation"
        MAIN["TestSpAtten.main"]
        AXICONF["Axi4Config<br/>construction"]
        SPATCONF["SpAttenConfig<br/>construction"]
    end
    
    subgraph "Top Level"
        SPATTENSIM["SpAttenSim<br/>implicit config"]
        CONTROLLER["SpAttenController<br/>implicit config"]
    end
    
    subgraph "Memory Management"
        KEYBUFMGR["BufferManager<br/>Config(numBufferLines, 16)"]
        KEYBUF["buffer_key<br/>Buffer.Config(...)"]
        VALBUF["buffer_val<br/>Buffer.Config(...)"]
    end
    
    subgraph "Compute Pipeline"
        MATFETCH["MatrixFetcher<br/>implicit config"]
        DOTPROD["DotProduct<br/>implicit config"]
        TOPK["TopK<br/>TopK.Config(...)"]
        MULTVAL["MultiplyValue<br/>implicit config"]
    end
    
    MAIN --> AXICONF
    MAIN --> SPATCONF
    AXICONF --> SPATCONF
    
    SPATCONF -.implicit.-> SPATTENSIM
    SPATCONF -.implicit.-> CONTROLLER
    
    CONTROLLER --> KEYBUFMGR
    CONTROLLER --> KEYBUF
    CONTROLLER --> VALBUF
    
    SPATCONF -.implicit.-> MATFETCH
    SPATCONF -.implicit.-> DOTPROD
    CONTROLLER --> TOPK
    SPATCONF -.implicit.-> MULTVAL
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12, 45-46, 182-196, 511-523]()

---

## CSV Workload Configuration

Workload-specific parameters are provided via CSV files, separate from hardware configuration. Each CSV row specifies per-request parameters:

### CSV Column Mapping

| CSV Column | Purpose | Transformation |
|------------|---------|----------------|
| `iteration_id` | Identifies request iteration | Filtered by `selectIteration` |
| `quant_key_bit` | Key quantization bit width | Adjusted for hardware support (lines 75-81) |
| `quant_value_bit` | Value quantization bit width | Adjusted for hardware support (lines 83-87) |
| `key_fetch_num` | Number of keys to fetch | Can be overridden by `FORCE_NO_PRUNING` |
| `value_fetch_num` | Number of values to fetch | Can be overridden by `FORCE_NO_PRUNING` |
| `if_requant` | Enable requantization | Modified based on quantization settings |
| `sentence_length_L` | Total sequence length | Used when pruning is disabled |

### Workload Transformation Logic

The test harness applies transformation flags to CSV data (lines 58-99):
- `FORCE_NO_PRUNING`: Disables token pruning by setting fetch nums to full length
- `FORCE_LOCAL_PRUNING`: Adjusts pruning ratios
- `FORCE_8B_QUANTIZATION`: Forces 8-bit quantization
- `FORCE_NO_QUANTIZATION`: Forces 32-bit (no quantization)

These flags enable testing different configurations without regenerating CSV files.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/sim/TestSpAtten.scala:54-100]()

---

## Configuration Best Practices

### 1. Use Implicit Config for Global Parameters

Components that need access to multiple global parameters should use implicit config:

```scala
class MyComponent(implicit config: SpAttenConfig) extends Component {
    import config._
    // Can now use numBufferLines, sizeD, etc.
}
```

### 2. Create Explicit Configs for Component-Specific Settings

Components with unique parameters should define their own config case classes:

```scala
case class MyConfig(param1: Int, param2: Boolean)
val myConfig = MyConfig(param1 = 42, param2 = true)
val myComponent = new MyComponent(myConfig)
```

### 3. Compute Derived Parameters

Calculate derived parameters from base configuration:

```scala
val numMatrixFetcherChannel = numMultipliers / 8  // Derived from base param
```

### 4. Validate Configuration Constraints

Add assertions to catch invalid configurations early:

```scala
assert(!input.valid || input.metadata.size_d === sizeD)
```

This appears at line 83 in SpAttenController, ensuring size_d matches expected value.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:83]()

---

## Configuration Reference Table

### SpAttenConfig Parameters

| Parameter | Type | Typical Values | Used By |
|-----------|------|----------------|---------|
| `dramBusConfig` | `Axi4Config` | 32-bit addr, 256-bit data | MatrixFetcher, DMA |
| `numBufferLines` | `Int` | 32, 64, 128 | Buffer, BufferManager |
| `numMultipliers` | `Int` | 512, 1024 | BMR, Buffer line size |
| `numMatrixFetcherChannel` | `Int` | 64, 128 | MatrixFetcher, TopK |
| `sizeD` | `Int` | 64 | All compute units |
| `maxNumKey` | `Int` | 32768 | TopK, address calculation |
| `maxBatchSize` | `Int` | 2 | Batch tracking |
| `maxFusedMatrix` | `Int` | 2 | Buffer ports, 6-bit mode |
| `widthQuantValue` | `Int` | 32 | Data width |
| `numSoftMaxUnit` | `Int` | 8 | Softmax, TopK input width |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12]()

---

# Page: Adding New Components

# Adding New Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](spatten_hardware/hardware/src/main/scala/spatten/BMR.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala](spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala)

</details>



## Purpose and Scope

This document provides a tutorial for implementing new hardware components in the SpAtten accelerator using SpinalHDL. It covers the essential patterns, conventions, and best practices used throughout the codebase, with concrete examples from existing components.

This page focuses on writing individual hardware components. For information about the overall build system, see [Build System](#6.1). For configuration management, see [Configuration System](#6.2). For understanding how components fit into the pipeline, see [Pipeline Overview](#4.1).

## Component Anatomy

### Basic Structure

All SpAtten hardware components follow a consistent structure defined by SpinalHDL:

| Element | Type | Purpose |
|---------|------|---------|
| `Config` case class | Configuration object | Parameterizes component behavior and sizing |
| `Component` class | Hardware module | Contains the actual hardware logic |
| `io` Bundle | Interface definition | Defines input/output ports |
| Request/Response Bundles | Data structures | Type-safe data transfer objects |

**Diagram: Component Structure Pattern**

```mermaid
graph TB
    subgraph "Component Definition Pattern"
        CONFIG["Config case class<br/>- genT: HardType[T]<br/>- size parameters<br/>- behavioral flags"]
        
        REQRESP["Request/Response Bundles<br/>- Input data structures<br/>- Output data structures<br/>- Context passing"]
        
        COMPONENT["Component class<br/>- extends Component<br/>- takes Config parameter"]
        
        IO["io Bundle<br/>- slave Stream(Request)<br/>- master Stream(Response)"]
        
        IMPL["Implementation Areas<br/>- val areaX = new Area<br/>- pipeline stages<br/>- internal logic"]
    end
    
    CONFIG -->|"parameterizes"| REQRESP
    CONFIG -->|"passed to"| COMPONENT
    COMPONENT -->|"contains"| IO
    COMPONENT -->|"organizes"| IMPL
    REQRESP -->|"used in"| IO
    
    style CONFIG fill:#f9f9f9
    style COMPONENT fill:#f9f9f9
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:8-33](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:38-61]()

### Configuration Objects

Every component defines a `Config` case class that encapsulates all parameterization:

```scala
case class Config[T <: Data, TContext <: Data](
    genT: HardType[T],              // Data type factory
    genContext: HardType[TContext],  // Context type factory
    numMultipliers: Int,             // Sizing parameter
    minBroadcast: Int,               // Behavioral parameter
    maxBroadcast: Int,
    useRevbit: Boolean,              // Functional flag
    aluName: String,                 // Configuration string
    reduceFunc: (T, T) => T          // Function parameter
)
```

Key patterns:
- **Type factories**: Use `HardType[T]` instead of raw types for proper hardware generation
- **Derived parameters**: Calculate secondary values within the Config (e.g., `sizeIn`, `sizeOut`)
- **Context propagation**: Include context types for passing metadata through pipelines

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:8-21](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:6-23]()

### Request and Response Bundles

Define type-safe data structures for component interfaces:

```scala
case class Request[T <: Data, TContext <: Data](config: Config[T, TContext]) extends Bundle {
    val src1          = Vec(config.genT(), config.sizeIn)
    val src2          = Vec(config.genT(), config.numMultipliers)
    val num_broadcast = UInt(log2Up(config.maxBroadcast + 1) bits)
    val context       = config.genContext()
}

case class Response[T <: Data, TContext <: Data](config: Config[T, TContext]) extends Bundle {
    val results = Vec(config.genT(), config.sizeOut)
    val context = config.genContext()
}
```

Best practices:
- **Bundle extends**: Always extend `Bundle` for grouped signals
- **Config reference**: Pass config to access type factories
- **Context threading**: Include context fields for pipeline metadata propagation

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:23-32](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:25-49]()

## Stream-Based Interfaces

SpAtten uses SpinalHDL's `Stream` abstraction for backpressure-aware interfaces.

**Diagram: Stream Interface Roles**

```mermaid
graph LR
    subgraph "Component with Stream IO"
        COMP["Component"]
        
        subgraph "io Bundle"
            REQ_SLAVE["io.req<br/>slave Stream(Request)"]
            RESP_MASTER["io.resp<br/>master Stream(Response)"]
        end
    end
    
    UPSTREAM["Upstream<br/>Component"]
    DOWNSTREAM["Downstream<br/>Component"]
    
    UPSTREAM -->|"valid/ready/payload"| REQ_SLAVE
    REQ_SLAVE --> COMP
    COMP --> RESP_MASTER
    RESP_MASTER -->|"valid/ready/payload"| DOWNSTREAM
    
    style COMP fill:#f9f9f9
```

### Stream Handshaking

All Stream interfaces implement the standard handshake protocol:

| Signal | Direction | Purpose |
|--------|-----------|---------|
| `valid` | Output | Producer indicates data is available |
| `ready` | Input | Consumer indicates ability to accept |
| `payload` | Output | The actual data being transferred |

Transaction occurs when: `valid && ready` on the same clock cycle.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:39-42](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:58-61]()

### Stream Transformations

SpinalHDL provides rich stream manipulation utilities:

```scala
// Translate: Transform payload while maintaining flow control
broadcast.io.output.translateInto(Stream(StageBroadcastOutput())) { (to, from) => 
    to.src1      := from.data
    to.src2      := from.context.src2
    to.num_broadcast := from.context.num_broadcast
    to.context   := from.context.context
}

// Fork: Split one stream into multiple
val input_data_forked = StreamFork(input_data.throwWhen(size >= input.size), 
                                   widthOf(genT()) + 1, true)

// Join: Merge multiple streams (waits for all)
val resp = StreamJoin(resp_data :+ resp_tag)

// throwWhen: Conditionally drop transactions
resp.throwWhen(!match_flag || !match_tag)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:83-92](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:112](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:263]()

## Building Multi-Stage Pipelines

### Using Areas for Organization

The `Area` construct groups related logic without creating a hierarchical component:

```scala
val stageBroadcast = new Area {
    val input = io.req
    
    val broadcast = new Broadcast(...)
    broadcast.io.input.translateFrom(input) { ... }
    
    val output = broadcast.io.output.translateInto(...) { ... }
}

val stageALU = new Area {
    val input = stageBroadcast.output
    // Stage implementation
    val output = ...
}
```

Benefits:
- **Namespace organization**: Keeps related signals grouped
- **No hierarchy overhead**: Unlike `Component`, `Area` doesn't create a module boundary
- **Pipeline chaining**: Output of one Area becomes input of next

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-93](), [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:95-111]()

### Clock Enable Areas

For conditional computation, use `ClockEnableArea` to gate clock:

```scala
val areaImpl = new ClockEnableArea(io.output.isFree) {
    val impl = new BroadcastImplMux(...)
    impl.io.copy := io.input.copy >> log2Up(minCopy)
    // All registers in this area only update when io.output.isFree is true
}
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:72-93]()

### Stage Components with Stageable

For complex pipelines with backpressure, use the `Stageable` trait and `StageComponent`:

```scala
class Buffer[...] extends Component with Stageable {
    type Stage = StageComponent
    
    val stageGenReq = new Stage("StageReadGenReq") {
        val input = stageIn(io.read_req(portId))
        // Stage logic
        val output = stageOut(req.stage())
    }
    
    val stageSendReq = new Stage("StageReadSendReq") {
        val input = stageIn(stageGenReq.output)
        // Stage logic
    }
}
```

Key methods:
- `stageIn()`: Declare input from previous stage or external
- `stageOut()`: Declare output to next stage or external
- `stageDrive()`: Drive an external output from this stage
- `.stage()`: Add pipeline stage to a Stream

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:52-53](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:150-178]()

## Common Implementation Patterns

**Diagram: Pipeline Construction Patterns**

```mermaid
graph TB
    subgraph "Pattern 1: Simple Area Pipeline"
        A1["stageBroadcast<br/>new Area"]
        A2["stageALU<br/>new Area"]
        A3["stageReduce<br/>new Area"]
        
        A1 -->|"output → input"| A2
        A2 -->|"output → input"| A3
    end
    
    subgraph "Pattern 2: Stage Component Pipeline"
        S1["stageGenReq<br/>new Stage"]
        S2["stageSendReq<br/>new Stage"]
        S3["stageResp<br/>new Stage"]
        
        S1 -->|"stageOut → stageIn"| S2
        S2 -->|"stageOut → stageIn"| S3
    end
    
    subgraph "Pattern 3: Instantiate and Connect"
        I1["val broadcast = new Broadcast"]
        I2["broadcast.io.input.translateFrom"]
        I3["val output = broadcast.io.output.translateInto"]
        
        I1 --> I2
        I2 --> I3
    end
    
    style A1 fill:#f9f9f9
    style S1 fill:#f9f9f9
    style I1 fill:#f9f9f9
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-135](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:150-284]()

### Counters and State Management

Track progress through multi-cycle operations:

```scala
val offset = Reg(genAddr()) init(0)
val size   = Counter(widthOf(genSize()) bits)

assert(!size.willOverflow)

when (input_data.fire) {
    when (input_data.last) {
        offset := 0
        size.clear()
    } otherwise {
        offset := (offset + input.addr_inc).resized
        size.increment()
    }
}
```

Best practices:
- **Initialize registers**: Always use `init()` for reset values
- **Overflow protection**: Assert or check counter limits
- **Fire conditions**: Use `.fire` (shorthand for `valid && ready`) for transaction detection

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:95-108]()

### Parameterized Sub-Component Instantiation

Instantiate other components with proper parameterization:

```scala
val broadcast = new Broadcast(
    genT,           // Type factory
    cloneOf(io.req.payload),  // Clone existing type
    numMultipliers, 
    minBroadcast, 
    maxBroadcast
)
```

Pattern: Pass `HardType` factories, not instances. Use `cloneOf()` for existing types.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:71]()

### Require and Assert

Validate configuration and runtime behavior:

```scala
// Configuration validation (elaboration time)
require(isPow2(numMultipliers))
require(minCopy >= 1 && minCopy <= size)
require(initT.isEmpty == initTag.isEmpty)

// Runtime assertions (simulation time)
assert(!size.willOverflow)
assert(!io.input.valid || (io.input.copy & (io.input.copy - 1)) === 0)
```

- **require**: Checks during HDL elaboration, prevents invalid configurations
- **assert**: Generates hardware assertions, checked during simulation

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:44](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:63-70](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:76]()

## Example: Broadcast Component Walkthrough

Let's examine the complete structure of the Broadcast component as a reference implementation:

### 1. Configuration Definition

```
Config(
    genValue: HardType[T],
    genContext: HardType[TContext],
    size: Int,
    minCopy: Int,
    maxCopy: Int
)
```

Defines type parameters and sizing constraints for the broadcast operation.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:53-54]()

### 2. Bundle Definitions

```
BroadcastInput extends BroadcastArray {
    val copy = UInt(log2Up(maxCopy + 1) bits)
}

BroadcastOutput extends BroadcastArray
```

Input includes copy count; output is expanded data array.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:38-51]()

### 3. Component IO

```scala
val io = new Bundle {
    val input  = slave  Stream(BroadcastInput(...))
    val output = master Stream(BroadcastOutput(...))
}
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:58-61]()

### 4. Configuration Validation

```scala
require(isPow2(size))
require(isPow2(minCopy))
require(isPow2(maxCopy))
require(minCopy >= 1 && minCopy <= size)
require(maxCopy >= 1 && maxCopy <= size)
require(minCopy <= maxCopy)

assert(!io.input.valid || (io.input.copy & (io.input.copy - 1)) === 0)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:63-70]()

### 5. Implementation in ClockEnableArea

```scala
val areaImpl = new ClockEnableArea(io.output.isFree) {
    val groupSize  = size / maxCopy
    val groupCount = maxCopy / minCopy
    
    val impl = new BroadcastImplMux(Vec(genValue(), groupSize), groupCount)
    
    impl.io.copy := io.input.copy >> log2Up(minCopy)
    
    // Wire up input/output with indexing logic
    for (i <- 0 until groupCount) {
        for (j <- 0 until groupSize) {
            impl.io.input(i)(j) := io.input.data(i * groupSize + j)
        }
    }
    // ... output wiring
}
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:72-93]()

### 6. Handshake Logic

```scala
io.input.ready    := io.output.isFree
io.output.valid   := Delay(io.input.valid,   areaImpl.impl.getCycleCount(), 
                            io.output.isFree, False)
io.output.context := Delay(io.input.context, areaImpl.impl.getCycleCount(), 
                            io.output.isFree)
```

Uses `Delay()` to handle multi-cycle latency with proper clock enable.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:95-97]()

## Component Integration Checklist

When integrating a new component into the SpAtten pipeline:

| Step | Details | Example |
|------|---------|---------|
| 1. Define Config | Create parameterized configuration case class | `BMR.Config[T, TContext](...)` |
| 2. Define Bundles | Create Request/Response data structures | `Request(config)`, `Response(config)` |
| 3. Implement Component | Extend `Component`, add `io` Bundle | `class BMR(...) extends Component` |
| 4. Add Validation | Use `require()` for config, `assert()` for runtime | Check power-of-2 constraints |
| 5. Implement Logic | Use Areas or Stages to organize pipeline | `val stageX = new Area` |
| 6. Handle Streams | Properly drive `valid`/`ready` signals | Use `StreamFork`, `translateInto` |
| 7. Thread Context | Pass metadata through pipeline stages | Include `context` in Request/Response |
| 8. Test Integration | Wire component in SpAttenController or test harness | Connect to adjacent pipeline stages |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:8-136](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:1-98]()

## Advanced Patterns

### Polymorphic Data Types

Use type parameters for reusable components:

```scala
class Component[T <: Data, TContext <: Data](config: Config[T, TContext])
```

Constraints:
- `T <: Data`: Hardware data types must extend SpinalHDL's `Data`
- `TContext <: Data`: Context also must be hardware-representable

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:35](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:53]()

### Conditional Compilation

Use Scala's compile-time features for configuration-dependent logic:

```scala
if (useRevbit) {
    to.data := Vec.tabulate(sizeIn) { i => from.src1(revbit(i, log2Up(sizeIn))) }
} else {
    to.data := from.src1
}
```

The conditional is evaluated during HDL elaboration, generating different hardware based on configuration.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:75-79]()

### Memory Interfaces

For components with memory access:

```scala
val data_ram_insts = Array.tabulate(widthOf(genT())) { bitId => 
    new MultiBankRAM(MultiBankRAM.Config(...))
}

// Connect write ports
data_ram_insts(bitId).io.write_req(portId) <-/< input_data_forked(bitId)
    .continueWhen(input.valid)
    .translateInto(...) { ... }
```

Pattern: Bit-sliced RAMs for flexible bitwidth, multi-port for parallelism.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-136]()

## Summary

Key takeaways for adding new components:

1. **Follow the Config pattern**: Parameterize everything through a Config case class
2. **Use Stream interfaces**: Maintain backpressure-aware communication
3. **Organize with Areas**: Group related logic without hierarchy overhead
4. **Thread context**: Propagate metadata through pipeline stages
5. **Validate early**: Use `require()` and `assert()` liberally
6. **Study existing components**: BMR, Broadcast, and Buffer demonstrate different complexity levels

For integration into the full system, see [SpAttenController](#4.2.1). For testing your component, see [Simulation Infrastructure](#5.1).

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:1-136](), [spatten_hardware/hardware/src/main/scala/spatten/Broadcast.scala:1-98](), [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:1-285]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section provides reference materials, external resources, and supplementary information for the SpAtten project. For detailed license terms and citation formats, see [License and Citation](#7.1). For definitions of technical terms and acronyms used throughout the codebase, see [Glossary](#7.2).

## Purpose and Scope

This page serves as a centralized reference hub containing:
- Links to academic publications and presentations
- External resource locations (paper, slides, video content)
- Project attribution and license overview
- Quick-reference tables for accessing SpAtten materials

For build system configuration details, see [Build System](#6.1). For software API documentation, see [API Reference](#3.3).

## Resource Overview

SpAtten is documented across multiple media types, each serving different purposes in understanding the system. The following diagram illustrates how these resources relate to different aspects of the project:

```mermaid
graph TB
    subgraph "Academic Resources"
        PAPER["Paper (arXiv:2012.09852)"]
        CITATION["BibTeX Citation"]
    end
    
    subgraph "Visual Materials"
        SLIDES["Presentation Slides"]
        VIDEO["Video Presentation"]
        WEBSITE["Project Website<br/>hanlab.mit.edu/projects/spatten"]
    end
    
    subgraph "Code Resources"
        REPO["GitHub Repository<br/>mit-han-lab/spatten"]
        README["README.md"]
        LICENSE["LICENSE<br/>MIT License"]
    end
    
    subgraph "Documentation"
        WIKI["Project Wiki"]
        INSTALL["Installation Guide"]
        HWDOCS["Hardware Documentation"]
    end
    
    PAPER --> CITATION
    PAPER --> SLIDES
    PAPER --> VIDEO
    PAPER --> WEBSITE
    
    REPO --> README
    REPO --> LICENSE
    REPO --> WIKI
    
    README --> INSTALL
    README --> HWDOCS
    
    SLIDES --> VIDEO
    WEBSITE --> PAPER
    
    style PAPER fill:#f9f9f9
    style REPO fill:#f9f9f9
    style WIKI fill:#f9f9f9
```

**Sources**: [README.md:5](), [LICENSE:1-22]()

## External Resources Table

The following table provides direct access to SpAtten's published materials and presentations:

| Resource Type | Description | Location |
|---------------|-------------|----------|
| **Paper** | HPCA 2021 publication: "SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning" | [arXiv:2012.09852](https://arxiv.org/abs/2012.09852) |
| **Slides** | Conference presentation slides (PDF) | [Dropbox Link](https://www.dropbox.com/s/z189gu92h7uy7yt/SpAtten-for-long-video-no-animation.pdf?dl=0) |
| **Video** | Video presentation and demo | [YouTube](https://www.youtube.com/watch?v=Cln8hFxM9Do) |
| **Website** | Official project website | [hanlab.mit.edu/projects/spatten](https://hanlab.mit.edu/projects/spatten) |
| **Source Code** | GitHub repository | [github.com/mit-han-lab/spatten](https://github.com/mit-han-lab/spatten) |

**Sources**: [README.md:5]()

## Recognition and Awards

SpAtten has received recognition from academic and industry communities:

| Recognition | Organization | Details |
|-------------|--------------|---------|
| **1st Place Award** | DAC University Demo 2023 | SpAtten and SpAtten-Chip |
| **MIT Homepage Spotlight** | MIT Institute | Featured on [MIT Spotlight](http://mit.edu/spotlight/streamlining-sentence-analysis) |
| **MIT News Coverage** | MIT News | Article: "Language Learning Efficiency" (Feb 2021) |

**Sources**: [README.md:14-16]()

## Project Attribution Flow

The following diagram shows the relationship between the academic publication, the software implementation, and the hardware design:

```mermaid
graph LR
    subgraph "Research Publication"
        HPCA["HPCA 2021 Paper<br/>Wang, Zhang, Han"]
        CONCEPTS["Core Concepts:<br/>- Token Pruning<br/>- Head Pruning<br/>- Progressive Quantization"]
    end
    
    subgraph "Software Implementation"
        SPATTEN_LLM["spatten_llm Package<br/>setup.py"]
        RUN_LLAMA["run_spatten_llama.py"]
        ENABLE_FN["enable_spatten_llm()"]
    end
    
    subgraph "Hardware Implementation"
        RTL["RTL Design<br/>SpinalHDL/Scala"]
        CONTROLLER["SpAttenController.scala"]
        TOPK_HW["TopK.scala"]
        MATFETCH["MatrixFetcher.scala"]
    end
    
    subgraph "Simulation"
        RUN_HW["run_spatten_hardware.py"]
        TESTHARNESS["TestSpAtten.scala"]
        VERILATOR["Verilator Simulation"]
    end
    
    HPCA --> CONCEPTS
    CONCEPTS --> SPATTEN_LLM
    CONCEPTS --> RTL
    
    SPATTEN_LLM --> RUN_LLAMA
    RUN_LLAMA --> ENABLE_FN
    
    RTL --> CONTROLLER
    CONTROLLER --> TOPK_HW
    CONTROLLER --> MATFETCH
    
    RTL --> RUN_HW
    RUN_HW --> TESTHARNESS
    TESTHARNESS --> VERILATOR
    
    style HPCA fill:#f9f9f9
    style SPATTEN_LLM fill:#f9f9f9
    style RTL fill:#f9f9f9
```

**Sources**: [README.md:118-123](), [setup.py:1-6](), [run_spatten_llama.py:1-96]()

## Citation Format

When citing SpAtten in academic work, use the following BibTeX entry:

```bibtex
@article{wang2021spatten,
    title={SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning},
    author={Wang, Hanrui and Zhang, Zhekai and Han, Song},
    journal={HPCA},
    year={2021}
}
```

For complete citation guidelines and license terms, see [License and Citation](#7.1).

**Sources**: [README.md:117-123]()

## Code Organization Reference

The following table maps high-level system concepts to their primary implementation locations:

| System Component | Implementation Location | Language | Key Files |
|------------------|------------------------|----------|-----------|
| **Software Pruning** | `spatten_llm/` | Python | `spatten_llm/spatten_llama.py` |
| **LLM Integration** | Root directory | Python | `run_spatten_llama.py` |
| **Hardware Controller** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `SpAttenController.scala` |
| **TopK Engine** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `TopK.scala`, `QuickSelect.scala` |
| **Matrix Operations** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `MatrixFetcher.scala`, `DotProduct.scala`, `MultiplyValue.scala` |
| **Buffer Management** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `Buffer.scala`, `BufferManager.scala` |
| **Quantization** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `RequantDecision.scala` |
| **Simulation Harness** | `spatten_hardware/hardware/src/test/scala/` | Scala | `TestSpAtten.scala` |
| **Simulation Driver** | Root directory | Python | `run_spatten_hardware.py` |
| **DRAM Simulator** | `spatten_hardware/hardware/third_party/ramulator2/` | C++ | Ramulator2 library |
| **DPI Bridge** | `spatten_hardware/hardware/dpi/` | SystemVerilog/C++ | `DRAMSimDPIDriver.sv` |

**Sources**: [README.md:96-101](), directory structure analysis

## License Overview

SpAtten is released under the **MIT License** (Copyright 2023 MIT HAN Lab). This is a permissive open-source license that allows:
- Commercial use
- Modification
- Distribution
- Private use

Subject to conditions of attribution and including the license notice in distributions. For the complete license text and legal terms, see [License and Citation](#7.1).

**Sources**: [LICENSE:1-22]()

## Terminology Quick Reference

The following table provides quick access to frequently referenced terms in the codebase:

| Term | Category | Full Expansion | See Also |
|------|----------|----------------|----------|
| **KV** | Algorithm | Key-Value (cache/pairs) | [Glossary](#7.2) |
| **BMR** | Hardware | Broadcast-Multiply-Reduce | [Glossary](#7.2) |
| **TopK** | Algorithm/Hardware | Top-K selection | [Glossary](#7.2) |
| **MSB/LSB** | Quantization | Most/Least Significant Bit | [Glossary](#7.2) |
| **DPI** | Simulation | Direct Programming Interface | [Glossary](#7.2) |
| **AXI4** | Hardware | ARM AMBA AXI4 bus protocol | [Glossary](#7.2) |
| **HBM** | Memory | High Bandwidth Memory | [Glossary](#7.2) |
| **RTL** | Hardware | Register Transfer Level | [Glossary](#7.2) |

For complete definitions and detailed explanations of all terms, see [Glossary](#7.2).

**Sources**: Terminology extracted from [README.md:1-135]()

## Additional Documentation

For information beyond reference materials:

- **Installation instructions**: See [Getting Started](#2)
- **Software API documentation**: See [API Reference](#3.3)
- **Hardware architecture details**: See [Hardware Architecture](#4)
- **Simulation guides**: See [Simulation and Testing](#5)
- **Development resources**: See [Development Guide](#6)

**Sources**: Documentation structure

---

# Page: License and Citation

# License and Citation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms for the SpAtten project and provides guidelines for citing SpAtten in academic publications. It covers the MIT License terms, copyright information, and the proper BibTeX citation format.

For information about setting up the development environment and build system, see [Build System](#6.1). For general project overview and usage instructions, see [Overview](#1).

---

## License

### MIT License Terms

SpAtten is released under the **MIT License**, one of the most permissive open-source licenses. The complete license text is located in [LICENSE:1-22]().

**Copyright Holder**: MIT HAN Lab  
**Copyright Year**: 2023

### License Coverage

The MIT License applies to all components of the SpAtten system:

```mermaid
graph TB
    LICENSE["LICENSE<br/>(Root Directory)"]
    
    subgraph "Software Components"
        SPATTEN_LLM["spatten_llm/<br/>Python Package"]
        RUN_LLAMA["run_spatten_llama.py<br/>Inference Script"]
        SETUP["setup.py<br/>Package Definition"]
    end
    
    subgraph "Hardware Components"
        HARDWARE_SRC["spatten_hardware/hardware/src/<br/>Scala RTL Sources"]
        CONTROLLER["SpAttenController.scala"]
        TOPK["TopK.scala"]
        MATFETCH["MatrixFetcher.scala"]
        OTHER_HW["Other Hardware Modules"]
    end
    
    subgraph "Simulation Infrastructure"
        TEST_HARNESS["TestSpAtten.scala<br/>Test Framework"]
        DPI["dpi/<br/>C++ DPI Bridge"]
        RAMULATOR["third_party/ramulator2<br/>Memory Simulator"]
    end
    
    subgraph "Supporting Files"
        README["README.md<br/>Documentation"]
        BUILD["build.sbt<br/>Build Configuration"]
        WORKLOADS["workloads/<br/>Example Data"]
    end
    
    LICENSE --> SPATTEN_LLM
    LICENSE --> RUN_LLAMA
    LICENSE --> SETUP
    LICENSE --> HARDWARE_SRC
    LICENSE --> TEST_HARNESS
    LICENSE --> DPI
    LICENSE --> README
    LICENSE --> BUILD
    LICENSE --> WORKLOADS
    
    HARDWARE_SRC --> CONTROLLER
    HARDWARE_SRC --> TOPK
    HARDWARE_SRC --> MATFETCH
    HARDWARE_SRC --> OTHER_HW
    
    style LICENSE fill:#f9f9f9
```

**Diagram: MIT License Coverage Across SpAtten Components**

The license grants the following permissions without restriction:
- **Use**: Run SpAtten for any purpose
- **Modify**: Make changes to the source code
- **Distribute**: Share copies of SpAtten
- **Sublicense**: Include SpAtten in projects with different licenses
- **Sell**: Use SpAtten in commercial applications

**Requirements**: The license requires that the copyright notice and license text ([LICENSE:11-13]()) be included in all copies or substantial portions of the software.

**Sources**: [LICENSE:1-22](), [README.md:1-135]()

---

## Citation

### When to Cite

You should cite SpAtten in academic work when:

| Scenario | Citation Required | Rationale |
|----------|-------------------|-----------|
| Using SpAtten software for LLM inference optimization | Yes | Core algorithmic contribution |
| Comparing against SpAtten's pruning techniques | Yes | Benchmark comparison |
| Building upon SpAtten's hardware architecture | Yes | Architectural innovation |
| Implementing similar sparse attention mechanisms | Yes | Conceptual foundation |
| Mentioning SpAtten in related work | Yes | Attribution |
| Using SpAtten simulation infrastructure only | Recommended | Engineering contribution |

### Primary Citation

The primary citation for SpAtten is the HPCA 2021 paper, documented in [README.md:117-123]():

```bibtex
@article{wang2021spatten,
        title={SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning},
        author={Wang, Hanrui and Zhang, Zhekai and Han, Song},
        journal={HPCA},
        year={2021}
        }
```

**Citation Details**:
- **Title**: SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning
- **Authors**: Hanrui Wang, Zhekai Zhang, Song Han
- **Venue**: HPCA (IEEE International Symposium on High-Performance Computer Architecture)
- **Year**: 2021

### Citation Component Mapping

The following diagram maps specific SpAtten contributions to the citable work:

```mermaid
graph LR
    subgraph "SpAtten Paper Contributions"
        TOKEN_PRUNE["KV Token Pruning<br/>Algorithm"]
        HEAD_PRUNE["Head Pruning<br/>Algorithm"]
        CASCADE["Cascade Pruning<br/>Strategy"]
        PROG_QUANT["Progressive Quantization<br/>MSB-First Approach"]
        TOPK_HW["TopK Hardware Engine<br/>QuickSelect Implementation"]
        PIPELINE["Attention Pipeline<br/>Architecture"]
    end
    
    subgraph "Software Implementation"
        SPATTEN_LLM_PKG["spatten_llm package"]
        ENABLE_FUNC["enable_spatten_llm()"]
        PRUNE_CACHE["KV cache pruning logic"]
    end
    
    subgraph "Hardware Implementation"
        SPATTEN_CTRL["SpAttenController.scala"]
        TOPK_SCALA["TopK.scala"]
        REQUANT["RequantDecision.scala"]
        QUICKSELECT["QuickSelect.scala"]
    end
    
    TOKEN_PRUNE --> ENABLE_FUNC
    TOKEN_PRUNE --> PRUNE_CACHE
    TOKEN_PRUNE --> SPATTEN_CTRL
    
    HEAD_PRUNE --> TOPK_SCALA
    
    CASCADE --> SPATTEN_CTRL
    
    PROG_QUANT --> REQUANT
    
    TOPK_HW --> TOPK_SCALA
    TOPK_HW --> QUICKSELECT
    
    PIPELINE --> SPATTEN_CTRL
    
    style TOKEN_PRUNE fill:#f9f9f9
    style HEAD_PRUNE fill:#f9f9f9
    style CASCADE fill:#f9f9f9
    style PROG_QUANT fill:#f9f9f9
```

**Diagram: Mapping Paper Contributions to Code Components**

### Citation Decision Flow

```mermaid
flowchart TD
    START["Using SpAtten?"]
    
    SOFTWARE{"Using Software<br/>(spatten_llm)?"}
    HARDWARE{"Using Hardware<br/>(RTL Simulation)?"}
    ALGORITHM{"Implementing Similar<br/>Pruning Algorithm?"}
    BENCHMARK{"Benchmarking<br/>Against SpAtten?"}
    
    CITE["✓ Cite SpAtten<br/>HPCA 2021 Paper"]
    
    START --> SOFTWARE
    START --> HARDWARE
    START --> ALGORITHM
    START --> BENCHMARK
    
    SOFTWARE -->|Yes| CITE
    HARDWARE -->|Yes| CITE
    ALGORITHM -->|Yes| CITE
    BENCHMARK -->|Yes| CITE
    
    SOFTWARE -->|No| HARDWARE
    HARDWARE -->|No| ALGORITHM
    ALGORITHM -->|No| BENCHMARK
    BENCHMARK -->|No| END["No Citation Needed"]
    
    style CITE fill:#f9f9f9
```

**Diagram: Citation Decision Flowchart**

**Sources**: [README.md:113-133]()

---

## Additional Resources

### Academic Recognition

SpAtten has received significant academic and industry recognition, as documented in [README.md:13-17]():

| Recognition | Details |
|-------------|---------|
| **DAC 2023 Award** | 1st Place Award at 2023 DAC University Demo (SpAtten-Chip) |
| **MIT Homepage Feature** | Spotlighted on [MIT Homepage](http://mit.edu/spotlight/streamlining-sentence-analysis) |
| **MIT News Coverage** | Featured in [MIT News](https://news.mit.edu/2021/language-learning-efficiency-0210) |

### Paper Access

The SpAtten paper and supplementary materials are available at:

- **ArXiv**: [https://arxiv.org/abs/2012.09852](https://arxiv.org/abs/2012.09852) ([README.md:5]())
- **Project Website**: [https://hanlab.mit.edu/projects/spatten](https://hanlab.mit.edu/projects/spatten) ([README.md:5]())
- **Presentation Slides**: Available via Dropbox link ([README.md:5]())
- **Video Presentation**: Available on [YouTube](https://www.youtube.com/watch?v=Cln8hFxM9Do) ([README.md:5]())

### License File Location

```mermaid
graph LR
    ROOT["Repository Root<br/>mit-han-lab/spatten"]
    LICENSE_FILE["LICENSE<br/>(21 lines)"]
    MIT_TEXT["MIT License Text<br/>Lines 1-21"]
    COPYRIGHT["Copyright Notice<br/>Line 3: MIT HAN Lab 2023"]
    PERMISSIONS["Permissions Grant<br/>Lines 5-10"]
    WARRANTY["Warranty Disclaimer<br/>Lines 15-21"]
    
    ROOT --> LICENSE_FILE
    LICENSE_FILE --> MIT_TEXT
    MIT_TEXT --> COPYRIGHT
    MIT_TEXT --> PERMISSIONS
    MIT_TEXT --> WARRANTY
    
    style LICENSE_FILE fill:#f9f9f9
```

**Diagram: LICENSE File Structure and Content Organization**

**Sources**: [LICENSE:1-22](), [README.md:5]()

---

## Future Citations

The README ([README.md:125-133]()) includes a commented-out citation for a technical report on SpAtten-LLM, which may be published in the future:

```bibtex
@article{wang2021spattenllm,
        title={SpAtten-LLM: Sparse Attention with Token Pruning and Head Pruning in Large Language Models},
        author={Wang, Hanrui and Xiao, Guangxuan and Yang, Shang and Tang, Haotian, and Zhang, Zhekai and Han, Song},
        journal={Technical Report},
        year={2023}
        }
```

This citation is currently **not active** and should not be used. When the technical report is officially published, the README will be updated with the appropriate citation information.

**Sources**: [README.md:125-133]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **License Type** | MIT License |
| **Copyright** | © 2023 MIT HAN Lab |
| **License File** | [LICENSE:1-22]() |
| **Primary Citation** | Wang et al., SpAtten, HPCA 2021 |
| **Citation Format** | BibTeX provided in [README.md:117-123]() |
| **Permissions** | Use, modify, distribute, sublicense, sell |
| **Requirements** | Include copyright notice and license text |
| **Warranty** | None (provided "as is") |

**Sources**: [LICENSE:1-22](), [README.md:113-133]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



This page defines key technical terms, acronyms, and concepts used throughout the SpAtten system. Terms are organized by category for easy reference. For implementation details of specific components, see [Core Components](#4.2). For configuration parameters, see [Configuration System](#6.2).

---

## Hardware Architecture Terms

### Accelerator Components

| Term | Definition | Code References |
|------|------------|----------------|
| **SpAttenController** | Top-level pipeline orchestrator that manages the complete attention computation flow through multiple stages | [SpAttenController.scala:11-790]() |
| **BMR** | Broadcast-Multiply-Reduce. Reusable compute primitive that broadcasts data, performs parallel multiply operations via ALUArray, then hierarchically reduces results via ReductionTree | [BMR.scala:10-112]() |
| **TopK Engine** | Hardware unit for dynamic selection of top-k important tokens/heads using QuickSelect algorithm and prefix sum for compaction | [TopK.scala:7-179]() |
| **MatrixFetcher** | DMA-style data loader that fetches key/value matrices from DRAM with bitwidth conversion and alignment handling | [MatrixFetcher.scala:8-300]() |
| **Buffer** | Multi-bank SRAM storage with configurable read/write ports, using MultiBankRAM for parallel access | [Buffer.scala:6-250]() |
| **BufferManager** | Allocator/deallocator for buffer lines, implementing first-in-first-out allocation strategy to prevent fragmentation | [BufferManager.scala]() |
| **DotProduct** | Compute unit for Q*K attention score computation using BMR primitive | [DotProduct.scala]() |
| **MultiplyValue** | Compute unit for Attention*V weighted sum computation using BMR primitive | [MultiplyValue.scala]() |
| **Softmax** | Normalization unit (currently passthrough in Verilator due to floating-point limitations) | [Softmax.scala:19-22]() |
| **RequantDecision** | Module that checks confidence of MSB-only computation to decide if LSB fetching is needed | [RequantDecision.scala](), [README.md:101]() |

### Pipeline Stages

```mermaid
graph TB
    subgraph "SpAttenController Pipeline Stages"
        S1["StageAllocKeyBuffer<br/>(keybuf_alloc_inst)"]
        S2["StageRequantizeOrRelease<br/>(req_fifo)"]
        S3["StagePrepareWriteKeyBuffer<br/>(buffer_key write_req)"]
        S4["StagePrepareReadKeyBuffer<br/>(buffer_key read_req)"]
        S5["StageDotProduct<br/>(dotproduct_inst)"]
        S6["StageSoftmax<br/>(softmax_inst)"]
        S7["StageRequantDecision<br/>(requant_inst)"]
        S8["StageRequantBuffer<br/>(requant_fifo)"]
        S9["StageRebatch<br/>(part_id counter)"]
        S10["StageTopK<br/>(topk_inst)"]
        S11["StageAllocValBuffer<br/>(valbuf_alloc_inst)"]
        S12["StagePrepareWriteValBuffer<br/>(buffer_val write_req)"]
        S13["StagePrepareReadValBuffer<br/>(buffer_val read_req)"]
        S14["StageMultiplyValue<br/>(multvalue_inst)"]
    end
    
    S1 --> S2
    S2 --> S3
    S2 --> S4
    S2 --> S5
    S2 --> S9
    S7 -->|"requantize_report"| S2
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> S9
    S9 --> S10
    S10 --> S11
    S11 --> S12
    S11 --> S13
    S11 --> S14
```

**Sources:** [SpAttenController.scala:79-785]()

### Memory and Data Movement

| Term | Definition | Code References |
|------|------------|----------------|
| **AXI4** | ARM Advanced eXtensible Interface version 4. Standard bus protocol for high-performance memory-mapped communication | [SpAttenController.scala:15]() uses `Axi4ReadOnly` |
| **AXI4Config** | Configuration object defining AXI4 bus parameters (address width, data width, ID width, etc.) | [SpAttenConfig]() contains `dramBusConfig: Axi4Config` |
| **AXIDataLoader** | DMA engine within MatrixFetcher that issues burst reads on AXI4 bus | [MatrixFetcher.scala]() |
| **MultiBankRAM** | Banked memory structure allowing concurrent access to different banks for high throughput | [Buffer.scala]() |
| **DRAM** | Dynamic Random Access Memory. Off-chip high-capacity memory accessed via AXI4 bus | [README.md:62-89]() |
| **HBM2** | High Bandwidth Memory 2. Stacked DRAM architecture with multiple channels for high bandwidth | [ramulator_config.yaml]() |
| **SRAM** | Static Random Access Memory. On-chip fast memory used for buffers | [sram-stats.txt output]() |

```mermaid
graph LR
    subgraph "Memory Hierarchy"
        DRAM["DRAM / HBM2<br/>(ramulator_config.yaml)"]
        AXI["AXI4 Bus<br/>(Axi4ReadOnly)"]
        LOADER["AXIDataLoader<br/>(MatrixFetcher)"]
        UNALIGN["FIFOUnalignedPop<br/>(alignment handler)"]
        KEYBUF["Key Buffer<br/>(buffer_key)"]
        VALBUF["Value Buffer<br/>(buffer_val)"]
        MULTIBANK["MultiBankRAM<br/>(banked storage)"]
    end
    
    DRAM <-->|"burst reads"| AXI
    AXI --> LOADER
    LOADER --> UNALIGN
    UNALIGN --> KEYBUF
    UNALIGN --> VALBUF
    KEYBUF --> MULTIBANK
    VALBUF --> MULTIBANK
```

**Sources:** [SpAttenController.scala:15](), [MatrixFetcher.scala:8-300](), [Buffer.scala:6-250](), [ramulator_config.yaml:1-30]()

---

## Algorithm and Software Terms

### Attention Mechanism

| Term | Definition | Code References |
|------|------------|----------------|
| **Q, K, V** | Query, Key, Value matrices in attention mechanism. Attention = Softmax(Q*K^T) * V | [SpAttenController.scala:358-363]() computes Q*K, [SpAttenController.scala:767-773]() computes Attention*V |
| **KV Cache** | Cached Key and Value matrices from previous tokens in autoregressive generation, avoiding recomputation | [README.md:11](), [run_spatten_llama.py]() |
| **Attention Score** | Dot product between query and key vectors, representing relevance of each token | [DotProduct.scala]() |
| **Softmax** | Normalization function converting scores to probabilities: exp(x_i) / sum(exp(x_j)) | [Softmax.scala:19-22]() |

### Pruning Strategies

```mermaid
graph TB
    subgraph "SpAtten Pruning Strategies"
        TOKEN["Token Pruning<br/>(KV Cache Pruning)"]
        HEAD["Head Pruning<br/>(Attention Head Selection)"]
        CASCADE["Cascade Pruning<br/>(Combined Strategy)"]
        
        START["start_size<br/>(first N tokens)"]
        IMPORTANT["important_size<br/>(top-K by score)"]
        RECENT["recent_size<br/>(last N tokens)"]
        
        TOPK_HW["TopK Hardware Unit<br/>(topk_inst)"]
        QUICKSEL["QuickSelect Algorithm<br/>(k-th element finder)"]
    end
    
    TOKEN --> START
    TOKEN --> IMPORTANT
    TOKEN --> RECENT
    
    IMPORTANT --> TOPK_HW
    TOPK_HW --> QUICKSEL
    
    CASCADE --> TOKEN
    CASCADE --> HEAD
```

**Sources:** [README.md:11, 21](), [run_spatten_llama.py:15-46](), [TopK.scala:77-179]()

| Term | Definition | Code References |
|------|------------|----------------|
| **Token Pruning** | Selective retention of important tokens in KV cache, discarding low-importance tokens to reduce memory and computation | [README.md:11, 21](), [run_spatten_llama.py:67-85]() |
| **Head Pruning** | Selective computation of only important attention heads, skipping unessential heads | [README.md:11, 21]() |
| **Cascade Pruning** | Combined token and head pruning strategy applied on-the-fly during inference | [README.md:21]() |
| **start_size** | Number of initial tokens to always keep (preserving prompt context) | [run_spatten_llama.py:18]() |
| **important_size** | Number of high-importance tokens to keep based on attention scores | [run_spatten_llama.py:19]() |
| **recent_size** | Number of most recent tokens to always keep (local context) | [run_spatten_llama.py:20]() |
| **key_fetch_num** | Number of key vectors to fetch after pruning (≤ total sequence length) | [SpAttenController.scala:277, 305]() |
| **val_fetch_num** | Number of value vectors to fetch after TopK selection (≤ key_fetch_num) | [SpAttenController.scala:554, 591]() |

### Quantization

| Term | Definition | Code References |
|------|------------|----------------|
| **Progressive Quantization** | Strategy where MSBs are fetched first for computation; if confidence is low, LSBs are fetched and computation is redone | [README.md:21](), [RequantDecision.scala]() |
| **MSB** | Most Significant Bits. Higher-order bits providing coarse approximation | [MatrixFetcher.scala]() uses `high_bits` flag |
| **LSB** | Least Significant Bits. Lower-order bits providing refinement | Fetched when `need_requant` is true |
| **Requantization** | Process of fetching LSBs and recomputing attention when MSB-only computation has insufficient confidence | [SpAttenController.scala:132-175](), [RequantDecision.scala]() |
| **bit_count** | Number of bits used for quantized representation (e.g., 4, 6, 8 bits) | [SpAttenController.scala:35-38]() sets `requantBitCount := 4` |
| **QuantProfile** | Configuration specifying quantization parameters: bit_count, fused_mat, etc. | [SpAttenController.scala:37-39](), used in [SpAttenController.scala:296-298]() |
| **Fused Matrix** | Number of matrices batched together for parallel processing (1, 2, or 4) | [SpAttenController.scala:58, 103]() |
| **thres_requantize** | Confidence threshold below which requantization is triggered | [SpAttenController.scala:390]() |

### Software Implementation

| Term | Definition | Code References |
|------|------------|----------------|
| **spatten_llm** | Python package providing KV cache pruning for Hugging Face Transformers models | [setup.py:5](), [run_spatten_llama.py:11-13]() |
| **enable_spatten_llm** | Function to activate SpAtten optimizations on a Llama model instance | [run_spatten_llama.py:49-85]() |
| **MT-Bench** | Multi-turn benchmark dataset for evaluating chatbot quality | [data/mt_bench.jsonl](), [README.md:17]() |

---

## Tools and Frameworks

### Hardware Design and Simulation

| Term | Definition | Code References |
|------|------------|----------------|
| **SpinalHDL** | Scala-based hardware description language used to generate Verilog/VHDL | [build.sbt:7-12]() dependencies |
| **Verilator** | Open-source tool for compiling Verilog to cycle-accurate C++ simulators | [README.md:62]() requires v4.218 |
| **Ramulator2** | DRAM timing simulator providing realistic memory latency/bandwidth modeling | [README.md:70-78](), [ramulator_config.yaml:1-30]() |
| **DPI** | Design Programming Interface. SystemVerilog mechanism for calling C/C++ from HDL | [DRAMSimDPIDriver.sv:1-36]() |
| **DPI-C** | C-compatible DPI for interfacing Verilator-generated simulation with Ramulator2 | [dpi/Makefile:1-9]() |
| **RTL** | Register Transfer Level. Hardware description at the level of registers and data flow | [README.md:58]() |
| **SBT** | Scala Build Tool. Build system for compiling Scala code | [build.sbt:1-20](), [README.md:65]() |

```mermaid
graph TB
    subgraph "Build and Simulation Tool Chain"
        SCALA["SpinalHDL Scala Source<br/>(*.scala files)"]
        SPINAL["SpinalHDL Compiler<br/>(SpinalHDL library)"]
        VERILOG["Generated Verilog<br/>(*.v files)"]
        VERILATOR["Verilator<br/>(v4.218)"]
        CPP["C++ Simulation Model<br/>(verilated code)"]
        DPIH["DPI Header<br/>(DRAMSimDPIDriver.sv)"]
        DPILIB["DPI Library<br/>(libdramsim_dpi.so)"]
        RAMULATOR["Ramulator2<br/>(DRAM simulator)"]
        SBT["SBT Build System<br/>(build.sbt)"]
        EXEC["Executable Simulation<br/>(run via TestSpAtten)"]
    end
    
    SCALA --> SBT
    SBT --> SPINAL
    SPINAL --> VERILOG
    VERILOG --> VERILATOR
    VERILATOR --> CPP
    DPIH --> DPILIB
    RAMULATOR --> DPILIB
    CPP --> EXEC
    DPILIB --> EXEC
```

**Sources:** [build.sbt:1-20](), [README.md:62-89](), [TestSpAtten.scala:17-200](), [dpi/Makefile:1-9]()

### Python Orchestration

| Term | Definition | Code References |
|------|------------|----------------|
| **run_spatten_hardware.py** | Python script orchestrating hardware simulation build and execution | [run_spatten_hardware.py:5-46](), [README.md:85-89]() |
| **run_spatten_llama.py** | Python script for running Llama chatbot with SpAtten optimizations | [run_spatten_llama.py:11-96](), [README.md:51-55]() |
| **TestSpAtten.scala** | Scala test harness that loads workloads and drives the SpAtten RTL simulation | [TestSpAtten.scala:17-200]() |

---

## Data Structures and Interfaces

### Request/Response Flow

```mermaid
graph LR
    subgraph "SpAtten Data Flow"
        REQ["SpAttenRequest<br/>(io.req)"]
        META["SpAttenRequestMetadata<br/>(addresses, sizes, profiles)"]
        REQEX["RequestEx<br/>(internal extended request)"]
        RESP["SpAttenResponse<br/>(io.resp)"]
        
        QUERY["Query Vector<br/>(req.query)"]
        KEYADDR["Key Base Address<br/>(metadata.key_base_addr)"]
        VALADDR["Value Base Address<br/>(metadata.val_base_addr)"]
        PROFILE_K["Key Profile<br/>(metadata.profile_key)"]
        PROFILE_V["Value Profile<br/>(metadata.profile_val)"]
    end
    
    REQ --> META
    REQ --> QUERY
    META --> KEYADDR
    META --> VALADDR
    META --> PROFILE_K
    META --> PROFILE_V
    REQ --> REQEX
    REQEX --> RESP
```

**Sources:** [SpAttenController.scala:14-18, 66-74]()

| Term | Definition | Code References |
|------|------------|----------------|
| **SpAttenRequest** | Input request containing query vector and metadata for attention computation | [SpAttenController.scala:16]() |
| **SpAttenRequestMetadata** | Metadata specifying base addresses, fetch counts, quantization profiles, thresholds | Used throughout [SpAttenController.scala]() |
| **SpAttenResponse** | Output response containing computed attention results | [SpAttenController.scala:17]() |
| **RequestEx** | Extended request with additional internal context (batch_id, part_id, buffer addresses, handles) | [SpAttenController.scala:66-74]() |
| **Fragment** | SpinalHDL stream wrapper with `last` signal indicating end of transaction | [SpAttenController.scala:16]() uses `Fragment(SpAttenRequest)` |
| **Stream** | SpinalHDL handshaking protocol with valid/ready signals | Used ubiquitously, e.g., [SpAttenController.scala:16-17]() |

### Buffer Management

| Term | Definition | Code References |
|------|------------|----------------|
| **batch_id** | Identifier for grouping related requests through the pipeline, used for buffer tagging | [SpAttenController.scala:53, 96-99]() |
| **part_id** | Partition identifier when fused_mat > 1, indicating which matrix in the batch | [SpAttenController.scala:54, 100-109]() |
| **buf_addr** | Starting address in buffer (line number) for allocated region | [SpAttenController.scala:70, 112-120]() |
| **alloc_handle** | Opaque handle returned by BufferManager for later releasing allocated buffers | [SpAttenController.scala:71, 113, 160]() |
| **ScoreBufferLine** | Data structure holding indexes and count for pruned token selection | [SpAttenController.scala:20-32]() |

---

## Configuration and Parameters

### System Configuration

| Term | Definition | Code References |
|------|------------|----------------|
| **SpAttenConfig** | Implicit master configuration object parameterizing the entire hardware design | [SpAttenController.scala:11-12]() |
| **numBufferLines** | Number of lines in key/value buffers (affects memory capacity) | [SpAttenController.scala:24, 45]() |
| **numMatrixFetcherChannel** | Number of parallel memory channels for fetching matrices | [SpAttenController.scala:15, 21]() |
| **numMultipliers** | Number of parallel multipliers in BMR units | [SpAttenController.scala:56, 183]() |
| **numSoftMaxUnit** | Number of parallel softmax processing units | [SpAttenController.scala:514, 520]() |
| **sizeD** | Dimension of query/key/value vectors (head dimension) | [SpAttenController.scala:56, 83]() |
| **maxNumKey** | Maximum number of keys (sequence length) supported | [SpAttenController.scala:21, 467]() |
| **maxBatchSize** | Maximum batch size for fused matrix processing | [SpAttenController.scala:54]() |
| **maxFusedMatrix** | Maximum number of matrices that can be fused (1, 2, or 4) | [SpAttenController.scala:58, 185-186]() |
| **useDummyTopK** | Configuration flag to use simplified TopK for testing | [SpAttenController.scala:511]() |
| **widthQuantValue** | Bit width of quantized fixed-point values | Used in [SpAttenController.scala:231]() |

### Workload Specification

| Term | Definition | Code References |
|------|------------|----------------|
| **Workload CSV** | CSV file specifying per-layer attention workload parameters | [README.md:67](), [README.md:87]() |
| **summary.txt** | Simulation output file containing performance metrics (cycles, bandwidth) | [README.md:89]() |
| **sram-stats.txt** | Simulation output file with buffer access statistics | File generated by simulation |

---

## Acronyms Quick Reference

| Acronym | Full Form | Category |
|---------|-----------|----------|
| AXI4 | Advanced eXtensible Interface 4 | Hardware |
| BMR | Broadcast-Multiply-Reduce | Hardware |
| DMA | Direct Memory Access | Hardware |
| DPI | Design Programming Interface | Tools |
| DRAM | Dynamic Random Access Memory | Hardware |
| HBM2 | High Bandwidth Memory 2 | Hardware |
| HDL | Hardware Description Language | Tools |
| KV | Key-Value (cache) | Algorithm |
| LSB | Least Significant Bits | Quantization |
| MSB | Most Significant Bits | Quantization |
| Q, K, V | Query, Key, Value | Algorithm |
| RTL | Register Transfer Level | Hardware |
| SBT | Scala Build Tool | Tools |
| SRAM | Static Random Access Memory | Hardware |

---

## Cross-Reference Map

The following diagram maps high-level concepts to their primary implementation locations:

```mermaid
graph TB
    subgraph "Concept to Code Mapping"
        subgraph "Pruning Concepts"
            PC1["Token Pruning"]
            PC2["Head Pruning"]
            PC3["Progressive Quantization"]
        end
        
        subgraph "Hardware Modules"
            HM1["TopK.scala<br/>(TopK engine)"]
            HM2["RequantDecision.scala<br/>(confidence checker)"]
            HM3["MatrixFetcher.scala<br/>(MSB/LSB loader)"]
            HM4["SpAttenController.scala<br/>(pipeline orchestrator)"]
        end
        
        subgraph "Software Modules"
            SM1["run_spatten_llama.py<br/>(software pruning)"]
            SM2["spatten_llm package<br/>(KV cache management)"]
        end
    end
    
    PC1 --> HM1
    PC1 --> SM1
    PC2 --> HM1
    PC2 --> SM1
    PC3 --> HM2
    PC3 --> HM3
    
    HM1 --> HM4
    HM2 --> HM4
    HM3 --> HM4
    
    SM1 --> SM2
```

**Sources:** [README.md:11-21, 96-101](), [TopK.scala:7-179](), [RequantDecision.scala](), [MatrixFetcher.scala:8-300](), [SpAttenController.scala:11-790](), [run_spatten_llama.py:11-96]()

For detailed information on specific components, refer to:
- Hardware pipeline stages: [Pipeline Overview](#4.1)
- Component implementations: [Core Components](#4.2)
- Software API: [API Reference](#3.3)
- Configuration details: [Configuration System](#6.2)