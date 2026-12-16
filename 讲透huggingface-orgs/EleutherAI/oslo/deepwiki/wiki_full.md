# Page: OSLO Overview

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

# Page: Getting Started

# Getting Started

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
- [docs/source/CONCEPTS/tensor_model_parallelism.md](docs/source/CONCEPTS/tensor_model_parallelism.md)
- [docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg](docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg)
- [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md](docs/source/CONCEPTS/tp/1d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2d_image/2d.png](docs/source/CONCEPTS/tp/2d_image/2d.png)
- [docs/source/CONCEPTS/tp/2d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2p5d_image/2p5d.png](docs/source/CONCEPTS/tp/2p5d_image/2p5d.png)
- [docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg](docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg)
- [docs/source/CONCEPTS/tp/3d_parallel_algorithm.md](docs/source/CONCEPTS/tp/3d_parallel_algorithm.md)
- [docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png](docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png)
- [docs/source/TUTORIALS/tensor_model_parallelism.md](docs/source/TUTORIALS/tensor_model_parallelism.md)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides installation instructions and basic setup guidance for the OSLO framework. It covers the essential concepts and patterns needed to begin using OSLO for distributed deep learning optimization. For detailed information about specific parallelization strategies, see [Parallelization Strategies](#2). For comprehensive training configuration, see [Training Framework](#3).

## Purpose and Prerequisites

OSLO (Open Source for Large-scale Optimization) is a PyTorch-based framework that provides GPU optimization technologies for large-scale model training, including multi-dimensional tensor parallelism, pipeline parallelism, and fused operations. The framework maintains compatibility with Hugging Face Transformers models.

### System Requirements

**Python Environment:**
- Python >= 3.6
- PyTorch >= 1.11.0 
- CUDA-capable GPU(s) recommended

**Key Dependencies:**
- `transformers` - Hugging Face model compatibility
- `torch >= 1.11.0` - Core PyTorch framework
- `ninja` - Compilation toolchain for custom kernels
- `pybind11` - C++/Python binding support

Sources: [setup.py:8-11](), [setup.py:46-53](), [requirements.txt:1-12]()

## Installation

### Standard Installation

Install OSLO using pip with the core package name:

```bash
pip install oslo-core
```

### CentOS Installation

For CentOS systems, additional compiler setup may be required:

```bash
# sh gcc_install.sh
pip install oslo-core
```

**Note:** The PyPI package name is `oslo-core`, not `oslo`. The import name remains `oslo`.

Sources: [README.md:14-25](), [setup.py:87]()

## Core Architecture Overview

The following diagram shows OSLO's main components and their relationships:

### OSLO Framework Components

```mermaid
graph TB
    subgraph "User Interface"
        PC["ParallelContext"]
        TParallel["TensorParallel"]
        Ready["oslo.ready()"]
    end
    
    subgraph "Parallelization Strategies"
        TP1D["ParallelMode.TENSOR_1D"]
        TP2D["ParallelMode.TENSOR_2D"] 
        TP25D["ParallelMode.TENSOR_2P5D"]
        TP3D["ParallelMode.TENSOR_3D"]
    end
    
    subgraph "Distributed Infrastructure"
        Launch["torchrun/srun"]
        ProcessGroups["Process Groups"]
        Communication["Collective Ops"]
    end
    
    subgraph "Model Integration"
        HFModels["AutoModelForCausalLM"]
        Optimizers["torch.optim"]
        SaveLoad["save_pretrained()"]
    end
    
    PC --> TParallel
    TParallel --> Ready
    PC --> TP1D
    PC --> TP2D
    PC --> TP25D
    PC --> TP3D
    
    Launch --> ProcessGroups
    ProcessGroups --> Communication
    Communication --> PC
    
    HFModels --> TParallel
    TParallel --> SaveLoad
    Optimizers --> Ready
```

Sources: [docs/source/TUTORIALS/tensor_model_parallelism.md:87-104](), [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md:13-30]()

## Basic Setup Workflow

The standard OSLO initialization follows a consistent pattern across all parallelization strategies:

### OSLO Initialization Pattern

```mermaid
graph TD
    ModelLoad["model = AutoModelForCausalLM.from_pretrained()"]
    CreatePC["parallel_context = ParallelContext.from_torch()"]
    WrapModel["model = TensorParallel(model, parallel_context)"]
    Initialize["oslo.ready(model, parallel_context)"]
    
    ModelLoad --> CreatePC
    CreatePC --> WrapModel
    WrapModel --> Initialize
    
    subgraph "Required Parameters"
        DPSIZE["data_parallel_size"]
        PPSIZE["pipeline_parallel_size"] 
        TPSIZE["tensor_parallel_size"]
        TPMODE["tensor_parallel_mode"]
    end
    
    CreatePC --> DPSIZE
    CreatePC --> PPSIZE
    CreatePC --> TPSIZE
    CreatePC --> TPMODE
```

Sources: [docs/source/TUTORIALS/tensor_model_parallelism.md:64-104](), [docs/source/TUTORIALS/tensor_model_parallelism.md:156-175]()

## First Example: Basic Tensor Parallelism

This example demonstrates the minimal setup required for tensor parallel inference using OSLO:

### Prerequisites
- Launch with distributed runner: `torchrun --nproc_per_node=4 script.py`
- Model must be loaded on CPU initially (not CUDA)

### Code Implementation

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import oslo
from oslo import ParallelContext, ParallelMode
from oslo.torch.nn.parallel import TensorParallel

# Step 1: Load model on CPU
model = AutoModelForCausalLM.from_pretrained("gpt2")
tokenizer = AutoTokenizer.from_pretrained("gpt2")

# Step 2: Configure parallelization context
tp_size = 4
parallel_context = ParallelContext.from_torch(
    data_parallel_size=1,
    pipeline_parallel_size=1,
    tensor_parallel_size=tp_size,
    tensor_parallel_mode=ParallelMode.TENSOR_1D,
    tensor_parallel_depth=1,
)

# Step 3: Apply tensor parallelism
model = TensorParallel(model, parallel_context)
oslo.ready(model, parallel_context)

# Step 4: Use model normally
text = "I don't want a lot for Christmas. There is just one thing"
tokens = tokenizer(text, return_tensors="pt").to("cuda")
output = model.generate(**tokens, num_beams=3)
print(tokenizer.decode(output[0]))
```

### Key Configuration Parameters

| Parameter | Description | Constraints |
|-----------|-------------|-------------|
| `tensor_parallel_size` | Number of GPUs for tensor parallelism | Must be power of 2, ≤ total GPUs |
| `tensor_parallel_mode` | Parallelization algorithm | TENSOR_1D, TENSOR_2D, TENSOR_2P5D, TENSOR_3D |
| `tensor_parallel_depth` | Additional dimension for 2.5D | Must be 1 except for TENSOR_2P5D |
| `data_parallel_size` | Number of data parallel replicas | Typically 1 when using tensor parallelism |
| `pipeline_parallel_size` | Pipeline parallel stages | Must be 1 for tensor parallelism only |

Sources: [docs/source/TUTORIALS/tensor_model_parallelism.md:57-127](), [docs/source/TUTORIALS/tensor_model_parallelism.md:72-86]()

## Distributed Launcher Requirements

OSLO requires distributed execution even for single-node setups. Use one of these launchers:

### PyTorch Distributed (Recommended)
```bash
torchrun --nproc_per_node=4 your_script.py
```

### Slurm Integration
```bash
srun --num_gpus=4 your_script.py
```

### Multi-node Setup
```bash
# Node 1
torchrun --nnodes=2 --node_rank=0 --nproc_per_node=4 \
         --master_addr=NODE_ADDRESS --master_port=PORT your_script.py

# Node 2  
torchrun --nnodes=2 --node_rank=1 --nproc_per_node=4 \
         --master_addr=NODE_ADDRESS --master_port=PORT your_script.py
```

Sources: [docs/source/TUTORIALS/tensor_model_parallelism.md:28-48](), [docs/source/TUTORIALS/tensor_model_parallelism.md:236-278]()

## Model Saving and Loading

OSLO provides enhanced model persistence with distributed-aware checkpointing:

```python
# Save parallelized model
model.save_pretrained(save_directory="./parallel_ckpt")

# Save merged (single-file) checkpoint
model.save_pretrained(
    save_directory="./parallel_ckpt",
    merge_checkpoints=True
)
```

The framework automatically handles rank-specific checkpoint naming (`pytorch_model_tp_${TP_RANK}_pp_${PP_RANK}_ep_${EP_RANK}.bin`) and merging across distributed processes.

Sources: [docs/source/TUTORIALS/tensor_model_parallelism.md:212-234]()

## Next Steps

After completing basic setup:

1. **Advanced Parallelization**: Explore multi-dimensional tensor parallelism strategies in [Tensor Parallelism](#2.1)
2. **Training Setup**: Learn about distributed training configuration in [Training Framework](#3)  
3. **Performance Optimization**: Review fused operations and custom kernels in [Performance Optimizations](#5)
4. **Model Support**: Check optimized model implementations in [Model Implementations](#4)

Sources: [docs/source/CONCEPTS/tensor_model_parallelism.md:7-11](), [docs/source/TUTORIALS/tensor_model_parallelism.md:106-111]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [oslo/torch/distributed/nn/_p2p.py](oslo/torch/distributed/nn/_p2p.py)
- [oslo/torch/distributed/parallel_context.py](oslo/torch/distributed/parallel_context.py)
- [oslo/torch/nn/parallel/pipeline_parallel/__init__.py](oslo/torch/nn/parallel/pipeline_parallel/__init__.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_comm.py](oslo/torch/nn/parallel/pipeline_parallel/_comm.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_job.py](oslo/torch/nn/parallel/pipeline_parallel/_job.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py](oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_sync.py](oslo/torch/nn/parallel/pipeline_parallel/_sync.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_types.py](oslo/torch/nn/parallel/pipeline_parallel/_types.py)
- [oslo/torch/nn/parallel/utils.py](oslo/torch/nn/parallel/utils.py)
- [tests_deprecated/torch/nn/parallel/pipeline_parallel/test_pp4.py](tests_deprecated/torch/nn/parallel/pipeline_parallel/test_pp4.py)

</details>



This document explains the fundamental concepts and architecture of the OSLO framework. It covers the core components that enable distributed training and the patterns used throughout the codebase. For specific parallelization algorithms, see [Tensor Parallelism](#2.1), [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4). For practical usage examples, see the tutorials starting at [Getting Started](#1.1).

## OSLO Framework Architecture

OSLO is built around a unified architecture that coordinates multiple parallelization strategies through a central coordination mechanism. The framework provides a consistent API for applying various optimization techniques to transformer models.

### Core Architecture Overview

```mermaid
graph TB
    subgraph "Core Coordination"
        PC["ParallelContext<br/>oslo.torch.distributed.parallel_context"]
        PM["ParallelMode<br/>oslo.torch.distributed.parallel_mode"]
    end
    
    subgraph "Model Integration"
        OR["oslo.ready()<br/>Initialization Function"]
        PF["parallelize()<br/>oslo.torch.nn.parallel.utils"]
        OPW["OsloParallelWrapper<br/>Base Wrapper Class"]
    end
    
    subgraph "Parallelization Wrappers"
        TP["TensorParallel<br/>oslo.torch.nn.parallel.tensor_parallel"]
        PP["PipelineParallel<br/>oslo.torch.nn.parallel.pipeline_parallel"] 
        DP["DataParallel<br/>oslo.torch.nn.parallel.data_parallel"]
        EP["ExpertParallel<br/>oslo.torch.nn.parallel.expert_parallel"]
    end
    
    subgraph "Process Group Management"
        TPG["TensorParallelGroupInitializer"]
        PPG["PipelineParallelGroupInitializer"]
        DPG["DataParallelGroupInitializer"]
        EPG["ExpertParallelGroupInitializer"]
    end
    
    PC --> PM
    PC --> TPG
    PC --> PPG  
    PC --> DPG
    PC --> EPG
    
    OR --> PC
    OR --> PF
    PF --> OPW
    
    OPW --> TP
    OPW --> PP
    OPW --> DP
    OPW --> EP
    
    TP --> PC
    PP --> PC
    DP --> PC
    EP --> PC
```

Sources: [oslo/torch/distributed/parallel_context.py:53-159](), [oslo/torch/nn/parallel/utils.py:12-23](), [oslo/torch/distributed/parallel_mode.py]()

## ParallelContext: Central Coordination

The `ParallelContext` class serves as the central coordination mechanism for all distributed operations in OSLO. It manages process groups, ranks, and communication patterns across different parallelization strategies.

### ParallelContext Responsibilities

```mermaid
graph TD
    subgraph "ParallelContext Initialization"
        PC["ParallelContext"]
        FT["from_torch()"]
        FS["from_slurm()"] 
        FO["from_openmpi()"]
    end
    
    subgraph "Process Group Management"
        IGD["init_global_dist()"]
        IPG["init_parallel_groups()"]
        RD["_register_dist()"]
    end
    
    subgraph "Rank and Group Operations"
        GLR["get_local_rank()"]
        GWS["get_world_size()"]
        GG["get_group()"]
        GRIG["get_ranks_in_group()"]
    end
    
    subgraph "Parallel Mode Support"
        GLOBAL["ParallelMode.GLOBAL"]
        TENSOR["ParallelMode.TENSOR"]
        PIPELINE["ParallelMode.PIPELINE"]
        DATA["ParallelMode.DATA"]
        EXPERT["ParallelMode.EXPERT"]
    end
    
    FT --> PC
    FS --> PC
    FO --> PC
    
    PC --> IGD
    IGD --> IPG
    IPG --> RD
    
    PC --> GLR
    PC --> GWS
    PC --> GG
    PC --> GRIG
    
    GLR --> GLOBAL
    GLR --> TENSOR
    GLR --> PIPELINE
    GLR --> DATA
    GLR --> EXPERT
```

Sources: [oslo/torch/distributed/parallel_context.py:183-245](), [oslo/torch/distributed/parallel_context.py:505-553](), [oslo/torch/distributed/parallel_context.py:850-899]()

### Key ParallelContext Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_local_rank(parallel_mode)` | Get rank within a parallel group | `int` |
| `get_world_size(parallel_mode)` | Get total processes in a parallel group | `int` |
| `get_group(parallel_mode)` | Get process group for communication | `dist.ProcessGroup` |
| `get_ranks_in_group(parallel_mode)` | Get all ranks in a parallel group | `List[int]` |
| `is_first_rank(parallel_mode)` | Check if current rank is first in group | `bool` |
| `is_last_rank(parallel_mode)` | Check if current rank is last in group | `bool` |

Sources: [oslo/torch/distributed/parallel_context.py:538-680]()

## Parallelization Modes

OSLO supports multiple parallelization strategies that can be combined. Each mode is represented by the `ParallelMode` enum and has associated process groups managed by `ParallelContext`.

### Available Parallel Modes

```mermaid
graph LR
    subgraph "Parallel Modes"
        GLOBAL["GLOBAL<br/>All processes"]
        DATA["DATA<br/>Data parallel groups"]
        TENSOR["TENSOR<br/>Tensor parallel groups"]
        TENSOR_1D["TENSOR_1D<br/>1D tensor parallel"]
        TENSOR_2D["TENSOR_2D<br/>2D tensor parallel"]
        TENSOR_2P5D["TENSOR_2P5D<br/>2.5D tensor parallel"]
        TENSOR_3D["TENSOR_3D<br/>3D tensor parallel"]
        PIPELINE["PIPELINE<br/>Pipeline parallel groups"]
        EXPERT["EXPERT<br/>Expert parallel groups"]
        SEQUENCE["SEQUENCE<br/>Sequence parallel groups"]
    end
    
    subgraph "Group Initializers"
        TPGI["TensorParallelGroupInitializer"]
        TP1DGI["TensorParallel1DGroupInitializer"]
        TP2DGI["TensorParallel2DGroupInitializer"]
        TP2P5DGI["TensorParallel2p5DGroupInitializer"]
        TP3DGI["TensorParallel3DGroupInitializer"]
    end
    
    TENSOR --> TPGI
    TENSOR_1D --> TP1DGI
    TENSOR_2D --> TP2DGI
    TENSOR_2P5D --> TP2P5DGI
    TENSOR_3D --> TP3DGI
```

Sources: [oslo/torch/distributed/parallel_context.py:44-50](), [oslo/torch/distributed/parallel_context.py:874-891]()

## Model Parallelization Pattern

OSLO follows a consistent pattern for applying parallelization to models through wrapper classes and the `oslo.ready()` initialization function.

### Model Wrapping and Initialization Flow

```mermaid
graph TD
    subgraph "User Model"
        UM["User Model<br/>(e.g., GPT2LMHeadModel)"]
    end
    
    subgraph "Wrapper Application"
        TPW["TensorParallel(model, parallel_context)"]
        PPW["PipelineParallel(model, parallel_context)"] 
        DPW["DataParallel(model, parallel_context)"]
    end
    
    subgraph "Wrapper Storage"
        OW["model.oslo_wrappers<br/>{ParallelMode: wrapper}"]
        PP_ATTR["parallelism_priority<br/>Ordering attribute"]
    end
    
    subgraph "Initialization"
        OR["oslo.ready(model, parallel_context)"]
        PFN["parallelize()"]
        SPW["Sort wrappers by priority"]
        APW["Apply wrapper.parallelize()"]
    end
    
    subgraph "Parameter Attribution"
        PA["parameter.oslo_parallel<br/>{ParallelMode: rank}"]
        D2D["Device assignment"]
    end
    
    UM --> TPW
    UM --> PPW
    UM --> DPW
    
    TPW --> OW
    PPW --> OW  
    DPW --> OW
    
    TPW --> PP_ATTR
    PPW --> PP_ATTR
    DPW --> PP_ATTR
    
    OR --> PFN
    PFN --> SPW
    SPW --> APW
    APW --> PA
    PA --> D2D
```

Sources: [oslo/torch/nn/parallel/utils.py:59-86](), [oslo/torch/nn/parallel/utils.py:118-131]()

### Parameter and Buffer Attribution

When models are parallelized, OSLO assigns metadata to parameters and buffers to track their parallel assignments:

```python
# Each parameter gets oslo_parallel attribute
parameter.oslo_parallel = {
    ParallelMode.TENSOR: tensor_rank,
    ParallelMode.PIPELINE: pipeline_rank,
    # ... other modes
}
```

The `parallelize()` function uses this information to assign parameters to the correct devices based on the parallel context's rank mapping.

Sources: [oslo/torch/nn/parallel/utils.py:73-86]()

## Wrapper Priority System

OSLO uses a priority system to ensure parallelization strategies are applied in the correct order. Each wrapper has a `parallelism_priority` attribute that determines the application sequence.

### Priority-Based Application

| Wrapper Type | Typical Priority | Purpose |
|--------------|------------------|---------|
| `PipelineParallel` | Highest | Must be applied first for inter-device communication |
| `TensorParallel` | High | Applied after pipeline partitioning |
| `DataParallel` | Medium | Applied after model partitioning |
| `ExpertParallel` | Low | Applied to specific expert layers |

The `parallelize()` function sorts wrappers by priority before applying them sequentially.

Sources: [oslo/torch/nn/parallel/utils.py:60-71]()

## Initialization Requirements

OSLO requires specific initialization patterns to work correctly:

1. **ParallelContext Creation**: Must be created using one of the factory methods (`from_torch()`, `from_slurm()`, `from_openmpi()`)
2. **Model on CPU**: Models must be on CPU before applying parallelization wrappers
3. **Wrapper Application**: Parallel wrappers must be applied before calling `oslo.ready()`
4. **oslo.ready() Call**: Must be called to finalize parallelization and move parameters to devices

This pattern ensures proper process group initialization and parameter distribution across devices.

Sources: [oslo/torch/distributed/parallel_context.py:183-315](), [oslo/torch/nn/parallel/utils.py:59-101]()

---

# Page: Parallelization Strategies

# Parallelization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/__init__.py](oslo/torch/nn/parallel/__init__.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



This document provides a comprehensive overview of the parallelization strategies available in OSLO for distributed deep learning. OSLO supports four main parallelization approaches that can be combined to efficiently train large-scale models across multiple devices and nodes.

For detailed implementation guides of specific strategies, see [Tensor Parallelism](#2.1), [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4). For information about the training framework that orchestrates these strategies, see [Training Framework](#3).

## Parallelization Strategy Overview

OSLO provides four fundamental parallelization strategies that can be combined for optimal performance across different model architectures and hardware configurations.

```mermaid
graph TB
    subgraph "OSLO Parallelization Strategies"
        TP["TensorParallel()<br/>Model Layer Distribution"]
        PP["PipelineParallel()<br/>Sequential Layer Distribution"] 
        DP["DataParallel()<br/>Batch Distribution"]
        EP["ExpertParallel()<br/>MoE Distribution"]
    end
    
    subgraph "Core Infrastructure"
        PC["ParallelContext<br/>Process Group Management"]
        PM["ParallelMode<br/>Coordination Modes"]
    end
    
    subgraph "Specialized Modules"
        LINEAR["Linear Variants<br/>ColLinear1D, RowLinear1D, Linear2D, etc."]
        EMB["Embedding Variants<br/>Embedding1D, VocabParallelEmbedding1D, etc."]
        LN["LayerNorm Variants<br/>LayerNorm1D, LayerNorm2D, etc."]
    end
    
    TP --> PC
    PP --> PC
    DP --> PC
    EP --> PC
    
    PC --> PM
    
    TP --> LINEAR
    TP --> EMB
    TP --> LN
    
    style TP fill:#f9f9f9
    style PP fill:#f9f9f9
    style DP fill:#f9f9f9
    style EP fill:#f9f9f9
```

**Sources:** [oslo/torch/nn/parallel/__init__.py:1-4](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-62]()

## Tensor Parallelism Architecture

Tensor parallelism is OSLO's most sophisticated parallelization strategy, offering four different algorithms with increasing complexity and performance characteristics.

```mermaid
graph TD
    subgraph "Public API"
        READY["oslo.ready()<br/>Model Initialization"]
        TP_FUNC["TensorParallel(module, parallel_context)<br/>Public Function"]
    end
    
    subgraph "Internal Coordination"
        TP_INTERNAL["_TensorParallel<br/>Internal Wrapper Class"]
        MAPPING["_TensorParallelMapping<br/>Model-specific Rules"]
    end
    
    subgraph "Algorithm Implementations"
        TP1D["_TensorParallel1D<br/>Megatron-style Parallelism"]
        TP2D["_TensorParallel2D<br/>SUMMA Algorithm"]
        TP25D["_TensorParallel2p5D<br/>Enhanced SUMMA"]
        TP3D["_TensorParallel3D<br/>Cubic Algorithm"]
    end
    
    subgraph "Specialized Layer Types"
        COL["ColLinear1D<br/>Column-wise Linear"]
        ROW["RowLinear1D<br/>Row-wise Linear"]
        LIN2D["Linear2D<br/>2D Matrix Distribution"]
        EMB1D["Embedding1D<br/>Embedding Parallelism"]
        VOCAB["VocabParallelEmbedding1D<br/>Vocabulary Parallelism"]
    end
    
    READY --> TP_FUNC
    TP_FUNC --> TP_INTERNAL
    TP_INTERNAL --> MAPPING
    
    TP_INTERNAL --> TP1D
    TP_INTERNAL --> TP2D
    TP_INTERNAL --> TP25D
    TP_INTERNAL --> TP3D
    
    TP1D --> COL
    TP1D --> ROW
    TP2D --> LIN2D
    TP1D --> EMB1D
    TP1D --> VOCAB
    
    style TP_FUNC fill:#e1f5fe
    style TP_INTERNAL fill:#f3e5f5
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:65-89](), [oslo/torch/nn/modules/linear.py:38-161](), [oslo/torch/nn/modules/embedding.py:30-136]()

## Model Architecture Mapping System

OSLO uses a sophisticated mapping system to automatically apply parallelization strategies to different transformer architectures. The mapping system identifies which layers should use which parallelization patterns.

```mermaid
graph LR
    subgraph "Model Classes"
        BERT["BertPreTrainedModel"]
        GPT2["GPT2PreTrainedModel"] 
        T5["T5PreTrainedModel"]
        BART["BartPreTrainedModel"]
    end
    
    subgraph "Mapping Rules"
        COL_MAP["Column()<br/>query, key, value, ffn"]
        ROW_MAP["Row()<br/>attention.dense, ffn_output"]
        OTHER_MAP["Other()<br/>position_embeddings, token_type_embeddings"]
        HEAD_MAP["Head()<br/>lm_head, classifier, qa_outputs"]
        UPDATE_MAP["Update()<br/>num_attention_heads, all_head_size"]
    end
    
    subgraph "Applied Modules"
        COL_LINEAR["ColLinear1D<br/>Parallel Column Operations"]
        ROW_LINEAR["RowLinear1D<br/>Parallel Row Operations"]
        EMBEDDINGS["Embedding1D / VocabParallelEmbedding1D<br/>Distributed Embeddings"]
        CLASSIFIER["Linear2D / Linear3D<br/>Parallel Classification Heads"]
    end
    
    BERT --> COL_MAP
    GPT2 --> COL_MAP
    T5 --> COL_MAP
    BART --> COL_MAP
    
    COL_MAP --> COL_LINEAR
    ROW_MAP --> ROW_LINEAR
    OTHER_MAP --> EMBEDDINGS
    HEAD_MAP --> CLASSIFIER
    
    style COL_MAP fill:#fff3e0
    style ROW_MAP fill:#e8f5e8
    style OTHER_MAP fill:#f3e5f5
    style HEAD_MAP fill:#e1f5fe
```

**Sources:** [oslo/transformers/mapping_utils.py:85-243](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:134-214]()

## Parallelization Strategy Comparison

The following table summarizes the key characteristics of each parallelization strategy:

| Strategy | Distribution Target | Communication Pattern | Memory Efficiency | Computation Efficiency |
|----------|-------------------|---------------------|------------------|----------------------|
| **Tensor Parallelism 1D** | Model weights across features | All-reduce, All-gather | High | High |
| **Tensor Parallelism 2D** | Model weights in 2D grid | SUMMA algorithm | Very High | Very High |
| **Tensor Parallelism 2.5D** | Model weights in tesseract | Enhanced SUMMA | Very High | Very High |
| **Tensor Parallelism 3D** | Model weights in 3D cube | Cubic algorithms | Highest | Highest |
| **Pipeline Parallelism** | Model layers across devices | Point-to-point | Medium | Medium |
| **Data Parallelism** | Input batches across devices | All-reduce gradients | Low | High |
| **Expert Parallelism** | Expert modules in MoE | All-to-all routing | High | High |

## Tensor Parallelism Dimensional Scaling

Each tensor parallelism variant requires specific divisibility constraints and offers different scaling characteristics:

```mermaid
graph TD
    subgraph "1D Tensor Parallelism"
        TP1D_IN["in_features % world_size == 0"]
        TP1D_OUT["out_features % world_size == 0"]
        TP1D_SCALE["Linear scaling with devices"]
    end
    
    subgraph "2D Tensor Parallelism" 
        TP2D_IN["in_features % summa_dim == 0"]
        TP2D_OUT["out_features % summa_dim^2 == 0"]
        TP2D_SCALE["Quadratic scaling potential"]
    end
    
    subgraph "2.5D Tensor Parallelism"
        TP25D_IN["in_features % tesseract_dim == 0"]
        TP25D_OUT["out_features % tesseract_dim == 0"]
        TP25D_SCALE["Enhanced 2D with depth"]
    end
    
    subgraph "3D Tensor Parallelism"
        TP3D_IN["in_features % cubic_dim == 0"]
        TP3D_OUT["out_features % cubic_dim^2 == 0"]
        TP3D_SCALE["Cubic scaling potential"]
    end
    
    subgraph "Parallel Context Modes"
        TENSOR_1D["ParallelMode.TENSOR_1D"]
        TENSOR_2D_ROW["ParallelMode.TENSOR_2D_ROW"]
        TENSOR_2D_COL["ParallelMode.TENSOR_2D_COL"]
        TENSOR_2P5D_ROW["ParallelMode.TENSOR_2P5D_ROW"]
        TENSOR_2P5D_COL["ParallelMode.TENSOR_2P5D_COL"]
        TENSOR_2P5D_DEP["ParallelMode.TENSOR_2P5D_DEP"]
        TENSOR_3D_INPUT["ParallelMode.TENSOR_3D_INPUT"]
        TENSOR_3D_WEIGHT["ParallelMode.TENSOR_3D_WEIGHT"]
        TENSOR_3D_OUTPUT["ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    TP1D_SCALE --> TENSOR_1D
    TP2D_SCALE --> TENSOR_2D_ROW
    TP2D_SCALE --> TENSOR_2D_COL
    TP25D_SCALE --> TENSOR_2P5D_ROW
    TP25D_SCALE --> TENSOR_2P5D_COL
    TP25D_SCALE --> TENSOR_2P5D_DEP
    TP3D_SCALE --> TENSOR_3D_INPUT
    TP3D_SCALE --> TENSOR_3D_WEIGHT
    TP3D_SCALE --> TENSOR_3D_OUTPUT
```

**Sources:** [oslo/torch/nn/modules/linear.py:53-56](), [oslo/torch/nn/modules/linear.py:180-185](), [oslo/torch/nn/modules/linear.py:325-330](), [oslo/torch/nn/modules/linear.py:469-474]()

## Layer Implementation Strategy

OSLO implements parallelization through specialized layer variants that replace standard PyTorch modules. Each parallelization strategy provides optimized implementations for core neural network operations:

```mermaid
graph TB
    subgraph "Standard PyTorch Modules"
        STD_LINEAR["nn.Linear"]
        STD_EMB["nn.Embedding"]
        STD_LN["nn.LayerNorm"]
    end
    
    subgraph "1D Parallel Modules"
        COL1D["ColLinear1D<br/>gather_output=True/False"]
        ROW1D["RowLinear1D<br/>parallel_input=True/False"]
        EMB1D["Embedding1D<br/>gather_output=True"]
        VOCAB1D["VocabParallelEmbedding1D<br/>vocab_range splitting"]
        LN1D["LayerNorm1D<br/>partitioned_dim=normalized_shape"]
    end
    
    subgraph "Multi-Dimensional Modules"
        LIN2D["Linear2D<br/>summa_dim partitioning"]
        LIN25D["Linear2p5D<br/>tesseract_dim partitioning"]
        LIN3D["Linear3D<br/>cubic_dim partitioning"]
        EMB2D["Embedding2D<br/>summa_dim^2 partitioning"]
        LN2D["LayerNorm2D<br/>all_reduce statistics"]
    end
    
    subgraph "Communication Operations"
        GATHER["gather_tensor_1d()"]
        REDUCE["reduce_tensor_1d()"]
        BROADCAST["broadcast_tensor_1d()"]
        SCATTER["scatter_tensor_1d()"]
        MATMUL2D["Matmul_ABT_2D.apply()"]
        MATMUL25D["Matmul_ABT_2p5D.apply()"]
    end
    
    STD_LINEAR --> COL1D
    STD_LINEAR --> ROW1D
    STD_LINEAR --> LIN2D
    
    STD_EMB --> EMB1D
    STD_EMB --> VOCAB1D
    STD_EMB --> EMB2D
    
    STD_LN --> LN1D
    STD_LN --> LN2D
    
    COL1D --> GATHER
    ROW1D --> REDUCE
    ROW1D --> SCATTER
    LIN2D --> MATMUL2D
    LIN25D --> MATMUL25D
    
    style COL1D fill:#fff3e0
    style ROW1D fill:#e8f5e8
    style VOCAB1D fill:#f3e5f5
```

**Sources:** [oslo/torch/nn/modules/linear.py:38-161](), [oslo/torch/nn/modules/embedding.py:30-136](), [oslo/torch/nn/modules/layer_norm.py:73-91](), [oslo/torch/nn/modules/layer_norm.py:93-199]()

## Expert Parallelism Integration

Expert parallelism specifically targets Mixture-of-Experts (MoE) models by distributing expert modules across devices and implementing efficient token routing mechanisms:

```mermaid
graph LR
    subgraph "Model Architecture Support"
        BERT_EP["Bert: ffn → ffn_output"]
        GPT2_EP["GPT2: mlp.c_fc → mlp.c_proj"] 
        T5_EP["T5: DenseReluDense.wi → DenseReluDense.wo"]
        BART_EP["Bart: fc1 → fc2"]
    end
    
    subgraph "Expert Parallel Mapping"
        FRONT["Front()<br/>Expert input layers"]
        BEHIND["Behind()<br/>Expert output layers"]
    end
    
    subgraph "Token Routing System"
        GATE["TopKGate<br/>Token → Expert routing"]
        A2A["AllToAll<br/>Token distribution"]
        EXPERTS["Expert Modules<br/>Distributed computation"]
    end
    
    BERT_EP --> FRONT
    GPT2_EP --> FRONT
    T5_EP --> FRONT
    BART_EP --> FRONT
    
    FRONT --> GATE
    BEHIND --> A2A
    GATE --> EXPERTS
    A2A --> EXPERTS
    
    style FRONT fill:#fff3e0
    style BEHIND fill:#e8f5e8
    style GATE fill:#f3e5f5
```

**Sources:** [oslo/transformers/mapping_utils.py:246-327]()

This parallelization strategy architecture enables OSLO to efficiently scale transformer models across diverse hardware configurations while maintaining compatibility with popular model architectures from Hugging Face Transformers.

---

# Page: Tensor Parallelism

# Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/CONCEPTS/tensor_model_parallelism.md](docs/source/CONCEPTS/tensor_model_parallelism.md)
- [docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg](docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg)
- [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md](docs/source/CONCEPTS/tp/1d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2d_image/2d.png](docs/source/CONCEPTS/tp/2d_image/2d.png)
- [docs/source/CONCEPTS/tp/2d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2p5d_image/2p5d.png](docs/source/CONCEPTS/tp/2p5d_image/2p5d.png)
- [docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg](docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg)
- [docs/source/CONCEPTS/tp/3d_parallel_algorithm.md](docs/source/CONCEPTS/tp/3d_parallel_algorithm.md)
- [docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png](docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png)
- [docs/source/TUTORIALS/tensor_model_parallelism.md](docs/source/TUTORIALS/tensor_model_parallelism.md)
- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



Tensor parallelism is the primary parallelization strategy in OSLO, enabling the training of large neural networks by partitioning model parameters across multiple devices. This document covers the tensor parallelism implementation, including the four supported algorithms (1D, 2D, 2.5D, and 3D), specialized module implementations, and the mapping system that determines layer parallelization.

For information about other parallelization strategies, see [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4). For detailed algorithmic concepts, see [Tensor Parallelism Concepts](#2.1.1).

## Architecture Overview

OSLO's tensor parallelism system is built around a central wrapper that applies different parallelization algorithms to neural network modules. The system automatically handles model transformation, parameter distribution, and communication primitives.

```mermaid
graph TB
    subgraph "Public Interface"
        TensorParallel["TensorParallel()"]
        oslo_ready["oslo.ready()"]
    end
    
    subgraph "Core Engine"
        _TensorParallel["_TensorParallel"]
        _TensorParallelMapping["_TensorParallelMapping"]
    end
    
    subgraph "Algorithm Implementations"
        _TensorParallel1D["_TensorParallel1D"]
        _TensorParallel2D["_TensorParallel2D"]
        _TensorParallel2p5D["_TensorParallel2p5D"]
        _TensorParallel3D["_TensorParallel3D"]
    end
    
    subgraph "Specialized Modules"
        ColLinear1D["ColLinear1D"]
        RowLinear1D["RowLinear1D"]
        Linear2D["Linear2D"]
        Embedding1D["Embedding1D"]
        LayerNorm1D["LayerNorm1D"]
    end
    
    TensorParallel --> _TensorParallel
    oslo_ready --> _TensorParallel
    _TensorParallel --> _TensorParallelMapping
    _TensorParallel --> _TensorParallel1D
    _TensorParallel --> _TensorParallel2D
    _TensorParallel --> _TensorParallel2p5D
    _TensorParallel --> _TensorParallel3D
    
    _TensorParallel1D --> ColLinear1D
    _TensorParallel1D --> RowLinear1D
    _TensorParallel1D --> Embedding1D
    _TensorParallel1D --> LayerNorm1D
    _TensorParallel2D --> Linear2D
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:1-237](), [oslo/transformers/mapping_utils.py:1-328]()

## Parallelization Process

The tensor parallelization process involves several key steps: model analysis, vocabulary resizing, parameter transformation, and module replacement.

```mermaid
graph TD
    model["Original Model"] --> TensorParallel_func["TensorParallel(model, parallel_context)"]
    TensorParallel_func --> add_wrapper["add_wrapper()"]
    add_wrapper --> _TensorParallel_init["_TensorParallel.__init__()"]
    
    oslo_ready_call["oslo.ready()"] --> parallelize["parallelize()"]
    parallelize --> resize_vocab["_resize_vocab_size()"]
    resize_vocab --> resize_classes["_resize_num_classes()"]
    resize_classes --> select_algorithm["Select Algorithm Based on parallel_context.tensor_parallel_mode"]
    
    select_algorithm --> tensor_1d["TENSOR_1D → _TensorParallel1D"]
    select_algorithm --> tensor_2d["TENSOR_2D → _TensorParallel2D"]
    select_algorithm --> tensor_2p5d["TENSOR_2P5D → _TensorParallel2p5D"]
    select_algorithm --> tensor_3d["TENSOR_3D → _TensorParallel3D"]
    
    tensor_1d --> module_transform["Module Transformation"]
    tensor_2d --> module_transform
    tensor_2p5d --> module_transform
    tensor_3d --> module_transform
    
    module_transform --> parallel_model["Parallelized Model"]
```

The main entry point `TensorParallel` function creates a wrapper around the model, while `oslo.ready()` triggers the actual parallelization process. The system automatically determines divisibility requirements and resizes vocabularies as needed.

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-63](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:219-237]()

## Algorithm Selection and Configuration

OSLO supports four tensor parallelism algorithms, each with different computational and communication characteristics:

| Algorithm | Parallel Mode | Requirements | Memory Distribution |
|-----------|---------------|--------------|-------------------|
| 1D | `ParallelMode.TENSOR_1D` | `tp_size` power of 2 | Row/Column splits |
| 2D | `ParallelMode.TENSOR_2D` | `tp_size` perfect square | 2D grid distribution |
| 2.5D | `ParallelMode.TENSOR_2P5D` | `tp_size % tp_depth == 0` | Enhanced 2D with depth |
| 3D | `ParallelMode.TENSOR_3D` | `tp_size` perfect cube | 3D cubic distribution |

The algorithm selection determines divisibility requirements through the `get_divisible_by` function:

```mermaid
graph LR
    parallel_context["ParallelContext"] --> get_divisible_by["get_divisible_by()"]
    get_divisible_by --> tensor_1d_req["TENSOR_1D: world_size"]
    get_divisible_by --> tensor_2d_req["TENSOR_2D: world_size²"]
    get_divisible_by --> tensor_2p5d_req["TENSOR_2P5D: tesseract_dim"]
    get_divisible_by --> tensor_3d_req["TENSOR_3D: cubic_dim²"]
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:33-48](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:223-234]()

## Specialized Module Implementations

Each tensor parallelism algorithm requires specialized implementations of core neural network modules. The system replaces standard PyTorch modules with these parallel variants.

### Linear Layer Variants

```mermaid
graph TB
    subgraph "1D Linear Layers"
        ColLinear1D_impl["ColLinear1D<br/>Column-wise split<br/>out_features // world_size"]
        RowLinear1D_impl["RowLinear1D<br/>Row-wise split<br/>in_features // world_size"]
    end
    
    subgraph "2D Linear Layers"
        Linear2D_impl["Linear2D<br/>2D grid split<br/>SUMMA algorithm"]
    end
    
    subgraph "2.5D Linear Layers"
        Linear2p5D_impl["Linear2p5D<br/>Enhanced SUMMA<br/>Tesseract distribution"]
    end
    
    subgraph "3D Linear Layers"
        Linear3D_impl["Linear3D<br/>Cubic split<br/>3D matrix multiplication"]
    end
    
    subgraph "Communication Operations"
        gather_tensor_1d["gather_tensor_1d()"]
        reduce_tensor_1d["reduce_tensor_1d()"]
        Matmul_ABT_2D["Matmul_ABT_2D.apply()"]
        Matmul_ABT_2p5D["Matmul_ABT_2p5D.apply()"]
        Matmul_ABT_3D["Matmul_ABT_3D.apply()"]
    end
    
    ColLinear1D_impl --> gather_tensor_1d
    RowLinear1D_impl --> reduce_tensor_1d
    Linear2D_impl --> Matmul_ABT_2D
    Linear2p5D_impl --> Matmul_ABT_2p5D
    Linear3D_impl --> Matmul_ABT_3D
```

**Key Implementation Details:**

- **ColLinear1D**: Splits output features, broadcasts input, optionally gathers output
- **RowLinear1D**: Splits input features, scatters input if needed, reduces output
- **Linear2D**: Uses SUMMA algorithm with specialized 2D matrix multiplication
- **Linear2p5D**: Enhanced SUMMA with tesseract dimension for reduced communication
- **Linear3D**: Cubic algorithm with 3D parameter distribution

**Sources:** [oslo/torch/nn/modules/linear.py:38-161](), [oslo/torch/nn/modules/linear.py:163-305](), [oslo/torch/nn/modules/linear.py:308-450](), [oslo/torch/nn/modules/linear.py:453-535]()

### Embedding Layer Variants

The embedding implementations handle both standard embeddings and vocabulary-parallel embeddings:

| Implementation | Purpose | Distribution Strategy |
|----------------|---------|----------------------|
| `Embedding1D` | Standard embedding | Embedding dimension split |
| `VocabParallelEmbedding1D` | Vocab parallel | Vocabulary size split |
| `Embedding2D` | 2D embedding | 2D grid distribution |
| `VocabParallelEmbedding2D` | 2D vocab parallel | Vocab + embedding split |

**Sources:** [oslo/torch/nn/modules/embedding.py:30-136](), [oslo/torch/nn/modules/embedding.py:138-256]()

### Layer Normalization Variants

Layer normalization requires special handling for distributed statistics computation:

```mermaid
graph LR
    input["Input Tensor"] --> compute_stats["Compute Local Statistics"]
    compute_stats --> all_reduce["All-Reduce Statistics"]
    all_reduce --> normalize["Normalize with Global Stats"]
    normalize --> apply_params["Apply Weight/Bias"]
    apply_params --> output["Output Tensor"]
    
    subgraph "Variants"
        LayerNorm1D_var["LayerNorm1D"]
        LayerNorm2D_var["LayerNorm2D"]
        LayerNorm2p5D_var["LayerNorm2p5D"]
        LayerNorm3D_var["LayerNorm3D"]
    end
```

**Sources:** [oslo/torch/nn/modules/layer_norm.py:73-91](), [oslo/torch/nn/modules/layer_norm.py:93-199](), [oslo/torch/nn/modules/layer_norm.py:202-319](), [oslo/torch/nn/modules/layer_norm.py:322-361]()

## Model Mapping System

The `_TensorParallelMapping` class determines which layers in transformer models should be parallelized and how. It contains predefined mappings for popular model architectures.

```mermaid
graph TD
    subgraph "Mapping Types"
        Column_map["Column()<br/>Column-parallel layers<br/>query, key, value, ffn"]
        Row_map["Row()<br/>Row-parallel layers<br/>attention.dense, ffn_output"]
        Other_map["Other()<br/>Special layers<br/>embeddings, position_embeddings"]
        Head_map["Head()<br/>Output heads<br/>lm_head, classifier"]
        Update_map["Update()<br/>Config updates<br/>num_attention_heads"]
    end
    
    subgraph "Model Support"
        GPT2_mapping["GPT2: c_attn, c_fc, c_proj"]
        BERT_mapping["BERT: query, key, value, intermediate.dense"]
        T5_mapping["T5: q, k, v, DenseReluDense.wi"]
        Custom_mapping["Custom Models: User-defined"]
    end
    
    _TensorParallelMapping --> Column_map
    _TensorParallelMapping --> Row_map
    _TensorParallelMapping --> Other_map
    _TensorParallelMapping --> Head_map
    _TensorParallelMapping --> Update_map
    
    Column_map --> GPT2_mapping
    Column_map --> BERT_mapping
    Column_map --> T5_mapping
    Row_map --> GPT2_mapping
    Row_map --> BERT_mapping
    Row_map --> T5_mapping
```

**Key Mapping Examples:**
- **GPT2**: `c_attn` (combined QKV) as column-parallel, `c_proj` as row-parallel
- **BERT**: `query`, `key`, `value` as column-parallel, `output.dense` as row-parallel
- **T5**: `q`, `k`, `v`, `DenseReluDense.wi` as column-parallel, `o`, `DenseReluDense.wo` as row-parallel

**Sources:** [oslo/transformers/mapping_utils.py:85-243]()

## Vocabulary and Classification Head Resizing

The system automatically handles vocabulary size adjustments to ensure compatibility with parallelization requirements:

```mermaid
graph TD
    original_vocab["Original Vocabulary Size"] --> check_divisible["Check Divisibility"]
    check_divisible --> needs_padding{"Needs Padding?"}
    needs_padding -->|Yes| add_padding["Add Zero Padding"]
    needs_padding -->|No| no_change["No Change"]
    add_padding --> update_embeddings["Update Embedding Weights"]
    update_embeddings --> set_orig_size["Set orig_num_classes"]
    no_change --> set_orig_size
    set_orig_size --> resize_heads["Resize Classification Heads"]
```

The `_resize_vocab_size` and `_resize_num_classes` methods ensure that vocabulary sizes and output dimensions are compatible with the chosen parallelization algorithm.

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:98-131](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:133-214]()

## Usage Pattern

The typical usage follows this pattern:

1. **Create Model**: Instantiate model in CPU memory
2. **Define ParallelContext**: Specify tensor parallel configuration
3. **Apply TensorParallel**: Wrap model with tensor parallel wrapper
4. **Initialize**: Call `oslo.ready()` to trigger parallelization

```python
# Example usage pattern (not executable)
model = AutoModelForCausalLM.from_pretrained("gpt2")
parallel_context = ParallelContext.from_torch(
    tensor_parallel_size=4,
    tensor_parallel_mode=ParallelMode.TENSOR_1D
)
model = TensorParallel(model, parallel_context)
oslo.ready(model, parallel_context)
```

The system handles all module replacements, parameter redistribution, and communication setup automatically based on the specified algorithm and model architecture.

**Sources:** [docs/source/TUTORIALS/tensor_model_parallelism.md:87-104]()

---

# Page: Tensor Parallelism Concepts

# Tensor Parallelism Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/CONCEPTS/tensor_model_parallelism.md](docs/source/CONCEPTS/tensor_model_parallelism.md)
- [docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg](docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg)
- [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md](docs/source/CONCEPTS/tp/1d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2d_image/2d.png](docs/source/CONCEPTS/tp/2d_image/2d.png)
- [docs/source/CONCEPTS/tp/2d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2p5d_image/2p5d.png](docs/source/CONCEPTS/tp/2p5d_image/2p5d.png)
- [docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg](docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg)
- [docs/source/CONCEPTS/tp/3d_parallel_algorithm.md](docs/source/CONCEPTS/tp/3d_parallel_algorithm.md)
- [docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png](docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png)
- [docs/source/TUTORIALS/tensor_model_parallelism.md](docs/source/TUTORIALS/tensor_model_parallelism.md)
- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



This document explains the theoretical foundations and algorithmic approaches behind OSLO's tensor parallelism system. It covers the four parallelization strategies (1D, 2D, 2.5D, and 3D) and their core concepts. For implementation details and usage examples, see [1D Tensor Parallelism](#2.1.2) and [Multi-Dimensional Tensor Parallelism](#2.1.3).

## Overview

Tensor parallelism is a model parallelization technique that partitions neural network parameters (weights and biases) across multiple devices to enable training of models that exceed single-device memory capacity. Unlike data parallelism which replicates the entire model, tensor parallelism splits individual tensors across devices, allowing each device to handle only a portion of the computation.

OSLO implements four distinct tensor parallelism algorithms, each with different trade-offs between memory efficiency, communication overhead, and computational complexity.

## Core Architecture

The tensor parallelism system in OSLO is built around a hierarchical architecture that abstracts different parallelization strategies behind a unified interface.

```mermaid
graph TB
    subgraph "Public API"
        TP["TensorParallel()"]
        READY["oslo.ready()"]
    end
    
    subgraph "Core Engine"
        _TP["_TensorParallel"]
        MAPPING["_TensorParallelMapping"]
    end
    
    subgraph "Algorithm Implementations"
        TP1D["_TensorParallel1D"]
        TP2D["_TensorParallel2D"] 
        TP25D["_TensorParallel2p5D"]
        TP3D["_TensorParallel3D"]
    end
    
    subgraph "Specialized Modules"
        LINEAR["Linear Modules<br/>ColLinear1D, RowLinear1D<br/>Linear2D, Linear2p5D, Linear3D"]
        EMBED["Embedding Modules<br/>Embedding1D, VocabParallelEmbedding1D<br/>Embedding2D, Embedding2p5D, Embedding3D"]
        NORM["LayerNorm Modules<br/>LayerNorm1D, LayerNorm2D<br/>LayerNorm2p5D, LayerNorm3D"]
    end
    
    TP --> _TP
    READY --> _TP
    _TP --> MAPPING
    _TP --> TP1D
    _TP --> TP2D
    _TP --> TP25D
    _TP --> TP3D
    
    TP1D --> LINEAR
    TP2D --> LINEAR
    TP25D --> LINEAR
    TP3D --> LINEAR
    
    TP1D --> EMBED
    TP2D --> EMBED
    TP25D --> EMBED
    TP3D --> EMBED
    
    TP1D --> NORM
    TP2D --> NORM
    TP25D --> NORM
    TP3D --> NORM
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-237](), [oslo/transformers/mapping_utils.py:85-243]()

## Parallelization Algorithms

### 1D Tensor Parallelism (Megatron-style)

1D tensor parallelism splits tensors along a single dimension, typically partitioning weight matrices either by rows or columns. This approach is conceptually simple but can lead to high memory usage for activations since they are not partitioned.

```mermaid
graph LR
    subgraph "Column Parallel"
        INPUT1["Input X"] --> COL1["Weight A1"]
        INPUT1 --> COL2["Weight A2"] 
        COL1 --> OUT1["Output Y1"]
        COL2 --> OUT2["Output Y2"]
        OUT1 --> GATHER1["All-Gather"]
        OUT2 --> GATHER1
        GATHER1 --> FINAL1["Final Output"]
    end
    
    subgraph "Row Parallel"
        INPUT2["Input X1<br/>Input X2"] --> ROW1["Weight B1"]
        INPUT2 --> ROW2["Weight B2"]
        ROW1 --> PARTIAL1["Partial Y1"]
        ROW2 --> PARTIAL2["Partial Y2"]
        PARTIAL1 --> REDUCE["All-Reduce"]
        PARTIAL2 --> REDUCE
        REDUCE --> FINAL2["Final Output"]
    end
```

**Key characteristics:**
- **Memory:** Parameters split, activations replicated
- **Communication:** All-gather for column parallel, all-reduce for row parallel
- **Complexity:** O(1) for parameter splitting

**Sources:** [oslo/torch/nn/modules/linear.py:38-161](), [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md:1-30]()

### 2D Tensor Parallelism (SUMMA Algorithm)

2D tensor parallelism uses the SUMMA (Scalable Universal Matrix Multiplication Algorithm) to partition both input and weight matrices into a 2D grid. This reduces memory usage compared to 1D by also partitioning activations.

```mermaid
graph TB
    subgraph "2D SUMMA Decomposition"
        INPUT["Input Matrix X"] --> X11["X11"]
        INPUT --> X12["X12"]
        INPUT --> X21["X21"]
        INPUT --> X22["X22"]
        
        WEIGHT["Weight Matrix A"] --> A11["A11"]
        WEIGHT --> A12["A12"]
        WEIGHT --> A21["A21"]
        WEIGHT --> A22["A22"]
        
        X11 --> PROC00["Process (0,0)"]
        A11 --> PROC00
        X12 --> PROC01["Process (0,1)"]
        A12 --> PROC01
        X21 --> PROC10["Process (1,0)"]
        A21 --> PROC10
        X22 --> PROC11["Process (1,1)"]
        A22 --> PROC11
        
        PROC00 --> Y11["Y11"]
        PROC01 --> Y12["Y12"]
        PROC10 --> Y21["Y21"]
        PROC11 --> Y22["Y22"]
    end
```

**Key characteristics:**
- **Memory:** Both parameters and activations partitioned in 2D
- **Communication:** Row and column broadcasts in alternating steps
- **Complexity:** Requires square number of devices (4, 9, 16, ...)

**Sources:** [oslo/torch/nn/modules/linear.py:163-306](), [docs/source/CONCEPTS/tp/2d_parallel_algorithm.md:1-31]()

### 2.5D Tensor Parallelism (Enhanced SUMMA)

2.5D tensor parallelism extends the 2D approach by adding a third dimension (depth) to reduce communication overhead. It uses multiple 2D processor grids stacked in the depth dimension.

```mermaid
graph TB
    subgraph "2.5D Tesseract Decomposition"
        LAYER1["2D Grid Layer 1<br/>(depth=0)"]
        LAYER2["2D Grid Layer 2<br/>(depth=1)"]
        
        subgraph "Layer 1 Processes"
            P1_00["(0,0,0)"]
            P1_01["(0,1,0)"]
            P1_10["(1,0,0)"]
            P1_11["(1,1,0)"]
        end
        
        subgraph "Layer 2 Processes" 
            P2_00["(0,0,1)"]
            P2_01["(0,1,1)"]
            P2_10["(1,0,1)"]
            P2_11["(1,1,1)"]
        end
        
        LAYER1 --> P1_00
        LAYER1 --> P1_01
        LAYER1 --> P1_10
        LAYER1 --> P1_11
        
        LAYER2 --> P2_00
        LAYER2 --> P2_01
        LAYER2 --> P2_10
        LAYER2 --> P2_11
        
        P1_00 -.-> P2_00
        P1_01 -.-> P2_01
        P1_10 -.-> P2_10
        P1_11 -.-> P2_11
    end
```

**Key characteristics:**
- **Memory:** Further memory reduction through depth dimension
- **Communication:** Reduced through replication across depth
- **Complexity:** tesseract_dim × tesseract_dim × depth devices required

**Sources:** [oslo/torch/nn/modules/linear.py:308-451](), [docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md:1-32]()

### 3D Tensor Parallelism (Cubic Algorithm)

3D tensor parallelism partitions the computation across three dimensions (input, weight, output), creating a cubic processor arrangement for maximum parallelization.

```mermaid
graph TB
    subgraph "3D Cubic Decomposition"
        INPUT_DIM["Input Dimension"]
        WEIGHT_DIM["Weight Dimension"] 
        OUTPUT_DIM["Output Dimension"]
        
        CUBE["3D Processor Cube<br/>cubic_dim³ processes"]
        
        INPUT_DIM --> CUBE
        WEIGHT_DIM --> CUBE
        OUTPUT_DIM --> CUBE
        
        subgraph "Process Coordinates"
            P000["(i=0,w=0,o=0)"]
            P001["(i=0,w=0,o=1)"]
            P010["(i=0,w=1,o=0)"]
            P100["(i=1,w=0,o=0)"]
            PIJK["(i,w,o)"]
        end
        
        CUBE --> P000
        CUBE --> P001
        CUBE --> P010
        CUBE --> P100
        CUBE --> PIJK
    end
```

**Key characteristics:**
- **Memory:** Maximum memory distribution across all dimensions
- **Communication:** Complex 3D communication patterns
- **Complexity:** Requires cubic number of devices (8, 27, 64, ...)

**Sources:** [oslo/torch/nn/modules/linear.py:453-536](), [docs/source/CONCEPTS/tp/3d_parallel_algorithm.md:1-30]()

## Implementation Components

### Core Module Types

OSLO provides specialized implementations of fundamental neural network modules for each parallelization strategy:

| Module Type | 1D Variants | 2D Variants | 2.5D Variants | 3D Variants |
|-------------|-------------|-------------|---------------|-------------|
| **Linear** | `ColLinear1D`<br/>`RowLinear1D` | `Linear2D` | `Linear2p5D` | `Linear3D` |
| **Embedding** | `Embedding1D`<br/>`VocabParallelEmbedding1D` | `Embedding2D`<br/>`VocabParallelEmbedding2D` | `Embedding2p5D`<br/>`VocabParallelEmbedding2p5D` | `Embedding3D`<br/>`VocabParallelEmbedding3D` |
| **LayerNorm** | `LayerNorm1D` | `LayerNorm2D` | `LayerNorm2p5D` | `LayerNorm3D` |

**Sources:** [oslo/torch/nn/modules/linear.py:1-536](), [oslo/torch/nn/modules/embedding.py:1-507](), [oslo/torch/nn/modules/layer_norm.py:1-622]()

### Model Mapping System

The `_TensorParallelMapping` class defines how different transformer models should be parallelized by specifying which layers use which parallelization patterns:

```mermaid
graph LR
    subgraph "Mapping Categories"
        COLUMN["Column Parallel<br/>query, key, value<br/>c_attn, c_fc"]
        ROW["Row Parallel<br/>attention.dense<br/>c_proj, fc2"]
        OTHER["Other Parallel<br/>position_embeddings<br/>token_type_embeddings"]
        HEAD["Head Parallel<br/>lm_head, classifier<br/>qa_outputs"]
        UPDATE["Update Attributes<br/>num_attention_heads<br/>embed_dim"]
    end
    
    subgraph "Model Examples"
        GPT2["GPT2<br/>c_attn (combined QKV)<br/>c_fc, c_proj"]
        BERT["BERT<br/>query, key, value<br/>intermediate.dense"]
        T5["T5<br/>q, k, v<br/>DenseReluDense.wi"]
    end
    
    COLUMN --> GPT2
    ROW --> GPT2
    COLUMN --> BERT
    ROW --> BERT
    COLUMN --> T5
    ROW --> T5
```

**Sources:** [oslo/transformers/mapping_utils.py:85-243]()

## Algorithm Comparison

| Algorithm | Memory Efficiency | Communication Overhead | Device Requirements | Best Use Case |
|-----------|------------------|------------------------|-------------------|---------------|
| **1D** | Moderate (params only) | Low | Any power of 2 | Simple deployment, fewer devices |
| **2D** | High (params + activations) | Medium | Perfect squares (4, 9, 16...) | Balanced memory/communication |
| **2.5D** | Very High | Low | tesseract_dim × depth | Large models, many devices |
| **3D** | Maximum | High | Perfect cubes (8, 27, 64...) | Extremely large models |

**Communication Patterns:**
- **1D**: All-gather and all-reduce operations
- **2D**: Row and column broadcasts  
- **2.5D**: Reduced communication through depth replication
- **3D**: Complex 3D all-gather and broadcast patterns

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:33-48](), [docs/source/CONCEPTS/tensor_model_parallelism.md:1-21]()

---

# Page: 1D Tensor Parallelism

# 1D Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py](oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py)
- [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/__init__.py](oslo/torch/nn/parallel/tensor_parallel/__init__.py)
- [oslo/torch/nn/parallel/tensor_parallel/mapping.py](oslo/torch/nn/parallel/tensor_parallel/mapping.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



This document covers OSLO's implementation of 1D tensor parallelism, a parallelization strategy that distributes model parameters across multiple processes along a single dimension. This approach, also known as Megatron-style parallelism, splits linear layers, embeddings, and layer normalization operations to enable training of large models that exceed single-device memory capacity.

For broader tensor parallelism concepts including 2D, 2.5D, and 3D approaches, see [Multi-Dimensional Tensor Parallelism](#2.1.3). For information about other parallelization strategies, see [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4).

## Overview

1D tensor parallelism divides model parameters along either the input dimension (row parallelism) or output dimension (column parallelism). Each process holds a slice of the original tensor and performs local computations, with communication operations coordinating between processes to maintain mathematical equivalence to the unpartitioned model.

The strategy supports several key model components:
- **Linear layers**: Split as column-parallel or row-parallel based on usage patterns
- **Embeddings**: Split either along embedding dimension or vocabulary dimension  
- **Layer normalization**: Coordinated statistics computation across processes
- **Model heads**: Special handling for output layers with vocabulary parallelism

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54]()

## Architecture Overview

The 1D tensor parallelism system consists of several key components that work together to distribute and coordinate model computation:

```mermaid
graph TD
    subgraph "User Interface"
        TP["TensorParallel()"]
        READY["oslo.ready()"]
    end
    
    subgraph "1D Implementation"
        TP1D["_TensorParallel1D"]
        MAPPING["TensorParallelMapping"]
    end
    
    subgraph "Parallel Modules"
        COL["ColLinear1D"]
        ROW["RowLinear1D"] 
        EMB1D["Embedding1D"]
        VOCAB["VocabParallelEmbedding1D"]
        LN1D["LayerNorm1D"]
    end
    
    subgraph "Communication Operations"
        BROADCAST["broadcast_tensor_1d"]
        REDUCE["reduce_tensor_1d"]
        GATHER["gather_tensor_1d"]
        SCATTER["scatter_tensor_1d"]
    end
    
    TP --> TP1D
    READY --> TP1D
    TP1D --> MAPPING
    
    TP1D --> COL
    TP1D --> ROW
    TP1D --> EMB1D
    TP1D --> VOCAB
    TP1D --> LN1D
    
    COL --> BROADCAST
    COL --> GATHER
    ROW --> SCATTER
    ROW --> REDUCE
    EMB1D --> GATHER
    VOCAB --> REDUCE
```

Sources: [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-62](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54]()

## Core Components

### _TensorParallel1D Wrapper

The `_TensorParallel1D` class serves as the main orchestrator for 1D tensor parallelism. It analyzes the input model using mapping information and replaces standard PyTorch modules with their parallel equivalents.

The wrapper performs several key operations during initialization:
- Maps model layers to parallelization strategies using `TensorParallelMapping`
- Resizes vocabulary and output dimensions to ensure divisibility by world size
- Coordinates the parallelization process across different module types

**Key Methods:**
- `parallelize()`: Converts standard modules to parallel versions
- `deparallelize()`: Restores original module structure for checkpointing
- `_update_mp_arguments()`: Adjusts model hyperparameters for parallelization

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:64-70]()

### Linear Layer Parallelization

1D tensor parallelism implements two complementary strategies for linear layers:

**Column Parallelism (`ColLinear1D`)**:
- Splits output features across processes: each process computes `Y = XW_i` where `W_i` is a slice of the weight matrix
- Requires `gather_output=True` if the next layer needs the full tensor
- Used for layers like query/key/value projections and feed-forward input layers

**Row Parallelism (`RowLinear1D`)**:
- Splits input features across processes: each process computes partial results that are summed
- Requires all-reduce operation to combine partial results
- Used for attention output projections and feed-forward output layers

```mermaid
graph LR
    subgraph "Column Parallel Example"
        X1["Input X"] --> W1["W_slice_0"]
        X2["Input X"] --> W2["W_slice_1"] 
        W1 --> Y1["Y_0"]
        W2 --> Y2["Y_1"]
        Y1 --> GATHER1["all_gather"]
        Y2 --> GATHER1
        GATHER1 --> OUT1["Complete Output"]
    end
    
    subgraph "Row Parallel Example"  
        X3["X_slice_0"] --> W3["Weight W"]
        X4["X_slice_1"] --> W4["Weight W"]
        W3 --> Y3["Partial Y_0"]
        W4 --> Y4["Partial Y_1"]
        Y3 --> REDUCE1["all_reduce"]
        Y4 --> REDUCE1
        REDUCE1 --> OUT2["Complete Output"]
    end
```

Sources: [oslo/torch/nn/modules/linear.py:38-100](), [oslo/torch/nn/modules/linear.py:102-161]()

### Embedding Layer Parallelization

1D tensor parallelism supports two embedding parallelization strategies:

**Feature Parallelism (`Embedding1D`)**:
- Splits embedding dimension across processes
- Each process holds embeddings with reduced feature count
- All-gather operation reconstructs full embeddings when needed

**Vocabulary Parallelism (`VocabParallelEmbedding1D`)**:
- Splits vocabulary across processes using `VocabUtility` for range calculation
- Each process handles a subset of vocabulary indices
- Masks invalid indices and uses all-reduce to combine results

The vocabulary utility calculates index ranges for each process:

| Process | Vocab Range | Responsibility |
|---------|-------------|----------------|
| 0 | [0, V/N) | First N/V tokens |
| 1 | [V/N, 2V/N) | Second N/V tokens |
| ... | ... | ... |
| N-1 | [(N-1)V/N, V) | Last N/V tokens |

Sources: [oslo/torch/nn/modules/embedding.py:30-75](), [oslo/torch/nn/modules/embedding.py:77-136](), [oslo/torch/nn/modules/embedding.py:11-28]()

## Communication Operations

The 1D implementation provides autograd-compatible communication primitives that handle both forward and backward passes:

### Core Communication Functions

```mermaid
graph TD
    subgraph "Forward Operations"
        BCAST["broadcast_tensor_1d"] 
        REDUCE["reduce_tensor_1d"]
        GATHER["gather_tensor_1d"]
        SCATTER["scatter_tensor_1d"]
    end
    
    subgraph "Autograd Functions"
        BCAST_AG["_BroadcastTensor1D"]
        REDUCE_AG["_ReduceTensor1D"] 
        GATHER_AG["_GatherTensor1D"]
        SCATTER_AG["_ScatterTensor1D"]
    end
    
    subgraph "Backward Handling"
        BCAST_BACK["all_reduce gradients"]
        REDUCE_BACK["pass through gradients"]
        GATHER_BACK["scatter gradients"]
        SCATTER_BACK["all_gather gradients"]
    end
    
    BCAST --> BCAST_AG
    REDUCE --> REDUCE_AG
    GATHER --> GATHER_AG
    SCATTER --> SCATTER_AG
    
    BCAST_AG --> BCAST_BACK
    REDUCE_AG --> REDUCE_BACK
    GATHER_AG --> GATHER_BACK
    SCATTER_AG --> SCATTER_BACK
```

**Operation Details:**
- `broadcast_tensor_1d`: Passes tensor forward unchanged, all-reduces gradients backward
- `reduce_tensor_1d`: All-reduces tensor forward, passes gradients unchanged backward  
- `gather_tensor_1d`: All-gathers tensor forward, scatters gradients backward
- `scatter_tensor_1d`: Scatters tensor forward, all-gathers gradients backward

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:17-52](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:55-109](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:138-157]()

## Model Mapping and Parallelization Strategy

The 1D implementation uses a sophisticated mapping system to determine how each model component should be parallelized. The `_TensorParallelMapping` class provides model-specific configurations:

### Mapping Configuration Example

For GPT2 models, the mapping specifies:
- **Column parallel**: `c_attn` (with combined QKV), `c_fc`, `q_attn`
- **Row parallel**: `c_proj` 
- **Other embeddings**: `wpe` (positional embeddings)
- **Heads**: `lm_head`, `score`, `classifier`, `summary`
- **Updates**: `embed_dim`, `split_size`, `num_heads`

The mapping system handles several advanced features:
- **Combined QKV**: Special handling for layers that concatenate query, key, and value projections
- **Reversed parameters**: Some models use transposed weight matrices
- **Gather output**: Controls whether to reconstruct full tensors after column parallelism

Sources: [oslo/transformers/mapping_utils.py:159-166](), [oslo/torch/nn/parallel/tensor_parallel/mapping.py:43-91]()

### Parallelization Process

The `_TensorParallel1D.parallelize()` method orchestrates the conversion process:

```mermaid
graph TD
    START["parallelize()"] --> UPDATE["_update_mp_arguments()"]
    UPDATE --> EMB["_parallelize_embedding()"]
    EMB --> LINEAR["_parallelize_linear()"]
    LINEAR --> NORM["_parallelize_layernorm()"]
    NORM --> HEAD["_parallelize_head()"]
    HEAD --> ARGS["_update_module_arguments()"]
    
    subgraph "Module Replacement"
        EMB --> EMB_TYPES["Embedding1D<br/>VocabParallelEmbedding1D"]
        LINEAR --> LINEAR_TYPES["ColLinear1D<br/>RowLinear1D"]
        NORM --> NORM_TYPES["LayerNorm1D"]
        HEAD --> HEAD_TYPES["ColLinear1D"]
    end
```

**Process Steps:**
1. **Update Arguments**: Adjust model hyperparameters (attention heads, hidden size) for world size
2. **Embedding Parallelization**: Replace embeddings based on usage (input embeddings get vocab parallelism)
3. **Linear Parallelization**: Apply column/row parallelism based on mapping rules
4. **LayerNorm Parallelization**: Convert to parallel layer normalization
5. **Head Parallelization**: Special handling for output layers with tied embeddings

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:64-70](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:72-84]()

## Advanced Features

### Combined QKV Handling

Many transformer models concatenate query, key, and value projections into a single linear layer for efficiency. 1D tensor parallelism provides special handling for these combined operations:

- **Fusion Degree**: Calculated as the ratio between larger and smaller weight dimensions
- **Deconstruction**: Splits combined tensors while maintaining QKV grouping across processes
- **Reconstruction**: Reassembles combined tensors during deparallelization

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:142-147](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:558-567]()

### Model Deparallelization

The system supports converting parallelized models back to standard PyTorch modules for compatibility with checkpointing and inference systems:

```mermaid
graph TD
    START["deparallelize()"] --> EMB_DEP["_deparallelize_embedding()"]
    EMB_DEP --> LINEAR_DEP["_deparallelize_linear()"]  
    LINEAR_DEP --> HEAD_DEP["_deparallelize_head()"]
    HEAD_DEP --> ROLLBACK["_rollback_mp_arguments()"]
    
    subgraph "Reconstruction Operations"
        EMB_DEP --> GATHER_EMB["all_gather embeddings"]
        LINEAR_DEP --> GATHER_LIN["all_gather weights"]
        HEAD_DEP --> GATHER_HEAD["all_gather heads"]
    end
    
    subgraph "Module Restoration"
        GATHER_EMB --> NN_EMB["nn.Embedding"]
        GATHER_LIN --> NN_LIN["nn.Linear"]
        GATHER_HEAD --> NN_HEAD["nn.Linear"]
    end
```

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:388-394](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:440-487]()

## Usage Patterns

### Typical 1D Tensor Parallelism Flow

1. **Model Preparation**: Model vocabulary and linear layer dimensions are resized to be divisible by world size
2. **Parallelization**: Standard modules are replaced with their 1D parallel equivalents
3. **Training**: Forward and backward passes use communication operations transparently
4. **Checkpointing**: Model is deparallelized before saving, reparallelized after loading

### Memory and Communication Trade-offs

1D tensor parallelism provides several benefits and trade-offs:

**Benefits:**
- Reduces memory usage per device by splitting parameters
- Maintains identical forward/backward semantics to unpartitioned model
- Supports arbitrary world sizes (with dimension divisibility constraints)

**Communication Overhead:**
- Column parallel layers require all-gather operations (high bandwidth)
- Row parallel layers require all-reduce operations (lower bandwidth) 
- Embedding layers may require all-gather or all-reduce depending on strategy

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:17-176]()

---

# Page: Multi-Dimensional Tensor Parallelism

# Multi-Dimensional Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [oslo/torch/distributed/_initializers/initializer_tensor_3d.py](oslo/torch/distributed/_initializers/initializer_tensor_3d.py)
- [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/utils.py](oslo/torch/nn/parallel/tensor_parallel/utils.py)
- [oslo/transformers/constants.py](oslo/transformers/constants.py)
- [tests_deprecated/torch/nn/parallel/tensor_parallel/2p5d/test_wrapper_2p5d.py](tests_deprecated/torch/nn/parallel/tensor_parallel/2p5d/test_wrapper_2p5d.py)

</details>



This document covers OSLO's advanced tensor parallelism strategies: 2D, 2.5D, and 3D tensor parallelism. These multi-dimensional approaches extend beyond the basic 1D Megatron-style parallelism to provide more sophisticated parallelization patterns for large-scale distributed training.

For basic 1D tensor parallelism concepts, see [1D Tensor Parallelism](#2.1.2). For general tensor parallelism theory and algorithms, see [Tensor Parallelism Concepts](#2.1.1).

## Overview

Multi-dimensional tensor parallelism in OSLO implements three advanced algorithms that distribute model parameters and computations across multiple dimensions simultaneously:

| Strategy | Algorithm | Process Groups | Parallelization Pattern |
|----------|-----------|----------------|------------------------|
| 2D | SUMMA | `TENSOR_2D_ROW`, `TENSOR_2D_COL` | 2D grid partitioning |
| 2.5D | Enhanced SUMMA | `TENSOR_2P5D_ROW`, `TENSOR_2P5D_COL`, `TENSOR_2P5D_DEP` | 2D grid + depth layer |
| 3D | Cubic | `TENSOR_3D_INPUT`, `TENSOR_3D_OUTPUT`, `TENSOR_3D_WEIGHT` | 3D cube partitioning |

## System Architecture

The multi-dimensional tensor parallelism system follows a hierarchical architecture where each strategy implements progressively more complex partitioning schemes:

```mermaid
graph TD
    subgraph "TensorParallel Interface"
        TP[TensorParallel]
        ITP[_TensorParallel]
    end
    
    subgraph "Multi-Dimensional Strategies"
        TP2D[_TensorParallel2D]
        TP2P5D[_TensorParallel2p5D]
        TP3D[_TensorParallel3D]
    end
    
    subgraph "Parallel Context Management"
        PC[ParallelContext]
        PM2D[ParallelMode.TENSOR_2D_*]
        PM2P5D[ParallelMode.TENSOR_2P5D_*]
        PM3D[ParallelMode.TENSOR_3D_*]
    end
    
    subgraph "Specialized Modules"
        LIN2D[Linear2D]
        LIN2P5D[Linear2p5D]
        LIN3D[Linear3D]
        EMB2D[Embedding2D/VocabParallelEmbedding2D]
        EMB2P5D[Embedding2p5D/VocabParallelEmbedding2p5D]
        EMB3D[Embedding3D/VocabParallelEmbedding3D]
        LN2D[LayerNorm2D]
        LN2P5D[LayerNorm2p5D]
        LN3D[LayerNorm3D]
    end
    
    TP --> ITP
    ITP --> TP2D
    ITP --> TP2P5D
    ITP --> TP3D
    
    TP2D --> PM2D
    TP2P5D --> PM2P5D
    TP3D --> PM3D
    
    PM2D --> PC
    PM2P5D --> PC
    PM3D --> PC
    
    TP2D --> LIN2D
    TP2D --> EMB2D
    TP2D --> LN2D
    
    TP2P5D --> LIN2P5D
    TP2P5D --> EMB2P5D
    TP2P5D --> LN2P5D
    
    TP3D --> LIN3D
    TP3D --> EMB3D
    TP3D --> LN3D
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:38-89](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:34-81](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:38-89]()

## 2D Tensor Parallelism (SUMMA Algorithm)

The 2D tensor parallelism implementation uses the SUMMA (Scalable Universal Matrix Multiplication Algorithm) to distribute matrices across a 2D process grid.

### Process Group Organization

```mermaid
graph LR
    subgraph "2D Process Grid (summa_dim=2)"
        P00["Process (0,0)"]
        P01["Process (0,1)"]
        P10["Process (1,0)"]
        P11["Process (1,1)"]
    end
    
    subgraph "Row Groups"
        RG0["TENSOR_2D_ROW Group 0: (0,0), (0,1)"]
        RG1["TENSOR_2D_ROW Group 1: (1,0), (1,1)"]
    end
    
    subgraph "Column Groups"
        CG0["TENSOR_2D_COL Group 0: (0,0), (1,0)"]
        CG1["TENSOR_2D_COL Group 1: (0,1), (1,1)"]
    end
    
    P00 --> RG0
    P01 --> RG0
    P10 --> RG1
    P11 --> RG1
    
    P00 --> CG0
    P10 --> CG0
    P01 --> CG1
    P11 --> CG1
```

### Weight Partitioning Strategy

The `_TensorParallel2D` class implements sophisticated weight partitioning logic:

```mermaid
graph TD
    subgraph "Weight Matrix Partitioning"
        WM["Original Weight Matrix"]
        WS1["Split by summa_dim on dim=1"]
        WS2["Split by fusion_degree*summa_dim on dim=0"]
        DCQ["_deconstruct_combined_qkv if fusion_degree > 1"]
        FP["Final Partitioned Weight[row_rank][col_rank]"]
    end
    
    WM --> WS1
    WS1 --> WS2
    WS2 --> DCQ
    DCQ --> FP
```

The core slicing logic handles fused operations (like combined QKV in attention layers) through the `_deconstruct_combined_qkv` method:

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:219-304](), [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:149-163]()

### Input Processing and Forward Pass

During forward pass, input tensors are scattered across the column dimension using the `scatter` function:

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:62-79]()

## 2.5D Tensor Parallelism (Enhanced SUMMA)

The 2.5D approach extends 2D parallelism by adding a depth dimension, creating a three-level hierarchy with `tesseract_dim` as the base parallelization factor.

### Process Group Architecture

```mermaid
graph TD
    subgraph "2.5D Process Organization"
        subgraph "Depth Layer 0"
            D0_ROW["TENSOR_2P5D_ROW Groups"]
            D0_COL["TENSOR_2P5D_COL Groups"]
        end
        subgraph "Depth Layer 1"
            D1_ROW["TENSOR_2P5D_ROW Groups"]
            D1_COL["TENSOR_2P5D_COL Groups"]
        end
        DEP["TENSOR_2P5D_DEP Groups connect depth layers"]
    end
    
    D0_ROW -.-> D1_ROW
    D0_COL -.-> D1_COL
    DEP --> D0_ROW
    DEP --> D1_ROW
    DEP --> D0_COL
    DEP --> D1_COL
```

### Key Implementation Differences

The `_TensorParallel2p5D` class differs from 2D in several ways:

1. **Triple process group management**: `row_rank`, `col_rank`, and `dep_rank`
2. **Enhanced QKV deconstruction**: Uses `tessearct_dim` instead of `summa_dim`
3. **Bias handling**: Only distributes bias along the row dimension for linear layers

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:222-314](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:141-163]()

## 3D Tensor Parallelism (Cubic Algorithm)

The 3D implementation uses a cubic partitioning scheme where tensors are distributed across three orthogonal dimensions corresponding to input, output, and weight processing.

### Cubic Process Group Structure

```mermaid
graph TD
    subgraph "3D Cubic Partitioning (cubic_dim=2)"
        subgraph "Input Dimension Groups"
            IG0["TENSOR_3D_INPUT Group 0"]
            IG1["TENSOR_3D_INPUT Group 1"]
        end
        subgraph "Output Dimension Groups"
            OG0["TENSOR_3D_OUTPUT Group 0"]
            OG1["TENSOR_3D_OUTPUT Group 1"]
        end
        subgraph "Weight Dimension Groups"
            WG0["TENSOR_3D_WEIGHT Group 0"]
            WG1["TENSOR_3D_WEIGHT Group 1"]
        end
    end
    
    subgraph "Process Distribution"
        P000["Process (0,0,0)"]
        P001["Process (0,0,1)"]
        P010["Process (0,1,0)"]
        P011["Process (0,1,1)"]
        P100["Process (1,0,0)"]
        P101["Process (1,0,1)"]
        P110["Process (1,1,0)"]
        P111["Process (1,1,1)"]
    end
```

### Advanced Weight Slicing

The 3D approach implements the most complex weight partitioning logic:

```mermaid
graph TD
    subgraph "3D Weight Partitioning Flow"
        WM3D["Original Weight Matrix"]
        S1["Split by cubic_dim on dim=1"]
        S2["Split by fusion_degree*cubic_dim on dim=0"]
        DCQ3D["_deconstruct_combined_qkv for 3D"]
        S3["Further split by cubic_dim on dim=0"]
        FW3D["weight_list[output_rank][input_rank][weight_rank]"]
    end
    
    WM3D --> S1
    S1 --> S2
    S2 --> DCQ3D
    DCQ3D --> S3
    S3 --> FW3D
```

### Process Group Initialization

The 3D tensor parallelism requires sophisticated process group initialization handled by specialized initializers:

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:240-329]()

## Communication Operations

Each multi-dimensional strategy implements specialized communication operations for gathering distributed tensors:

| Strategy | Gather Operations | Key Methods |
|----------|------------------|-------------|
| 2D | `gather_2d`, `gather_1d_twice` | Column-first gathering |
| 2.5D | `gather_2d`, `gather_1d` | Tesseract-aware gathering |
| 3D | `gather_3d`, `gather_2d`, `gather_1d` | Multi-stage 3D reconstruction |

### Gather Operation Flow

```mermaid
graph LR
    subgraph "2D Gather"
        G2D_IN["Partitioned Tensor"]
        G2D_ROW["gather along TENSOR_2D_ROW"]
        G2D_COL["gather along TENSOR_2D_COL"]
        G2D_OUT["Reconstructed Tensor"]
        G2D_IN --> G2D_ROW --> G2D_COL --> G2D_OUT
    end
    
    subgraph "3D Gather"
        G3D_IN["Partitioned Tensor"]
        G3D_W["gather along TENSOR_3D_WEIGHT"]
        G3D_2D["gather_2d with cubic_dim"]
        G3D_OUT["Reconstructed Tensor"]
        G3D_IN --> G3D_W --> G3D_2D --> G3D_OUT
    end
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_ops.py](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_ops.py](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_ops.py]()

## Module Transformation Pipeline

All multi-dimensional strategies follow a consistent module transformation pipeline:

```mermaid
graph TD
    subgraph "Parallelization Pipeline"
        UMP["_update_mp_arguments"]
        PE["_parallelize_embedding"]
        PL["_parallelize_linear"]
        PLN["_parallelize_layernorm"]
        PH["_parallelize_head"]
    end
    
    subgraph "Deparallelization Pipeline"
        DE["_deparallelize_embedding"]
        DL["_deparallelize_linear"]
        DLN["_deparallelize_layernorm"]
        DH["_deparallelize_head"]
        RMP["_rollback_mp_arguments"]
    end
    
    UMP --> PE --> PL --> PLN --> PH
    DE --> DL --> DLN --> DH --> RMP
```

### Dimension Requirements

Each strategy enforces specific dimension requirements:

- **2D**: `dimension % summa_dim == 0` where `summa_dim = sqrt(tensor_parallel_size)`
- **2.5D**: `dimension % tesseract_dim == 0` where `tesseract_dim` is user-configured  
- **3D**: `dimension % cubic_dim == 0` where `cubic_dim = cbrt(tensor_parallel_size)`

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:90-102](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:82-94](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:91-103]()

## Batch Input Processing

Multi-dimensional strategies handle input batching through dimension-specific scattering:

```mermaid
graph LR
    subgraph "Input Processing by Strategy"
        subgraph "2D Processing"
            I2D["Input Batch"]
            S2D["scatter on TENSOR_2D_COL"]
            O2D["Distributed Input"]
            I2D --> S2D --> O2D
        end
        
        subgraph "3D Processing"
            I3D["Input Batch"]
            S3D_W["scatter on TENSOR_3D_WEIGHT"]
            S3D_I["scatter on TENSOR_3D_INPUT"]
            O3D["Distributed Input"]
            I3D --> S3D_W --> S3D_I --> O3D
        end
    end
```

The `BATCH_DIMENSIONS_TP` constant defines which input tensor dimensions should be scattered during forward pass.

**Sources:** [oslo/transformers/constants.py:1-13](), [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:64-78](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:64-80]()

---

# Page: Pipeline Parallelism

# Pipeline Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/distributed/nn/_p2p.py](oslo/torch/distributed/nn/_p2p.py)
- [oslo/torch/distributed/parallel_context.py](oslo/torch/distributed/parallel_context.py)
- [oslo/torch/nn/parallel/pipeline_parallel/__init__.py](oslo/torch/nn/parallel/pipeline_parallel/__init__.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_buffers.py](oslo/torch/nn/parallel/pipeline_parallel/_buffers.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_comm.py](oslo/torch/nn/parallel/pipeline_parallel/_comm.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_functional.py](oslo/torch/nn/parallel/pipeline_parallel/_functional.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_job.py](oslo/torch/nn/parallel/pipeline_parallel/_job.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_messages.py](oslo/torch/nn/parallel/pipeline_parallel/_messages.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py](oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_sync.py](oslo/torch/nn/parallel/pipeline_parallel/_sync.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_types.py](oslo/torch/nn/parallel/pipeline_parallel/_types.py)
- [oslo/torch/nn/parallel/pipeline_parallel/_utils.py](oslo/torch/nn/parallel/pipeline_parallel/_utils.py)
- [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py](oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py)
- [oslo/torch/nn/parallel/utils.py](oslo/torch/nn/parallel/utils.py)
- [tests_deprecated/torch/nn/parallel/pipeline_parallel/test_pp4.py](tests_deprecated/torch/nn/parallel/pipeline_parallel/test_pp4.py)

</details>



Pipeline parallelism in OSLO enables distributing transformer model layers across multiple devices to handle models that don't fit on a single device. This implementation uses inter-module partitioning with RPC-based communication between pipeline stages.

For tensor-level parallelism within layers, see [Tensor Parallelism](#2.1). For data-level parallelism across samples, see [Data Parallelism](#2.3).

## Architecture Overview

Pipeline parallelism in OSLO partitions a model into segments that are distributed across different devices, with each device processing a different stage of the pipeline. The system uses RPC communication for transferring intermediate activations between stages and supports micro-batching to improve throughput.

```mermaid
graph TB
    subgraph "Pipeline Stage 0"
        PS0["Layers 0-3<br/>Device 0"]
    end
    
    subgraph "Pipeline Stage 1"
        PS1["Layers 4-7<br/>Device 1"]
    end
    
    subgraph "Pipeline Stage 2"
        PS2["Layers 8-11<br/>Device 2"]
    end
    
    subgraph "Pipeline Stage 3"
        PS3["Layers 12-15<br/>Device 3"]
    end
    
    subgraph "Coordination Layer"
        PC["ParallelContext<br/>Process Group Management"]
        MP["ModelPartitioner<br/>Tree-based Partitioning"]
        RPC["RPC Communication<br/>Inter-stage Messaging"]
    end
    
    PS0 -->|"Activations"| PS1
    PS1 -->|"Activations"| PS2
    PS2 -->|"Activations"| PS3
    PS3 -->|"Gradients"| PS2
    PS2 -->|"Gradients"| PS1
    PS1 -->|"Gradients"| PS0
    
    PC --> PS0
    PC --> PS1
    PC --> PS2
    PC --> PS3
    
    MP --> PS0
    MP --> PS1
    MP --> PS2
    MP --> PS3
    
    RPC --> PS0
    RPC --> PS1
    RPC --> PS2
    RPC --> PS3
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py:51-70](), [oslo/torch/distributed/parallel_context.py:53-159]()

## Core Components

The pipeline parallelism system consists of several interconnected components that handle model partitioning, communication, and execution coordination.

```mermaid
graph TD
    subgraph "Public API"
        PP_FUNC["PipelineParallel()<br/>Function Entry Point"]
    end
    
    subgraph "Core Implementation"
        PP_CLASS["_PipelineParallel<br/>Main Wrapper Class"]
        MP["ModelPartitioner<br/>Tree-based Layer Distribution"]
        PC["ParallelContext<br/>Process Group Coordination"]
    end
    
    subgraph "Communication Layer"
        COMM["_comm.py<br/>RPC Message Handling"]
        MSG["_messages.py<br/>Tensor Serialization"]
        P2P["TensorStub<br/>Placeholder Objects"]
    end
    
    subgraph "Execution Management"
        FUNC["_functional.py<br/>Forward/Backward Logic"]
        JOBS["_job.py<br/>Async Job Types"]
        SYNC["_sync.py<br/>Stage Coordination"]
    end
    
    subgraph "State Management"
        BUFFERS["_buffers.py<br/>Activation Storage"]
        WORKERS["_workers.py<br/>Background Threads"]
    end
    
    PP_FUNC --> PP_CLASS
    PP_CLASS --> MP
    PP_CLASS --> PC
    PP_CLASS --> COMM
    PP_CLASS --> FUNC
    
    COMM --> MSG
    COMM --> JOBS
    MSG --> P2P
    
    FUNC --> BUFFERS
    FUNC --> SYNC
    
    SYNC --> JOBS
    JOBS --> WORKERS
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py:75-98](), [oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py:15-40](), [oslo/torch/nn/parallel/pipeline_parallel/_comm.py:13-18]()

## Model Partitioning Algorithm

The `ModelPartitioner` implements a tree-based partitioning algorithm inspired by Amazon SageMaker's model parallelism framework. It constructs a module dependency tree and uses dynamic programming to optimally distribute modules across devices.

### Partitioning Process

```mermaid
graph TD
    subgraph "Phase 1: Tree Construction"
        TC1["Build Module Tree<br/>_construct_tree()"]
        TC2["Identify Parameter Groups<br/>Tied Weight Detection"]
        TC3["Calculate Module Costs<br/>PartitioningCostEstimator"]
    end
    
    subgraph "Phase 2: Partitioning Algorithm"
        PA1["Initialize Device Candidates<br/>P(r) = {0,1,...,D-1}"]
        PA2["BFS Tree Traversal<br/>bfs() iteration"]
        PA3["Segment Partitioning<br/>_partition_segments()"]
        PA4["D'Hondt Allocation<br/>_d_hondt()"]
    end
    
    subgraph "Phase 3: Device Assignment"
        DA1["Set Module Devices<br/>oslo_parallel attributes"]
        DA2["Set Parameter Devices<br/>oslo_actual_pp_rank"]
        DA3["Register Forward Functions<br/>_wrap_forward()"]
    end
    
    TC1 --> TC2
    TC2 --> TC3
    TC3 --> PA1
    
    PA1 --> PA2
    PA2 --> PA3
    PA3 --> PA4
    PA4 --> PA2
    
    PA2 --> DA1
    DA1 --> DA2
    DA2 --> DA3
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py:79-121](), [oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py:200-255]()

### Key Partitioning Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `ModelPartitioner` | Main partitioning orchestrator | [_model_partitioner.py:15-40]() |
| `_construct_tree()` | Builds module dependency tree | [_model_partitioner.py:136-173]() |
| `_partition_segments()` | Dynamic programming segmentation | [_model_partitioner.py:176-198]() |
| `_d_hondt()` | Device allocation algorithm | [_model_partitioner.py:258-284]() |
| `PartitioningCostEstimator` | Computes memory/computation costs | [_cost_estimator.py]() |

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/_model_partitioner.py:29-40]()

## Communication and Synchronization

Pipeline parallelism uses RPC-based communication for transferring activations and gradients between pipeline stages. The system implements a complex synchronization protocol to coordinate execution across devices.

### RPC Communication Flow

```mermaid
sequenceDiagram
    participant D0 as "Device 0<br/>(Stage 0)"
    participant D1 as "Device 1<br/>(Stage 1)"
    participant D2 as "Device 2<br/>(Stage 2)"
    
    Note over D0,D2: Forward Pass Synchronization
    D0->>D1: enqueue_forward_ready_notice()
    D1->>D2: enqueue_forward_ready_notice()
    D2->>D0: All stages ready
    D0->>D1: enqueue_forward_start_notice()
    D0->>D2: enqueue_forward_start_notice()
    
    Note over D0,D2: Forward Execution
    D0->>D0: Process micro-batch 0
    D0->>D1: remote_request(activations)
    D1->>D1: Process activations
    D1->>D2: remote_request(activations)
    D2->>D2: Process activations
    
    Note over D0,D2: Backward Pass Coordination
    D2->>D1: enqueue_backward_job(gradients)
    D1->>D0: enqueue_backward_job(gradients)
    D0->>D1: notify_last_backward_done()
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py:174-216](), [oslo/torch/nn/parallel/pipeline_parallel/_comm.py:20-88]()

### Message Types and Job System

The pipeline system uses a job-based execution model with different message types for coordination:

| Job Type | Purpose | Priority | Location |
|----------|---------|----------|----------|
| `HandshakeRequest` | Establish communication channel | 1 | [_job.py:141-142]() |
| `HandshakeResponse` | Acknowledge communication | 0 | [_job.py:148-149]() |
| `Input` | Process local micro-batch | 50 | [_job.py:91-117]() |
| `Backward` | Handle gradient computation | 90 | [_job.py:84-88]() |
| `Job` | Forward activation processing | 100 | [_job.py:55-79]() |

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/_job.py:22-152](), [oslo/torch/nn/parallel/pipeline_parallel/_functional.py:107-366]()

## Micro-batch Processing

The pipeline supports micro-batching to improve throughput by overlapping computation and communication. Input batches are split into smaller micro-batches that flow through the pipeline stages.

### Micro-batch Execution Pattern

```mermaid
gantt
    title Pipeline Execution with Micro-batches
    dateFormat X
    axisFormat %s
    
    section Device 0
    MB0 F0    :0, 1
    MB1 F0    :1, 2
    MB2 F0    :2, 3
    MB0 B0    :4, 5
    MB1 B0    :5, 6
    MB2 B0    :6, 7
    
    section Device 1
    MB0 F1    :1, 2
    MB1 F1    :2, 3
    MB2 F1    :3, 4
    MB0 B1    :3, 4
    MB1 B1    :4, 5
    MB2 B1    :5, 6
    
    section Device 2
    MB0 F2    :2, 3
    MB1 F2    :3, 4
    MB2 F2    :4, 5
    MB0 B2    :2, 3
    MB1 B2    :3, 4
    MB2 B2    :4, 5
```

### Batch Splitting Logic

The system automatically splits input batches based on the `BATCH_DIMENSIONS_PP` configuration:

```python
# Micro-batch creation logic
new_kwargs = [dict() for _ in range(self.num_micro_batches)]
for k, v in kwargs.items():
    if k in BATCH_DIMENSIONS_PP:
        # Split along batch dimension
        v = v.chunk(self.num_micro_batches, dim=BATCH_DIMENSIONS_PP[k])
        for i, v_chunk in enumerate(v):
            new_kwargs[i][k] = v_chunk
    else:
        # Replicate non-batch tensors
        for i in range(self.num_micro_batches):
            new_kwargs[i][k] = v
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py:222-248](), [oslo/transformers/constants.py]()

## Forward Function Wrapping

Each module in the partitioned model has its forward function wrapped to handle cross-device communication when the module is not on the current device.

### Function Wrapping Mechanism

```mermaid
graph TD
    subgraph "Original Module"
        OM["module.forward()"]
    end
    
    subgraph "Wrapped Module"
        WF["new_forward()"]
        DC["Device Check<br/>is_same = module_device == current_device"]
        LOCAL["Local Execution<br/>forward_fn(*args, **kwargs)"]
        REMOTE["Remote Execution<br/>remote_request()"]
    end
    
    subgraph "Remote Communication"
        PACK["pack_tensor_stub()<br/>Serialize tensors"]
        RPC["RPC Call<br/>Cross-device execution"]
        UNPACK["unpack_tensor_stub()<br/>Deserialize results"]
    end
    
    OM --> WF
    WF --> DC
    DC -->|"Same Device"| LOCAL
    DC -->|"Different Device"| REMOTE
    
    REMOTE --> PACK
    PACK --> RPC
    RPC --> UNPACK
    UNPACK --> WF
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py:383-474](), [oslo/torch/nn/parallel/pipeline_parallel/_messages.py:11-71]()

## Usage Example

Basic pipeline parallelism setup follows the standard OSLO pattern:

```python
from oslo.torch.distributed import ParallelContext
from oslo.torch.nn.parallel import PipelineParallel
from oslo.torch.nn.parallel.utils import parallelize

# Initialize parallel context
parallel_context = ParallelContext.from_torch(
    pipeline_parallel_size=4,  # 4 pipeline stages
    tensor_parallel_size=1,
    data_parallel_size=1,
)

# Wrap model with pipeline parallelism
model = PipelineParallel(
    module=model,
    parallel_context=parallel_context,
    memory_computation_balance=1.0,  # Balance factor for partitioning
    num_micro_batches=4,  # Number of micro-batches
)

# Apply parallelization
parallelize(model, parallel_context)

# Forward pass returns a generator for micro-batch results
for batch_idx, result in model(**inputs):
    loss = result.loss
    loss.backward()  # Gradients automatically propagated across stages
```

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/pipeline_parallel.py:51-70](), [tests_deprecated/torch/nn/parallel/pipeline_parallel/test_pp4.py:31-64]()

## Integration with Other Parallelism

Pipeline parallelism can be combined with other parallelization strategies through the `ParallelContext`. The system coordinates with tensor parallelism groups during backward synchronization.

**Sources:** [oslo/torch/nn/parallel/pipeline_parallel/_functional.py:171-226](), [oslo/torch/nn/parallel/utils.py:59-101]()

---

# Page: Data Parallelism

# Data Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/loss.py](oslo/torch/nn/modules/loss.py)
- [oslo/torch/nn/parallel/data_parallel/__init__.py](oslo/torch/nn/parallel/data_parallel/__init__.py)
- [oslo/torch/nn/parallel/data_parallel/_reducer.py](oslo/torch/nn/parallel/data_parallel/_reducer.py)
- [oslo/torch/nn/parallel/data_parallel/_utils.py](oslo/torch/nn/parallel/data_parallel/_utils.py)
- [oslo/torch/nn/parallel/data_parallel/data_parallel.py](oslo/torch/nn/parallel/data_parallel/data_parallel.py)
- [oslo/torch/nn/parallel/data_parallel/zero/__init__.py](oslo/torch/nn/parallel/data_parallel/zero/__init__.py)
- [oslo/transformers/models/albert/modeling_albert.py](oslo/transformers/models/albert/modeling_albert.py)
- [oslo/transformers/models/bart/modeling_bart.py](oslo/transformers/models/bart/modeling_bart.py)
- [oslo/transformers/models/bert/modeling_bert.py](oslo/transformers/models/bert/modeling_bert.py)
- [oslo/transformers/models/distilbert/modeling_distilbert.py](oslo/transformers/models/distilbert/modeling_distilbert.py)
- [oslo/transformers/models/electra/modeling_electra.py](oslo/transformers/models/electra/modeling_electra.py)
- [oslo/transformers/models/roberta/modeling_roberta.py](oslo/transformers/models/roberta/modeling_roberta.py)
- [tests_deprecated/torch/nn/parallel/data_parallel/data_parallel.py](tests_deprecated/torch/nn/parallel/data_parallel/data_parallel.py)

</details>



This document covers OSLO's data parallelism implementation, which distributes training data across multiple devices while maintaining full model replicas on each device. Data parallelism in OSLO provides several sharding strategies to optimize memory usage and includes advanced features like ZeRO optimizer and heterogeneous memory management.

For tensor-based model parallelization, see [Tensor Parallelism](#2.1). For layer-wise model distribution, see [Pipeline Parallelism](#2.2).

## Core Architecture

OSLO's data parallelism system is built around the `DistributedDataParallel` function and `_DistributedDataParallel` class, with support for multiple sharding strategies and memory optimization techniques.

```mermaid
graph TD
    USER["User Code"] --> DDP_FUNC["DistributedDataParallel()"]
    DDP_FUNC --> STRATEGY_CHECK{"sharding_strategy?"}
    
    STRATEGY_CHECK -->|None| DEFAULT["default_strategy()"]
    STRATEGY_CHECK -->|SHARD_PARAM| SHARD_PARAM["shard_param_strategy()"]
    STRATEGY_CHECK -->|SHARD_GRAD_PARAM| SHARD_GRAD_PARAM["shard_grad_param_strategy()"]
    STRATEGY_CHECK -->|HETERO_SHARD| HETERO_SHARD["hetero_shard_strategy()"]
    
    DEFAULT --> DDP_CLASS["_DistributedDataParallel"]
    SHARD_PARAM --> ZRO["ZeroRedundancyOptimizer"]
    SHARD_GRAD_PARAM --> ZRO
    HETERO_SHARD --> HETERO_DP["_HeteroDataParallel"]
    HETERO_SHARD --> HETERO_OPT["_HeteroOptimizer"]
    
    DDP_CLASS --> REDUCER["Reducer"]
    DDP_CLASS --> PARALLEL_CTX["ParallelContext"]
    
    ZRO --> PARALLEL_CTX
    HETERO_DP --> PARALLEL_CTX
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/data_parallel.py:31-137]()

## Sharding Strategies

OSLO provides four sharding strategies through the `ShardingStrategy` enum, each optimizing different aspects of memory usage and communication:

| Strategy | Description | Memory Optimization | Optimizer Required |
|----------|-------------|---------------------|-------------------|
| `None` | Standard DDP with full replicas | None | No |
| `SHARD_PARAM` | Shard model parameters only | Parameters | Yes |
| `SHARD_GRAD_PARAM` | Shard parameters and gradients | Parameters + Gradients | Yes |
| `HETERO_SHARD` | CPU-GPU heterogeneous sharding | Parameters + CPU offload | Yes |

```mermaid
graph LR
    subgraph "Strategy Selection"
        ENUM["ShardingStrategy"] --> NONE["None"]
        ENUM --> SHARD_P["SHARD_PARAM"]
        ENUM --> SHARD_GP["SHARD_GRAD_PARAM"] 
        ENUM --> HETERO["HETERO_SHARD"]
    end
    
    subgraph "Implementation"
        NONE --> STD_DDP["_DistributedDataParallel"]
        SHARD_P --> ZRO_P["ZeroRedundancyOptimizer<br/>partition_grad=False"]
        SHARD_GP --> ZRO_GP["ZeroRedundancyOptimizer<br/>partition_grad=True"]
        HETERO --> HETERO_IMPL["_HeteroDataParallel +<br/>_HeteroOptimizer"]
    end
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/data_parallel.py:25-29](), [oslo/torch/nn/parallel/data_parallel/data_parallel.py:77-126]()

## Core Components

### DistributedDataParallel Function

The main entry point for data parallelism accepts a model, parallel context, and optional configuration parameters:

```python
def DistributedDataParallel(
    module: nn.Module,
    parallel_context: ParallelContext,
    model_wrapper_config: Optional[Dict[str, Any]] = None,
    optimizer_wrapper_config: Optional[Dict[str, Any]] = None,
    sharding_strategy: Optional[ShardingStrategy] = None,
    optimizer: Optional[torch.optim.Optimizer] = None,
) -> Tuple[nn.Module, Optional[torch.optim.Optimizer]]
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/data_parallel.py:31-67]()

### _DistributedDataParallel Class

The core implementation inherits from `OsloParallelWrapper` and manages gradient synchronization through buckets and reducers:

```mermaid
graph TD
    subgraph "_DistributedDataParallel Components"
        WRAPPER["_DistributedDataParallel<br/>(OsloParallelWrapper)"]
        WRAPPER --> MODULE["module: nn.Module"]
        WRAPPER --> REDUCER["reducer: Reducer"]
        WRAPPER --> STREAM["comm_stream: torch.cuda.Stream"]
        WRAPPER --> CONTEXT["parallel_context: ParallelContext"]
        
        WRAPPER --> FORWARD["forward()"]
        WRAPPER --> GRAD_HANDLE["grad_handle()"]
        WRAPPER --> PRE_BWD["_pre_backward()"]
        WRAPPER --> POST_BWD["_post_backward()"]
        
        GRAD_HANDLE --> ASYNC_REDUCE["reducer.all_reduce_async()"]
        POST_BWD --> FLUSH["reducer.flush()"]
    end
    
    subgraph "Gradient Flow"
        PARAM_GRAD["Parameter.grad"] --> HOOK["register_hook()"]
        HOOK --> GRAD_HANDLE
        GRAD_HANDLE --> BUCKET["Bucket"]
        BUCKET --> ALL_REDUCE["dist.all_reduce()"]
    end
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/data_parallel.py:140-265]()

### Reducer and Bucket System

The reducer implements bucketed all-reduce for efficient gradient communication:

```mermaid
graph LR
    subgraph "Reducer Architecture"
        REDUCER["Reducer"] --> BUCKETS["buckets: Dict"]
        BUCKETS --> BUCKET["Bucket"]
        
        BUCKET --> BUFFER["buffer: torch.Tensor"]
        BUCKET --> CALLBACKS["callbacks: List[Callable]"]
        BUCKET --> OFFSET["offset: int"]
        BUCKET --> GROUP["group: ProcessGroup"]
        
        REDUCER --> METHODS["all_reduce_async()<br/>flush()<br/>free()"]
        BUCKET --> BUCKET_METHODS["append()<br/>flush()<br/>alloc()"]
    end
    
    subgraph "Bucketing Process"
        TENSOR["Input Tensor"] --> SIZE_CHECK{"tensor.numel() >= bucket_size?"}
        SIZE_CHECK -->|Yes| DIRECT["Direct all_reduce"]
        SIZE_CHECK -->|No| BUCKET_CHECK{"Fits in bucket?"}
        BUCKET_CHECK -->|No| FLUSH_BUCKET["bucket.flush()"]
        FLUSH_BUCKET --> APPEND["bucket.append()"]
        BUCKET_CHECK -->|Yes| APPEND
    end
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/_reducer.py:15-117]()

## ZeRO Optimizer Integration

When using sharding strategies that require an optimizer, OSLO integrates with the ZeRO (Zero Redundancy Optimizer) system:

```mermaid
graph TD
    subgraph "ZeRO Integration"
        ZERO_OPT["ZeroRedundancyOptimizer"] --> PARTITION_GRAD{"partition_grad"}
        PARTITION_GRAD -->|True| SHARD_BOTH["Shard Parameters +<br/>Gradients"]
        PARTITION_GRAD -->|False| SHARD_PARAM_ONLY["Shard Parameters<br/>Only"]
        
        ZERO_OPT --> BASE_OPT["Base Optimizer"]
        ZERO_OPT --> PARALLEL_CTX_ZRO["ParallelContext"]
        
        HETERO_STRATEGY["HETERO_SHARD"] --> HETERO_DP_CLS["_HeteroDataParallel"]
        HETERO_STRATEGY --> HETERO_OPT_CLS["_HeteroOptimizer"]
        
        HETERO_DP_CLS --> DEVICE["device: torch.device"]
        HETERO_DP_CLS --> FORCE_FP32["force_outputs_fp32: True"]
    end
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/data_parallel.py:89-126](), [oslo/torch/nn/parallel/data_parallel/zero/__init__.py:1-15]()

## Utility Functions

OSLO provides utilities for fine-grained control over data parallelism behavior:

### Parameter Ignoring

The `set_params_to_ignore` function allows excluding specific parameters from DDP synchronization:

```python
def set_params_to_ignore(params_to_ignore: Iterable[torch.Tensor]) -> None:
    for p in params_to_ignore:
        p._ddp_to_ignore = True
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/_utils.py:11-25]()

### Custom Backward Hook

The `DistributedBackwardFunction` manages the backward pass coordination:

```mermaid
graph LR
    subgraph "Backward Pass Flow"
        FWD_PASS["Forward Pass"] --> DIST_BWD_FUNC["DistributedBackwardFunction"]
        DIST_BWD_FUNC --> SAVE_MODULE["ctx.module = module"]
        
        BWD_TRIGGER["Backward Trigger"] --> PRE_BWD["_pre_backward()"]
        BWD_TRIGGER --> QUEUE_CB["queue_callback()"]
        QUEUE_CB --> POST_BWD["_post_backward()"]
        
        POST_BWD --> REDUCER_FLUSH["reducer.flush()"]
        POST_BWD --> STREAM_SYNC["stream synchronization"]
    end
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/_utils.py:28-40](), [oslo/torch/nn/parallel/data_parallel/data_parallel.py:207-220]()

## Integration with OSLO Framework

Data parallelism integrates with OSLO's broader parallelization infrastructure through the `ParallelContext` and wrapper system:

```mermaid
graph TD
    subgraph "OSLO Integration"
        OSLO_READY["oslo.ready()"] --> INIT_PARALLEL["Initialize Parallelization"]
        
        PARALLEL_CTX["ParallelContext"] --> DATA_MODE["ParallelMode.DATA"]
        PARALLEL_CTX --> WORLD_SIZE["get_world_size()"]
        PARALLEL_CTX --> PROCESS_GROUP["get_group()"]
        
        ADD_WRAPPER["add_wrapper()"] --> MODE["mode=ParallelMode.DATA"]
        ADD_WRAPPER --> WRAPPER_INST["wrapper=ddp_instance"]
        ADD_WRAPPER --> CONTEXT["parallel_context"]
        
        TRAINER["oslo.Trainer"] --> DDP_CONFIG["Data Parallel Config"]
        DDP_CONFIG --> STRATEGY_SELECT["Strategy Selection"]
    end
    
    subgraph "Model Enhancement"
        ORIG_MODEL["Original Model"] --> DDP_WRAPPER["DDP Wrapper"]
        DDP_WRAPPER --> ENHANCED_MODEL["Enhanced Model"]
        ENHANCED_MODEL --> TRAINING["Training Loop"]
    end
```

**Sources:** [oslo/torch/nn/parallel/data_parallel/data_parallel.py:82-86](), [oslo/torch/nn/parallel/data_parallel/data_parallel.py:120-125]()

---

# Page: Expert Parallelism

# Expert Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/_C/csrc/expert_parallel_cuda_kernel.cu](oslo/torch/_C/csrc/expert_parallel_cuda_kernel.cu)
- [oslo/torch/_C/csrc/includes/block_reduce.h](oslo/torch/_C/csrc/includes/block_reduce.h)
- [oslo/torch/distributed/_initializers/initializer_expert.py](oslo/torch/distributed/_initializers/initializer_expert.py)
- [oslo/torch/nn/parallel/expert_parallel/__init__.py](oslo/torch/nn/parallel/expert_parallel/__init__.py)
- [oslo/torch/nn/parallel/expert_parallel/_ops.py](oslo/torch/nn/parallel/expert_parallel/_ops.py)
- [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py](oslo/torch/nn/parallel/expert_parallel/expert_parallel.py)
- [oslo/torch/nn/parallel/expert_parallel/experts.py](oslo/torch/nn/parallel/expert_parallel/experts.py)
- [oslo/torch/nn/parallel/expert_parallel/layers.py](oslo/torch/nn/parallel/expert_parallel/layers.py)
- [oslo/torch/nn/parallel/expert_parallel/mapping.py](oslo/torch/nn/parallel/expert_parallel/mapping.py)
- [oslo/torch/nn/parallel/expert_parallel/utils.py](oslo/torch/nn/parallel/expert_parallel/utils.py)
- [tests_deprecated/torch/nn/parallel/expert_parallel/gpt2/gpt2.py](tests_deprecated/torch/nn/parallel/expert_parallel/gpt2/gpt2.py)

</details>



Expert Parallelism enables efficient distributed training and inference of Mixture-of-Experts (MoE) models by distributing expert modules across multiple devices while using gating mechanisms to route tokens to the appropriate experts. This document covers OSLO's Expert Parallelism implementation, including token routing, expert distribution, and communication patterns.

For tensor-based parallelization strategies, see [Tensor Parallelism](#2.1). For layer-based distribution, see [Pipeline Parallelism](#2.2).

## Core Concepts

Expert Parallelism implements the Mixture-of-Experts pattern where:
- A **gating function** determines which expert(s) each token should be processed by
- **Experts** are specialized sub-networks distributed across devices  
- **Token routing** dispatches tokens to appropriate experts via all-to-all communication
- **Load balancing** ensures experts receive roughly equal numbers of tokens

The system supports both **top-1** (each token goes to one expert) and **top-2** (each token goes to two experts) gating strategies with configurable capacity factors and dropout policies.

**Sources:** [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:74-104](), [oslo/torch/nn/parallel/expert_parallel/layers.py:327-401]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Expert Parallelism System"
        EP["ExpertParallel()"] --> IEP["_ExpertParallel"]
        IEP --> EPM["ExpertParallelMapping"]
        IEP --> FRONT["ExpertParallelFrontBlock"]
        IEP --> BEHIND["ExpertParallelBehindBlock"]
        
        subgraph "Token Routing"
            GATE["TopKGate"] --> DISP["Token Dispatch"]
            DISP --> A2A1["AllToAll Communication"]
        end
        
        subgraph "Expert Computation" 
            EXPERTS["Experts Module"]
            A2A1 --> EXPERTS
            EXPERTS --> A2A2["AllToAll Communication"]
        end
        
        subgraph "Output Combination"
            A2A2 --> COMB["Token Combine"]
            COMB --> OUT["Final Output"]
        end
        
        FRONT --> GATE
        BEHIND --> COMB
        
        subgraph "Communication Primitives"
            A2A_OP["AllToAll"]
            DISP_OP["EPDispatch"] 
            COMB_OP["EPCombine"]
        end
        
        A2A1 -.-> A2A_OP
        A2A2 -.-> A2A_OP
    end
    
    subgraph "Parallel Context"
        PC["ParallelContext"]
        PC --> EP
    end
```

**Expert Parallelism Architecture:** Shows the main components and data flow from token routing through expert computation to output combination.

**Sources:** [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:30-68](), [oslo/torch/nn/parallel/expert_parallel/layers.py:431-632]()

## Key Components

### ExpertParallel Wrapper

The `ExpertParallel` function provides the main public API for applying expert parallelism to transformer models:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_enc_experts` | `int` or `dict` | Number of experts for encoder layers |
| `num_dec_experts` | `int` or `dict` | Number of experts for decoder layers |
| `top_k` | `int` | Number of experts per token (1 or 2) |
| `capacity_factor_train` | `float` | Expert capacity multiplier during training |
| `capacity_factor_eval` | `float` | Expert capacity multiplier during evaluation |
| `use_residual` | `bool` | Enable residual connections |

The wrapper transforms linear layers in transformer blocks into expert-parallel equivalents by replacing them with `ExpertParallelFrontBlock` and `ExpertParallelBehindBlock` pairs.

**Sources:** [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:30-44](), [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:361-388]()

### TopKGate Implementation

The `TopKGate` class implements the core gating mechanism:

```mermaid
graph TD
    INPUT["Input Tokens"] --> WG["Linear Gate (wg)"]
    WG --> LOGITS["Expert Logits"]
    
    subgraph "Gating Strategy"
        LOGITS --> SOFT["Softmax"]
        LOGITS --> NOISE["Noise Addition"]
        NOISE --> SELECT["Expert Selection"]
    end
    
    SELECT --> MASK["Expert Mask"]
    SOFT --> WEIGHTS["Combine Weights"]
    
    subgraph "Capacity Management" 
        CAP["Capacity Calculation"]
        DROP["Token Dropping"]
        MASK --> CAP
        CAP --> DROP
    end
    
    subgraph "Output"
        WEIGHTS --> COMB_W["combine_weights"]
        DROP --> DISP_M["dispatch_mask"] 
        LOSS["l_aux (load balance loss)"]
    end
```

**TopKGate Token Routing Flow:** Shows how input tokens are processed through gating to produce routing decisions and load balancing loss.

The gate supports multiple noise policies for exploration:
- **Jitter**: Multiplicative noise applied to inputs  
- **RSample**: Gumbel noise for expert selection
- **Gaussian**: Normal distribution noise

**Sources:** [oslo/torch/nn/parallel/expert_parallel/layers.py:327-401](), [oslo/torch/nn/parallel/expert_parallel/layers.py:121-324]()

## Expert Computation Flow

Expert computation follows a dispatch-compute-combine pattern implemented across front and behind blocks:

```mermaid
sequenceDiagram
    participant Input as "Input Tokens"
    participant Front as "ExpertParallelFrontBlock" 
    participant Gate as "TopKGate"
    participant Dispatch as "Token Dispatch"
    participant A2A1 as "AllToAll"
    participant Experts as "Experts"
    participant A2A2 as "AllToAll" 
    participant Behind as "ExpertParallelBehindBlock"
    participant Combine as "Token Combine"
    participant Output as "Output Tokens"
    
    Input->>Front: "tokens [S, D]"
    Front->>Gate: "gate(tokens)"
    Gate->>Front: "combine_weights, dispatch_mask"
    Front->>Dispatch: "einsum dispatch"
    Dispatch->>A2A1: "dispatched_input [E, C, D]"
    A2A1->>Experts: "distributed tokens"
    Experts->>A2A2: "expert_output [E, C, D]"
    A2A2->>Behind: "gathered outputs"
    Behind->>Combine: "einsum combine"
    Combine->>Output: "final tokens [S, D]"
```

**Expert Computation Sequence:** Shows the complete flow from input tokens through expert processing to final output, including communication steps.

### Front Block Processing

The `ExpertParallelFrontBlock` handles:
1. **Gate computation** to determine expert assignments
2. **Token dispatching** using einsum operations  
3. **AllToAll communication** to distribute tokens to expert devices
4. **Expert computation** on local expert modules

**Sources:** [oslo/torch/nn/parallel/expert_parallel/layers.py:431-544]()

### Behind Block Processing  

The `ExpertParallelBehindBlock` handles:
1. **AllToAll communication** to gather expert outputs
2. **Token combination** using weighted einsum operations
3. **Residual connections** if enabled
4. **Output reshaping** to match original input dimensions

**Sources:** [oslo/torch/nn/parallel/expert_parallel/layers.py:548-632]()

## Communication Patterns

Expert Parallelism relies on efficient all-to-all communication implemented in the `AllToAll` autograd function:

| Operation | Direction | Purpose |
|-----------|-----------|---------|
| **Forward AllToAll** | Dispatch → Experts | Distribute tokens to expert devices |
| **Backward AllToAll** | Experts → Combine | Gather expert outputs for combination |
| **Gradient AllToAll** | Automatic | Handle gradient flow in reverse direction |

The system also provides optimized CUDA kernels for dispatch and combine operations via `EPDispatch` and `EPCombine` functions when available.

**Sources:** [oslo/torch/nn/parallel/expert_parallel/_ops.py:11-28](), [oslo/torch/nn/parallel/expert_parallel/_ops.py:30-103]()

## Load Balancing and Capacity Management

Expert Parallelism implements several mechanisms to ensure balanced expert utilization:

### Capacity Calculation
```
capacity = ceil((num_tokens / num_experts) * capacity_factor)
capacity = max(capacity, min_capacity)
```

### Load Balancing Loss
The auxiliary loss encourages even token distribution:
```
l_aux = sum(mean_expert_probability * mean_expert_assignment) * num_experts
```

### Token Dropping
When expert capacity is exceeded, tokens are dropped based on:
- **Random Token Selection (RTS)**: Adds randomness to token selection
- **Capacity constraints**: Tokens exceeding capacity are dropped if `drop_tokens=True`

**Sources:** [oslo/torch/nn/parallel/expert_parallel/layers.py:98-108](), [oslo/torch/nn/parallel/expert_parallel/layers.py:169-173]()

## Expert Mapping System

The `ExpertParallelMapping` class determines which layers in a transformer model should be converted to expert-parallel versions:

```mermaid
graph TD
    subgraph "Model Analysis"
        MODEL["Input Model"] --> SEARCH["ExpertParallelMapping.search()"]
        SEARCH --> INFO["ExpertParallelInfo"]
    end
    
    subgraph "Mapping Types"
        FRONT_MAP["Front Mapping"]
        BEHIND_MAP["Behind Mapping"] 
        INFO --> FRONT_MAP
        INFO --> BEHIND_MAP
    end
    
    subgraph "Layer Transformation"
        FRONT_MAP --> FRONT_BLOCK["ExpertParallelFrontBlock"]
        BEHIND_MAP --> BEHIND_BLOCK["ExpertParallelBehindBlock"]
    end
    
    subgraph "Expert Configuration"
        LAYER_ID["Layer ID Extraction"]
        ROLE["Encoder/Decoder Role"]
        EXPERTS_NUM["Number of Experts"]
    end
```

**Expert Mapping System:** Shows how the mapping system analyzes model structure and determines expert parallelization strategy.

The mapping supports:
- **Layer-specific expert counts** via dictionaries
- **Encoder/decoder differentiation** for sequence-to-sequence models  
- **Reverse parameter handling** for transposed weight matrices

**Sources:** [oslo/torch/nn/parallel/expert_parallel/mapping.py:36-169](), [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:227-281]()

## Performance Optimizations

### CUDA Kernel Integration
OSLO provides optimized CUDA kernels for expert operations:
- **Dispatch kernels** for efficient token routing
- **Combine kernels** for weighted output combination  
- **Block reduce operations** for load balancing computations

### Memory Management
- **Expert weight distribution** across devices reduces memory footprint
- **Capacity-based allocation** prevents out-of-memory errors
- **Gradient synchronization** only for non-expert parameters

**Sources:** [oslo/torch/_C/csrc/expert_parallel_cuda_kernel.cu:578-686](), [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:491-516]()

## Configuration Example

```python
from oslo.torch.nn.parallel.expert_parallel import ExpertParallel

# Configure expert parallelism
model = ExpertParallel(
    module=transformer_model,
    parallel_context=parallel_context,
    num_enc_experts=8,  # 8 experts for encoder
    num_dec_experts=4,  # 4 experts for decoder  
    top_k=2,           # Top-2 gating
    capacity_factor_train=1.25,
    capacity_factor_eval=2.0,
    use_residual=True,
    drop_tokens=True
)
```

**Sources:** [oslo/torch/nn/parallel/expert_parallel/expert_parallel.py:96-103]()

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/utils/checkpoint/activation_checkpointing.py](oslo/torch/utils/checkpoint/activation_checkpointing.py)
- [oslo/transformers/oslo_init.py](oslo/transformers/oslo_init.py)
- [oslo/transformers/profiler.py](oslo/transformers/profiler.py)
- [oslo/transformers/tasks/data_albert_pretraining.py](oslo/transformers/tasks/data_albert_pretraining.py)
- [oslo/transformers/tasks/data_bart_pretraining.py](oslo/transformers/tasks/data_bart_pretraining.py)
- [oslo/transformers/tasks/data_base.py](oslo/transformers/tasks/data_base.py)
- [oslo/transformers/tasks/data_bert_pretraining.py](oslo/transformers/tasks/data_bert_pretraining.py)
- [oslo/transformers/tasks/data_causal_lm.py](oslo/transformers/tasks/data_causal_lm.py)
- [oslo/transformers/tasks/data_masked_lm.py](oslo/transformers/tasks/data_masked_lm.py)
- [oslo/transformers/tasks/data_sequence_classification.py](oslo/transformers/tasks/data_sequence_classification.py)
- [oslo/transformers/tasks/data_summarization.py](oslo/transformers/tasks/data_summarization.py)
- [oslo/transformers/tasks/data_t5_pretraining.py](oslo/transformers/tasks/data_t5_pretraining.py)
- [oslo/transformers/tasks/data_token_classification.py](oslo/transformers/tasks/data_token_classification.py)
- [oslo/transformers/tasks/data_utils.py](oslo/transformers/tasks/data_utils.py)
- [oslo/transformers/trainer.py](oslo/transformers/trainer.py)
- [oslo/transformers/training_args.py](oslo/transformers/training_args.py)
- [tests_deprecated/transformers/trainer/test_trainer_basic.py](tests_deprecated/transformers/trainer/test_trainer_basic.py)
- [tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py](tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py)
- [tests_deprecated/transformers/trainer/test_trainer_reload.py](tests_deprecated/transformers/trainer/test_trainer_reload.py)
- [tests_deprecated/transformers/trainer/test_trainer_tp_1d.py](tests_deprecated/transformers/trainer/test_trainer_tp_1d.py)

</details>



The Training Framework provides a comprehensive training infrastructure for distributed deep learning with automatic integration of OSLO's parallelization strategies. It orchestrates the entire training process from data loading and model initialization to distributed training and checkpointing.

For details about specific parallelization strategies that integrate with the training framework, see [Parallelization Strategies](#2). For information about the underlying distributed operations, see [Distributed Operations](#6.1).

## Training Framework Architecture

The training framework consists of four main components that work together to orchestrate distributed training:

```mermaid
graph TB
    subgraph "Configuration Layer"
        TA["TrainingArguments<br/>Core training parameters"]
        OTC["OsloTrainerConfig<br/>Parallelization settings"]
        JSON["oslo_config.json<br/>Configuration files"]
    end
    
    subgraph "Training Orchestration"
        TRAINER["Trainer<br/>Main training loop"]
        PC["ParallelContext<br/>Distributed coordination"]
    end
    
    subgraph "Data Processing Pipeline"
        PROC["Task Processors<br/>ProcessorForCausalLM<br/>ProcessorForSequenceClassification<br/>ProcessorForT5Pretraining"]
        COLL["Data Collators<br/>DataCollatorForCausalLM<br/>DataCollatorForSequenceClassification"]
    end
    
    subgraph "Model Integration"
        MW["Model Wrappers<br/>TensorParallel<br/>PipelineParallel<br/>DistributedDataParallel"]
        AC["ActivationCheckpointing<br/>Memory optimization"]
    end
    
    JSON --> OTC
    OTC --> TA
    TA --> TRAINER
    
    TRAINER --> PC
    TRAINER --> PROC
    TRAINER --> MW
    TRAINER --> AC
    
    PROC --> COLL
    PC --> MW
    
    style TRAINER fill:#e1f5fe
    style TA fill:#f3e5f5
    style PC fill:#fff3e0
```

**Sources:** [oslo/transformers/trainer.py:91-216](), [oslo/transformers/training_args.py:20-461](), [oslo/transformers/oslo_init.py:129-446]()

## Core Training Components

### Trainer Class

The `Trainer` class serves as the central orchestrator for distributed training, managing the entire training lifecycle:

```mermaid
graph LR
    subgraph "Trainer Initialization"
        INIT["__init__()"]
        ARGS["TrainingArguments"]
        MODEL["PyTorch Model"]
        DATA["train_dataset<br/>eval_dataset"]
        COLLATOR["data_collator"]
    end
    
    subgraph "Training Loop Methods"
        TRAIN["train()"]
        STEP["training_step()"]
        EVAL["evaluate()"]
        SAVE["save_model()"]
    end
    
    subgraph "Internal State"
        STATE["TrainerState<br/>global_step, epoch"]
        CONTROL["TrainerControl<br/>should_save, should_log"]
        CALLBACK["CallbackHandler<br/>training callbacks"]
    end
    
    INIT --> TRAIN
    ARGS --> INIT
    MODEL --> INIT
    DATA --> INIT
    COLLATOR --> INIT
    
    TRAIN --> STEP
    TRAIN --> EVAL
    TRAIN --> SAVE
    
    TRAIN --> STATE
    TRAIN --> CONTROL
    TRAIN --> CALLBACK
    
    style TRAIN fill:#e1f5fe
    style INIT fill:#f3e5f5
```

**Sources:** [oslo/transformers/trainer.py:91-216](), [oslo/transformers/trainer.py:217-568]()

### TrainingArguments Configuration

The `TrainingArguments` dataclass centralizes all training configuration and automatically initializes OSLO features:

| Configuration Category | Key Parameters | Purpose |
|------------------------|----------------|---------|
| **Training Control** | `num_train_epochs`, `max_steps`, `gradient_accumulation_steps` | Control training duration and batch processing |
| **Optimization** | `learning_rate`, `weight_decay`, `optim`, `lr_scheduler_type` | Configure optimizer and learning rate scheduling |
| **Evaluation** | `evaluation_strategy`, `eval_steps`, `metric_for_best_model` | Control evaluation timing and metrics |
| **Mixed Precision** | `fp16`, `bf16` | Enable automatic mixed precision training |
| **OSLO Integration** | `oslo_config_path_or_dict` | Path to OSLO parallelization configuration |
| **Checkpointing** | `save_steps`, `save_strategy`, `load_best_model_at_end` | Control model saving and loading |

**Sources:** [oslo/transformers/training_args.py:157-353](), [oslo/transformers/training_args.py:430-436]()

## Configuration System Integration

The training framework automatically initializes OSLO's parallelization features through a hierarchical configuration system:

```mermaid
graph TD
    subgraph "Configuration Flow"
        JSON["oslo_config.json<br/>{parallelization configs}"]
        OTC["OsloTrainerConfig<br/>validate and parse config"]
        INIT["init_oslo_features()<br/>create ParallelContext"]
        TA["TrainingArguments<br/>integrate with training params"]
    end
    
    subgraph "Parallel Components Created"
        PC["ParallelContext<br/>process group coordination"]
        MW["model_wrappers[]<br/>TensorParallel<br/>PipelineParallel"]
        AC["ActivationCheckpointing<br/>memory optimization"]
    end
    
    JSON --> OTC
    OTC --> INIT
    INIT --> PC
    INIT --> MW
    TA --> PC
    TA --> MW
    TA --> AC
    
    style OTC fill:#e1f5fe
    style INIT fill:#f3e5f5
    style PC fill:#fff3e0
```

**Sources:** [oslo/transformers/oslo_init.py:348-445](), [oslo/transformers/training_args.py:430-436]()

## Data Processing Pipeline

The framework provides specialized processors and collators for different NLP tasks, each handling task-specific data transformations:

| Task Type | Processor Class | Collator Class | Purpose |
|-----------|----------------|----------------|---------|
| **Causal LM** | `ProcessorForCausalLM` | `DataCollatorForCausalLM` | GPT-style autoregressive language modeling |
| **Sequence Classification** | `ProcessorForSequenceClassification` | `DataCollatorForSequenceClassification` | BERT-style text classification |
| **Token Classification** | `ProcessorForTokenClassification` | `DataCollatorForTokenClassification` | Named entity recognition, POS tagging |
| **BART Pretraining** | `ProcessorForBartPretraining` | `DataCollatorForBartPretraining` | Text infilling and sentence permutation |
| **T5 Pretraining** | `ProcessorForT5Pretraining` | `DataCollatorForT5Pretraining` | Span corruption pretraining |

**Sources:** [oslo/transformers/tasks/data_causal_lm.py:14-89](), [oslo/transformers/tasks/data_sequence_classification.py:19-88](), [oslo/transformers/tasks/data_bart_pretraining.py:29-358]()

### Data Processing Flow

```mermaid
graph LR
    subgraph "Raw Data"
        TEXT["Raw text or<br/>structured data"]
    end
    
    subgraph "Processing Stage"
        PROC["Task-specific<br/>Processor<br/>tokenization, chunking"]
        BUFFER["Internal buffer<br/>for sequence assembly"]
    end
    
    subgraph "Batching Stage"
        COLL["Data Collator<br/>padding, masking,<br/>special token handling"]
        BATCH["Training batch<br/>ready for model"]
    end
    
    TEXT --> PROC
    PROC --> BUFFER
    BUFFER --> PROC
    PROC --> COLL
    COLL --> BATCH
    
    style PROC fill:#e1f5fe
    style COLL fill:#f3e5f5
```

**Sources:** [oslo/transformers/tasks/data_base.py:12-26](), [oslo/transformers/tasks/data_causal_lm.py:21-61]()

## Training Lifecycle and Integration

The training framework coordinates with OSLO's parallelization strategies throughout the training lifecycle:

```mermaid
graph TD
    subgraph "Initialization Phase"
        LOAD_ARGS["Load TrainingArguments<br/>oslo_config integration"]
        INIT_PARALLEL["Initialize ParallelContext<br/>setup process groups"]
        WRAP_MODEL["Apply model wrappers<br/>TensorParallel, PipelineParallel"]
    end
    
    subgraph "Training Loop"
        BATCH["Get training batch<br/>from DataLoader"]
        FORWARD["training_step()<br/>model forward pass"]
        BACKWARD["loss.backward()<br/>gradient computation"]
        STEP_OPT["optimizer.step()<br/>parameter updates"]
        CHECKPOINT["Conditional save<br/>_save_checkpoint()"]
    end
    
    subgraph "Distributed Coordination"
        SYNC["Gradient synchronization<br/>across parallel groups"]
        REDUCE["All-reduce operations<br/>for data parallel training"]
        PIPELINE["Pipeline communication<br/>for pipeline parallel"]
    end
    
    LOAD_ARGS --> INIT_PARALLEL
    INIT_PARALLEL --> WRAP_MODEL
    WRAP_MODEL --> BATCH
    
    BATCH --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> SYNC
    SYNC --> REDUCE
    REDUCE --> STEP_OPT
    STEP_OPT --> CHECKPOINT
    CHECKPOINT --> BATCH
    
    FORWARD -.-> PIPELINE
    PIPELINE -.-> BACKWARD
    
    style FORWARD fill:#e1f5fe
    style SYNC fill:#f3e5f5
    style WRAP_MODEL fill:#fff3e0
```

**Sources:** [oslo/transformers/trainer.py:217-294](), [oslo/transformers/trainer.py:570-611](), [oslo/transformers/trainer.py:739-843]()

### Checkpoint Management

The trainer handles distributed checkpointing with special consideration for different parallelization strategies:

```mermaid
graph LR
    subgraph "Save Operations"
        SAVE_MODEL["save_model()<br/>model state dict"]
        SAVE_OPT["Save optimizer<br/>with ZeRO consolidation"]
        SAVE_STATE["Save TrainerState<br/>global_step, metrics"]
        SAVE_RNG["Save RNG states<br/>for reproducibility"]
    end
    
    subgraph "Load Operations"
        LOAD_MODEL["_load_from_checkpoint()<br/>model weights"]
        LOAD_OPT["_load_optimizer_and_scheduler()<br/>optimizer state"]
        LOAD_STATE["Load TrainerState<br/>resume training"]
        LOAD_RNG["_load_rng_state()<br/>restore randomness"]
    end
    
    subgraph "Parallel Considerations"
        PARALLEL_SAVE["Parallel model saving<br/>from_parallelized()"]
        ZERO_CONSOL["ZeRO optimizer<br/>consolidate_state_dict()"]
        RANK_FILTER["Save only on<br/>should_save ranks"]
    end
    
    SAVE_MODEL --> PARALLEL_SAVE
    SAVE_OPT --> ZERO_CONSOL
    SAVE_STATE --> RANK_FILTER
    
    PARALLEL_SAVE --> LOAD_MODEL
    ZERO_CONSOL --> LOAD_OPT
    RANK_FILTER --> LOAD_STATE
    
    style PARALLEL_SAVE fill:#e1f5fe
    style ZERO_CONSOL fill:#f3e5f5
```

**Sources:** [oslo/transformers/trainer.py:739-818](), [oslo/transformers/trainer.py:844-883](), [oslo/transformers/trainer.py:613-667]()

## Performance Optimization Features

The training framework includes several performance optimization features that integrate with OSLO's parallel training:

| Feature | Implementation | Integration Point |
|---------|---------------|-------------------|
| **Gradient Checkpointing** | `ActivationCheckpointing` wrapper | Applied during model wrapping [trainer.py:269-274]() |
| **Mixed Precision** | Automatic via `fp16`/`bf16` flags | Integrated in training step [trainer.py:606-609]() |
| **FLOPS Profiling** | `FlopsProfiler` for performance analysis | Conditional profiling during training [trainer.py:420-520]() |
| **Memory Tracking** | `TrainerMemoryTracker` for monitoring | Continuous monitoring throughout training [trainer.py:123-125]() |
| **ZeRO Optimizer** | Integrated data parallel training | Automatic via OSLO configuration [trainer.py:748-753]() |

**Sources:** [oslo/transformers/trainer.py:268-275](), [oslo/transformers/trainer.py:420-520](), [oslo/transformers/profiler.py:25-539]()

---

# Page: Trainer and Training Arguments

# Trainer and Training Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/utils/checkpoint/activation_checkpointing.py](oslo/torch/utils/checkpoint/activation_checkpointing.py)
- [oslo/transformers/oslo_init.py](oslo/transformers/oslo_init.py)
- [oslo/transformers/profiler.py](oslo/transformers/profiler.py)
- [oslo/transformers/trainer.py](oslo/transformers/trainer.py)
- [oslo/transformers/training_args.py](oslo/transformers/training_args.py)
- [tests_deprecated/transformers/trainer/test_trainer_basic.py](tests_deprecated/transformers/trainer/test_trainer_basic.py)
- [tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py](tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py)
- [tests_deprecated/transformers/trainer/test_trainer_reload.py](tests_deprecated/transformers/trainer/test_trainer_reload.py)
- [tests_deprecated/transformers/trainer/test_trainer_tp_1d.py](tests_deprecated/transformers/trainer/test_trainer_tp_1d.py)

</details>



This document covers OSLO's training framework, specifically the `Trainer` class and `TrainingArguments` configuration system. These components orchestrate the entire training process, including distributed coordination, model parallelization, and optimization workflows.

For information about specific parallelization strategies that the Trainer coordinates, see [Parallelization Strategies](#2). For details about data processing components used by the Trainer, see [Data Processing](#3.2).

## Training System Architecture

The OSLO training framework centers around two main classes: `TrainingArguments` for configuration and `Trainer` for execution orchestration. The system integrates tightly with OSLO's parallelization features through the `ParallelContext` and model wrapper system.

```mermaid
graph TB
    subgraph "Configuration Layer"
        TA["TrainingArguments<br/>(training_args.py)"]
        OTC["OsloTrainerConfig<br/>(oslo_init.py)"]
        INIT["init_oslo_features()<br/>(oslo_init.py)"]
    end
    
    subgraph "Training Orchestration"
        TRAINER["Trainer<br/>(trainer.py)"]
        PC["ParallelContext<br/>(parallel_context)"]
        MW["model_wrappers<br/>(List of wrapper classes)"]
    end
    
    subgraph "Training Components"
        MODEL["user_model<br/>(nn.Module)"]
        OPT["optimizer<br/>(torch.optim)"]
        SCHED["lr_scheduler<br/>(torch.optim.lr_scheduler)"]
        DL["train_dataloader<br/>(DataLoader)"]
    end
    
    subgraph "Parallelization Wrappers"
        TP["TensorParallel"]
        PP["PipelineParallel"] 
        DP["DistributedDataParallel"]
        ZRO["ZeroRedundancyOptimizer"]
    end
    
    TA --> OTC
    OTC --> INIT
    INIT --> PC
    INIT --> MW
    
    TA --> TRAINER
    PC --> TRAINER
    MW --> TRAINER
    
    TRAINER --> MODEL
    TRAINER --> OPT
    TRAINER --> SCHED
    TRAINER --> DL
    
    MW --> TP
    MW --> PP
    MW --> DP
    MW --> ZRO
    
    TP --> MODEL
    PP --> MODEL
    DP --> MODEL
```

**Training Framework Architecture**

This diagram shows how `TrainingArguments` drives the configuration of OSLO features through `OsloTrainerConfig`, which then initializes the `ParallelContext` and model wrappers that the `Trainer` uses to coordinate distributed training.

Sources: [oslo/transformers/training_args.py:375-379](), [oslo/transformers/oslo_init.py:348-445](), [oslo/transformers/trainer.py:91-216]()

## TrainingArguments Configuration

The `TrainingArguments` class serves as the central configuration hub for all training parameters, extending standard training arguments with OSLO-specific parallelization features.

### Core Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `output_dir` | str | required | Directory for model outputs and checkpoints |
| `per_device_train_batch_size` | int | 8 | Batch size per device for training |
| `per_device_eval_batch_size` | int | 8 | Batch size per device for evaluation |
| `gradient_accumulation_steps` | int | 1 | Steps to accumulate gradients before update |
| `learning_rate` | float | 5e-5 | Initial learning rate for optimizer |
| `num_train_epochs` | float | 3.0 | Total number of training epochs |
| `max_steps` | int | -1 | Maximum training steps (overrides epochs) |

### OSLO-Specific Configuration

The key OSLO extension is the `oslo_config_path_or_dict` parameter, which accepts either a file path to a JSON configuration or a dictionary containing parallelization settings:

```mermaid
graph LR
    subgraph "TrainingArguments.__post_init__()"
        CONFIG["oslo_config_path_or_dict<br/>(str or dict)"]
        OTC["OsloTrainerConfig(config)<br/>(oslo_init.py:197)"]
        INIT["init_oslo_features(oslo_config)<br/>(oslo_init.py:348)"]
    end
    
    subgraph "Initialization Outputs"
        PC_OUT["parallel_context<br/>(ParallelContext)"]
        MW_OUT["model_wrappers<br/>(List[wrapper_class])"]
        OC_OUT["oslo_config<br/>(OsloTrainerConfig)"]
    end
    
    CONFIG --> OTC
    OTC --> INIT
    INIT --> PC_OUT
    INIT --> MW_OUT
    OTC --> OC_OUT
    
    PC_OUT --> ASSIGN["self.parallel_context"]
    MW_OUT --> ASSIGN2["self.model_wrappers"]
    OC_OUT --> ASSIGN3["self.oslo_config"]
```

**TrainingArguments Configuration Flow**

The configuration system processes OSLO settings during `__post_init__()` to establish the distributed environment and determine which model wrappers to apply.

Sources: [oslo/transformers/training_args.py:355-379](), [oslo/transformers/training_args.py:430-436]()

### Configuration Example

```python
oslo_config = {
    "data_parallelism": {
        "enable": True,
        "parallel_size": 2,
        "zero_stage": 2
    },
    "tensor_parallelism": {
        "enable": True,
        "parallel_size": 2,
        "parallel_mode": "1d"
    }
}

args = TrainingArguments(
    output_dir="./output",
    oslo_config_path_or_dict=oslo_config,
    per_device_train_batch_size=8,
    gradient_accumulation_steps=4
)
```

Sources: [tests_deprecated/transformers/trainer/test_trainer_tp_1d.py:42-54](), [tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py:19-31]()

## Trainer Class Implementation

The `Trainer` class orchestrates the entire training process, managing model wrapping, distributed coordination, optimization, and checkpointing.

### Initialization and Model Wrapping

```mermaid
graph TB
    subgraph "Trainer.__init__()"
        ARGS["args: TrainingArguments"]
        MODEL["model: nn.Module"]
        PC_MW["parallel_context, model_wrappers<br/>from args"]
    end
    
    subgraph "Model Preparation Flow"
        CHECK["len(model_wrappers) > 0?"]
        WRAP["_wrap_model(model_wrappers)<br/>(trainer.py:275)"]
        DEVICE["model.to(device)"]
        FINAL["self.model"]
    end
    
    subgraph "Training Setup"
        OPT_SCHED["create_optimizer_and_scheduler()<br/>(trainer.py:294)"]
        CALLBACKS["CallbackHandler<br/>(trainer.py:176-179)"]
        STATE["TrainerState<br/>(trainer.py:197-201)"]
    end
    
    ARGS --> PC_MW
    MODEL --> CHECK
    PC_MW --> CHECK
    
    CHECK -->|"Yes"| WRAP
    CHECK -->|"No"| DEVICE
    WRAP --> FINAL
    DEVICE --> FINAL
    
    FINAL --> OPT_SCHED
    FINAL --> CALLBACKS
    FINAL --> STATE
```

**Trainer Initialization Flow**

The Trainer determines whether to apply OSLO model wrappers based on the configuration, then sets up the training infrastructure.

Sources: [oslo/transformers/trainer.py:92-216](), [oslo/transformers/trainer.py:275]()

### Training Loop Architecture

The core training loop in `Trainer.train()` implements a sophisticated distributed training workflow:

```mermaid
graph TB
    subgraph "Training Loop Components"
        DATALOADER["get_train_dataloader()<br/>(trainer.py:228)"]
        BATCH_CALC["Calculate batch sizes<br/>total_train_batch_size"]
        STEPS_CALC["Calculate training steps<br/>max_steps, num_train_epochs"]
    end
    
    subgraph "Model Wrapping Phase"
        GRAD_CKPT["ActivationCheckpointing?<br/>(trainer.py:269-274)"]
        WRAP_MODEL["_wrap_model(model_wrappers)<br/>(trainer.py:275)"]
        PROFILER["FlopsProfiler setup<br/>(trainer.py:280-281)"]
    end
    
    subgraph "Training Step Execution"
        STEP_LOOP["for step, inputs in enumerate(epoch_iterator)"]
        TRAINING_STEP["training_step(model, inputs)<br/>(trainer.py:570-611)"]
        BACKWARD["loss.backward() or scaler.scale(loss).backward()"]
        OPTIMIZER_STEP["optimizer.step(), lr_scheduler.step()"]
    end
    
    subgraph "Checkpoint and Evaluation"
        LOG_SAVE_EVAL["_maybe_log_save_evaluate()<br/>(trainer.py:668-701)"]
        SAVE_CKPT["_save_checkpoint()<br/>(trainer.py:739-818)"]
    end
    
    DATALOADER --> BATCH_CALC
    BATCH_CALC --> STEPS_CALC
    STEPS_CALC --> GRAD_CKPT
    
    GRAD_CKPT --> WRAP_MODEL
    WRAP_MODEL --> PROFILER
    PROFILER --> STEP_LOOP
    
    STEP_LOOP --> TRAINING_STEP
    TRAINING_STEP --> BACKWARD
    BACKWARD --> OPTIMIZER_STEP
    OPTIMIZER_STEP --> LOG_SAVE_EVAL
    
    LOG_SAVE_EVAL --> SAVE_CKPT
```

**Training Loop Execution Flow**

The training loop handles distributed batch size calculations, model wrapping, gradient accumulation, and coordinated checkpointing across all parallel processes.

Sources: [oslo/transformers/trainer.py:217-568](), [oslo/transformers/trainer.py:570-611]()

### Distributed Training Coordination

The Trainer integrates with OSLO's parallelization through several key mechanisms:

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| `parallel_context` | Coordinate process groups | [trainer.py:140, 237]() |
| `model_wrappers` | Apply parallelization strategies | [trainer.py:141, 275]() |
| `no_sync()` context | Control gradient synchronization | [trainer.py:444-456]() |
| `_nested_gather()` | Aggregate losses across processes | [trainer.py:673]() |

```mermaid
graph LR
    subgraph "Gradient Accumulation Control"
        CHECK_ACCUM["(step + 1) % gradient_accumulation_steps != 0"]
        NO_SYNC["model.no_sync():<br/>training_step()"]
        SYNC["training_step()<br/>(normal sync)"]
    end
    
    subgraph "Loss Aggregation"
        LOCAL_LOSS["tr_loss_step<br/>(per device)"]
        GATHER["_nested_gather(tr_loss)<br/>(trainer.py:673)"]
        MEAN_LOSS["tr_loss_scalar.mean()"]
    end
    
    CHECK_ACCUM -->|"True"| NO_SYNC
    CHECK_ACCUM -->|"False"| SYNC
    
    NO_SYNC --> LOCAL_LOSS
    SYNC --> LOCAL_LOSS
    LOCAL_LOSS --> GATHER
    GATHER --> MEAN_LOSS
```

**Distributed Training Coordination**

The Trainer manages gradient synchronization timing and loss aggregation across distributed processes.

Sources: [oslo/transformers/trainer.py:444-456](), [oslo/transformers/trainer.py:668-691]()

## Training Step Implementation

The `training_step()` method handles forward pass execution with support for both standard and pipeline parallelism:

```mermaid
graph TB
    subgraph "training_step() Method"
        INPUT["inputs: Dict[str, Tensor]"]
        PREPARE["_prepare_inputs(inputs)<br/>(trainer.py:591)"]
        MODE_CHECK["oslo_config.pipeline_parallelism?"]
    end
    
    subgraph "Pipeline Parallel Path"
        PP_LOSS["compute_pp_loss(model, inputs)<br/>(trainer.py:598)"]
        PP_AUTOCAST["autocast_smart_context_manager()"]
    end
    
    subgraph "Standard Path"
        STD_LOSS["compute_loss(model, inputs)<br/>(trainer.py:601)"]
        STD_AUTOCAST["autocast_smart_context_manager()"]
        GRAD_ACCUM["loss / gradient_accumulation_steps"]
        BACKWARD["loss.backward() or scaler.scale(loss).backward()"]
    end
    
    INPUT --> PREPARE
    PREPARE --> MODE_CHECK
    
    MODE_CHECK -->|"True"| PP_AUTOCAST
    MODE_CHECK -->|"False"| STD_AUTOCAST
    
    PP_AUTOCAST --> PP_LOSS
    STD_AUTOCAST --> STD_LOSS
    STD_LOSS --> GRAD_ACCUM
    GRAD_ACCUM --> BACKWARD
```

**Training Step Execution Paths**

The training step automatically selects between standard and pipeline parallel execution based on configuration.

Sources: [oslo/transformers/trainer.py:570-611]()

## Checkpointing and Model Persistence

The Trainer implements comprehensive checkpointing that handles both standard PyTorch models and OSLO parallelized models:

### Checkpoint Saving

```mermaid
graph TB
    subgraph "_save_checkpoint() Flow"
        FOLDER["checkpoint_folder = f'checkpoint-{global_step}'"]
        SAVE_MODEL["save_model(output_dir)<br/>(trainer.py:844-884)"]
        CONSOLIDATE["optimizer.consolidate_state_dict()<br/>(ZeRO stages < 2)"]
    end
    
    subgraph "Model Saving Logic"
        WRAPPER_CHECK["len(model_wrappers) > 0?"]
        PARALLEL_SAVE["model.save_pretrained()<br/>(parallelized)"]
        STANDARD_SAVE["unwrap_model(model).save_pretrained()<br/>(standard)"]
    end
    
    subgraph "State Saving"
        OPT_STATE["torch.save(optimizer.state_dict())"]
        SCHED_STATE["torch.save(lr_scheduler.state_dict())"]
        TRAINER_STATE["state.save_to_json()"]
        RNG_STATE["torch.save(rng_states)"]
    end
    
    FOLDER --> SAVE_MODEL
    SAVE_MODEL --> WRAPPER_CHECK
    SAVE_MODEL --> CONSOLIDATE
    
    WRAPPER_CHECK -->|"Yes"| PARALLEL_SAVE
    WRAPPER_CHECK -->|"No"| STANDARD_SAVE
    
    CONSOLIDATE --> OPT_STATE
    OPT_STATE --> SCHED_STATE
    SCHED_STATE --> TRAINER_STATE
    TRAINER_STATE --> RNG_STATE
```

**Checkpoint Saving Architecture**

The checkpointing system automatically handles differences between parallelized and standard models, ensuring consistent state persistence.

Sources: [oslo/transformers/trainer.py:739-818](), [oslo/transformers/trainer.py:844-884]()

### Checkpoint Loading

The loading process mirrors the saving logic with automatic detection of parallelized checkpoints:

```mermaid
graph LR
    subgraph "Loading Process"
        CKPT_PATH["resume_from_checkpoint<br/>(path)"]
        LOAD_MODEL["_load_from_checkpoint()<br/>(trainer.py:613-628)"]
        LOAD_OPT["_load_optimizer_and_scheduler()<br/>(trainer.py:819-843)"]
    end
    
    subgraph "Model Loading Branch"
        WRAPPER_CHECK2["len(model_wrappers) > 0?"]
        PARALLEL_LOAD["model.from_parallelized()"]
        STANDARD_LOAD["torch.load() + load_state_dict()"]
    end
    
    CKPT_PATH --> LOAD_MODEL
    LOAD_MODEL --> WRAPPER_CHECK2
    LOAD_MODEL --> LOAD_OPT
    
    WRAPPER_CHECK2 -->|"Yes"| PARALLEL_LOAD
    WRAPPER_CHECK2 -->|"No"| STANDARD_LOAD
```

**Checkpoint Loading Flow**

The system automatically detects whether a checkpoint contains parallelized model state and uses the appropriate loading method.

Sources: [oslo/transformers/trainer.py:613-628](), [oslo/transformers/trainer.py:819-843]()

## Integration with OSLO Features

### Performance Profiling

The Trainer integrates with OSLO's `FlopsProfiler` for detailed performance analysis:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `use_flops_profiler` | Enable FLOPS profiling | True |
| `flops_profiler_profile_step` | Step to capture profile | 1000 |
| `flops_profiler_module_depth` | Module depth to analyze | -1 (all) |
| `flops_profiler_top_modules` | Number of top modules to show | 3 |

Sources: [oslo/transformers/training_args.py:336-353](), [oslo/transformers/trainer.py:280-281, 420-425, 441-442, 466-467, 512-520]()

### Memory Management

The system includes comprehensive memory tracking and optimization:

- `TrainerMemoryTracker` for monitoring memory usage
- Integration with gradient checkpointing via `ActivationCheckpointing`
- Support for mixed precision training (fp16/bf16)
- CPU offloading for ZeRO optimizer states

Sources: [oslo/transformers/trainer.py:123-125](), [oslo/transformers/trainer.py:269-274](), [oslo/transformers/training_args.py:314-323]()

### Evaluation and Metrics

The Trainer provides built-in evaluation capabilities with distributed coordination:

```mermaid
graph LR
    subgraph "Evaluation Flow"
        EVAL_TRIGGER["control.should_evaluate"]
        EVAL_METHOD["evaluate()<br/>(trainer.py:905-971)"]
        EVAL_LOOP["evaluation_loop()"]
        COMPUTE_METRICS["compute_metrics()"]
    end
    
    subgraph "Metric Aggregation"
        LOCAL_PRED["local predictions"]
        GATHER_PRED["distributed_concat()"]
        FINAL_METRICS["aggregated metrics"]
    end
    
    EVAL_TRIGGER --> EVAL_METHOD
    EVAL_METHOD --> EVAL_LOOP
    EVAL_LOOP --> LOCAL_PRED
    LOCAL_PRED --> GATHER_PRED
    GATHER_PRED --> COMPUTE_METRICS
    COMPUTE_METRICS --> FINAL_METRICS
```

**Evaluation and Metrics Flow**

The evaluation system automatically aggregates predictions across distributed processes before computing final metrics.

Sources: [oslo/transformers/trainer.py:905-971](), [oslo/transformers/trainer.py:668-701]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/transformers/tasks/data_albert_pretraining.py](oslo/transformers/tasks/data_albert_pretraining.py)
- [oslo/transformers/tasks/data_bart_pretraining.py](oslo/transformers/tasks/data_bart_pretraining.py)
- [oslo/transformers/tasks/data_base.py](oslo/transformers/tasks/data_base.py)
- [oslo/transformers/tasks/data_bert_pretraining.py](oslo/transformers/tasks/data_bert_pretraining.py)
- [oslo/transformers/tasks/data_causal_lm.py](oslo/transformers/tasks/data_causal_lm.py)
- [oslo/transformers/tasks/data_masked_lm.py](oslo/transformers/tasks/data_masked_lm.py)
- [oslo/transformers/tasks/data_sequence_classification.py](oslo/transformers/tasks/data_sequence_classification.py)
- [oslo/transformers/tasks/data_summarization.py](oslo/transformers/tasks/data_summarization.py)
- [oslo/transformers/tasks/data_t5_pretraining.py](oslo/transformers/tasks/data_t5_pretraining.py)
- [oslo/transformers/tasks/data_token_classification.py](oslo/transformers/tasks/data_token_classification.py)
- [oslo/transformers/tasks/data_utils.py](oslo/transformers/tasks/data_utils.py)

</details>



OSLO's data processing system provides a comprehensive pipeline for transforming raw text datasets into training-ready batches for various NLP tasks. This system handles tokenization, sequence chunking, task-specific preprocessing, and dynamic batching with appropriate data augmentations.

For information about the training framework that consumes this processed data, see [Trainer and Training Arguments](#3.1). For details about model implementations that work with these data processors, see [Model Implementations](#4).

## System Architecture

The data processing system follows a two-stage pipeline architecture with extensible task-specific components:

```mermaid
graph TB
    subgraph "Raw Data Sources"
        TXT["Text Files (.txt)"]
        JSON["JSON Files (.json)"]
        HF["HuggingFace Datasets"]
    end
    
    subgraph "Data Loading & Utilities"
        LU["load_corpora()"]
        SC["serialize_corpora()"]
        TT["train_tokenizer()"]
    end
    
    subgraph "Processing Stage"
        BP["BaseProcessor"]
        subgraph "Task-Specific Processors"
            PCL["ProcessorForCausalLM"]
            PBP["ProcessorForBertPretraining"]
            PSC["ProcessorForSequenceClassification"]
            PT5["ProcessorForT5Pretraining"]
            PTC["ProcessorForTokenClassification"]
            Others["+ 5 more processors"]
        end
    end
    
    subgraph "Batching Stage"
        subgraph "Data Collators"
            DCL["DataCollatorForCausalLM"]
            DBP["DataCollatorForBertPretraining"]
            DSC["DataCollatorForSequenceClassification"]
            DT5["DataCollatorForT5Pretraining"]
            DTC["DataCollatorForTokenClassification"]
            DOthers["+ 5 more collators"]
        end
    end
    
    subgraph "Training Framework"
        TR["Trainer"]
        DL["DataLoader"]
    end
    
    TXT --> LU
    JSON --> LU
    HF --> LU
    
    LU --> SC
    SC --> TT
    
    SC --> BP
    BP --> PCL
    BP --> PBP
    BP --> PSC
    BP --> PT5
    BP --> PTC
    BP --> Others
    
    PCL --> DCL
    PBP --> DBP
    PSC --> DSC
    PT5 --> DT5
    PTC --> DTC
    Others --> DOthers
    
    DCL --> DL
    DBP --> DL
    DSC --> DL
    DT5 --> DL
    DTC --> DL
    DOthers --> DL
    
    DL --> TR
```

**Sources:** [oslo/transformers/tasks/data_base.py:12-26](), [oslo/transformers/tasks/data_utils.py:181-194]()

## Base Processing Components

### BaseProcessor

The `BaseProcessor` class provides the foundation for all task-specific processors:

```mermaid
classDiagram
    class BaseProcessor {
        +PreTrainedTokenizerBase _tokenizer
        +int _max_seq_length
        +int _chunk_size
        +List _buffer
        +__init__(tokenizer, max_seq_length)
        +save_tokenizer(path)
        +__call__(examples)* Dict
    }
    
    class ProcessorForCausalLM {
        +__call__(examples) Dict
    }
    
    class ProcessorForBertPretraining {
        +__call__(examples) Dict
    }
    
    class ProcessorForT5Pretraining {
        +float mlm_probability
        +float mean_noise_span_length
        +compute_input_and_target_lengths()
    }
    
    BaseProcessor <|-- ProcessorForCausalLM
    BaseProcessor <|-- ProcessorForBertPretraining
    BaseProcessor <|-- ProcessorForT5Pretraining
```

Key features of the base processor:
- **Token Buffer Management**: Maintains a `_buffer` for accumulating tokens across examples [oslo/transformers/tasks/data_base.py:17]()
- **Chunking Strategy**: Uses `_chunk_size` to create fixed-length sequences [oslo/transformers/tasks/data_base.py:16]()
- **Tokenizer Integration**: Wraps `PreTrainedTokenizerBase` for consistent tokenization [oslo/transformers/tasks/data_base.py:14]()

**Sources:** [oslo/transformers/tasks/data_base.py:12-26]()

### Data Collator Pattern

Data collators handle dynamic batching and task-specific augmentations:

| Task Type | Collator Class | Key Features |
|-----------|----------------|--------------|
| Causal LM | `DataCollatorForCausalLM` | Simple padding, label cloning |
| BERT Pretraining | `DataCollatorForBertPretraining` | MLM + NSP, whole word masking |
| BART Pretraining | `DataCollatorForBartPretraining` | Text infilling, sentence permutation |
| T5 Pretraining | `DataCollatorForT5Pretraining` | Span masking with sentinel tokens |
| Sequence Classification | `DataCollatorForSequenceClassification` | Standard padding with attention masks |
| Token Classification | `DataCollatorForTokenClassification` | Label alignment with subword tokens |

**Sources:** [oslo/transformers/tasks/data_causal_lm.py:64-89](), [oslo/transformers/tasks/data_bert_pretraining.py:61-144](), [oslo/transformers/tasks/data_bart_pretraining.py:110-358]()

## Task-Specific Implementations

### Causal Language Modeling

The causal LM processor handles autoregressive language modeling tasks like GPT training:

```mermaid
graph LR
    subgraph "ProcessorForCausalLM"
        INPUT["Raw Text"]
        TOK["Tokenization"]
        EOS["Add EOS Token"]
        BUF["Buffer Management"]
        CHUNK["Chunking"]
        OUTPUT["Training Examples"]
    end
    
    INPUT --> TOK
    TOK --> EOS
    EOS --> BUF
    BUF --> CHUNK
    CHUNK --> OUTPUT
    
    subgraph "DataCollatorForCausalLM"
        PAD["Padding"]
        LABELS["Label Creation"]
        BATCH["Batch Formation"]
    end
    
    OUTPUT --> PAD
    PAD --> LABELS
    LABELS --> BATCH
```

Key processing steps:
1. **Tokenization**: Convert text to token IDs [oslo/transformers/tasks/data_causal_lm.py:29-37]()
2. **EOS Addition**: Append end-of-sequence tokens [oslo/transformers/tasks/data_causal_lm.py:40]()
3. **Chunking**: Create fixed-length sequences from buffer [oslo/transformers/tasks/data_causal_lm.py:43-59]()
4. **Label Creation**: Clone input_ids for causal LM training [oslo/transformers/tasks/data_causal_lm.py:87]()

**Sources:** [oslo/transformers/tasks/data_causal_lm.py:14-89]()

### BERT-Style Pretraining

BERT pretraining involves masked language modeling with next sentence prediction:

```mermaid
graph TB
    subgraph "ProcessorForBertPretraining"
        TEXT["Raw Text"]
        CHUNK["Sequence Chunking"]
        SOP["Sentence Order Prediction"]
        WWM["Whole Word Masking"]
        MLM["Masked Language Modeling"]
    end
    
    TEXT --> CHUNK
    CHUNK --> SOP
    SOP --> WWM
    WWM --> MLM
    
    subgraph "DataCollatorForBertPretraining"
        SPLIT["Random Split"]
        REVERSE["Random Reversal"]
        SPECIAL["Special Tokens"]
        MASK["Apply Masks"]
    end
    
    MLM --> SPLIT
    SPLIT --> REVERSE
    REVERSE --> SPECIAL
    SPECIAL --> MASK
```

The BERT collator implements sophisticated preprocessing:
- **Sentence Splitting**: Random position splitting [oslo/transformers/tasks/data_bert_pretraining.py:113-115]()
- **Order Permutation**: 50% chance of sentence reversal [oslo/transformers/tasks/data_bert_pretraining.py:116]()
- **Whole Word Masking**: Mask complete words rather than subword tokens [oslo/transformers/tasks/data_bert_pretraining.py:133]()

**Sources:** [oslo/transformers/tasks/data_bert_pretraining.py:19-144]()

### T5-Style Span Masking

T5 pretraining uses span masking with sentinel tokens for text-to-text learning:

```mermaid
graph TB
    subgraph "T5 Span Masking Process"
        SEQ["Input Sequence"]
        NOISE["Noise Mask Generation"]
        SPANS["Random Span Selection"]
        SENT["Sentinel Token Insertion"]
        SPLIT["Input/Target Split"]
    end
    
    SEQ --> NOISE
    NOISE --> SPANS
    SPANS --> SENT
    SENT --> SPLIT
    
    subgraph "ProcessorForT5Pretraining"
        COMP["compute_input_and_target_lengths()"]
        PARAMS["mlm_probability: 0.15<br/>mean_noise_span_length: 3.0"]
    end
    
    subgraph "DataCollatorForT5Pretraining"
        POISSON["Poisson Span Lengths"]
        FILTER["Token Filtering"]
        DECODER["Decoder Input Preparation"]
    end
    
    COMP --> PARAMS
    PARAMS --> POISSON
    POISSON --> FILTER
    FILTER --> DECODER
```

Key T5 preprocessing features:
- **Span Length Calculation**: Computes optimal input/target lengths [oslo/transformers/tasks/data_t5_pretraining.py:76-125]()
- **Poisson Distribution**: Generates variable span lengths [oslo/transformers/tasks/data_t5_pretraining.py:277-285]()
- **Sentinel Tokens**: Replace masked spans with special tokens [oslo/transformers/tasks/data_t5_pretraining.py:191-208]()

**Sources:** [oslo/transformers/tasks/data_t5_pretraining.py:22-310]()

### BART Text Infilling

BART pretraining combines text infilling with sentence permutation:

```mermaid
graph TB
    subgraph "BART Preprocessing Pipeline"
        SENT["Sentence Splitting"]
        PERM["Sentence Permutation (80%)"]
        SPAN["Span Selection (Poisson λ=3)"]
        MASK["Text Infilling (30% ratio)"]
        FILTER["Span Filtering"]
    end
    
    SENT --> PERM
    PERM --> SPAN
    SPAN --> MASK
    MASK --> FILTER
    
    subgraph "Text Infilling Details"
        POISSON["Poisson Span Lengths"]
        START["Random Start Positions"]
        CONSECUTIVE["Remove Consecutive Masks"]
        SINGLE["Single Mask per Span"]
    end
    
    FILTER --> POISSON
    POISSON --> START
    START --> CONSECUTIVE
    CONSECUTIVE --> SINGLE
```

BART's sophisticated preprocessing includes:
- **Sentence Permutation**: 80% of sentences are randomly shuffled [oslo/transformers/tasks/data_bart_pretraining.py:174]()
- **Span Masking**: Uses Poisson distribution with λ=3.0 [oslo/transformers/tasks/data_bart_pretraining.py:285-287]()
- **Text Infilling**: 30% of tokens are masked in spans [oslo/transformers/tasks/data_bart_pretraining.py:178-180]()

**Sources:** [oslo/transformers/tasks/data_bart_pretraining.py:29-358]()

## Data Utilities and Corpus Management

### Corpus Loading and Processing

The `data_utils` module provides comprehensive utilities for data management:

```mermaid
graph LR
    subgraph "Corpus Types"
        DT["docu_text"]
        DJ["docu_json"]
        ST["sent_text"]
        SJ["sent_json"]
        DS["dataset"]
    end
    
    subgraph "Loading Functions"
        LC["load_corpora()"]
        LD["load_dataset()"]
        LFD["load_from_disk()"]
    end
    
    subgraph "Processing Pipeline"
        TT["train_tokenizer()"]
        SC["serialize_corpora()"]
        BI["batch_iterator()"]
    end
    
    DT --> LC
    DJ --> LC
    ST --> LC
    SJ --> LC
    DS --> LFD
    
    LC --> TT
    LC --> SC
    LD --> BI
    
    TT --> SC
```

Key utility functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `load_corpora()` | Load text/JSON files from directory | `dir_path`, `corpus_type` |
| `train_tokenizer()` | Train new tokenizer on corpus | `vocab_size`, `min_frequency`, `sampling_ratio` |
| `serialize_corpora()` | Process and save datasets | `model_type`, `task_type`, `max_seq_length` |
| `batch_iterator()` | Iterate over dataset in batches | `batch_size`, `key` |

**Sources:** [oslo/transformers/tasks/data_utils.py:68-236]()

### Task Type Mapping

The system supports comprehensive task-to-processor mapping:

```python
task_type_to_processor = {
    "causal_lm": ProcessorForCausalLM,
    "sequence_classification": ProcessorForSequenceClassification,
    "token_classification": ProcessorForTokenClassification,
    "summarization": ProcessorForSummarization,
    "bert_pretraining": ProcessorForBertPretraining,
    "albert_pretraining": ProcessorForAlbertPretraining,
    "roberta_pretraining": ProcessorForMaskedLM,
    "bart_pretraining": ProcessorForBartPretraining,
    "t5_pretraining": ProcessorForT5Pretraining,
}
```

**Sources:** [oslo/transformers/tasks/data_utils.py:181-191]()

## Integration with Training Framework

### Processor-Collator Pairing

Each processor has a corresponding data collator that handles batching and task-specific augmentations:

```mermaid
graph TB
    subgraph "Training Flow"
        PROC["Processor"]
        DATASET["Processed Dataset"]
        COLLATOR["Data Collator"]
        DATALOADER["DataLoader"]
        TRAINER["Trainer"]
    end
    
    PROC --> DATASET
    DATASET --> COLLATOR
    COLLATOR --> DATALOADER
    DATALOADER --> TRAINER
    
    subgraph "Processor Responsibilities"
        TOK["Tokenization"]
        CHUNK["Sequence Chunking"]
        FORMAT["Output Formatting"]
    end
    
    subgraph "Collator Responsibilities"
        PAD["Dynamic Padding"]
        AUG["Data Augmentation"]
        BATCH["Batch Formation"]
        MASK["Task-specific Masking"]
    end
    
    PROC --> TOK
    PROC --> CHUNK
    PROC --> FORMAT
    
    COLLATOR --> PAD
    COLLATOR --> AUG
    COLLATOR --> BATCH
    COLLATOR --> MASK
```

### Label Handling

Different tasks require specific label processing strategies:

| Task | Label Strategy | Implementation |
|------|----------------|----------------|
| Causal LM | Clone input_ids | `batch["labels"] = batch["input_ids"].clone()` |
| MLM | Mask non-masked tokens | `labels[mask == 0] = -100` |
| Sequence Classification | Direct label assignment | `labels = examples["labels"]` |
| Token Classification | Subword alignment | `align_labels_with_tokens()` |
| Text Generation | Target sequence IDs | `decoder_input_ids` preparation |

**Sources:** [oslo/transformers/tasks/data_causal_lm.py:87](), [oslo/transformers/tasks/data_token_classification.py:120-134]()

The data processing system provides a robust, extensible foundation for preparing training data across diverse NLP tasks while maintaining consistency with HuggingFace Transformers conventions and integrating seamlessly with OSLO's parallelization strategies.

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [oslo/torch/utils/checkpoint/activation_checkpointing.py](oslo/torch/utils/checkpoint/activation_checkpointing.py)
- [oslo/torch/utils/extensions.py](oslo/torch/utils/extensions.py)
- [oslo/transformers/oslo_init.py](oslo/transformers/oslo_init.py)
- [oslo/transformers/profiler.py](oslo/transformers/profiler.py)
- [oslo/transformers/trainer.py](oslo/transformers/trainer.py)
- [oslo/transformers/training_args.py](oslo/transformers/training_args.py)
- [tests_deprecated/transformers/trainer/test_trainer_basic.py](tests_deprecated/transformers/trainer/test_trainer_basic.py)
- [tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py](tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py)
- [tests_deprecated/transformers/trainer/test_trainer_reload.py](tests_deprecated/transformers/trainer/test_trainer_reload.py)
- [tests_deprecated/transformers/trainer/test_trainer_tp_1d.py](tests_deprecated/transformers/trainer/test_trainer_tp_1d.py)

</details>



Model Management in OSLO provides comprehensive functionality for saving, loading, and managing model state in distributed training environments. This includes handling model weights, optimizer states, training checkpoints, and configuration across different parallelization strategies.

For information about training configuration and arguments, see [Training Arguments](#3.1). For details about parallelization strategies that affect model state management, see [Parallelization Strategies](#2).

## Model Saving and Loading System

OSLO's model management system handles both standard PyTorch models and parallelized models across distributed settings. The system provides two main approaches: merged checkpoint saving for compatibility and per-rank saving for efficient distributed loading.

### Model Saving Workflow

```mermaid
graph TB
    subgraph "Trainer.save_model()"
        SAVE_START["save_model()"]
        CHECK_WRAPPERS{"Has model_wrappers?"}
        PARALLEL_SAVE["model.save_pretrained()"]
        STANDARD_SAVE["Standard PyTorch save"]
    end
    
    subgraph "save_pretrained() in extensions.py"
        MERGE_CHECK{"merge_checkpoints?"}
        MERGE_SAVE["Merge and save unified model"]
        PER_RANK_SAVE["Save per-rank weights"]
        RANK_CHECK{"dist.get_rank() == 0?"}
        RENAME_FILE["Rename to pytorch_model.bin"]
    end
    
    subgraph "File Operations"
        WEIGHTS_FILE["pytorch_model.bin"]
        RANK_FILES["pytorch_model_tp_X_pp_Y_ep_Z.bin"]
        CONFIG_FILE["config.json"]
        TOKENIZER_FILES["tokenizer files"]
    end
    
    SAVE_START --> CHECK_WRAPPERS
    CHECK_WRAPPERS -->|Yes| PARALLEL_SAVE
    CHECK_WRAPPERS -->|No| STANDARD_SAVE
    
    PARALLEL_SAVE --> MERGE_CHECK
    MERGE_CHECK -->|True| MERGE_SAVE
    MERGE_CHECK -->|False| PER_RANK_SAVE
    
    MERGE_SAVE --> RANK_CHECK
    RANK_CHECK -->|True| RENAME_FILE
    RENAME_FILE --> WEIGHTS_FILE
    
    PER_RANK_SAVE --> RANK_FILES
    
    PARALLEL_SAVE --> CONFIG_FILE
    PARALLEL_SAVE --> TOKENIZER_FILES
```

Sources: [oslo/transformers/trainer.py:844-884](), [oslo/torch/utils/extensions.py:37-122]()

### Model Loading Workflow

```mermaid
graph TB
    subgraph "Loading Process"
        LOAD_START["Load Request"]
        CHECK_TYPE{"Parallelized model?"}
        FROM_PARALLEL["from_parallelized()"]
        STANDARD_LOAD["Standard state_dict load"]
    end
    
    subgraph "from_parallelized() Process"
        CHECK_FILES{"All rank files exist?"}
        LOAD_RANK_FILE["Load specific rank file"]
        APPLY_STATE["load_state_dict()"]
        FILE_PATTERN["pytorch_model_tp_X_pp_Y_ep_Z.bin"]
    end
    
    subgraph "File Discovery"
        TP_RANK["Tensor Parallel Rank"]
        PP_RANK["Pipeline Parallel Rank"] 
        EP_RANK["Expert Parallel Rank"]
        RANK_FILENAME["Construct filename"]
    end
    
    LOAD_START --> CHECK_TYPE
    CHECK_TYPE -->|Yes| FROM_PARALLEL
    CHECK_TYPE -->|No| STANDARD_LOAD
    
    FROM_PARALLEL --> CHECK_FILES
    CHECK_FILES -->|Yes| LOAD_RANK_FILE
    CHECK_FILES -->|No| FILE_PATTERN
    
    TP_RANK --> RANK_FILENAME
    PP_RANK --> RANK_FILENAME
    EP_RANK --> RANK_FILENAME
    RANK_FILENAME --> LOAD_RANK_FILE
    
    LOAD_RANK_FILE --> APPLY_STATE
```

Sources: [oslo/torch/utils/extensions.py:192-253](), [oslo/transformers/trainer.py:613-627]()

## Checkpointing System

The checkpointing system in OSLO manages complete training state including model weights, optimizer state, learning rate scheduler, and random number generator states.

### Checkpoint Components

| Component | Filename | Content |
|-----------|----------|---------|
| Model Weights | `pytorch_model.bin` or `pytorch_model_tp_X_pp_Y_ep_Z.bin` | Model parameters |
| Optimizer State | `optimizer.pt` | Optimizer state dictionary |
| LR Scheduler | `scheduler.pt` | Learning rate scheduler state |
| Gradient Scaler | `scaler.pt` | Mixed precision scaler state |
| Training State | `trainer_state.json` | Training metrics and progress |
| RNG State | `rng_state.pth` or `rng_state_{rank}.pth` | Random number generator states |
| Training Args | `training_args.bin` | Training configuration |

Sources: [oslo/transformers/trainer.py:80-85]()

### Checkpoint Save Process

```mermaid
graph TD
    subgraph "Checkpoint Saving (_save_checkpoint)"
        SAVE_TRIGGER["_save_checkpoint()"]
        CREATE_DIR["Create checkpoint directory"]
        SAVE_MODEL["save_model()"]
        CONSOLIDATE{"ZeRO stage < 2?"}
        CONSOLIDATE_OPT["optimizer.consolidate_state_dict()"]
        SAVE_COMPONENTS["Save optimizer, scheduler, scaler"]
        SAVE_TRAINER_STATE["Save trainer_state.json"]
        SAVE_RNG["Save RNG states"]
    end
    
    subgraph "Checkpoint Directory"
        CHECKPOINT_DIR["checkpoint-{global_step}/"]
        MODEL_FILES["Model files"]
        OPT_FILE["optimizer.pt"]
        SCHED_FILE["scheduler.pt"]
        STATE_FILE["trainer_state.json"]
        RNG_FILE["rng_state*.pth"]
    end
    
    SAVE_TRIGGER --> CREATE_DIR
    CREATE_DIR --> SAVE_MODEL
    SAVE_MODEL --> CONSOLIDATE
    CONSOLIDATE -->|Yes| CONSOLIDATE_OPT
    CONSOLIDATE -->|No| SAVE_COMPONENTS
    CONSOLIDATE_OPT --> SAVE_COMPONENTS
    SAVE_COMPONENTS --> SAVE_TRAINER_STATE
    SAVE_TRAINER_STATE --> SAVE_RNG
    
    CREATE_DIR --> CHECKPOINT_DIR
    SAVE_MODEL --> MODEL_FILES
    SAVE_COMPONENTS --> OPT_FILE
    SAVE_COMPONENTS --> SCHED_FILE
    SAVE_TRAINER_STATE --> STATE_FILE
    SAVE_RNG --> RNG_FILE
```

Sources: [oslo/transformers/trainer.py:739-817]()

### Checkpoint Loading Process

The checkpoint loading system handles resuming training from saved checkpoints, including proper restoration of all training state components.

```mermaid
graph TB
    subgraph "Checkpoint Loading"
        RESUME_CHECK["resume_from_checkpoint"]
        AUTO_DETECT{"Is boolean True?"}
        GET_LAST["get_last_checkpoint()"]
        LOAD_MODEL["_load_from_checkpoint()"]
        LOAD_OPT_SCHED["_load_optimizer_and_scheduler()"]
        LOAD_RNG["_load_rng_state()"]
        LOAD_TRAINER_STATE["Load trainer_state.json"]
    end
    
    subgraph "State Restoration"
        MODEL_STATE["Model weights"]
        OPT_STATE["Optimizer state"]
        SCHED_STATE["Scheduler state"]
        RNG_STATE["RNG state"]
        TRAIN_STATE["Training progress"]
    end
    
    RESUME_CHECK --> AUTO_DETECT
    AUTO_DETECT -->|True| GET_LAST
    AUTO_DETECT -->|False| LOAD_MODEL
    GET_LAST --> LOAD_MODEL
    
    LOAD_MODEL --> MODEL_STATE
    LOAD_MODEL --> LOAD_OPT_SCHED
    LOAD_OPT_SCHED --> OPT_STATE
    LOAD_OPT_SCHED --> SCHED_STATE
    LOAD_MODEL --> LOAD_RNG
    LOAD_RNG --> RNG_STATE
    LOAD_MODEL --> LOAD_TRAINER_STATE
    LOAD_TRAINER_STATE --> TRAIN_STATE
```

Sources: [oslo/transformers/trainer.py:283-297](), [oslo/transformers/trainer.py:613-627](), [oslo/transformers/trainer.py:819-842]()

## State Management Components

### Random Number Generator State Management

OSLO carefully manages RNG states to ensure reproducibility across distributed training scenarios.

```mermaid
graph LR
    subgraph "RNG State Components"
        PYTHON_RNG["Python random"]
        NUMPY_RNG["NumPy random"]
        TORCH_CPU["Torch CPU RNG"]
        TORCH_CUDA["Torch CUDA RNG"]
    end
    
    subgraph "State Dictionary"
        RNG_DICT["rng_states = {...}"]
    end
    
    subgraph "File Storage"
        SINGLE_NODE["rng_state.pth"]
        MULTI_NODE["rng_state_{rank}.pth"]
    end
    
    PYTHON_RNG --> RNG_DICT
    NUMPY_RNG --> RNG_DICT
    TORCH_CPU --> RNG_DICT
    TORCH_CUDA --> RNG_DICT
    
    RNG_DICT --> SINGLE_NODE
    RNG_DICT --> MULTI_NODE
```

Sources: [oslo/transformers/trainer.py:703-737](), [oslo/transformers/trainer.py:792-813]()

### Optimizer State Consolidation

For ZeRO optimizers, OSLO handles state consolidation before saving to ensure proper checkpoint creation.

| ZeRO Stage | Consolidation Required | Implementation |
|------------|----------------------|----------------|
| 0 | No | Standard state_dict save |
| 1 | Yes | `optimizer.consolidate_state_dict()` |
| 2+ | No | Distributed state handling |

Sources: [oslo/transformers/trainer.py:748-753]()

## Distributed Model File Management

### File Naming Convention

OSLO uses a systematic naming convention for distributed model files that encodes parallelization information:

```
pytorch_model_tp_{tensor_parallel_rank}_pp_{pipeline_parallel_rank}_ep_{expert_parallel_rank}.bin
```

The `_save_pretrained_per_rank` function constructs these filenames dynamically:

```mermaid
graph TD
    subgraph "Filename Construction"
        BASE_NAME["pytorch_model_tp_0_pp_0_ep_0.bin"]
        GET_TP_RANK["parallel_context.get_local_rank(TENSOR)"]
        GET_PP_RANK["parallel_context.get_local_rank(PIPELINE)"]
        GET_EP_RANK["parallel_context.get_local_rank(EXPERT)"]
        REPLACE_TP["Replace tp_0 with tp_{rank}"]
        REPLACE_PP["Replace pp_0 with pp_{rank}"]
        REPLACE_EP["Replace ep_0 with ep_{rank}"]
        FINAL_NAME["pytorch_model_tp_X_pp_Y_ep_Z.bin"]
    end
    
    BASE_NAME --> GET_TP_RANK
    BASE_NAME --> GET_PP_RANK  
    BASE_NAME --> GET_EP_RANK
    GET_TP_RANK --> REPLACE_TP
    GET_PP_RANK --> REPLACE_PP
    GET_EP_RANK --> REPLACE_EP
    REPLACE_TP --> REPLACE_PP
    REPLACE_PP --> REPLACE_EP
    REPLACE_EP --> FINAL_NAME
```

Sources: [oslo/torch/utils/extensions.py:169-179]()

### Parallel Context Integration

The model management system integrates closely with OSLO's `ParallelContext` to determine saving and loading behavior:

```mermaid
graph TB
    subgraph "ParallelContext Integration"
        PARALLEL_CONTEXT["ParallelContext"]
        TENSOR_SIZE["get_world_size(TENSOR)"]
        PIPELINE_SIZE["get_world_size(PIPELINE)"]
        EXPERT_SIZE["get_world_size(EXPERT)"]
        DATA_SIZE["get_world_size(DATA)"]
        LOCAL_RANKS["get_local_rank() for each mode"]
    end
    
    subgraph "Save Decision Logic"
        MEANINGLESS_CHECK["is_merge_meaningless()"]
        SAVE_STRATEGY{"Choose save strategy"}
        MERGE_SAVE["Unified model save"]
        DISTRIBUTED_SAVE["Per-rank save"]
    end
    
    subgraph "Load Discovery"
        FILE_ENUMERATION["Enumerate all expected files"]
        FILE_VALIDATION["Validate all files exist"]
        RANK_SPECIFIC_LOAD["Load rank-specific file"]
    end
    
    PARALLEL_CONTEXT --> TENSOR_SIZE
    PARALLEL_CONTEXT --> PIPELINE_SIZE
    PARALLEL_CONTEXT --> EXPERT_SIZE
    PARALLEL_CONTEXT --> DATA_SIZE
    PARALLEL_CONTEXT --> LOCAL_RANKS
    
    TENSOR_SIZE --> MEANINGLESS_CHECK
    PIPELINE_SIZE --> MEANINGLESS_CHECK
    EXPERT_SIZE --> MEANINGLESS_CHECK
    
    MEANINGLESS_CHECK --> SAVE_STRATEGY
    SAVE_STRATEGY --> MERGE_SAVE
    SAVE_STRATEGY --> DISTRIBUTED_SAVE
    
    LOCAL_RANKS --> FILE_ENUMERATION
    FILE_ENUMERATION --> FILE_VALIDATION
    FILE_VALIDATION --> RANK_SPECIFIC_LOAD
```

Sources: [oslo/torch/utils/extensions.py:28-33](), [oslo/torch/utils/extensions.py:204-214]()

## Configuration and Training Arguments Integration

Model management behavior is controlled through `TrainingArguments` and the OSLO configuration system:

### Key Training Arguments

| Argument | Type | Purpose |
|----------|------|---------|
| `output_dir` | str | Base directory for all outputs |
| `save_strategy` | IntervalStrategy | When to save checkpoints |
| `save_steps` | int | Steps between checkpoint saves |
| `save_on_each_node` | bool | Whether each node saves independently |
| `load_best_model_at_end` | bool | Load best checkpoint after training |
| `metric_for_best_model` | str | Metric to determine best model |

Sources: [oslo/transformers/training_args.py:236-277]()

### Configuration File Management

OSLO saves and loads training arguments as part of the checkpoint system:

```mermaid
graph LR
    subgraph "Config Save Process"
        ARGS_OBJ["TrainingArguments"]
        TEMP_REMOVE["Remove parallel_context"]
        DEEP_COPY["deepcopy(args)"]
        TORCH_SAVE["torch.save()"]
        RESTORE_CONTEXT["Restore parallel_context"]
    end
    
    subgraph "Config Load Process"
        TORCH_LOAD["torch.load()"]
        SET_OSLO_CONFIG["set_oslo_config()"]
        RESTORED_ARGS["TrainingArguments with context"]
    end
    
    ARGS_OBJ --> TEMP_REMOVE
    TEMP_REMOVE --> DEEP_COPY
    DEEP_COPY --> TORCH_SAVE
    TORCH_SAVE --> RESTORE_CONTEXT
    
    TORCH_LOAD --> SET_OSLO_CONFIG
    SET_OSLO_CONFIG --> RESTORED_ARGS
```

Sources: [oslo/transformers/training_args.py:438-453]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/loss.py](oslo/torch/nn/modules/loss.py)
- [oslo/transformers/__init__.py](oslo/transformers/__init__.py)
- [oslo/transformers/modeling_utils.py](oslo/transformers/modeling_utils.py)
- [oslo/transformers/models/albert/modeling_albert.py](oslo/transformers/models/albert/modeling_albert.py)
- [oslo/transformers/models/bart/modeling_bart.py](oslo/transformers/models/bart/modeling_bart.py)
- [oslo/transformers/models/bert/modeling_bert.py](oslo/transformers/models/bert/modeling_bert.py)
- [oslo/transformers/models/distilbert/modeling_distilbert.py](oslo/transformers/models/distilbert/modeling_distilbert.py)
- [oslo/transformers/models/electra/modeling_electra.py](oslo/transformers/models/electra/modeling_electra.py)
- [oslo/transformers/models/gpt2/modeling_gpt2.py](oslo/transformers/models/gpt2/modeling_gpt2.py)
- [oslo/transformers/models/roberta/modeling_roberta.py](oslo/transformers/models/roberta/modeling_roberta.py)

</details>



This document covers OSLO's enhanced transformer model implementations that integrate optimized neural network operations, parallelization strategies, and performance improvements while maintaining compatibility with Hugging Face Transformers. These implementations replace standard PyTorch operations with OSLO's optimized equivalents and provide built-in support for various parallelization modes.

For information about applying parallelization strategies to these models, see [Parallelization Strategies](#2). For details about the underlying optimized operations, see [Performance Optimizations](#5).

## Architecture Overview

OSLO's model implementations serve as the integration point between Hugging Face Transformers compatibility and OSLO's optimization framework:

```mermaid
graph TB
    subgraph "User Interface"
        HF["Hugging Face<br/>Transformers API"]
        USER["User Code"]
    end
    
    subgraph "OSLO Model Layer"
        GPT2["GPT2Model<br/>GPT2LMHeadModel"]
        BERT["BertModel<br/>BertForMaskedLM"]
        BART["BartModel<br/>BartForConditionalGeneration"]
        ROB["RobertaModel"]
        DIST["DistilBertModel"]
        ELECTRA["ElectraModel"]
        ALBERT["AlbertModel"]
    end
    
    subgraph "OSLO Integration"
        BASE["OsloModel<br/>Marker Interface"]
        ONN["oslo.torch.nn<br/>Optimized Modules"]
        LOSS["VocabParallelCrossEntropy<br/>Loss Functions"]
        PC["ParallelContext<br/>Coordination"]
    end
    
    subgraph "Optimized Operations"
        FUSED["FusedBiasDropout<br/>FusedBiasGelu"]
        CONV1D["Conv1D<br/>Skip Bias Add"]
        LINEAR["Linear<br/>Skip Bias Add"]
    end
    
    USER --> HF
    HF --> GPT2
    HF --> BERT
    HF --> BART
    HF --> ROB
    HF --> DIST
    HF --> ELECTRA
    HF --> ALBERT
    
    GPT2 --> BASE
    BERT --> BASE
    BART --> BASE
    ROB --> BASE
    DIST --> BASE
    ELECTRA --> BASE
    ALBERT --> BASE
    
    GPT2 --> ONN
    BERT --> ONN
    BART --> ONN
    ROB --> ONN
    DIST --> ONN
    ELECTRA --> ONN
    ALBERT --> ONN
    
    ONN --> FUSED
    ONN --> CONV1D
    ONN --> LINEAR
    
    GPT2 --> LOSS
    BERT --> LOSS
    BART --> LOSS
    ROB --> LOSS
    DIST --> LOSS
    ELECTRA --> LOSS
    ALBERT --> LOSS
    
    BASE --> PC
    LOSS --> PC
```

**Architecture Diagram: OSLO Model Implementations Integration**

Sources: [oslo/transformers/__init__.py:1-167](), [oslo/transformers/modeling_utils.py:1-3]()

## Available Model Implementations

OSLO provides enhanced implementations for major transformer model families:

| Model Family | Base Model | Task-Specific Models | Key Features |
|--------------|------------|---------------------|--------------|
| **GPT-2** | `GPT2Model` | `GPT2LMHeadModel`, `GPT2DoubleHeadsModel`, `GPT2ForSequenceClassification`, `GPT2ForTokenClassification` | Causal LM, Conv1D layers, fused activations |
| **BERT** | `BertModel` | `BertForMaskedLM`, `BertForSequenceClassification`, `BertForTokenClassification`, `BertForQuestionAnswering` | Bidirectional attention, pooling, LightSeq2 integration |
| **RoBERTa** | `RobertaModel` | `RobertaForMaskedLM`, `RobertaForSequenceClassification`, `RobertaForTokenClassification`, `RobertaForQuestionAnswering` | Enhanced BERT with different training |
| **BART** | `BartModel` | `BartForConditionalGeneration`, `BartForSequenceClassification`, `BartForQuestionAnswering` | Encoder-decoder, sequence-to-sequence |
| **DistilBERT** | `DistilBertModel` | `DistilBertForMaskedLM`, `DistilBertForSequenceClassification`, `DistilBertForTokenClassification` | Compressed BERT, knowledge distillation |
| **ELECTRA** | `ElectraModel` | `ElectraForMaskedLM`, `ElectraForSequenceClassification`, `ElectraForTokenClassification` | Replaced token detection |
| **ALBERT** | `AlbertModel` | `AlbertForMaskedLM`, `AlbertForSequenceClassification`, `AlbertForTokenClassification` | Parameter sharing, factorized embeddings |

Sources: [oslo/transformers/__init__.py:98-166]()

## Model Architecture Pattern

All OSLO model implementations follow a consistent architecture pattern that integrates optimized operations and parallelization support:

```mermaid
graph TD
    subgraph "Model Class Structure"
        PRETRAINED["PreTrainedModel<br/>(from transformers)"]
        OSLO["OsloModel<br/>(marker interface)"]
        MODEL["ModelImplementation<br/>(e.g., GPT2Model)"]
    end
    
    subgraph "Core Components"
        EMB["Embeddings<br/>word_embeddings<br/>position_embeddings"]
        LAYERS["Transformer Layers<br/>attention + ffn"]
        HEAD["Task Heads<br/>lm_head, classifier"]
    end
    
    subgraph "Optimized Operations"
        ATTN["Attention Modules<br/>onn.Linear projections"]
        FFN["Feed Forward<br/>onn.Linear + fused_bias_gelu"]
        NORM["Layer Normalization<br/>nn.LayerNorm"]
        DROP["Dropout Operations<br/>FusedBiasDropout"]
    end
    
    subgraph "Parallel Integration"
        CONTEXT["parallel_context<br/>attribute"]
        LOSSES["VocabParallelCrossEntropy<br/>Loss Functions"]
        MODES["ParallelMode<br/>Detection Logic"]
    end
    
    PRETRAINED --> MODEL
    OSLO --> MODEL
    
    MODEL --> EMB
    MODEL --> LAYERS
    MODEL --> HEAD
    
    LAYERS --> ATTN
    LAYERS --> FFN
    LAYERS --> NORM
    LAYERS --> DROP
    
    MODEL --> CONTEXT
    HEAD --> LOSSES
    LOSSES --> MODES
    
    CONTEXT --> MODES
```

**Diagram: OSLO Model Architecture Pattern**

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:406-420](), [oslo/transformers/models/bert/modeling_bert.py:54-66]()

## Key Optimizations Applied

### Fused Operations Integration

OSLO models replace standard PyTorch operations with fused equivalents for improved performance:

```python
# Standard PyTorch (original transformers)
self.dense = nn.Linear(config.hidden_size, config.hidden_size)
self.dropout = nn.Dropout(config.hidden_dropout_prob)

# OSLO optimized version
self.dense = onn.Linear(config.hidden_size, config.hidden_size, skip_bias_add=True)
self.dropout = onn.FusedBiasDropout(config.hidden_dropout_prob)
```

### Optimized Layer Components

| Component | Standard Implementation | OSLO Implementation | Benefits |
|-----------|------------------------|-------------------|-----------|
| **Linear Layers** | `nn.Linear` | `onn.Linear(skip_bias_add=True)` | Fused bias addition, reduced memory |
| **Activations** | `F.gelu + bias add` | `F.fused_bias_gelu` | Single kernel operation |
| **Dropout** | `nn.Dropout` | `onn.FusedBiasDropout` | Combined bias+dropout |
| **Convolutions** | `nn.Conv1d` | `onn.Conv1D(skip_bias_add=True)` | Optimized 1D convolution |

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:80-89](), [oslo/transformers/models/bert/modeling_bert.py:334-346]()

### Attention Mechanism Optimizations

OSLO attention implementations include several optimizations:

```python
# GPT2Attention with optimized projections
self.c_attn = onn.Conv1D(3 * self.embed_dim, self.embed_dim)
self.c_proj = onn.Conv1D(self.embed_dim, self.embed_dim, skip_bias_add=True)
self.resid_dropout = onn.FusedBiasDropout(config.resid_pdrop)

# BERT attention with optimized dense layers  
self.query = onn.Linear(config.hidden_size, self.all_head_size)
self.key = onn.Linear(config.hidden_size, self.all_head_size)
self.value = onn.Linear(config.hidden_size, self.all_head_size)
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:80-89](), [oslo/transformers/models/bert/modeling_bert.py:184-186]()

## Parallel-Aware Loss Functions

OSLO models automatically select appropriate loss functions based on the active parallelization mode:

```mermaid
graph LR
    subgraph "Loss Function Selection"
        CHECK{"parallel_context.tensor_parallel_size > 1?"}
        STANDARD["CrossEntropyLoss<br/>(standard PyTorch)"]
        MODE{"Tensor Parallel Mode"}
    end
    
    subgraph "Parallel Loss Functions"
        LOSS1D["VocabParallelCrossEntropyLoss1D<br/>TENSOR_1D mode"]
        LOSS2D["VocabParallelCrossEntropyLoss2D<br/>TENSOR_2D mode"]
        LOSS2P5D["VocabParallelCrossEntropyLoss2p5D<br/>TENSOR_2P5D mode"]
        LOSS3D["CrossEntropyLoss<br/>TENSOR_3D mode"]
    end
    
    CHECK -->|No| STANDARD
    CHECK -->|Yes| MODE
    
    MODE -->|TENSOR_1D| LOSS1D
    MODE -->|TENSOR_2D| LOSS2D
    MODE -->|TENSOR_2P5D| LOSS2P5D
    MODE -->|TENSOR_3D| LOSS3D
```

**Diagram: Parallel Loss Function Selection Logic**

The loss function selection is implemented in model forward methods:

```python
# Example from GPT2LMHeadModel.forward()
if (hasattr(self, "parallel_context") 
    and self.parallel_context.tensor_parallel_size > 1):
    if self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_1D:
        loss_lm = VocabParallelCrossEntropyLoss1D(parallel_context=self.parallel_context)
    elif self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_2D:
        loss_lm = VocabParallelCrossEntropyLoss2D(parallel_context=self.parallel_context)
    # ... other modes
else:
    loss_lm = CrossEntropyLoss()
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:846-873](), [oslo/torch/nn/modules/loss.py:103-133]()

## LightSeq2 Integration

BERT family models include optional LightSeq2 integration for accelerated attention computation:

```python
# BertAttention with LightSeq2 option
class BertAttention(nn.Module):
    def __init__(self, config, position_embedding_type=None, use_lightseq2=True):
        super().__init__()
        self.use_lightseq2 = use_lightseq2
        
        if use_lightseq2:
            self.layer = LSMultiheadAttentionLayer(config)
        else:
            self.self = BertSelfAttention(config, position_embedding_type=position_embedding_type)
            self.output = BertSelfOutput(config)
```

Sources: [oslo/transformers/models/bert/modeling_bert.py:350-361]()

## Model Initialization and Integration

OSLO models maintain full compatibility with Hugging Face Transformers while adding optimization features:

```python
# All OSLO models inherit from both PreTrainedModel and OsloModel
class GPT2PreTrainedModel(PreTrainedModel, OsloModel):
    config_class = GPT2Config
    base_model_prefix = "transformer"
    is_parallelizable = True
    supports_gradient_checkpointing = True
```

The `OsloModel` serves as a marker interface for identifying OSLO-enhanced models, enabling the framework to apply appropriate optimizations and parallelization strategies.

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:406-417](), [oslo/transformers/modeling_utils.py:1-3]()

---

# Page: GPT2 Models

# GPT2 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/transformers/__init__.py](oslo/transformers/__init__.py)
- [oslo/transformers/modeling_utils.py](oslo/transformers/modeling_utils.py)
- [oslo/transformers/models/gpt2/modeling_gpt2.py](oslo/transformers/models/gpt2/modeling_gpt2.py)

</details>



This document covers OSLO's optimized implementations of GPT2 transformer models, including the core architecture components and various task-specific model variants. These implementations integrate seamlessly with OSLO's parallelization strategies and performance optimizations while maintaining compatibility with Hugging Face transformers.

For information about other transformer model families supported by OSLO, see [BERT Family Models](#4.2). For details about the underlying parallelization strategies used by these models, see [Tensor Parallelism](#2.1).

## Overview

OSLO provides enhanced GPT2 model implementations that extend the original Hugging Face models with optimized operations, parallel-aware components, and seamless integration with OSLO's distributed training framework. The implementations maintain full API compatibility while delivering significant performance improvements through fused operations and distributed computing support.

```mermaid
graph TB
    subgraph "GPT2 Model Hierarchy"
        GPT2PreTrainedModel["GPT2PreTrainedModel<br/>Base class with OSLO integration"]
        GPT2Model["GPT2Model<br/>Core transformer model"]
        GPT2LMHeadModel["GPT2LMHeadModel<br/>Language modeling head"]
        GPT2DoubleHeadsModel["GPT2DoubleHeadsModel<br/>Dual task heads"]
        GPT2ForSequenceClassification["GPT2ForSequenceClassification<br/>Sequence classification"]
        GPT2ForTokenClassification["GPT2ForTokenClassification<br/>Token classification"]
    end
    
    subgraph "Core Components"
        GPT2Block["GPT2Block<br/>Transformer layer"]
        GPT2Attention["GPT2Attention<br/>Multi-head attention"]
        GPT2MLP["GPT2MLP<br/>Feed-forward network"]
    end
    
    subgraph "OSLO Optimizations"
        ConvOptim["onn.Conv1D<br/>Optimized convolutions"]
        FusedOps["Fused Operations<br/>FusedBiasDropout, fused_bias_gelu"]
        ParallelLoss["Parallel Loss Functions<br/>VocabParallelCrossEntropyLoss*"]
    end
    
    GPT2PreTrainedModel --> GPT2Model
    GPT2PreTrainedModel --> GPT2LMHeadModel
    GPT2PreTrainedModel --> GPT2DoubleHeadsModel
    GPT2PreTrainedModel --> GPT2ForSequenceClassification
    GPT2PreTrainedModel --> GPT2ForTokenClassification
    
    GPT2Model --> GPT2Block
    GPT2Block --> GPT2Attention
    GPT2Block --> GPT2MLP
    
    GPT2Attention --> ConvOptim
    GPT2MLP --> FusedOps
    GPT2LMHeadModel --> ParallelLoss
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:406-1331](), [oslo/transformers/__init__.py:55-62]()

## Core Architecture Components

### GPT2Attention

The `GPT2Attention` class implements multi-head self-attention with OSLO-specific optimizations for distributed training and performance enhancement.

| Component | Implementation | Optimization |
|-----------|---------------|--------------|
| Query/Key/Value Projections | `onn.Conv1D` | Parallel-aware convolutions |
| Output Projection | `onn.Conv1D` with `skip_bias_add=True` | Fused bias operations |
| Dropout | `onn.FusedBiasDropout` | Fused bias and dropout |
| Attention Computation | Two variants: standard and upcast | Memory-efficient attention |

```mermaid
graph LR
    subgraph "GPT2Attention Forward Pass"
        Input["hidden_states"]
        QKVProj["c_attn<br/>onn.Conv1D(3*embed_dim, embed_dim)"]
        SplitHeads["_split_heads()<br/>Reshape to multi-head"]
        AttnCompute["_attn() or _upcast_and_reordered_attn()"]
        MergeHeads["_merge_heads()<br/>Reshape back"]
        OutputProj["c_proj<br/>onn.Conv1D with skip_bias_add"]
        FusedDropout["resid_dropout<br/>onn.FusedBiasDropout"]
        Output["attn_output"]
    end
    
    Input --> QKVProj
    QKVProj --> SplitHeads
    SplitHeads --> AttnCompute
    AttnCompute --> MergeHeads
    MergeHeads --> OutputProj
    OutputProj --> FusedDropout
    FusedDropout --> Output
```

Key features include:
- **Parallel-aware convolutions**: Uses `onn.Conv1D` for automatic tensor parallelism support
- **Fused operations**: Combines bias addition and dropout for better performance
- **Memory optimization**: Optional upcast and reordered attention computation for large models
- **Cross-attention support**: Configurable for encoder-decoder architectures

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:50-307]()

### GPT2MLP

The `GPT2MLP` class implements the feed-forward network with aggressive fusion optimizations.

```mermaid
graph LR
    subgraph "GPT2MLP Forward Pass"
        Input["hidden_states"]
        FC["c_fc<br/>onn.Conv1D(intermediate_size, embed_dim)<br/>skip_bias_add=True"]
        FusedGELU["act<br/>F.fused_bias_gelu"]
        Proj["c_proj<br/>onn.Conv1D(embed_dim, intermediate_size)<br/>skip_bias_add=True"]
        FusedDropout["dropout<br/>onn.FusedBiasDropout"]
        Output["hidden_states"]
    end
    
    Input --> FC
    FC --> FusedGELU
    FusedGELU --> Proj
    Proj --> FusedDropout
    FusedDropout --> Output
```

The MLP layer showcases OSLO's optimization philosophy:
- **Fused activation**: `F.fused_bias_gelu` combines bias addition and GELU activation
- **Skip bias addition**: Defers bias addition to fused operations
- **Fused dropout**: Combines bias addition and dropout in a single kernel

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:309-324]()

### GPT2Block

The `GPT2Block` represents a complete transformer layer, combining attention and MLP with layer normalization and residual connections.

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:326-404]()

## Model Variants

### GPT2Model - Base Transformer

The core `GPT2Model` implements the complete GPT2 transformer stack without task-specific heads:

| Component | Type | Description |
|-----------|------|-------------|
| `wte` | `nn.Embedding` | Token embeddings |
| `wpe` | `nn.Embedding` | Position embeddings |
| `h` | `nn.ModuleList[GPT2Block]` | Transformer layers |
| `ln_f` | `nn.LayerNorm` | Final layer normalization |

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:459-723]()

### GPT2LMHeadModel - Language Modeling

Extends `GPT2Model` with a language modeling head for next-token prediction. Features parallel-aware loss computation:

```python
# Parallel loss function selection based on tensor parallel mode
if self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_1D:
    loss_lm = VocabParallelCrossEntropyLoss1D(parallel_context=self.parallel_context)
elif self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_2D:
    loss_lm = VocabParallelCrossEntropyLoss2D(parallel_context=self.parallel_context)
# ... additional parallel modes
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:725-906](), [oslo/transformers/models/gpt2/modeling_gpt2.py:846-876]()

### Task-Specific Models

| Model Class | Purpose | Key Features |
|-------------|---------|--------------|
| `GPT2DoubleHeadsModel` | Language modeling + classification | Dual loss computation, multiple choice head |
| `GPT2ForSequenceClassification` | Sequence-level classification | Pooled sequence representation |
| `GPT2ForTokenClassification` | Token-level classification | Per-token predictions |

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:908-1331]()

## OSLO Integration Features

### Parallel Context Integration

All GPT2 models inherit from `OsloModel` and integrate with OSLO's parallel context system:

```mermaid
graph TB
    subgraph "Parallel Context Integration"
        ParallelContext["parallel_context<br/>Distributed coordination"]
        TensorParallel["Tensor Parallel<br/>Layer distribution"]
        VocabParallel["Vocab Parallel Loss<br/>Distributed vocabulary"]
        OptimizedOps["Optimized Operations<br/>Fused kernels"]
    end
    
    subgraph "GPT2 Model Stack"
        GPT2PreTrainedModel_["GPT2PreTrainedModel<br/>+ OsloModel"]
        ModelImpl["Concrete Model<br/>(LMHead, Classification, etc.)"]
        Components["Model Components<br/>(Attention, MLP, etc.)"]
    end
    
    ParallelContext --> TensorParallel
    ParallelContext --> VocabParallel
    TensorParallel --> OptimizedOps
    
    GPT2PreTrainedModel_ --> ModelImpl
    ModelImpl --> Components
    
    ParallelContext --> GPT2PreTrainedModel_
    OptimizedOps --> Components
    VocabParallel --> ModelImpl
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:406-420](), [oslo/transformers/modeling_utils.py:1-3]()

### Optimized Operations Integration

OSLO's GPT2 models leverage several categories of optimizations:

| Optimization Type | Implementation | Benefit |
|------------------|----------------|---------|
| **Fused Operations** | `F.fused_bias_gelu`, `onn.FusedBiasDropout` | Reduced kernel launches |
| **Parallel Convolutions** | `onn.Conv1D` | Automatic tensor parallelism |
| **Parallel Loss Functions** | `VocabParallelCrossEntropyLoss*` | Distributed vocabulary handling |
| **Memory Optimizations** | `skip_bias_add=True` | Deferred computations |

### Initialization and Weight Management

The `GPT2PreTrainedModel` class provides OSLO-aware weight initialization:

- **OpenAI GPT-2 initialization scheme**: Proper scaling for residual layers
- **Oslo module support**: Handles `onn.Conv1D` and other optimized modules
- **Distributed initialization**: Compatible with parallel model instantiation

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:421-457]()

## Usage Integration

OSLO's GPT2 models are designed to work seamlessly with the broader OSLO ecosystem:

1. **Model Creation**: Instantiate using standard Hugging Face patterns
2. **Parallelization**: Apply using `oslo.ready()` initialization pattern
3. **Training**: Use with `OsloTrainer` for distributed training
4. **Inference**: Compatible with standard transformer inference pipelines

The models automatically benefit from OSLO's optimizations when used within the OSLO training framework, while maintaining full compatibility with existing Hugging Face workflows.

Sources: [oslo/transformers/__init__.py:55-62](), [oslo/transformers/models/gpt2/modeling_gpt2.py:1-40]()

---

# Page: BERT Family Models

# BERT Family Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/loss.py](oslo/torch/nn/modules/loss.py)
- [oslo/transformers/models/albert/modeling_albert.py](oslo/transformers/models/albert/modeling_albert.py)
- [oslo/transformers/models/bart/modeling_bart.py](oslo/transformers/models/bart/modeling_bart.py)
- [oslo/transformers/models/bert/modeling_bert.py](oslo/transformers/models/bert/modeling_bert.py)
- [oslo/transformers/models/distilbert/modeling_distilbert.py](oslo/transformers/models/distilbert/modeling_distilbert.py)
- [oslo/transformers/models/electra/modeling_electra.py](oslo/transformers/models/electra/modeling_electra.py)
- [oslo/transformers/models/roberta/modeling_roberta.py](oslo/transformers/models/roberta/modeling_roberta.py)

</details>



This document covers OSLO's optimized implementations of BERT-family encoder models, including BERT, RoBERTa, DistilBERT, ELECTRA, and ALBERT. These models integrate OSLO's tensor parallelization strategies, fused operations, and specialized loss functions for efficient large-scale training. For decoder models like GPT2, see [GPT2 Models](#4.1). For tensor parallelism concepts, see [Tensor Parallelism](#2.1).

## Overview

OSLO provides enhanced implementations of popular BERT-family models that maintain compatibility with Hugging Face Transformers while adding support for distributed training optimizations. Each model inherits from both the original Transformers `PreTrainedModel` class and OSLO's `OsloModel` mixin to enable seamless integration with OSLO's parallelization framework.

### Supported Model Architectures

```mermaid
graph TB
    subgraph "BERT Family Models"
        BERT["BertModel<br/>Base bidirectional encoder"]
        ROBERTA["RobertaModel<br/>Optimized BERT variant"]
        DISTILBERT["DistilBertModel<br/>Distilled lightweight version"]
        ELECTRA["ElectraModel<br/>Replaced token detection"]
        ALBERT["AlbertModel<br/>Parameter sharing"]
    end
    
    subgraph "Base Classes"
        PRETRAINED["PreTrainedModel<br/>HF Transformers base"]
        OSLO_MODEL["OsloModel<br/>OSLO parallelization mixin"]
    end
    
    subgraph "Task-Specific Heads"
        MLM["MaskedLM heads"]
        SEQ_CLASS["SequenceClassification heads"] 
        TOKEN_CLASS["TokenClassification heads"]
        QA["QuestionAnswering heads"]
    end
    
    BERT --> PRETRAINED
    ROBERTA --> PRETRAINED
    DISTILBERT --> PRETRAINED
    ELECTRA --> PRETRAINED
    ALBERT --> PRETRAINED
    
    BERT --> OSLO_MODEL
    ROBERTA --> OSLO_MODEL
    DISTILBERT --> OSLO_MODEL
    ELECTRA --> OSLO_MODEL
    ALBERT --> OSLO_MODEL
    
    BERT --> MLM
    BERT --> SEQ_CLASS
    BERT --> TOKEN_CLASS
    BERT --> QA
```

Sources: [oslo/transformers/models/bert/modeling_bert.py:54-85](), [oslo/transformers/models/roberta/modeling_roberta.py:45-88](), [oslo/transformers/models/distilbert/modeling_distilbert.py:46-77](), [oslo/transformers/models/electra/modeling_electra.py:740-776](), [oslo/transformers/models/albert/modeling_albert.py:51-77]()

## Core Architecture Components

OSLO's BERT-family models follow the standard transformer encoder architecture but replace key components with optimized OSLO modules for enhanced performance and parallelization support.

### Model Architecture with OSLO Optimizations

```mermaid
graph TD
    subgraph "BertModel Architecture"
        INPUT["input_ids, attention_mask"]
        
        subgraph "BertEmbeddings"
            WORD_EMB["word_embeddings<br/>nn.Embedding"]
            POS_EMB["position_embeddings<br/>nn.Embedding"] 
            TYPE_EMB["token_type_embeddings<br/>nn.Embedding"]
            LAYER_NORM["LayerNorm<br/>nn.LayerNorm"]
            DROPOUT["dropout<br/>nn.Dropout"]
        end
        
        subgraph "BertEncoder (N layers)"
            subgraph "BertLayer"
                subgraph "BertAttention"
                    SELF_ATTN["BertSelfAttention<br/>Q,K,V: onn.Linear"]
                    SELF_OUT["BertSelfOutput<br/>dense: onn.Linear<br/>dropout: onn.FusedBiasDropout"]
                end
                
                subgraph "Feed Forward"
                    INTERMEDIATE["BertIntermediate<br/>dense: onn.Linear<br/>activation: onn.fused_bias_gelu"]
                    OUTPUT["BertOutput<br/>dense: onn.Linear<br/>dropout: onn.FusedBiasDropout"]
                end
            end
        end
        
        POOLER["BertPooler<br/>Optional pooling layer"]
    end
    
    INPUT --> WORD_EMB
    INPUT --> POS_EMB
    INPUT --> TYPE_EMB
    
    WORD_EMB --> LAYER_NORM
    POS_EMB --> LAYER_NORM
    TYPE_EMB --> LAYER_NORM
    LAYER_NORM --> DROPOUT
    
    DROPOUT --> SELF_ATTN
    SELF_ATTN --> SELF_OUT
    SELF_OUT --> INTERMEDIATE
    INTERMEDIATE --> OUTPUT
    
    OUTPUT --> POOLER
```

Sources: [oslo/transformers/models/bert/modeling_bert.py:87-165](), [oslo/transformers/models/bert/modeling_bert.py:168-328](), [oslo/transformers/models/bert/modeling_bert.py:331-448](), [oslo/transformers/models/bert/modeling_bert.py:452-549]()

### Key OSLO Optimizations

| Component | Standard PyTorch | OSLO Enhancement | Benefits |
|-----------|------------------|------------------|----------|
| Linear Layers | `nn.Linear` | `onn.Linear` | Tensor parallelism support, `skip_bias_add` optimization |
| Dropout + Bias | Separate operations | `onn.FusedBiasDropout` | Fused computation, reduced memory bandwidth |
| GELU + Bias | Separate operations | `onn.fused_bias_gelu` | Fused activation function |
| Loss Functions | `CrossEntropyLoss` | `VocabParallelCrossEntropyLoss*D` | Vocabulary parallel computation |
| Layer Initialization | Standard init | OSLO-aware init | Proper weight initialization for parallel training |

Sources: [oslo/transformers/models/bert/modeling_bert.py:184-186](), [oslo/transformers/models/bert/modeling_bert.py:334-338](), [oslo/transformers/models/bert/modeling_bert.py:423-426]()

## Model Implementations

### BERT

The base BERT implementation in OSLO maintains full compatibility with Hugging Face while adding parallelization capabilities.

**Key Classes:**
- `BertPreTrainedModel`: Base class with OSLO initialization
- `BertModel`: Core bidirectional encoder 
- `BertForMaskedLM`: Masked language modeling
- `BertForSequenceClassification`: Text classification
- `BertForTokenClassification`: Token-level classification
- `BertForQuestionAnswering`: Extractive QA

**Notable Features:**
- LightSeq2 integration for optimized attention (`LSMultiheadAttentionLayer`)
- Gradient checkpointing support
- Multiple parallel loss function variants

Sources: [oslo/transformers/models/bert/modeling_bert.py:736-759](), [oslo/transformers/models/bert/modeling_bert.py:350-361]()

### RoBERTa

RoBERTa extends BERT with optimized training procedures and removes the Next Sentence Prediction objective.

**Key Differences from BERT:**
- Modified positional embedding handling with padding token considerations
- `create_position_ids_from_input_ids` for proper position computation
- Identical architecture with OSLO optimizations

**Classes:** `RobertaModel`, `RobertaForMaskedLM`, `RobertaForSequenceClassification`, etc.

Sources: [oslo/transformers/models/roberta/modeling_roberta.py:142-205](), [oslo/transformers/models/roberta/modeling_roberta.py:702-731]()

### DistilBERT

A distilled version of BERT with 40% fewer parameters while retaining 95% of performance.

**Architecture Differences:**
- Simplified attention mechanism without position embeddings support
- `MultiHeadSelfAttention` instead of separate self-attention and output modules
- `FFN` module with chunked feed-forward computation
- `TransformerBlock` combining attention and FFN

**OSLO Optimizations:**
- `onn.FusedBiasDropout` in FFN layers
- `onn.fused_bias_gelu` activation
- Vocabulary parallel loss functions

Sources: [oslo/transformers/models/distilbert/modeling_distilbert.py:145-249](), [oslo/transformers/models/distilbert/modeling_distilbert.py:252-276](), [oslo/transformers/models/distilbert/modeling_distilbert.py:409-543]()

### ELECTRA

ELECTRA uses a replaced token detection pre-training objective instead of masked language modeling.

**Unique Components:**
- `ElectraGeneratorPredictions`: Generator head for creating replacements
- `ElectraDiscriminatorPredictions`: Discriminator head for detecting replacements
- Separate generator and discriminator models

**Pre-training Architecture:**
- Generator: Small model creating plausible token replacements
- Discriminator: Larger model detecting real vs. replaced tokens
- More efficient than MLM as it learns from all positions

Sources: [oslo/transformers/models/electra/modeling_electra.py:702-738](), [oslo/transformers/models/electra/modeling_electra.py:778-1176]()

### ALBERT

ALBERT reduces parameters through factorized embeddings and parameter sharing across layers.

**Key Innovations:**
- `AlbertLayerGroup`: Groups of shared transformer layers
- `AlbertTransformer`: Manages layer groups and parameter sharing
- Factorized embedding dimensions (`embedding_size` ≠ `hidden_size`)
- `AlbertAttention`: Unified attention mechanism
- Sentence Order Prediction (SOP) instead of NSP

**Parameter Sharing:**
- Multiple virtual layers share the same `AlbertLayer` parameters
- Embedding matrix factorization reduces vocabulary parameters

Sources: [oslo/transformers/models/albert/modeling_albert.py:164-318](), [oslo/transformers/models/albert/modeling_albert.py:370-407](), [oslo/transformers/models/albert/modeling_albert.py:409-477]()

## Parallel Loss Functions

OSLO provides specialized loss functions optimized for different tensor parallelism strategies, automatically handling vocabulary distribution across devices.

### Loss Function Selection

```mermaid
graph TD
    MODEL["Model with parallel_context"]
    
    CHECK_MODE{"Check tensor_parallel_mode"}
    
    TENSOR_1D["ParallelMode.TENSOR_1D<br/>VocabParallelCrossEntropyLoss1D"]
    TENSOR_2D["ParallelMode.TENSOR_2D<br/>VocabParallelCrossEntropyLoss2D"] 
    TENSOR_2P5D["ParallelMode.TENSOR_2P5D<br/>VocabParallelCrossEntropyLoss2p5D"]
    TENSOR_3D["ParallelMode.TENSOR_3D<br/>CrossEntropyLoss (standard)"]
    
    STANDARD["No parallelism<br/>CrossEntropyLoss"]
    
    MODEL --> CHECK_MODE
    CHECK_MODE --> TENSOR_1D
    CHECK_MODE --> TENSOR_2D
    CHECK_MODE --> TENSOR_2P5D
    CHECK_MODE --> TENSOR_3D
    CHECK_MODE --> STANDARD
```

**Implementation Pattern:**
```python
if hasattr(self, "parallel_context") and self.parallel_context.tensor_parallel_size > 1:
    if self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_1D:
        self.loss_fct = VocabParallelCrossEntropyLoss1D(parallel_context=self.parallel_context)
    # ... other modes
else:
    self.loss_fct = CrossEntropyLoss()
```

Sources: [oslo/transformers/models/bert/modeling_bert.py:1033-1058](), [oslo/torch/nn/modules/loss.py:103-133](), [oslo/torch/nn/modules/loss.py:281-322]()

## Usage Patterns

### Model Initialization with OSLO

```python
# Standard initialization
model = BertModel.from_pretrained("bert-base-uncased")

# Apply OSLO parallelization
import oslo
model = oslo.ready(model, parallel_context)
```

### Task-Specific Model Loading

```python
# Masked Language Modeling
mlm_model = BertForMaskedLM.from_pretrained("bert-base-uncased")

# Sequence Classification  
classifier = BertForSequenceClassification.from_pretrained(
    "bert-base-uncased", 
    num_labels=3
)

# Token Classification
token_classifier = BertForTokenClassification.from_pretrained(
    "bert-base-uncased",
    num_labels=9  # NER tags
)
```

### Forward Pass with Parallel Context

The models automatically utilize the parallel context when available:

```python
outputs = model(
    input_ids=input_ids,
    attention_mask=attention_mask,
    labels=labels  # Automatically uses parallel loss functions
)
```

Sources: [oslo/transformers/modeling_utils.py](), [oslo/transformers/models/bert/modeling_bert.py:775-823]()

---

# Page: Performance Optimizations

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/_C/__init__.py](oslo/torch/_C/__init__.py)
- [oslo/torch/_C/csrc/includes/compat.h](oslo/torch/_C/csrc/includes/compat.h)
- [oslo/torch/_C/csrc/includes/tqdm.h](oslo/torch/_C/csrc/includes/tqdm.h)
- [oslo/torch/_C/csrc/includes/type_shim.h](oslo/torch/_C/csrc/includes/type_shim.h)
- [oslo/torch/nn/__init__.py](oslo/torch/nn/__init__.py)
- [oslo/torch/nn/modules/__init__.py](oslo/torch/nn/modules/__init__.py)
- [oslo/torch/nn/modules/functional.py](oslo/torch/nn/modules/functional.py)
- [oslo/torch/optim/__init__.py](oslo/torch/optim/__init__.py)
- [oslo/torch/optim/cpu_adam.py](oslo/torch/optim/cpu_adam.py)
- [oslo/torch/optim/fused_novograd.py](oslo/torch/optim/fused_novograd.py)

</details>



This document covers OSLO's performance optimization features, including fused operations, custom kernels, and optimized optimizers. These optimizations provide significant speedups for large-scale transformer training by reducing memory overhead and computational bottlenecks.

For information about parallelization strategies that provide scaling optimizations, see [Parallelization Strategies](#2). For model-specific optimizations, see [Model Implementations](#4).

## Optimization System Architecture

The performance optimization system in OSLO consists of three main layers: fused operations that combine multiple neural network operations into single kernels, a custom kernel compilation system that builds optimized C++/CUDA implementations, and enhanced optimizers that leverage these kernels for faster parameter updates.

```mermaid
graph TB
    subgraph "User Interface Layer"
        FusedOps["Fused Operations<br/>fused_gelu, fused_layer_norm, etc."]
        FusedOptims["Optimized Optimizers<br/>FusedAdam, CPUAdam, etc."]
        ModuleAPI["Module Replacements<br/>FusedLayerNorm, etc."]
    end
    
    subgraph "Kernel Management Layer"
        KernelGetters["Kernel Getters<br/>get_adam_kernel(), get_layernorm_kernel()"]
        Binders["Kernel Binders<br/>FusedAdamBinder, FusedLayerNormBinder"]
        JITFusion["JIT Fusion Options<br/>_set_jit_fusion_options()"]
    end
    
    subgraph "Implementation Layer"
        CUDAKernels["CUDA Kernels<br/>*.cu files"]
        CPPBindings["C++ Bindings<br/>*Binder.cpp files"]
        TorchScript["TorchScript JIT<br/>@torch.jit.script functions"]
    end
    
    subgraph "Compilation Infrastructure"
        CPPExtension["torch.utils.cpp_extension<br/>Dynamic compilation"]
        NinjaBuilder["Ninja Build System<br/>Parallel compilation"]
        CacheDir["Extension Cache<br/>~/.cache/torch_extensions/oslo"]
    end
    
    FusedOps --> KernelGetters
    FusedOptims --> KernelGetters
    ModuleAPI --> KernelGetters
    
    KernelGetters --> Binders
    Binders --> JITFusion
    
    Binders --> CUDAKernels
    Binders --> CPPBindings
    FusedOps --> TorchScript
    
    Binders --> CPPExtension
    CPPExtension --> NinjaBuilder
    CPPExtension --> CacheDir
    
    style FusedOps fill:#f9f9f9
    style FusedOptims fill:#f9f9f9
    style KernelGetters fill:#e8f4f8
    style Binders fill:#e8f4f8
```

**Sources:** [oslo/torch/nn/modules/functional.py:1-299](), [oslo/torch/_C/__init__.py:1-681](), [oslo/torch/nn/__init__.py:1-54]()

## Fused Operations

Fused operations combine multiple element-wise operations into single optimized kernels, reducing memory bandwidth requirements and kernel launch overhead. OSLO provides both TorchScript-based fusions for simple operations and custom CUDA kernels for complex operations like LayerNorm.

### GeLU and Bias Operations

The framework provides fused implementations of GeLU activation with optional bias addition:

```mermaid
graph LR
    subgraph "TorchScript Fused Operations"
        FusedGeLU["_FusedGeLUFunction<br/>fused_gelu()"]
        FusedBiasGeLU["_FusedBiasGeLUFunction<br/>fused_bias_gelu()"]
        BiasDropout["fused_bias_dropout()"]
    end
    
    subgraph "Implementation Functions"
        GeluForward["_fused_gelu_fwb()<br/>@torch.jit.script"]
        GeluBackward["_fused_gelu_bwd()<br/>@torch.jit.script"]
        BiasGeluForward["_fused_bias_gelu_fwb()<br/>@torch.jit.script"]
        BiasGeluBackward["_fused_bias_gelu_bwd()<br/>@torch.jit.script"]
    end
    
    subgraph "Autograd Integration"
        AutocastHelper["_cast_if_autocast_enabled()<br/>Mixed precision support"]
        AutogradFunction["torch.autograd.Function<br/>Custom backward passes"]
    end
    
    FusedGeLU --> GeluForward
    FusedGeLU --> GeluBackward
    FusedBiasGeLU --> BiasGeluForward
    FusedBiasGeLU --> BiasGeluBackward
    
    FusedGeLU --> AutocastHelper
    FusedBiasGeLU --> AutocastHelper
    
    FusedGeLU --> AutogradFunction
    FusedBiasGeLU --> AutogradFunction
```

The implementations use optimized mathematical approximations and support automatic mixed precision training.

**Sources:** [oslo/torch/nn/modules/functional.py:23-84](), [oslo/torch/nn/modules/functional.py:287-298]()

### Normalization Operations

OSLO provides optimized LayerNorm and RMSNorm implementations with custom CUDA kernels:

| Operation | Function | Mixed Precision Variant | Module Wrapper |
|-----------|----------|------------------------|-----------------|
| LayerNorm | `fused_layer_norm_affine()` | `mixed_dtype_fused_layer_norm_affine()` | `FusedLayerNorm` |
| LayerNorm (no affine) | `fused_layer_norm()` | - | - |
| RMSNorm | `fused_rms_norm_affine()` | `mixed_dtype_fused_rms_norm_affine()` | `FusedRMSNorm` |
| RMSNorm (no affine) | `fused_rms_norm()` | - | - |

These operations use the `get_layernorm_kernel()` function to access optimized CUDA implementations that support forward and backward passes with proper gradient computation.

**Sources:** [oslo/torch/nn/modules/functional.py:87-285](), [oslo/torch/_C/__init__.py:193-206]()

## Custom Kernel System

The custom kernel system provides a sophisticated infrastructure for compiling and loading optimized C++/CUDA kernels at runtime. This system enables OSLO to deliver performance optimizations while maintaining compatibility across different hardware configurations.

### Kernel Compilation Architecture

```mermaid
graph TD
    subgraph "Kernel Access Layer"
        GetKernels["get_*_kernel() Functions<br/>Lazy loading with caching"]
        GlobalVars["Global Kernel Variables<br/>_ADAM_KERNEL, _LAYER_NORM_NORM_KERNEL"]
    end
    
    subgraph "Binder Classes"
        BaseBinder["Binder<br/>Base compilation class"]
        CPUBinder["CPUBinder<br/>CPU-specific compilation"]
        SpecificBinders["FusedAdamBinder<br/>FusedLayerNormBinder<br/>ExpertParallelBinder<br/>etc."]
    end
    
    subgraph "Compilation Configuration"
        SourceFiles["sources()<br/>*.cu, *.cpp files"]
        CompilerArgs["cxx_args(), nvcc_args()<br/>Optimization flags"]
        IncludePaths["includes()<br/>Header directories"]
        Libraries["extra_ldflags()<br/>Linked libraries"]
    end
    
    subgraph "Build System"
        TorchExt["torch.utils.cpp_extension.load<br/>Dynamic compilation"]
        NinjaBuild["Ninja Build System<br/>Parallel compilation"]
        CacheSystem["Extension Cache Directory<br/>~/.cache/torch_extensions/oslo"]
    end
    
    GetKernels --> GlobalVars
    GetKernels --> SpecificBinders
    SpecificBinders --> BaseBinder
    SpecificBinders --> CPUBinder
    
    SpecificBinders --> SourceFiles
    SpecificBinders --> CompilerArgs
    SpecificBinders --> IncludePaths
    SpecificBinders --> Libraries
    
    SpecificBinders --> TorchExt
    TorchExt --> NinjaBuild
    TorchExt --> CacheSystem
```

**Sources:** [oslo/torch/_C/__init__.py:33-239](), [oslo/torch/_C/__init__.py:249-394]()

### Kernel Binder Implementations

The framework includes specialized binders for different optimization categories:

| Binder Class | Purpose | Source Files | Kernel Type |
|-------------|---------|--------------|-------------|
| `FusedAdamBinder` | Adam optimizer | `multi_tensor_adam.cu` | Optimizer |
| `FusedLayerNormBinder` | LayerNorm operations | `fused_layer_norm.cu` | Normalization |
| `ExpertParallelBinder` | MoE operations | `expert_parallel_cuda_kernel.cu` | Parallelization |
| `CPUAdamBinder` | CPU-optimized Adam | `custom_cuda_kernel.cu` | Hybrid CPU/GPU |
| `FusedLambBinder` | LAMB optimizer | `multi_tensor_lamb.cu` | Optimizer |

Each binder handles device capability detection, compiler flag optimization, and library linking for its specific kernel type.

**Sources:** [oslo/torch/_C/__init__.py:531-681]()

### Compilation Features

The kernel system provides several advanced compilation features:

- **Device Capability Detection**: Automatically detects GPU compute capability and generates appropriate CUDA code
- **Mixed Precision Support**: Specialized kernels for FP16/BF16 operations with FP32 accumulation
- **CPU Vector Optimization**: Auto-detection of AVX2/AVX512 support for CPU kernels
- **ROCm Compatibility**: Support for AMD GPUs through ROCm backend detection

**Sources:** [oslo/torch/_C/__init__.py:274-522](), [oslo/torch/_C/csrc/includes/type_shim.h:17-237]()

## Optimized Optimizers

OSLO provides highly optimized implementations of popular optimizers that leverage custom kernels and efficient memory layouts for significant performance improvements over standard PyTorch optimizers.

### FusedAdam and Variants

The framework includes several Adam optimizer variants optimized for different scenarios:

```mermaid
graph TB
    subgraph "Adam Optimizer Family"
        FusedAdam["FusedAdam<br/>GPU-optimized Adam"]
        CPUAdam["CPUAdam<br/>CPU-optimized with GPU sync"]
        FusedLamb["FusedLamb<br/>Large batch training"]
        MixedPrecisionLamb["FusedMixedPrecisionLamb<br/>Mixed precision LAMB"]
    end
    
    subgraph "Underlying Kernels"
        AdamKernel["get_adam_kernel()<br/>multi_tensor_adam.cu"]
        CPUAdamKernel["get_cpu_adam_kernel()<br/>custom_cuda_kernel.cu"]
        LambKernel["get_lamb_kernel()<br/>multi_tensor_lamb.cu"]
        LambMPKernel["get_lamb_mp_kernel()<br/>multi_tensor_lamb_mp.cu"]
    end
    
    subgraph "Key Features"
        MultiTensor["Multi-tensor Operations<br/>Batch parameter updates"]
        MemoryEfficient["Memory Efficiency<br/>Reduced memory allocations"]
        MixedPrecision["Mixed Precision Support<br/>FP16/FP32 state handling"]
        CPUOffload["CPU Offloading<br/>ZeRO optimizer integration"]
    end
    
    FusedAdam --> AdamKernel
    CPUAdam --> CPUAdamKernel
    FusedLamb --> LambKernel
    MixedPrecisionLamb --> LambMPKernel
    
    FusedAdam --> MultiTensor
    CPUAdam --> CPUOffload
    FusedLamb --> MemoryEfficient
    MixedPrecisionLamb --> MixedPrecision
```

**Sources:** [oslo/torch/optim/__init__.py:1-7](), [oslo/torch/optim/cpu_adam.py:1-209]()

### CPUAdam Implementation

The `CPUAdam` optimizer is specifically designed for heterogeneous training scenarios where model parameters reside on CPU memory while maintaining GPU computation efficiency:

Key features:
- **5x-7x speedup** over standard PyTorch Adam when parameters are on CPU
- **ZeRO-Offload integration** for memory-efficient training
- **Vectorized operations** using CPU SIMD instructions (AVX2/AVX512)
- **Automatic state copying** between CPU and GPU to reduce communication overhead

The implementation automatically detects CPU capabilities and optimizes vector operations accordingly.

**Sources:** [oslo/torch/optim/cpu_adam.py:25-97](), [oslo/torch/optim/cpu_adam.py:108-208]()

### Other Specialized Optimizers

| Optimizer | Purpose | Key Features |
|-----------|---------|--------------|
| `FusedNovograd` | Gradient norm-based optimization | Layer-wise norm calculation, norm type selection |
| `FusedAdagrad` | Sparse gradient handling | Multi-tensor operations, memory efficient |
| `FusedSGD` | Simple gradient descent | Vectorized momentum updates |

These optimizers all leverage the multi-tensor application pattern for efficient batched operations across all model parameters.

**Sources:** [oslo/torch/optim/fused_novograd.py:7-264]()

## Integration with OSLO Framework

The performance optimizations integrate seamlessly with OSLO's parallelization strategies and training framework:

- **Tensor Parallelism**: Fused operations work correctly with distributed tensors across multiple GPUs
- **Mixed Precision Training**: All optimizations support automatic mixed precision with proper gradient scaling
- **Memory Optimization**: Optimized optimizers integrate with ZeRO optimizer states for memory efficiency
- **Module Replacement**: Fused operations are available as drop-in replacements for standard PyTorch modules

The optimization system is designed to be transparent to users while providing significant performance benefits across different training scales and hardware configurations.

**Sources:** [oslo/torch/nn/__init__.py:1-54](), [oslo/torch/_C/__init__.py:1-31]()

---

# Page: Fused Operations

# Fused Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/_C/csrc/includes/compat.h](oslo/torch/_C/csrc/includes/compat.h)
- [oslo/torch/_C/csrc/includes/tqdm.h](oslo/torch/_C/csrc/includes/tqdm.h)
- [oslo/torch/_C/csrc/includes/type_shim.h](oslo/torch/_C/csrc/includes/type_shim.h)
- [oslo/torch/nn/__init__.py](oslo/torch/nn/__init__.py)
- [oslo/torch/nn/modules/__init__.py](oslo/torch/nn/modules/__init__.py)
- [oslo/torch/nn/modules/functional.py](oslo/torch/nn/modules/functional.py)

</details>



This document covers OSLO's fused neural network operations system, which provides optimized implementations of common activation functions, normalization layers, and other operations by combining multiple mathematical operations into single kernels. These fused operations reduce memory bandwidth requirements and improve computational efficiency by eliminating intermediate tensor allocations.

For information about custom optimizers and C++/CUDA kernel infrastructure, see [Custom Kernels and Optimizers](#5.2).

## Overview

OSLO's fused operations system provides kernel-level optimizations for frequently used neural network operations. The system combines multiple mathematical operations into single CUDA kernels, reducing memory traffic and improving performance compared to executing operations sequentially.

The fused operations are implemented as PyTorch autograd functions with custom forward and backward passes, integrating seamlessly with PyTorch's automatic differentiation system while providing significant performance improvements.

**Key Features:**
- **Memory Efficiency**: Eliminates intermediate tensor allocations
- **Automatic Mixed Precision**: Supports FP16, BF16, and FP32 computations
- **Custom Autograd**: Implements optimized backward passes
- **JIT Compilation**: Uses `torch.jit.script` for additional optimizations
- **Multi-dtype Support**: Handles mixed precision scenarios

Sources: [oslo/torch/nn/modules/functional.py:1-299](), [oslo/torch/nn/__init__.py:16-26]()

## System Architecture

The fused operations system follows a layered architecture with user-facing functions, autograd implementations, and kernel backends:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UF1["fused_gelu()"]
        UF2["fused_bias_gelu()"]
        UF3["fused_layer_norm_affine()"]
        UF4["fused_rms_norm_affine()"]
        UF5["fused_bias_dropout()"]
    end
    
    subgraph "Autograd Function Layer"
        AF1["_FusedGeLUFunction"]
        AF2["_FusedBiasGeLUFunction"]
        AF3["_FusedLayerNormAffineFunction"]
        AF4["_FusedRMSNormAffineFunction"]
        AF5["_NGramRepeatBlockFunction"]
    end
    
    subgraph "Implementation Layer"
        JIT1["_fused_gelu_fwb()"]
        JIT2["_fused_gelu_bwd()"]
        JIT3["_fused_bias_gelu_fwb()"]
        JIT4["_fused_bias_gelu_bwd()"]
        KERN1["get_layernorm_kernel()"]
        KERN2["get_ngram_repeat_block_kernel()"]
    end
    
    subgraph "Support Systems"
        CAST["_cast_if_autocast_enabled()"]
        AMP["torch.cuda.amp.autocast()"]
    end
    
    UF1 --> AF1
    UF2 --> AF2
    UF3 --> AF3
    UF4 --> AF4
    
    AF1 --> JIT1
    AF1 --> JIT2
    AF2 --> JIT3
    AF2 --> JIT4
    AF3 --> KERN1
    AF4 --> KERN1
    AF5 --> KERN2
    
    UF1 --> CAST
    UF2 --> CAST
    UF3 --> CAST
    UF4 --> CAST
    
    CAST --> AMP
```

Sources: [oslo/torch/nn/modules/functional.py:53-299](), [oslo/torch/_C/__init__.py:5-8]()

## Operation Categories

### Activation Function Fusions

OSLO provides fused implementations for GeLU activation functions with optional bias addition:

| Operation | Function | Description |
|-----------|----------|-------------|
| Fused GeLU | `fused_gelu()` | Single GeLU activation with custom autograd |
| Fused Bias + GeLU | `fused_bias_gelu()` | Combines bias addition and GeLU activation |
| Fused Bias + Dropout | `fused_bias_dropout()` | JIT-compiled bias addition with dropout |

```mermaid
graph LR
    subgraph "GeLU Operations"
        INPUT["Input Tensor"]
        BIAS["Bias Tensor"]
        
        INPUT --> GELU["_fused_gelu_fwb()"]
        INPUT --> BIASED["_fused_bias_gelu_fwb()"]
        BIAS --> BIASED
        
        GELU --> OUT1["GeLU Output"]
        BIASED --> OUT2["Bias + GeLU Output"]
    end
    
    subgraph "Backward Pass"
        GRAD["Gradient Output"]
        GRAD --> BWD1["_fused_gelu_bwd()"]
        GRAD --> BWD2["_fused_bias_gelu_bwd()"]
        BWD1 --> GINPUT1["Input Gradient"]
        BWD2 --> GINPUT2["Input Gradient"]
        BWD2 --> GBIAS["Bias Gradient"]
    end
```

Sources: [oslo/torch/nn/modules/functional.py:23-85](), [oslo/torch/nn/modules/functional.py:287-298]()

### Normalization Function Fusions

The system provides comprehensive fused implementations for LayerNorm and RMSNorm operations:

| Operation | Function | Autograd Class |
|-----------|----------|----------------|
| LayerNorm with Affine | `fused_layer_norm_affine()` | `_FusedLayerNormAffineFunction` |
| LayerNorm without Affine | `fused_layer_norm()` | `_FusedLayerNormFunction` |
| Mixed Dtype LayerNorm | `mixed_dtype_fused_layer_norm_affine()` | `_FusedLayerNormAffineMixedDtypesFunction` |
| RMSNorm with Affine | `fused_rms_norm_affine()` | `_FusedRMSNormAffineFunction` |
| RMSNorm without Affine | `fused_rms_norm()` | `_FusedRMSNormFunction` |
| Mixed Dtype RMSNorm | `mixed_dtype_fused_rms_norm_affine()` | `_FusedRMSNormAffineMixedDtypesFunction` |

Sources: [oslo/torch/nn/modules/functional.py:87-230](), [oslo/torch/nn/modules/functional.py:249-285]()

## Implementation Details

### Autograd Function Architecture

Each fused operation implements a custom `torch.autograd.Function` with optimized forward and backward passes:

```mermaid
graph TB
    subgraph "_FusedGeLUFunction Implementation"
        FWD["forward(ctx, input)"]
        BWD["backward(ctx, grad_output)"]
        
        FWD --> SAVE["ctx.input_tensor = input"]
        FWD --> COMPUTE["_fused_gelu_fwb(input)"]
        
        BWD --> LOAD["input = ctx.input_tensor"]
        BWD --> BCOMPUTE["_fused_gelu_bwd(grad_output, input)"]
    end
    
    subgraph "_FusedLayerNormAffineFunction Implementation"
        LFWD["forward(ctx, input, weight, bias, normalized_shape, eps)"]
        LBWD["backward(ctx, grad_output)"]
        
        LFWD --> KERNEL["get_layernorm_kernel().layer_norm_forward_affine()"]
        LBWD --> BKERNEL["get_layernorm_kernel().layer_norm_backward_affine()"]
    end
```

Sources: [oslo/torch/nn/modules/functional.py:53-68](), [oslo/torch/nn/modules/functional.py:87-119]()

### Mixed Precision Support

The system includes sophisticated mixed precision handling through the `_cast_if_autocast_enabled` function and autocast contexts:

```mermaid
graph LR
    subgraph "Mixed Precision Flow"
        ARGS["Function Arguments"]
        CAST["_cast_if_autocast_enabled()"]
        AUTOCAST["torch.cuda.amp.autocast(enabled=False)"]
        FUNC["Autograd Function.apply()"]
        
        ARGS --> CAST
        CAST --> AUTOCAST
        AUTOCAST --> FUNC
    end
    
    subgraph "Type Dispatch in Kernels"
        KERNEL["CUDA Kernel"]
        DISPATCH["DISPATCH_FLOAT_HALF_AND_BFLOAT()"]
        FP32["scalar_t = float"]
        FP16["scalar_t = at::Half"]
        BF16["scalar_t = at::BFloat16"]
        
        KERNEL --> DISPATCH
        DISPATCH --> FP32
        DISPATCH --> FP16
        DISPATCH --> BF16
    end
```

Sources: [oslo/torch/nn/modules/functional.py:16-21](), [oslo/torch/nn/modules/functional.py:249-252](), [oslo/torch/_C/csrc/includes/type_shim.h:33-52]()

### Kernel Integration

The fused operations integrate with OSLO's custom kernel system through lazy-loaded kernel functions:

| Kernel Function | Purpose | Operations |
|-----------------|---------|------------|
| `get_layernorm_kernel()` | LayerNorm and RMSNorm operations | `layer_norm_forward_affine`, `layer_norm_backward_affine`, `rms_norm_forward_affine`, `rms_norm_backward_affine` |
| `get_ngram_repeat_block_kernel()` | N-gram repetition blocking | `forward` (for beam search optimization) |

The kernels support multiple data type combinations through sophisticated dispatch macros defined in [oslo/torch/_C/csrc/includes/type_shim.h:17-237]().

Sources: [oslo/torch/nn/modules/functional.py:5-8](), [oslo/torch/nn/modules/functional.py:95-96](), [oslo/torch/nn/modules/functional.py:235-238]()

## Usage Patterns

### Direct Function Calls

Fused operations can be used as direct replacements for standard PyTorch operations:

```python
# Standard approach
x = input + bias
output = torch.nn.functional.gelu(x)

# Fused approach
output = fused_bias_gelu(input, bias)
```

### Integration with Model Layers

The fused operations are designed to integrate with OSLO's parallel layer implementations, particularly in normalization layers like `FusedLayerNorm` and `MixedFusedLayerNorm`.

Sources: [oslo/torch/nn/__init__.py:32-36](), [oslo/torch/nn/modules/functional.py:287-293]()

---

# Page: Custom Kernels and Optimizers

# Custom Kernels and Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/_C/__init__.py](oslo/torch/_C/__init__.py)
- [oslo/torch/optim/__init__.py](oslo/torch/optim/__init__.py)
- [oslo/torch/optim/cpu_adam.py](oslo/torch/optim/cpu_adam.py)
- [oslo/torch/optim/fused_novograd.py](oslo/torch/optim/fused_novograd.py)

</details>



This page covers OSLO's custom kernel system and optimized optimizers that provide significant performance improvements over standard PyTorch implementations. The custom kernels are implemented in C++/CUDA and compiled on-demand, while the optimized optimizers leverage these kernels for fused operations and specialized hardware implementations.

For information about fused neural network operations like GELU and LayerNorm, see [Fused Operations](#5.1).

## Custom Kernel System Architecture

OSLO implements a sophisticated kernel compilation and loading system through the `oslo.torch._C` module. The system uses a lazy loading pattern where kernels are compiled only when first requested, with compilation results cached for subsequent use.

```mermaid
graph TD
    subgraph "Kernel Loading Interface"
        GET_ADAM["get_adam_kernel()"]
        GET_ADAGRAD["get_adagrad_kernel()"] 
        GET_NOVOGRAD["get_novograd_kernel()"]
        GET_SGD["get_sgd_kernel()"]
        GET_LAMB["get_lamb_kernel()"]
        GET_CPU_ADAM["get_cpu_adam_kernel()"]
        GET_LAYERNORM["get_layernorm_kernel()"]
    end
    
    subgraph "Binder System"
        BASE_BINDER["Binder"]
        CPU_BINDER["CPUBinder"]
    end
    
    subgraph "Optimizer Kernel Binders"
        ADAM_BINDER["FusedAdamBinder"]
        ADAGRAD_BINDER["FusedAdagradBinder"]
        NOVOGRAD_BINDER["FusedNovogradBinder"]
        SGD_BINDER["FusedSGDBinder"]
        LAMB_BINDER["FusedLambBinder"]
        CPU_ADAM_BINDER["CPUAdamBinder"]
    end
    
    subgraph "Other Kernel Binders"
        LAYERNORM_BINDER["FusedLayerNormBinder"]
        EXPERT_BINDER["ExpertParallelBinder"]
        NGRAM_BINDER["NgramRepeatBlockBinder"]
    end
    
    subgraph "Compilation System"
        CPP_EXT["torch.utils.cpp_extension"]
        SOURCES["C++/CUDA Source Files"]
        COMPILED["Compiled Kernel Modules"]
    end
    
    GET_ADAM --> ADAM_BINDER
    GET_ADAGRAD --> ADAGRAD_BINDER
    GET_NOVOGRAD --> NOVOGRAD_BINDER
    GET_SGD --> SGD_BINDER
    GET_LAMB --> LAMB_BINDER
    GET_CPU_ADAM --> CPU_ADAM_BINDER
    GET_LAYERNORM --> LAYERNORM_BINDER
    
    BASE_BINDER --> ADAM_BINDER
    BASE_BINDER --> ADAGRAD_BINDER
    BASE_BINDER --> NOVOGRAD_BINDER
    BASE_BINDER --> SGD_BINDER
    BASE_BINDER --> LAMB_BINDER
    BASE_BINDER --> LAYERNORM_BINDER
    BASE_BINDER --> EXPERT_BINDER
    BASE_BINDER --> NGRAM_BINDER
    
    CPU_BINDER --> CPU_ADAM_BINDER
    
    ADAM_BINDER --> CPP_EXT
    ADAGRAD_BINDER --> CPP_EXT
    NOVOGRAD_BINDER --> CPP_EXT
    SGD_BINDER --> CPP_EXT
    LAMB_BINDER --> CPP_EXT
    CPU_ADAM_BINDER --> CPP_EXT
    LAYERNORM_BINDER --> CPP_EXT
    
    CPP_EXT --> SOURCES
    SOURCES --> COMPILED
```

Sources: [oslo/torch/_C/__init__.py:33-238]()

## Available Kernels and Optimizers

OSLO provides an extensive collection of optimized kernels and optimizers designed for different hardware targets and use cases.

### Optimizer Kernels

| Optimizer | Kernel Function | Binder Class | Target Hardware |
|-----------|----------------|--------------|-----------------|
| Adam | `get_adam_kernel()` | `FusedAdamBinder` | CUDA |
| Adagrad | `get_adagrad_kernel()` | `FusedAdagradBinder` | CUDA |
| Novograd | `get_novograd_kernel()` | `FusedNovogradBinder` | CUDA |
| SGD | `get_sgd_kernel()` | `FusedSGDBinder` | CUDA |
| Lamb | `get_lamb_kernel()` | `FusedLambBinder` | CUDA |
| Mixed Precision Lamb | `get_lamb_mp_kernel()` | `FusedMixedPrecisionLambBinder` | CUDA |
| CPU Adam | `get_cpu_adam_kernel()` | `CPUAdamBinder` | CPU |
| CPU Adagrad | `get_cpu_adagrad_kernel()` | `CPUAdagradBinder` | CPU |

Sources: [oslo/torch/_C/__init__.py:11-23](), [oslo/torch/_C/__init__.py:555-681]()

### Utility Kernels

| Function | Kernel Function | Binder Class | Purpose |
|----------|----------------|--------------|---------|
| L2 Norm | `get_l2norm_kernel()` | `FusedL2NormBinder` | Gradient norm computation |
| Mixed Precision L2 Norm | `get_l2norm_mp_kernel()` | `FusedMixedPrecisionL2NormBinder` | FP16/FP32 norm computation |
| Layer Norm | `get_layernorm_kernel()` | `FusedLayerNormBinder` | Fused layer normalization |
| Expert Parallel | `get_expert_parallel_kernel()` | `ExpertParallelBinder` | MoE routing operations |
| N-gram Repeat Block | `get_ngram_repeat_block_kernel()` | `NgramRepeatBlockBinder` | Text generation constraints |

Sources: [oslo/torch/_C/__init__.py:97-238](), [oslo/torch/_C/__init__.py:531-651]()

## Optimizer Implementations

```mermaid
graph TD
    subgraph "OSLO Optimized Optimizers"
        FUSED_ADAM["FusedAdam"]
        FUSED_ADAGRAD["FusedAdagrad"]
        FUSED_NOVOGRAD["FusedNovograd"]
        FUSED_SGD["FusedSGD"]
        FUSED_LAMB["FusedLamb"]
        FUSED_MP_LAMB["FusedMixedPrecisionLamb"]
        CPU_ADAM["CPUAdam"]
    end
    
    subgraph "Kernel Dependencies"
        ADAM_KERNEL["get_adam_kernel()"]
        ADAGRAD_KERNEL["get_adagrad_kernel()"]
        NOVOGRAD_KERNEL["get_novograd_kernel()"]
        SGD_KERNEL["get_sgd_kernel()"]
        LAMB_KERNEL["get_lamb_kernel()"]
        LAMB_MP_KERNEL["get_lamb_mp_kernel()"]
        CPU_ADAM_KERNEL["get_cpu_adam_kernel()"]
    end
    
    subgraph "Multi-tensor Support"
        MULTI_TENSOR["multi_tensor_applier"]
        BATCH_OPS["Batched Operations"]
    end
    
    FUSED_ADAM --> ADAM_KERNEL
    FUSED_ADAGRAD --> ADAGRAD_KERNEL
    FUSED_NOVOGRAD --> NOVOGRAD_KERNEL
    FUSED_SGD --> SGD_KERNEL
    FUSED_LAMB --> LAMB_KERNEL
    FUSED_MP_LAMB --> LAMB_MP_KERNEL
    CPU_ADAM --> CPU_ADAM_KERNEL
    
    FUSED_NOVOGRAD --> MULTI_TENSOR
    MULTI_TENSOR --> BATCH_OPS
```

Sources: [oslo/torch/optim/__init__.py:1-7](), [oslo/torch/optim/fused_novograd.py:1-264](), [oslo/torch/optim/cpu_adam.py:1-209]()

### CPUAdam Implementation

The `CPUAdam` optimizer provides highly optimized CPU implementations of the Adam and AdamW algorithms, offering 5x to 7x speedup over standard PyTorch optimizers. It supports heterogeneous training scenarios where optimizer states are offloaded to CPU memory.

Key features:
- **Vectorized Implementation**: Uses SIMD instructions for optimal CPU performance
- **ZeRO-Offload Integration**: Designed to work with parameter offloading strategies
- **Dual Update Modes**: Can update parameters on CPU and optionally copy back to GPU
- **Mixed Precision Support**: Maintains FP32 optimizer states regardless of parameter precision

Sources: [oslo/torch/optim/cpu_adam.py:25-67](), [oslo/torch/optim/cpu_adam.py:85-96]()

### FusedNovograd Implementation

The `FusedNovograd` optimizer implements a fused version of the Novograd algorithm with multi-tensor batching for improved performance.

Key optimizations:
- **Fused Operations**: Combines multiple elementwise operations into single kernels
- **Multi-tensor Apply**: Batches updates across all model parameters
- **Gradient Norm Caching**: Efficiently computes and caches gradient norms
- **Mixed Precision**: Supports both FP16 and FP32 parameter types

Sources: [oslo/torch/optim/fused_novograd.py:7-68](), [oslo/torch/optim/fused_novograd.py:98-104]()

## Kernel Compilation and Loading

The kernel compilation system uses a sophisticated caching mechanism to avoid recompiling kernels across training runs.

### Binder Base Classes

The `Binder` class provides the foundation for all kernel compilation:

```mermaid
graph TD
    subgraph "Binder Class Hierarchy"
        BINDER["Binder"]
        CPU_BINDER["CPUBinder"]
        
        FUSED_BINDERS["Fused*Binder classes"]
        CPU_BINDERS["CPU*Binder classes"]
    end
    
    subgraph "Compilation Process"
        SOURCES_METHOD["sources()"]
        INCLUDES_METHOD["includes()"]
        CXX_ARGS["cxx_args()"]
        NVCC_ARGS["nvcc_args()"]
        BIND_METHOD["bind()"]
    end
    
    subgraph "Environment Detection"
        CUDA_COMPAT["get_compatibility_version()"]
        ROCM_CHECK["is_rocm_pytorch()"]
        CPU_ARCH["cpu_arch()"]
        SIMD_WIDTH["simd_width()"]
    end
    
    BINDER --> FUSED_BINDERS
    CPU_BINDER --> CPU_BINDERS
    
    BINDER --> SOURCES_METHOD
    BINDER --> INCLUDES_METHOD
    BINDER --> CXX_ARGS
    BINDER --> NVCC_ARGS
    BINDER --> BIND_METHOD
    
    CPU_BINDER --> CPU_ARCH
    CPU_BINDER --> SIMD_WIDTH
    
    BINDER --> CUDA_COMPAT
    BINDER --> ROCM_CHECK
    
    BIND_METHOD --> "torch.utils.cpp_extension.load"
```

Sources: [oslo/torch/_C/__init__.py:249-395](), [oslo/torch/_C/__init__.py:397-529]()

### Compilation Configuration

The system automatically detects hardware capabilities and configures compilation flags:

- **CUDA Compatibility**: Detects GPU compute capability and sets appropriate compilation targets
- **CPU Architecture**: Uses `cpuinfo` or `lscpu` to detect CPU features and set SIMD optimizations  
- **ROCm Support**: Automatically detects and configures for AMD ROCm environments
- **Extension Caching**: Uses `TORCH_EXTENSIONS_DIR` for persistent kernel caching

Sources: [oslo/torch/_C/__init__.py:274-277](), [oslo/torch/_C/__init__.py:450-522](), [oslo/torch/_C/__init__.py:291-293]()

## Usage Patterns

### Lazy Loading Pattern

All kernel functions follow a consistent lazy loading pattern that ensures kernels are compiled only when needed:

```python
# Global kernel cache
_ADAM_KERNEL = None

def get_adam_kernel():
    global _ADAM_KERNEL
    if _ADAM_KERNEL is None:
        _ADAM_KERNEL = FusedAdamBinder().bind()
    return _ADAM_KERNEL
```

Sources: [oslo/torch/_C/__init__.py:33-46]()

### Error Handling

The system provides comprehensive error handling for compilation failures:

- **Environment Validation**: Checks for required dependencies (`ninja`, `pybind11`)
- **CUDA Environment**: Validates CUDA installation and configuration
- **Graceful Degradation**: Falls back to standard implementations when compilation fails

Sources: [oslo/torch/_C/__init__.py:41-44](), [oslo/torch/_C/__init__.py:284-288]()

### Integration with Optimizers

Optimizers integrate with the kernel system through direct kernel acquisition:

```python
# In FusedNovograd.__init__()
fused_novogard_cuda = get_novograd_kernel()
self.multi_tensor_novograd = fused_novogard_cuda.multi_tensor_novograd

# In CPUAdam.__init__()
self.ds_opt_adam = get_cpu_adam_kernel()
```

Sources: [oslo/torch/optim/fused_novograd.py:98-104](), [oslo/torch/optim/cpu_adam.py:85-96]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [oslo/torch/distributed/_initializers/initializer_tensor_3d.py](oslo/torch/distributed/_initializers/initializer_tensor_3d.py)
- [oslo/torch/distributed/nn/__init__.py](oslo/torch/distributed/nn/__init__.py)
- [oslo/torch/distributed/nn/functional.py](oslo/torch/distributed/nn/functional.py)
- [oslo/torch/nn/parallel/tensor_parallel/utils.py](oslo/torch/nn/parallel/tensor_parallel/utils.py)

</details>



This page covers advanced usage patterns and lower-level implementation details for power users and contributors to the OSLO framework. The material here focuses on internal mechanisms, distributed communication primitives, development workflows, and optimization techniques that underpin OSLO's high-level APIs.

For basic usage of parallelization strategies, see [Parallelization Strategies](#2). For information about performance optimizations at the user level, see [Performance Optimizations](#5). For development setup and contribution guidelines, see [Development and Contributing](#6.2).

## Core Distributed Communication Primitives

OSLO's parallelization strategies are built on a foundation of distributed communication primitives that handle tensor synchronization across processes. These operations are implemented in the `oslo.torch.distributed.nn.functional` module and provide the building blocks for all higher-level parallelization strategies.

**Distributed Communication Architecture**

```mermaid
graph TB
    subgraph "High-Level APIs"
        TP["TensorParallel"]
        PP["PipelineParallel"] 
        DP["DataParallel"]
        EP["ExpertParallel"]
    end
    
    subgraph "Communication Primitives"
        AG["all_gather()"]
        RS["reduce_scatter()"]
        AR["all_reduce()"]
        BC["broadcast()"]
        RD["reduce()"]
        SC["scatter()"]
        SOL["scatter_object_list()"]
    end
    
    subgraph "Point-to-Point Operations"
        P2P["_P2P"]
        SEND["send()"]
        RECV["recv()"]
    end
    
    subgraph "Specialized Operations"
        RQK["ring_qk()"]
        RAV["ring_av()"]
        RINGQK["_RingQK"]
        RINGAV["_RingAV"]
    end
    
    subgraph "PyTorch Backend"
        DIST["torch.distributed"]
        NCCL["NCCL Backend"]
        GLOO["Gloo Backend"]
    end
    
    TP --> AG
    TP --> RS
    TP --> AR
    
    PP --> SEND
    PP --> RECV
    
    DP --> AR
    DP --> RS
    
    EP --> SOL
    EP --> AG
    
    AG --> DIST
    RS --> DIST
    AR --> DIST
    BC --> DIST
    RD --> DIST
    SC --> DIST
    SOL --> DIST
    
    SEND --> P2P
    RECV --> P2P
    P2P --> DIST
    
    RQK --> RINGQK
    RAV --> RINGAV
    RINGQK --> AG
    RINGAV --> AG
    
    DIST --> NCCL
    DIST --> GLOO
```

**Sources:** [oslo/torch/distributed/nn/functional.py:1-292]()

### Core Communication Operations

The fundamental communication operations support both synchronous and asynchronous execution patterns:

| Operation | Purpose | Key Parameters | Async Support |
|-----------|---------|----------------|---------------|
| `all_gather` | Gather tensors from all processes | `tensor`, `dim`, `parallel_context`, `parallel_mode` | Yes |
| `reduce_scatter` | Reduce and scatter results | `tensor`, `dim`, `op`, `parallel_context`, `parallel_mode` | Yes |
| `all_reduce` | Reduce across all processes | `tensor`, `op`, `parallel_context`, `parallel_mode` | Yes |
| `broadcast` | Broadcast from source rank | `tensor`, `src`, `parallel_context`, `parallel_mode` | Yes |
| `send`/`recv` | Point-to-point communication | `data`, `src_rank`, `dst_rank`, `parallel_context` | No |

**Sources:** [oslo/torch/distributed/nn/functional.py:43-195]()

### Process Group Management

All communication operations accept `parallel_context` and `parallel_mode` parameters that determine which process group to use. The system automatically handles:

- CPU vs GPU group selection based on `on_cpu` parameter
- Fallback to single-process execution when `world_size == 1`
- Proper tensor contiguity and device placement
- Backend-specific optimizations (NCCL vs Gloo)

**Sources:** [oslo/torch/distributed/nn/functional.py:63-67](), [oslo/torch/distributed/nn/functional.py:103-107]()

## Process Group Initialization Patterns

Complex parallelization strategies like 3D tensor parallelism require sophisticated process group topologies. OSLO uses a hierarchical initialization system that creates multiple interconnected process groups with specific communication patterns.

**3D Tensor Parallelism Process Group Architecture**

```mermaid
graph TD
    subgraph "Initialization Entry Point"
        TPI["TensorParallel3DGroupInitializer"]
    end
    
    subgraph "Group Calculators"
        NG["num_group = world_size // tensor_parallel_size"]
        CD["cubic_dim = tensor_parallel_size^(1/3)"]
    end
    
    subgraph "Specialized Initializers"
        INPUT["_TensorParallel3DInputGroupInitializer"]
        WEIGHT["_TensorParallel3DWeightGroupInitializer"] 
        OUTPUT["_TensorParallel3DOutputGroupInitializer"]
    end
    
    subgraph "Process Group Creation"
        IG["Input Groups<br/>ranks[i,j,*]"]
        WG["Weight Groups<br/>ranks[*,j,k]"]
        OG["Output Groups<br/>ranks[i,*,k]"]
    end
    
    subgraph "PyTorch Groups"
        DNG["dist.new_group(ranks)"]
        DNGCPU["dist.new_group(ranks, backend='gloo')"]
    end
    
    subgraph "ParallelMode Assignment"
        PMI["ParallelMode.TENSOR_3D_INPUT"]
        PMW["ParallelMode.TENSOR_3D_WEIGHT"]
        PMO["ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    TPI --> NG
    TPI --> CD
    
    TPI --> INPUT
    TPI --> WEIGHT  
    TPI --> OUTPUT
    
    INPUT --> IG
    WEIGHT --> WG
    OUTPUT --> OG
    
    IG --> DNG
    WG --> DNG
    OG --> DNG
    
    DNG --> DNGCPU
    
    INPUT --> PMI
    WEIGHT --> PMW
    OUTPUT --> PMO
```

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194]()

### 3D Process Group Mathematics

The 3D tensor parallelism strategy partitions processes into a cubic topology where each process participates in three different process groups:

- **Input Groups**: Processes that share the same `i` and `k` coordinates but vary in `j`
- **Weight Groups**: Processes that share the same `j` and `k` coordinates but vary in `i`  
- **Output Groups**: Processes that share the same `i` and `j` coordinates but vary in `k`

The rank calculation formula for a process at position `(i,j,k)` in the cube is:
```
rank = h * cubic_dim³ + i + cubic_dim * (j + cubic_dim * k)
```

Where `h` represents the tensor parallel group number when multiple such groups exist.

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:36-41](), [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:163-167]()

### Initialization Validation

The system enforces strict mathematical constraints:

```python
assert self.tensor_parallel_size == self.cubic_dim**3
```

This ensures that the tensor parallel size is a perfect cube, which is required for the 3D algorithm to work correctly.

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:165-167]()

## Tensor Manipulation Utilities

OSLO provides a comprehensive set of utility functions for splitting and gathering tensors across different parallelization dimensions. These utilities are used internally by all parallelization strategies to partition model parameters and activations.

**Tensor Splitting and Gathering Operations**

```mermaid
graph LR
    subgraph "1D Operations"
        S1D["split_1d()"]
        G1D["gather_1d()"] 
    end
    
    subgraph "2D Operations"
        SB2D["split_batch_2d()"]
        S2D["split_2d()"]
        SE2D["split_embedding_2d()"]
        SL2D["split_layernorm_2d()"]
        SBI2D["split_bias_2d()"]
        G2D["gather_2d()"]
    end
    
    subgraph "2.5D Operations"
        SB25D["split_batch_2p5d()"]
        S25D["split_2p5d()"]
        SL25D["split_layernorm_2p5d()"]
        SBI25D["split_bias_2p5d()"]
        SE25D["split_embedding_2p5d()"]
        G25D["gather_2p5d()"]
    end
    
    subgraph "3D Operations"
        SB3D["split_batch_3d()"]
        SI3D["split_input_3d()"]
        SW3D["split_weight_3d()"]
        SL3D["split_layernorm_3d()"]
        SBI3D["split_bias_3d()"]
        SE3D["split_embedding_3d()"]
        GO3D["gather_output_3d()"]
    end
    
    subgraph "ParallelMode Usage"
        PM1D["ParallelMode.TENSOR_1D"]
        PM2DR["ParallelMode.TENSOR_2D_ROW"]
        PM2DC["ParallelMode.TENSOR_2D_COL"]
        PM25DR["ParallelMode.TENSOR_2P5D_ROW"]
        PM25DC["ParallelMode.TENSOR_2P5D_COL"]
        PM3DI["ParallelMode.TENSOR_3D_INPUT"]
        PM3DW["ParallelMode.TENSOR_3D_WEIGHT"]
        PM3DO["ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    S1D --> PM1D
    G1D --> PM1D
    
    S2D --> PM2DR
    S2D --> PM2DC
    G2D --> PM2DR
    G2D --> PM2DC
    
    S25D --> PM25DR
    S25D --> PM25DC
    G25D --> PM25DR
    G25D --> PM25DC
    
    SW3D --> PM3DI
    SW3D --> PM3DW
    SW3D --> PM3DO
    GO3D --> PM3DI
    GO3D --> PM3DW
    GO3D --> PM3DO
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/utils.py:1-227]()

### Dimension-Specific Splitting Patterns

Each parallelization strategy requires different tensor splitting patterns:

**1D Tensor Parallelism:**
- Simple chunking along a specified dimension
- Uses `tensor.chunk(world_size, dim=dim)[local_rank]`

**2D Tensor Parallelism (SUMMA Algorithm):**
- Splits along both row and column dimensions
- Sequential application: first split by columns, then by rows
- Different patterns for embeddings, layer norms, and biases

**2.5D Tensor Parallelism (Enhanced SUMMA):**
- Adds depth partitioning to 2D approach
- Batch dimension splitting for input tensors
- Specialized handling for different layer types

**3D Tensor Parallelism (Cubic Algorithm):**
- Three-dimensional partitioning across input, weight, and output dimensions
- Complex gather operation requiring three sequential `all_gather` calls
- Careful coordinate management for proper reconstruction

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/utils.py:7-11](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:32-39](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:95-102](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:170-181]()

## Development and Contribution Workflow

OSLO maintains code quality through automated tooling and continuous integration. The development workflow enforces consistency and prevents common issues through pre-commit hooks and automated testing.

### Pre-commit Hook Configuration

The project uses multiple code quality tools configured in `.pre-commit-config.yaml`:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `check-ast` | Python syntax validation | Built-in hook |
| `black` | Code formatting | Python 3.8, consistent style |
| `clang-format` | C++/CUDA formatting | For custom kernels |
| `codespell` | Spelling checker | Custom ignore list for technical terms |
| `check-added-large-files` | File size limits | 500KB maximum |

**Sources:** [.pre-commit-config.yaml:6-47]()

### Continuous Integration Pipeline

The GitHub Actions workflow validates all pull requests:

```yaml
name: Pull Request
on: [pull_request]
jobs:
  pre-commit:
    runs-on: ubuntu-20.04
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - uses: pre-commit/action@v2.0.3
```

**Sources:** [.github/workflows/pull_request.yml:1-14]()

### Code Style Requirements

- **Python**: Formatted with Black using Python 3.8 compatibility
- **C++/CUDA**: Formatted with clang-format for kernel implementations  
- **Documentation**: Spell-checked with custom technical vocabulary
- **Files**: Unix line endings (LF), no trailing whitespace, proper encoding

**Sources:** [.pre-commit-config.yaml:33-37](), [.pre-commit-config.yaml:28-31](), [.pre-commit-config.yaml:39-47]()

## Ring Attention Implementation

OSLO includes optimized ring attention mechanisms that enable memory-efficient attention computation across multiple devices. This is particularly useful for long sequence processing where attention matrices become prohibitively large.

### Ring Attention Operations

The ring attention implementation splits the attention computation into two phases:

1. **Query-Key Phase** (`ring_qk`): Computes attention scores in a ring-reduce pattern
2. **Attention-Value Phase** (`ring_av`): Applies attention weights to values using ring communication

```python
def ring_qk(sub_q: Tensor, sub_k: Tensor, parallel_context: ParallelContext):
    return _RingQK.apply(sub_q, sub_k, parallel_context)

def ring_av(sub_attn: Tensor, sub_v: Tensor, parallel_context: ParallelContext):
    return _RingAV.apply(sub_attn, sub_v, parallel_context)
```

These functions use custom autograd operations (`_RingQK` and `_RingAV`) that implement both forward and backward passes with proper gradient handling across the ring topology.

**Sources:** [oslo/torch/distributed/nn/functional.py:286-291](), [oslo/torch/distributed/nn/_ring_self_attention.py]()

### Memory Efficiency Benefits

Ring attention reduces peak memory usage from O(sequence_length²) to O(sequence_length²/num_devices) while maintaining computational equivalence to standard attention. This enables processing of sequences that would otherwise exceed GPU memory limits.

**Sources:** [oslo/torch/distributed/nn/functional.py:10]()

---

# Page: Distributed Operations

# Distributed Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/distributed/nn/__init__.py](oslo/torch/distributed/nn/__init__.py)
- [oslo/torch/distributed/nn/functional.py](oslo/torch/distributed/nn/functional.py)

</details>



This document covers the low-level distributed communication primitives provided by OSLO that serve as building blocks for all parallelization strategies. These operations handle collective communication, point-to-point messaging, and specialized computations like ring attention across distributed process groups.

For information about how these operations are used in specific parallelization strategies, see [Tensor Parallelism](#2.1), [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4). For the high-level coordination framework that manages process groups, see [Core Concepts](#1.2).

## Overview

OSLO's distributed operations provide a unified functional API for communication across different parallel process groups. All operations integrate with `ParallelContext` and `ParallelMode` to ensure proper routing of communication within the correct process groups for each parallelization strategy.

### Operation Categories

```mermaid
graph TD
    subgraph "OSLO Distributed Operations"
        FUNC["oslo.torch.distributed.nn.functional"]
    end
    
    subgraph "Collective Communication"
        AG["all_gather()"]
        RS["reduce_scatter()"] 
        AR["all_reduce()"]
        BC["broadcast()"]
        RD["reduce()"]
    end
    
    subgraph "Point-to-Point Communication"
        SEND["send()"]
        RECV["recv()"]
        P2P["_P2P"]
    end
    
    subgraph "Scatter Operations"
        SC["scatter()"]
        SOL["scatter_object_list()"]
    end
    
    subgraph "Specialized Operations"
        RQK["ring_qk()"]
        RAV["ring_av()"]
        RING["_RingQK/_RingAV"]
    end
    
    subgraph "Context Integration"
        PC["ParallelContext"]
        PM["ParallelMode"]
    end
    
    FUNC --> AG
    FUNC --> RS
    FUNC --> AR
    FUNC --> BC
    FUNC --> RD
    FUNC --> SEND
    FUNC --> RECV
    FUNC --> SC
    FUNC --> SOL
    FUNC --> RQK
    FUNC --> RAV
    
    SEND --> P2P
    RECV --> P2P
    RQK --> RING
    RAV --> RING
    
    AG --> PC
    RS --> PC
    AR --> PC
    BC --> PC
    RD --> PC
    SEND --> PC
    RECV --> PC
    SC --> PC
    SOL --> PC
    RQK --> PC
    RAV --> PC
    
    PC --> PM
```

Sources: [oslo/torch/distributed/nn/functional.py:1-292]()

## Collective Communication Operations

### Core Collective Operations

OSLO provides five primary collective communication operations that form the backbone of distributed tensor operations:

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `all_gather` | Gather tensors from all processes | `tensor`, `dim`, `parallel_context`, `parallel_mode` |
| `reduce_scatter` | Reduce and scatter result chunks | `tensor`, `dim`, `op`, `parallel_context`, `parallel_mode` |
| `all_reduce` | Reduce across all processes | `tensor`, `op`, `parallel_context`, `parallel_mode` |
| `broadcast` | Broadcast from source rank | `tensor`, `src`, `parallel_context`, `parallel_mode` |
| `reduce` | Reduce to destination rank | `tensor`, `dst`, `op`, `parallel_context`, `parallel_mode` |

### All-Gather Implementation

The `all_gather` operation collects tensor chunks from all processes in a parallel group and concatenates them along a specified dimension:

```mermaid
graph LR
    subgraph "all_gather Flow"
        INPUT["Input Tensor"]
        CHECK["world_size == 1?"]
        SHAPE["Calculate output shape"]
        CHUNKS["Create tensor chunks"]
        GATHER["dist.all_gather()"]
        TRANSPOSE["Transpose result"]
        OUTPUT["Concatenated tensor"]
    end
    
    INPUT --> CHECK
    CHECK -->|Yes| OUTPUT
    CHECK -->|No| SHAPE
    SHAPE --> CHUNKS
    CHUNKS --> GATHER
    GATHER --> TRANSPOSE
    TRANSPOSE --> OUTPUT
```

The implementation handles dimension transposition to ensure efficient memory layout and supports both synchronous and asynchronous execution modes.

Sources: [oslo/torch/distributed/nn/functional.py:43-78]()

### Reduce-Scatter Implementation  

The `reduce_scatter` operation performs element-wise reduction across processes and distributes chunks of the result:

```mermaid
graph LR
    subgraph "reduce_scatter Flow"
        INPUT["Input Tensor"]
        CHECK["world_size == 1?"]
        SPLIT["torch.chunk(tensor, world_size)"]
        CREATE["Create output tensor"]
        REDUCE["dist.reduce_scatter()"]
        OUTPUT["Reduced chunk"]
    end
    
    INPUT --> CHECK
    CHECK -->|Yes| OUTPUT
    CHECK -->|No| SPLIT
    SPLIT --> CREATE
    CREATE --> REDUCE
    REDUCE --> OUTPUT
```

This operation is crucial for tensor parallelism where computations are distributed and results need to be combined efficiently.

Sources: [oslo/torch/distributed/nn/functional.py:81-114]()

## Point-to-Point Communication

### Send and Receive Operations

OSLO provides point-to-point communication through `send` and `recv` functions that delegate to the internal `_P2P` class:

```mermaid
graph TD
    subgraph "Point-to-Point Communication"
        SEND_FUNC["send()"]
        RECV_FUNC["recv()"]
        P2P_CLASS["_P2P"]
    end
    
    subgraph "Pipeline Integration"
        PP_MODE["ParallelMode.PIPELINE"]
        RANK_CHECK["Local rank validation"]
    end
    
    SEND_FUNC --> RANK_CHECK
    RECV_FUNC --> RANK_CHECK
    RANK_CHECK --> P2P_CLASS
    SEND_FUNC --> PP_MODE
    RECV_FUNC --> PP_MODE
```

The `send` function only executes if the current process matches the source rank, while `recv` only executes if the current process matches the destination rank. This design prevents unnecessary communication attempts.

Sources: [oslo/torch/distributed/nn/functional.py:13-40]()

## Specialized Operations

### Scatter Operations

OSLO provides two scatter operations for different use cases:

#### Basic Scatter
The `scatter` function splits a tensor along a dimension and returns the chunk corresponding to the current process rank:

```mermaid
graph LR
    subgraph "scatter() Operation"
        TENSOR["Input Tensor"]
        SIZE_CHECK["tensor.size(dim) % world_size == 0"]
        CHUNK["torch.chunk(tensor, world_size)"]
        SELECT["tensor_list[rank]"]
        RESULT["Process-specific chunk"]
    end
    
    TENSOR --> SIZE_CHECK
    SIZE_CHECK --> CHUNK
    CHUNK --> SELECT
    SELECT --> RESULT
```

#### Object List Scatter
The `scatter_object_list` function handles complex object distribution with serialization, addressing issues in PyTorch's original implementation:

Key improvements:
- Proper device handling for NCCL backend
- Tensor size broadcasting for equal-sized scatter operations  
- Robust serialization/deserialization cycle

Sources: [oslo/torch/distributed/nn/functional.py:197-283]()

### Ring Attention Operations

OSLO implements ring attention for memory-efficient attention computation across devices:

```mermaid
graph TD
    subgraph "Ring Attention Operations" 
        RQK_FUNC["ring_qk()"]
        RAV_FUNC["ring_av()"]
        RQK_CLASS["_RingQK.apply()"]
        RAV_CLASS["_RingAV.apply()"]
    end
    
    subgraph "Attention Components"
        Q["Query tensors"]
        K["Key tensors"] 
        V["Value tensors"]
        ATTN["Attention weights"]
    end
    
    Q --> RQK_FUNC
    K --> RQK_FUNC
    RQK_FUNC --> RQK_CLASS
    RQK_CLASS --> ATTN
    
    ATTN --> RAV_FUNC
    V --> RAV_FUNC
    RAV_FUNC --> RAV_CLASS
```

- `ring_qk`: Computes attention weights between query and key tensors across ring topology
- `ring_av`: Applies attention weights to value tensors in ring pattern

Sources: [oslo/torch/distributed/nn/functional.py:286-291]()

## Integration with ParallelContext

### Process Group Management

All distributed operations integrate with `ParallelContext` to ensure communication occurs within the correct process groups:

```mermaid
graph TD
    subgraph "ParallelContext Integration"
        OPERATION["Distributed Operation"]
        MODE["ParallelMode"]
        CONTEXT["ParallelContext"]
    end
    
    subgraph "Group Selection"
        CPU_GROUP["get_cpu_group()"]
        GPU_GROUP["get_group()"]
        ON_CPU["on_cpu parameter"]
    end
    
    subgraph "Process Groups"
        TENSOR_GROUP["TENSOR group"]
        PIPELINE_GROUP["PIPELINE group"]
        DATA_GROUP["DATA group"]
        EXPERT_GROUP["EXPERT group"]
    end
    
    OPERATION --> MODE
    OPERATION --> CONTEXT
    CONTEXT --> ON_CPU
    ON_CPU -->|True| CPU_GROUP
    ON_CPU -->|False| GPU_GROUP
    
    MODE -->|TENSOR| TENSOR_GROUP
    MODE -->|PIPELINE| PIPELINE_GROUP 
    MODE -->|DATA| DATA_GROUP
    MODE -->|EXPERT| EXPERT_GROUP
```

### Asynchronous Operations

Most collective operations support asynchronous execution through the `async_op` parameter:

- When `async_op=True`: Returns `(result_tensor, work_handle)` tuple
- When `async_op=False`: Returns only the result tensor
- Work handles allow for overlapping computation and communication

### Single Process Optimization

All operations include optimization for single-process execution (`world_size == 1`) where communication is bypassed and tensors are returned unchanged.

Sources: [oslo/torch/distributed/nn/functional.py:1-292]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [oslo/torch/distributed/_initializers/initializer_tensor_3d.py](oslo/torch/distributed/_initializers/initializer_tensor_3d.py)
- [oslo/torch/nn/parallel/tensor_parallel/utils.py](oslo/torch/nn/parallel/tensor_parallel/utils.py)

</details>



This page provides a comprehensive guide for developers who want to contribute to the OSLO framework. It covers development environment setup, code quality standards, testing procedures, and the contribution workflow. For information about using OSLO's features, see the earlier sections of this documentation. For understanding OSLO's distributed operations at a low level, see [Distributed Operations](#6.1).

## Development Environment Setup

Setting up a development environment for OSLO requires understanding both the Python packaging ecosystem and the compilation requirements for custom CUDA kernels.

### Prerequisites and Dependencies

OSLO requires a development environment with PyTorch, CUDA development tools, and distributed computing capabilities. The framework includes custom C++/CUDA kernels that need compilation during development.

**Development Environment Setup Workflow**

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Python Dependencies"]
    B --> C["Setup CUDA Development"]
    C --> D["Install Pre-commit Hooks"]
    D --> E["Configure Distributed Environment"]
    E --> F["Build Custom Kernels"]
    F --> G["Run Development Tests"]
    
    B --> B1["pip install -e ."]
    B --> B2["pip install torch torchvision"]
    
    C --> C1["CUDA Toolkit Installation"]
    C --> C2["cuDNN Setup"]
    
    D --> D1[".pre-commit-config.yaml"]
    D --> D2["pre-commit install"]
    
    E --> E1["Multi-GPU Setup"]
    E --> E2["Network Configuration"]
    
    F --> F1["C++ Kernel Compilation"]
    F --> F2["CUDA Kernel Compilation"]
```

Sources: [.pre-commit-config.yaml:1-48]()

### Build System for Custom Kernels

OSLO includes custom C++/CUDA kernels that require compilation. The build system handles kernel compilation and Python binding generation automatically during package installation.

## Code Quality and Standards

OSLO maintains strict code quality standards through automated tooling and continuous integration checks.

### Pre-commit Hooks and Formatting

The project uses comprehensive pre-commit hooks defined in `.pre-commit-config.yaml` to ensure code quality:

**Code Quality Pipeline**

```mermaid
flowchart LR
    subgraph "Pre-commit Hooks"
        A["check-case-conflict"] --> B["check-json"]
        B --> C["check-yaml"]
        C --> D["check-ast"]
        D --> E["check-merge-conflict"]
        E --> F["check-added-large-files"]
    end
    
    subgraph "Formatting Tools"
        G["black"] --> H["clang-format"]
        H --> I["trailing-whitespace"]
        I --> J["end-of-file-fixer"]
    end
    
    subgraph "Quality Checks"
        K["codespell"] --> L["requirements-txt-fixer"]
        L --> M["fix-encoding-pragma"]
    end
    
    A --> G
    F --> K
```

**Key Quality Standards:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Python code formatting | Version 22.12.0, Python 3.8 target |
| `clang-format` | C++/CUDA code formatting | Version 1.3.5 |
| `codespell` | Spell checking | Custom ignore list for technical terms |
| File size limits | Prevent large file commits | 500KB maximum |

Sources: [.pre-commit-config.yaml:33-47](), [.pre-commit-config.yaml:28-31](), [.pre-commit-config.yaml:39-47]()

### Continuous Integration

The CI pipeline runs on every pull request to validate code quality and functionality:

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["GitHub Actions Trigger"]
    B --> C["Ubuntu 20.04 Runner"]
    C --> D["Python 3.8 Setup"]
    D --> E["Pre-commit Action v2.0.3"]
    E --> F["All Hooks Pass?"]
    F -->|Yes| G["CI Success"]
    F -->|No| H["CI Failure - Fix Required"]
```

Sources: [.github/workflows/pull_request.yml:1-14]()

## Understanding the Codebase Architecture

Contributors need to understand OSLO's modular architecture and the relationships between different parallelization strategies.

### Core Module Structure

**OSLO Core Architecture for Contributors**

```mermaid
flowchart TB
    subgraph "oslo.torch.distributed"
        PC["ParallelContext"] --> PM["ParallelMode"]
        PC --> PG["ProcessGroupInitializer"]
        PG --> INI1D["TensorParallel1DGroupInitializer"]
        PG --> INI2D["TensorParallel2DGroupInitializer"]
        PG --> INI3D["TensorParallel3DGroupInitializer"]
    end
    
    subgraph "oslo.torch.nn.parallel"
        TP["_TensorParallel"] --> TP1D["_TensorParallel1D"]
        TP --> TP2D["_TensorParallel2D"]
        TP --> TP3D["_TensorParallel3D"]
        TP1D --> UTILS["tensor_parallel.utils"]
        TP2D --> UTILS
        TP3D --> UTILS
    end
    
    subgraph "Tensor Operations"
        UTILS --> SPLIT1D["split_1d()"]
        UTILS --> GATHER1D["gather_1d()"]
        UTILS --> SPLIT2D["split_2d()"]
        UTILS --> GATHER2D["gather_2d()"]
        UTILS --> SPLIT3D["split_weight_3d()"]
        UTILS --> GATHER3D["gather_output_3d()"]
    end
    
    PC --> TP
    INI3D --> TP3D
```

Sources: [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:7-227]()

### 3D Tensor Parallelism Implementation

The 3D tensor parallelism system demonstrates the complexity that contributors need to understand:

**3D Tensor Parallelism Process Groups**

```mermaid
flowchart TD
    subgraph "TensorParallel3DGroupInitializer"
        MAIN["TensorParallel3DGroupInitializer"] --> INPUT["_TensorParallel3DInputGroupInitializer"]
        MAIN --> WEIGHT["_TensorParallel3DWeightGroupInitializer"]
        MAIN --> OUTPUT["_TensorParallel3DOutputGroupInitializer"]
    end
    
    subgraph "Process Group Creation"
        INPUT --> INPUT_RANKS["Input Process Groups<br/>ParallelMode.TENSOR_3D_INPUT"]
        WEIGHT --> WEIGHT_RANKS["Weight Process Groups<br/>ParallelMode.TENSOR_3D_WEIGHT"]
        OUTPUT --> OUTPUT_RANKS["Output Process Groups<br/>ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    subgraph "Communication Setup"
        INPUT_RANKS --> NCCL_INPUT["NCCL Backend Groups"]
        WEIGHT_RANKS --> NCCL_WEIGHT["NCCL Backend Groups"]
        OUTPUT_RANKS --> NCCL_OUTPUT["NCCL Backend Groups"]
        
        NCCL_INPUT --> GLOO_INPUT["Gloo CPU Fallback"]
        NCCL_WEIGHT --> GLOO_WEIGHT["Gloo CPU Fallback"]
        NCCL_OUTPUT --> GLOO_GLOO["Gloo CPU Fallback"]
    end
```

**Key Implementation Details:**

| Component | Responsibility | File Location |
|-----------|---------------|---------------|
| `TensorParallel3DGroupInitializer` | Main coordinator for 3D parallelism | [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194]() |
| `_TensorParallel3DInputGroupInitializer` | Input tensor process groups | [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:11-63]() |
| `_TensorParallel3DWeightGroupInitializer` | Weight tensor process groups | [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:66-110]() |
| `_TensorParallel3DOutputGroupInitializer` | Output tensor process groups | [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:113-157]() |

Sources: [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194](), [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:11-63](), [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:66-110](), [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:113-157]()

### Tensor Splitting and Gathering Operations

Contributors working on tensor parallelism need to understand the utility functions that handle tensor distribution:

**Tensor Operations by Parallelism Dimension**

```mermaid
flowchart LR
    subgraph "1D Operations"
        T1D["Tensor"] --> SPLIT1D["split_1d()"]
        SPLIT1D --> GATHER1D["gather_1d()"]
    end
    
    subgraph "2D Operations"
        T2D["Tensor"] --> SPLIT_BATCH2D["split_batch_2d()"]
        T2D --> SPLIT2D["split_2d()"]
        T2D --> SPLIT_EMB2D["split_embedding_2d()"]
        SPLIT2D --> GATHER2D["gather_2d()"]
    end
    
    subgraph "2.5D Operations"
        T2P5D["Tensor"] --> SPLIT_BATCH2P5D["split_batch_2p5d()"]
        T2P5D --> SPLIT2P5D["split_2p5d()"]
        SPLIT2P5D --> GATHER2P5D["gather_2p5d()"]
    end
    
    subgraph "3D Operations"
        T3D["Tensor"] --> SPLIT_INPUT3D["split_input_3d()"]
        T3D --> SPLIT_WEIGHT3D["split_weight_3d()"]
        T3D --> SPLIT_BATCH3D["split_batch_3d()"]
        SPLIT_INPUT3D --> GATHER3D["gather_output_3d()"]
    end
```

Sources: [oslo/torch/nn/parallel/tensor_parallel/utils.py:7-23](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:25-86](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:88-144](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:147-226]()

## Testing and Validation

Contributors must ensure their changes work across different parallelization strategies and hardware configurations.

### Testing Requirements

**Testing Strategy for Contributors**

| Test Category | Requirements | Focus Areas |
|---------------|-------------|-------------|
| Unit Tests | Individual component testing | Tensor operations, process group initialization |
| Integration Tests | Multi-component interactions | Parallelization strategy combinations |
| Distributed Tests | Multi-GPU validation | Communication correctness, performance |
| Regression Tests | Backward compatibility | Model output consistency |

### Validation Procedures

Contributors should validate their changes across different configurations:

1. **Single GPU Testing**: Verify functionality without parallelization
2. **Multi-GPU Testing**: Test all parallelization strategies  
3. **Mixed Precision Testing**: Ensure compatibility with different precision modes
4. **Model Integration Testing**: Validate with actual transformer models

## Contribution Workflow

### Pull Request Process

**Contribution Workflow**

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Pre-commit Hooks"]
    D --> E["Write/Update Tests"]
    E --> F["Update Documentation"]
    F --> G["Submit Pull Request"]
    G --> H["CI Checks Pass?"]
    H -->|No| I["Fix Issues"]
    I --> D
    H -->|Yes| J["Code Review"]
    J --> K["Address Review Comments"]
    K --> L["Merge Approval"]
    L --> M["Merge to Main"]
```

### Code Review Guidelines

Contributors should expect thorough code reviews focusing on:

- **Correctness**: Proper tensor parallelism implementation
- **Performance**: Minimal communication overhead
- **Compatibility**: Works with existing parallelization strategies
- **Documentation**: Clear docstrings and comments
- **Testing**: Comprehensive test coverage

### Development Best Practices

**Key Development Principles:**

1. **Modularity**: New features should integrate cleanly with existing `ParallelContext` infrastructure
2. **Performance**: Minimize communication overhead in distributed operations
3. **Backward Compatibility**: Maintain API stability for existing users
4. **Documentation**: Include comprehensive docstrings and examples
5. **Testing**: Provide tests for both single-GPU and multi-GPU scenarios

Sources: [.pre-commit-config.yaml:1-48](), [.github/workflows/pull_request.yml:1-14]()

## Building Custom Components

### Custom Kernel Development

Contributors adding new optimized operations need to understand the kernel compilation system. OSLO's performance optimizations rely heavily on custom C++/CUDA kernels that are compiled during package installation.

### Extension Points

**Common Extension Areas:**

| Component | Extension Point | Implementation Requirements |
|-----------|----------------|----------------------------|
| New Parallelization Strategy | Inherit from `ProcessGroupInitializer` | Process group setup, communication patterns |
| Custom Operations | Extend tensor utility functions | Forward/backward pass implementation |
| Model Support | Add model-specific mappings | Layer replacement rules |
| Optimized Kernels | C++/CUDA implementation | Performance-critical operations |

Contributors should study existing implementations in the tensor parallelism utilities and process group initializers to understand the patterns and conventions used throughout the OSLO codebase.

Sources: [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:1-227]()