# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [air_llm/README.md](air_llm/README.md)
- [assets/airllm_logo.png](assets/airllm_logo.png)
- [assets/airllm_logo_sm.png](assets/airllm_logo_sm.png)
- [assets/bloome.png](assets/bloome.png)
- [rlhf/README.md](rlhf/README.md)

</details>



AirLLM is a framework designed to optimize inference memory usage for large language models (LLMs), enabling models with 70B+ parameters to run on hardware with limited GPU memory (as little as 4GB VRAM) without requiring quantization, distillation, or pruning that would degrade model performance. Recently, it has extended support to run the **405B Llama3.1** model on as little as **8GB VRAM** [README.md:9]().

For specific installation instructions, see [Installation & Setup](#1.1). For details about memory management techniques, see [Key Features](#1.2).

## System Architecture

AirLLM's architecture is built around the core concept of layer-wise model sharding and optimized memory management. The system provides a unified interface through the `AutoModel` class that automatically detects model types and instantiates the appropriate implementation [README.md:46-47]().

### Code Entity Relationship
The following diagram illustrates how the natural language concept of "Memory Optimization" is implemented through specific code entities and processes.

```mermaid
graph TD
    User["User Code"] -- "AutoModel.from_pretrained()" --> AM["AutoModel Class"]
    
    subgraph "air_llm Package"
        AM -- "Detects Architecture" --> Detector["Model Type Detector"]
        Detector -- "Instantiates" --> Llama["AirLLMLlama2"]
        Detector -- "Instantiates" --> Mixtral["AirLLMMixtral"]
        Detector -- "Instantiates" --> Qwen["AirLLMQWen2"]
        
        Llama -- "Uses" --> Persister["ModelPersister"]
        Persister -- "Splits Weights" --> Shards["Layer Shards on Disk"]
    end
    
    subgraph "Inference Execution"
        Shards -- "Sequential Loading" --> GPU["GPU VRAM (Limited)"]
        GPU -- "Layer Compute" --> Prefetch["Prefetching Logic"]
        Prefetch -- "Overlap I/O" --> Shards
    end
```
Sources: [README.md:89-94](), [README.md:46-49](), [air_llm/README.md:142-143]()

## Key Features

AirLLM enables running large language models on consumer-grade hardware through several innovative techniques:

| Feature | Description |
|---------|-------------|
| **Layer Sharding** | Splits models into individual layers that are loaded into memory only when needed [README.md:87-89](). |
| **Prefetching** | Overlaps computation and I/O for improved performance (10% speed improvement) [README.md:48-49](). |
| **Model Compression** | Optional 4-bit/8-bit block-wise quantization providing up to 3x inference speed improvement [README.md:127-132](). |
| **Platform Support** | Support for macOS (via MLX), Linux, and CPU inference [README.md:36-42](). |
| **Multi-Model Support** | Supports various model architectures including Llama 3.1, ChatGLM, QWen, Baichuan, Mistral, Mixtral, and InternLM [README.md:34-52](). |

Sources: [README.md:34-54](), [air_llm/README.md:136-143]()

## Memory Optimization Approach

AirLLM's core innovation is its approach to memory management, which fundamentally changes how LLMs are loaded and executed. Instead of loading the entire model (which for a 70B model requires ~140GB VRAM in FP16), it loads layers sequentially.

```mermaid
flowchart TD
    Model["Large Model (e.g. Llama 3.1 405B)"] --> Split["layer_shards_saving_path"]
    
    subgraph "Execution Loop"
        Load["Load Layer N to GPU"] --> Compute["Compute Layer N"]
        Compute --> Unload["Unload Layer N"]
        Unload --> LoadNext["Load Layer N+1"]
    end
    
    Split --> Load
    LoadNext --> Load
    
    subgraph "Speed Optimization"
        direction LR
        Prefetch["Prefetching"] -- "Overlap" --> Compute
        Comp["Compression (4bit/8bit)"] -- "Reduce Disk I/O" --> Load
    end
```
Sources: [README.md:9-10](), [README.md:127-132](), [air_llm/README.md:142-143]()

### Compression vs. Quantization
While traditional quantization often impacts accuracy by quantizing both weights and activations, AirLLM's **Model Compression** focuses on the loading bottleneck. It quantizes weights (4-bit or 8-bit) to reduce disk I/O size while maintaining high accuracy [README.md:145-150]().

## Platform-Specific Implementation

AirLLM provides optimized implementations based on the user's platform. For example, it supports **macOS** natively using the **MLX** backend for Apple Silicon [README.md:42](), [air_llm/README.md:145-151](). Recent updates also added support for **CPU inference** [README.md:36]().

## RLHF Integration

AirLLM includes integration with Reinforcement Learning from Human Feedback (RLHF) techniques, particularly **Direct Preference Optimization (DPO)**. This system allows for low-cost RLHF training (e.g., training a 33B model on a single GPU) [rlhf/README.md:14-18]().

| Component | Description |
|-----------|-------------|
| **DPO Loss** | Direct optimization of preference likelihood without a reward model [rlhf/README.md:52-57](). |
| **Anima Models** | Models like Anima 33B-DPO, fine-tuned for better alignment and reasoning [rlhf/README.md:80-82](). |
| **Reference Model** | The SFT model used as a baseline during DPO training [rlhf/README.md:77-78](). |

Sources: [rlhf/README.md:1-18](), [rlhf/README.md:74-79]()

## Configuration Options

When initializing a model via `AutoModel.from_pretrained`, several parameters control behavior:

| Option | Description |
|--------|-------------|
| `compression` | Set to `'4bit'` or `'8bit'` for block-wise quantization [README.md:140-143](). |
| `prefetching` | Boolean to enable overlapping model loading and compute [air_llm/README.md:142](). |
| `layer_shards_saving_path` | Custom path for the decomposed layer files [README.md:157](). |
| `delete_original` | If `True`, deletes the original HF model after sharding to save disk space [air_llm/README.md:143](). |

Sources: [README.md:151-158](), [air_llm/README.md:136-144]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/__init__.py](air_llm/__init__.py)
- [air_llm/setup.py](air_llm/setup.py)
- [air_llm/tests/__init__.py](air_llm/tests/__init__.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document guides you through installing and configuring AirLLM, a system designed to run large language models (70B+ parameters) on limited hardware with as little as 4GB of VRAM. It covers installation methods, dependencies, and initial configuration. AirLLM achieves this by avoiding quantization, distillation, or pruning through a technique called layer sharding.

Sources: [air_llm/setup.py:24-24]()

## Installation Process

### Basic Installation

The simplest way to install AirLLM is via `pip`. The package is hosted on PyPI as `airllm` [air_llm/setup.py:20-20]().

```bash
pip install airllm
```

The installation process includes a custom `PostInstallCommand` class [air_llm/setup.py:7-14]() which automatically attempts to upgrade the `transformers` package to the latest version. This is specifically implemented to prevent errors related to `rope_scaling` configurations [air_llm/setup.py:6-6]().

Sources: [air_llm/setup.py:6-14](), [air_llm/setup.py:19-21]()

## Installation Components and Dependencies

AirLLM's installation process establishes the necessary components for the system to function properly:

```mermaid
flowchart TD
    subgraph "PyPI Distribution"
        SETUP["air_llm/setup.py"]
    end

    subgraph "Core Dependencies (install_requires)"
        T["torch"]
        TR["transformers"]
        A["accelerate"]
        S["safetensors"]
        OP["optimum"]
        H["huggingface-hub"]
        SC["scipy"]
        TQ["tqdm"]
    end
    
    subgraph "Optional Dependencies (requirements.txt)"
        BNB["bitsandbytes==0.39.0"]
        PEFT["peft"]
        EO["einops"]
        SK["scikit-learn"]
    end

    SETUP -- "defines" --> T
    SETUP -- "defines" --> TR
    SETUP -- "defines" --> A
    SETUP -- "defines" --> S
    SETUP -- "defines" --> OP
    SETUP -- "defines" --> H
    SETUP -- "defines" --> SC
    SETUP -- "defines" --> TQ

    TR -- "Post-Install Upgrade" --> TR_LATEST["transformers (latest)"]
```

### Required Dependencies

The `setuptools.setup` configuration in `air_llm/setup.py` defines the minimum environment required for AirLLM to operate:

| Dependency | Purpose | Source |
|------------|---------|--------|
| `torch` | Primary tensor computation backend | [air_llm/setup.py:31-31]() |
| `transformers` | Model architectures and tokenizers | [air_llm/setup.py:32-32]() |
| `accelerate` | Model sharding and device placement | [air_llm/setup.py:33-33]() |
| `safetensors` | High-performance tensor serialization | [air_llm/setup.py:34-34]() |
| `optimum` | Hardware-specific optimizations | [air_llm/setup.py:35-35]() |
| `huggingface-hub` | Model downloading and caching | [air_llm/setup.py:36-36]() |
| `scipy` | Support for complex mathematical operations | [air_llm/setup.py:37-37]() |
| `tqdm` | Progress bars for model loading/splitting | [air_llm/setup.py:30-30]() |

Sources: [air_llm/setup.py:29-39]()

### Optional and Development Dependencies

The `requirements.txt` file lists additional packages used for specific features like 4-bit/8-bit compression or RLHF training:

1.  **bitsandbytes**: Set as optional in `setup.py` to allow fallback when not installable, but required for model compression [air_llm/setup.py:38-38](). Version `0.39.0` is recommended [requirements.txt:1-1]().
2.  **peft**: Required for Parameter-Efficient Fine-Tuning, specifically version `0.3.0` [requirements.txt:3-3]().
3.  **einops**: Used for flexible tensor manipulations [requirements.txt:5-5]().
4.  **wandb**: Used for experiment tracking during training [requirements.txt:9-9]().

Sources: [air_llm/setup.py:38-38](), [requirements.txt:1-10]()

## Installation and System Architecture Relationship

The following diagram bridges the installation artifacts to the core code entities within the `air_llm` package.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AM["air_llm.AutoModel"]
        LI["air_llm.airllm.AirLLMBase"]
        MLX["air_llm.airllm_mlx.AirLLMLlamaMlx"]
    end
    
    subgraph "System Dependencies"
        TRANS["transformers"]
        ACCEL["accelerate"]
        BNB_LIB["bitsandbytes"]
        MLX_LIB["mlx"]
    end
    
    subgraph "Installation Scripts"
        SETUP_PY["air_llm/setup.py"]
        REQ_TXT["requirements.txt"]
    end
    
    SETUP_PY -- "installs" --> TRANS
    SETUP_PY -- "installs" --> ACCEL
    REQ_TXT -- "recommends" --> BNB_LIB
    
    TRANS -- "used by" --> AM
    ACCEL -- "used by" --> LI
    BNB_LIB -- "optional for" --> LI
    MLX_LIB -- "required by" --> MLX
```

Sources: [air_llm/setup.py:19-42](), [requirements.txt:1-5]()

## Platform-Specific Setup

### Windows Support
The installation script explicitly handles Windows-specific encoding (UTF-8) when reading the `README.md` for the long description to ensure cross-platform compatibility [air_llm/setup.py:15-17]().

### macOS (Apple Silicon)
While not listed in the core `install_requires`, macOS support relies on the `mlx` library. If using Apple Silicon, users should manually install `mlx` to enable optimized inference.

Sources: [air_llm/setup.py:15-17](), [air_llm/setup.py:46-46]()

## Configuration and Metadata

The package metadata defined in `air_llm/setup.py` provides key information about the project:

*   **Version**: `2.11.0` [air_llm/setup.py:21-21]()
*   **Author**: Gavin Li [air_llm/setup.py:22-22]()
*   **License**: MIT License [air_llm/setup.py:45-45]()
*   **Supported Python**: Python 3 [air_llm/setup.py:44-44]()

The `PostInstallCommand` is registered in the `cmdclass` dictionary to ensure it triggers during the standard installation flow [air_llm/setup.py:40-42]().

Sources: [air_llm/setup.py:21-45]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [air_llm/README.md](air_llm/README.md)
- [assets/airllm2_time_improvement.png](assets/airllm2_time_improvement.png)
- [assets/bloome.png](assets/bloome.png)
- [rlhf/README.md](rlhf/README.md)

</details>



This page provides an overview of the core features that make AirLLM unique in the LLM ecosystem. AirLLM optimizes inference memory usage, allowing massive large language models to run on hardware with limited GPU memory (as little as 4GB VRAM) without using traditional quantization, distillation, or pruning techniques that typically degrade model performance [README.md:9-9]().

## Memory Optimization Techniques

AirLLM's most significant innovation is its approach to memory management, which enables running models like Llama 3.1 405B on as little as 8GB VRAM [README.md:9-9]().

### Layer Sharding
Instead of loading the entire model into memory at once, AirLLM splits the model into individual layers that are loaded into memory only when needed [README.md:87-88](). During the first run, the original model is decomposed and saved layer-wise to disk [README.md:124-124](). Each layer is then loaded and unloaded as needed during inference, dramatically reducing the VRAM footprint.

### Prefetching
AirLLM implements a prefetching mechanism that overlaps computation and I/O operations [README.md:48-49](). This optimization results in approximately a 10% speed improvement by loading the next required layer while the current layer is still being processed [README.md:48-49]().

### Model Compression
AirLLM implements block-wise quantization-based model compression that can speed up inference by up to 3x with minimal accuracy loss [README.md:127-129](). Unlike traditional quantization that affects both weights and activations, AirLLM's approach only targets weights to optimize disk loading without significant performance degradation [README.md:147-150]().

### System Architecture and Data Flow

The following diagram illustrates how the `AutoModel` class manages the data flow from disk to execution, bridging the natural language input to the sharded code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input Text"]
        Output["Generated Text"]
    end

    subgraph "Code Entity Space: AirLLM Core"
        AM["AutoModel.from_pretrained()"]
        Tokenizer["model.tokenizer"]
        Persister["ModelPersister<br>(Saves Layer Shards)"]
        Inference["model.generate()"]
    end

    subgraph "Execution & Memory"
        Disk[("Disk: layer_shards_saving_path")]
        VRAM["GPU VRAM (Layer-by-Layer)"]
        Compute["Execution Engine"]
    end

    Input --> Tokenizer
    Tokenizer --> AM
    AM --> Persister
    Persister --> Disk
    Disk -- "Load Shard n" --> VRAM
    VRAM --> Compute
    Compute -- "Unload Shard n" --> VRAM
    Compute -- "Load Shard n+1" --> VRAM
    Compute --> Inference
    Inference --> Output
```
Sources: [README.md:90-117](), [README.md:124-124](), [README.md:157-157]()

## Model Support and Architecture

AirLLM provides a unified interface for working with various model architectures through its `AutoModel` class, which automatically detects the model type [README.md:46-47]().

### Wide Model Support
AirLLM supports a wide range of model architectures [README.md:50-52]():

| Model Architecture | Description |
|-------------------|-------------|
| Llama/Llama2/Llama3/Llama3.1 | Primary model architecture, supports up to 405B parameter models [README.md:38-40]() |
| ChatGLM | Chinese-English large language model [README.md:50-50]() |
| QWen/QWen2/QWen2.5 | Qwen series models [README.md:34-34](), [README.md:50-50]() |
| Baichuan | Chinese LLMs by Baichuan Inc [README.md:50-50]() |
| Mistral / Mixtral | Mistral AI's models and MoE variants [README.md:44-44](), [README.md:50-50]() |
| InternLM | SenseTime's model architecture [README.md:50-50]() |
| Apple MLX | Special implementation for Apple Silicon [README.md:42-42]() |

### Platform-Specific Optimizations
AirLLM includes special optimizations for macOS using the MLX backend on Apple Silicon devices, allowing 70B large language models to run efficiently on Macs [README.md:42-42](). It also supports CPU-only inference for environments without GPUs [README.md:36-36]().

## Configuration Options

When initializing the model via `AutoModel.from_pretrained`, several parameters control the behavior of the system [README.md:153-154]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `compression` | '4bit' or '8bit' block-wise quantization [README.md:137-142]() | `None` |
| `profiling_mode` | True to output time consumption metrics [README.md:156-156]() | `False` |
| `layer_shards_saving_path` | Custom path to save the sharded model [README.md:157-157]() | HF Cache |
| `hf_token` | Token for downloading gated models [air_llm/README.md:141-141]() | `None` |
| `prefetching` | Overlap model loading and compute [air_llm/README.md:142-142]() | `True` |
| `delete_original` | Delete original HF model to save disk space [air_llm/README.md:143-143]() | `False` |

Sources: [README.md:137-157](), [air_llm/README.md:141-143]()

## RLHF Integration

AirLLM includes an RLHF (Reinforcement Learning from Human Feedback) system utilizing Direct Preference Optimization (DPO) [rlhf/README.md:14-16]().

### DPO and QLoRA
The system implements DPO Loss to optimize preference maximization without needing a separate reward model [rlhf/README.md:52-57](). By combining this with QLoRA, AirLLM allows training 33B parameter models on a single GPU (e.g., 80GB H100) [rlhf/README.md:18-19](), [rlhf/README.md:84-84]().

```mermaid
graph LR
    subgraph "RLHF Training Pipeline"
        SFT["Supervised Fine-Tune (SFT) Model"]
        PrefData["Preference Dataset (chosen/rejected)"]
        DPO_Loss["DPO Loss Implementation"]
        QLoRA_Engine["QLoRA Framework"]
    end

    subgraph "Code Entities"
        RunDPO["run_dpo_training.sh"]
        AnimaModel["Anima-33B-DPO"]
    end

    PrefData --> RunDPO
    SFT --> RunDPO
    RunDPO --> DPO_Loss
    DPO_Loss --> QLoRA_Engine
    QLoRA_Engine --> AnimaModel
```
Sources: [rlhf/README.md:52-71](), [rlhf/README.md:80-82]()

## Memory Footprint Comparison

AirLLM significantly lowers the barrier to entry for large models [README.md:9-9](), [README.md:38-40]():

| Model Size | Traditional VRAM (FP16) | With AirLLM VRAM |
|------------|-------------------------|------------------|
| 70B        | ~140GB                  | 4GB              |
| 405B       | ~810GB                  | 8GB              |

Sources: [README.md:9-9](), [README.md:40-40](), [README.md:38-38]()

---

# Page: AirLLM Core System

# AirLLM Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/__init__.py](air_llm/airllm/__init__.py)
- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/auto_model.py](air_llm/airllm/auto_model.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)

</details>



This document explains the core architecture of AirLLM, the primary system that enables large language models to run on limited hardware resources. It covers the fundamental components, memory optimization techniques, and the general execution flow of the framework. For specific model implementations, see [Model Implementations](#3), and for advanced memory management details, see [Memory Management](#5.1).

## System Overview

AirLLM's core system is designed to solve a critical challenge: running large language models (70B+ parameters) on consumer-grade hardware with limited GPU memory (as little as 4GB VRAM). It achieves this through innovative memory optimization techniques rather than model compression methods like quantization, distillation, or pruning that can degrade model quality.

```mermaid
graph TD
    User("User Application") --> AutoModel["AutoModel"]
    
    subgraph "Core System Components"
        AutoModel --> ModelDetector["AutoModel.get_module_class"]
        ModelDetector --> ModelLoader["AirLLMBaseModel.init_model"]
        ModelLoader --> OptimizationTechniques["Memory Optimization"]
        
        OptimizationTechniques --> LayerSharding["Layer Sharding"]
        OptimizationTechniques --> Prefetching["Layer Prefetching"]
        OptimizationTechniques --> Compression["Optional Quantization"]
    end
    
    ModelLoader --> Generation["GenerationMixin.generate"]
    
    Generation --> Output["Generated Text"]
    
    ModelDetector --> PlatformCheck{"is_on_mac_os"}
    PlatformCheck -->|"macOS"| MLXBackend["AirLLMLlamaMlx"]
    PlatformCheck -->|"Other"| PyTorchBackend["AirLLMBaseModel Implementation"]
```

Sources: [airllm/airllm/auto_model.py:13-56](), [airllm/airllm/airllm_base.py:46-155]()

## Key Components

### AutoModel Interface

`AutoModel` serves as the primary entry point for users to load and use models. It detects the architecture of the requested model and instantiates the appropriate implementation class, providing a unified interface to different model types. For details, see [AutoModel Interface](#2.1).

```mermaid
classDiagram
    class AutoModel {
        +from_pretrained(pretrained_model_name_or_path, *inputs, **kwargs)
        +get_module_class(pretrained_model_name_or_path, *inputs, **kwargs)
    }
    
    AutoModel --> AirLLMLlama2
    AutoModel --> AirLLMChatGLM
    AutoModel --> AirLLMQWen
    AutoModel --> AirLLMBaichuan
    AutoModel --> AirLLMMistral
    AutoModel --> AirLLMMixtral
    AutoModel --> AirLLMInternLM
    AutoModel --> AirLLMLlamaMlx
    
    note for AutoModel "Platform-aware factory pattern\nReturns AirLLMLlamaMlx on macOS"
```

Sources: [airllm/airllm/auto_model.py:13-56](), [airllm/airllm/__init__.py:1-24]()

### AirLLMBaseModel

`AirLLMBaseModel` is the foundational class that implements the core logic for layer-wise model loading and inference. It inherits from `GenerationMixin` to provide text generation capabilities compatible with the Hugging Face Transformers API [airllm/airllm/airllm_base.py:46]().

Key attributes and parameters:
- `model_local_path_or_repo_id`: Path to local model or Hugging Face repo ID [airllm/airllm/airllm_base.py:67]().
- `device`: Device for running inference (default: "cuda:0") [airllm/airllm/airllm_base.py:114]().
- `dtype`: Data type for model weights (default: `torch.float16`) [airllm/airllm/airllm_base.py:117]().
- `max_seq_len`: Maximum sequence length (default: 512) [airllm/airllm/airllm_base.py:145]().
- `layer_shards_saving_path`: Path to save/load sharded model files [airllm/airllm/airllm_base.py:108]().
- `compression`: Optional '4bit' or '8bit' compression [airllm/airllm/airllm_base.py:100]().
- `prefetching`: Whether to enable prefetching optimization [airllm/airllm/airllm_base.py:150]().

Sources: [airllm/airllm/airllm_base.py:46-155]()

## Memory Optimization Techniques

AirLLM employs several key techniques to dramatically reduce memory usage:

### Layer Sharding

Instead of loading the entire model into GPU memory at once, AirLLM splits models into individual layers that are loaded into memory only when needed for computation. For details, see [Layer Sharding](#2.2).

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AutoModel as "AutoModel"
    participant BaseModel as "AirLLMBaseModel"
    participant Utils as "utils.py"
    participant GPU as "GPU Memory"
    
    User->>AutoModel: from_pretrained()
    AutoModel->>BaseModel: __init__()
    BaseModel->>Utils: find_or_create_local_splitted_path()
    Note over Utils: Models are stored as layer-wise shards
    
    User->>BaseModel: forward()
    loop For each layer in self.layer_names
        BaseModel->>Utils: load_layer()
        Utils->>GPU: set_module_tensor_to_device()
        GPU->>GPU: Process inputs through layer
        Note over GPU: clean_memory() after layer
    end
    BaseModel->>User: Return final output
```

Sources: [airllm/airllm/airllm_base.py:108-143](), [airllm/airllm/airllm_base.py:396-643]()

### Layer Prefetching

To overlap I/O and computation, AirLLM prefetches the next layer while the current layer is being processed. This optimization is implemented using a `ThreadPoolExecutor` [airllm/airllm/airllm_base.py:6]() to load layers asynchronously.

```mermaid
sequenceDiagram
    participant Model as "AirLLMBaseModel"
    participant Executor as "ThreadPoolExecutor"
    participant Utils as "utils.load_layer"
    participant GPU as "GPU Memory"
    
    Model->>Executor: Submit load_layer(layer_i)
    
    loop For each layer i
        Executor-->>Model: Return layer_i state_dict
        Model->>GPU: Move layer_i to device
        Model->>Executor: Submit load_layer(layer_i+1)
        GPU->>GPU: Process inputs through layer_i
        Note over GPU: Free layer_i from memory
        Note over Model, Executor: Layer i+1 loads while layer i processes
    end
```

Sources: [airllm/airllm/airllm_base.py:446-487]()

### Model Compression

For further memory reduction, AirLLM supports optional 4-bit and 8-bit quantization via `bitsandbytes` [airllm/airllm/airllm_base.py:24](), which can reduce memory usage by 4x or 2x respectively. For details, see [Model Compression](#2.3).

```mermaid
flowchart TD
    ModelLoad["Loading Layer State Dict"] --> Check{"self.compression\nenabled?"}
    Check -->|"No"| NormalLoad["Load as fp16/fp32"]
    Check -->|"Yes"| DetectQuantizer["Check for self.hf_quantizer"]
    DetectQuantizer --> QuantizerExists{"quantizer\nexists?"}
    QuantizerExists -->|"Yes"| UseHfQuantizer["Use AutoHfQuantizer\ncreate_quantized_param()"]
    QuantizerExists -->|"No"| UseBitsAndBytes["Use bitsandbytes\nfor 4bit/8bit"]
    UseHfQuantizer --> ReducedMem["Reduced Memory Usage"]
    UseBitsAndBytes --> ReducedMem
    NormalLoad --> StandardMem["Standard Memory Usage"]
```

Sources: [airllm/airllm/airllm_base.py:95-100](), [airllm/airllm/airllm_base.py:304-323]()

## Inference Flow

The core inference flow in AirLLM is implemented in the `forward` method of `AirLLMBaseModel` [airllm/airllm/airllm_base.py:396](). This method processes inputs through each layer sequentially, managing memory by loading and unloading layers as needed.

### Forward Pass Algorithm

1. Clean memory and initialize the model [airllm/airllm/airllm_base.py:406]().
2. Move input tensors to the target device [airllm/airllm/airllm_base.py:414]().
3. Create attention masks and position IDs [airllm/airllm/airllm_base.py:421]().
4. Initialize KV cache if using cached generation [airllm/airllm/airllm_base.py:431]().
5. For each layer in `self.layer_names`:
   - Load layer weights into memory via `load_layer` [airllm/airllm/airllm_base.py:461]().
   - Process input through the layer [airllm/airllm/airllm_base.py:530]().
   - Update input with the layer output.
   - Unload the layer from memory after processing via `clean_memory` [airllm/airllm/airllm_base.py:633]().
6. Return the final output logits and cache [airllm/airllm/airllm_base.py:643]().

Sources: [airllm/airllm/airllm_base.py:396-643]()

## Platform-Specific Optimizations

AirLLM detects the operating system and uses platform-specific optimizations:

- On macOS, it uses the MLX backend (`AirLLMLlamaMlx`) optimized for Apple Silicon [airllm/airllm/auto_model.py:51]().
- On other platforms, it uses PyTorch-based implementations specific to each model architecture.

This detection happens in the `from_pretrained` method of `AutoModel` [airllm/airllm/auto_model.py:48]().

Sources: [airllm/airllm/auto_model.py:5-56](), [airllm/airllm/__init__.py:1-24]()

## Profiling Support

AirLLM includes built-in profiling capabilities through the `LayeredProfiler` class [airllm/airllm/profiler.py:5](), which can be enabled by setting `profiling_mode=True` when initializing a model. This helps users understand performance bottlenecks in their specific hardware setup.

The profiler tracks various timing metrics including:
- Layer loading time from disk [airllm/airllm/airllm_base.py:89]().
- GPU weight loading time [airllm/airllm/airllm_base.py:90]().
- Compression overhead time [airllm/airllm/airllm_base.py:91]().

Sources: [airllm/airllm/profiler.py:1-32](), [airllm/airllm/airllm_base.py:85-91]()

## Integration with Transformers API

AirLLM is designed to be compatible with the Hugging Face Transformers API, implementing the necessary methods to work with the generation pipeline:

- `prepare_inputs_for_generation`: Prepares inputs for text generation [airllm/airllm/airllm_base.py:325]().
- `can_generate`: Indicates model can generate text [airllm/airllm/airllm_base.py:368]().
- `GenerationMixin` inheritance for text generation capabilities [airllm/airllm/airllm_base.py:46]().

Sources: [airllm/airllm/airllm_base.py:46-368]()

---

# Page: AutoModel Interface

# AutoModel Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/__init__.py](air_llm/airllm/__init__.py)
- [air_llm/airllm/airllm_mixtral.py](air_llm/airllm/airllm_mixtral.py)
- [air_llm/airllm/auto_model.py](air_llm/airllm/auto_model.py)
- [air_llm/tests/test_automodel.py](air_llm/tests/test_automodel.py)
- [air_llm/tests/test_notebooks/test_mixtral.ipynb](air_llm/tests/test_notebooks/test_mixtral.ipynb)

</details>



The `AutoModel` class is the primary entry point for users to interact with AirLLM. It provides a unified interface for loading and using different LLM architectures while applying AirLLM's memory optimization techniques. This interface automatically detects the model type and instantiates the appropriate implementation, abstracting away the complexity of model architecture differences and platform-specific optimizations.

For details on the memory optimization techniques used by models loaded through this interface, see [Layer Sharding](#2.2) and [Model Compression](#2.3).

## AutoModel in the AirLLM Architecture

The following diagram illustrates how `AutoModel` acts as a factory, bridging the user's request to specific code entities based on the model's metadata and the host environment.

```mermaid
graph TD
    UserApp["User Application"] --> AM_FP["AutoModel.from_pretrained()"]
    
    AM_FP --> PlatformCheck{"is_on_mac_os"}
    
    PlatformCheck -->|"True"| MLXImpl["AirLLMLlamaMlx"]
    PlatformCheck -->|"False"| AM_GMC["AutoModel.get_module_class()"]
    
    AM_GMC --> ModelDetect["config.architectures[0]"]
    
    ModelDetect --> Llama["AirLLMLlama2"]
    ModelDetect --> ChatGLM["AirLLMChatGLM"]
    ModelDetect --> QWen["AirLLMQWen / AirLLMQWen2"]
    ModelDetect --> Baichuan["AirLLMBaichuan"]
    ModelDetect --> Mistral["AirLLMMistral"]
    ModelDetect --> Mixtral["AirLLMMixtral"]
    ModelDetect --> InternLM["AirLLMInternLM"]
    
    Llama --> BaseModel["AirLLMBaseModel"]
    ChatGLM --> BaseModel
    QWen --> BaseModel
    Baichuan --> BaseModel
    Mistral --> BaseModel
    Mixtral --> BaseModel
    InternLM --> BaseModel
    
    BaseModel --> MemOpt["Memory Optimizations"]
    MemOpt --> LayerSharding["Layer Sharding"]
    MemOpt --> Compression["4-bit/8-bit Quantization"]
```

Sources: [air_llm/airllm/auto_model.py:13-56](), [air_llm/airllm/__init__.py:8-21]()

## Class Design and Instantiation

The `AutoModel` class is designed to be instantiated only through its class method `from_pretrained()`. Attempting to create an instance directly through the constructor `__init__` will raise an `EnvironmentError` [air_llm/airllm/auto_model.py:14-18]().

### Dynamic Loading Sequence

The instantiation process involves platform checks and dynamic module imports to minimize the memory footprint of the library itself.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AutoModel as "AutoModel"
    participant HF as "transformers.AutoConfig"
    participant Lib as "importlib"
    participant Impl as "Specific AirLLM Class"
    
    User->>AutoModel: from_pretrained(model_path, hf_token=...)
    
    alt is_on_mac_os == True
        AutoModel->>Impl: AirLLMLlamaMlx(model_path)
    else is_on_mac_os == False
        AutoModel->>AutoModel: get_module_class(model_path)
        AutoModel->>HF: from_pretrained(model_path, trust_remote_code=True)
        HF-->>AutoModel: config.architectures
        AutoModel->>Lib: import_module("airllm")
        AutoModel->>Lib: getattr(module, "AirLLM...")
        AutoModel->>Impl: __init__(model_path)
    end
    
    Impl-->>User: Return model instance
```

Sources: [air_llm/airllm/auto_model.py:19-56](), [air_llm/airllm/__init__.py:1-21]()

## Key Methods

### from_pretrained

This is the primary factory method [air_llm/airllm/auto_model.py:48-56](). It serves as the entry point for all inference tasks.

*   **Logic**: It first checks `is_on_mac_os`. If true, it returns `AirLLMLlamaMlx` [air_llm/airllm/auto_model.py:50-51](). Otherwise, it calls `get_module_class` to resolve the architecture and uses `importlib` to dynamically load the class [air_llm/airllm/auto_model.py:53-56]().
*   **Parameters**: Accepts `pretrained_model_name_or_path` and passes `*inputs` and `**kwargs` (such as `hf_token`) to the underlying model constructor.

### get_module_class

This internal method determines the correct AirLLM implementation by inspecting the HuggingFace `AutoConfig` [air_llm/airllm/auto_model.py:19-45]().

*   **HF Token Support**: If `hf_token` is provided in `kwargs`, it is used for authenticated config fetching [air_llm/airllm/auto_model.py:21-23]().
*   **Mapping Logic**: It checks `config.architectures[0]` against known strings (e.g., "Qwen2ForCausalLM", "ChatGLM", "Mistral") [air_llm/airllm/auto_model.py:27-42]().
*   **Fallback**: If the architecture is unknown, it defaults to `AirLLMLlama2` [air_llm/airllm/auto_model.py:43-45]().

Sources: [air_llm/airllm/auto_model.py:19-56]()

## Supported Model Architectures

The `AutoModel` class supports a variety of model architectures, mapping them to specialized implementations that handle specific layer naming conventions and generation configurations.

| Model Architecture (HF Config) | AirLLM Implementation Class | Example Model |
| :--- | :--- | :--- |
| `Qwen2ForCausalLM` | `AirLLMQWen2` | `Qwen/Qwen2-7B` |
| `QWen` | `AirLLMQWen` | `Qwen/Qwen-7B` |
| `Baichuan` | `AirLLMBaichuan` | `baichuan-inc/Baichuan2-7B-Base` |
| `ChatGLM` | `AirLLMChatGLM` | `THUDM/chatglm3-6b-base` |
| `InternLM` | `AirLLMInternLM` | `internlm/internlm-chat-7b` |
| `Mistral` | `AirLLMMistral` | `mistralai/Mistral-7B-Instruct-v0.1` |
| `Mixtral` | `AirLLMMixtral` | `mistralai/Mixtral-8x7B-v0.1` |
| `Llama` | `AirLLMLlama2` | `garage-bAInd/Platypus2-7B` |

Sources: [air_llm/airllm/auto_model.py:27-45](), [air_llm/tests/test_automodel.py:17-25]()

## Usage Examples

### Basic Usage

The standard workflow involves loading the model via `AutoModel` and then using the standard `transformers` style `tokenizer` and `generate` methods provided by the underlying `AirLLMBaseModel` implementation.

```python
from airllm import AutoModel

# Factory method handles architecture detection
model = AutoModel.from_pretrained("mistralai/Mixtral-8x7B-v0.1")

# Underlying model provides tokenizer and generation capabilities
input_tokens = model.tokenizer(["I like"], return_tensors="pt")

generation_output = model.generate(
    input_tokens['input_ids'].cuda(),
    max_new_tokens=3
)
```

Sources: [air_llm/tests/test_notebooks/test_mixtral.ipynb:165-189]()

### Platform-Specific Behavior

The library behaves differently based on the underlying hardware detected via `sys.platform`.

*   **macOS (`darwin`)**: Imports and uses `AirLLMLlamaMlx` [air_llm/airllm/auto_model.py:7-11]().
*   **Linux/Windows**: Imports a wide array of PyTorch-based models including `AirLLMLlama2`, `AirLLMChatGLM`, etc. [air_llm/airllm/__init__.py:12-21]().

Sources: [air_llm/airllm/auto_model.py:3-11](), [air_llm/airllm/__init__.py:1-21]()

## Extending for New Architectures

To add support for a new model architecture:
1. Implement a new class inheriting from `AirLLMBaseModel` (e.g., `AirLLMNewModel`) [air_llm/airllm/airllm_mixtral.py:8]().
2. Add the architecture detection logic in `AutoModel.get_module_class` [air_llm/airllm/auto_model.py:27-42]().
3. Ensure the class is exported in `air_llm/airllm/__init__.py` for dynamic loading [air_llm/airllm/__init__.py:12-21]().

Sources: [air_llm/airllm/auto_model.py:19-45](), [air_llm/airllm/airllm_mixtral.py:8-14]()

---

# Page: Layer Sharding

# Layer Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/persist/model_persister.py](air_llm/airllm/persist/model_persister.py)
- [air_llm/airllm/persist/safetensor_model_persister.py](air_llm/airllm/persist/safetensor_model_persister.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)
- [air_llm/airllm/utils.py](air_llm/airllm/utils.py)

</details>



Layer Sharding is the foundational memory optimization technique in AirLLM that enables large language models (LLMs) to run on hardware with limited GPU memory. This document explains the implementation of layer-by-layer inference, the data flow between disk and GPU, and the mechanisms used to minimize VRAM footprint.

## Overview

Traditional LLM inference requires loading the entire model into GPU memory at once. Layer Sharding instead treats the model as a sequence of independent components, loading only the currently required layer into VRAM.

```mermaid
graph TD
    subgraph "Storage Space (Disk)"
        S1["Embeddings Shard"]
        S2["Transformer Layer 0"]
        S3["Transformer Layer 1"]
        S4["..."]
        S5["Transformer Layer N"]
        S6["LM Head Shard"]
    end

    subgraph "Execution Space (VRAM)"
        direction TB
        GPU["Active Layer Buffer"]
        KV["KV Cache Storage"]
    end

    S1 -- "1. Load" --> GPU
    GPU -- "2. Process & Unload" --> S1
    S2 -- "3. Load" --> GPU
    GPU -- "4. Process & Unload" --> S2
    
    style GPU stroke-width:4px
```

Sources: [air_llm/airllm/airllm_base.py:57-83]()

## Architecture and Data Flow

The core logic is implemented in the `AirLLMBaseModel` class. It manages the lifecycle of layers from initial splitting to sequential execution.

### Model Initialization and Splitting
Upon instantiation, `AirLLMBaseModel` identifies the model structure and ensures the weights are sharded on disk.

1.  **Layer Identification**: The system maps model components to a standardized naming convention via `set_layer_names_dict` [air_llm/airllm/airllm_base.py:49-53]().
2.  **Shard Creation**: If shards do not exist, `find_or_create_local_splitted_path` triggers the splitting process [air_llm/airllm/airllm_base.py:108-113]().
3.  **Persistence**: The `ModelPersister` (either `SafetensorModelPersister` or `MlxModelPersister`) handles the actual writing and reading of these shards [air_llm/airllm/persist/model_persister.py:6-30]().

### Inference Execution Loop
During the `forward` pass, AirLLM iterates through `self.layer_names` [air_llm/airllm/airllm_base.py:141-143]().

| Step | Entity | Action | Code Reference |
| :--- | :--- | :--- | :--- |
| 1 | `ModelPersister` | Loads layer state dict from disk to CPU RAM | [air_llm/airllm/utils.py:115-117]() |
| 2 | `uncompress_layer_state_dict` | Decompresses 4-bit/8-bit weights if necessary | [air_llm/airllm/utils.py:85-113]() |
| 3 | `set_module_tensor_to_device` | Transfers weights from CPU to the target GPU device | [air_llm/airllm/airllm_base.py:516-521]() |
| 4 | `Layer` | Executes the forward computation | [air_llm/airllm/airllm_base.py:530-540]() |
| 5 | `clean_memory` | Clears GPU cache and moves layer to 'meta' device | [air_llm/airllm/airllm_base.py:591-600]() |

Sources: [air_llm/airllm/airllm_base.py:396-643](), [air_llm/airllm/utils.py:115-131]()

## Key Implementation Components

### Sequential Loading Logic
The following diagram illustrates the relationship between the `AirLLMBaseModel` and the persistence layer during a single inference step.

```mermaid
sequenceDiagram
    participant B as AirLLMBaseModel
    participant P as SafetensorModelPersister
    participant U as Utils (uncompress)
    participant G as GPU (Device)

    B->>P: load_model(layer_name, path)
    P-->>B: CPU State Dict
    B->>U: uncompress_layer_state_dict(dict)
    U-->>B: FP16/BF16 Dict
    B->>G: set_module_tensor_to_device
    Note over G: Layer Execution
    B->>G: layer.to("meta")
    B->>U: clean_memory()
    Note over U: gc.collect() & empty_cache()
```

Sources: [air_llm/airllm/airllm_base.py:516-600](), [air_llm/airllm/persist/safetensor_model_persister.py:36-38](), [air_llm/airllm/utils.py:75-82]()

### Prefetching Mechanism
To mitigate the I/O bottleneck of loading from disk, AirLLM utilizes a `ThreadPoolExecutor` and CUDA streams to overlap the loading of Layer $N+1$ with the computation of Layer $N$.

*   **Asynchronous Load**: The `load_layer` function is called within a thread pool [air_llm/airllm/airllm_base.py:441-450]().
*   **Synchronization**: The main thread waits for the prefetch task only when the current layer's execution is complete [air_llm/airllm/airllm_base.py:470-485]().

Sources: [air_llm/airllm/airllm_base.py:150-161](), [air_llm/airllm/airllm_base.py:441-487]()

## Memory Management Details

Aggressive memory reclamation is critical for Layer Sharding. The `clean_memory` function performs three specific actions:
1.  `gc.collect()`: Forces Python garbage collection [air_llm/airllm/utils.py:76]().
2.  `malloc_trim(0)`: (Linux only) Releases free memory from the C heap back to the OS [air_llm/airllm/utils.py:78]().
3.  `torch.cuda.empty_cache()`: Releases the PyTorch caching allocator's unused VRAM [air_llm/airllm/utils.py:82]().

The `LayeredProfiler` tracks these operations, monitoring `min_free_mem` to ensure the system does not exceed hardware limits during the transition between layers [air_llm/airllm/profiler.py:19-22]().

Sources: [air_llm/airllm/utils.py:75-82](), [air_llm/airllm/profiler.py:5-22]()

## Integration with Compression

Layer Sharding integrates with the compression system to further reduce disk I/O and peak memory.
*   **Disk Storage**: Shards are stored in compressed formats (e.g., `4bit` or `8bit`) [air_llm/airllm/utils.py:157-176]().
*   **On-the-fly Decompression**: Layers are decompressed into the running `dtype` (usually FP16) immediately after being loaded into memory, ensuring the GPU only holds the uncompressed weights for a single layer at a time [air_llm/airllm/utils.py:85-113]().

Sources: [air_llm/airllm/utils.py:85-113](), [air_llm/airllm/utils.py:157-176]()

---

# Page: Model Compression

# Model Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm.py](air_llm/airllm/airllm.py)
- [air_llm/airllm/utils.py](air_llm/airllm/utils.py)
- [air_llm/tests/test_compression.py](air_llm/tests/test_compression.py)
- [air_llm/tests/test_notebooks/test_compression.ipynb](air_llm/tests/test_notebooks/test_compression.ipynb)

</details>



Model compression in AirLLM is a block-wise quantization technique designed to reduce the memory footprint and disk I/O overhead during layer-by-layer inference. While [Layer Sharding](./2.2-Layer-Sharding) handles the memory limitation by loading one layer at a time, Model Compression reduces the size of each individual layer, significantly accelerating the loading process from disk to GPU memory.

## Core Compression Logic

The compression system utilizes `bitsandbytes` to perform block-wise quantization. This approach divides weights into smaller blocks (e.g., 64 or 2048 elements) and quantizes each block independently to maintain higher precision compared to global quantization.

### Implementation Functions

The logic is centered in two primary utility functions in `airllm/utils.py`:

*   **`compress_layer_state_dict(layer_state_dict, compression=None)`**: Takes a standard PyTorch state dictionary and returns a quantized version containing the low-bit tensors and their associated quantization states [air_llm/airllm/utils.py:157-176]().
*   **`uncompress_layer_state_dict(layer_state_dict)`**: Detects the compression type (4-bit or 8-bit) from the dictionary keys and restores the weights to `torch.float16` on the GPU [air_llm/airllm/utils.py:85-113]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how the compression functions interact with the model state during the loading lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Weights"]
        Comp["Compressed State"]
        Decomp["Ready for Inference"]
    end

    subgraph "Code Entity Space"
        SD["layer_state_dict"]
        CLSD["compress_layer_state_dict"]
        ULSD["uncompress_layer_state_dict"]
        BNB["bitsandbytes.functional"]
        
        SD --> CLSD
        CLSD -->|quantize_nf4/quantize_blockwise| BNB
        BNB -->|Returns| CLSD
        CLSD --> Comp
        
        Comp --> ULSD
        ULSD -->|dequantize_nf4/dequantize_blockwise| BNB
        BNB -->|Returns FP16| ULSD
        ULSD --> Decomp
    end

    Input --> SD
```
Sources: [air_llm/airllm/utils.py:85-113](), [air_llm/airllm/utils.py:157-176](), [air_llm/tests/test_compression.py:28-34]()

---

## Supported Compression Modes

AirLLM supports three modes, configurable via the `compression` parameter in the `AutoModel` interface.

| Mode | Implementation Detail | Disk/Memory Reduction | Code Pointer |
| :--- | :--- | :--- | :--- |
| **None** | No transformation applied. | 0% | [air_llm/airllm/utils.py:176]() |
| **8-bit** | Block-wise quantization using `bnb.functional.quantize_blockwise` with a block size of 2048. | ~50% | [air_llm/airllm/utils.py:166-174]() |
| **4-bit** | NF4 quantization using `bnb.functional.quantize_nf4` with a block size of 64. | ~72% | [air_llm/airllm/utils.py:159-165]() |

### Quantization State Persistence
When 4-bit compression is used, AirLLM saves the full quantization state (absmax, blocksize, quant_map, etc.) into the state dict using `save_quant_state_to_dict` [air_llm/airllm/utils.py:40-67](). This ensures that the exact quantization parameters are preserved for high-fidelity reconstruction.

Sources: [air_llm/airllm/utils.py:40-67](), [air_llm/airllm/utils.py:144-147](), [air_llm/airllm/utils.py:157-176]()

---

## Integration with Model Loading

Compression is integrated directly into the `load_layer` workflow. When a layer is requested, the system loads the shard from disk and immediately attempts decompression before returning the tensors to the inference engine.

```mermaid
sequenceDiagram
    participant P as ModelPersister
    participant L as load_layer (utils.py)
    participant U as uncompress_layer_state_dict
    participant G as GPU Memory

    L->>P: load_model(layer_name, local_path)
    P-->>L: Returns layer_state_dict (Compressed)
    L->>U: uncompress_layer_state_dict(layer_state_dict)
    Note over U: Detects '4bit' or '8bit' in keys
    U->>G: Dequantize to CUDA (FP16)
    U-->>L: Returns FP16 State Dict
    L-->>G: Ready for Forward Pass
```
Sources: [air_llm/airllm/utils.py:85-113](), [air_llm/airllm/utils.py:115-131]()

---

## Disk Space Validation

Before performing model splitting and compression, AirLLM validates available disk space. The `check_space` function estimates the final size based on the chosen compression level:
*   **4-bit**: Total size is estimated by dividing the original size by 0.2813 [air_llm/airllm/utils.py:145]().
*   **8-bit**: Total size is estimated by dividing the original size by 2 [air_llm/airllm/utils.py:147]().

If the target directory does not have sufficient space to house the compressed shards, a `NotEnoughSpaceException` is raised [air_llm/airllm/utils.py:151-155]().

Sources: [air_llm/airllm/utils.py:71-72](), [air_llm/airllm/utils.py:134-155]()

## Accuracy and Validation

The fidelity of the compression is verified via unit tests in `tests/test_compression.py`. The system ensures that:
1.  **Identity**: If compression is `None`, the uncompressed weights are identical to the original [air_llm/tests/test_compression.py:38-39]().
2.  **Precision**: For 4-bit and 8-bit modes, the Root Mean Square Error (RMSE) between original and dequantized weights must be less than 0.1 [air_llm/tests/test_compression.py:41-43]().

Sources: [air_llm/tests/test_compression.py:18-43]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm.py](air_llm/airllm/airllm.py)
- [air_llm/airllm/airllm_baichuan.py](air_llm/airllm/airllm_baichuan.py)
- [air_llm/airllm/airllm_chatglm.py](air_llm/airllm/airllm_chatglm.py)
- [air_llm/airllm/airllm_internlm.py](air_llm/airllm/airllm_internlm.py)
- [air_llm/airllm/airllm_mistral.py](air_llm/airllm/airllm_mistral.py)
- [air_llm/airllm/airllm_qwen.py](air_llm/airllm/airllm_qwen.py)
- [air_llm/tests/test_compression.py](air_llm/tests/test_compression.py)

</details>



This document provides a high-level overview of the various model architecture implementations supported by the AirLLM system. AirLLM enables running large language models (LLMs) on hardware with limited GPU memory through techniques like layer sharding and memory optimization.

For information about the core system architecture and AutoModel interface, see [AirLLM Core System](#2). For details on memory optimization techniques, see [Layer Sharding](#2.2) and [Model Compression](#2.3).

## Model Implementation Architecture

AirLLM uses a consistent inheritance pattern for implementing support for different LLM families. All model implementations inherit from `AirLLMBaseModel` [air_llm/airllm/airllm_base.py]() and customize specific behaviors required for their architecture, such as layer naming and positional embedding logic.

```mermaid
classDiagram
    class AirLLMBaseModel {
        +get_tokenizer()
        +get_use_better_transformer()
        +get_generation_config()
        +set_layer_names_dict()
        +get_pos_emb_args()
        +get_past_key_value_args()
    }
    
    AirLLMBaseModel <|-- AirLLMLlama2
    AirLLMBaseModel <|-- AirLLMChatGLM
    AirLLMBaseModel <|-- AirLLMQWen
    AirLLMBaseModel <|-- AirLLMBaichuan
    AirLLMBaseModel <|-- AirLLMMistral
    AirLLMBaseModel <|-- AirLLMInternLM

    class AirLLMLlama2 {
        [air_llm/airllm/airllm.py:7]
    }
    class AirLLMChatGLM {
        [air_llm/airllm/airllm_chatglm.py:8]
        +get_sequence_len()
        +set_layer_names_dict()
    }
    class AirLLMQWen {
        [air_llm/airllm/airllm_qwen.py:8]
        +get_pos_emb_args()
    }
    class AirLLMBaichuan {
        [air_llm/airllm/airllm_baichuan.py:10]
        +get_tokenizer()
    }
```
Sources: [air_llm/airllm/airllm.py:7-11](), [air_llm/airllm/airllm_chatglm.py:8-52](), [air_llm/airllm/airllm_qwen.py:8-57](), [air_llm/airllm/airllm_baichuan.py:10-28](), [air_llm/airllm/airllm_mistral.py:8-22](), [air_llm/airllm/airllm_internlm.py:8-22]()

## Model-Specific Customizations

Each implementation overrides key methods to map standard AirLLM operations to model-specific internal structures.

### Layer Mapping and Embeddings
Implementations must define how to find specific layers within the HuggingFace model structure using `set_layer_names_dict`. For example, `AirLLMChatGLM` maps `embed` to `transformer.embedding.word_embeddings` [air_llm/airllm/airllm_chatglm.py:31](), while `AirLLMQWen` maps it to `transformer.wte` [air_llm/airllm/airllm_qwen.py:28]().

### KV Cache Handling
The format of past key-value pairs varies. `AirLLMQWen` returns them as `layer_past` [air_llm/airllm/airllm_qwen.py:50](), whereas `AirLLMChatGLM` uses the key `kv_cache` [air_llm/airllm/airllm_chatglm.py:46]().

## Supported Model Architectures

### Llama Models
Llama is the primary supported architecture. The implementation `AirLLMLlama2` [air_llm/airllm/airllm.py:7]() serves as the baseline for many other transformer-based models in the repository.

For details, see [Llama Models](#3.1).

### Other Model Architectures
AirLLM supports a wide variety of architectures by specializing the `AirLLMBaseModel`.

*   **ChatGLM**: Includes custom sequence length logic [air_llm/airllm/airllm_chatglm.py:22-26]() and specific rotary embedding handling [air_llm/airllm/airllm_chatglm.py:37-43]().
*   **QWen**: Implements complex dynamic NTK scaling for rotary positional embeddings [air_llm/airllm/airllm_qwen.py:33-47]().
*   **Baichuan**: Utilizes a custom `BaichuanTokenizer` to work around specific remote code bugs [air_llm/airllm/airllm_baichuan.py:20-22]().
*   **Mistral & InternLM**: Standard implementations providing basic `GenerationConfig` and disabling `better_transformer` [air_llm/airllm/airllm_mistral.py:16-20](), [air_llm/airllm/airllm_internlm.py:16-20]().

For details, see [Other Model Architectures](#3.2).

## Platform-Specific Support

### macOS Support
AirLLM includes specialized support for Apple Silicon via the MLX backend. This allows for high-performance inference on macOS hardware by bypassing standard PyTorch limitations.

```mermaid
flowchart TD
    subgraph "Inference Dispatch"
        A["AutoModel.from_pretrained"] --> B{"Platform?"}
        B -- "macOS" --> C["AirLLMLlamaMlx"]
        B -- "Linux/Windows" --> D["PyTorch Implementations"]
    end

    subgraph "PyTorch Backends"
        D --> D1["AirLLMLlama2"]
        D --> D2["AirLLMQWen"]
        D --> D3["AirLLMChatGLM"]
    end

    subgraph "MLX Backend"
        C --> C1["MLX Layer Loading"]
        C --> C2["Metal Acceleration"]
    end
```
Sources: [air_llm/airllm/airllm.py:7-11](), [air_llm/airllm/airllm_qwen.py:8-14]()

For details, see [macOS Support](#3.3).

## Compression Integration
All implementations benefit from the compression utilities. The system can compress layer state dicts into `4bit` or `8bit` formats [air_llm/tests/test_compression.py:28]() to further reduce the memory footprint during layer sharding.

Sources: [air_llm/tests/test_compression.py:18-43]()

---

# Page: Llama Models

# Llama Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm.py](air_llm/airllm/airllm.py)
- [air_llm/examples/run_all_types_of_models.ipynb](air_llm/examples/run_all_types_of_models.ipynb)
- [air_llm/examples/run_llama3.1_405B.ipynb](air_llm/examples/run_llama3.1_405B.ipynb)
- [air_llm/tests/test_compression.py](air_llm/tests/test_compression.py)

</details>



## Overview

This document provides technical documentation on the implementation and support for Llama models within the AirLLM framework. Llama is the primary supported architecture, serving as the foundational implementation for many of the framework's memory optimization techniques.

AirLLM enables running massive Llama models—including the **Llama 3.1 405B**—on limited hardware by utilizing layer sharding and optional compression. The implementation is primarily handled by the `AirLLMLlama2` class, which extends the `AirLLMBaseModel` [air_llm/airllm/airllm.py:7-9]().

Sources: [air_llm/airllm/airllm.py:7-9](), [air_llm/examples/run_llama3.1_405B.ipynb:27-27]()

## Implementation Architecture

The Llama implementation follows a strict inheritance pattern. `AirLLMLlama2` acts as a specialized wrapper around `AirLLMBaseModel`, inheriting all core logic for layer-by-layer inference and memory management.

### Code Entity Space to Natural Language Space

The following diagram maps the logical components of the Llama inference process to the specific code entities in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space (Logic)"
        A["Model Loading"] 
        B["Memory Optimization"]
        C["Inference Loop"]
        D["Precision Control"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["AutoModel.from_pretrained"]
        B1["compress_layer_state_dict"]
        C1["AirLLMBaseModel.generate"]
        D1["uncompress_layer_state_dict"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"instantiates"| E["AirLLMLlama2"]
    E --|>|"inherits from"| F["AirLLMBaseModel"]
    F -->|"calls"| C1
    C1 -->|"manages weights via"| B1
    C1 -->|"restores weights via"| D1
```

Sources: [air_llm/airllm/airllm.py:7-9](), [air_llm/airllm/auto_model.py:47-56](), [air_llm/tests/test_compression.py:28-34]()

## Layer Sharding and Compression

Llama models are processed by loading one transformer layer at a time into the GPU. To further reduce the footprint of each layer, AirLLM provides block-wise compression.

### Compression Mechanism

The functions `compress_layer_state_dict` and `uncompress_layer_state_dict` are used to manage the state dict of Llama layers during the sharding process [air_llm/tests/test_compression.py:7-7]().

| Compression Type | Implementation Detail | Target Metric |
| :--- | :--- | :--- |
| `None` | Original `float16` weights | Full precision |
| `8bit` | 8-bit quantization | RMSE < 0.1 |
| `4bit` | 4-bit quantization | Maximum memory saving |

The compression performance is validated in `tests/test_compression.py`, ensuring that even with 4-bit or 8-bit sharding, the Root Mean Square Error (RMSE) remains below 0.1 compared to the original `float16` weights [air_llm/tests/test_compression.py:38-43]().

Sources: [air_llm/tests/test_compression.py:28-43]()

## Llama 3.1 405B Support

AirLLM supports the largest variants of the Llama family, such as **Llama 3.1 405B**. Running these models requires specific environment configurations, such as `transformers >= 4.43.0` to handle updated `rope_scaling` configurations [air_llm/examples/run_llama3.1_405B.ipynb:10-13]().

### Data Flow for 405B Inference

```mermaid
sequenceDiagram
    participant U as User Script
    participant AM as AutoModel
    participant LM as AirLLMLlama2
    participant T as Tokenizer
    participant GPU as CUDA Device

    U->>AM: from_pretrained("unsloth/Meta-Llama-3.1-405B-Instruct-bnb-4bit")
    AM->>LM: __init__(model_path)
    U->>T: encode(input_text)
    T-->>U: input_tokens
    U->>LM: generate(input_tokens.cuda())
    loop For Each Layer
        LM->>GPU: Load Layer Weights (Sharded)
        LM->>GPU: Compute Hidden States
        LM->>GPU: Unload Layer Weights
    end
    LM-->>U: generation_output
    U->>T: decode(sequences)
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:23-48]()

## Model Detection and Fallback

The `AutoModel` factory identifies Llama models by inspecting the `architectures` field in the model's configuration.

1.  **Direct Match**: If the architecture contains the string "Llama", `AirLLMLlama2` is instantiated [air_llm/airllm/auto_model.py:41-42]().
2.  **Fallback**: If an architecture is unknown, the system defaults to `AirLLMLlama2` as a generic compatibility layer [air_llm/airllm/auto_model.py:43-45]().

This fallback mechanism underscores that the Llama implementation is the most robust and standard-compliant path in the AirLLM codebase.

Sources: [air_llm/airllm/auto_model.py:41-45]()

## Usage Example: Llama 3.1

The following code demonstrates the standard entry point for Llama models using the `AutoModel` interface.

```python
from airllm import AutoModel

# Initialize Llama 3.1 405B
model = AutoModel.from_pretrained("unsloth/Meta-Llama-3.1-405B-Instruct-bnb-4bit")

# Prepare inputs
input_tokens = model.tokenizer(["What is the capital of United States?"], return_tensors="pt")

# Generate with layer-by-layer execution
generation_output = model.generate(
    input_tokens['input_ids'].cuda(), 
    max_new_tokens=10,
    use_cache=True
)
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:23-44]()

---

# Page: Other Model Architectures

# Other Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm_baichuan.py](air_llm/airllm/airllm_baichuan.py)
- [air_llm/airllm/airllm_chatglm.py](air_llm/airllm/airllm_chatglm.py)
- [air_llm/airllm/airllm_internlm.py](air_llm/airllm/airllm_internlm.py)
- [air_llm/airllm/airllm_mistral.py](air_llm/airllm/airllm_mistral.py)
- [air_llm/airllm/airllm_mixtral.py](air_llm/airllm/airllm_mixtral.py)
- [air_llm/airllm/airllm_qwen.py](air_llm/airllm/airllm_qwen.py)
- [air_llm/airllm/airllm_qwen2.py](air_llm/airllm/airllm_qwen2.py)
- [air_llm/airllm/tokenization_baichuan.py](air_llm/airllm/tokenization_baichuan.py)
- [air_llm/tests/test_automodel.py](air_llm/tests/test_automodel.py)
- [air_llm/tests/test_notebooks/test_mixtral.ipynb](air_llm/tests/test_notebooks/test_mixtral.ipynb)

</details>



## Purpose and Scope

This document covers the various model architectures supported by AirLLM beyond the standard Llama models. While Llama models are the primary focus (see [Llama Models](#3.1)), the framework extends its layer-sharding and memory optimization techniques to a variety of popular architectures including QWen, ChatGLM, Baichuan, Mistral, Mixtral, and InternLM.

## Architecture Detection and Initialization

AirLLM utilizes an automatic architecture detection system within the `AutoModel` class to identify the appropriate implementation based on the model's configuration files.

### Code-to-System Mapping
The following diagram illustrates how the `AutoModel` class maps HuggingFace model strings to specific AirLLM implementation classes.

```mermaid
flowchart TD
    subgraph "Natural Language / HF Space"
        HF_Path["Model Path (e.g., 'Qwen/Qwen-7B')"]
    end

    subgraph "Code Entity Space: airllm/auto_model.py"
        AM_Get["AutoModel.get_module_class(model_path)"]
        Mapping["mapping_dict logic"]
    end

    subgraph "Implementation Classes"
        QW["AirLLMQWen"]
        QW2["AirLLMQWen2"]
        BC["AirLLMBaichuan"]
        CG["AirLLMChatGLM"]
        MS["AirLLMMistral"]
        MX["AirLLMMixtral"]
        IL["AirLLMInternLM"]
    end

    HF_Path --> AM_Get
    AM_Get --> Mapping
    Mapping -- "Qwen/Qwen-7B" --> QW
    Mapping -- "baichuan-inc/Baichuan2-7B-Base" --> BC
    Mapping -- "THUDM/chatglm3-6b-base" --> CG
    Mapping -- "mistralai/Mistral-7B-Instruct-v0.1" --> MS
    Mapping -- "mistralai/Mixtral-8x7B-v0.1" --> MX
    Mapping -- "internlm/internlm-chat-7b" --> IL
```
**Sources:** [air_llm/tests/test_automodel.py:16-30](), [air_llm/airllm/auto_model.py:19-56]() (implied by test mapping)

## Model Class Hierarchy

All supported architectures inherit from `AirLLMBaseModel`. This ensures that they all support the core sharding logic while allowing for architecture-specific overrides for layer naming, positional embeddings, and cache handling.

```mermaid
classDiagram
    class AirLLMBaseModel {
        +set_layer_names_dict()*
        +get_pos_emb_args()
        +get_past_key_value_args()
    }
    class AirLLMQWen {
        +set_layer_names_dict()
        +get_pos_emb_args()
    }
    class AirLLMChatGLM {
        +set_layer_names_dict()
        +get_pos_emb_args()
    }
    class AirLLMBaichuan {
        +get_tokenizer()
    }
    
    AirLLMBaseModel <|-- AirLLMQWen
    AirLLMBaseModel <|-- AirLLMQWen2
    AirLLMBaseModel <|-- AirLLMChatGLM
    AirLLMBaseModel <|-- AirLLMBaichuan
    AirLLMBaseModel <|-- AirLLMMistral
    AirLLMBaseModel <|-- AirLLMMixtral
    AirLLMBaseModel <|-- AirLLMInternLM

```
**Sources:** [air_llm/airllm/airllm_qwen.py:8-14](), [air_llm/airllm/airllm_qwen2.py:9-15](), [air_llm/airllm/airllm_baichuan.py:10-16](), [air_llm/airllm/airllm_chatglm.py:8-14](), [air_llm/airllm/airllm_mistral.py:8-14](), [air_llm/airllm/airllm_internlm.py:8-14]()

## Specific Model Implementations

### QWen (Alibaba Cloud)
The `AirLLMQWen` class implements specialized handling for Rotary Positional Embeddings (RoPE) and dynamic NTK scaling.

*   **Layer Names**: Maps to `transformer.wte` (embed), `transformer.h` (layers), and `transformer.ln_f` (norm) [air_llm/airllm/airllm_qwen.py:27-31]().
*   **Positional Embeddings**: Implements `get_pos_emb_args` to handle `use_dynamic_ntk` and `_ntk_alpha_cached_list` [air_llm/airllm/airllm_qwen.py:33-47]().
*   **Cache**: Returns `layer_past` as the key for KV cache arguments [air_llm/airllm/airllm_qwen.py:49-50]().

### ChatGLM (Tsinghua University)
`AirLLMChatGLM` supports the unique prefix-based architecture of ChatGLM models.

*   **Layer Names**: Uses `transformer.embedding.word_embeddings` and `transformer.encoder.layers` [air_llm/airllm/airllm_chatglm.py:30-35]().
*   **Sequence Length**: Overrides `get_sequence_len` to use `seq.shape[0]` and `get_past_key_values_cache_seq_len` to use `past_key_values[0][0].shape[0]` [air_llm/airllm/airllm_chatglm.py:22-27]().
*   **KV Cache**: Maps cache to the `kv_cache` argument [air_llm/airllm/airllm_chatglm.py:45-46]().

### Baichuan
`AirLLMBaichuan` requires a custom tokenizer implementation due to specific architectural differences in how Baichuan handles byte-level BPE.

*   **Custom Tokenizer**: The `get_tokenizer` method explicitly instantiates `BaichuanTokenizer` from `airllm.tokenization_baichuan` with `trust_remote_code=True` [air_llm/airllm/airllm_baichuan.py:20-22]().
*   **Tokenizer Implementation**: `BaichuanTokenizer` inherits from `PreTrainedTokenizer` and wraps `sentencepiece` [air_llm/airllm/tokenization_baichuan.py:43-90]().

### Mistral and Mixtral
Support for Mistral AI models is provided via `AirLLMMistral` and `AirLLMMixtral`.
*   Both disable `better_transformer` by default to maintain compatibility with the layer-sharding engine [air_llm/airllm/airllm_mistral.py:16-17](), [air_llm/airllm/airllm_mixtral.py:16-17]().
*   Mixtral (MoE) support allows running large 8x7B models on consumer hardware by sharding the expert layers [air_llm/tests/test_notebooks/test_mixtral.ipynb:1-24]().

## Architecture Customization Table

| Feature | QWen | ChatGLM | Baichuan | Mistral/InternLM |
| :--- | :--- | :--- | :--- | :--- |
| **Layer Prefix** | `transformer.h` | `transformer.encoder.layers` | Default (Llama-like) | Default |
| **KV Cache Key** | `layer_past` | `kv_cache` | `past_key_value` | `past_key_value` |
| **Tokenizer** | Standard | Standard | `BaichuanTokenizer` | Standard |
| **RoPE Handling** | Dynamic NTK | Custom Transpose | Standard | Standard |

**Sources:** [air_llm/airllm/airllm_qwen.py:27-50](), [air_llm/airllm/airllm_chatglm.py:22-46](), [air_llm/airllm/airllm_baichuan.py:20-22](), [air_llm/airllm/airllm_mistral.py:8-22]()

---

# Page: macOS Support

# macOS Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm_llama_mlx.py](air_llm/airllm/airllm_llama_mlx.py)
- [air_llm/airllm/persist/mlx_model_persister.py](air_llm/airllm/persist/mlx_model_persister.py)
- [air_llm/examples/run_on_macos.ipynb](air_llm/examples/run_on_macos.ipynb)
- [air_llm/tests/test_notebooks/test_mlx.ipynb](air_llm/tests/test_notebooks/test_mlx.ipynb)

</details>



This page documents AirLLM's specialized support for macOS devices, particularly those with Apple Silicon (M1/M2/M3) chips. AirLLM provides optimized inference on macOS through integration with Apple's MLX framework, enabling efficient execution of large language models on Apple Silicon hardware.

## Overview

AirLLM automatically detects when running on macOS and uses a specialized implementation (`AirLLMLlamaMlx`) that leverages the MLX framework instead of PyTorch. This allows AirLLM to take advantage of the Metal Performance Shaders (MPS) and other Apple Silicon optimizations for improved performance on Mac devices.

### Platform-Specific Implementation
```mermaid
flowchart TD
    User["User Application"] --> AutoModel["AutoModel.from_pretrained()"]
    
    AutoModel --> PlatformCheck{"Platform Detection"}
    
    PlatformCheck -->|"macOS"| MLXImpl["AirLLMLlamaMlx"]
    PlatformCheck -->|"Other"| PyTorchImpl["PyTorch Implementations<br>(AirLLMLlama2, AirLLMChatGLM, etc.)"]
    
    MLXImpl --> MLXBackend["MLX Framework Backend"]
    PyTorchImpl --> PyTorchBackend["PyTorch Backend"]
    
    MLXBackend --> AppleSilicon["Apple Silicon Optimizations"]
    PyTorchBackend --> CUDA["CUDA/ROCm/CPU Execution"]
```
Sources: [air_llm/airllm/airllm_llama_mlx.py:185-436]()

## MLX Integration

AirLLM integrates with Apple's MLX framework, which is designed specifically for machine learning on Apple Silicon. MLX provides efficient execution through unified memory architecture optimization and Apple-specific hardware acceleration.

### Implementation Components

```mermaid
classDiagram
    class AirLLMLlamaMlx {
        +__init__(model_local_path_or_repo_id)
        +generate(x, temperature, max_new_tokens)
        +model_generate(x, temperature)
        -record_memory()
        -set_layer_names_dict()
    }
    
    class ModelPersister {
        <<abstract>>
        +model_persist_exist()
        +persist_model()
        +load_model()
    }
    
    class MlxModelPersister {
        +model_persist_exist()
        +persist_model()
        +load_model()
    }
    
    class TransformerBlock {
        +__init__(args)
        +__call__(x, mask, cache)
    }
    
    class Attention {
        +__init__(args)
        +__call__(x, mask, cache)
    }
    
    class FeedForward {
        +__init__(args)
        +__call__(x)
    }
    
    ModelPersister <|-- MlxModelPersister
    AirLLMLlamaMlx --> MlxModelPersister : uses_for_loading
    AirLLMLlamaMlx --> TransformerBlock : creates_layers
    TransformerBlock --> Attention : contains
    TransformerBlock --> FeedForward : contains
```
Sources: 
- [air_llm/airllm/airllm_llama_mlx.py:156-184]()
- [air_llm/airllm/airllm_llama_mlx.py:185-436]()
- [air_llm/airllm/persist/mlx_model_persister.py:57-113]()

## Model Weight Conversion

When using AirLLM on macOS, model weights are converted from PyTorch format to MLX format via the `MlxModelPersister`. This involves renaming layers to match MLX's expected structure.

### Weight Transformation Logic
```mermaid
flowchart LR
    HFModel["HuggingFace Weights"] --> Split["Layer Splitting"]
    Split --> Persist["MlxModelPersister.persist_model"]
    Persist --> MapFunc["map_torch_to_mlx()"]
    
    subgraph "Mapping Logic"
        MapFunc --> R1["'model.' -> ''"]
        MapFunc --> R2["'mlp' -> 'feed_forward'"]
        MapFunc --> R3["'q_proj' -> 'wq'"]
        MapFunc --> R4["'gate_proj' -> 'w1'"]
    end
    
    MapFunc --> NPZ["Save as .mlx.npz"]
```

The `map_torch_to_mlx` function in `MlxModelPersister` performs several critical name mappings:
- **MLP Renaming**: `down_proj` becomes `w2`, `up_proj` becomes `w3`, and `gate_proj` becomes `w1` [air_llm/airllm/persist/mlx_model_persister.py:26-28]().
- **Attention Renaming**: `q_proj` becomes `wq`, `k_proj` becomes `wk`, `v_proj` becomes `wv`, and `o_proj` becomes `wo` [air_llm/airllm/persist/mlx_model_persister.py:46-49]().
- **Normalization**: `input_layernorm` maps to `attention_norm` and `post_attention_layernorm` maps to `ffn_norm` [air_llm/airllm/persist/mlx_model_persister.py:31-36]().

Sources: [air_llm/airllm/persist/mlx_model_persister.py:16-55]()

## Architecture

The macOS implementation follows the layer-sharding approach where layers are loaded dynamically during inference.

```mermaid
flowchart TD
    Input["Input mx.array"] --> Embed["tok_embeddings"]
    Embed --> Loop["Layer-by-Layer Execution"]
    Loop --> Load["MlxModelPersister.load_model"]
    Load --> Block["TransformerBlock.__call__"]
    Block --> Unload["Delete Layer & gc.collect()"]
    Unload --> Loop
    Loop --> FinalNorm["model.norm"]
    FinalNorm --> Head["output (lm_head)"]
    Head --> Result["Sampled Token"]
```
Sources: [air_llm/airllm/airllm_llama_mlx.py:265-436]()

## Memory Management

The macOS implementation includes optimized memory management to handle large models:

1. **Layer-wise Execution**: Only one transformer layer is loaded into memory at a time.
2. **Explicit Garbage Collection**: After each layer completes processing, it is deleted and `gc.collect()` is called [air_llm/airllm/airllm_llama_mlx.py:301-302]().
3. **Memory Usage Tracking**: Uses `psutil` to track available memory via `record_memory()` [air_llm/airllm/airllm_llama_mlx.py:195-208]().

Sources: 
- [air_llm/airllm/airllm_llama_mlx.py:195-208]()
- [air_llm/airllm/airllm_llama_mlx.py:282-302]()

## Usage Example

Using AirLLM on macOS follows the same API as other platforms, with the framework automatically selecting the MLX implementation.

```python
from airllm import AutoModel
import mlx.core as mx

# Load model - automatically uses MLX on macOS
model = AutoModel.from_pretrained("01-ai/Yi-34B")

# Input must be converted to mlx.core.array
input_tokens = model.tokenizer(["I like"], return_tensors="np")
input_ids = mx.array(input_tokens['input_ids'])

# Generate
generation_output = model.generate(
    input_ids, 
    max_new_tokens=3
)
```
Sources: 
- [air_llm/examples/run_on_macos.ipynb:1-1256]()
- [air_llm/tests/test_notebooks/test_mlx.ipynb:1-1412]()

## Technical Implementation

Key MLX-specific neural network components include:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| `RMSNorm` | Root Mean Square Normalization | [air_llm/airllm/airllm_llama_mlx.py:71-82]() |
| `Attention` | Multi-head attention with RoPE | [air_llm/airllm/airllm_llama_mlx.py:85-141]() |
| `FeedForward` | MLP using SiLU activation | [air_llm/airllm/airllm_llama_mlx.py:144-153]() |
| `TransformerBlock` | Combined attention and feed-forward block | [air_llm/airllm/airllm_llama_mlx.py:156-177]() |
| `MlxModelPersister` | Persistence handler for `.npz` files | [air_llm/airllm/persist/mlx_model_persister.py:57-113]() |

### Platform Detection
Platform detection is verified in example notebooks using `assert platform == "darwin"` to ensure MLX-specific code runs only on macOS [air_llm/examples/run_on_macos.ipynb:18]().

## Performance Considerations

- **Unified Memory**: MLX takes advantage of the unified memory architecture of Apple Silicon, allowing the GPU to access the same memory pool as the CPU.
- **Data Types**: Weights are typically converted to `torch.float16` before being saved as NumPy arrays for MLX [air_llm/airllm/persist/mlx_model_persister.py:79]().
- **Done Markers**: The system uses `.done` files to track whether a layer has been successfully converted and persisted to disk [air_llm/airllm/persist/mlx_model_persister.py:71]().

## Limitations

1. **Architecture Support**: Currently primarily focused on Llama-based architectures via `AirLLMLlamaMlx`.
2. **Backend**: Requires the `mlx` library to be installed in the environment.
3. **Storage**: Requires additional disk space for the converted `.mlx.npz` files [air_llm/airllm/persist/mlx_model_persister.py:80-81]().

---

# Page: RLHF System

# RLHF System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [assets/bloome.png](assets/bloome.png)
- [rlhf/README.md](rlhf/README.md)
- [rlhf/RLHF.png](rlhf/RLHF.png)
- [rlhf/qlora_dpo.py](rlhf/qlora_dpo.py)
- [rlhf/run_dpo_training.sh](rlhf/run_dpo_training.sh)
- [training/run_Amina_training.sh](training/run_Amina_training.sh)
- [training/run_finetune_raining_based_on_Anima.sh](training/run_finetune_raining_based_on_Anima.sh)

</details>



The Reinforcement Learning from Human Feedback (RLHF) system in AirLLM provides an efficient implementation for aligning large language models with human preferences using limited computational resources. This system leverages **Direct Preference Optimization (DPO)** and **Quantized Low-Rank Adaptation (QLoRA)** to enable RLHF training on standard consumer hardware, making advanced alignment techniques accessible without specialized infrastructure [rlhf/README.md:14-19]().

For details on the specific models produced using these techniques, see [Anima Models](#4.2). For details on the underlying training process, see [DPO Training](#4.1).

## System Architecture

The RLHF system integrates with the broader AirLLM framework by taking base models and applying a two-stage alignment process.

### Natural Language to Code Entity Mapping
The following diagram bridges the conceptual RLHF workflow with the specific code entities and files in the repository.

```mermaid
graph TD
    subgraph "Data Space (Natural Language)"
        PD["Preference Dataset (Chosen/Rejected)"]
    end

    subgraph "Code Entity Space (rlhf/ directory)"
        Script["run_dpo_training.sh"]
        Entry["qlora_dpo.py"]
        Trainer["DPOSeq2SeqTrainer"]
        LossFn["dpo_loss function"]
        
        Script -- "executes" --> Entry
        Entry -- "instantiates" --> Trainer
        Trainer -- "calculates" --> LossFn
    end

    subgraph "Model Space (Weights)"
        Base["Base Model (SFT)"]
        Ref["Reference Model"]
        Final["Aligned Anima Model"]
    end

    PD -- "--dataset" --> Script
    Base -- "--model_name_or_path" --> Script
    Ref -- "--reference_model" --> Script
    LossFn -- "updates weights" --> Final
```
Sources: [rlhf/run_dpo_training.sh:21-28](), [rlhf/qlora_dpo.py:742-750]()

## Key Concepts

### Direct Preference Optimization (DPO)
DPO is a simplified RLHF technique that eliminates the need for a separate reward model, substantially reducing the complexity and resource requirements of traditional RLHF approaches like PPO [rlhf/README.md:34-47]().

**Key Advantages:**
*   **Stability:** Removes the instability caused by training a separate reward model [rlhf/README.md:41-42]().
*   **Efficiency:** Reduces GPU memory requirements by only needing the SFT and reference models [rlhf/README.md:43-45]().
*   **Performance:** Often exceeds traditional PPO performance in alignment tasks [rlhf/README.md:32-33]().

### QLoRA Integration
The system uses `bitsandbytes` for 4-bit quantization to fit large models (like 33B parameters) into single-GPU memory during the alignment process [rlhf/README.md:18-19](), [rlhf/qlora_dpo.py:158-161]().

## Training Workflow

The RLHF system follows a specific sequence to achieve alignment:

```mermaid
sequenceDiagram
    participant D as Dataset (hh-rlhf format)
    participant M as Model (with LoRA Adapters)
    participant R as Reference Model (Frozen)
    participant T as DPOSeq2SeqTrainer

    D->>T: Provide (Prompt, Chosen, Rejected)
    T->>M: Forward pass (Policy Logits)
    T->>R: Forward pass (Reference Logits)
    Note over T: Calculate Log Probabilities
    T->>T: Compute dpo_loss (KL-divergence constrained)
    T->>M: Backpropagate to LoRA weights
```
Sources: [rlhf/qlora_dpo.py:665-739](), [rlhf/run_dpo_training.sh:38-40]()

1.  **SFT Initialization**: The process starts with a model already fine-tuned on instructions (Supervised Fine-Tuning) [rlhf/README.md:62-63]().
2.  **Preference Learning**: The `DPOSeq2SeqTrainer` compares the probability of the "chosen" response against the "rejected" response relative to the reference model [rlhf/qlora_dpo.py:742-779]().
3.  **Beta Control**: A `beta` hyperparameter (typically 0.1-0.5) controls the strength of the penalty for deviating from the reference model [rlhf/run_dpo_training.sh:40]().

## Dataset Format
The system expects a specific format, typically following the `hh-rlhf` (Helpful and Harmless) structure where each entry contains a `chosen` and `rejected` key [rlhf/README.md:61](), [rlhf/run_dpo_training.sh:22]().

## Implementation Summary

| Component | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Training Script** | [rlhf/run_dpo_training.sh]() | Entry point for starting DPO runs with specific hyperparameters. |
| **DPO Trainer** | [rlhf/qlora_dpo.py:742-779]() | Custom trainer class `DPOSeq2SeqTrainer` managing the DPO logic. |
| **Loss Calculation** | [rlhf/qlora_dpo.py:665-739]() | The `dpo_loss` function implementing the mathematical alignment objective. |
| **Model Prep** | [rlhf/qlora_dpo.py:352-427]() | Logic for loading 4-bit models and attaching LoRA adapters. |

Sources: [rlhf/qlora_dpo.py:1-923](), [rlhf/run_dpo_training.sh:1-42]()

---

# Page: DPO Training

# DPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlhf/DPO_loss.png](rlhf/DPO_loss.png)
- [rlhf/pre_post_dpo_model_output_belle_eval_1k.csv](rlhf/pre_post_dpo_model_output_belle_eval_1k.csv)
- [rlhf/qlora_dpo.py](rlhf/qlora_dpo.py)
- [rlhf/run_dpo_training.sh](rlhf/run_dpo_training.sh)
- [rlhf/wandb_eval_loss_chart.png](rlhf/wandb_eval_loss_chart.png)
- [training/run_Amina_training.sh](training/run_Amina_training.sh)
- [training/run_finetune_raining_based_on_Anima.sh](training/run_finetune_raining_based_on_Anima.sh)

</details>



Direct Preference Optimization (DPO) is a Reinforcement Learning from Human Feedback (RLHF) technique implemented in AirLLM to align Large Language Models with human preferences without the complexity of traditional PPO (Proximal Policy Optimization). This page details the technical implementation, data flow, and training process used to create the Anima models.

## Overview of DPO

Direct Preference Optimization simplifies the alignment process by removing the need for an explicit reward model. Instead, it optimizes the policy model directly using a preference dataset.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserQuery["User Prompt (x)"]
        Preferred["Chosen Response (y_w)"]
        NotPreferred["Rejected Response (y_l)"]
    end

    subgraph "Code Entity Space (rlhf/qlora_dpo.py)"
        DataArg["DataArguments"]
        DPOData["Dataset (hh-rlhf format)"]
        Collator["DataCollatorForCausalLM"]
        
        UserQuery --> DPOData
        Preferred --> DPOData
        NotPreferred --> DPOData
        DPOData --> Collator
    end

    subgraph "Training Logic"
        Trainer["DPOSeq2SeqTrainer"]
        Policy["Policy Model (π_θ)"]
        Ref["Reference Model (π_ref)"]
        LossFn["dpo_loss function"]

        Collator --> Trainer
        Policy --> LossFn
        Ref --> LossFn
        Trainer --> LossFn
        LossFn -- "Gradients" --> Policy
    end

    classDef code fill:#ffffff,stroke:#000000,stroke-width:2px;
    class DataArg,DPOData,Collator,Trainer,Policy,Ref,LossFn code;
```
Sources: [rlhf/qlora_dpo.py:67-112](), [rlhf/qlora_dpo.py:694-739](), [rlhf/run_dpo_training.sh:21-28]()

## Technical Implementation

The DPO implementation in AirLLM leverages **QLoRA** to enable training of 33B+ parameter models on limited hardware. The system maintains two versions of the model: a trainable **Policy Model** and a frozen **Reference Model**.

### Data Processing Flow
The `DataCollatorForCausalLM` class prepares the preference pairs for the model. It processes the prompt, chosen response, and rejected response into tokenized sequences.

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Prompt Template** | Formats instructions into a consistent prompt string. | [rlhf/qlora_dpo.py:468-514]() |
| **Tokenization** | Converts text to IDs with padding and truncation. | [rlhf/qlora_dpo.py:510-514]() |
| **Max Lengths** | Enforces `source_max_len` and `target_max_len`. | [rlhf/qlora_dpo.py:96-103]() |

Sources: [rlhf/qlora_dpo.py:96-103](), [rlhf/qlora_dpo.py:468-514]()

### DPO Loss Calculation
The mathematical core is implemented in the `dpo_loss` function. It calculates the log-likelihood of both chosen and rejected completions under both the policy and reference models.

```python
# Conceptual implementation from rlhf/qlora_dpo.py
def dpo_loss(policy_chosen_logps, policy_rejected_logps, 
             reference_chosen_logps, reference_rejected_logps,
             beta):
    pi_logratios = policy_chosen_logps - policy_rejected_logps
    ref_logratios = reference_chosen_logps - reference_rejected_logps
    logits = pi_logratios - ref_logratios
    losses = -F.logsigmoid(beta * logits)
    return losses
```
Sources: [rlhf/qlora_dpo.py:694-739]()

## Training Configuration

Training is executed via the `rlhf/run_dpo_training.sh` script, which configures the QLoRA parameters and DPO-specific hyperparameters like `beta`.

### Key Hyperparameters
*   **Beta (`--beta`)**: The temperature parameter for the DPO loss (typically 0.1). As beta approaches 0, the training ignores the reference model [rlhf/run_dpo_training.sh:40]().
*   **LoRA Rank (`--lora_r`)**: Set to 256 for high-capacity adaptation during preference learning [rlhf/run_dpo_training.sh:39]().
*   **Batch Size**: Optimized for memory using `per_device_train_batch_size 1` and `gradient_accumulation_steps 16` [rlhf/run_dpo_training.sh:24-25]().

### Training Execution Diagram
This diagram shows the relationship between the shell script, the training script, and the underlying model entities.

```mermaid
sequenceDiagram
    participant Script as "run_dpo_training.sh"
    participant Python as "qlora_dpo.py"
    participant Model as "Anima33B-merged (Base)"
    participant Ref as "Anima33B-merged (Ref)"
    participant WandB as "Weights & Biases"

    Script->>Python: Execute with --beta 0.1 --lora_r 256
    Python->>Model: Load via BitsAndBytes (4-bit)
    Python->>Ref: Load as frozen reference
    Python->>Python: Initialize LoraConfig
    
    loop Every Training Step
        Python->>Model: Forward pass (Chosen/Rejected)
        Python->>Ref: Forward pass (Chosen/Rejected)
        Python->>Python: Compute dpo_loss
        Python->>Model: Backward pass & Update LoRA weights
        Note over Python, WandB: Log loss & rewards every 10 steps
    end

    Python->>Script: Save final LoRA adapters
```
Sources: [rlhf/run_dpo_training.sh:21-40](), [rlhf/qlora_dpo.py:742-781]()

## Evaluation and Results

The training process is monitored through log-probabilities and reward margins.

### Metrics Monitoring
*   **Chosen Rewards**: The log-likelihood difference between policy and reference for the preferred answer [rlhf/qlora_dpo.py:710-715]().
*   **Rejected Rewards**: The log-likelihood difference for the non-preferred answer [rlhf/qlora_dpo.py:710-715]().
*   **Margin**: The gap between chosen and rejected rewards, which should increase during successful training.

### Comparative Output
Post-DPO models show significantly improved detail and instruction following in Chinese tasks.

| Task Type | Pre-DPO Output | Post-DPO Output |
| :--- | :--- | :--- |
| **Coding** | Brief, sometimes incomplete snippets. | Comprehensive code with explanations and proper formatting. |
| **Fact Retrieval** | Short, single-sentence answers. | Detailed multi-paragraph explanations with context. |
| **Reasoning** | Direct answers with minimal steps. | Step-by-step logic and structured analysis. |

Sources: [rlhf/pre_post_dpo_model_output_belle_eval_1k.csv:1-18](), [rlhf/README.md:80-120]()

## Integration with Anima Models

The DPO training process is the final stage in the Anima model pipeline. After the initial Supervised Fine-Tuning (SFT) performed by `training/run_Amina_training.sh` [training/run_Amina_training.sh:32-48](), the model is passed through `rlhf/qlora_dpo.py` to refine its conversational quality and alignment [rlhf/run_dpo_training.sh:21-40]().

Sources: [training/run_Amina_training.sh:32-48](), [rlhf/run_dpo_training.sh:21-40]()

---

# Page: Anima Models

# Anima Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/gpt4_translate_vicuna_eval_set.ipynb](data/gpt4_translate_vicuna_eval_set.ipynb)
- [data/translated_vicuna_eval_set.json](data/translated_vicuna_eval_set.json)
- [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb](eval/elo_tournanment_all_models_on_translated_vicuna.ipynb)
- [scripts/test_cn_dataset_lenghts.py](scripts/test_cn_dataset_lenghts.py)
- [training/README.md](training/README.md)
- [training/README_en.md](training/README_en.md)
- [training/qlora.py](training/qlora.py)

</details>



This page documents the Anima models in the AirLLM ecosystem, which are fine-tuned Language Learning Models (LLMs) created using QLoRA techniques. These models demonstrate how AirLLM's low-memory inference capabilities can be combined with Reinforcement Learning from Human Feedback (RLHF) to create powerful yet efficient language models.

## 1. Overview of Anima Models

Anima models represent the fine-tuned LLMs created as part of the AirLLM project. These models utilize QLoRA (Quantized Low-Rank Adaptation) for parameter-efficient fine-tuning, allowing the creation of high-quality language models without the need for extensive computational resources typically required for training large models [training/README.md:20-24]().

The Anima model family currently includes:
- **Anima33B**: The first QLoRA-based 33B fully open-source Chinese LLM [training/README.md:5](). It is fine-tuned from Guanaco 33B [training/README.md:38]().
- **Anima-100K**: A model documented for handling long context windows (up to 100K tokens).

The 33B parameter scale is prioritized because it offers significantly stronger reasoning capabilities compared to smaller 7B or 13B models, which often fail at complex logical and mathematical problems [training/README.md:22-24]().

Sources: [training/README.md:5-24](), [training/README.md:38]()

## 2. Anima Models Architecture

The following diagram illustrates the relationship between the base models, training methodologies, and the resulting Anima entities.

**Anima Model Lineage and Training Flow**
```mermaid
graph TD
    subgraph "Base Models [Code: model_name_or_path]"
        BaseGuanaco["timdettmers/guanaco-33b-merged"]
        OtherBase["Other Base Models"]
    end

    subgraph "Fine-tuning Methods [Code: training/qlora.py]"
        QLoRA["QLoRA (BitsAndBytesConfig)"]
        SFT["Supervised Fine-Tuning"]
        DPO["Direct Preference Optimization"]
    end

    subgraph "Training Datasets"
        ChineseVicuna["guanaco_belle_merge_v1.0"]
        Belle["Belle 10M"]
        Custom["Custom Datasets"]
    end

    subgraph "Anima Model Entities"
        Anima33B["Anima33B (PeftModel)"]
        AnimaMerged["Anima33B-merged (Standalone)"]
    end

    BaseGuanaco --> QLoRA
    OtherBase --> SFT
    QLoRA --> Anima33B
    SFT --> Anima33B
    DPO --> Anima33B
    ChineseVicuna --> QLoRA
    Belle --> SFT
    Anima33B --> AnimaMerged
```
Sources: [training/README.md:30-47](), [training/qlora.py:22-40]()

### 2.1 Technical Specifications

The Anima33B model leverages QLoRA for fine-tuning, which significantly reduces the memory requirements. It was trained for 10,000 steps on a single H100 GPU [training/README.md:38]().

| Parameter | Value | Source |
|-------|------------|------------|
| Base Model | `timdettmers/guanaco-33b` | [training/README.md:38]() |
| Training Steps | 10,000 | [training/README.md:38]() |
| Batch Size | 16 | [training/README.md:53]() |
| Learning Rate | 1e-4 | [training/README.md:55]() |
| LoRA r | 64 | [training/README.md:56]() |
| LoRA alpha | 16 | [training/README.md:56]() |
| Max Length | 512 (Source & Target) | [training/README.md:57]() |
| Quantization | 4-bit (NormalFloat4) | [training/qlora.py:152-159]() |

The choice of 10,000 steps was determined to be the optimal ROI (Return on Investment) based on QLoRA grid search findings [training/README.md:46]().

Sources: [training/README.md:38-57](), [training/qlora.py:152-159]()

## 3. Integration with AirLLM Ecosystem

Anima models are designed to be served via AirLLM's memory-efficient inference system. The following diagram shows how the `PeftModel` and `AutoModel` classes interact with the Anima adapters.

**Code Entity Interaction for Anima Inference**
```mermaid
graph TD
    subgraph "Transformers/PEFT Layer"
        LlamaLM["LlamaForCausalLM"]
        PeftM["PeftModel.from_pretrained"]
        LlamaTok["LlamaTokenizer"]
    end

    subgraph "Anima Entities"
        Adapter["lyogavin/Anima33B (Adapter)"]
        Merged["lyogavin/Anima33B-merged (Full)"]
    end

    subgraph "AirLLM Core [airllm/]"
        AirAuto["AutoModel.from_pretrained"]
        Sharding["Layer Sharding"]
    end

    Adapter --> PeftM
    PeftM --> LlamaLM
    Merged --> AirAuto
    AirAuto --> Sharding
```
Sources: [training/README.md:129-152](), [training/qlora.py:34-40]()

## 4. Usage Guide

### 4.1 Basic Inference with PEFT Adapters

To use Anima33B using the standard HuggingFace PEFT approach as documented in the repository:

```python
from peft import PeftModel
from transformers import LlamaForCausalLM, LlamaTokenizer
import torch

# 1. Load Tokenizer
base_model = "timdettmers/guanaco-33b-merged"
tokenizer = LlamaTokenizer.from_pretrained(base_model)

# 2. Load Base Model in 16-bit
model = LlamaForCausalLM.from_pretrained(
        base_model,
        torch_dtype=torch.float16,
        device_map="auto",
    )
    
# 3. Load Anima LoRA PEFT adapters
adapter_model = "lyogavin/Anima33B"
model = PeftModel.from_pretrained(model, adapter_model)
model.eval()
```
Sources: [training/README.md:129-152]()

### 4.2 Using the Merged Model with AirLLM

For ultra-low memory environments, the merged version of Anima can be used with `airllm.AutoModel` to trigger layer sharding:

```python
from airllm import AutoModel

# Load the merged Anima model
model = AutoModel.from_pretrained("lyogavin/Anima33B-merged")

# Inference will automatically use layer sharding to save VRAM
output = model.generate("如何提高我的时间管理技能？", max_new_tokens=64)
```
Sources: [training/README.md:32](), [training/README.md:113-127]()

## 5. Performance and Evaluation

Anima33B has been evaluated using an Elo rating tournament, which is more robust than simple GPT-4 scoring [training/README.md:100]().

### 5.1 Elo Rating Tournament Results

| Model | Elo | Rank |
|-------------------|---------|------|
| ChatGPT-3.5 turbo | 1341.98 | 1 |
| **Anima 33B** | **1096.69** | **2** |
| Belle | 937.71 | 3 |
| Chinese Vicuna | 623.62 | 4 |

Sources: [training/README.md:90-95]()

### 5.2 Evaluation Methodology
- **Dataset**: A translated version of the Vicuna benchmark. Translation was performed using GPT-4 [data/gpt4_translate_vicuna_eval_set.ipynb:10-50]().
- **Tournament**: 300 rounds of random model pairings evaluated by GPT-4 to determine winners [training/README.md:101]().
- **Metrics**: Initial rating of 1000, K-factor of 32 [training/README.md:101]().

Sources: [training/README.md:99-105](), [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb:130-157]()

## 6. Training and Reproduction

The training process utilizes the `qlora.py` script which handles 4-bit quantization via `bitsandbytes` and adapter integration via `peft` [training/qlora.py:15-40]().

### 6.1 Training Data Preparation
The model was trained on the `guanaco_belle_merge_v1.0` dataset [training/README.md:44](). Before training, token lengths were analyzed to ensure minimal truncation at a 512 token limit [scripts/test_cn_dataset_lenghts.py:16-26]().

### 6.2 Execution
To reproduce the training:
1. Install dependencies from `requirements.txt`.
2. Execute `./run_Amina_training.sh` [training/README.md:68]().
3. For multi-GPU setups, the system uses `accelerate` naturally [training/README.md:83]().

Sources: [training/README.md:61-86](), [training/qlora.py:180-194](), [scripts/test_cn_dataset_lenghts.py:23-26]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)
- [air_llm/airllm/utils.py](air_llm/airllm/utils.py)
- [anima_100k/README.md](anima_100k/README.md)
- [assets/wechat_group.png](assets/wechat_group.png)
- [assets/wechat_pub_account.jpg](assets/wechat_pub_account.jpg)

</details>



This document covers advanced implementation details of the AirLLM system, focusing on the specialized techniques that enable large language models to run on limited hardware resources. We explore memory management strategies, model persistence mechanisms, and approaches for handling long context windows.

For basic usage information, see [Overview](#1). For details on the core architecture, see [AirLLM Core System](#2).

## Memory Management

AirLLM's primary innovation is its sophisticated memory management system that allows running large models (up to 70B+ parameters) on consumer-grade hardware with limited VRAM (as little as 4GB). This section explains the key techniques used to achieve this feat.

### Layer Sharding

Layer sharding is the core memory optimization technique that enables AirLLM to run large models on limited hardware. Instead of loading the entire model into memory at once, AirLLM splits the model into individual layers and loads them on-demand during the inference process.

#### How Layer Sharding Works

```mermaid
graph TD
    OrigModel["Original Model (70B+)"] --> SplitProcess["find_or_create_local_splitted_path"]
    SplitProcess --> Embed["model.embed_tokens"]
    SplitProcess --> Layer1["model.layers.0"]
    SplitProcess --> Layer2["model.layers.1"]
    SplitProcess --> LayerDots["..."]
    SplitProcess --> LayerN["model.layers.N"]
    SplitProcess --> Norm["model.norm"]
    SplitProcess --> LMHead["lm_head"]
    
    subgraph "Inference Flow in AirLLMBaseModel"
        Input["Input Text"] --> LoadEmbed["load_layer(embed)"]
        LoadEmbed --> ProcessEmbed["Process Input"]
        ProcessEmbed --> UnloadEmbed["clean_memory()"]
        UnloadEmbed --> LoadLayer1["load_layer(layer.0)"]
        LoadLayer1 --> ProcessLayer1["Process Layer 1"]
        ProcessLayer1 --> UnloadLayer1["clean_memory()"]
        UnloadLayer1 --> LoadNextDots["..."]
        LoadNextDots --> LoadLMHead["load_layer(lm_head)"]
        LoadLMHead --> GenerateOutput["Generate Output"]
    end
```

Sources: [air_llm/airllm/airllm_base.py:108-113](), [air_llm/airllm/utils.py:115-130](), [air_llm/airllm/utils.py:188-339]()

The layer sharding process works as follows:
1. The model is split into individual layers (embedding, transformer blocks, normalization, and LM head) [air_llm/airllm/airllm_base.py:141-143]().
2. Each layer is saved as a separate file using the `ModelPersister` system [air_llm/airllm/utils.py:117-118]().
3. During inference, only the required layer is loaded into memory [air_llm/airllm/utils.py:115-116]().
4. After processing, the layer is unloaded and `clean_memory()` is called to free VRAM [air_llm/airllm/utils.py:75-82]().

### Compression Techniques

In addition to layer sharding, AirLLM supports model compression to further reduce memory requirements using `bitsandbytes` [air_llm/airllm/airllm_base.py:23-29]().

1. **4-bit Compression**: Uses `bnb.functional.quantize_nf4` [air_llm/airllm/utils.py:162]().
2. **8-bit Compression**: Uses `bnb.functional.quantize_blockwise` [air_llm/airllm/utils.py:169]().

#### Compression and Decompression Flow

```mermaid
graph TD
    OrigLayer["Original Layer (16-bit)"] --> CompressChoice{"compress_layer_state_dict"}
    CompressChoice -->|"4-bit"| Quantize4["bnb.functional.quantize_nf4"]
    CompressChoice -->|"8-bit"| Quantize8["bnb.functional.quantize_blockwise"]
    
    Quantize4 --> Save4["ModelPersister.persist_model"]
    Quantize8 --> Save8["ModelPersister.persist_model"]
    
    subgraph "Inference-time Decompression"
        CompLoad["load_layer"] --> DecompressChoice{"uncompress_layer_state_dict"}
        DecompressChoice -->|"4-bit"| Decompress4["bnb.functional.dequantize_nf4"]
        DecompressChoice -->|"8-bit"| Decompress8["bnb.functional.dequantize_blockwise"]
        
        Decompress4 --> UseLayer["Process in AirLLMBaseModel"]
        Decompress8 --> UseLayer
    end
```

Sources: [air_llm/airllm/utils.py:85-113](), [air_llm/airllm/utils.py:157-176]()

### Memory Cleanup and Profiling

AirLLM includes the `LayeredProfiler` to track memory usage and loading times [air_llm/airllm/profiler.py:5-31](). The `clean_memory` function is critical for maintaining a low footprint:

```python
def clean_memory():
    gc.collect()
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception as ex:
        pass
    torch.cuda.empty_cache()
```

Sources: [air_llm/airllm/utils.py:75-82]()

For more details, see [Memory Management](#5.1).

## Model Persistence

The `ModelPersister` system provides a unified interface for saving and loading model layers, with platform-specific implementations.

### ModelPersister Architecture

```mermaid
classDiagram
    class ModelPersister {
        <<interface>>
        +model_persist_exist()
        +persist_model()
        +load_model()
        +get_model_persister()
    }
    
    class SafetensorModelPersister {
        +persist_model()
        +load_model()
    }
    
    class MlxModelPersister {
        +persist_model()
        +load_model()
    }
    
    ModelPersister <|-- SafetensorModelPersister
    ModelPersister <|-- MlxModelPersister
```

Sources: [air_llm/airllm/persist/model_persister.py:5-30](), [air_llm/airllm/utils.py:25]()

AirLLM automatically selects the `MlxModelPersister` on macOS [air_llm/airllm/persist/model_persister.py:24-26]() and `SafetensorModelPersister` on other platforms [air_llm/airllm/persist/model_persister.py:28-29]().

For more details, see [Model Persistence](#5.2).

## Long Context Models

AirLLM supports models with long context windows, specifically the **Anima-7B-100K** model [anima_100k/README.md:1-5]().

### 100K Context Optimization

Processing 100K tokens typically requires massive VRAM (e.g., ~600GB for standard Llama2 attention weights) [anima_100k/README.md:41-45](). Anima 100K optimizes this through:

| Technique | Purpose |
|-----------|---------|
| **FlashAttention2** | Reduces attention memory from $O(seq\_len^2)$ to $O(seq\_len)$ [anima_100k/README.md:54-58](). |
| **XEntropy** | Saves memory by using in-place logit calculations [anima_100k/README.md:60](). |
| **Paged 8bit Adamw** | Reduces optimizer state memory by 4x during training [anima_100k/README.md:62](). |
| **Layer Sharding** | AirLLM's base architecture ensures weights don't exceed VRAM [air_llm/airllm/airllm_base.py:61-63](). |

### Usage for Long Context
To save memory during long context generation, users can enable `only_last_logit=True` and disable `use_cache` if OOM occurs [anima_100k/README.md:198-200]().

For more details, see [Long Context Models](#5.3).

Sources: [anima_100k/README.md:50-65](), [anima_100k/README.md:177-206]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)
- [air_llm/airllm/utils.py](air_llm/airllm/utils.py)
- [assets/oom.png](assets/oom.png)

</details>



## Purpose and Scope

This document details how AirLLM manages memory to run large language models (70B+ parameters) on hardware with limited GPU memory (as little as 4GB VRAM). Memory management is a critical component that enables the core functionality of AirLLM: making large models accessible on consumer hardware. This is achieved by moving inference from a "load-all" approach to a "layer-by-layer" streaming approach.

## Memory Management Overview

AirLLM employs several memory optimization techniques to reduce the GPU memory footprint during model inference:

1.  **Layer Sharding**: Splitting the model into individual layers that are loaded into memory only when needed.
2.  **Prefetching**: Overlapping I/O and computation by loading the next layer into CPU RAM while the GPU processes the current one.
3.  **Memory Cleanup**: Aggressively freeing memory and triggering garbage collection after each layer completes.
4.  **Quantization/Compression**: 4-bit and 8-bit quantization to further reduce memory requirements during storage and execution.

### Architecture Mapping: Code to Logic

The following diagram bridges the high-level memory management concepts to the specific code entities in the repository.

```mermaid
flowchart TD
    subgraph "Logic Space"
        L1["Layer Splitting"]
        L2["Layer Loading"]
        L3["Memory Reclamation"]
        L4["Asynchronous Prefetching"]
    end

    subgraph "Code Entity Space (air_llm/airllm/)"
        C1["utils.py: split_and_save_layers"]
        C2["airllm_base.py: AirLLMBaseModel.load_layer_to_cpu"]
        C3["utils.py: clean_memory"]
        C4["airllm_base.py: AirLLMBaseModel.forward"]
    end

    L1 --- C1
    L2 --- C2
    L3 --- C3
    L4 --- C4

    subgraph "Execution Flow"
        C1 -->|"Generates shards"| SHARDS[".safetensors files"]
        C4 -->|"Calls"| C2
        C4 -->|"Calls"| C3
    end
```
Sources: [air_llm/airllm/airllm_base.py:46-53](), [air_llm/airllm/utils.py:75-83](), [air_llm/airllm/utils.py:188-195]()

## Layer Splitting and Storage

Before inference begins, AirLLM splits a model into individual layer files. This is handled by `find_or_create_local_splitted_path` [air_llm/airllm/utils.py:341-348]().

### Layer Splitting Process

The splitting process involves:
1.  **Identification**: Locating layer boundaries using `layer_names_dict` [air_llm/airllm/airllm_base.py:49-53]().
2.  **Extraction**: Loading model shards and extracting specific layers using `split_and_save_layers` [air_llm/airllm/utils.py:188-210]().
3.  **Compression**: Optionally applying 4-bit or 8-bit quantization via `compress_layer_state_dict` [air_llm/airllm/utils.py:157-176]().
4.  **Persistence**: Saving layers to disk via `ModelPersister` [air_llm/airllm/utils.py:236-240]().

## Dynamic Layer Loading

During the `forward` pass, AirLLM executes a loop that cycles through the layers.

```mermaid
sequenceDiagram
    participant Model as AirLLMBaseModel
    participant Executor as ThreadPoolExecutor
    participant RAM as CPU RAM
    participant VRAM as GPU VRAM
    
    Model->>Executor: submit(load_layer_to_cpu, layer_0)
    loop For each layer i
        Model->>Executor: future.result()
        Executor->>RAM: Load layer i state_dict
        Model->>VRAM: set_module_tensor_to_device(layer i)
        Note over Model, VRAM: Execute layer computation
        Model->>VRAM: Move layer i to "meta" device
        Model->>Model: clean_memory()
        Model->>Executor: submit(load_layer_to_cpu, layer i+1)
    end
```
Sources: [air_llm/airllm/airllm_base.py:396-410](), [air_llm/airllm/airllm_base.py:592-605]()

### Memory Freeing Operations

The `clean_memory` function in `utils.py` is central to preventing OOM (Out of Memory) errors. It performs three key actions:
1.  **Python GC**: Calls `gc.collect()` to clear unreferenced objects [air_llm/airllm/utils.py:76]().
2.  **C-level Trimming**: Uses `ctypes` to call `malloc_trim(0)` on Linux, forcing the glibc allocator to release memory back to the OS [air_llm/airllm/utils.py:78]().
3.  **CUDA Cache**: Calls `torch.cuda.empty_cache()` to release unused VRAM [air_llm/airllm/utils.py:82]().

## Prefetching Mechanism

To minimize the I/O bottleneck of loading weights from disk for every layer, AirLLM uses a `ThreadPoolExecutor` [air_llm/airllm/airllm_base.py:447-450]().

*   **Asynchronous Loading**: While the GPU is busy computing layer $N$, a background thread loads layer $N+1$ from disk into CPU RAM [air_llm/airllm/airllm_base.py:592-595]().
*   **Pinned Memory**: When `prefetching` is enabled, the system can use `pin_memory()` to speed up the transfer from CPU to GPU [air_llm/airllm/airllm_base.py:293-295]().
*   **Stream Management**: On CUDA devices, a separate `torch.cuda.Stream` is created to handle these transfers without blocking the main compute stream [air_llm/airllm/airllm_base.py:157-160]().

## Compression and Dequantization

AirLLM supports `4bit` and `8bit` compression using the `bitsandbytes` library.

| Feature | 4-bit (NF4) | 8-bit |
| :--- | :--- | :--- |
| **Function** | `bnb.functional.quantize_nf4` | `bnb.functional.quantize_blockwise` |
| **Storage** | Weights + `QuantState` dict | Weights + `absmax` + `code` |
| **Dequantization** | `bnb.functional.dequantize_nf4` | `bnb.functional.dequantize_blockwise` |

Weights are dequantized back to `float16` immediately after loading if compression was used during the split phase [air_llm/airllm/utils.py:85-113](). Note that prefetching is currently disabled when compression is active to avoid excessive CPU/GPU overhead during the dequantization step [air_llm/airllm/airllm_base.py:152-154]().

Sources: [air_llm/airllm/utils.py:157-176](), [air_llm/airllm/utils.py:85-113]()

## Performance Profiling

The `LayeredProfiler` tracks the efficiency of memory operations. It can be initialized with `print_memory=True` to monitor VRAM in real-time [air_llm/airllm/profiler.py:6-9]().

Key metrics tracked include:
*   `load_safe_tensor`: Time spent reading from disk [air_llm/airllm/airllm_base.py:284]().
*   `compression_time`: Overhead of dequantization [air_llm/airllm/airllm_base.py:287]().
*   `min_free_mem`: The lowest observed free VRAM during execution [air_llm/airllm/profiler.py:21-22]().

Sources: [air_llm/airllm/profiler.py:5-31](), [air_llm/airllm/airllm_base.py:86-91]()

---

# Page: Model Persistence

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/persist/__init__.py](air_llm/airllm/persist/__init__.py)
- [air_llm/airllm/persist/mlx_model_persister.py](air_llm/airllm/persist/mlx_model_persister.py)
- [air_llm/airllm/persist/model_persister.py](air_llm/airllm/persist/model_persister.py)
- [air_llm/airllm/persist/safetensor_model_persister.py](air_llm/airllm/persist/safetensor_model_persister.py)

</details>



The AirLLM Model Persistence system provides mechanisms for efficiently saving and loading model layers to and from disk. This system is a critical component that enables AirLLM's layer sharding approach, where only the necessary layers are loaded into memory at any given time.

## Overview

The Model Persistence system in AirLLM is designed to:

1. Support platform-specific persistence formats (Safetensors for Linux/Windows, MLX for macOS).
2. Efficiently load model layers on demand.
3. Provide a consistent interface regardless of the underlying storage format.
4. Track which layers have been successfully persisted using marker files.

```mermaid
graph TD
    subgraph "AirLLM Layer Sharding System"
        LoadModel["AutoModel.from_pretrained()"] --> ModelDetector["Model Type Detection"]
        ModelDetector --> RequestLayer["Request Layer"]
        RequestLayer --> CheckCache{{"Layer in\nMemory Cache?"}}
        CheckCache -->|"Yes"| ReturnCached["Return Cached Layer"]
        CheckCache -->|"No"| LoadLayer["Load Layer from Disk"]
        LoadLayer --> ModelPersister["ModelPersister.load_model()"]
        ModelPersister --> ReturnLayer["Return Loaded Layer"]
    end
    
    subgraph "Model Persistence System"
        ModelPersister --> PlatformCheck{{"Platform Check"}}
        PlatformCheck -->|"macOS"| MlxPersister["MlxModelPersister"]
        PlatformCheck -->|"Other"| SafetensorPersister["SafetensorModelPersister"]
        
        MlxPersister --> LoadMlx["mx.load()"]
        MlxPersister --> SaveMlx["np.savez()"]
        
        SafetensorPersister --> LoadSafetensor["load_file()"]
        SafetensorPersister --> SaveSafetensor["save_file()"]
    end
```

Sources: [air_llm/airllm/persist/model_persister.py:6-39](), [air_llm/airllm/persist/mlx_model_persister.py:96-96](), [air_llm/airllm/persist/safetensor_model_persister.py:37-37]()

## ModelPersister Interface

The persistence system is built around the `ModelPersister` base class, which defines a common interface for all persistence implementations. The system uses a singleton-like pattern via `get_model_persister()` to provide the correct implementation for the current environment.

```mermaid
classDiagram
    class ModelPersister {
        +get_model_persister() classmethod
        +model_persist_exist(layer_name, saving_path)
        +persist_model(state_dict, layer_name, path)
        +load_model(layer_name, path)
    }
    
    ModelPersister <|-- SafetensorModelPersister
    ModelPersister <|-- MlxModelPersister
    
    class SafetensorModelPersister {
        +model_persist_exist(layer_name, saving_path)
        +persist_model(state_dict, layer_name, path)
        +load_model(layer_name, path)
    }
    
    class MlxModelPersister {
        +model_persist_exist(layer_name, saving_path)
        +persist_model(state_dict, layer_name, path)
        +load_model(layer_name, path)
        +map_torch_to_mlx(model) static
    }
```

The interface consists of three key methods:

1.  **`model_persist_exist`**: Checks if a model layer already exists in the persistence store by verifying both the weight file and a `.done` marker file. [air_llm/airllm/persist/safetensor_model_persister.py:20-25](), [air_llm/airllm/persist/mlx_model_persister.py:66-75]()
2.  **`persist_model`**: Saves a model layer to disk and creates a `.done` marker file upon completion. [air_llm/airllm/persist/safetensor_model_persister.py:27-34](), [air_llm/airllm/persist/mlx_model_persister.py:77-89]()
3.  **`load_model`**: Loads a model layer from disk into the appropriate format for the platform's backend. [air_llm/airllm/persist/safetensor_model_persister.py:36-38](), [air_llm/airllm/persist/mlx_model_persister.py:91-110]()

Sources: [air_llm/airllm/persist/model_persister.py:6-39]()

## Platform-Specific Implementations

### SafetensorModelPersister

Used on non-macOS platforms (Linux, Windows), this implementation leverages the `safetensors` library for high-performance weight storage.

*   **Format**: `.safetensors` [air_llm/airllm/persist/safetensor_model_persister.py:22-22]()
*   **Marker**: `.safetensors.done` [air_llm/airllm/persist/safetensor_model_persister.py:23-23]()
*   **Device**: Loads weights directly to `cpu` before they are moved to GPU by the inference engine. [air_llm/airllm/persist/safetensor_model_persister.py:37-37]()

Sources: [air_llm/airllm/persist/safetensor_model_persister.py:11-38]()

### MlxModelPersister

Used on macOS devices with Apple Silicon, this implementation handles the specific requirements of the MLX framework.

*   **Format**: `.mlx.npz` (NumPy compressed) [air_llm/airllm/persist/mlx_model_persister.py:70-70]()
*   **Marker**: `.mlx.done` [air_llm/airllm/persist/mlx_model_persister.py:71-71]()
*   **Weight Conversion**: Converts PyTorch tensors to `float16` NumPy arrays before saving. [air_llm/airllm/persist/mlx_model_persister.py:79-79]()
*   **Tree Unflattening**: Uses `mlx.utils.tree_unflatten` to restore the hierarchical state dict structure after loading. [air_llm/airllm/persist/mlx_model_persister.py:102-102]()

Sources: [air_llm/airllm/persist/mlx_model_persister.py:57-113]()

## Format Conversion for macOS

The `MlxModelPersister` includes a critical transformation step in `map_torch_to_mlx` to bridge the naming conventions between standard HuggingFace/PyTorch models and the MLX Llama implementation.

| PyTorch/HF Name Pattern | MLX Target Name | File:Line |
|-------------------------|-----------------|-----------|
| `model.` (prefix)       | (removed)       | [air_llm/airllm/persist/mlx_model_persister.py:20-20]() |
| `mlp`                   | `feed_forward`  | [air_llm/airllm/persist/mlx_model_persister.py:23-23]() |
| `down_proj`             | `w2`            | [air_llm/airllm/persist/mlx_model_persister.py:26-26]() |
| `up_proj`               | `w3`            | [air_llm/airllm/persist/mlx_model_persister.py:27-27]() |
| `gate_proj`             | `w1`            | [air_llm/airllm/persist/mlx_model_persister.py:28-28]() |
| `input_layernorm`       | `attention_norm`| [air_llm/airllm/persist/mlx_model_persister.py:31-33]() |
| `post_attention_layernorm`| `ffn_norm`    | [air_llm/airllm/persist/mlx_model_persister.py:34-36]() |
| `lm_head`               | `output`        | [air_llm/airllm/persist/mlx_model_persister.py:39-39]() |
| `embed_tokens`          | `tok_embeddings`| [air_llm/airllm/persist/mlx_model_persister.py:42-42]() |
| `self_attn`             | `attention`     | [air_llm/airllm/persist/mlx_model_persister.py:45-45]() |
| `q_proj`                | `wq`            | [air_llm/airllm/persist/mlx_model_persister.py:46-46]() |
| `k_proj`                | `wk`            | [air_llm/airllm/persist/mlx_model_persister.py:47-47]() |
| `v_proj`                | `wv`            | [air_llm/airllm/persist/mlx_model_persister.py:48-48]() |
| `o_proj`                | `wo`            | [air_llm/airllm/persist/mlx_model_persister.py:49-49]() |

Sources: [air_llm/airllm/persist/mlx_model_persister.py:16-55]()

## Persistence Workflow

The persistence system uses a "marker file" strategy to ensure that interrupted save operations do not result in corrupted models being loaded later.

```mermaid
graph LR
    subgraph "Persistence Cycle"
        StateDict["state_dict"] --> Save["persist_model()"]
        Save --> Disk["Write .safetensors / .mlx.npz"]
        Disk --> Done["Create .done marker"]
    end
    
    subgraph "Loading Cycle"
        Check["model_persist_exist()"] --> VerifyBoth{"Both Weight + .done exist?"}
        VerifyBoth -->|"No"| Recompute["Trigger Model Compression/Save"]
        VerifyBoth -->|"Yes"| Load["load_model()"]
    end
```

Sources: [air_llm/airllm/persist/safetensor_model_persister.py:20-34](), [air_llm/airllm/persist/mlx_model_persister.py:66-89]()

## Automated Persister Selection

AirLLM automatically selects the appropriate persister implementation based on the platform at runtime via the `ModelPersister.get_model_persister()` factory method.

```mermaid
flowchart TD
    Start["ModelPersister.get_model_persister()"] --> Platform{"sys.platform"}
    Platform -->|"darwin"| Mac["MlxModelPersister"]
    Platform -->|"other"| Standard["SafetensorModelPersister"]
    Mac --> Singleton["Cache in global model_persister"]
    Standard --> Singleton
    Singleton --> Return["Return Persister Instance"]
```

Sources: [air_llm/airllm/persist/model_persister.py:10-30]()

---

# Page: Long Context Models

# Long Context Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anima_100k/120_topics_en.jsonl](anima_100k/120_topics_en.jsonl)
- [anima_100k/README.md](anima_100k/README.md)
- [anima_100k/gen_longchat_lines_retrieval_eval_dataset.ipynb](anima_100k/gen_longchat_lines_retrieval_eval_dataset.ipynb)
- [anima_100k/gen_longchat_topics_retrieval_eval_dataset_extended.ipynb](anima_100k/gen_longchat_topics_retrieval_eval_dataset_extended.ipynb)
- [anima_100k/longer_training.py](anima_100k/longer_training.py)
- [anima_100k/modeling_flash_llama.py](anima_100k/modeling_flash_llama.py)
- [anima_100k/run_longer_training.sh](anima_100k/run_longer_training.sh)
- [assets/wechat_group.png](assets/wechat_group.png)
- [assets/wechat_pub_account.jpg](assets/wechat_pub_account.jpg)

</details>



## Purpose and Scope

This document details the implementation and optimization techniques for handling long context windows (up to 100K tokens) within the AirLLM ecosystem, specifically focusing on the **Anima-7B-100K** model. It explains how memory constraints of the Transformer architecture are overcome using kernel-level optimizations and specialized training data.

For information about general memory optimization techniques, see [5.1 Memory Management]().
For details on model persistence, see [5.2 Model Persistence]().

## The Challenge of Long Context Windows

Standard Large Language Models (LLMs) typically handle 2K-4K tokens because memory consumption for self-attention scales quadratically ($O(n^2)$) with sequence length [anima_100k/README.md:32-35](). For a 100K context window, a single line of standard PyTorch attention code (e.g., `torch.matmul(query_states, key_states.transpose(2, 3))`) would require approximately **596GB of VRAM** for a single batch [anima_100k/README.md:36-45]().

Sources: [anima_100k/README.md:32-45]()

## Memory Optimization for Long Context

AirLLM and the Anima-100K model utilize a suite of "tech and tricks" to reduce this footprint.

### 1. Flash Attention 2

Flash Attention 2 uses CUDA kernels to compute attention in blocks, reducing memory complexity from $O(seq\_len^2)$ to $O(seq\_len \times block\_size)$ [anima_100k/README.md:54-55](). This reduces the 596GB requirement to approximately **782MB** [anima_100k/README.md:56-59]().

The implementation in `modeling_flash_llama.py` integrates these kernels directly into the Llama architecture:
- `flash_attn_func`: Main interface for block-wise attention [anima_100k/modeling_flash_llama.py:38-43]().
- `unpad_input` / `pad_input`: Handles variable length sequences efficiently [anima_100k/modeling_flash_llama.py:44]().

### 2. XEntropy and Paged Optimizers

- **XEntropy**: A specialized kernel that performs memory allocation for cross-entropy loss calculation in-place, saving memory proportional to $seq\_len \times vocab\_size$ [anima_100k/README.md:60-61]().
- **Paged 8-bit Adamw**: Uses 8-bit block-wise quantization via `bitsandbytes` to reduce optimizer state memory (Momentum, etc.) from 32-bit to 8-bit [anima_100k/README.md:62-63]().

### 3. LoRA (Low-Rank Adaptation)

LoRA is used to avoid updating all parameters, instead training sparse matrices to represent weight updates [anima_100k/README.md:64-65](). In the training script `longer_training.py`, this is implemented using `get_peft_model` and `LoraConfig` [anima_100k/longer_training.py:34-40]().

Sources: [anima_100k/README.md:50-65](), [anima_100k/modeling_flash_llama.py:37-67](), [anima_100k/longer_training.py:34-40]()

## Anima-100K: Implementation Details

The Anima-100K model is a fine-tuned version of Llama-2 optimized for 100K inputs.

### Data Flow and Architecture

The model uses `FlashRotaryEmbedding` to handle position encodings at extreme scales and `LlamaAttention` modified to call Flash Attention kernels.

**Architecture and Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Input Space"
        P["Prompt (up to 100K tokens)"]
    end

    subgraph "Code Entity Space (modeling_flash_llama.py)"
        Model["LlamaForCausalLM"]
        Layer["LlamaDecoderLayer"]
        Attn["LlamaAttention"]
        Rotary["FlashRotaryEmbedding"]
        Kernel["flash_attn_func (CUDA)"]
        
        Model -- "calls" --> Layer
        Layer -- "contains" --> Attn
        Attn -- "applies" --> Rotary
        Attn -- "executes" --> Kernel
    end

    P --> Model
    Rotary -- "scales" --> Attn
    Kernel -- "returns" --> Attn
```
Sources: [anima_100k/modeling_flash_llama.py:100-116](), [anima_100k/modeling_flash_llama.py:267-280](), [anima_100k/modeling_flash_llama.py:392-412]()

### Training Long Context Models

Training is performed using `longer_training.py`, which leverages `transformers.Seq2SeqTrainer` [anima_100k/longer_training.py:26](). 

**Key Training Parameters in `run_longer_training.sh`:**
| Parameter | Value | Description |
| :--- | :--- | :--- |
| `--source_max_len` | 92000 | Max input length [anima_100k/run_longer_training.sh:27]() |
| `--target_max_len` | 1024 | Max output length [anima_100k/run_longer_training.sh:28]() |
| `--optim` | `paged_adamw_8bit` | Memory-efficient optimizer [anima_100k/run_longer_training.sh:36]() |
| `--bf16` | True | Brain Floating Point 16 for stability [anima_100k/run_longer_training.sh:35]() |

Sources: [anima_100k/longer_training.py:165-212](), [anima_100k/run_longer_training.sh:20-41]()

## Evaluation and Use Cases

Standard benchmarks do not cover 100K windows, so Anima-100K uses specialized retrieval tasks.

### Evaluation Tasks
1. **Topic Retrieval**: Identifying a specific topic from a list of 158 conversations [anima_100k/README.md:91-95]().
2. **Number Retrieval**: Finding a value associated with a specific key in a long record of KV pairs [anima_100k/README.md:110-112]().
3. **Narrative QA**: Answering questions about an entire book (e.g., "8 Million Ways to Die") [anima_100k/README.md:128-130]().

### Performance Comparison
| Model | Topic Retrieval Accuracy | Number Retrieval Accuracy | Narrative QA F1 |
| :--- | :--- | :--- | :--- |
| Claude2 | 0.9 | 0.85 | 0.6187 |
| Anima 100K | 0.5 | 0.45 | 0.4919 |
| Llama2 32K | 0.15 | 0.2 | 0.3833 |

Sources: [anima_100k/README.md:99-104](), [anima_100k/README.md:118-123](), [anima_100k/README.md:138-143]()

## Integration with AirLLM Core

The long context extensions work alongside AirLLM's `AutoModel` to manage layer-by-layer inference.

**System Integration Diagram**
```mermaid
sequenceDiagram
    participant U as User Script
    participant A as AirLLM.AutoModel
    participant L as LlamaDecoderLayer
    participant F as FlashAttention (CUDA)

    U->>A: model.generate(long_prompt)
    loop For each layer
        A->>L: load_layer_to_gpu()
        L->>F: compute_attention(q, k, v)
        F-->>L: attention_output
        A->>L: offload_layer_from_gpu()
    end
    A-->>U: generated_tokens
```
Sources: [anima_100k/README.md:183-201](), [anima_100k/modeling_flash_llama.py:267-280]()

## Usage Example

To run inference on the Anima-100K model, use `AutoModelForCausalLM` with `trust_remote_code=True` to load the specialized Flash Attention implementation.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

base_model = "lyogavin/Anima-7B-100K"
tokenizer = AutoTokenizer.from_pretrained(base_model)
model = AutoModelForCausalLM.from_pretrained(
            base_model,
            torch_dtype=torch.float16,
            trust_remote_code=True,
            device_map="auto", 
        )

# Memory optimization flags
generate_ids = model.generate(
    **inputs, 
    max_new_tokens=30,
    only_last_logit=True, # Saves memory by only computing final logit
    use_cache=False,      # Saves memory by disabling KV cache if OOM occurs
)
```
Sources: [anima_100k/README.md:177-206]()

---

# Page: Examples & Use Cases

# Examples & Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/examples/run_all_types_of_models.ipynb](air_llm/examples/run_all_types_of_models.ipynb)
- [air_llm/examples/run_llama3.1_405B.ipynb](air_llm/examples/run_llama3.1_405B.ipynb)
- [examples/inferrence.ipynb](examples/inferrence.ipynb)

</details>



This document provides practical examples and use cases for AirLLM, demonstrating how to utilize its capabilities for running large language models on hardware with limited resources. For information about the core architecture and memory optimization techniques, see [AirLLM Core System](#2).

## Overview of Example Types

AirLLM is designed to enable inference with large language models (LLMs) on consumer-grade hardware by implementing layer-wise sharding and other memory optimization techniques. The examples in this document demonstrate how to:

1. Set up and run basic inference with large models
2. Utilize platform-specific optimizations (particularly for macOS)
3. Work with different model architectures
4. Customize generation parameters for specific use cases

```mermaid
flowchart LR
    User([User Need]) --> A["Basic Usage<br>Examples"]
    User --> B["Platform-Specific<br>Examples"]
    User --> C["Model-Specific<br>Examples"]
    User --> D["Advanced<br>Use Cases"]
    
    A --> AA["Installation & Import"]
    A --> AB["Loading Models"]
    A --> AC["Basic Inference"]
    
    B --> BA["macOS with MLX"]
    B --> BB["Standard PyTorch"]
    
    C --> CA["Llama Models"]
    C --> CB["ChatGLM Models"]
    C --> CC["QWen Models"]
    C --> CD["Other Architectures"]
    
    D --> DA["Memory Optimization"]
    D --> DB["Long Context Handling"]
    D --> DC["Fine-tuning"]
```

Sources: [examples/inferrence.ipynb:1-10](), [air_llm/examples/run_llama3.1_405B.ipynb:9-14]()

## Basic Usage Examples

For details, see [Basic Usage](#6.1).

### Installation and Setup

To get started with AirLLM, ensure your environment has the necessary dependencies. For Llama 3.1 models, `transformers >= 4.43.0` is required [air_llm/examples/run_llama3.1_405B.ipynb:10-13]().

```bash
pip install airllm
```

Then import the main interface class:

```python
from airllm import AutoModel
```

The `AutoModel` class provides a unified interface for loading and working with various LLM architectures, automatically detecting the appropriate implementation based on the model name.

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:23-23](), [examples/inferrence.ipynb:1-50]()

### Loading Models

AirLLM simplifies loading large language models by using the `from_pretrained` method. It can load massive models like Llama 3.1 405B even on limited hardware by utilizing 4-bit quantized versions [air_llm/examples/run_llama3.1_405B.ipynb:27-27]():

```python
# Load a model by providing its Hugging Face model ID
model = AutoModel.from_pretrained("unsloth/Meta-Llama-3.1-405B-Instruct-bnb-4bit")
```

The system will automatically handle layer sharding and memory management.

### Tokenizing and Generation

Before generating text, you need to tokenize your input and then call the `generate` method. For standard PyTorch environments, you typically move input IDs to the GPU [air_llm/examples/run_llama3.1_405B.ipynb:40-44]().

```python
input_text = ['What is the capital of United States?']
input_tokens = model.tokenizer(input_text, return_tensors="pt", padding=False)

generation_output = model.generate(
    input_tokens['input_ids'].cuda(), 
    max_new_tokens=10,
    use_cache=True,
    return_dict_in_generate=True)

output = model.tokenizer.decode(generation_output.sequences[0])
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:33-48]()

## Dataset Preparation

AirLLM supports fine-tuning and evaluation workflows that require specific data formatting. For details on how to format data for training (e.g., for DPO or SFT), see [Dataset Preparation](#6.2).

## Platform-Specific Examples

```mermaid
flowchart TD
    User([User]) --> CheckPlatform{"Detect Platform"}
    CheckPlatform -->|"macOS / Apple Silicon"| ApplePath["Use MLX Backend"]
    CheckPlatform -->|"Other (Linux/Windows)"| PyTorchPath["Use PyTorch Backend"]
    
    ApplePath --> MLXModel["AirLLMLlamaMlx"]
    PyTorchPath --> ModelDetection["Model Type Detection"]
    
    ModelDetection --> Llama["AirLLMLlama2"]
    ModelDetection --> ChatGLM["AirLLMChatGLM"]
    ModelDetection --> QWen["AirLLMQWen"]
    ModelDetection --> Others["Other Model Types"]
    
    MLXModel --> AppleGen["MLX-optimized Generation"]
    Llama --> PyTorchGen["PyTorch Generation"]
    ChatGLM --> PyTorchGen
    QWen --> PyTorchGen
    Others --> PyTorchGen
```

### macOS with MLX Backend

AirLLM automatically detects macOS platforms and uses the MLX backend optimized for Apple Silicon. On macOS, tokenizers return NumPy arrays, and inputs are wrapped in `mx.array` [air_llm/examples/run_on_macos.ipynb:1247-1255]().

### Standard PyTorch Backend

On Linux and Windows platforms, AirLLM uses PyTorch as the backend. This supports a wide variety of models including Llama 2, Llama 3, and specialized architectures like ChatGLM or QWen [air_llm/examples/run_all_types_of_models.ipynb:1-100]().

Sources: [air_llm/examples/run_on_macos.ipynb:11-18](), [air_llm/examples/run_llama3.1_405B.ipynb:41-41]()

## Model-Specific Examples

AirLLM supports various model architectures, each with its own implementation and optimization strategies.

```mermaid
flowchart TD
    AutoModel["AutoModel.from_pretrained()"] --> ModelDetector["ModelTypeDetection"]
    
    ModelDetector -->|"llama in model_name"| LlamaModel["AirLLMLlama2"]
    ModelDetector -->|"chatglm in model_name"| ChatGLMModel["AirLLMChatGLM"]
    ModelDetector -->|"qwen in model_name"| QWenModel["AirLLMQWen/QWen2"]
    ModelDetector -->|"baichuan in model_name"| BaichuanModel["AirLLMBaichuan"]
    ModelDetector -->|"mistral in model_name"| MistralModel["AirLLMMistral"]
    ModelDetector -->|"mixtral in model_name"| MixtralModel["AirLLMMixtral"]
    ModelDetector -->|"internlm in model_name"| InternLMModel["AirLLMInternLM"]
    
    LlamaModel --> ModelUsage["Model Inference & Generation"]
    ChatGLMModel --> ModelUsage
    QWenModel --> ModelUsage
```

### Llama 3.1 405B
The most prominent use case for AirLLM is running the 405B parameter Llama 3.1 model on hardware that typically couldn't fit the weights in VRAM. By using `AutoModel.from_pretrained`, the sharding is handled transparently [air_llm/examples/run_llama3.1_405B.ipynb:27-27]().

## Performance Considerations

| Factor | Impact | Optimization |
|--------|--------|-------------|
| Model Size | Larger models (e.g. 405B) require more disk I/O for sharding | Use SSDs for faster layer swapping |
| Quantization | 4-bit models significantly reduce VRAM requirements | Use `bnb-4bit` variants where available [air_llm/examples/run_llama3.1_405B.ipynb:27-27]() |
| Context Length | Memory usage scales with KV cache | Adjust `MAX_LENGTH` to fit hardware [air_llm/examples/run_llama3.1_405B.ipynb:25-25]() |

## Conclusion

AirLLM enables running large language models on consumer hardware by implementing efficient memory management techniques. The examples provided demonstrate how to leverage these capabilities for various use cases, from basic text generation to running the world's largest open-source models.

For more information on the underlying architecture, see [AirLLM Core System](#2) and [Layer Sharding](#2.2).

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/LICENSE](air_llm/LICENSE)
- [air_llm/examples/run_llama3.1_405B.ipynb](air_llm/examples/run_llama3.1_405B.ipynb)
- [air_llm/inference_example.py](air_llm/inference_example.py)
- [air_llm/tests/test_notebooks/test_sealllm.ipynb](air_llm/tests/test_notebooks/test_sealllm.ipynb)
- [examples/inferrence.ipynb](examples/inferrence.ipynb)

</details>



This page explains the fundamental usage patterns for AirLLM, a system that enables running large language models (up to 405B parameters) on computers with limited GPU memory. It covers how to initialize models, process inputs, and generate text using AirLLM's memory-optimized architecture.

## Installation

Before using AirLLM, ensure your environment meets the dependency requirements. For newer models like Llama 3.1, a recent version of the `transformers` library is required.

```bash
pip install airllm
# For Llama 3.1 support, upgrade transformers
pip install transformers>=4.43.3
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:10-13](), [examples/inferrence.ipynb:22-60]()

## Basic Model Initialization

AirLLM's primary interface is through the `AutoModel` class, which automatically detects the model architecture and initializes the appropriate implementation. It supports loading from Hugging Face or local paths.

```python
from airllm import AutoModel

# Initialize a massive model (e.g., Llama 3.1 405B)
model = AutoModel.from_pretrained("unsloth/Meta-Llama-3.1-405B-Instruct-bnb-4bit")

# Or initialize a standard Llama 2 model
# from airllm import AirLLMLlama2
# model = AirLLMLlama2("garage-bAInd/Platypus2-70B-instruct")
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:23-27](), [air_llm/inference_example.py:1-5]()

## Basic Model Inference Flow

The following diagram illustrates the data flow from raw text input to generated output using the `AutoModel` and its internal components.

```mermaid
flowchart TD
    subgraph "Input Preparation"
        A["input_text (List[str])"] --> B["model.tokenizer"]
        B --> C["input_tokens (Dict)"]
    end
    
    subgraph "AirLLM Core Execution"
        C --> D["model.generate()"]
        D --> E["Layer-wise Inference"]
        E --> F["generation_output (Object)"]
    end
    
    subgraph "Output Handling"
        F --> G["model.tokenizer.decode()"]
        G --> H["Generated String"]
    end
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:29-48](), [air_llm/inference_example.py:10-30]()

## Text Generation Example

After initializing the model, you can tokenize input text and generate responses. Note that for large models, the input tensor should be moved to the GPU using `.cuda()`.

```python
MAX_LENGTH = 128
input_text = ['What is the capital of United States?']

# Tokenize input
input_tokens = model.tokenizer(input_text,
    return_tensors="pt", 
    return_attention_mask=False, 
    truncation=True, 
    max_length=MAX_LENGTH, 
    padding=False)

# Generate text
generation_output = model.generate(
    input_tokens['input_ids'].cuda(), 
    max_new_tokens=10,
    use_cache=True,
    return_dict_in_generate=True)

# Decode output
output = model.tokenizer.decode(generation_output.sequences[0])
print(output)
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:25-48](), [air_llm/inference_example.py:3-30]()

## Model Architecture Mapping

AirLLM maps Hugging Face model types to specific optimized classes. The `AutoModel` serves as a factory for these implementations.

```mermaid
graph TD
    User["User Code"] --> AM["AutoModel.from_pretrained()"]
    
    subgraph "Implementation Classes"
        AM --> L2["AirLLMLlama2"]
        AM --> L3["AirLLMLlama3 (via AutoModel)"]
        AM --> MX["AirLLMLlamaMlx (macOS)"]
    end
    
    subgraph "Execution Logic"
        L2 --> GEN["generate()"]
        L3 --> GEN
        MX --> GEN
    end

    style AM fill:#f9f9f9,stroke:#333
    style L2 fill:#f9f9f9,stroke:#333
    style L3 fill:#f9f9f9,stroke:#333
    style MX fill:#f9f9f9,stroke:#333
```

Sources: [air_llm/inference_example.py:1-5](), [air_llm/examples/run_llama3.1_405B.ipynb:23-27]()

## Platform-Specific Usage

### macOS / Apple Silicon
On macOS, AirLLM leverages the MLX backend. While the `AutoModel` interface remains the same, the underlying execution utilizes Apple's unified memory architecture efficiently.

### GPU Requirements
For Linux/Windows environments, `bitsandbytes` and `accelerate` are critical dependencies for handling the quantized weights and device placement.

Sources: [examples/inferrence.ipynb:36-45](), [air_llm/tests/test_notebooks/test_sealllm.ipynb:7-18]()

## Common Configuration Parameters

When using the `model.tokenizer` or `model.generate` methods, several parameters are standard:

| Parameter | Context | Purpose |
|-----------|---------|---------|
| `max_length` | Tokenizer | Constraints the input sequence length |
| `padding` | Tokenizer | Whether to pad sequences (often `False` for AirLLM) |
| `max_new_tokens` | Generate | Number of tokens to generate beyond input |
| `use_cache` | Generate | Enables KV caching for faster sequential generation |
| `return_dict_in_generate` | Generate | Returns a structured object instead of a raw tensor |

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:33-44](), [air_llm/inference_example.py:15-26]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anima_100k/120_topics_en.jsonl](anima_100k/120_topics_en.jsonl)
- [data/gpt4_translate_vicuna_eval_set.ipynb](data/gpt4_translate_vicuna_eval_set.ipynb)
- [data/translated_vicuna_eval_set.json](data/translated_vicuna_eval_set.json)
- [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb](eval/elo_tournanment_all_models_on_translated_vicuna.ipynb)
- [scripts/test_cn_dataset_lenghts.py](scripts/test_cn_dataset_lenghts.py)
- [training/qlora.py](training/qlora.py)

</details>



## Purpose and Scope

This document explains how to prepare datasets for training and evaluating models within the AirLLM framework. Dataset preparation is critical for both fine-tuning models (using QLoRA or DPO) and evaluating their performance, particularly for long-context understanding, multilingual capabilities, and general instruction following.

## Dataset Types Overview

```mermaid
graph TD
    subgraph "Dataset Types"
        eval["Evaluation Datasets"]
        train["Training Datasets"]
        
        eval --> genqa["General QA Evaluation\n(Vicuna Benchmark)"]
        eval --> longctx["Long Context Evaluation"]
        eval --> multiling["Multilingual Evaluation"]
        
        longctx --> topic["Topic Retrieval Datasets"]
        longctx --> line["Line Retrieval Datasets"]
        
        train --> sft["Supervised Fine-Tuning\n(Instruction-Response)"]
        train --> dpo["Direct Preference Optimization\n(Preference Pairs)"]
    end
    
    subgraph "Generation & Processing"
        topicgen["gen_longchat_topics_retrieval\n_eval_dataset_extended.ipynb"]
        linegen["gen_longchat_lines_retrieval\n_eval_dataset.ipynb"]
        transgen["gpt4_translate_vicuna\n_eval_set.ipynb"]
        length_test["test_cn_dataset_lenghts.py"]
    end
    
    topicgen --> topic
    linegen --> line
    transgen --> multiling
    length_test --> sft
    
    topic --> eval_task["Evaluate Long-term\nMemory Capabilities"]
    line --> eval_task
    genqa --> model_perf["Assess General\nModel Performance"]
    multiling --> lang_perf["Evaluate Multilingual\nCapabilities"]
```

Sources:
- [data/gpt4_translate_vicuna_eval_set.ipynb]()
- [scripts/test_cn_dataset_lenghts.py]()
- [training/qlora.py]()

## General QA Evaluation Datasets

The Vicuna benchmark is the primary tool for general QA evaluation in AirLLM. It contains diverse questions across multiple categories to test the breadth of model knowledge and reasoning.

| Category | Description | Example Count |
|----------|-------------|---------------|
| Generic | General knowledge questions | 10 |
| Knowledge | In-depth knowledge questions | 10 |
| Roleplay | Creative scenarios | 10 |
| Common-sense | Intuitive reasoning questions | 10 |
| Fermi | Estimation problems | 10 |
| Counterfactual | "What if" scenarios | 10 |
| Coding | Programming problems | 7 |
| Math | Mathematical questions | 3 |
| Writing | Content creation tasks | 10 |

### Dataset Format

The Vicuna evaluation dataset is structured as a JSON array where each element contains metadata and the question text:

```json
{
  "question_id": 1,
  "text": "How can I improve my time management skills?",
  "category": "generic"
}
```

Sources:
- [data/gpt4_translate_vicuna_eval_set.ipynb:10-89]()

## Training Dataset Preparation (QLoRA)

For Supervised Fine-Tuning (SFT) using QLoRA, datasets are typically loaded via the `datasets` library. The `training/qlora.py` script handles data ingestion and formatting.

### Data Flow for Training

```mermaid
flowchart TD
    A["load_dataset()"] --> B["DataModule Class"]
    B --> C["Tokenization & Padding"]
    C --> D["DataCollatorForCausalLM"]
    D --> E["Trainer.train()"]

    subgraph "Source Format (Alpaca Template)"
        F["### Instruction:\n{instruction}\n\n### Input:\n{input}\n\n### Response: "]
    end
    F -.-> B
```

### Key Configuration Parameters
In `training/qlora.py`, the `DataArguments` class defines how datasets are handled:
* `dataset`: Specifies the dataset name (e.g., 'alpaca') [training/qlora.py:102-105]().
* `source_max_len`: Maximum length for the input sequence [training/qlora.py:94-97]().
* `target_max_len`: Maximum length for the generated response [training/qlora.py:98-101]().
* `dataset_format`: Supports formats like `alpaca`, `chip2`, `self-instruct`, or `hh-rlhf` [training/qlora.py:106-109]().

Sources:
- [training/qlora.py:65-110]()
- [scripts/test_cn_dataset_lenghts.py:12-14]()

## Multilingual Evaluation Dataset Preparation

AirLLM supports multilingual evaluation by translating standard benchmarks. The repository includes a pipeline to translate the Vicuna set into Chinese using GPT-4.

### Implementation Details

The translation is performed using the `run_gpt4_backoff` function [data/gpt4_translate_vicuna_eval_set.ipynb:171-173](), which implements exponential backoff to handle API rate limits. The resulting dataset `translated_vicuna_eval_set.json` includes both the original English and the Chinese translation.

```json
{
  "question_id": 1,
  "text": "How can I improve my time management skills?",
  "category": "generic",
  "translation": "如何提高我的时间管理技能？"
}
```

Sources:
- [data/gpt4_translate_vicuna_eval_set.ipynb:130-173]()
- [data/translated_vicuna_eval_set.json:1]()

## Long Context Evaluation Datasets

AirLLM uses specialized datasets to evaluate model performance on contexts up to 100k tokens.

### Topic Retrieval Dataset Preparation

This dataset tests if a model can identify a specific topic discussed within a massive conversation history.

1. **Context Construction**: Multiple conversation records are concatenated between markers `[[[` and `]]]`.
2. **Instruction**: The prompt explicitly asks the model to memorize topics and recall a specific one (e.g., the 17th topic).
3. **Data Record**: Each entry includes the USER and ASSISTANT dialogue blocks [anima_100k/120_topics_en.jsonl:1]().

### Line Retrieval Dataset Preparation

This dataset tests precise information retrieval from thousands of lines of noise.
* **Format**: Each line contains a unique identifier and a `REGISTER_CONTENT` numerical value.
* **Task**: The model is asked to retrieve the number associated with a specific line index.

Sources:
- [anima_100k/120_topics_en.jsonl:1]()
- [data/gpt4_translate_vicuna_eval_set.ipynb]()

## Evaluation Pipeline (Elo Tournament)

Once datasets are prepared and models are run, the results are processed in an Elo-style tournament to rank model performance.

```mermaid
flowchart LR
    A["Model Responses (.pickle)"] --> B["extract_answer functions"]
    B --> C["GPT-4 Evaluation"]
    C --> D["parse_score()"]
    D --> E["Elo Ranking"]

    subgraph "Entity Mapping"
        A1["anima_df"]
        A2["belle_df"]
        A3["chatgpt_df"]
    end
    A1 & A2 & A3 --> A
```

The `eval/elo_tournanment_all_models_on_translated_vicuna.ipynb` script loads model responses stored in `.pickle` files (e.g., `anima_translated_vicuna_eval_dataset_responses.pickle`) [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb:23-33]() and uses `parse_score` [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb:221-235]() to extract numerical ratings from GPT-4 reviews.

Sources:
- [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb:23-101]()
- [eval/elo_tournanment_all_models_on_translated_vicuna.ipynb:221-235]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/auto_model.py](air_llm/airllm/auto_model.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)
- [air_llm/airllm/utils.py](air_llm/airllm/utils.py)
- [anima_100k/README.md](anima_100k/README.md)
- [assets/bloome.png](assets/bloome.png)
- [assets/wechat_group.png](assets/wechat_group.png)
- [assets/wechat_pub_account.jpg](assets/wechat_pub_account.jpg)
- [rlhf/README.md](rlhf/README.md)

</details>



This glossary provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the AirLLM project. It serves as a reference for engineers to understand the underlying implementation of memory-efficient LLM inference.

## Core Concepts

### Layer Sharding
The fundamental technique used by AirLLM to run massive models (like Llama 3.1 405B) on consumer hardware (e.g., 8GB VRAM). Instead of loading the entire model into GPU memory, AirLLM decomposes the model into individual layers and saves them as separate shards on disk. During inference, layers are loaded, executed, and immediately evicted from VRAM to make room for the next layer [README.md:9-10](), [README.md:124-124]().

### Block-wise Quantization (Model Compression)
A technique to speed up inference by reducing the size of the weights stored on disk. Unlike standard quantization that targets activations to speed up compute, AirLLM uses weight-only quantization (4-bit or 8-bit) primarily to reduce the disk-to-VRAM loading bottleneck [README.md:127-149]().
*   **Implementation:** Utilizes `bitsandbytes` for quantization states [air_llm/airllm/airllm_base.py:24-27]().
*   **Key Functions:** `compress_layer_state_dict` and `uncompress_layer_state_dict` [air_llm/airllm/utils.py:85-113](), [air_llm/airllm/utils.py:157-176]().

### Layer Prefetching
An optimization that overlaps the execution of the current layer with the loading of the next layer from disk into a separate memory buffer. This is implemented using a dedicated CUDA stream to hide the latency of I/O operations [README.md:48-49](), [air_llm/airllm/airllm_base.py:150-161]().

---

## Code Entities and Systems

### AutoModel
The primary entry point for users. It dynamically detects the model architecture from the `config.json` of a HuggingFace repository and instantiates the appropriate AirLLM class (e.g., `AirLLMLlama2`, `AirLLMChatGLM`) [README.md:90-94](), [air_llm/airllm/auto_model.py:13-56]().

### AirLLMBaseModel
The abstract base class that implements the `GenerationMixin` from the Transformers library. It handles the core logic of the layered forward pass, memory cleanup, and disk I/O management [air_llm/airllm/airllm_base.py:46-59]().

### ModelPersister
A utility class responsible for the serialization and deserialization of model layers to and from the disk. It manages the `splitted_model` directory structure [air_llm/airllm/utils.py:25-25](), [air_llm/airllm/utils.py:117-117]().

### LayeredProfiler
A tool used to measure and output the time consumed by different stages of the inference process, such as disk loading, GPU transfer, and compute [air_llm/airllm/airllm_base.py:86-87](), [air_llm/airllm/profiler.py:5-31]().

---

## Natural Language to Code Entity Mapping

### Inference Flow Mapping
The following diagram bridges the high-level concept of "Memory Efficient Inference" to the specific classes and functions that execute it.

**Diagram: Inference Execution Data Flow**
```mermaid
graph TD
    User["User Calling model.generate()"] --> AutoModel["AutoModel.from_pretrained()"]
    AutoModel --> Architecture["AirLLMLlama2 / AirLLMQWen / etc."]
    Architecture -- "Inherits" --> Base["AirLLMBaseModel"]
    
    subgraph "Execution Loop (Layer by Layer)"
        Base --> Persister["ModelPersister.load_model()"]
        Persister --> Dequant["utils.uncompress_layer_state_dict()"]
        Dequant --> Forward["Layer Forward Pass"]
        Forward --> Cleaner["utils.clean_memory()"]
    end
    
    Cleaner --> NextLayer["Next Layer Shard"]
```
Sources: [air_llm/airllm/auto_model.py:48-56](), [air_llm/airllm/airllm_base.py:46-59](), [air_llm/airllm/utils.py:75-83](), [air_llm/airllm/utils.py:115-130]().

### Model Initialization and Sharding
This diagram shows how a standard HuggingFace model is transformed into an AirLLM-compatible sharded model.

**Diagram: Model Sharding and Persistence**
```mermaid
graph LR
    HF_Repo["HuggingFace Repo / Local Path"] --> Finder["utils.find_or_create_local_splitted_path()"]
    Finder --> CheckSpace["utils.check_space()"]
    CheckSpace --> Splitter["Sharding Logic"]
    Splitter --> Compress["utils.compress_layer_state_dict()"]
    Compress --> Disk["Disk: splitted_model/*.safetensors"]
```
Sources: [air_llm/airllm/airllm_base.py:108-113](), [air_llm/airllm/utils.py:134-155](), [air_llm/airllm/utils.py:157-176]().

---

## Technical Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **NF4** | 4-bit NormalFloat quantization, a data type optimized for normally distributed weights. | [air_llm/airllm/utils.py:94-94]() |
| **SFT** | Supervised Fine-Tuning. The process of training a base model on a specific dataset of prompts and responses. | [rlhf/README.md:61-62]() |
| **DPO** | Direct Preference Optimization. A stable alternative to PPO for RLHF that removes the need for a separate reward model. | [rlhf/README.md:34-47]() |
| **VRAM** | Video RAM. The memory available on the GPU. AirLLM minimizes this via `clean_memory`. | [air_llm/airllm/utils.py:75-83]() |
| **Safetensors** | A simple, safe, and fast file format for storing tensors. Used for layer shards. | [air_llm/airllm/utils.py:23-23]() |

---

## Domain Concepts: Anima 100K
The Anima project (integrated with AirLLM) focuses on long-context handling.

*   **FlashAttention2:** A CUDA kernel optimization that reduces memory complexity from $O(seq\_len^2)$ to $O(seq\_len)$. This is critical for supporting 100K token context windows [anima_100k/README.md:54-59]().
*   **Paged 8-bit AdamW:** An optimizer state optimization that uses block-wise quantization to reduce memory overhead during training [anima_100k/README.md:62-63]().
*   **Cross Attention:** A mechanism in transformers that RAG often lacks but is essential for full-document understanding [anima_100k/README.md:23-23]().

Sources: [anima_100k/README.md:50-65](), [rlhf/README.md:52-58]().