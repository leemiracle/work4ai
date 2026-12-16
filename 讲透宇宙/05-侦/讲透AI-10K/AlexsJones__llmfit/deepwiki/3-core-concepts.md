<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODELS.md](MODELS.md)
- [data/hf_models.json](data/hf_models.json)
- [llmfit-core/data/hf_models.json](llmfit-core/data/hf_models.json)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)

</details>



This page explains the fundamental concepts behind llmfit's operation: how it detects hardware capabilities, represents LLM models, analyzes compatibility, and scores recommendations. These concepts form the foundation for understanding how llmfit bridges the gap between hardware specifications and model selection.

For detailed implementation specifics, see [Architecture & Implementation](#5). For user-facing interfaces, see [User Interfaces](#4).

---

## Overview

llmfit operates on three core abstractions that work together to produce hardware-aware model recommendations:

1. **Hardware Abstraction** - System capabilities represented as `SystemSpecs` [[llmfit-core/src/hardware.rs:43-64]()]
2. **Model Representation** - LLM metadata and requirements represented as `LlmModel` [[llmfit-core/src/models.rs:1-125]()]
3. **Fit Analysis** - Compatibility scoring represented as `ModelFit` [[llmfit-core/src/fit.rs:202-211]()]

The tool evaluates every model in its database against detected hardware, producing a multi-dimensional score that reflects quality, speed, memory fit, and context capability.

**Sources:** [llmfit-core/src/hardware.rs:43-64](), [llmfit-core/src/fit.rs:188-211]()

---

## The Recommendation Pipeline

```mermaid
graph TB
    subgraph "Input Layer"
        HW["SystemSpecs::detect()<br/>(hardware.rs)"]
        DB["ModelDatabase::load()<br/>(models.rs)"]
    end
    
    subgraph "Analysis Engine"
        Analyze["ModelFit::analyze()"]
        SelectMode["RunMode Selection<br/>GPU/MoE/CpuOffload/CpuOnly"]
        SelectQuant["best_quant_for_budget()"]
        Score["compute_scores()"]
    end
    
    subgraph "Output Layer"
        MF["ModelFit<br/>struct"]
        Rank["rank_models_by_fit()"]
        Results["Ranked Vec&lt;ModelFit&gt;"]
    end
    
    HW --> Analyze
    DB --> Analyze
    
    Analyze --> SelectMode
    SelectMode --> SelectQuant
    SelectQuant --> Score
    
    Score --> MF
    MF --> Rank
    Rank --> Results
    
    SelectMode -.->|"RunMode enum<br/>fit.rs:180-186"| MF
    Score -.->|"ScoreComponents<br/>fit.rs:190-199"| MF
    MF -.->|"FitLevel enum<br/>fit.rs:170-175"| MF
```

**The Recommendation Pipeline**

The pipeline flows from hardware detection and model loading through analysis to produce ranked recommendations. The `ModelFit::analyze()` function is the central orchestrator that determines execution modes, selects optimal quantization, and computes multi-dimensional scores.

**Sources:** [llmfit-core/src/fit.rs:54-178](), [llmfit-core/src/hardware.rs:67-133]()

---

## Hardware Abstraction

Hardware capabilities are captured in the `SystemSpecs` struct, which provides a normalized view across different platforms and GPU vendors.

### SystemSpecs Structure

```mermaid
classDiagram
    class SystemSpecs {
        +total_ram_gb: f64
        +available_ram_gb: f64
        +total_cpu_cores: usize
        +gpu_name: Option~String~
        +gpu_vram_gb: Option~f64~
        +total_gpu_vram_gb: Option~f64~
        +has_gpu: bool
        +unified_memory: bool
        +backend: GpuBackend
        +gpus: Vec~GpuInfo~
    }
    
    class GpuBackend {
        <<enumeration>>
        Cuda
        Metal
        Rocm
        Vulkan
        Sycl
        CpuArm
        CpuX86
    }
    
    SystemSpecs --> GpuBackend
```

**SystemSpecs Data Structure**

| Field | Purpose |
|-------|---------|
| `total_ram_gb` / `available_ram_gb` | System RAM capacity and currently available memory [[llmfit-core/src/hardware.rs:44-45]()] |
| `total_cpu_cores` | Physical + logical core count for threading estimates [[llmfit-core/src/hardware.rs:46]()] |
| `gpu_name` / `gpu_vram_gb` | Primary GPU identification and dedicated VRAM [[llmfit-core/src/hardware.rs:49-54]()] |
| `total_gpu_vram_gb` | Aggregated VRAM for multi-GPU setups [[llmfit-core/src/hardware.rs:53]()] |
| `unified_memory` | True for Apple Silicon or AMD APUs [[llmfit-core/src/hardware.rs:56]()] |
| `backend` | Acceleration backend for speed estimation constants [[llmfit-core/src/hardware.rs:57]()] |

### Backend Detection

The `GpuBackend` enum determines speed estimation constants used in scoring [[llmfit-core/src/hardware.rs:5-30]()]. Detection happens via platform-specific tools:

- **NVIDIA CUDA** - Detected via `nvidia-smi` parsing or sysfs fallback [[llmfit-core/src/hardware.rs:142-149]()]
- **AMD ROCm/Vulkan** - Detected via `rocm-smi` or sysfs [[llmfit-core/src/hardware.rs:152-157]()]
- **Apple Metal** - Detected for Apple Silicon/macOS architectures [[llmfit-core/src/hardware.rs:110-111]()]
- **Windows WMI** - Fallback for general GPU detection on Windows catching hardware missed by vendor tools [[llmfit-core/src/hardware.rs:160-170]()]

For details, see [Hardware Detection](#3.1).

**Sources:** [llmfit-core/src/hardware.rs:5-30](), [llmfit-core/src/hardware.rs:67-122]()

---

## Model Representation

Models are represented by the `LlmModel` struct, which captures all metadata required for fit analysis and scoring. This data is primarily sourced from a compiled-in model database.

```mermaid
classDiagram
    class LlmModel {
        +name: String
        +provider: String
        +size: String
        +quantization: String
        +min_ram_gb: f64
        +recommended_ram_gb: f64
        +context_length: u32
        +use_case: UseCase
        +is_moe: bool
        +num_experts: Option~u32~
        +active_experts: Option~u32~
        +params_b() f64
        +best_quant_for_budget() Option
        +moe_active_vram_gb() Option~f64~
    }
    
    class ModelDatabase {
        +models: Vec~LlmModel~
        +load() Result~Self~
    }
    
    ModelDatabase o-- LlmModel
```

**Model Data Structures**

### Key Characteristics

- **Schema**: Models include parameters like `parameter_count`, `context_length`, and `architecture` [[llmfit-core/data/hf_models.json:1-28]()].
- **MoE (Mixture-of-Experts) Support**: MoE models have special handling because only a subset of experts is active per token. `llmfit` calculates both total and active parameter memory footprints to determine if expert offloading is viable [[llmfit-core/src/models.rs:175-216]()].
- **Quantization**: Most estimates default to `Q4_K_M` (0.5 bytes per parameter) [[MODELS.md:3]()].

For details, see [Model Database](#3.2).

**Sources:** [llmfit-core/src/models.rs:1-125](), [llmfit-core/data/hf_models.json:1-113](), [MODELS.md:1-102]()

---

## Fit Analysis Engine

The `ModelFit` struct encapsulates the analysis result for a single model on the detected hardware.

### Execution Path Selection

The analysis first determines which execution path (`RunMode`) is viable:

1. **GPU Path** [[llmfit-core/src/fit.rs:181]()] - Model fits in dedicated VRAM.
2. **MoE Offload Path** [[llmfit-core/src/fit.rs:182]()] - Active experts in VRAM, inactive in RAM.
3. **CPU+GPU Offload** [[llmfit-core/src/fit.rs:183]()] - VRAM insufficient, spills to system RAM.
4. **CPU-Only Path** [[llmfit-core/src/fit.rs:184]()] - Entirely in system RAM.
5. **Tensor Parallel** [[llmfit-core/src/fit.rs:185]()] - Distributed across multi-GPU or cluster nodes.

### Memory Fit Scoring

`score_fit()` evaluates memory headroom and classifies the fit level [[llmfit-core/src/fit.rs:212-249]()]:

| FitLevel | Description |
|----------|-------------|
| `Perfect` | Recommended memory met on GPU [[llmfit-core/src/fit.rs:171]()] |
| `Good` | Fits with headroom (GPU tight, or CPU comfortable) [[llmfit-core/src/fit.rs:172]()] |
| `Marginal` | Minimum memory met but tight [[llmfit-core/src/fit.rs:173]()] |
| `TooTight` | Does not fit in available memory [[llmfit-core/src/fit.rs:174]()] |

For details, see [Fit Analysis & Scoring](#3.3).

**Sources:** [llmfit-core/src/fit.rs:170-186](), [llmfit-core/src/fit.rs:212-249]()

---

## Multi-Dimensional Scoring

Models are scored across four dimensions (0-100 each), combined into a weighted composite score [[llmfit-core/src/fit.rs:190-200]()].

### Dimension Definitions

| Dimension | Key Factors |
|-----------|-------------|
| **Quality** | Model family reputation, parameter count, and quantization penalty [[llmfit-core/src/fit.rs:398-464]()] |
| **Speed** | Estimated tokens/sec normalized against target performance [[llmfit-core/src/fit.rs:467-474]()] |
| **Fit** | Memory utilization efficiency (closer to filling without exceeding is better) [[llmfit-core/src/fit.rs:477-495]()] |
| **Context** | Context window capability vs use-case targets [[llmfit-core/src/fit.rs:498-512]()] |

### Use-Case Specific Weighting

The `ScoringWeights` struct defines priorities per use case [[llmfit-core/src/fit.rs:70-90]()]. For example, **Reasoning** weights Quality highest (0.55), while **Chat** gives more weight to Speed (0.35) [[llmfit-core/src/fit.rs:81-86]()].

For details, see [Fit Analysis & Scoring](#3.3).

**Sources:** [llmfit-core/src/fit.rs:70-105](), [llmfit-core/src/fit.rs:377-527]()

---

## Run Modes & Memory Management

`llmfit` manages memory by estimating the footprint of model weights, KV cache, and runtime overhead.

- **KV Cache Sizing**: Uses a default estimation cap of 8,192 tokens to avoid overestimating memory for long-context models [[llmfit-core/src/fit.rs:4-8]()].
- **Efficiency Factors**: TPS and memory estimates are tuned via `CalcConfig`, including an efficiency factor (default 0.55) to account for hardware overhead [[llmfit-core/src/fit.rs:15-46]()].
- **Hardware Planning**: The tool provides `UpgradeDelta` suggestions to help users understand what hardware upgrades (RAM or VRAM) would enable better fit levels for specific models [[llmfit-core/src/plan.rs:81-88]()].

For details, see [Run Modes & Memory Management](#3.4).

**Sources:** [llmfit-core/src/fit.rs:4-67](), [llmfit-core/src/plan.rs:81-130]()

---

