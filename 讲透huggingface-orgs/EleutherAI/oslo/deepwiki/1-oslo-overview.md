<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · page 1 OSLO Overview · fetched 2026-11-18 -->

# OSLO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/todo.md](.github/ISSUE_TEMPLATE/todo.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [LICENSE.apache-2.0](LICENSE.apache-2.0)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [docs/CONCEPTS/parallel_context.html](docs/CONCEPTS/parallel_context.html)
- [docs/CONCEPTS/tensor_model_parallelism.html](docs/CONCEPTS/tensor_model_parallelism.html)
- [docs/TUTORIALS/tensor_model_parallelism.html](docs/TUTORIALS/tensor_model_parallelism.html)
- [docs/_static/pygments.css](docs/_static/pygments.css)
- [docs/genindex.html](docs/genindex.html)
- [docs/index.html](docs/index.html)
- [docs/objects.inv](docs/objects.inv)
- [docs/search.html](docs/search.html)
- [docs/searchindex.js](docs/searchindex.js)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the OSLO (Open Source for Large-scale Optimization) framework, explaining its architecture, core components, and design principles. OSLO is a PyTorch-based framework that provides various GPU optimization technologies for large-scale transformer model training and inference.

For installation instructions and basic setup, see [Getting Started](#1.1). For detailed explanations of fundamental concepts like `ParallelContext` and initialization patterns, see [Core Concepts](#1.2). For specific parallelization technique implementations, see [Parallelization Strategies](#2).

## Framework Purpose and Scope

OSLO enables efficient training and inference of large transformer models through multiple parallelization strategies, performance optimizations, and seamless integration with Hugging Face Transformers. The framework addresses the computational and memory challenges of large-scale modeling by providing:

- **Multi-dimensional parallelization**: 1D, 2D, 2.5D, and 3D tensor parallelism alongside pipeline and data parallelism
- **Memory optimization**: ZeRO optimizer implementation for reduced memory footprint  
- **Performance optimizations**: Fused operations and custom CUDA kernels
- **Framework compatibility**: Drop-in replacement for standard PyTorch training with Transformers integration

**Sources:** [README.md:5-10](), [setup.py:89]()

## System Architecture

OSLO's architecture consists of five primary layers that work together to provide comprehensive large-scale optimization capabilities:

```mermaid
graph TB
    subgraph "Application Layer"
        READY["oslo.ready()"]
        CONFIG["oslo_config.json"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Training Orchestration Layer"
        TRAINER["Trainer"]
        ARGS["TrainingArguments"] 
        CONTEXT["ParallelContext"]
    end
    
    subgraph "Parallelization Strategy Layer"
        TP["TensorParallel"]
        PP["PipelineParallel"] 
        DP["DataParallel"]
        EP["ExpertParallel"]
    end
    
    subgraph "Optimization Layer"
        FUSED["Fused Operations"]
        KERNELS["Custom Kernels (_C module)"]
        OPT["Optimized Optimizers"]
    end
    
    subgraph "Infrastructure Layer"
        MODELS["Enhanced Models"]
        DATA["Data Processing"]
        COMM["Distributed Communication"]
    end
    
    READY --> TRAINER
    CONFIG --> ARGS
    TRAINER --> CONTEXT
    CONTEXT --> TP
    CONTEXT --> PP
    CONTEXT --> DP
    CONTEXT --> EP
    
    TP --> FUSED
    PP --> KERNELS
    DP --> OPT
    
    TRAINER --> MODELS
    TRAINER --> DATA
    CONTEXT --> COMM
    
    style READY fill:#e1f5fe
    style CONTEXT fill:#f3e5f5
    style TRAINER fill:#fff3e0
```

**OSLO System Architecture**: This diagram shows the five-layer architecture where `ParallelContext` serves as the central coordination mechanism, `Trainer` orchestrates the training process, and various parallelization strategies integrate with performance optimizations and infrastructure components.

**Sources:** [README.md:7-9](), [docs/index.html:317-320]()

## Core Component Integration

The framework's core components work together through well-defined interfaces and initialization patterns:

```mermaid
graph LR
    subgraph "Initialization Flow"
        USER_MODEL["User Model"]
        PC_CREATE["ParallelContext.from_torch()"]
        WRAPPER["TensorParallel(model, parallel_context)"]
        READY_CALL["oslo.ready(model, parallel_context)"]
    end
    
    subgraph "Core Components"
        PC["ParallelContext"]
        TP_CLASS["TensorParallel"]
        MAPPING["_TensorParallelMapping"]
        STRATEGIES["Strategy Classes"]
    end
    
    subgraph "Specialized Modules" 
        LINEAR["Parallel Linear Layers"]
        EMBED["Parallel Embeddings"]
        NORM["Parallel LayerNorms"]
    end
    
    USER_MODEL --> PC_CREATE
    PC_CREATE --> PC
    PC --> WRAPPER
    WRAPPER --> TP_CLASS
    TP_CLASS --> MAPPING
    MAPPING --> STRATEGIES
    STRATEGIES --> LINEAR
    STRATEGIES --> EMBED
    STRATEGIES --> NORM
    WRAPPER --> READY_CALL
    
    style PC fill:#e1f5fe
    style TP_CLASS fill:#f3e5f5
    style READY_CALL fill:#fff3e0
```

**Core Component Integration Flow**: This diagram illustrates how user models are transformed through OSLO's initialization process, showing the relationship between `ParallelContext`, parallelization wrappers, and specialized module implementations.

**Sources:** [docs/TUTORIALS/tensor_model_parallelism.html:420-428](), [docs/CONCEPTS/parallel_context.html:317-323]()

## Code Organization and Key Modules

OSLO's codebase is organized into distinct modules that correspond to its architectural layers:

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `oslo.torch` | Core parallelization framework | `ParallelContext`, `ParallelMode` |
| `oslo.torch.nn.parallel` | Parallelization wrappers | `TensorParallel`, `PipelineParallel`, `DataParallel` |
| `oslo.torch.nn.parallel.tensor_parallel` | Tensor parallelism implementations | `_TensorParallel1D`, `_TensorParallel2D`, `_TensorParallel2p5D`, `_TensorParallel3D` |
| `oslo.torch.nn.parallel.pipeline_parallel` | Pipeline parallelism | Model partitioning and communication |
| `oslo.torch.nn.parallel.data_parallel` | Data parallelism | `ZeroRedundancyOptimizer`, gradient synchronization |
| `oslo.transformers` | Enhanced model implementations | `GPT2Model`, `BertModel` with OSLO optimizations |
| `oslo.torch.optim` | Optimized optimizers | `FusedAdam`, `CPUAdam` |
| `oslo.torch.nn.functional` | Fused operations | `fused_gelu`, `fused_layer_norm` |

**Sources:** [setup.py:95-97](), [requirements.txt:10-11]()

## Parallelization Strategy Framework

OSLO implements a unified framework for multiple parallelization strategies through the `ParallelContext` coordination system:

```mermaid
graph TD
    subgraph "Strategy Selection"
        PARALLEL_MODE["ParallelMode Enum"]
        TENSOR_1D["TENSOR_1D"]
        TENSOR_2D["TENSOR_2D"] 
        TENSOR_2P5D["TENSOR_2P5D"]
        TENSOR_3D["TENSOR_3D"]
    end
    
    subgraph "Implementation Classes"
        TP1D["_TensorParallel1D"]
        TP2D["_TensorParallel2D"]
        TP25D["_TensorParallel2p5D"] 
        TP3D["_TensorParallel3D"]
    end
    
    subgraph "Specialized Components"
        COL_LINEAR["ColLinear1D"]
        ROW_LINEAR["RowLinear1D"]
        EMBED_1D["Embedding1D"]
        VOCAB_PARALLEL["VocabParallel"]
        LAYER_NORM_2D["LayerNorm2D"]
    end
    
    TENSOR_1D --> TP1D
    TENSOR_2D --> TP2D
    TENSOR_2P5D --> TP25D
    TENSOR_3D --> TP3D
    
    TP1D --> COL_LINEAR
    TP1D --> ROW_LINEAR
    TP2D --> EMBED_1D
    TP25D --> VOCAB_PARALLEL
    TP3D --> LAYER_NORM_2D
    
    style PARALLEL_MODE fill:#e1f5fe
    style TP1D fill:#f3e5f5
    style TP2D fill:#e8f5e8
```

**Parallelization Strategy Framework**: This diagram shows how different tensor parallelism algorithms are selected through `ParallelMode` enums and implemented via strategy classes that provide specialized neural network components.

**Sources:** [docs/CONCEPTS/tensor_model_parallelism.html:304](), [docs/TUTORIALS/tensor_model_parallelism.html:424]()

## Installation and Dependencies

OSLO is distributed as `oslo-core` on PyPI and has specific system requirements for optimal performance:

**System Requirements:**
- Python >= 3.6
- PyTorch >= 1.11.0  
- CUDA support (recommended)
- Linux or Windows 64-bit

**Key Dependencies:**
- `torch >= 1.11.0` - Core PyTorch framework
- `transformers` - Hugging Face model integration
- `ninja` - Fast C++ compilation
- `pybind11` - Python-C++ bindings for custom kernels
- `datasets` - Data loading utilities

**Installation Command:**
```bash
pip install oslo-core
```

**Sources:** [setup.py:8-11,46-53,80-82](), [requirements.txt:1-12](), [README.md:17-19]()

## Usage Patterns

OSLO follows a consistent initialization pattern across all parallelization strategies:

1. **Context Creation**: Initialize `ParallelContext` with desired parallelization configuration
2. **Model Wrapping**: Apply parallelization wrapper (`TensorParallel`, `PipelineParallel`, etc.) 
3. **Readiness Call**: Execute `oslo.ready()` to finalize setup and device placement
4. **Training/Inference**: Use the parallelized model with standard PyTorch patterns

This pattern enables drop-in replacement of standard PyTorch training loops while providing sophisticated parallelization capabilities underneath.

**Sources:** [docs/TUTORIALS/tensor_model_parallelism.html:390-428](), [docs/CONCEPTS/parallel_context.html:309-323]()

---

