<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 1 Overview · fetched 2026-11-22 -->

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

