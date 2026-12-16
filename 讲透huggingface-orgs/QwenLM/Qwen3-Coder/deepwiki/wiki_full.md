# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the Qwen3-Coder repository, a state-of-the-art code-focused language model system designed for agentic coding tasks. The repository contains model interfaces, fine-tuning pipelines, evaluation frameworks, and practical examples for deploying and using Qwen3-Coder models in production environments.

For specific implementation details on model loading and generation, see [Getting Started](#2). For fine-tuning procedures, see [Fine-tuning and Training](#5). For comprehensive benchmarking information, see [Evaluation Framework](#6).

## Model Architecture and Variants

Qwen3-Coder is built on a Mixture-of-Experts (MoE) architecture with multiple model variants optimized for different deployment scenarios:

```mermaid
flowchart TD
    subgraph "Qwen3-Coder Model Variants"
        A["Qwen3-Coder-480B-A35B-Instruct<br/>480B total, 35B active params"]
        B["Qwen3-Coder-30B-A3B-Instruct<br/>30B total, 3B active params"]
        C["FP8 Variants<br/>Quantized versions"]
    end
    
    subgraph "Core Interface Layer"
        D["AutoModelForCausalLM"]
        E["AutoTokenizer"]
        F["apply_chat_template()"]
        G["generate()"]
    end
    
    subgraph "Special Token System"
        H["<|fim_prefix|><|fim_suffix|><|fim_middle|>"]
        I["<|repo_name|><|file_sep|>"]
        J["<|im_start|><|im_end|>"]
    end
    
    subgraph "Context Capabilities"
        K["256K native context"]
        L["1M extended with YaRN"]
        M["358 programming languages"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    
    H --> G
    I --> G
    J --> G
    
    K --> G
    L --> G
    M --> G
```

**Sources:** [README.md:50-55](), [README.md:26-30](), [README.md:36-40]()

The models support three primary operational modes through specialized token sequences:
- **Chat Mode**: Uses ChatML template with `<|im_start|>` and `<|im_end|>` tokens
- **Fill-in-Middle (FIM)**: Employs `<|fim_prefix|>`, `<|fim_suffix|>`, and `<|fim_middle|>` tokens
- **Repository Context**: Utilizes `<|repo_name|>` and `<|file_sep|>` tokens for multi-file understanding

| Model Variant | Type | Context Length | Active Parameters | Use Case |
|---------------|------|----------------|------------------|----------|
| Qwen3-Coder-480B-A35B-Instruct | Instruct | 256K | 35B | Production agentic coding |
| Qwen3-Coder-30B-A3B-Instruct | Instruct | 256K | 3B | Efficient deployment |
| FP8 Variants | Quantized | 256K | Variable | Memory-constrained environments |

## Core Usage Patterns and Code Integration

The repository demonstrates four primary usage patterns through the `transformers` library integration:

```mermaid
flowchart LR
    subgraph "User Input Types"
        A["Natural Language Prompts"]
        B["Code Completion Tasks"]
        C["Multi-file Repository Context"]
        D["Partial Code with Gaps"]
    end
    
    subgraph "Processing Pipeline"
        E["AutoTokenizer.from_pretrained()"]
        F["AutoModelForCausalLM.from_pretrained()"]
        G["apply_chat_template()"]
        H["model.generate()"]
        I["tokenizer.batch_decode()"]
    end
    
    subgraph "Generation Modes"
        J["Standard Generation<br/>max_new_tokens"]
        K["Streaming Generation<br/>TextIteratorStreamer"]
        L["Batched Inference<br/>vLLM integration"]
    end
    
    subgraph "Output Processing"
        M["EOS Token Handling<br/>[151659, 151661, ...]"]
        N["skip_special_tokens=True"]
        O["Response Extraction"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    H --> I
    
    H --> J
    H --> K
    H --> L
    
    I --> M
    M --> N
    N --> O
```

**Sources:** [examples/Qwen2.5-Coder-Instruct.py:1-37](), [examples/Qwen2.5-Coder-fim.py:8-25](), [examples/Qwen2.5-Coder-repolevel.py:9-82]()

### Key Code Integration Points

The models integrate with existing codebases through standardized `transformers` APIs:

1. **Model Loading**: Uses `device_map="auto"` and `torch_dtype="auto"` for optimal resource allocation
2. **Generation Control**: Employs specific EOS token IDs `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` for proper termination
3. **Template Processing**: Leverages `apply_chat_template()` with `add_generation_prompt=True` for chat interactions
4. **Multi-modal Input**: Supports repository structure through `<|repo_name|>library-system` and `<|file_sep|>main.py` formatting

## Repository Structure and System Components

The repository is organized into distinct functional modules that support the complete model lifecycle:

```mermaid
flowchart TD
    subgraph "examples/"
        A["Qwen2.5-Coder-Instruct.py<br/>Chat interface examples"]
        B["Qwen2.5-Coder-fim.py<br/>Fill-in-middle patterns"]
        C["Qwen2.5-Coder-repolevel.py<br/>Repository-level completion"]
        D["streaming examples<br/>TextIteratorStreamer usage"]
    end
    
    subgraph "fine-tuning/"
        E["train.py<br/>SFT training pipeline"]
        F["dpo_train.py<br/>Preference optimization"]
        G["merge_adapter.py<br/>LoRA adapter merging"]
        H["binarize_data.py<br/>Data preprocessing"]
    end
    
    subgraph "evaluation/"
        I["SQL generation benchmarks<br/>BIRD, Spider datasets"]
        J["Code completion benchmarks<br/>HumanEval, MBPP"]
        K["Repository-level evaluation<br/>ExecRepoBench"]
        L["Instruction following<br/>CodeArena"]
    end
    
    subgraph "demo/"
        M["gradio_chatbot.py<br/>Interactive chat interface"]
        N["web_app_generator.py<br/>Application generation"]
    end
    
    subgraph "Core Dependencies"
        O["torch, transformers, vllm<br/>Model inference stack"]
        P["datasets, peft<br/>Training infrastructure"]
        Q["evaluation frameworks<br/>Benchmark execution"]
    end
    
    A --> O
    B --> O
    C --> O
    D --> O
    
    E --> P
    F --> P
    G --> P
    H --> P
    
    I --> Q
    J --> Q
    K --> Q
    L --> Q
    
    M --> O
    N --> O
```

**Sources:** [README.md:60-162](), [examples/Qwen2.5-Coder.md:1-392]()

### Integration with External Systems

The codebase provides multiple integration pathways for production deployment:

- **vLLM Backend**: Supports distributed serving with `tensor_parallel_size` configuration
- **Streaming APIs**: Implements `TextIteratorStreamer` for real-time generation
- **Chat Templates**: Compatible with existing ChatML-based systems
- **Repository Analysis**: Handles multi-file codebases through structured token sequences

The system's modular architecture enables selective adoption of components based on specific use cases, from simple code completion to complex agentic coding workflows with repository-level understanding.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document provides an introduction to the Qwen3-Coder repository and guides you through the initial setup and basic usage. Qwen3-Coder is an advanced agentic code model system that supports multiple interaction modes including conversational chat, fill-in-the-middle code completion, and repository-level code understanding.

The material covered here focuses on installation requirements, basic model usage patterns, and an overview of the system architecture. For detailed installation instructions, see [Installation and Dependencies](#2.1). For hands-on examples and immediate usage, see [Quick Start Guide](#2.2). For comprehensive model interfaces and advanced features, see [Core Model Interface](#3).

## System Overview

The Qwen3-Coder system provides a comprehensive ecosystem for code generation and understanding tasks. The repository includes pre-trained models of various sizes (1.5B, 7B, 32B, 480B-A35B-Instruct), training frameworks, evaluation benchmarks, and demo applications.

### Core Interaction Modes

The system supports three primary interaction modes, each designed for different use cases:

```mermaid
graph LR
    User["User Input"] --> ChatMode["Chat Mode"]
    User --> FIMMode["Fill-in-Middle"]
    User --> RepoMode["Repository-level"]
    
    ChatMode --> AutoModel["transformers.AutoModelForCausalLM"]
    FIMMode --> AutoModel
    RepoMode --> AutoModel
    
    ChatMode --> VLLMEngine["vllm.LLM"]
    FIMMode --> VLLMEngine
    RepoMode --> VLLMEngine
    
    AutoModel --> TokenDecoding["Token Decoding"]
    VLLMEngine --> TokenDecoding
    
    TokenDecoding --> CodeOutput["Generated Code"]
```

**Chat Mode**: Conversational interface using ChatML template format for interactive code assistance and problem-solving.

**Fill-in-Middle (FIM)**: Code completion with both prefix and suffix context, ideal for editing existing code within files.

**Repository-level**: Multi-file code understanding and generation with cross-file dependency awareness.

Sources: [requirements.txt:1-5]()

### System Architecture

The Qwen3-Coder ecosystem consists of several interconnected components that work together to provide comprehensive code generation capabilities:

```mermaid
graph TB
    subgraph "Model Interfaces"
        transformers_interface["transformers.AutoModelForCausalLM<br/>transformers.AutoTokenizer"]
        vllm_interface["vllm.LLM<br/>vllm.SamplingParams"]
    end
    
    subgraph "Core Dependencies"
        torch_dep["torch"]
        accelerate_dep["accelerate"] 
        safetensors_dep["safetensors"]
    end
    
    subgraph "Usage Examples"
        examples_chat["examples/chat_demo.py"]
        examples_fim["examples/fim_demo.py"]
        examples_repo["examples/repo_level_demo.py"]
    end
    
    subgraph "Training Components"
        finetune_sft["finetune/sft/"]
        finetune_dpo["finetune/dpo/"]
        finetune_lora["finetune/lora/"]
    end
    
    subgraph "Evaluation Framework"
        eval_sql["evaluation/sql_generation/"]
        eval_code["evaluation/code_benchmarks/"]
        eval_fim["evaluation/fim_benchmarks/"]
    end
    
    torch_dep --> transformers_interface
    accelerate_dep --> transformers_interface
    safetensors_dep --> transformers_interface
    torch_dep --> vllm_interface
    
    transformers_interface --> examples_chat
    transformers_interface --> examples_fim
    transformers_interface --> examples_repo
    
    vllm_interface --> examples_chat
    vllm_interface --> examples_fim
    vllm_interface --> examples_repo
    
    transformers_interface --> finetune_sft
    transformers_interface --> finetune_dpo
    transformers_interface --> finetune_lora
    
    vllm_interface --> eval_sql
    vllm_interface --> eval_code
    vllm_interface --> eval_fim
```

Sources: [requirements.txt:1-5]()

## Prerequisites and Environment

### Hardware Requirements

The Qwen3-Coder models have varying hardware requirements depending on the model size:

| Model Size | Minimum GPU Memory | Recommended Setup |
|------------|-------------------|-------------------|
| 1.5B | 4GB | Single GPU (RTX 3080+) |
| 7B | 16GB | Single GPU (A100/H100) |
| 32B | 64GB | Multi-GPU setup |
| 480B-A35B | 200GB+ | Distributed inference |

### Software Dependencies

The core dependencies are managed through the requirements specification:

| Package | Purpose | Version Requirement |
|---------|---------|-------------------|
| `torch` | Deep learning framework | Latest stable |
| `transformers` | Model loading and inference | Latest stable |
| `accelerate` | Distributed training support | Latest stable |
| `safetensors` | Secure model serialization | Latest stable |
| `vllm` | High-throughput inference | Latest stable |

Sources: [requirements.txt:1-5]()

## Basic Usage Workflow

The typical workflow for using Qwen3-Coder follows this pattern:

```mermaid
graph TD
    Setup["Environment Setup<br/>pip install -r requirements.txt"] --> ModelLoad["Model Loading<br/>AutoModelForCausalLM.from_pretrained()"]
    
    ModelLoad --> InputPrep["Input Preparation<br/>Chat templates, FIM tokens<br/>Repository context"]
    
    InputPrep --> Inference["Inference Execution<br/>model.generate()<br/>or vllm.LLM.generate()"]
    
    Inference --> PostProcess["Post-processing<br/>tokenizer.decode()<br/>skip_special_tokens=True"]
    
    PostProcess --> Output["Code Output<br/>Formatted response"]
    
    subgraph "Inference Options"
        Streaming["Streaming Generation<br/>TextIteratorStreamer"]
        Batch["Batch Generation<br/>Complete output"]
    end
    
    Inference --> Streaming
    Inference --> Batch
```

Sources: [requirements.txt:1-5]()

## Model Variants and Selection

The Qwen3-Coder family includes several model variants optimized for different use cases:

### Available Models

| Model | Parameters | Use Case | Memory Requirements |
|-------|------------|----------|-------------------|
| Qwen3-Coder-1.5B | 1.5B | Development assistance, code completion | 4GB+ |
| Qwen3-Coder-7B | 7B | General code generation, debugging | 16GB+ |
| Qwen3-Coder-32B | 32B | Complex reasoning, repository understanding | 64GB+ |
| Qwen3-Coder-480B-A35B-Instruct | 480B+ | Advanced agentic tasks, multi-step reasoning | 200GB+ |

### Model Loading Patterns

All models follow consistent loading patterns through the `transformers` library:

```mermaid
graph LR
    ModelPath["model_path"] --> AutoModel["AutoModelForCausalLM.from_pretrained()"]
    ModelPath --> AutoTokenizer["AutoTokenizer.from_pretrained()"]
    
    AutoModel --> DevicePlacement["Device Placement<br/>torch_dtype, device_map"]
    AutoTokenizer --> ChatTemplate["Chat Template<br/>apply_chat_template()"]
    
    DevicePlacement --> ReadyModel["Ready for Inference"]
    ChatTemplate --> ReadyModel
```

Sources: [requirements.txt:1-5]()

## Next Steps

To begin using Qwen3-Coder:

1. **Environment Setup**: Follow the detailed installation guide in [Installation and Dependencies](#2.1) to configure your environment with the required dependencies.

2. **Quick Start**: Try the basic examples in [Quick Start Guide](#2.2) to familiarize yourself with the model interfaces and generation capabilities.

3. **Advanced Usage**: Explore the comprehensive model interfaces documented in [Core Model Interface](#3) for specialized use cases like FIM completion and repository-level understanding.

4. **Custom Applications**: Review [Examples and Applications](#4) for practical implementation patterns and demo applications.

5. **Model Customization**: If you need to adapt the models for specific domains, see the training guides in [Fine-tuning and Training](#5).

The system is designed to accommodate users ranging from those seeking quick code assistance to developers building complex agentic applications with multi-step reasoning capabilities.

Sources: [requirements.txt:1-5]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the system requirements, core dependencies, and environment setup procedures for using Qwen3-Coder models. The installation process centers around five core PyPI packages defined in `requirements.txt`: `torch`, `transformers`, `accelerate`, `safetensors`, and `vllm`.

For detailed usage examples after installation, see [Quick Start Guide](#2.2). For model loading specifics, see [Model Loading and Configuration](#3.1). For advanced training configuration, see [Fine-tuning and Training](#5). For evaluation setup, see [Evaluation Framework](#6).

## System Requirements

Qwen3-Coder requires a Python environment with GPU support for optimal performance. The system is designed to work with both CUDA-enabled GPUs and CPU-only environments, though GPU acceleration is strongly recommended for larger model variants.

### Hardware Prerequisites

| Component | Minimum | Recommended | Required For |
|-----------|---------|-------------|--------------|
| GPU Memory | 8GB VRAM | 24GB+ VRAM | Loading Qwen3-Coder-30B-A3B or smaller models |
| System RAM | 16GB | 32GB+ | Model loading and preprocessing |
| Storage | 50GB | 200GB+ | Model checkpoints, datasets, evaluation results |
| Python Version | 3.8+ | 3.9+ | Compatible with transformers library |
| CUDA Version | 11.8+ | 12.1+ | Required for GPU acceleration via torch |

**Note:** Qwen3-Coder-480B-A35B-Instruct requires multiple high-memory GPUs or quantized variants (FP8) for inference.

**Sources:** [requirements.txt:1-6](), [README.md:52-55]()

## Core Dependencies Architecture

### Package-to-Code Entity Mapping

```mermaid
graph TB
    subgraph "PyPI_Packages"
        torch["torch"]
        transformers["transformers"]
        accelerate["accelerate"]
        safetensors["safetensors"]
        vllm["vllm"]
    end
    
    subgraph "Code_Entities"
        AutoModelForCausalLM["AutoModelForCausalLM"]
        AutoTokenizer["AutoTokenizer"]
        TextStreamer["TextStreamer"]
        TextIteratorStreamer["TextIteratorStreamer"]
        LLM["vllm.LLM"]
        SamplingParams["vllm.SamplingParams"]
    end
    
    subgraph "Example_Files"
        fim_example["Qwen2.5-Coder-fim.py"]
        instruct_example["Qwen2.5-Coder-Instruct.py"]
        stream_example["Qwen2.5-Coder-Instruct-stream.py"]
        repo_example["Qwen2.5-Coder-repolevel.py"]
    end
    
    torch --> AutoModelForCausalLM
    transformers --> AutoModelForCausalLM
    transformers --> AutoTokenizer
    transformers --> TextStreamer
    transformers --> TextIteratorStreamer
    vllm --> LLM
    vllm --> SamplingParams
    
    AutoModelForCausalLM --> fim_example
    AutoTokenizer --> fim_example
    AutoModelForCausalLM --> instruct_example
    AutoTokenizer --> instruct_example
    TextIteratorStreamer --> stream_example
    AutoModelForCausalLM --> repo_example
```

**Sources:** [requirements.txt:1-6](), [examples/Qwen2.5-Coder-fim.py:1-2](), [examples/Qwen2.5-Coder-Instruct.py:1](), [examples/Qwen2.5-Coder-Instruct-stream.py:1-2](), [examples/Qwen2.5-Coder-repolevel.py:1]()

### Import Patterns in Code

The following table shows how core dependencies are imported across example scripts:

| Dependency | Import Pattern | Usage Example Files |
|------------|----------------|---------------------|
| `torch` | `import torch`<br/>`torch_dtype="auto"` | All model loading examples |
| `transformers` | `from transformers import AutoModelForCausalLM, AutoTokenizer` | [examples/Qwen2.5-Coder-Instruct.py:1]() |
| `transformers` | `from transformers import TextStreamer, TextIteratorStreamer` | [examples/Qwen2.5-Coder-Instruct-stream.py:2]() |
| `vllm` | `from vllm import LLM, SamplingParams` | [examples/Qwen2.5-Coder.md:323]() |
| `accelerate` | Implicit via `device_map="auto"` | [examples/Qwen2.5-Coder-fim.py:6]() |

**Sources:** [examples/Qwen2.5-Coder-Instruct.py:1](), [examples/Qwen2.5-Coder-Instruct-stream.py:1-2](), [examples/Qwen2.5-Coder-fim.py:1-6](), [examples/Qwen2.5-Coder.md:315-346]()

## Installation Methods

### Standard Installation

The primary installation method uses the provided requirements file:

```bash
pip install -r requirements.txt
```

This command installs the following packages in order:
1. `torch` - Deep learning framework
2. `transformers` - Hugging Face model interface
3. `accelerate` - Multi-GPU and mixed precision support
4. `safetensors` - Model checkpoint serialization
5. `vllm` - High-performance inference engine

**Sources:** [requirements.txt:1-6]()

### Minimal Installation (Inference Only)

For basic inference without vLLM optimization:

```bash
pip install torch transformers accelerate safetensors
```

This subset is sufficient for all examples in the `examples/` directory and enables:
- Loading models with `AutoModelForCausalLM.from_pretrained()`
- Tokenization with `AutoTokenizer.from_pretrained()`
- Basic generation with `model.generate()`
- Streaming output with `TextStreamer` and `TextIteratorStreamer`

**Sources:** [examples/Qwen2.5-Coder-Instruct.py:1](), [examples/Qwen2.5-Coder-fim.py:1]()

### Component-by-Component Installation

| Dependency | Purpose | Key Classes/Functions | Installation Command |
|------------|---------|----------------------|---------------------|
| `torch` | Deep learning framework, tensor operations, CUDA support | `torch.cuda`, `torch.device` | `pip install torch` |
| `transformers` | Model loading and tokenization | `AutoModelForCausalLM`, `AutoTokenizer`, `TextStreamer` | `pip install transformers` |
| `accelerate` | Multi-GPU distribution, used via `device_map="auto"` | Implicitly used in `from_pretrained()` | `pip install accelerate` |
| `safetensors` | Secure model checkpoint serialization | Implicitly used in model loading | `pip install safetensors` |
| `vllm` | High-performance inference engine | `LLM`, `SamplingParams` | `pip install vllm` |

**Sources:** [requirements.txt:1-6](), [examples/Qwen2.5-Coder-Instruct.py:1](), [examples/Qwen2.5-Coder-fim.py:6]()

### Environment Configuration

The repository supports multiple Python environment managers. The `.gitignore` configuration indicates support for:

- Virtual environments (`venv/`, `env/`)
- Conda environments 
- Poetry dependency management
- PDM package management

**Sources:** [.gitignore:125-133]()

## Dependency Usage Patterns

### Basic Inference Pattern

Standard model inference uses `transformers` with `torch` backend:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

device = "cuda"
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-Coder-480B-A35B-Instruct")
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
    torch_dtype="auto",    # Uses torch for dtype selection
    device_map="auto"       # Uses accelerate for device placement
).eval()
```

**Sources:** [README.md:70-80](), [examples/Qwen2.5-Coder-Instruct.py:1-7]()

### Streaming Output Pattern

Streaming generation requires `TextIteratorStreamer` from `transformers`:

```python
from transformers import TextIteratorStreamer
from threading import Thread

streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)
generation_kwargs = dict(inputs=model_inputs.input_ids, streamer=streamer, max_new_tokens=2048)
thread = Thread(target=model.generate, kwargs=generation_kwargs)
```

**Sources:** [examples/Qwen2.5-Coder-Instruct-stream.py:25-28](), [examples/Qwen2.5-Coder-Instruct.md:87-92]()

### High-Performance Inference with vLLM

Production deployments use `vllm` for optimized inference:

```python
from vllm import LLM, SamplingParams

sampling_params = SamplingParams(
    temperature=0.7, 
    top_p=0.8, 
    repetition_penalty=1.05, 
    max_tokens=1024
)
llm = LLM(model="Qwen/Qwen2.5-Coder-32B")
outputs = llm.generate([prompt], sampling_params)
```

**Sources:** [examples/Qwen2.5-Coder.md:323-346]()

### Device Placement with Accelerate

The `accelerate` library handles multi-GPU distribution automatically:

- `device_map="auto"` in `from_pretrained()` triggers accelerate's device placement
- No explicit import required for basic usage
- Enables model sharding across multiple GPUs for large models

**Sources:** [examples/Qwen2.5-Coder-fim.py:6](), [examples/Qwen2.5-Coder-repolevel.py:6]()

## Environment Isolation

### Recommended Environment Setup

```bash
# Create virtual environment
python -m venv qwen3-coder-env

# Activate environment (Linux/Mac)
source qwen3-coder-env/bin/activate

# Activate environment (Windows)
qwen3-coder-env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "from transformers import AutoModelForCausalLM, AutoTokenizer; print('Installation successful')"
```

### Alternative: Conda Environment

```bash
# Create conda environment
conda create -n qwen3-coder python=3.9

# Activate environment
conda activate qwen3-coder

# Install PyTorch with CUDA support
conda install pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia

# Install remaining dependencies
pip install transformers accelerate safetensors vllm
```

### Development Environment Exclusions

The repository excludes common development artifacts from version control:

| Pattern | Purpose |
|---------|---------|
| `__pycache__/` | Python bytecode cache |
| `*.pyc` | Compiled Python files |
| `.DS_Store` | macOS system files |
| `*.egg-info/` | Package installation metadata |
| `.pytest_cache/` | Test framework cache |

**Sources:** [.gitignore:1-163]()

## Verification and Testing

### Installation Verification

After installation, verify the setup by importing core modules:

```python
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer
import vllm
```

### GPU Availability Check

Confirm GPU acceleration is available:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA devices: {torch.cuda.device_count()}")
```

**Sources:** [requirements.txt:1-6]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This guide provides essential examples for getting started with Qwen3-Coder model inference using the `transformers` library. It covers the most common usage patterns including basic chat interactions and fill-in-the-middle code completion.

For detailed installation instructions, see [Installation and Dependencies](#2.1). For advanced model configuration and performance optimization, see [Model Loading and Configuration](#3.1) and [Streaming and Performance Optimization](#3.5).

## Basic Model Setup

The Qwen3-Coder models use the standard `transformers` interface through `AutoModelForCausalLM` and `AutoTokenizer`. The following diagram shows the core inference flow:

**Qwen3-Coder Inference Pipeline**
```mermaid
graph LR
    A["prompt"] --> B["tokenizer.apply_chat_template()"]
    B --> C["model_inputs = tokenizer()"]
    C --> D["model.generate()"]
    D --> E["generated_ids extraction"]
    E --> F["tokenizer.batch_decode()"]
    F --> G["response"]
    
    H["AutoModelForCausalLM.from_pretrained()"] --> I["Qwen/Qwen3-Coder-480B-A35B-Instruct"]
    I --> D
    J["AutoTokenizer.from_pretrained()"] --> K["ChatML template support"]
    K --> B
    K --> C
    K --> F
```

The basic setup requires loading the model and tokenizer from the Hugging Face model hub. The model uses `device_map="auto"` for automatic GPU allocation and `torch_dtype="auto"` for optimal precision selection.

**Sources:** [README.md:64-96](), [examples/Qwen2.5-Coder-Instruct.py:1-36]()

## Chat-Based Code Generation

The primary interaction mode uses the ChatML template format with conversation history. The model expects messages in a structured format with `role` and `content` keys:

**ChatML Message Processing**
```mermaid
graph TD
    A["messages = [{'role': 'user', 'content': 'write a quick sort algorithm.'}]"] --> B["tokenizer.apply_chat_template()"]
    B --> C["text = '<|im_start|>user\\nwrite a quick sort algorithm.<|im_end|>\\n<|im_start|>assistant\\n'"]
    C --> D["model_inputs = tokenizer([text], return_tensors='pt')"]
    D --> E["generated_ids = model.generate(**model_inputs, max_new_tokens=65536)"]
    E --> F["output_ids[len(input_ids):]"]
    F --> G["tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]"]
    
    H["add_generation_prompt=True"] --> B
    I["tokenize=False"] --> B
```

The basic chat pattern follows this structure from [README.md:76-98]():
- Create messages list with `role` and `content` fields
- Use `apply_chat_template()` with `add_generation_prompt=True` to format as ChatML
- Tokenize the formatted text and move to model device
- Generate response with `model.generate()` using `max_new_tokens` parameter
- Extract only the newly generated tokens using list slicing
- Decode the response with `skip_special_tokens=True`

**Sources:** [README.md:76-96](), [examples/Qwen2.5-Coder-Instruct.md:19-44]()

## Fill-in-the-Middle Code Completion

The model supports fill-in-the-middle (FIM) tasks using special tokens to indicate code insertion points. The FIM format uses three special tokens to structure the completion task:

**FIM Token Processing Flow**
```mermaid
graph LR
    A["<|fim_prefix|>def quicksort(arr):\\n    if len(arr) <= 1:\\n        return arr\\n    pivot = arr[len(arr) // 2]\\n    "] --> B["<|fim_suffix|>\\n    middle = [x for x in arr if x == pivot]\\n    right = [x for x in arr if x > pivot]\\n    return quicksort(left) + middle + quicksort(right)"]
    B --> C["<|fim_middle|>"]
    C --> D["messages = [{'role': 'system', 'content': 'You are a code completion assistant.'}, {'role': 'user', 'content': input_text}]"]
    D --> E["MODEL.generate()"]
    E --> F["left = [x for x in arr if x < pivot]"]
    
    G["TOKENIZER.apply_chat_template()"] --> D
    H["eos_token_ids = [151659, 151661, 151662, 151663, 151664, 151643, 151645]"] --> E
```

The FIM prompt structure from [README.md:109]() follows this pattern:
```
'<|fim_prefix|>' + prefix_code + '<|fim_suffix|>' + suffix_code + '<|fim_middle|>'
```

For FIM tasks, the input should be wrapped in a system message with content `"You are a code completion assistant."` as shown in [README.md:132](). The model generates the missing middle section that bridges the prefix and suffix code segments. The `eos_token_ids` parameter [README.md:145]() ensures proper termination of the completion.

**Sources:** [README.md:103-150]()

## Model Variants and Configuration

The Qwen3-Coder family includes different model sizes and optimized variants:

| Model Name | Type | Context Length | Key Features |
|------------|------|----------------|--------------|
| `Qwen/Qwen3-Coder-480B-A35B-Instruct` | Instruct | 256K tokens | 480B parameters, 35B active |
| `Qwen/Qwen3-Coder-480B-A35B-Instruct-FP8` | Instruct | 256K tokens | FP8 quantized for efficiency |

**AutoModelForCausalLM Configuration**
```mermaid
graph TB
    A["model_name = 'Qwen/Qwen3-Coder-480B-A35B-Instruct'"] --> B["AutoModelForCausalLM.from_pretrained()"]
    B --> C["torch_dtype='auto'"]
    B --> D["device_map='auto'"]
    
    E["AutoTokenizer.from_pretrained(model_name)"] --> F["apply_chat_template()"]
    E --> G["fim_prefix, fim_suffix, fim_middle tokens"]
    
    H["model.generate()"] --> I["max_new_tokens=65536"]
    H --> J["eos_token_id=[151659, 151661, 151662, 151663, 151664, 151643, 151645]"]
    H --> K["do_sample=False"]
```

The models support extended context lengths up to 1M tokens using YaRN scaling, and maintain compatibility with 358 programming languages including Python, JavaScript, C++, and others as listed in [README.md:36](). The `qwen3coder_tool_parser.py` provides specialized function calling capabilities.

**Sources:** [README.md:47-50](), [README.md:27](), [README.md:33-37](), [README.md:42]()

## Essential Generation Parameters

Key parameters for controlling model output include:

- `max_new_tokens`: Controls response length (typically 512-65536 for code tasks)
- `do_sample`: Set to `False` for deterministic output in code generation  
- `device_map="auto"`: Enables automatic multi-GPU distribution
- `torch_dtype="auto"`: Selects optimal precision automatically

The generation process extracts only newly generated tokens by slicing `generated_ids` to exclude the input prompt tokens, as demonstrated in [README.md:91-93]().

**Sources:** [README.md:87-96](), [examples/Qwen2.5-Coder-Instruct.py:27-34]()

---

# Page: Core Model Interface

# Core Model Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document covers the primary interface for interacting with Qwen3-Coder models through the Hugging Face transformers library. The Core Model Interface provides standardized methods for model loading, text generation, and specialized code completion tasks including Fill-in-the-Middle (FIM) and repository-level completion.

For information about fine-tuning these models, see [Fine-tuning and Training](#5). For evaluation and benchmarking, see [Evaluation Framework](#6). For practical application examples, see [Examples and Applications](#4).

## Interface Architecture

The Core Model Interface is built on the transformers library's standard components, providing a unified API across all Qwen3-Coder model variants.

### Primary Interface Flow

```mermaid
flowchart TD
    subgraph "User Input Layer"
        A[prompt_text]
        B[messages_list]
        C[fim_formatted_input]
        D[repo_structured_input]
    end
    
    subgraph "Transformers Interface"
        E["AutoTokenizer.from_pretrained()"]
        F["AutoModelForCausalLM.from_pretrained()"]
        G["tokenizer.apply_chat_template()"]
        H["tokenizer([text], return_tensors='pt')"]
        I["model.generate()"]
        J["tokenizer.batch_decode()"]
    end
    
    subgraph "Model Output"
        K[generated_tokens]
        L[decoded_text]
    end
    
    A --> E
    B --> G
    C --> H
    D --> H
    E --> H
    F --> I
    G --> H
    H --> I
    I --> K
    K --> J
    J --> L
```

Sources: [README.md:70-102](), [examples/Qwen2.5-Coder-Instruct.py:1-37]()

### Model Variants and Loading

Qwen3-Coder supports multiple model variants with consistent interface patterns:

| Model Variant | Type | Context Length | Usage Pattern |
|---------------|------|----------------|---------------|
| `Qwen3-Coder-480B-A35B-Instruct` | Instruction-tuned | 256K | Chat, function calling |
| `Qwen3-Coder-30B-A3B-Instruct` | Instruction-tuned | 256K | Chat, general coding |
| `Qwen2.5-Coder-32B` | Base model | 32K | Code completion, FIM |
| `Qwen2.5-Coder-32B-Instruct` | Instruction-tuned | 32K | Chat, instruction following |

All models use the same loading pattern through `AutoModelForCausalLM.from_pretrained()` and `AutoTokenizer.from_pretrained()`.

Sources: [README.md:50-55](), [examples/Qwen2.5-Coder-Instruct.py:5-7]()

## Generation Modes and Special Tokens

The interface supports multiple specialized generation modes through special token sequences:

### Token-based Mode Selection

```mermaid
flowchart LR
    subgraph "Input Processing"
        A[raw_input]
        B["Chat Format<br/>apply_chat_template()"]
        C["FIM Format<br/><fim_prefix><fim_suffix><fim_middle>"]
        D["Repo Format<br/><repo_name><file_sep>"]
    end
    
    subgraph "Token Sequences"
        E["chat_tokens<br/>messages -> ChatML"]
        F["fim_tokens<br/>151663,151661,151662"]
        G["repo_tokens<br/>special_repo_tokens"]
    end
    
    subgraph "Generation Parameters"
        H["model.generate()<br/>max_new_tokens<br/>eos_token_id<br/>do_sample"]
    end
    
    subgraph "Output Processing"
        I["generated_ids"]
        J["tokenizer.batch_decode()"]
        K[final_output]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [README.md:118-161](), [examples/Qwen2.5-Coder-fim.py:8-25](), [examples/Qwen2.5-Coder-repolevel.py:9-82]()

### Special Token Definitions

The interface uses specific token IDs for controlling generation behavior:

| Token Type | Token String | Token IDs | Purpose |
|------------|--------------|-----------|---------|
| FIM Prefix | `<|fim_prefix|>` | 151663 | Start of prefix context |
| FIM Suffix | `<|fim_suffix|>` | 151661 | Start of suffix context |
| FIM Middle | `<|fim_middle|>` | 151662 | Generation point |
| Repository | `<|repo_name|>` | - | Repository identifier |
| File Separator | `<|file_sep|>` | - | File boundary marker |
| EOS Tokens | Various | 151659, 151661, 151662, 151663, 151664, 151643, 151645 | Generation termination |

Sources: [examples/Qwen2.5-Coder-fim.py:18](), [examples/Qwen2.5-Coder-repolevel-fim.py:96](), [README.md:155]()

## Core Interface Components

### Model and Tokenizer Initialization

The standard initialization pattern used across all model variants:

```python
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
```

Key configuration parameters:
- `torch_dtype="auto"` - Automatic precision selection
- `device_map="auto"` - Automatic multi-GPU distribution
- `.eval()` - Sets model to evaluation mode

Sources: [README.md:75-80](), [examples/Qwen2.5-Coder-Instruct.py:5-7]()

### Generation Pipeline

The generation process follows a consistent pattern:

1. **Input Tokenization**: Convert text to tokens using `tokenizer([text], return_tensors="pt")`
2. **Generation**: Call `model.generate()` with appropriate parameters
3. **Decoding**: Extract and decode new tokens using `tokenizer.batch_decode()`

Critical generation parameters:
- `max_new_tokens` - Controls output length
- `eos_token_id` - Specifies termination tokens
- `do_sample` - Controls deterministic vs. stochastic generation

Sources: [examples/Qwen2.5-Coder-fim.py:17-25](), [README.md:91-101]()

### Chat Template Integration

For instruction-tuned models, the `apply_chat_template()` method converts message lists to model input format:

```python
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
```

The `add_generation_prompt=True` parameter adds the `<|im_start|>assistant\n` prompt for response generation.

Sources: [README.md:83-90](), [examples/Qwen2.5-Coder-Instruct.py:13-22]()

## Specialized Completion Modes

### Fill-in-the-Middle (FIM) Mode

FIM mode enables code insertion within existing code contexts using a three-part token structure:

Input format: `<|fim_prefix|>prefix_code<|fim_suffix|>suffix_code<|fim_middle|>`

The model generates the missing code segment between the prefix and suffix contexts. This mode is essential for IDE integrations and code completion tasks.

Sources: [README.md:117-139](), [examples/Qwen2.5-Coder-fim.py:8-15]()

### Repository-level Completion

Repository-level completion provides multi-file context understanding through structured input formatting:

```
<|repo_name|>repository_name
<|file_sep|>file_path1
file_content1
<|file_sep|>file_path2  
file_content2
```

This enables cross-file code understanding and generation with awareness of project structure and dependencies.

Sources: [examples/Qwen2.5-Coder-repolevel.py:9-73](), [examples/Qwen2.5-Coder.md:70-82]()

### Combined FIM and Repository Mode

The interface supports combining repository context with FIM completion by incorporating FIM tokens within the repository structure:

```
<|repo_name|>repository_name
<|file_sep|>context_file1
context_content
<|file_sep|>target_file
<|fim_prefix|>prefix<|fim_suffix|>suffix<|fim_middle|>
```

This provides the most comprehensive code understanding for complex completion tasks.

Sources: [examples/Qwen2.5-Coder-repolevel-fim.py:10-91]()

## Integration Points

### Streaming Generation

The interface supports both `TextStreamer` and `TextIteratorStreamer` for real-time output:

- `TextStreamer` - Direct console output
- `TextIteratorStreamer` - Queue-based iteration for downstream applications

Sources: [examples/Qwen2.5-Coder-Instruct-stream.py:25-35](), [examples/Qwen2.5-Coder-Instruct.md:82-99]()

### VLLM Integration  

The transformers interface integrates with VLLM for high-throughput serving through `SamplingParams` and batch processing capabilities.

Sources: [examples/Qwen2.5-Coder.md:321-346]()

### Training Pipeline Integration

The Core Model Interface serves as the foundation for fine-tuning workflows, providing the model loading and tokenization components used in SFT and DPO training pipelines.

This interface layer abstracts the complexity of different model variants while maintaining consistent access patterns across all Qwen3-Coder capabilities, making it the primary entry point for both development and production usage.

---

# Page: Model Loading and Configuration

# Model Loading and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document covers the fundamental processes for loading and configuring Qwen3-Coder models using the transformers library. It focuses on the core APIs, configuration parameters, and model initialization patterns used throughout the codebase.

For information about text generation and inference workflows, see [Text Generation and Chat Templates](#3.2). For performance optimization techniques, see [Streaming and Performance Optimization](#3.5).

## Model Loading Architecture

The model loading system in Qwen3-Coder follows the standard transformers pattern with specific configurations for code generation tasks. The core components involve tokenizer initialization, model instantiation, and device placement configuration.

```mermaid
graph TD
    subgraph "Model Loading Pipeline"
        START["Model Loading Request"] --> TOKENIZER["AutoTokenizer.from_pretrained()"]
        TOKENIZER --> MODEL["AutoModelForCausalLM.from_pretrained()"]
        MODEL --> DEVICE["Device Placement"]
        DEVICE --> EVAL["model.eval()"]
        EVAL --> READY["Ready for Inference"]
    end
    
    subgraph "Configuration Parameters"
        TORCH_DTYPE["torch_dtype='auto'"]
        DEVICE_MAP["device_map='auto'"]
        MODEL_NAME["model_name"]
    end
    
    subgraph "Model Variants"
        INSTRUCT["Qwen3-Coder-480B-A35B-Instruct"]
        BASE_32B["Qwen2.5-Coder-32B"]
        INSTRUCT_32B["Qwen2.5-Coder-32B-Instruct"]
    end
    
    MODEL_NAME --> TOKENIZER
    MODEL_NAME --> MODEL
    TORCH_DTYPE --> MODEL
    DEVICE_MAP --> MODEL
    
    INSTRUCT -.-> MODEL_NAME
    BASE_32B -.-> MODEL_NAME
    INSTRUCT_32B -.-> MODEL_NAME
```

Sources: [README.md:64-96](), [examples/Qwen2.5-Coder-Instruct.py:1-36](), [examples/Qwen2.5-Coder.py:1-18]()

## Basic Model Loading Pattern

The standard model loading pattern involves three core steps: tokenizer initialization, model loading with automatic configuration, and device placement.

### Core Loading Implementation

```mermaid
graph LR
    subgraph "AutoTokenizer"
        FROM_PRETRAINED_TOK["from_pretrained()"]
        MODEL_NAME_TOK["model_name"]
    end
    
    subgraph "AutoModelForCausalLM"
        FROM_PRETRAINED_MODEL["from_pretrained()"]
        TORCH_DTYPE["torch_dtype"]
        DEVICE_MAP["device_map"]
        EVAL_MODE["eval()"]
    end
    
    subgraph "Device Configuration"
        AUTO_DEVICE["'auto'"]
        CUDA_DEVICE["'cuda'"]
        MANUAL_TO["to(device)"]
    end
    
    MODEL_NAME_TOK --> FROM_PRETRAINED_TOK
    FROM_PRETRAINED_TOK --> FROM_PRETRAINED_MODEL
    TORCH_DTYPE --> FROM_PRETRAINED_MODEL
    DEVICE_MAP --> FROM_PRETRAINED_MODEL
    FROM_PRETRAINED_MODEL --> EVAL_MODE
    
    AUTO_DEVICE --> DEVICE_MAP
    CUDA_DEVICE --> MANUAL_TO
```

The primary loading pattern uses `AutoModelForCausalLM.from_pretrained()` with automatic dtype detection and device mapping. The tokenizer initialization follows the same pattern using `AutoTokenizer.from_pretrained()`.

Sources: [README.md:69-74](), [examples/Qwen2.5-Coder-Instruct.py:6-7](), [examples/Qwen2.5-Coder.py:5-6]()

### Model Evaluation Mode

All models are placed in evaluation mode using `.eval()` to disable dropout and batch normalization training behaviors. This ensures consistent inference results across multiple runs.

Sources: [examples/Qwen2.5-Coder-Instruct.py:7](), [examples/Qwen2.5-Coder.py:6](), [examples/Qwen2.5-Coder-fim.py:6]()

## Model Variants and Selection

The codebase supports multiple model variants with different capabilities and sizes. Each variant has specific use cases and configuration requirements.

| Model Name | Type | Context Length | Primary Use Case |
|------------|------|----------------|------------------|
| `Qwen3-Coder-480B-A35B-Instruct` | Instruct | 256K | Chat and agentic coding |
| `Qwen2.5-Coder-32B-Instruct` | Instruct | 32K | Instruction following |
| `Qwen2.5-Coder-32B` | Base | 32K | Code completion and FIM |

### Instruct vs Base Models

Instruct models require chat template formatting and are designed for conversational interactions, while base models work directly with code completion prompts without additional formatting.

```mermaid
graph TB
    subgraph "Instruct Models"
        INSTRUCT_480B["Qwen3-Coder-480B-A35B-Instruct"]
        INSTRUCT_32B["Qwen2.5-Coder-32B-Instruct"]
        CHAT_TEMPLATE["apply_chat_template()"]
        SYSTEM_PROMPT["System prompts"]
    end
    
    subgraph "Base Models"
        BASE_32B["Qwen2.5-Coder-32B"]
        DIRECT_PROMPT["Direct code prompts"]
        FIM_TOKENS["FIM special tokens"]
        REPO_TOKENS["Repository tokens"]
    end
    
    INSTRUCT_480B --> CHAT_TEMPLATE
    INSTRUCT_32B --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> SYSTEM_PROMPT
    
    BASE_32B --> DIRECT_PROMPT
    BASE_32B --> FIM_TOKENS
    BASE_32B --> REPO_TOKENS
```

Sources: [README.md:47-50](), [examples/Qwen2.5-Coder-Instruct.py:13-22](), [examples/Qwen2.5-Coder.py:10-11]()

## Configuration Parameters

### Device Placement Configuration

The `device_map="auto"` parameter enables automatic device placement across available GPUs, while manual device placement uses explicit device specifications.

```mermaid
graph TD
    subgraph "Device Placement Options"
        AUTO_MAP["device_map='auto'"]
        MANUAL_DEVICE["device='cuda'"]
        CPU_DEVICE["device='cpu'"]
    end
    
    subgraph "Memory Management"
        TORCH_DTYPE_AUTO["torch_dtype='auto'"]
        EXPLICIT_DTYPE["torch_dtype=torch.float16"]
    end
    
    subgraph "Model Loading"
        FROM_PRETRAINED["from_pretrained()"]
        TO_DEVICE["to(device)"]
    end
    
    AUTO_MAP --> FROM_PRETRAINED
    MANUAL_DEVICE --> TO_DEVICE
    CPU_DEVICE --> TO_DEVICE
    
    TORCH_DTYPE_AUTO --> FROM_PRETRAINED
    EXPLICIT_DTYPE --> FROM_PRETRAINED
```

Sources: [README.md:72](), [examples/Qwen2.5-Coder-Instruct.py:7](), [examples/Qwen2.5-Coder-fim.py:3]()

### Automatic Data Type Selection

The `torch_dtype="auto"` parameter enables automatic selection of the optimal data type based on the model's configuration and available hardware capabilities.

Sources: [README.md:71]()

## Special Token Configuration

Different model variants and use cases require specific EOS token configurations to ensure proper generation termination.

### EOS Token IDs by Use Case

| Use Case | EOS Token IDs | Source |
|----------|---------------|--------|
| Standard Generation | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | FIM examples |
| Instruct Chat | Default tokenizer EOS | Instruct examples |
| Repository-level | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | Repository examples |

```mermaid
graph LR
    subgraph "Special Tokens"
        FIM_PREFIX["<|fim_prefix|>"]
        FIM_SUFFIX["<|fim_suffix|>"]
        FIM_MIDDLE["<|fim_middle|>"]
        REPO_NAME["<|repo_name|>"]
        FILE_SEP["<|file_sep|>"]
    end
    
    subgraph "EOS Configuration"
        EOS_TOKEN_IDS["eos_token_ids"]
        GENERATION_CONFIG["generation config"]
    end
    
    subgraph "Use Cases"
        FIM_TASK["Fill-in-Middle"]
        REPO_TASK["Repository-level"]
        CHAT_TASK["Chat/Instruct"]
    end
    
    FIM_PREFIX --> FIM_TASK
    FIM_SUFFIX --> FIM_TASK
    FIM_MIDDLE --> FIM_TASK
    
    REPO_NAME --> REPO_TASK
    FILE_SEP --> REPO_TASK
    
    EOS_TOKEN_IDS --> GENERATION_CONFIG
    GENERATION_CONFIG --> FIM_TASK
    GENERATION_CONFIG --> REPO_TASK
```

Sources: [examples/Qwen2.5-Coder-fim.py:18](), [examples/Qwen2.5-Coder-repolevel.py:77](), [README.md:145]()

## Advanced Configuration Options

### Context Length Extension

For handling longer contexts beyond the default 32K tokens, YaRN configuration can be applied to extend the effective context length.

The YaRN configuration enables processing of texts up to 4x the original context length through rope scaling parameters.

Sources: [examples/Qwen2.5-Coder-Instruct.md:47-60]()

### Trust Remote Code

Recent model versions no longer require the `trust_remote_code=True` parameter, simplifying the loading process and improving security.

Sources: [examples/Qwen2.5-Coder-Instruct.py:5](), [examples/Qwen2.5-Coder.py:4]()

## Model Initialization Workflow

The complete model initialization process involves sequential steps that must be executed in the correct order to ensure proper model functionality.

```mermaid
sequenceDiagram
    participant Client
    participant AutoTokenizer
    participant AutoModelForCausalLM
    participant Device
    
    Client->>AutoTokenizer: from_pretrained(model_name)
    AutoTokenizer-->>Client: tokenizer instance
    
    Client->>AutoModelForCausalLM: from_pretrained(model_name, torch_dtype="auto", device_map="auto")
    AutoModelForCausalLM->>Device: Auto device placement
    Device-->>AutoModelForCausalLM: Device allocation
    AutoModelForCausalLM-->>Client: model instance
    
    Client->>AutoModelForCausalLM: eval()
    AutoModelForCausalLM-->>Client: model in eval mode
    
    Note over Client: Ready for inference
```

Sources: [README.md:64-96](), [examples/Qwen2.5-Coder-Instruct.py:6-7](), [examples/Qwen2.5-Coder.py:5-6]()

---

# Page: Text Generation and Chat Templates

# Text Generation and Chat Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document covers the conversational AI capabilities of Qwen3-Coder models, focusing on chat-based interactions using the `apply_chat_template()` system. It explains how to format conversations, configure generation parameters, and implement both streaming and non-streaming text generation patterns.

For information about Fill-in-the-Middle (FIM) code completion, see [Fill-in-the-Middle (FIM)](#3.3). For repository-level code completion using special tokens, see [Repository-level Code Completion](#3.4).

## Chat Template System Overview

Qwen3-Coder uses the ChatML template format to structure conversations between users and the assistant. The system converts message objects into properly formatted text that the model can understand and respond to appropriately.

### Chat Template Processing Flow

```mermaid
flowchart TD
    A[messages] --> B["apply_chat_template()"]
    B --> C["Formatted ChatML Text"]
    C --> D["tokenizer()"]
    D --> E["Input Token IDs"]
    E --> F["model.generate()"]
    F --> G["Generated Token IDs"]
    G --> H["tokenizer.batch_decode()"]
    H --> I["Response Text"]
    
    J["add_generation_prompt=True"] --> B
    K["tokenize=False"] --> B
    
    style B fill:#f9f9f9
    style F fill:#f9f9f9
```

*Sources: README.md:86-90, examples/Qwen2.5-Coder-Instruct.py:18-22*

### Message Structure and Role System

The chat system uses a structured message format where each message contains a `role` and `content` field:

| Role | Purpose | Usage |
|------|---------|-------|
| `system` | Sets context and behavior | Optional, defines assistant personality |
| `user` | User input/questions | Required, contains the user's request |
| `assistant` | Model responses | Automatically added by generation process |

The basic message structure follows this pattern:
```python
messages = [
    {"role": "system", "content": "You are Qwen, created by Alibaba Cloud. You are a helpful assistant."},
    {"role": "user", "content": "write a quick sort algorithm."}
]
```

*Sources: README.md:83-85, examples/Qwen2.5-Coder-Instruct.py:14-17*

## Basic Text Generation

### Core Generation Pipeline

```mermaid
flowchart LR
    A["AutoTokenizer.from_pretrained()"] --> B["AutoModelForCausalLM.from_pretrained()"]
    B --> C["apply_chat_template()"]
    C --> D["tokenizer()"]
    D --> E["model.generate()"]
    E --> F["batch_decode()"]
    
    G["messages list"] --> C
    H["generation parameters"] --> E
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

The `apply_chat_template()` function serves as the key interface between human-readable messages and model-compatible input format. It transforms the conversation history into ChatML format with proper special tokens.

Key parameters for `apply_chat_template()`:
- `tokenize=False`: Returns formatted string instead of token IDs
- `add_generation_prompt=True`: Adds `<|im_start|>assistant\n` prompt

*Sources: README.md:86-90, examples/Qwen2.5-Coder-Instruct.py:18-22*

### Generation Parameters

The `model.generate()` method accepts several important parameters for controlling output:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `max_new_tokens` | Maximum output length | 512, 2048, 65536 |
| `do_sample` | Enable sampling vs greedy | True/False |
| `temperature` | Randomness control | 0.1-1.0 |
| `top_p` | Nucleus sampling | 0.8-0.95 |

*Sources: README.md:95, examples/Qwen2.5-Coder-Instruct.py:29*

## Streaming Text Generation

### Streaming Architecture

```mermaid
flowchart TD
    A["TextIteratorStreamer"] --> B["Threading"]
    B --> C["model.generate()"]
    C --> D["Token Stream"]
    D --> E["Real-time Display"]
    
    F["generation_kwargs"] --> G["Thread.target"]
    G --> C
    
    H["for new_text in streamer"] --> E
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

Qwen3-Coder supports two streaming approaches:

1. **TextStreamer**: Direct output streaming
2. **TextIteratorStreamer**: Queue-based streaming for downstream applications

The `TextIteratorStreamer` approach provides more control and is suitable for applications requiring real-time text processing.

*Sources: examples/Qwen2.5-Coder-Instruct-stream.py:25-35, examples/Qwen2.5-Coder-Instruct.md:87-99*

### Streaming Implementation Pattern

The streaming pattern uses threading to handle generation in the background while providing real-time access to generated tokens:

1. Create `TextIteratorStreamer` with tokenizer configuration
2. Set up generation parameters including the streamer
3. Start generation in separate thread
4. Iterate over streamer to receive tokens as they are generated

*Sources: examples/Qwen2.5-Coder-Instruct-stream.py:27-35*

## ChatML Template Format

### Template Structure

The ChatML format uses special tokens to delineate different parts of the conversation:

```
<|im_start|>system
{system_message}
<|im_end|>
<|im_start|>user
{user_message}
<|im_end|>
<|im_start|>assistant
{assistant_response}
<|im_end|>
```

When `add_generation_prompt=True` is used, the template automatically adds `<|im_start|>assistant\n` to prompt the model to respond as the assistant.

*Sources: README.md:104, examples/Qwen2.5-Coder-Instruct.md:43*

### Model Variant Compatibility

Different Qwen3-Coder variants support chat templates:

| Model Variant | Chat Template Support | Primary Use Case |
|---------------|----------------------|------------------|
| `Qwen3-Coder-480B-A35B-Instruct` | ✅ Full ChatML | Conversational coding assistance |
| `Qwen3-Coder-30B-A3B-Instruct` | ✅ Full ChatML | Interactive code generation |
| Base models | ⚠️ Limited | Direct completion, not chat |

The instruct variants are specifically designed for chat-based interactions and include training for following the ChatML format.

*Sources: README.md:52-55, README.md:68*

## Response Processing and Decoding

### Token ID Processing

```mermaid
flowchart LR
    A["generated_ids"] --> B["Extract new tokens"]
    B --> C["Skip input tokens"]
    C --> D["batch_decode()"]
    D --> E["Final response"]
    
    F["input_ids"] --> B
    G["skip_special_tokens=True"] --> D
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
```

The response processing involves extracting only the newly generated tokens from the complete generation output:

1. The model returns both input and generated token IDs
2. Extract only the generated portion using list slicing
3. Decode with `skip_special_tokens=True` to clean up the output

*Sources: README.md:97-101, examples/Qwen2.5-Coder-Instruct.py:31-34*

### Multi-turn Conversation Handling

For multi-turn conversations, the message history must be maintained and passed to `apply_chat_template()` with the complete conversation context. Each new user message gets appended to the existing message list.

*Sources: README.md:105, examples/Qwen2.5-Coder-Instruct.md:44*

## Integration Considerations

### Memory and Performance

Chat-based generation typically requires more memory than simple completion due to:
- Conversation history storage
- Template processing overhead
- Potentially longer input sequences

The context window of 256K tokens allows for extensive conversation history and large code contexts within chat interactions.

*Sources: README.md:30*

### EOS Token Handling

For chat interactions, proper EOS (End of Sequence) token configuration ensures clean conversation boundaries and prevents runaway generation. The instruct models are trained with specific EOS token patterns for chat scenarios.

*Sources: README.md:155*

---

# Page: Fill-in-the-Middle (FIM)

# Fill-in-the-Middle (FIM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



## Purpose and Scope

This document explains the Fill-in-the-Middle (FIM) capability in Qwen3-Coder models, which enables code completion by inserting code segments that bridge gaps within a given code context. FIM allows the model to generate code that fits naturally between a prefix (code before the cursor) and suffix (code after the cursor).

For conversational code generation using chat templates, see [Text Generation and Chat Templates](#3.2). For multi-file context completion, see [Repository-level Code Completion](#3.4). For generation parameter tuning, see [Advanced Generation Parameters](#3.5).

---

## FIM Concept and Special Tokens

Fill-in-the-Middle (FIM) is a code completion task that requires inserting code segments to complete a given context. Unlike standard left-to-right generation, FIM provides both preceding code (prefix) and following code (suffix), asking the model to generate the middle portion.

### Special Tokens

Qwen3-Coder uses three special tokens to structure FIM prompts:

| Token | Purpose | Position in Prompt |
|-------|---------|-------------------|
| `<|fim_prefix|>` | Marks the beginning of code before the insertion point | First |
| `<|fim_suffix|>` | Marks the beginning of code after the insertion point | Second |
| `<|fim_middle|>` | Signals the model to generate the middle portion | Third (final) |

The standard FIM prompt structure follows the format from "Efficient Training of Language Models to Fill in the Middle" (Bavarian et al., 2022):

```
<|fim_prefix|>{prefix_code}<|fim_suffix|>{suffix_code}<|fim_middle|>
```

### FIM Workflow Diagram

```mermaid
graph LR
    subgraph Input["FIM Input Structure"]
        A["prefix_code<br/>(before cursor)"]
        B["suffix_code<br/>(after cursor)"]
    end
    
    subgraph Prompt["Formatted Prompt"]
        C["&lt;|fim_prefix|&gt;"]
        D["prefix content"]
        E["&lt;|fim_suffix|&gt;"]
        F["suffix content"]
        G["&lt;|fim_middle|&gt;"]
    end
    
    subgraph Model["Model Processing"]
        H["AutoModelForCausalLM.generate()"]
        I["tokenizer.decode()"]
    end
    
    subgraph Output["Generated Output"]
        J["middle_code<br/>(inserted content)"]
    end
    
    A --> C
    A --> D
    B --> E
    B --> F
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
```

**Sources:** [README.md:111-120](), [examples/Qwen2.5-Coder.md:33-39]()

---

## Basic FIM Usage with Base Models

### Token Configuration

FIM generation requires specific end-of-sequence (EOS) token IDs to prevent premature termination. The model uses multiple special token IDs as stopping conditions:

```python
eos_token_ids = [151659, 151661, 151662, 151663, 151664, 151643, 151645]
```

These token IDs correspond to various special tokens including `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>`, `<|fim_pad|>`, `<|repo_name|>`, and `<|file_sep|>`.

### Implementation Pattern

The typical FIM workflow with base models involves:

1. Loading the model with `AutoModelForCausalLM.from_pretrained()`
2. Loading the tokenizer with `AutoTokenizer.from_pretrained()`
3. Constructing the FIM prompt with special tokens
4. Tokenizing the prompt with `tokenizer([input_text], return_tensors="pt")`
5. Generating with `model.generate()` using `eos_token_id` parameter
6. Decoding only the generated portion (excluding the prompt)

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant Generate as "model.generate()"
    
    User->>Tokenizer: from_pretrained("model_name")
    User->>Model: from_pretrained("model_name")
    
    User->>User: Construct FIM prompt<br/>with special tokens
    User->>Tokenizer: tokenizer([input_text])
    Tokenizer-->>User: model_inputs (token IDs)
    
    User->>Generate: generate(input_ids, max_new_tokens=512,<br/>eos_token_id=eos_token_ids)
    Generate-->>User: generated_ids
    
    User->>Tokenizer: decode(generated_ids[len(input_ids):])
    Tokenizer-->>User: output_text
```

### Example: Quicksort FIM Completion

The canonical FIM example demonstrates completing a list comprehension in a quicksort implementation. Given the prefix defining the function and pivot, and the suffix containing middle and right list comprehensions, the model generates the missing left list comprehension.

Prompt structure from [examples/Qwen2.5-Coder-fim.py:8-15]():
- Prefix: function definition up to pivot assignment
- Suffix: middle and right list comprehensions plus return statement
- Model generates: `left = [x for x in arr if x < pivot]`

**Sources:** [examples/Qwen2.5-Coder-fim.py:1-26](), [examples/Qwen2.5-Coder.md:42-68](), [README.md:109-161]()

---

## FIM with Instruct Models

### Chat Template Integration

Qwen3-Coder instruct models (e.g., `Qwen3-Coder-480B-A35B-Instruct`) support FIM through the chat template system. The FIM prompt is wrapped in a conversational structure using `tokenizer.apply_chat_template()`.

### Message Structure

FIM prompts for instruct models use a two-message format:

```python
messages = [
    {"role": "system", "content": "You are a code completion assistant."},
    {"role": "user", "content": input_text}  # input_text contains FIM tokens
]
```

The `input_text` field contains the standard FIM format with `<|fim_prefix|>`, `<|fim_suffix|>`, and `<|fim_middle|>` tokens.

### Instruct vs Base Model FIM

```mermaid
graph TB
    subgraph BaseModel["Base Model FIM"]
        A1["Raw FIM Prompt"]
        A2["Direct Tokenization"]
        A3["model.generate()"]
        A4["Output"]
        A1 --> A2
        A2 --> A3
        A3 --> A4
    end
    
    subgraph InstructModel["Instruct Model FIM"]
        B1["FIM Prompt in<br/>messages list"]
        B2["apply_chat_template()"]
        B3["ChatML formatted<br/>with FIM tokens"]
        B4["Tokenization"]
        B5["model.generate()"]
        B6["Output"]
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
        B5 --> B6
    end
    
    C["FIM supported in<br/>all Qwen3-Coder versions"]
    C -.-> BaseModel
    C -.-> InstructModel
```

### Key Differences

| Aspect | Base Model | Instruct Model |
|--------|-----------|----------------|
| **Prompt Format** | Direct FIM string | Messages with system/user roles |
| **Template Processing** | Not used | `apply_chat_template()` required |
| **System Prompt** | Not applicable | Can specify role (e.g., "code completion assistant") |
| **add_generation_prompt** | Not applicable | Set to `True` to add assistant prefix |

The instruct model approach from [README.md:141-152]() wraps the FIM prompt in a conversational context, allowing the model to leverage both its instruction-following capabilities and FIM training.

**Sources:** [README.md:109-161](), [examples/Qwen2.5-Coder.md:33-39]()

---

## Repository-Level FIM

### Combining FIM with Multi-File Context

Repository-level FIM extends basic FIM by providing context from multiple files in the same repository. This enables the model to understand cross-file dependencies and generate completions that are consistent with the broader codebase.

### Special Token Combination

Repository-level FIM combines two sets of special tokens:

1. **Repository tokens**: `<|repo_name|>` and `<|file_sep|>`
2. **FIM tokens**: `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>`

### Prompt Structure

```python
input_text = f'''<|repo_name|>{repo_name}
<|file_sep|>{file_path1}
{file_content1}
<|file_sep|>{file_path2}
{file_content2}
<|file_sep|>{file_path_with_fim}
<|fim_prefix|>{prefix_code}<|fim_suffix|>{suffix_code}<|fim_middle|>'''
```

The FIM tokens appear within the last file entry, indicating where code should be inserted in that specific file while maintaining awareness of other files in the repository.

### Repository-Level FIM Flow

```mermaid
graph TD
    subgraph RepoContext["Repository Context Files"]
        A["<|repo_name|>library-system"]
        B["<|file_sep|>library.py<br/>Book and Library classes"]
        C["<|file_sep|>student.py<br/>Student class"]
    end
    
    subgraph FIMTarget["Target File with FIM"]
        D["<|file_sep|>main.py"]
        E["<|fim_prefix|>imports + setup"]
        F["<|fim_suffix|>borrow/return logic"]
        G["<|fim_middle|>"]
    end
    
    subgraph ModelProcessing["Model Understanding"]
        H["Cross-file<br/>dependency analysis"]
        I["Library.find_book()<br/>method available"]
        J["Student.borrow_book()<br/>signature known"]
    end
    
    subgraph Generation["Generated Code"]
        K["book = library.find_book('1234567890')"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I
    H --> J
    I --> K
    J --> K
```

### Library System Example

The repository-level FIM example from [examples/Qwen2.5-Coder-repolevel-fim.py]() demonstrates completing a main function that uses classes defined in other files:

- **library.py**: Defines `Book` and `Library` classes with methods like `find_book(isbn)`
- **student.py**: Defines `Student` class with `borrow_book(book, library)` method
- **main.py**: Contains FIM tokens where the model must generate code that correctly uses methods from both classes

The model successfully generates `book = library.find_book("1234567890")` by understanding:
1. The `Library.find_book()` method signature from library.py
2. The need to retrieve a book before calling `student.borrow_book(book, library)`
3. The ISBN values added in the main function setup

**Sources:** [examples/Qwen2.5-Coder-repolevel-fim.py:1-108](), [examples/Qwen2.5-Coder.md:192-313]()

---

## Generation Parameters and Best Practices

### Critical Parameters for FIM

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `max_new_tokens` | 512-1024 | Controls maximum length of generated middle code |
| `do_sample` | `False` | Disables sampling for deterministic completion |
| `eos_token_id` | `[151659, 151661, ...]` | Specifies multiple stopping tokens |
| `skip_special_tokens` | `True` | Removes special tokens from decoded output |

### EOS Token Configuration

The `eos_token_id` parameter is crucial for FIM. Multiple token IDs are specified to handle various special tokens that should terminate generation:

From [examples/Qwen2.5-Coder-fim.py:18]():
```python
eos_token_ids = [151659, 151661, 151662, 151663, 151664, 151643, 151645]
```

For Qwen3-Coder models (README.md:155):
```python
eos_token_ids = [151659, 151661, 151662, 151663, 151664, 151643, 151645]
```

### Decoding Strategy

The output decoding must exclude the input prompt tokens to extract only the generated middle code:

```python
output_text = tokenizer.decode(
    generated_ids[len(model_inputs.input_ids[0]):], 
    skip_special_tokens=True
)
```

This pattern from [examples/Qwen2.5-Coder-fim.py:23]() ensures:
1. Only newly generated tokens are decoded
2. Special tokens are removed from the output
3. Clean code text is returned

### Model Compatibility

FIM is supported across all Qwen3-Coder model variants:
- **Base models**: Qwen2.5-Coder-32B, Qwen2.5-Coder-7B
- **Instruct models**: Qwen3-Coder-480B-A35B-Instruct, Qwen3-Coder-30B-A3B-Instruct
- **Quantized versions**: FP8 variants

The note from [README.md:113-115]() confirms: "It should be noted that FIM is supported in every version of Qwen3-Coder."

### Integration with Other Features

FIM can be combined with:
- **Repository-level context** (section 3.4): Provide multi-file awareness
- **Extended context via YaRN** (section 3.5): Handle longer code contexts
- **Streaming output** (section 3.5): Real-time generation display

**Sources:** [examples/Qwen2.5-Coder-fim.py:18-23](), [README.md:109-161](), [examples/Qwen2.5-Coder.md:33-68]()

---

## FIM Token Reference

### Token Specifications

```mermaid
graph LR
    subgraph Tokens["FIM Special Tokens"]
        A["<|fim_prefix|>"]
        B["<|fim_suffix|>"]
        C["<|fim_middle|>"]
        D["<|fim_pad|>"]
    end
    
    subgraph TokenIDs["Token IDs in eos_token_ids"]
        E["151659"]
        F["151661"]
        G["151662"]
        H["151663"]
        I["151664"]
    end
    
    subgraph Usage["Usage in Prompt"]
        J["Marks prefix start"]
        K["Marks suffix start"]
        L["Triggers generation"]
        M["Padding (internal)"]
    end
    
    A --> J
    B --> K
    C --> L
    D --> M
    
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

### Tokenizer Methods

Relevant tokenizer operations for FIM:
- `AutoTokenizer.from_pretrained()`: Load tokenizer with FIM token support
- `tokenizer([input_text], return_tensors="pt")`: Tokenize FIM-formatted prompt
- `tokenizer.decode(ids, skip_special_tokens=True)`: Decode output removing FIM tokens
- `tokenizer.apply_chat_template(messages)`: Format FIM prompt for instruct models

### Model Methods

Core model operations for FIM generation:
- `AutoModelForCausalLM.from_pretrained()`: Load model supporting FIM
- `model.generate(input_ids, max_new_tokens, eos_token_id)`: Generate middle code
- `model.eval()`: Set model to evaluation mode for inference

**Sources:** [examples/Qwen2.5-Coder-fim.py:1-26](), [examples/Qwen2.5-Coder-repolevel-fim.py:1-108](), [README.md:118-161]()

---

# Page: Repository-level Code Completion

# Repository-level Code Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



## Purpose and Scope

This document describes the repository-level code completion capability of Qwen3-Coder models, which allows the model to understand and generate code across multiple files within a repository context. This feature enables the model to leverage cross-file relationships, imported definitions, and project structure when completing code.

For single-file code insertion tasks, see [Fill-in-the-Middle (FIM)](#3.3). For conversational code generation with instructions, see [Text Generation and Chat Templates](#3.2).

**Sources:** [README.md:29-30](), [examples/Qwen2.5-Coder.md:70-80]()

## Overview

Repository-level code completion extends the model's context to include multiple files from the same codebase, enabling it to:

- Understand import statements and cross-file dependencies
- Generate code that correctly uses classes, functions, and variables defined in other files
- Complete code with awareness of the broader project structure
- Maintain consistency with established patterns across the repository

The model accepts a formatted prompt containing the repository name and multiple file contents, then generates completion that respects the multi-file context.

**Sources:** [examples/Qwen2.5-Coder.md:70-72](), [README.md:29-30]()

## Special Tokens

Repository-level code completion uses two special tokens to structure the input:

| Token | Purpose | Usage |
|-------|---------|-------|
| `<|repo_name|>` | Marks the repository name | Appears once at the beginning of the prompt |
| `<|file_sep|>` | Separates individual files | Precedes each file path and its content |

These tokens allow the model to distinguish between different files and understand the repository structure without requiring additional metadata.

**Sources:** [examples/Qwen2.5-Coder.md:72-79](), [examples/Qwen2.5-Coder-repolevel.py:9-38]()

## Prompt Format Structure

```mermaid
graph TD
    A["Input Prompt"] --> B["<|repo_name|> token"]
    B --> C["Repository Name"]
    C --> D["<|file_sep|> token"]
    D --> E["File Path 1"]
    E --> F["File Content 1"]
    F --> G["<|file_sep|> token"]
    G --> H["File Path 2"]
    H --> I["File Content 2"]
    I --> J["..."]
    J --> K["<|file_sep|> token"]
    K --> L["File Path N"]
    L --> M["File Content N (incomplete)"]
    M --> N["Model Generates Completion"]
    
    style A fill:#f9f9f9
    style N fill:#f9f9f9
```

**Prompt Format Construction:**

The general template for repository-level prompts follows this pattern:

```
<|repo_name|>{repository_name}
<|file_sep|>{file_path_1}
{file_content_1}
<|file_sep|>{file_path_2}
{file_content_2}
<|file_sep|>{file_path_n}
{file_content_n_incomplete}
```

The last file typically contains incomplete code that the model will complete, leveraging context from all previous files.

**Sources:** [examples/Qwen2.5-Coder.md:73-79](), [examples/Qwen2.5-Coder-repolevel.py:9-73]()

## Basic Usage Example

### Library System Example

The following example demonstrates repository-level completion with a three-file library management system:

```mermaid
graph LR
    subgraph "Repository: library-system"
        A["library.py<br/>Book class<br/>Library class"]
        B["student.py<br/>Student class<br/>borrow_book()<br/>return_book()"]
        C["main.py<br/>main() function<br/>(incomplete)"]
    end
    
    A -->|"defines Book"| C
    B -->|"defines Student"| C
    C -->|"imports from"| A
    C -->|"imports from"| B
    
    D["Model Context"] --> A
    D --> B
    D --> C
    E["Generated Code"] -.->|"completes"| C
```

### Code Flow

The example in [examples/Qwen2.5-Coder-repolevel.py:1-108]() demonstrates:

1. **Model Loading:** Standard transformers pattern using `AutoModelForCausalLM` and `AutoTokenizer`
2. **Prompt Construction:** Multi-file context with `<|repo_name|>` and `<|file_sep|>` tokens
3. **Generation:** Model completes the incomplete `main.py` file using context from `library.py` and `student.py`

### Key Code Entities

```mermaid
graph TD
    subgraph "Tokenizer and Model"
        T["AutoTokenizer.from_pretrained()"]
        M["AutoModelForCausalLM.from_pretrained()"]
    end
    
    subgraph "Input Construction"
        IT["input_text variable"]
        MI["model_inputs<br/>tokenizer() with return_tensors='pt'"]
    end
    
    subgraph "Generation"
        G["model.generate()"]
        ET["eos_token_ids<br/>[151659, 151661, ...]"]
        MNT["max_new_tokens=1024"]
    end
    
    subgraph "Output Processing"
        GI["generated_ids"]
        OT["output_text<br/>tokenizer.decode()"]
    end
    
    T --> IT
    M --> G
    IT --> MI
    MI --> G
    ET --> G
    MNT --> G
    G --> GI
    GI --> OT
```

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:1-82]()

### Implementation Details

The repository-level completion implementation follows these steps:

1. **Initialize tokenizer and model** [examples/Qwen2.5-Coder-repolevel.py:5-6]():
   ```python
   tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-32B")
   model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-Coder-32B", device_map="auto").eval()
   ```

2. **Construct multi-file prompt** [examples/Qwen2.5-Coder-repolevel.py:9-73]():
   - Begin with `<|repo_name|>library-system`
   - Add `library.py` with `Book` and `Library` classes
   - Add `student.py` with `Student` class
   - End with incomplete `main.py` that imports from the other files

3. **Tokenize input** [examples/Qwen2.5-Coder-repolevel.py:74]():
   ```python
   model_inputs = tokenizer([input_text], return_tensors="pt").to(device)
   ```

4. **Generate completion** [examples/Qwen2.5-Coder-repolevel.py:78]():
   - `max_new_tokens=1024` controls output length
   - `eos_token_ids` list ensures proper termination
   - `do_sample=False` for deterministic output

5. **Extract and decode output** [examples/Qwen2.5-Coder-repolevel.py:80-82]():
   - Slice to remove prompt tokens
   - Decode with `skip_special_tokens=True`
   - Split on `<|file_sep|>` to isolate generated code

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:1-108]()

### Expected Output

The model generates code that correctly uses the `find_book()` method from `Library` class and `borrow_book()` method from `Student` class, demonstrating cross-file understanding:

```python
book = library.find_book("1234567890")
if student.borrow_book(book, library):
    print(f"{student.name} borrowed {book.title}")
else:
    print(f"{student.name} could not borrow {book.title}")
```

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:85-102](), [examples/Qwen2.5-Coder.md:169-190]()

## Combining Repository-level with Fill-in-the-Middle

Repository-level code completion can be combined with FIM (Fill-in-the-Middle) to perform in-file code insertion while leveraging multi-file context.

### Combined Format

```mermaid
graph TD
    A["<|repo_name|> token"] --> B["Repository Name"]
    B --> C["<|file_sep|> token"]
    C --> D["Context File 1"]
    D --> E["<|file_sep|> token"]
    E --> F["Context File 2"]
    F --> G["<|file_sep|> token"]
    G --> H["Target File Path"]
    H --> I["<|fim_prefix|> token"]
    I --> J["Code Before Gap"]
    J --> K["<|fim_suffix|> token"]
    K --> L["Code After Gap"]
    L --> M["<|fim_middle|> token"]
    M --> N["Model Fills Middle"]
    
    style A fill:#f9f9f9
    style I fill:#e8f4f8
    style K fill:#e8f4f8
    style M fill:#e8f4f8
    style N fill:#f9f9f9
```

### Format Template

The combined format concatenates repository structure with FIM tokens:

```
<|repo_name|>{repository_name}
<|file_sep|>{context_file_path_1}
{context_file_content_1}
<|file_sep|>{context_file_path_2}
{context_file_content_2}
<|file_sep|>{target_file_path}
<|fim_prefix|>{prefix_code}<|fim_suffix|>{suffix_code}<|fim_middle|>
```

**Sources:** [examples/Qwen2.5-Coder.md:192-202](), [examples/Qwen2.5-Coder-repolevel-fim.py:9-92]()

### Implementation Example

The combined approach is demonstrated in [examples/Qwen2.5-Coder-repolevel-fim.py:1-108]():

**Structure:**
1. Repository context files: `library.py` and `student.py` [examples/Qwen2.5-Coder-repolevel-fim.py:11-59]()
2. Target file with FIM markers: `main.py` with `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>` [examples/Qwen2.5-Coder-repolevel-fim.py:60-92]()

The model generates only the missing code between prefix and suffix, using context from both the repository files and the surrounding code:

```python
book = library.find_book("1234567890")
```

This demonstrates understanding of:
- The `Library.find_book()` method from `library.py`
- The `library` variable from the prefix
- The need for a `book` variable required by the suffix

**Sources:** [examples/Qwen2.5-Coder-repolevel-fim.py:1-108](), [examples/Qwen2.5-Coder.md:203-313]()

## Generation Parameters

### EOS Token Configuration

Repository-level completion requires specific end-of-sequence token IDs to properly terminate generation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `eos_token_id` | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | Stops generation at file boundaries or natural completion points |
| `max_new_tokens` | `1024` (typical) | Controls maximum length of generated code |
| `do_sample` | `False` | Deterministic generation for code completion |

These token IDs ensure the model stops at appropriate boundaries such as file separators or completion markers.

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:77-78](), [examples/Qwen2.5-Coder-repolevel-fim.py:96-97]()

### Output Processing

```mermaid
graph LR
    A["model.generate()"] --> B["generated_ids"]
    B --> C["Slice: generated_ids[len(input_ids):]"]
    C --> D["tokenizer.decode()"]
    D --> E["output_text"]
    E --> F["split('<|file_sep|>')"]
    F --> G["Extract First Element"]
    G --> H["Final Completion"]
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
```

The output processing pipeline:

1. **Generate tokens** [examples/Qwen2.5-Coder-repolevel.py:78](): `model.generate()` produces full sequence including prompt
2. **Remove prompt tokens** [examples/Qwen2.5-Coder-repolevel.py:80](): Slice from `len(model_inputs.input_ids[0])`
3. **Decode to text** [examples/Qwen2.5-Coder-repolevel.py:80](): `tokenizer.decode()` with `skip_special_tokens=True`
4. **Extract completion** [examples/Qwen2.5-Coder-repolevel.py:82](): `split('<|file_sep|>')[0]` isolates the completed code

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:78-82](), [examples/Qwen2.5-Coder-repolevel-fim.py:97-101]()

## Advanced Usage Patterns

### Token Management

```mermaid
graph TD
    subgraph "Context Window: 256K tokens"
        A["Repository Files"]
        B["Target File Prefix"]
        C["Target File Suffix"]
        D["Reserved for Generation"]
    end
    
    A -->|"Consumes tokens"| E["Total Input Length"]
    B -->|"Consumes tokens"| E
    C -->|"Consumes tokens"| E
    E --> F["max_new_tokens"]
    F --> D
    
    G["Context Length Check"] --> E
    G --> H["Truncate or Select Files"]
    H -.->|"If exceeds 256K"| A
```

**Recommendations:**

1. **Context Length**: Qwen3-Coder supports up to 256K tokens natively [README.md:30](), extendable to 1M with YaRN
2. **File Selection**: Prioritize files with relevant definitions and imports for the completion task
3. **Token Budget**: Reserve sufficient tokens for generation output (typically 512-2048)
4. **File Ordering**: Place most relevant context files closest to the target file

**Sources:** [README.md:30](), [examples/Qwen2.5-Coder.md:70-80]()

### Cross-file Dependency Resolution

The model understands several types of cross-file relationships:

```mermaid
graph TD
    A["File A<br/>class Book:<br/>    def __init__()"] --> D["File C (target)<br/>book = library.find_book()"]
    B["File B<br/>class Library:<br/>    def find_book()"] --> D
    C["File C imports<br/>from library import Library<br/>from student import Student"] --> D
    
    D --> E["Model Resolves:<br/>- Library class location<br/>- find_book() signature<br/>- Book type for variable"]
```

**Supported Patterns:**
- Import statement resolution (`from X import Y`)
- Method signature inference from class definitions
- Type compatibility across modules
- Variable naming based on return types

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:9-73](), [examples/Qwen2.5-Coder.md:70-72]()

## Best Practices

### File Organization in Prompts

1. **Include dependencies first**: Place imported modules before the file that imports them
2. **Maintain logical order**: Follow the natural dependency graph of the codebase
3. **Use complete file contents**: Include full class/function definitions to avoid ambiguity
4. **Indicate file boundaries clearly**: Always use `<|file_sep|>` followed by the file path

**Example Structure:**
```
<|repo_name|>project-name
<|file_sep|>utils/helpers.py
[helper functions and utilities]
<|file_sep|>models/base.py
[base classes]
<|file_sep|>models/user.py
[user model using base classes and helpers]
<|file_sep|>main.py
[incomplete code to complete]
```

**Sources:** [examples/Qwen2.5-Coder.md:73-79](), [examples/Qwen2.5-Coder-repolevel.py:9-73]()

### Combining with Chat Templates

For instruction-following scenarios with repository context, use `apply_chat_template()` with repository-formatted content:

```python
messages = [
    {"role": "system", "content": "You are a code completion assistant."},
    {"role": "user", "content": repo_formatted_prompt}
]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
```

This pattern is shown in [README.md:141-151]() for FIM with chat templates and can be adapted for repository-level completion.

**Sources:** [README.md:141-151](), [examples/Qwen2.5-Coder-Instruct.md:18-28]()

### Generation Quality

To maximize completion quality:

- **Use `do_sample=False`** for deterministic, focused completions [examples/Qwen2.5-Coder-repolevel.py:78]()
- **Set appropriate `max_new_tokens`**: Too low truncates, too high may generate unnecessary code
- **Include comprehensive EOS tokens**: Prevents over-generation beyond natural stopping points [examples/Qwen2.5-Coder-repolevel.py:77]()
- **Provide sufficient context**: Include all files referenced by imports in the target file

**Sources:** [examples/Qwen2.5-Coder-repolevel.py:77-78](), [examples/Qwen2.5-Coder.md:159-163]()

## Model Compatibility

Repository-level code completion is supported by:

- **Qwen3-Coder-480B-A35B-Instruct** [README.md:52]()
- **Qwen3-Coder-30B-A3B-Instruct** [README.md:54]()
- **Qwen2.5-Coder series** (shown in examples) [examples/Qwen2.5-Coder-repolevel.py:5]()

Both instruct and base variants support this feature. Instruct models can combine it with chat templates for instruction-following repository completion tasks.

**Sources:** [README.md:50-55](), [README.md:114-115](), [examples/Qwen2.5-Coder-repolevel.py:5-6]()

---

# Page: Advanced Generation Parameters

# Advanced Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



## Purpose and Scope

This document details advanced generation parameters available when using Qwen3-Coder models through the `model.generate()` method. These parameters control output length, termination conditions, streaming behavior, context extension, and sampling strategies.

For basic model loading and initialization, see [Model Loading and Configuration](#3.1). For prompt formatting in different task modes, see [Text Generation and Chat Templates](#3.2), [Fill-in-the-Middle (FIM)](#3.3), and [Repository-level Code Completion](#3.4).

---

## Generation Parameters Overview

```mermaid
graph TB
    subgraph Input["Input Configuration"]
        A["model_inputs.input_ids"]
    end
    
    subgraph GenerationParams["model.generate() Parameters"]
        B["max_new_tokens<br/>Output length control"]
        C["eos_token_id/eos_token_ids<br/>Termination control"]
        D["do_sample<br/>Sampling vs greedy"]
        E["streamer<br/>TextStreamer/TextIteratorStreamer"]
        F["temperature, top_p<br/>Sampling parameters"]
        G["repetition_penalty<br/>Repetition control"]
    end
    
    subgraph Output["Output Configuration"]
        H["generated_ids"]
        I["Streaming text chunks"]
    end
    
    A --> GenerationParams
    B --> Output
    C --> Output
    D --> Output
    E --> I
    F --> Output
    G --> Output
```

**Sources:** [README.md:93-96](), [examples/Qwen2.5-Coder-Instruct.py:27-29](), [examples/Qwen2.5-Coder.md:1-392]()

---

## Output Length Control

### max_new_tokens Parameter

The `max_new_tokens` parameter controls the maximum number of tokens the model will generate, excluding the input prompt. This is the primary mechanism for limiting output length.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | int | None | Maximum number of new tokens to generate |

**Usage patterns across different model types:**

```mermaid
graph LR
    subgraph InstructModels["Instruct Models"]
        A["max_new_tokens=512<br/>to 65536"]
    end
    
    subgraph BaseModels["Base Models (FIM/Repo)"]
        B["max_new_tokens=512<br/>to 1024"]
    end
    
    subgraph vLLMUsage["vLLM SamplingParams"]
        C["max_tokens=1024<br/>Similar concept"]
    end
    
    InstructModels --> D["Long-form explanations<br/>Multi-file generation"]
    BaseModels --> E["Code completion<br/>Function bodies"]
    vLLMUsage --> F["Batched inference<br/>Serving scenarios"]
```

**Common values observed in the codebase:**

- **Instruct models:** 512-65536 tokens for conversational responses [README.md:95]()
- **Base models (FIM):** 512 tokens for code insertion [examples/Qwen2.5-Coder-fim.py:21]()
- **Repository-level:** 1024 tokens for cross-file completion [examples/Qwen2.5-Coder-repolevel.py:78]()
- **vLLM serving:** Configured via `max_tokens` in `SamplingParams` [examples/Qwen2.5-Coder.md:330]()

**Example:**
```python
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=65536  # Allow extensive code generation
)
```

**Sources:** [README.md:93-96](), [examples/Qwen2.5-Coder-Instruct.py:27-29](), [examples/Qwen2.5-Coder-fim.py:20-21](), [examples/Qwen2.5-Coder-repolevel.py:76-78](), [examples/Qwen2.5-Coder.md:328-330]()

---

## End-of-Sequence Token Control

### eos_token_id and eos_token_ids

End-of-sequence (EOS) tokens signal when the model should stop generating. Qwen3-Coder models use multiple special tokens as potential stopping points to handle different generation contexts (chat, FIM, repository-level).

```mermaid
graph TD
    subgraph EOSTokens["EOS Token IDs for Qwen2.5/Qwen3-Coder"]
        A["151659: Standard EOS"]
        B["151661: FIM suffix marker"]
        C["151662: FIM middle marker"]
        D["151663: FIM prefix marker"]
        E["151664: Repository marker"]
        F["151643: Chat end marker"]
        G["151645: Additional marker"]
    end
    
    subgraph Usage["Usage Patterns"]
        H["Base model FIM:<br/>[151659,151661,151662,<br/>151663,151664,151643,151645]"]
        I["Instruct model chat:<br/>Similar list"]
        J["Repository completion:<br/>Same list"]
    end
    
    EOSTokens --> Usage
```

**Token ID list definition across examples:**

The standard EOS token list appears consistently:
```python
eos_token_ids = [151659, 151661, 151662, 151663, 151664, 151643, 151645]
```

**Usage in generation:**
```python
generated_ids = model.generate(
    model_inputs.input_ids,
    max_new_tokens=512,
    eos_token_id=eos_token_ids  # Pass as list
)
```

| Model Type | EOS Token Configuration | File Reference |
|------------|------------------------|----------------|
| Qwen3-Coder Instruct | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | [README.md:155]() |
| Qwen2.5-Coder Base (FIM) | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | [examples/Qwen2.5-Coder-fim.py:18]() |
| Qwen2.5-Coder Repository | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | [examples/Qwen2.5-Coder-repolevel.py:77]() |
| Qwen2.5-Coder Base | `[151664, 151662, 151659, 151660, 151661, 151662, 151663, 151664, 151645, 151643]` | [examples/Qwen2.5-Coder.md:23]() |

**Note:** The exact EOS token list varies slightly between Qwen2.5-Coder and Qwen3-Coder due to tokenizer updates. Always use the token IDs from the model's tokenizer configuration.

**Sources:** [README.md:155](), [examples/Qwen2.5-Coder-fim.py:18](), [examples/Qwen2.5-Coder-repolevel.py:77](), [examples/Qwen2.5-Coder.md:23](), [examples/Qwen2.5-Coder-repolevel-fim.py:96]()

---

## Streaming Output

Streaming allows tokens to be processed as they are generated, rather than waiting for the entire sequence to complete. This is essential for interactive applications and real-time user feedback.

### TextStreamer

`TextStreamer` from the `transformers` library provides immediate console output as tokens are decoded.

```mermaid
graph LR
    A["model.generate()"] --> B["TextStreamer"]
    B --> C["tokenizer.decode()"]
    C --> D["print() to console<br/>Real-time output"]
    
    style B fill:#fff,stroke:#333,stroke-width:2px
```

**Configuration:**
```python
from transformers import TextStreamer

streamer = TextStreamer(
    tokenizer,
    skip_prompt=True,          # Don't re-print the input prompt
    skip_special_tokens=True   # Hide <|im_start|>, <|im_end|>, etc.
)

generated_ids = model.generate(
    model_inputs.input_ids,
    max_new_tokens=2048,
    streamer=streamer  # Pass streamer to generate()
)
```

**Behavior:**
- Tokens are printed to stdout as soon as they are decoded
- Useful for command-line interfaces
- Minimal latency between generation and display

**Sources:** [examples/Qwen2.5-Coder-Instruct.md:63-80](), [examples/Qwen2.5-Coder.md:356-372]()

### TextIteratorStreamer

`TextIteratorStreamer` provides programmatic access to generated tokens through a queue-based iterator interface, enabling asynchronous generation for web applications.

```mermaid
graph TB
    subgraph MainThread["Main Thread"]
        A["Create TextIteratorStreamer"]
        A --> B["Start generation thread"]
        B --> C["Iterate over streamer"]
        C --> D["Process/display tokens"]
        D --> C
    end
    
    subgraph GenerationThread["Background Thread"]
        E["model.generate()"]
        E --> F["Push tokens to queue"]
        F --> G["Signal completion"]
    end
    
    B --> E
    F --> C
```

**Implementation pattern:**
```python
from transformers import TextIteratorStreamer
from threading import Thread

# Create streamer
streamer = TextIteratorStreamer(
    tokenizer,
    skip_prompt=True,
    skip_special_tokens=True
)

# Prepare generation kwargs
generation_kwargs = dict(
    inputs=model_inputs.input_ids,
    streamer=streamer,
    max_new_tokens=2048
)

# Start generation in background thread
thread = Thread(target=model.generate, kwargs=generation_kwargs)
thread.start()

# Iterate over generated tokens in main thread
generated_text = ""
for new_text in streamer:
    generated_text += new_text
    print(new_text, end="")  # Or send to web socket, etc.
```

**Key differences from TextStreamer:**

| Feature | TextStreamer | TextIteratorStreamer |
|---------|--------------|---------------------|
| Output method | Direct print to console | Iterator yielding strings |
| Threading | Synchronous | Requires separate thread |
| Use case | CLI applications | Web servers, Gradio apps |
| Buffer control | No control | Full control via iteration |

**Sources:** [examples/Qwen2.5-Coder-Instruct.md:82-99](), [examples/Qwen2.5-Coder-Instruct-stream.py:1-36](), [examples/Qwen2.5-Coder.md:374-391]()

---

## Extended Context with YaRN

YaRN (Yet another RoPE extensioN method) enables Qwen3-Coder models to process sequences longer than their native training context length (256K tokens for Qwen3-Coder, 32K for Qwen2.5-Coder).

```mermaid
graph TD
    subgraph NativeContext["Native Context Length"]
        A["Qwen3-Coder: 256K tokens"]
        B["Qwen2.5-Coder: 32K tokens"]
    end
    
    subgraph YaRNConfig["YaRN Configuration"]
        C["rope_scaling config"]
        D["factor: 4.0"]
        E["type: yarn"]
        F["original_max_position_embeddings"]
    end
    
    subgraph ExtendedContext["Extended Context"]
        G["Qwen3-Coder: Up to 1M tokens"]
        H["Qwen2.5-Coder: Up to 128K tokens"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    D --> H
```

### Configuration Method

YaRN is enabled by modifying the model's `config.json` before loading:

```json
{
  "rope_scaling": {
    "factor": 4.0,
    "original_max_position_embeddings": 32768,
    "type": "yarn"
  }
}
```

**Configuration parameters:**

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `type` | RoPE scaling method | `"yarn"` |
| `factor` | Context length multiplier | `4.0` (for 4x extension) |
| `original_max_position_embeddings` | Native context length | `32768` (Qwen2.5), `262144` (Qwen3) |

**Effective context length calculation:**
```
extended_context = original_max_position_embeddings × factor
```

For Qwen2.5-Coder: `32768 × 4 = 131,072 tokens (~128K)`  
For Qwen3-Coder: `262144 × 4 = 1,048,576 tokens (~1M)`

### Performance Considerations

- **Memory usage:** Extended context requires proportionally more GPU memory
- **Inference speed:** Longer contexts increase attention computation time quadratically
- **Quality:** YaRN maintains generation quality better than naive position interpolation
- **Use case:** Essential for repository-level code understanding with many files

**Sources:** [examples/Qwen2.5-Coder-Instruct.md:46-61](), [README.md:30]()

---

## Sampling Parameters

Beyond the deterministic `do_sample=False` mode commonly shown in examples, Qwen3-Coder supports various sampling strategies for diverse generation behavior.

### Core Sampling Parameters

```mermaid
graph TB
    subgraph SamplingControl["Sampling Control"]
        A["do_sample=True<br/>Enable stochastic generation"]
    end
    
    subgraph TemperatureControl["Temperature"]
        B["temperature=0.7<br/>Higher = more random<br/>Lower = more focused"]
    end
    
    subgraph TopPControl["Nucleus Sampling"]
        C["top_p=0.8<br/>Consider tokens<br/>in top 80% cumulative probability"]
    end
    
    subgraph RepetitionControl["Repetition Penalty"]
        D["repetition_penalty=1.05<br/>Penalize repeated tokens"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E["Output Diversity"]
    C --> E
    D --> E
```

### Parameter Definitions

| Parameter | Type | Range | Effect |
|-----------|------|-------|--------|
| `do_sample` | bool | True/False | Enable probabilistic sampling vs greedy decoding |
| `temperature` | float | 0.0-2.0 | Controls randomness (0.0=greedy, 1.0=neutral, >1.0=creative) |
| `top_p` | float | 0.0-1.0 | Nucleus sampling threshold (0.8-0.95 typical) |
| `repetition_penalty` | float | 1.0-2.0 | Penalize token repetition (1.0=no penalty, >1.0=penalty) |

### Usage with vLLM

When using vLLM for serving, sampling parameters are configured through `SamplingParams`:

```python
from vllm import LLM, SamplingParams

# Define sampling strategy
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.8,
    repetition_penalty=1.05,
    max_tokens=1024,
    stop_token_ids=eos_token_ids
)

# Initialize LLM
llm = LLM(model="Qwen/Qwen3-Coder-480B-A35B-Instruct")

# Generate
outputs = llm.generate(prompts, sampling_params)
```

**vLLM-specific parameters:**

| Parameter | Description |
|-----------|-------------|
| `max_tokens` | Equivalent to `max_new_tokens` in transformers |
| `stop_token_ids` | Equivalent to `eos_token_id` in transformers |
| `tensor_parallel_size` | Number of GPUs for distributed inference |

### Recommended Settings by Task

**Code completion (deterministic):**
```python
do_sample=False  # Greedy decoding for consistent results
```

**Creative code generation:**
```python
do_sample=True
temperature=0.7
top_p=0.9
repetition_penalty=1.05
```

**Chatbot responses:**
```python
do_sample=True
temperature=0.8
top_p=0.8
repetition_penalty=1.05
```

**Sources:** [examples/Qwen2.5-Coder.md:321-346](), [examples/Qwen2.5-Coder.md:348-353]()

---

## Complete Generation Configuration Example

The following diagram shows how all parameters flow through the generation pipeline:

```mermaid
graph TB
    subgraph ModelSetup["1. Model Setup"]
        A["AutoModelForCausalLM.from_pretrained()"]
        B["AutoTokenizer.from_pretrained()"]
    end
    
    subgraph InputPrep["2. Input Preparation"]
        C["tokenizer.apply_chat_template()"]
        D["tokenizer() returns input_ids"]
    end
    
    subgraph GenerationCall["3. model.generate() Call"]
        E["input_ids"]
        F["max_new_tokens"]
        G["eos_token_id"]
        H["do_sample"]
        I["temperature, top_p"]
        J["repetition_penalty"]
        K["streamer (optional)"]
    end
    
    subgraph OutputProcessing["4. Output Processing"]
        L["generated_ids"]
        M["Slice: [len(input_ids):]"]
        N["tokenizer.decode()"]
        O["Final text"]
    end
    
    A --> E
    B --> C
    C --> D
    D --> E
    
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> O
    
    L --> M
    M --> N
    N --> O
```

**Complete example combining all parameters:**

```python
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer
from threading import Thread

# 1. Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-Coder-480B-A35B-Instruct")

# 2. Prepare input
messages = [{"role": "user", "content": "Write a sorting algorithm"}]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

# 3. Configure streaming
streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)

# 4. Generate with all parameters
eos_token_ids = [151659, 151661, 151662, 151663, 151664, 151643, 151645]

generation_kwargs = dict(
    inputs=model_inputs.input_ids,
    max_new_tokens=2048,
    eos_token_id=eos_token_ids,
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    repetition_penalty=1.05,
    streamer=streamer
)

thread = Thread(target=model.generate, kwargs=generation_kwargs)
thread.start()

# 5. Process streaming output
for new_text in streamer:
    print(new_text, end="", flush=True)

thread.join()
```

**Sources:** [README.md:70-102](), [examples/Qwen2.5-Coder-Instruct-stream.py:1-36](), [examples/Qwen2.5-Coder-Instruct.md:1-100]()

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/artifacts/app.css](demo/artifacts/app.css)
- [demo/artifacts/app.py](demo/artifacts/app.py)
- [demo/artifacts/config.py](demo/artifacts/config.py)
- [demo/artifacts/requirements.txt](demo/artifacts/requirements.txt)
- [demo/chatbot/app.py](demo/chatbot/app.py)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document showcases practical applications and real-world usage patterns of Qwen3-Coder models, demonstrating the various ways developers can leverage these models for code generation, completion, and interactive applications. For detailed information about model loading and configuration, see [Core Model Interface](#3). For training custom models on specific tasks, see [Fine-tuning and Training](#5).

## Code Generation Examples

The repository provides comprehensive examples demonstrating different code generation capabilities through the `examples/` directory. These examples showcase four primary usage modes: basic code completion, conversational instruction following, fill-in-the-middle completion, and repository-level understanding.

### Usage Pattern Architecture

```mermaid
flowchart TD
    subgraph "Input Types"
        A["Code Prompts"]
        B["Chat Messages"]  
        C["FIM Templates"]
        D["Repository Context"]
    end
    
    subgraph "Example Scripts"
        E["Qwen2.5-Coder.py<br/>Basic Completion"]
        F["Qwen2.5-Coder-Instruct.py<br/>Chat Mode"]
        G["Qwen2.5-Coder-Instruct-stream.py<br/>Streaming Chat"]
        H["Qwen2.5-Coder-fim.py<br/>Fill-in-Middle"]
        I["Qwen2.5-Coder-repolevel.py<br/>Repository Context"]
        J["Qwen2.5-Coder-repolevel-fim.py<br/>Repo + FIM"]
    end
    
    subgraph "Core Components"
        K["AutoTokenizer"]
        L["AutoModelForCausalLM"]
        M["apply_chat_template"]
        N["TextIteratorStreamer"]
    end
    
    A --> E
    B --> F
    B --> G
    C --> H
    D --> I
    D --> J
    
    E --> K
    E --> L
    F --> K
    F --> L
    F --> M
    G --> K
    G --> L
    G --> M
    G --> N
    H --> K
    H --> L
    I --> K
    I --> L
    J --> K
    J --> L
    
    style E fill:#e1f5fe
    style F fill:#e1f5fe
    style G fill:#e1f5fe
    style H fill:#f3e5f5
    style I fill:#fff3e0
    style J fill:#e8f5e8
```

**Sources:** [examples/Qwen2.5-Coder.py:1-19](), [examples/Qwen2.5-Coder-Instruct.py:1-37](), [examples/Qwen2.5-Coder-Instruct-stream.py:1-36](), [examples/Qwen2.5-Coder-fim.py:1-26](), [examples/Qwen2.5-Coder-repolevel.py:1-108](), [examples/Qwen2.5-Coder-repolevel-fim.py:1-108]()

### Basic Code Completion

The simplest usage pattern involves direct code completion where the model continues from a given prompt. The `Qwen2.5-Coder.py` example demonstrates this with a comment-based prompt that generates a quicksort algorithm implementation. This mode uses specific EOS token IDs to control generation termination.

### Conversational Code Generation

The instruction-following examples show how to use `apply_chat_template()` to format conversational exchanges with the model. The `Qwen2.5-Coder-Instruct.py` example formats messages with system and user roles, while `Qwen2.5-Coder-Instruct-stream.py` adds real-time streaming capabilities using `TextIteratorStreamer` for responsive user interactions.

### Fill-in-the-Middle Capabilities

The FIM examples demonstrate code insertion within existing contexts using special tokens `<|fim_prefix|>`, `<|fim_suffix|>`, and `<|fim_middle|>`. The `Qwen2.5-Coder-fim.py` example shows how to structure prompts for completing missing code segments within a quicksort function implementation.

### Repository-Level Understanding  

The repository-level examples showcase multi-file context understanding using `<|repo_name|>` and `<|file_sep|>` tokens. The `Qwen2.5-Coder-repolevel.py` example demonstrates a library management system spanning multiple Python files, while `Qwen2.5-Coder-repolevel-fim.py` combines repository context with FIM capabilities for targeted code insertion.

| Example Script | Primary Capability | Special Tokens | Output Control |
|---------------|-------------------|----------------|---------------|
| `Qwen2.5-Coder.py` | Basic completion | None | EOS token IDs |
| `Qwen2.5-Coder-Instruct.py` | Chat mode | ChatML template | `max_new_tokens` |
| `Qwen2.5-Coder-Instruct-stream.py` | Streaming chat | ChatML template | `TextIteratorStreamer` |
| `Qwen2.5-Coder-fim.py` | Fill-in-middle | `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>` | EOS token IDs |
| `Qwen2.5-Coder-repolevel.py` | Repository context | `<|repo_name|>`, `<|file_sep|>` | EOS token IDs |
| `Qwen2.5-Coder-repolevel-fim.py` | Repository + FIM | All above tokens | EOS token IDs |

**Sources:** [examples/Qwen2.5-Coder.py:10-18](), [examples/Qwen2.5-Coder-Instruct.py:13-36](), [examples/Qwen2.5-Coder-fim.py:8-25](), [examples/Qwen2.5-Coder-repolevel.py:9-82]()

## Interactive Demo Applications

The repository includes several interactive applications that demonstrate Qwen3-Coder's capabilities in real-world scenarios, ranging from simple web development to complex 3D simulations and games.

### Web Development Demonstrations

The README showcases multiple web development examples that highlight the model's ability to generate complete, functional web applications. These demonstrations span from physics simulations to interactive games, showing the model's versatility in creating browser-based applications.

```mermaid
flowchart LR
    subgraph "User Prompts"
        A["Physics Simulation Request"]
        B["Animation Requirements"]
        C["3D Graphics Specification"]
        D["Game Design Brief"]
    end
    
    subgraph "Generated Applications"
        E["Chimney Demolition Simulation<br/>three.js + cannon-es.js"]
        F["p5.js Interactive Animation<br/>Multicolor Effects"]
        G["3D Google Earth<br/>Terrain Mapping"]
        H["Typing Game<br/>WPM Testing"]
        I["Hypercube Animation<br/>Bouncing Ball Physics"]
        J["Solar System Simulation<br/>Orbital Mechanics"]
        K["DUET Game<br/>Neon Visual Effects"]
    end
    
    subgraph "Technologies Generated"
        L["HTML5 + CSS3"]
        M["JavaScript ES6+"]
        N["Three.js"]
        O["p5.js"]
        P["Canvas API"]
        Q["Physics Engines"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    D --> I
    D --> J
    D --> K
    
    E --> N
    E --> Q
    F --> O
    G --> N
    H --> L
    H --> M
    I --> P
    J --> N
    K --> L
    K --> M
    
    style E fill:#e1f5fe
    style F fill:#f3e5f5
    style G fill:#fff3e0
    style H fill:#e8f5e8
```

**Sources:** [README.md:164-337]()

### Gradio-Based Interactive Interfaces

The repository mentions integration with platforms like "Qwen Chat Web Dev" and support for interactive development environments. These interfaces provide real-time code generation and modification capabilities, allowing users to iteratively develop applications through natural language instructions.

### Platform Integration Examples

The examples demonstrate integration with various development platforms:

- **Qwen Chat Web Dev**: Used for complex 3D simulations and web application generation
- **Cline [act mode]**: Employed for interactive animations and game development  
- **Qwen-Code CLI**: Utilized for creative coding challenges and typing games

Each platform showcases different aspects of the model's capabilities, from physics-based simulations requiring detailed mathematical modeling to creative coding projects emphasizing visual design and user interaction.

**Sources:** [README.md:167-168](), [README.md:222-223](), [README.md:258-259]()

## Visual Documentation Assets

The repository includes comprehensive visual documentation through screenshots and video demonstrations that showcase the generated applications in action. These assets serve as proof-of-concept materials demonstrating the quality and functionality of code generated by Qwen3-Coder.

### Application Screenshots

The `assets/` directory contains demonstration images for each major use case:

- `usage_demo_example1.png`: Physics-based chimney demolition with particle effects
- `usage_demo_example2.png`: Multicolor interactive animation with dynamic visuals
- `usage_demo_example3.png`: 3D terrain mapping and navigation interface
- `usage_demo_example4.png`: Typing game with modern macaron-inspired design
- `usage_demo_example5.png`: Hypercube visualization with bouncing ball physics
- `usage_demo_example6.png`: Solar system simulation with orbital mechanics
- `usage_demo_example7.png`: DUET game with neon glow effects

Each screenshot demonstrates both the visual quality and functional complexity achievable through natural language prompts to the model.

### Video Demonstrations

The documentation references video files that show the applications in motion, providing dynamic proof of the generated code's functionality. These videos demonstrate real-time physics, user interactions, and animation smoothness.

| Application Type | Visual Assets | Key Features Demonstrated |
|-----------------|---------------|---------------------------|
| Physics Simulation | `usage_demo_example1.png` | Particle systems, collision detection, structural dynamics |
| Interactive Animation | `usage_demo_example2.png` | Color transitions, user input handling, visual effects |
| 3D Graphics | `usage_demo_example3.png` + `usage_demo_example5.png` | WebGL rendering, 3D transformations, camera controls |
| Game Development | `usage_demo_example4.png` + `usage_demo_example7.png` | Game mechanics, UI design, real-time feedback |
| Scientific Simulation | `usage_demo_example6.png` | Mathematical modeling, orbital mechanics, educational visualization |

**Sources:** [README.md:213-337](), [assets/usage_demo_example1.png](), [assets/usage_demo_example2.png](), [assets/usage_demo_example3.png](), [assets/usage_demo_example4.png](), [assets/usage_demo_example5.png](), [assets/usage_demo_example6.png](), [assets/usage_demo_example7.png]()

---

# Page: Code Generation Examples

# Code Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document demonstrates practical code generation scenarios using the Qwen3-Coder models through the transformers library. The examples cover instruction-based code generation, fill-in-the-middle (FIM), repository-level code completion, and high-performance inference patterns.

Qwen3-Coder models are primarily instruction-tuned and use chat templates for optimal performance. For model loading details, see [Model Loading and Configuration](3.1). For chat template usage, see [Text Generation and Chat Templates](3.2). For FIM capabilities, see [Fill-in-the-Middle (FIM)](3.3).

## Qwen3-Coder Generation Pipeline

The Qwen3-Coder generation system supports multiple modes through `AutoModelForCausalLM` and `AutoTokenizer` with chat template integration:

```mermaid
graph TB
    subgraph "Input Processing"
        A[UserPrompt] --> B["messages=[{role:user,content:prompt}]"]
        B --> C["tokenizer.apply_chat_template()"] 
        C --> D["tokenizer(text, return_tensors=pt)"]
    end
    
    subgraph "Generation Modes"
        E["Instruction Chat"]
        F["Fill-in-the-Middle"]
        G["Repository Context"]
        H["Function Calling"]
    end
    
    subgraph "Model Interface"
        I["AutoTokenizer.from_pretrained(Qwen3-Coder)"]
        J["AutoModelForCausalLM.from_pretrained()"]
        K["model.generate(max_new_tokens=65536)"]
    end
    
    subgraph "Output Processing"
        L["generated_ids[len(input_ids):]"]
        M["tokenizer.batch_decode(skip_special_tokens=True)"]
        N["response_text"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    
    K --> L
    L --> M
    M --> N
```

Sources: [README.md:70-102](), [README.md:118-161]()

## Qwen3-Coder Special Token Patterns

Qwen3-Coder uses updated special tokens and primarily operates through chat templates:

```mermaid
graph LR
    subgraph "Chat Template"
        A1["apply_chat_template()"] --> A2["ChatML format"]
        A2 --> A3["<|im_start|>assistant"]
    end
    
    subgraph "Fill-in-the-Middle"
        B1["<|fim_prefix|>"] --> B2["prefix_code"]
        B2 --> B3["<|fim_suffix|>"]
        B3 --> B4["suffix_code"] 
        B4 --> B5["<|fim_middle|>"]
    end
    
    subgraph "Repository Context"
        C1["<|repo_name|>"] --> C2["repository_name"]
        C2 --> C3["<|file_sep|>"]
        C3 --> C4["file_path"]
        C4 --> C5["file_content"]
    end
    
    subgraph "EOS Tokens"
        D1["[151659, 151661, 151662,"]
        D2["151663, 151664, 151643, 151645]"]
        D1 --> D2
    end
```

Sources: [README.md:86-90](), [README.md:119](), [README.md:155]()

## Instruction-based Code Generation

Qwen3-Coder models are instruction-tuned and use chat templates for optimal code generation. The basic pattern involves creating a message format and applying the chat template:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_new_tokens` | 65536 | Extended output length for code |
| `torch_dtype` | "auto" | Automatic precision selection |
| `device_map` | "auto" | Automatic GPU allocation |
| `eos_token_id` | `[151659, 151661, ...]` | Updated stop tokens for Qwen3 |

### Basic Usage Pattern

The implementation follows the chat-based approach:

1. Create message structure with `{"role": "user", "content": prompt}`
2. Apply chat template with `tokenizer.apply_chat_template()`
3. Generate using `model.generate()` with extended token limits
4. Extract response by slicing generated tokens after input length

Example prompt transformation:
```
"write a quick sort algorithm" → messages format → ChatML template → generation
```

The `apply_chat_template()` function converts messages to the ChatML format that Qwen3-Coder expects, adding the appropriate `<|im_start|>assistant\n` generation prompt.

Sources: [README.md:70-102]()

## Fill-in-the-Middle (FIM) with Chat Template

Qwen3-Coder supports FIM through chat templates with system prompts for code completion assistance. The FIM format uses the same special tokens but within a conversational context:

```
<|fim_prefix|>prefix_code<|fim_suffix|>suffix_code<|fim_middle|>
```

### FIM Implementation Pattern

The Qwen3-Coder FIM example demonstrates completing a `quicksort` function within a chat context:

1. **System Message**: `"You are a code completion assistant."`
2. **User Message**: Contains the FIM-formatted code
3. **Generation**: Model completes the middle section

### Example Structure

```mermaid
graph LR
    A["def quicksort(arr):"] --> B["if len(arr) <= 1: return arr"]
    B --> C["pivot = arr[len(arr) // 2]"]
    C --> D["<|fim_prefix|>"]
    D --> E["MISSING: left variable"]
    E --> F["<|fim_suffix|>"]
    F --> G["middle = [x for x in arr if x == pivot]"]
    G --> H["right = [x for x in arr if x > pivot]"]
    H --> I["return quicksort(left) + middle + quicksort(right)"]
    I --> J["<|fim_middle|>"]
```

The model generates: `left = [x for x in arr if x < pivot]` to complete the missing variable assignment that balances the quicksort partitioning logic.

Sources: [README.md:118-161]()

## Repository-level Code Generation

Qwen3-Coder supports repository-level understanding using `<|repo_name|>` and `<|file_sep|>` tokens to provide multi-file context. The format remains consistent but uses updated token IDs:

```
<|repo_name|>repository_name
<|file_sep|>file_path
file_content
<|file_sep|>file_path2
file_content2
```

### Repository Structure Example

The library-system example from the legacy examples demonstrates cross-file understanding:

```mermaid
graph TB
    subgraph "library-system Repository"
        A["<|repo_name|>library-system"]
        A --> B["<|file_sep|>library.py"]
        A --> C["<|file_sep|>student.py"] 
        A --> D["<|file_sep|>main.py"]
    end
    
    subgraph "library.py"
        E["class Book"] --> F["__init__, __str__"]
        G["class Library"] --> H["add_book(), find_book(), list_books()"]
    end
    
    subgraph "student.py"
        I["class Student"] --> J["borrow_book(), return_book()"]
    end
    
    subgraph "main.py - Generation Target"
        K["from library import Library"]
        K --> L["from student import Student"]
        L --> M["def main(): # Generate completion"]
    end
```

### Cross-file Method Resolution

The model demonstrates understanding of method signatures across files:

| Method Call | Defined In | Used In | Parameters |
|-------------|------------|---------|------------|
| `Library.find_book()` | `library.py:29-33` | `main.py` | `isbn` string |
| `Student.borrow_book()` | `student.py:45-50` | `main.py` | `book`, `library` objects |
| `Student.return_book()` | `student.py:52-57` | `main.py` | `book`, `library` objects |

The generation correctly produces: `book = library.find_book("1234567890")` followed by proper error handling for the borrow/return operations.

Sources: [examples/Qwen2.5-Coder-repolevel.py:9-82](), [examples/Qwen2.5-Coder.md:70-167]()

## Repository-level FIM

Repository-level FIM combines multi-file context awareness with precise code insertion. The format layers repository structure tokens with FIM completion tokens:

```
<|repo_name|>name<|file_sep|>path1
content1<|file_sep|>path2
<|fim_prefix|>prefix<|fim_suffix|>suffix<|fim_middle|>
```

### Contextual Code Completion

This approach enables sophisticated completions by:

1. **Multi-file Context**: Understanding classes, methods, and imports across files
2. **Precise Insertion**: Generating exact code needed at specific locations
3. **Cross-reference Resolution**: Maintaining consistency with dependencies

### Library System FIM Flow

```mermaid
graph TB
    subgraph "Repository Context Loading"
        A["<|repo_name|>library-system"] --> B["library.py: Book, Library classes"]
        B --> C["student.py: Student class"]
        C --> D["main.py: FIM target location"]
    end
    
    subgraph "FIM Pattern Application"
        E["<|fim_prefix|>setup code"] --> F["# Student borrows a book"]
        F --> G["<|fim_suffix|>validation code"]
        G --> H["<|fim_middle|>GENERATE"]
    end
    
    subgraph "Cross-file Resolution"
        I["Library.find_book(isbn)"] --> J["Student.borrow_book(book, library)"]
        J --> K["Generated: book = library.find_book('1234567890')"]
    end
```

The model generates the precise variable assignment `book = library.find_book("1234567890")` by understanding that:
- The `Library` class has a `find_book(isbn)` method that returns a `Book` object
- The `Student.borrow_book()` method expects a book object as first parameter
- The ISBN "1234567890" corresponds to "The Great Gatsby" from the setup code

Sources: [examples/Qwen2.5-Coder-repolevel-fim.py:10-107](), [examples/Qwen2.5-Coder.md:192-313]()

## Advanced Features and Applications

### Function Calling with Qwen3-Coder Tool Parser

Qwen3-Coder includes specialized function calling capabilities through the `qwen3coder_tool_parser.py`:

```mermaid
graph LR
    subgraph "Tool Integration"
        A["Natural Language Request"] --> B["Function Call Generation"]
        B --> C["qwen3coder_tool_parser.py"]
        C --> D["Structured Tool Execution"]
    end
    
    subgraph "Platform Support"  
        E["Qwen Code CLI"]
        F["CLINE"]
        G["Custom Agents"]
    end
    
    B --> E
    B --> F  
    B --> G
```

### Real-world Use Cases

The README demonstrates several complex applications:

| Use Case | Technologies | Features |
|----------|--------------|----------|
| 3D Building Demolition | `three.js`, `cannon-es.js` | Physics simulation, particle effects |
| Interactive Animation | `p5.js` | Real-time graphics, user interaction |
| 3D Google Earth | Terrain mapping APIs | Geospatial visualization |
| Typing Game | HTML5, CSS3, JavaScript | Keyboard input, scoring system |
| Hypercube Animation | WebGL, Canvas | 4D geometry projection |
| Solar System | Animation frameworks | Orbital mechanics simulation |
| DUET Game | Canvas, CSS animations | Game physics, collision detection |

### Token Updates for Qwen3

Qwen3-Coder introduces updated special tokens and token IDs for consistency with the Qwen3 series:

| Token Type | Qwen3-Coder Token IDs | Purpose |
|------------|----------------------|---------|
| EOS tokens | `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` | Generation termination |
| FIM tokens | `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>` | Code insertion |
| Repo tokens | `<|repo_name|>`, `<|file_sep|>` | Multi-file context |

Sources: [README.md:164-337](), [README.md:44-47]()

## Generation Parameters

All generation modes use consistent parameter patterns:

| Parameter | Values | Usage |
|-----------|--------|-------|
| `eos_token_id` | `[151664, 151662, 151659, ...]` | Stop generation tokens |
| `max_new_tokens` | 512-1024 | Maximum output length |
| `do_sample` | False | Deterministic vs. stochastic |
| `device_map` | "auto" | Automatic GPU allocation |

The `eos_token_ids` list includes special tokens that signal completion across different generation contexts. Token extraction uses slicing to exclude prompt tokens: `generated_ids[len(model_inputs.input_ids[0]):]`.

Sources: [examples/Qwen2.5-Coder.py:14-16](), [examples/Qwen2.5-Coder-fim.py:18-23](), [examples/Qwen2.5-Coder-repolevel.py:77-80]()

---

# Page: Interactive Demo Applications

# Interactive Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/artifacts/app.css](demo/artifacts/app.css)
- [demo/artifacts/app.py](demo/artifacts/app.py)
- [demo/artifacts/config.py](demo/artifacts/config.py)
- [demo/artifacts/requirements.txt](demo/artifacts/requirements.txt)
- [demo/chatbot/app.py](demo/chatbot/app.py)

</details>



This document describes the two Gradio-based web applications provided in the repository for demonstrating Qwen3-Coder capabilities: a conversational chatbot interface and an artifacts-based code generation application. Both applications provide user-friendly interfaces for interacting with Qwen2.5-Coder models via the DashScope API.

For programmatic usage examples using the transformers library directly, see [Code Generation Examples](#4.1). For information about model loading and inference configuration, see [Core Model Interface](#3).

## Overview

The repository includes two distinct demo applications:

| Demo | Location | Purpose | Key Features |
|------|----------|---------|--------------|
| **Chatbot** | `demo/chatbot/` | Multi-turn conversational interface | Model size selection, system prompt configuration, streaming responses |
| **Artifacts** | `demo/artifacts/` | Interactive code generation with live preview | HTML generation, visual sandbox, example templates |

Both demos share common architectural patterns:
- Gradio-based web interfaces
- DashScope API integration for model inference
- Streaming response support
- History management for multi-turn conversations
- System prompt customization

**Sources:** [demo/chatbot/app.py:1-153](), [demo/artifacts/app.py:1-208]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Chatbot Demo"
        CB_UI["Gradio Interface<br/>gr.Blocks, gr.Chatbot"]
        CB_Logic["Chat Logic<br/>model_chat()"]
        CB_History["History Management<br/>history_to_messages()"]
    end
    
    subgraph "Artifacts Demo"
        AR_UI["ModelScope Studio UI<br/>antd components, ms.Application"]
        AR_Logic["Code Generation<br/>generation_code()"]
        AR_Preview["Live Preview<br/>send_to_sandbox()"]
        AR_Config["Configuration<br/>config.py"]
    end
    
    subgraph "Shared Components"
        DS_API["DashScope API<br/>Generation.call()"]
        API_KEY["Environment Variable<br/>YOUR_API_TOKEN"]
        Model["qwen2.5-coder-32b-instruct"]
    end
    
    CB_UI --> CB_Logic
    CB_Logic --> CB_History
    CB_History --> DS_API
    
    AR_UI --> AR_Logic
    AR_Logic --> AR_Preview
    AR_Config --> AR_Logic
    AR_Logic --> DS_API
    
    DS_API --> API_KEY
    DS_API --> Model
    
    Model -.->|streaming response| CB_Logic
    Model -.->|streaming response| AR_Logic
```

**Sources:** [demo/chatbot/app.py:1-153](), [demo/artifacts/app.py:1-208]()

## Chatbot Demo

### Application Structure

The chatbot demo provides a traditional conversational interface for interacting with Qwen2.5-Coder models. It implements a Gradio-based UI with model selection, system prompt configuration, and conversation history management.

```mermaid
graph TD
    User["User Input<br/>textbox/Enter"]
    
    subgraph "UI Components"
        Radio["Model Selector<br/>gr.Radio (0.5B-32B)"]
        SysInput["System Prompt<br/>gr.Textbox"]
        Chatbot["Conversation Display<br/>gr.Chatbot"]
        Params["Generation Parameters<br/>temperature, top_p, max_length"]
    end
    
    subgraph "State Management"
        SysState["system_state<br/>gr.Textbox (hidden)"]
        History["chatbot history<br/>List[Tuple[str, str]]"]
    end
    
    subgraph "Core Functions"
        ModelChat["model_chat()<br/>lines 49-75"]
        HistToMsg["history_to_messages()<br/>lines 32-37"]
        MsgToHist["messages_to_history()<br/>lines 40-46"]
    end
    
    subgraph "API Layer"
        GenCall["Generation.call()<br/>lines 57-65"]
        Stream["streaming response<br/>lines 66-75"]
    end
    
    User --> ModelChat
    Radio --> ModelChat
    SysInput --> SysState
    SysState --> ModelChat
    Params --> ModelChat
    
    ModelChat --> HistToMsg
    HistToMsg --> GenCall
    GenCall --> Stream
    Stream --> MsgToHist
    MsgToHist --> History
    History --> Chatbot
```

**Sources:** [demo/chatbot/app.py:24-75](), [demo/chatbot/app.py:100-148]()

### Key Functions and Data Flow

#### Message Format Conversion

The application converts between two representations of conversation history:

```mermaid
graph LR
    subgraph "Gradio History Format"
        GH["List[Tuple[str, str]]<br/>[(user_msg, assistant_msg)]"]
    end
    
    subgraph "DashScope Message Format"
        DM["List[Dict[str, str]]<br/>[{role: SYSTEM/USER/ASSISTANT, content: str}]"]
    end
    
    GH -->|"history_to_messages()<br/>lines 32-37"| DM
    DM -->|"messages_to_history()<br/>lines 40-46"| GH
```

The `history_to_messages()` function [demo/chatbot/app.py:32-37]() prepends a system message and flattens the tuple-based history into a message list. The `messages_to_history()` function [demo/chatbot/app.py:40-46]() reverses this process by extracting system content and pairing user/assistant messages back into tuples.

**Sources:** [demo/chatbot/app.py:32-46]()

#### Streaming Response Handling

The `model_chat()` function [demo/chatbot/app.py:49-75]() implements the core conversational logic:

1. **Input Processing**: Accepts query, history, system prompt, and generation parameters
2. **Message Construction**: Converts history to message format and appends user query
3. **API Call**: Invokes `Generation.call()` with `stream=True` [demo/chatbot/app.py:57-65]()
4. **Response Streaming**: Yields incremental updates to the UI as tokens arrive [demo/chatbot/app.py:66-75]()
5. **Error Handling**: Raises HTTPError for non-OK status codes [demo/chatbot/app.py:73-75]()

Each yielded value updates three components: clears the input textbox, updates chatbot history, and refreshes the system display.

**Sources:** [demo/chatbot/app.py:49-75]()

#### UI Event Handlers

| Function | Lines | Purpose | Inputs | Outputs |
|----------|-------|---------|--------|---------|
| `clear_session()` | 24-25 | Reset conversation | None | Empty textbox and history |
| `modify_system_session()` | 27-30 | Update system prompt | system string | system_state, system_input, cleared history |
| `chiose_radio()` | 80-87 | Change model size | radio value, system | Updated header, chatbot, system values |

**Sources:** [demo/chatbot/app.py:24-87]()

### Model Selection and Configuration

The demo supports six Qwen2.5-Coder model sizes through a radio selector [demo/chatbot/app.py:104-106]():

- 0.5B, 1.5B, 3B, 7B, 14B, 32B

However, the actual API call always uses `qwen2.5-coder-32b-instruct` [demo/chatbot/app.py:58](). The radio selector updates the UI display but does not change the underlying model being called.

Generation parameters are configurable via sliders [demo/chatbot/app.py:124-127]():
- **temperature**: 0.0-1.0, default 0.5
- **top_p**: 0.6-1.0, default 0.9
- **max_length**: 512-8192, default 2048

**Sources:** [demo/chatbot/app.py:104-127]()

### Launch Configuration

The application launches with [demo/chatbot/app.py:147-148]():
- `queue(api_open=False, default_concurrency_limit=40)`: Enables request queuing with 40 concurrent users
- `launch(max_threads=5)`: Starts the server with 5 worker threads

**Sources:** [demo/chatbot/app.py:147-148]()

## Artifacts Demo

### Application Architecture

The artifacts demo generates complete HTML applications from natural language descriptions and displays them in a live preview panel. It uses ModelScope Studio components for a more sophisticated UI.

```mermaid
graph TB
    subgraph "Left Panel"
        Input["antd.InputTextarea<br/>User description"]
        SendBtn["antd.Button (send)<br/>line 99"]
        Examples["Demo Cards<br/>DEMO_LIST"]
        Settings["System Prompt Modal<br/>lines 117-126"]
        CodeBtn["Code Viewer Drawer<br/>lines 128-134"]
        HistoryBtn["History Drawer<br/>lines 136-141"]
    end
    
    subgraph "Right Panel"
        TabControl["antd.Tabs<br/>state_tab"]
        Empty["Empty State<br/>line 148"]
        Loading["Loading Spinner<br/>lines 149-150"]
        Sandbox["HTML Preview<br/>gr.HTML (sandbox)"]
    end
    
    subgraph "Core Logic"
        GenCode["generation_code()<br/>lines 158-198"]
        RemoveBlock["remove_code_block()<br/>lines 40-46"]
        SendSandbox["send_to_sandbox()<br/>lines 54-57"]
    end
    
    Input --> GenCode
    SendBtn --> GenCode
    Examples -->|demo_card_click| Input
    
    GenCode -->|streaming| CodeBtn
    GenCode -->|complete| RemoveBlock
    RemoveBlock --> SendSandbox
    SendSandbox --> Sandbox
    
    GenCode --> TabControl
    TabControl --> Empty
    TabControl --> Loading
    TabControl --> Sandbox
```

**Sources:** [demo/artifacts/app.py:79-207]()

### Code Generation Pipeline

The artifacts demo implements a three-stage generation pipeline:

```mermaid
stateDiagram-v2
    [*] --> Empty: Initial state
    Empty --> Loading: User clicks send
    Loading --> Loading: Streaming partial code
    Loading --> Render: Generation complete
    Render --> Loading: New generation
    
    note right of Empty
        antd.Empty
        "empty input"
    end note
    
    note right of Loading
        antd.Spin
        code_drawer open
        Streaming code to code_output
    end note
    
    note right of Render
        gr.HTML (sandbox)
        code_drawer closed
        Base64-encoded iframe
    end note
```

**Sources:** [demo/artifacts/app.py:146-193]()

### Key Functions

#### Code Extraction and Preview

**`remove_code_block(text)`** [demo/artifacts/app.py:40-46]()
- Extracts HTML from markdown code blocks using regex pattern `r'```html\n(.+?)\n```'`
- Returns stripped content if match found, otherwise returns original text
- Handles streaming responses that may include code fence markers

**`send_to_sandbox(code)`** [demo/artifacts/app.py:54-57]()
- Encodes HTML as base64: `base64.b64encode(code.encode('utf-8'))`
- Creates data URI: `f"data:text/html;charset=utf-8;base64,{encoded_html}"`
- Returns iframe embedding: `<iframe src="{data_uri}" width="100%" height="920px"></iframe>`
- Enables isolated preview without external file serving

**Sources:** [demo/artifacts/app.py:40-57]()

#### Generation Streaming

The `generation_code()` function [demo/artifacts/app.py:158-198]() orchestrates the generation pipeline:

1. **Message Preparation**: Converts history to messages with system prompt [demo/artifacts/app.py:163-164]()
2. **API Streaming Call**: 
   ```python
   gen = Generation.call(
       model="qwen2.5-coder-32b-instruct",
       messages=messages,
       result_format='message',
       stream=True
   )
   ```
3. **Progressive Updates**: 
   - During generation: Opens code drawer, shows loading state, streams code [demo/artifacts/app.py:189-193]()
   - On completion: Closes drawer, renders sandbox, updates history [demo/artifacts/app.py:181-187]()

Each yield updates multiple components simultaneously using dictionary syntax mapping Gradio components to values.

**Sources:** [demo/artifacts/app.py:158-198]()

### System Prompt Configuration

The system prompt is defined in `config.py` [demo/artifacts/config.py:25-30]() and instructs the model to:
- Act as a web development engineer
- Write complete, runnable code in a single code block
- Output only HTML without additional description
- Create artifacts (complete code snippets) rather than fragmented code blocks

The commented-out alternative prompt [demo/artifacts/config.py:1-24]() shows a more elaborate configuration for React/Ant Design applications, but the active prompt focuses on simpler HTML generation.

**Sources:** [demo/artifacts/config.py:1-30]()

### Example Templates

The `DEMO_LIST` configuration [demo/artifacts/config.py:32-54]() provides three example prompts:

| Index | Title | Description Summary |
|-------|-------|---------------------|
| 0 | "Qwen，Start！" | Purple button with 5-second countdown on click |
| 1 | "Spam with emojis!" | Click-triggered emoji physics with gravity and collision |
| 2 | "TODO list" | Task management with add/delete and purple theme |

The `demo_card_click()` handler [demo/artifacts/app.py:75-77]() extracts the description from the clicked card's index and populates the input field.

**Sources:** [demo/artifacts/config.py:32-54](), [demo/artifacts/app.py:75-77]()

### UI Layout and Styling

The application uses a two-column layout with Ant Design components [demo/artifacts/app.py:87-157]():

**Left Column (span=24, md=8)**:
- Header with animated Qwen logo
- Input textarea for descriptions
- Send and clear history buttons
- Example cards
- Settings section (system prompt, code viewer, history)
- Three modal/drawer components for settings, code view, and history

**Right Column (span=24, md=16)**:
- Render panel with simulated browser chrome
- Tabbed interface switching between empty/loading/render states
- HTML sandbox for live preview

Custom CSS [demo/artifacts/app.css:1-57]() provides:
- `.left_header`: Centered logo and title layout
- `.right_panel`: Border and rounded corners for preview area
- `.render_header`: Simulated browser controls with colored dots
- `.html_content`: Fixed 920px height for sandbox

**Sources:** [demo/artifacts/app.py:87-157](), [demo/artifacts/app.css:1-57]()

## Shared Infrastructure

### DashScope API Integration

Both demos authenticate using the `YOUR_API_TOKEN` environment variable [demo/chatbot/app.py:18-19](), [demo/artifacts/app.py:18-19]():

```python
YOUR_API_TOKEN = os.getenv('YOUR_API_TOKEN')
dashscope.api_key = YOUR_API_TOKEN
```

The `Generation.call()` method accepts:

| Parameter | Type | Purpose | Chatbot Value | Artifacts Value |
|-----------|------|---------|---------------|-----------------|
| `model` | str | Model identifier | "qwen2.5-coder-32b-instruct" | "qwen2.5-coder-32b-instruct" |
| `messages` | List[Dict] | Conversation history | From history_to_messages() | From history_to_messages() |
| `result_format` | str | Response format | "message" | "message" |
| `stream` | bool | Enable streaming | True | True |
| `temperature` | float | Sampling temperature | User-configurable (0.5) | Not specified (default) |
| `top_p` | float | Nucleus sampling | User-configurable (0.9) | Not specified (default) |
| `max_length` | int | Maximum tokens | User-configurable (2048) | Not specified (default) |

**Sources:** [demo/chatbot/app.py:57-65](), [demo/artifacts/app.py:166-169]()

### History Management Pattern

Both applications implement identical helper functions for history conversion:

```mermaid
graph LR
    subgraph "Chatbot Implementation"
        CB_H2M["history_to_messages()<br/>chatbot/app.py:32-37"]
        CB_M2H["messages_to_history()<br/>chatbot/app.py:40-46"]
    end
    
    subgraph "Artifacts Implementation"
        AR_H2M["history_to_messages()<br/>artifacts/app.py:24-29"]
        AR_M2H["messages_to_history()<br/>artifacts/app.py:32-37"]
    end
    
    subgraph "Common Logic"
        Logic["Prepend system message<br/>Flatten user/assistant pairs"]
    end
    
    CB_H2M -.-> Logic
    AR_H2M -.-> Logic
    CB_M2H -.-> Logic
    AR_M2H -.-> Logic
```

The chatbot version includes system message handling in both directions [demo/chatbot/app.py:40-46](), while the artifacts version only prepends system in `history_to_messages()` and strips it in the reverse [demo/artifacts/app.py:32-37]().

**Sources:** [demo/chatbot/app.py:32-46](), [demo/artifacts/app.py:24-37]()

## Setup and Deployment

### Dependencies

**Chatbot Requirements**:
- `gradio`: UI framework
- `dashscope`: DashScope API client (installed via `os.system('pip install dashscope')` [demo/chatbot/app.py:6]())

**Artifacts Requirements** [demo/artifacts/requirements.txt:1-2]():
- `dashscope`: API client
- `modelscope_studio~=1.0.0b`: Enhanced UI components

**Sources:** [demo/chatbot/app.py:6](), [demo/artifacts/requirements.txt:1-2]()

### Environment Configuration

Both applications require the `YOUR_API_TOKEN` environment variable set to a valid DashScope API key. Without this, the `Generation.call()` will fail authentication.

To run the chatbot demo:
```bash
export YOUR_API_TOKEN=your_api_key_here
python demo/chatbot/app.py
```

To run the artifacts demo:
```bash
cd demo/artifacts
pip install -r requirements.txt
export YOUR_API_TOKEN=your_api_key_here
python app.py
```

The artifacts demo uses SSR mode disabled [demo/artifacts/app.py:207]() and queuing with 20 concurrent requests [demo/artifacts/app.py:207]().

**Sources:** [demo/chatbot/app.py:147-152](), [demo/artifacts/app.py:207]()

### Concurrency Configuration

| Demo | Queue Limit | API Open | Max Threads | SSR Mode |
|------|-------------|----------|-------------|----------|
| Chatbot | 40 | False | 5 | Default (True) |
| Artifacts | 20 | Default (False) | Default | False |

The chatbot explicitly sets higher concurrency limits to handle more simultaneous conversations, while artifacts prioritizes lower concurrency for resource-intensive code generation.

**Sources:** [demo/chatbot/app.py:147-148](), [demo/artifacts/app.py:207]()

---

# Page: Fine-tuning and Training

# Fine-tuning and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/dpo/README.md](finetuning/dpo/README.md)
- [finetuning/dpo/configs/ds_config_zero1.json](finetuning/dpo/configs/ds_config_zero1.json)
- [finetuning/dpo/configs/ds_config_zero2.json](finetuning/dpo/configs/ds_config_zero2.json)
- [finetuning/dpo/configs/ds_config_zero3.json](finetuning/dpo/configs/ds_config_zero3.json)
- [finetuning/dpo/requirements.txt](finetuning/dpo/requirements.txt)
- [finetuning/dpo/scripts/dpo_qwencoder.sh](finetuning/dpo/scripts/dpo_qwencoder.sh)
- [finetuning/dpo/train.py](finetuning/dpo/train.py)
- [finetuning/dpo/utils.py](finetuning/dpo/utils.py)
- [finetuning/sft/binarize_data.py](finetuning/sft/binarize_data.py)
- [finetuning/sft/configs/default_offload_opt_param.json](finetuning/sft/configs/default_offload_opt_param.json)
- [finetuning/sft/configs/lora/adapter_config.json](finetuning/sft/configs/lora/adapter_config.json)
- [finetuning/sft/requirements.txt](finetuning/sft/requirements.txt)
- [finetuning/sft/scripts/merge_adapter.sh](finetuning/sft/scripts/merge_adapter.sh)
- [finetuning/sft/scripts/sft_qwencoder.sh](finetuning/sft/scripts/sft_qwencoder.sh)
- [finetuning/sft/scripts/sft_qwencoder_with_lora.sh](finetuning/sft/scripts/sft_qwencoder_with_lora.sh)
- [finetuning/sft/train.py](finetuning/sft/train.py)
- [finetuning/sft/utils/training_datasets.py](finetuning/sft/utils/training_datasets.py)
- [finetuning/sft/utils/utils.py](finetuning/sft/utils/utils.py)

</details>



This document covers the comprehensive fine-tuning and training framework for Qwen3-Coder models. The system supports multiple training methodologies including supervised fine-tuning (SFT), parameter-efficient fine-tuning with LoRA adapters, direct preference optimization (DPO), and distributed training with DeepSpeed integration.

For specific training methodologies, see [Supervised Fine-tuning (SFT)](#51), [Direct Preference Optimization (DPO)](#52), [Parameter-Efficient Fine-tuning (LoRA)](#53), and [Training Data and Datasets](#54). For model inference and deployment, see [Core Model Interface](#3).

## Training System Architecture

The fine-tuning system is built around a modular architecture that supports multiple training approaches and scales from single-GPU to multi-node distributed training.

### Training Pipeline Overview

```mermaid
graph TD
    subgraph "Data_Preparation"
        A["Raw JSONL Data"] --> B["binarize_data.py"]
        B --> C["SupervisedDataset"]
        B --> D["MMAPSupervisedDataset"] 
    end
    
    subgraph "Configuration"
        E["ModelArguments"] --> I["train.py"]
        F["DataArguments"] --> I
        G["TrainingArguments"] --> I
        H["PeftConfig"] --> I["train.py"]
    end
    
    subgraph "Training_Execution"
        I --> J["Trainer/CustomTrainer"]
        J --> K["DataCollatorForSupervisedDataset"]
        J --> L["LoggingCallback"]
        J --> M["SaveModelCallback"]
    end
    
    subgraph "Model_Output"
        J --> N["Model Checkpoints"]
        N --> O["Adapter Merging"]
        O --> P["Merged Models"]
    end
    
    C --> K
    D --> K
```

**Training Pipeline Architecture**

Sources: [finetuning/sft/train.py:203-244](), [finetuning/sft/train.py:215-219](), [finetuning/sft/binarize_data.py:169-187]()

### Core Training Components

The training system consists of several key components that handle different aspects of the fine-tuning process:

```mermaid
graph LR
    subgraph "Data_Processing"
        A["SupervisedDataset"] --> D["DataCollatorForSupervisedDataset"]
        B["MMAPSupervisedDataset"] --> D
        C["_tokenize_fn"] --> D
    end
    
    subgraph "Training_Infrastructure"
        D --> E["Trainer"]
        F["smart_tokenizer_and_embedding_resize"] --> E
        G["LoggingCallback"] --> E
        H["SaveModelCallback"] --> E
    end
    
    subgraph "Model_Management"
        E --> I["find_latest_checkpoint"]
        E --> J["get_peft_model"]
        K["PeftConfig"] --> J
        J --> L["Model with LoRA"]
    end
```

**Core Component Relationships**

Sources: [finetuning/sft/train.py:42-63](), [finetuning/sft/train.py:90-117](), [finetuning/sft/train.py:182-201](), [finetuning/sft/train.py:215-219]()

## Configuration Management

The training system uses three main configuration classes that define different aspects of the training process:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `ModelArguments` | Model loading and architecture settings | `model_name_or_path`, `use_flash_attention` |
| `DataArguments` | Training data configuration | `data_path` |
| `TrainingArguments` | Training hyperparameters and execution settings | `model_max_length`, `use_peft`, `peft_config_path`, `truncate_source` |

### Configuration Data Classes

The system defines configuration through dataclasses that extend the base transformers configuration:

```python
@dataclass
class ModelArguments:
    model_name_or_path: Optional[str] = field(default="facebook/opt-125m")
    use_flash_attention: bool = field(default=False, metadata={"help": "Whether to use Flash Attention."})

@dataclass
class DataArguments:
    data_path: str = field(default=None, metadata={"help": "Path to the training data."})

@dataclass
class TrainingArguments(transformers.TrainingArguments):
    cache_dir: Optional[str] = field(default=None)
    optim: str = field(default="adamw_torch")
    model_max_length: int = field(default=512)
    truncate_source: bool = field(default=False)
    use_peft: bool = field(default=False)
    peft_config_path: str = field(default=None)
```

Sources: [finetuning/sft/train.py:20-41]()

## Data Processing Pipeline

The training system supports multiple data formats and implements efficient data loading mechanisms for large-scale training.

### Data Format Requirements

Training data must follow the ChatML format structure:

```json
{
    "messages": [
        {"role": "system", "content": "You are Qwen, created by Alibaba Cloud."},
        {"role": "user", "content": "Write a regex expression"},
        {"role": "assistant", "content": "The regex expression is: [a-zA-Z]"}
    ]
}
```

### Data Preprocessing

The `binarize_data.py` script converts raw JSON data into tokenized formats for efficient training:

```mermaid
graph TD
    subgraph "Data_Preprocessing"
        A["Raw JSONL Data"] --> B["chatml_format_preprocess"]
        B --> C["Tokenized Data"]
        C --> D1["JSONL Format"]
        C --> D2["NPY Format"]
        C --> D3["Memory-mapped Format"]
    end
    
    subgraph "Memory_Mapping"
        D3 --> E1["input_ids.mmap"]
        D3 --> E2["labels.mmap"]
        D3 --> E3["lengths.mmap"]
    end
```

**Data Preprocessing Flow**

Sources: [finetuning/sft/binarize_data.py:24-102](), [finetuning/sft/binarize_data.py:169-187]()

### Dataset Classes

```mermaid
graph TD
    subgraph "Dataset_Types"
        A["SupervisedDataset"] --> D["DataCollatorForSupervisedDataset"]
        B["MMAPSupervisedDataset"] --> D
    end
    
    subgraph "Tokenization"
        C["_tokenize_fn"] --> D
        E["smart_tokenizer_and_embedding_resize"] --> F["Model"]
    end
    
    subgraph "Data_Collation"
        D --> G["input_ids"]
        D --> H["labels"] 
        D --> I["attention_mask"]
    end
    
    G --> J["Trainer"]
    H --> J
    I --> J
```

**Data Processing Flow**

The `DataCollatorForSupervisedDataset` handles batching and padding:

- Pads sequences using `tokenizer.pad_token_id`
- Sets labels padding to `IGNORE_INDEX = -100`
- Generates attention masks based on non-padding tokens

Sources: [finetuning/sft/train.py:65-86](), [finetuning/sft/train.py:90-117](), [finetuning/sft/utils/training_datasets.py:12-94]()

## Training Execution

### Trainer Implementation

The system uses a standard `Trainer` from Hugging Face Transformers with custom callbacks for enhanced logging and checkpoint management. For specific use cases, a `CustomTrainer` extends the base `Trainer` class to provide enhanced logging capabilities:

```python
class CustomTrainer(Trainer):
    def log(self, logs: Dict[str, float]) -> None:
        """
        Log `logs` on the various objects watching training.

        Subclass and override this method to inject custom behavior.

        Args:
            logs (`Dict[str, float]`):
                The values to log.
        """
        if self.state.epoch is not None:
            logs["epoch"] = self.state.epoch
        if self.args.include_num_input_tokens_seen:
            logs["num_input_tokens_seen"] = self.state.num_input_tokens_seen

        output = {**logs, **{"step": self.state.global_step}}
        self.state.log_history.append(output)
        self.control = self.callback_handler.on_log(self.args, self.state, self.control, logs)
```

### Training Callbacks

The system implements two primary callbacks for monitoring and checkpoint management:

| Callback | Function | Key Metrics |
|----------|----------|-------------|
| `LoggingCallback` | Performance monitoring | `tokens_per_second`, `loss`, `learning_rate`, `grad_norm` |
| `SaveModelCallback` | Checkpoint management | Saves model at specified intervals |

```mermaid
graph TD
    subgraph "Training_Loop"
        A["train.py"] --> B["Trainer.train()"]
        B --> C["Model Update"]
        C --> D["LoggingCallback"]
        C --> E["SaveModelCallback"]
    end
    
    subgraph "Metrics_Tracking"
        D --> F["tokens_per_second"]
        D --> G["loss"]
        D --> H["learning_rate"]
        D --> I["grad_norm"]
    end
    
    subgraph "Checkpoint_Management"
        E --> J["Save State"]
        E --> K["Save Model"]
    end
```

**Training Execution Flow**

Sources: [finetuning/sft/train.py:123-169](), [finetuning/sft/train.py:182-201](), [finetuning/sft/train.py:232-242]()

## Model Management and Deployment

### Checkpoint Handling

The system provides automatic checkpoint discovery and resumption:

```python
def find_latest_checkpoint(output_dir):
    if not os.path.exists(output_dir):
        return None
    checkpoints = [d for d in os.listdir(output_dir) if d.startswith("checkpoint-")]
    if not checkpoints:
        return None
    latest_checkpoint = max(checkpoints, key=lambda x: int(x.split("-")[-1]))
    return os.path.join(output_dir, latest_checkpoint)
```

### Adapter Merging

For LoRA-based fine-tuning, the system provides adapter merging capabilities:

```mermaid
graph LR
    A["Base Model"] --> D["merge_adapter.py"]
    B["LoRA Adapters"] --> D
    C["PeftConfig"] --> D
    D --> E["AutoPeftModelForCausalLM"]
    E --> F["merge_and_unload"]
    F --> G["Merged Model"]
    G --> H["save_pretrained"]
```

**Adapter Merging Process**

The merging process combines the base model with trained adapters:

1. Load `PeftConfig` from adapter directory
2. Initialize `AutoPeftModelForCausalLM` with adapter weights
3. Execute `merge_and_unload()` to combine parameters
4. Save the merged model with `save_pretrained()`

Sources: [finetuning/sft/train.py:171-179](), [finetuning/sft/merge_adapter.py:14-24]()

## Dependencies and Environment

The training system requires specific dependencies for optimal performance:

### Core Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| `torch` | 2.4.0 | Core PyTorch framework |
| `transformers` | 4.47.1 | Model loading and training |
| `peft` | 0.14.0 | Parameter-efficient fine-tuning |
| `deepspeed` | 0.14.5 | Distributed training optimization |
| `flash_attn` | 2.7.3 | Memory-efficient attention |

### Hardware Optimizations

The system supports several performance optimizations:

- **Flash Attention**: Enabled via `use_flash_attention` parameter
- **DeepSpeed Integration**: Automatic memory optimization and distributed training
- **Mixed Precision**: Supported through transformers training arguments
- **Gradient Checkpointing**: Available for memory-constrained environments

Sources: [finetuning/sft/requirements.txt:1-98](), [finetuning/sft/train.py:209-218]()

---

# Page: Supervised Fine-tuning (SFT)

# Supervised Fine-tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/sft/configs/lora/adapter_config.json](finetuning/sft/configs/lora/adapter_config.json)
- [finetuning/sft/requirements.txt](finetuning/sft/requirements.txt)
- [finetuning/sft/scripts/merge_adapter.sh](finetuning/sft/scripts/merge_adapter.sh)
- [finetuning/sft/scripts/sft_qwencoder.sh](finetuning/sft/scripts/sft_qwencoder.sh)
- [finetuning/sft/scripts/sft_qwencoder_with_lora.sh](finetuning/sft/scripts/sft_qwencoder_with_lora.sh)
- [finetuning/sft/train.py](finetuning/sft/train.py)
- [finetuning/sft/utils/training_datasets.py](finetuning/sft/utils/training_datasets.py)
- [finetuning/sft/utils/utils.py](finetuning/sft/utils/utils.py)

</details>



This document covers the supervised fine-tuning system for Qwen3-Coder models, including data preparation, training configuration, and execution workflows. The SFT pipeline enables adaptation of base models to specific downstream tasks through supervised learning on instruction-following datasets.

For Direct Preference Optimization training, see [DPO](#5.2). For parameter-efficient fine-tuning and adapter merging, see [PEFT and Adapter Merging](#5.3). For training data preparation, see [Training Data and Dataset Preparation](#5.4).

## System Architecture

The SFT system is built around the HuggingFace Transformers library with extensions for efficient training, distributed computing, and flexible data loading.

### Core Training Pipeline

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        A[ModelArguments] --> B[DataArguments]
        B --> C[TrainingArguments]
    end
    
    subgraph "Model Initialization"
        D["AutoModelForCausalLM.from_pretrained()"] --> E["get_peft_model()"]
        E --> F["smart_tokenizer_and_embedding_resize()"]
    end
    
    subgraph "Data Processing"
        G["make_supervised_data_module()"] --> H[SupervisedDataset]
        G --> I[MMAPSupervisedDataset] 
        G --> J[DataCollatorForSupervisedDataset]
    end
    
    subgraph "Training Execution"
        K[Trainer] --> L[LoggingCallback]
        K --> M[SaveModelCallback]
        K --> N["train()"]
    end
    
    C --> D
    C --> G
    D --> K
    H --> K
    I --> K
    J --> K
    
    N --> O["save_model()"]
```

**Sources**: [finetuning/sft/train.py:203-245]()

### Data Loading Architecture

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["*.jsonl files"] --> B["*.npy files"]
        B --> C["*.mmap files"]
    end
    
    subgraph "Dataset Classes"
        D[SupervisedDataset] --> E["torch.tensor conversion"]
        F[MMAPSupervisedDataset] --> G["np.memmap access"]
        H[BufferedJsonlDataset] --> I["streaming with buffer"]
    end
    
    subgraph "Data Processing"
        J["_tokenize_fn()"] --> K["truncate sequences"]
        K --> L["pad_sequence()"]
    end
    
    subgraph "Batch Formation"
        M[DataCollatorForSupervisedDataset] --> N["input_ids tensor"]
        M --> O["labels tensor"] 
        M --> P["attention_mask tensor"]
    end
    
    A --> D
    B --> D
    C --> F
    A --> H
    
    D --> J
    F --> J
    H --> J
    
    J --> M
    L --> M
```

**Sources**: [finetuning/sft/utils/training_datasets.py:12-94](), [finetuning/sft/train.py:65-86](), [finetuning/sft/train.py:91-106]()

## Configuration Classes

The training system uses three main configuration classes that extend HuggingFace's argument parsing system:

### ModelArguments

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | "facebook/opt-125m" | Path to pretrained model |
| `use_flash_attention` | bool | False | Enable Flash Attention optimization |

### DataArguments  

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data_path` | str | None | Path to training data file |

### TrainingArguments

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_max_length` | int | 512 | Maximum sequence length |
| `truncate_source` | bool | False | Whether to truncate long sequences |
| `use_peft` | bool | False | Enable parameter-efficient fine-tuning |
| `peft_config_path` | str | None | Path to PEFT configuration |

**Sources**: [finetuning/sft/train.py:20-41]()

## Dataset Implementations

### SupervisedDataset

The primary dataset class for in-memory training data loading:

```mermaid
flowchart LR
    A["data_path.jsonl/.npy"] --> B["utils.read_jsonl_file()"]
    B --> C["torch.tensor conversion"]
    C --> D["length filtering"]
    D --> E["__getitem__()"]
    E --> F["dict(input_ids, labels)"]
```

Key features:
- Supports `.jsonl` and `.npy` file formats
- Automatic sequence length filtering based on `model_max_length`
- Optional truncation with `truncate_source` parameter
- In-memory storage for fast access during training

**Sources**: [finetuning/sft/utils/training_datasets.py:12-39]()

### MMAPSupervisedDataset

Memory-mapped dataset for large-scale training data:

```mermaid
flowchart LR
    A[".mmap files"] --> B["np.memmap()"]
    B --> C["lazy loading"]
    C --> D["dynamic length retrieval"]
    D --> E["torch.tensor conversion"]
```

File structure requirements:
- `data.input_ids.mmap` - Input token sequences
- `data.labels.mmap` - Label sequences  
- `data.lengths.mmap` - Sequence lengths
- `*.shape.json` - Metadata files with shape information

**Sources**: [finetuning/sft/utils/training_datasets.py:42-93]()

### BufferedJsonlDataset

Streaming dataset with buffering for extremely large files:

```mermaid
flowchart LR
    A["large.jsonl"] --> B["random start position"]
    B --> C["buffer_size records"]
    C --> D["random.shuffle()"]
    D --> E["yield records"]
    E --> F["refill buffer"]
    F --> C
```

**Sources**: [finetuning/sft/utils/training_datasets.py:95-151]()

## Training Execution

### Main Training Function

The `train()` function orchestrates the entire training process:

```mermaid
flowchart TD
    A["parse_args_into_dataclasses()"] --> B["AutoModelForCausalLM.from_pretrained()"]
    B --> C{"use_peft?"}
    C -->|Yes| D["get_peft_model()"]
    C -->|No| E["AutoTokenizer.from_pretrained()"]
    D --> E
    E --> F["add_special_tokens()"]
    F --> G["make_supervised_data_module()"]
    G --> H["Trainer()"]
    H --> I["trainer.train()"]
    I --> J["trainer.save_model()"]
```

**Sources**: [finetuning/sft/train.py:203-245]()

### PEFT Integration

When `use_peft=True`, the system integrates LoRA adapters:

| Configuration | Value | Description |
|---------------|--------|-------------|
| `peft_type` | "LORA" | Adapter type |
| `r` | 8 | LoRA rank |
| `lora_alpha` | 32 | LoRA scaling parameter |
| `lora_dropout` | 0.1 | Dropout rate |
| `target_modules` | null | Auto-detect target modules |
| `task_type` | "CAUSAL_LM" | Task specification |

**Sources**: [finetuning/sft/configs/lora/adapter_config.json:1-29](), [finetuning/sft/train.py:215-219]()

### Custom Callbacks

The system includes specialized callbacks for monitoring and checkpointing:

#### LoggingCallback

Tracks training metrics including tokens per second calculation:

```mermaid
flowchart LR
    A["on_log()"] --> B["calculate tokens_processed"]
    B --> C["time_elapsed measurement"]
    C --> D["tokens_per_second = tokens/time"]
    D --> E["log_message output"]
```

#### SaveModelCallback

Handles checkpoint saving with distributed training awareness:

```mermaid
flowchart LR
    A["on_save()"] --> B["is_master()"]
    B -->|True| C["print checkpoint path"]
    B -->|False| D["silent operation"]
```

**Sources**: [finetuning/sft/train.py:123-169]()

## Distributed Training Configuration

### Shell Script Parameters

The training scripts support distributed execution with configurable parameters:

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `WORLD_SIZE` | Total number of processes | 1 |
| `MASTER_ADDR` | Master node address | localhost |
| `MASTER_PORT` | Communication port | 6105 |
| `NCCL_DEBUG` | NCCL debugging level | WARN |

### DeepSpeed Integration

The system integrates with DeepSpeed for memory optimization:

```bash
--deepspeed ./configs/default_offload_opt_param.json
```

### Batch Size Calculation

```mermaid
flowchart LR
    A["BATCH_SIZE=1024"] --> B["WORLD_SIZE"]
    A --> C["MICRO_BATCH_SIZE=4"]
    B --> D["GRAD_ACCU = BATCH_SIZE / WORLD_SIZE / MICRO_BATCH_SIZE"]
    C --> D
    D --> E["gradient_accumulation_steps"]
```

**Sources**: [finetuning/sft/scripts/sft_qwencoder_with_lora.sh:20-48]()

## Training Script Usage

### Basic SFT Training

```bash
./scripts/sft_qwencoder.sh <DATA_PATH> <PRETRAINED_MODEL> <OUTPUT_DIR>
```

### LoRA-enabled Training

```bash
./scripts/sft_qwencoder_with_lora.sh <DATA_PATH> <PRETRAINED_MODEL> <OUTPUT_DIR>
```

### Key Training Parameters

| Parameter | Value | Description |
|-----------|--------|-------------|
| `learning_rate` | 5e-5 | Base learning rate |
| `warmup_steps` | 100 | Linear warmup duration |
| `lr_scheduler_type` | "cosine" | Learning rate decay |
| `num_train_epochs` | 3 | Training epochs |
| `save_steps` | 100 | Checkpoint frequency |
| `bf16` | True | Mixed precision training |

**Sources**: [finetuning/sft/scripts/sft_qwencoder_with_lora.sh:39-76](), [finetuning/sft/scripts/sft_qwencoder.sh:38-73]()

## Utility Functions

### Data Processing Utilities

The system includes various utility functions for data manipulation:

#### Tokenization

```python
_tokenize_fn(strings, tokenizer) -> Dict
```

Tokenizes input strings with padding and truncation handling.

#### Smart Embedding Resize

```python
smart_tokenizer_and_embedding_resize(special_tokens_dict, tokenizer, model)
```

Resizes model embeddings when adding special tokens, initializing new embeddings with averages of existing ones.

**Sources**: [finetuning/sft/train.py:42-63](), [finetuning/sft/train.py:65-86]()

### File Processing

The `utils.py` module provides multiprocessing utilities for large file handling:

- `multi_read()` - Parallel JSONL file reading
- `read_jsonl_file()` - Sequential JSONL reading  
- `write_jsonl_file()` - JSONL file writing with chunking

**Sources**: [finetuning/sft/utils/utils.py:103-126](), [finetuning/sft/utils/utils.py:232-265]()

## Dependencies

Core dependencies for the SFT system:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.4.0 | Deep learning framework |
| `transformers` | 4.47.1 | Model implementations |
| `peft` | 0.14.0 | Parameter-efficient fine-tuning |
| `deepspeed` | 0.14.5 | Distributed training optimization |
| `datasets` | 3.2.0 | Data loading utilities |
| `flash_attn` | 2.7.3 | Flash Attention implementation |

**Sources**: [finetuning/sft/requirements.txt:1-98]()

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/dpo/README.md](finetuning/dpo/README.md)
- [finetuning/dpo/configs/ds_config_zero1.json](finetuning/dpo/configs/ds_config_zero1.json)
- [finetuning/dpo/configs/ds_config_zero2.json](finetuning/dpo/configs/ds_config_zero2.json)
- [finetuning/dpo/configs/ds_config_zero3.json](finetuning/dpo/configs/ds_config_zero3.json)
- [finetuning/dpo/requirements.txt](finetuning/dpo/requirements.txt)
- [finetuning/dpo/scripts/dpo_qwen2.5coder_1.5B.sh](finetuning/dpo/scripts/dpo_qwen2.5coder_1.5B.sh)
- [finetuning/dpo/scripts/dpo_qwencoder.sh](finetuning/dpo/scripts/dpo_qwencoder.sh)
- [finetuning/dpo/train.py](finetuning/dpo/train.py)
- [finetuning/dpo/utils.py](finetuning/dpo/utils.py)
- [finetuning/sft/binarize_data.py](finetuning/sft/binarize_data.py)
- [finetuning/sft/configs/default_offload_opt_param.json](finetuning/sft/configs/default_offload_opt_param.json)

</details>



This document covers the Direct Preference Optimization (DPO) training system for Qwen3-Coder models. DPO is used to align model outputs with human preferences by training the model to increase the likelihood of preferred responses while decreasing the likelihood of rejected responses. For information about supervised fine-tuning, see [Supervised Fine-tuning (SFT)](#5.1). For adapter merging after DPO training, see [Parameter-Efficient Fine-tuning and Adapter Merging](#5.3).

## System Architecture Overview

The DPO system is built on top of the TRL (Transformers Reinforcement Learning) library and integrates with DeepSpeed for distributed training. The system processes preference data in triplet format (prompt, chosen, rejected) and optimizes the model using the DPO loss function.

### DPO Training Architecture

```mermaid
flowchart TD
    subgraph "Data Input"
        A["Preference Dataset<br/>.jsonl or .mmap"]
        B["prompt, chosen, rejected<br/>triplets"]
    end
    
    subgraph "Model Components"
        C["AutoModelForCausalLM<br/>(Policy Model)"]
        D["AutoModelForCausalLM<br/>(Reference Model)"]
        E["AutoTokenizer<br/>(Chat Template)"]
    end
    
    subgraph "Training Pipeline"
        F["DPOTrainer<br/>(trl.trainer.DPOTrainer)"]
        G["DeepSpeed Integration<br/>(ZeRO Stage 3)"]
        H["Custom Callbacks<br/>(DPOLogCallback)"]
    end
    
    subgraph "Distributed Training"
        I["torchrun launcher"]
        J["Multi-GPU Training<br/>(NCCL Backend)"]
        K["Gradient Accumulation<br/>(Per-device batching)"]
    end
    
    A --> B
    B --> E
    E --> F
    C --> F
    D --> F
    F --> G
    F --> H
    G --> J
    I --> J
    J --> K
    
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

**Sources:** [finetuning/dpo/train.py:110-196](), [finetuning/dpo/scripts/dpo_qwencoder.sh:78-107]()

### DPO Loss Computation Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["Raw Preference Data<br/>{prompt, chosen, rejected}"]
        B["apply_chat_template<br/>(process_sample)"]
        C["Tokenized Triplets<br/>{prompt, chosen, rejected}"]
    end
    
    subgraph "Model Forward Pass"
        D["Policy Model Forward<br/>(chosen & rejected)"]
        E["Reference Model Forward<br/>(chosen & rejected)"]
        F["Log Probability Computation<br/>(chosen - rejected)"]
    end
    
    subgraph "Loss Calculation"
        G["DPO Loss Function<br/>(β * log_ratio)"]
        H["Backward Pass<br/>(Gradient Updates)"]
        I["Reward Metrics<br/>(rewards/rejected)"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
    G --> H
    G --> I
    
    style G fill:#f9f9f9
    style I fill:#f9f9f9
```

**Sources:** [finetuning/dpo/train.py:153-178](), [finetuning/dpo/train.py:39-46]()

## Training Pipeline Implementation

### Core Training Components

The DPO training system is implemented in the `train.py` module with several key components:

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Training Configuration | `TrainingArguments` | Extends `trl.ScriptArguments` with DPO-specific parameters |
| Data Processing | `process_sample` | Applies chat templates to preference data |
| Model Loading | `AutoModelForCausalLM.from_pretrained` | Loads both policy and reference models |
| Training Orchestration | `trl.trainer.DPOTrainer` | Manages DPO loss computation and optimization |
| Logging | `DPOLogCallback` | Custom callback for monitoring reward metrics |

**Sources:** [finetuning/dpo/train.py:25-36](), [finetuning/dpo/train.py:110-196]()

### Data Format Processing

The system supports two data formats for preference datasets:

#### JSONL Format Processing

```mermaid
flowchart TD
    subgraph "JSONL Input"
        A["Raw JSONL File<br/>{prompt, chosen, rejected}"]
        B["datasets.load_dataset<br/>('json', data_files)"]
        C["HuggingFace Dataset<br/>(train/test split)"]
    end
    
    subgraph "Chat Template Application"
        D["process_sample function<br/>(system prompt + user prompt)"]
        E["tokenizer.apply_chat_template<br/>(add_generation_prompt=True)"]
        F["Formatted Dataset<br/>{prompt, chosen, rejected}"]
    end
    
    subgraph "Training Ready"
        G["DPOTrainer Input<br/>(processed dataset)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    style E fill:#f9f9f9
```

**Sources:** [finetuning/dpo/train.py:139-178]()

#### MMAP Format Support

The system also supports memory-mapped datasets for large-scale training:

| Component | File Pattern | Purpose |
|-----------|--------------|---------|
| Prompt Data | `.prompt.input_ids.mmap` | Memory-mapped prompt tokens |
| Chosen Data | `.chosen.input_ids.mmap` | Memory-mapped chosen response tokens |
| Rejected Data | `.rejected.input_ids.mmap` | Memory-mapped rejected response tokens |
| Shape Metadata | `.shape.json` | Dataset dimension information |

**Sources:** [finetuning/dpo/train.py:48-100](), [finetuning/dpo/train.py:149-152]()

### Model Configuration

The DPO training uses dual model setup for computing preference-based losses:

```python
# Policy model (being trained)
model = transformers.AutoModelForCausalLM.from_pretrained(
    args.model_name_or_path,
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
)

# Reference model (frozen)
ref_model = transformers.AutoModelForCausalLM.from_pretrained(
    args.model_name_or_path,
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
)
```

**Sources:** [finetuning/dpo/train.py:118-128]()

## Configuration and Deployment

### Training Script Parameters

The main training script `dpo_qwencoder.sh` accepts the following key parameters:

| Parameter | Environment Variable | Default Value | Purpose |
|-----------|---------------------|---------------|---------|
| Data Path | `DATA_PATH` | `/path/to/processed/sft.jsonl` | Path to preference dataset |
| SFT Model | `SFT_MODEL` | Qwen2.5-Coder model path | Base model for DPO training |
| Output Directory | `OUTPUT_DIR` | Generated path | Checkpoint output location |
| Micro Batch Size | `MICRO_BATCH_SIZE` | 1 | Per-device batch size |
| Global Batch Size | `BATCH_SIZE` | 2048 | Total effective batch size |
| Learning Rate | `LR` | 3e-4 | Optimizer learning rate |
| Beta Parameter | `BETA` | 0.1 | DPO loss scaling factor |

**Sources:** [finetuning/dpo/scripts/dpo_qwencoder.sh:18-41](), [finetuning/dpo/scripts/dpo_qwencoder.sh:75-76]()

### DeepSpeed Integration

The system uses DeepSpeed ZeRO Stage 3 optimization for memory-efficient distributed training:

```mermaid
flowchart TD
    subgraph "DeepSpeed Configuration"
        A["ds_z3_offload_config.json<br/>(ZeRO Stage 3)"]
        B["Parameter Offloading<br/>(CPU + Pin Memory)"]
        C["Optimizer Offloading<br/>(CPU + Pin Memory)"]
    end
    
    subgraph "Distributed Setup"
        D["torchrun Launcher<br/>(Multi-node support)"]
        E["NCCL Backend<br/>(GPU Communication)"]
        F["Gradient Accumulation<br/>(BATCH_SIZE / WORLD_SIZE)"]
    end
    
    subgraph "Training Execution"
        G["DPOTrainer<br/>(with DeepSpeed)"]
        H["Model Checkpointing<br/>(save_steps=1000)"]
        I["TensorBoard Logging<br/>(report_to)"]
    end
    
    A --> B
    A --> C
    B --> G
    C --> G
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    
    style A fill:#f9f9f9
    style G fill:#f9f9f9
```

**Sources:** [finetuning/dpo/scripts/dpo_qwencoder.sh:64](), [finetuning/dpo/configs/ds_config_zero3.json:1-29]()

### Distributed Training Setup

The distributed training configuration is automatically computed based on available hardware:

```bash
GPUS_PER_NODE=$(python -c "import torch; print(torch.cuda.device_count());")
WORLD_SIZE=$(($GPUS_PER_NODE*$NNODES))
GRAD_ACCU=$(($BATCH_SIZE / $WORLD_SIZE / $MICRO_BATCH_SIZE))
```

**Sources:** [finetuning/dpo/scripts/dpo_qwencoder.sh:44-67]()

## Training Execution and Monitoring

### Training Command Structure

The complete training command uses `torchrun` for distributed execution:

```mermaid
flowchart LR
    subgraph "Launch Configuration"
        A["torchrun<br/>(Distributed Launcher)"]
        B["DISTRIBUTED_ARGS<br/>(nodes, ranks, ports)"]
    end
    
    subgraph "Training Arguments"
        C["train.py<br/>(Main Script)"]
        D["Model Arguments<br/>(model_name_or_path)"]
        E["Data Arguments<br/>(dataset_name, max_length)"]
        F["Training Arguments<br/>(epochs, steps, batch_size)"]
        G["DeepSpeed Config<br/>(deepspeed flag)"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    
    style C fill:#f9f9f9
```

**Sources:** [finetuning/dpo/scripts/dpo_qwencoder.sh:78-107]()

### Key Training Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_train_epochs` | 1 | Single epoch training |
| `max_steps` | 1000 | Maximum training steps |
| `save_steps` | 1000 | Checkpoint frequency |
| `lr_scheduler_type` | "cosine" | Learning rate scheduling |
| `bf16` | True | Mixed precision training |
| `truncate_source` | True | Source truncation for long sequences |

**Sources:** [finetuning/dpo/scripts/dpo_qwencoder.sh:85-106]()

### Logging and Monitoring

The system includes comprehensive logging through custom callbacks:

```python
class DPOLogCallback(transformers.TrainerCallback):
    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs is not None:
            logs["step"] = state.global_step
            self.logger.info(f"Step {state.global_step}: Rejected Rewards = {logs['rewards/rejected']}")
```

**Sources:** [finetuning/dpo/train.py:39-46](), [finetuning/dpo/utils.py:8-19]()

### System Requirements

The DPO training system requires specific dependencies as defined in the requirements:

| Package | Version | Purpose |
|---------|---------|---------|
| `transformers` | 4.47.1 | Core model and tokenizer support |
| `trl` | 0.16.0 | DPO trainer implementation |
| `deepspeed` | 0.14.4 | Distributed training optimization |
| `torch` | 2.4.0 | PyTorch backend |

**Sources:** [finetuning/dpo/requirements.txt:1-8]()

---

# Page: Parameter-Efficient Fine-tuning and Adapter Merging

# Parameter-Efficient Fine-tuning and Adapter Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/sft/README.md](finetuning/sft/README.md)
- [finetuning/sft/configs/lora/adapter_config.json](finetuning/sft/configs/lora/adapter_config.json)
- [finetuning/sft/merge_adapter.py](finetuning/sft/merge_adapter.py)
- [finetuning/sft/requirements.txt](finetuning/sft/requirements.txt)
- [finetuning/sft/scripts/merge_adapter.sh](finetuning/sft/scripts/merge_adapter.sh)
- [finetuning/sft/scripts/sft_qwencoder.sh](finetuning/sft/scripts/sft_qwencoder.sh)
- [finetuning/sft/scripts/sft_qwencoder_with_lora.sh](finetuning/sft/scripts/sft_qwencoder_with_lora.sh)
- [finetuning/sft/train.py](finetuning/sft/train.py)
- [finetuning/sft/utils/training_datasets.py](finetuning/sft/utils/training_datasets.py)
- [finetuning/sft/utils/utils.py](finetuning/sft/utils/utils.py)

</details>



## Purpose and Scope

This document covers parameter-efficient fine-tuning (PEFT) using LoRA adapters and the subsequent adapter merging process in the Qwen3-Coder training pipeline. PEFT allows fine-tuning large language models by training only a small number of adapter parameters rather than all model weights, significantly reducing memory requirements and training time while maintaining comparable performance.

For full-parameter supervised fine-tuning without adapters, see [Supervised Fine-tuning (SFT)](#5.1). For data preparation requirements, see [Training Data and Dataset Preparation](#5.4).

---

## PEFT Training Workflow

The PEFT training pipeline follows a three-stage process: configuration, training with adapters, and optional merging of adapters back into the base model for deployment.

```mermaid
graph TD
    A["Base Model<br/>(e.g., Qwen2.5-Coder-7B)"] --> B["PeftConfig.from_pretrained()<br/>Load LoRA configuration"]
    C["adapter_config.json<br/>LoRA hyperparameters"] --> B
    
    B --> D["get_peft_model()<br/>Wrap base model with adapters"]
    A --> D
    
    D --> E["PEFT Model<br/>Base weights frozen<br/>Adapter weights trainable"]
    
    F["Training Data<br/>.jsonl/.npy/.mmap"] --> G["Trainer.train()<br/>Update only adapter weights"]
    E --> G
    
    G --> H["Checkpoint Folder<br/>checkpoint-N/<br/>adapter_model.safetensors<br/>adapter_config.json"]
    
    H --> I["AutoPeftModelForCausalLM<br/>Load checkpoint with adapters"]
    A --> I
    
    I --> J["merge_and_unload()<br/>Merge adapters into base weights"]
    
    J --> K["Merged Model<br/>Single model file<br/>No adapter overhead"]
    
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style K fill:#f9f9f9
```

**PEFT Training and Merging Pipeline**: Base model is wrapped with LoRA adapters that are trained while base weights remain frozen. Trained adapters are saved as lightweight checkpoints and can optionally be merged back into the base model for inference.

Sources: [finetuning/sft/train.py:215-219](), [finetuning/sft/merge_adapter.py:14-24]()

---

## LoRA Configuration

LoRA (Low-Rank Adaptation) configuration is defined in JSON format and controls adapter behavior during training.

### Configuration Structure

The adapter configuration file specifies LoRA hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `peft_type` | `"LORA"` | Adapter type (LoRA vs other PEFT methods) |
| `r` | `8` | Rank of low-rank decomposition matrices |
| `lora_alpha` | `32` | Scaling factor for LoRA updates |
| `lora_dropout` | `0.1` | Dropout probability for LoRA layers |
| `target_modules` | `null` | Module names to apply LoRA (null = auto-detect) |
| `bias` | `"none"` | Whether to train bias parameters |
| `task_type` | `"CAUSAL_LM"` | Task type for model architecture |

The configuration is loaded from `configs/lora/adapter_config.json` and applied when `--use_peft True` is specified in training arguments.

```mermaid
graph LR
    A["adapter_config.json"] --> B["PeftConfig.from_pretrained()"]
    B --> C["LoRA Configuration Object"]
    
    C --> D["r=8<br/>Rank dimension"]
    C --> E["lora_alpha=32<br/>Scaling factor"]
    C --> F["lora_dropout=0.1<br/>Regularization"]
    C --> G["target_modules=null<br/>Auto-detect layers"]
    
    D --> H["get_peft_model()"]
    E --> H
    F --> H
    G --> H
    
    H --> I["PEFT-wrapped Model"]
```

**LoRA Configuration Loading**: Configuration parameters control adapter architecture and training behavior.

Sources: [finetuning/sft/configs/lora/adapter_config.json:1-29](), [finetuning/sft/train.py:215-216]()

---

## Training Script Integration

The training script `train.py` conditionally enables PEFT based on the `--use_peft` flag and `--peft_config_path` argument.

### PEFT Model Initialization

```mermaid
graph TD
    A["ModelArguments<br/>model_name_or_path"] --> B["AutoModelForCausalLM.from_pretrained()"]
    
    B --> C["Base Model Loaded"]
    
    D["TrainingArguments<br/>use_peft=True<br/>peft_config_path"] --> E{"Check use_peft"}
    
    C --> E
    
    E -->|False| F["Standard Fine-tuning<br/>All parameters trainable"]
    E -->|True| G["PeftConfig.from_pretrained()<br/>peft_config_path"]
    
    G --> H["model.enable_input_require_grads()<br/>Prepare for gradient computation"]
    
    C --> H
    
    H --> I["get_peft_model(model, peft_config)<br/>Wrap with LoRA adapters"]
    
    I --> J["model.print_trainable_parameters()<br/>Log parameter counts"]
    
    J --> K["PEFT Model Ready<br/>~0.1-1% parameters trainable"]
```

**PEFT Model Initialization in train.py**: Conditional wrapping of base model with adapters when PEFT is enabled.

The key implementation in [finetuning/sft/train.py:215-219]():

1. Load `PeftConfig` from the specified configuration directory
2. Enable gradient computation for input embeddings with `enable_input_require_grads()`
3. Wrap the base model using `get_peft_model()`
4. Print trainable parameter statistics

This approach trains only adapter weights (~millions of parameters) while freezing the base model (~billions of parameters), reducing memory usage by 80-90%.

Sources: [finetuning/sft/train.py:215-219](), [finetuning/sft/train.py:39-40]()

### Training Arguments

The LoRA training script `sft_qwencoder_with_lora.sh` adds PEFT-specific arguments:

| Argument | Value | Purpose |
|----------|-------|---------|
| `--use_peft` | `True` | Enable PEFT training mode |
| `--peft_config_path` | `./configs/lora` | Path to adapter configuration |
| `--learning_rate` | `5e-5` | Higher LR suitable for adapter training |
| `--per_device_train_batch_size` | `4` | Batch size per GPU (lower memory) |
| `--deepspeed` | `default_offload_opt_param.json` | DeepSpeed configuration for distributed training |

Sources: [finetuning/sft/scripts/sft_qwencoder_with_lora.sh:74-76]()

---

## Adapter Merging

After training, adapters can be merged back into the base model to create a standalone model without adapter overhead at inference time.

### Merge Process

```mermaid
graph TD
    A["Base Model Path<br/>Qwen2.5-Coder-7B"] --> B["merge_adapter()"]
    C["Adapter Checkpoint<br/>checkpoint-N/<br/>adapter_model.safetensors<br/>adapter_config.json"] --> B
    
    B --> D["PeftConfig.from_pretrained()<br/>Load adapter config"]
    C --> D
    
    D --> E["peft_config.base_model_name_or_path<br/>= base_model_path"]
    A --> E
    
    E --> F["AutoPeftModelForCausalLM<br/>.from_pretrained(adapter_dir)"]
    C --> F
    
    F --> G["PEFT Model<br/>Base + Adapters loaded"]
    
    G --> H["peft_model.merge_and_unload()<br/>progressbar=True"]
    
    H --> I["Merged Weights<br/>W = W_base + α * A * B"]
    
    I --> J["merged_model.save_pretrained()<br/>Save to output_path"]
    
    K["AutoTokenizer.from_pretrained()<br/>Copy tokenizer"] --> L["tokenizer.save_pretrained()<br/>Save to output_path"]
    A --> K
    
    J --> M["Merged Model Directory<br/>model.safetensors<br/>config.json<br/>tokenizer files"]
    L --> M
```

**Adapter Merging Process**: Adapters are merged into base weights using the LoRA formula, producing a single merged model.

The merging implementation in [finetuning/sft/merge_adapter.py:14-24]():

1. **Load Configuration**: `PeftConfig.from_pretrained(adapter_dir)` loads adapter metadata
2. **Set Base Path**: Update `base_model_name_or_path` to point to the original base model
3. **Load PEFT Model**: `AutoPeftModelForCausalLM` loads base model and applies adapter weights
4. **Merge**: `merge_and_unload()` computes merged weights: `W_merged = W_base + (lora_alpha/r) * LoRA_A * LoRA_B`
5. **Save**: Save merged model and tokenizer to output directory

Sources: [finetuning/sft/merge_adapter.py:14-24]()

### Batch Checkpoint Merging

The script also supports merging multiple checkpoints in a directory:

```mermaid
graph TD
    A["merge_all_checkpoint_with_adapter()"] --> B["os.walk(train_adapters_path)<br/>Find all checkpoint-N folders"]
    
    B --> C{"For each checkpoint"}
    
    C --> D["checkpoint-100/<br/>adapter files"]
    C --> E["checkpoint-200/<br/>adapter files"]
    C --> F["checkpoint-300/<br/>adapter files"]
    
    D --> G["merge_adapter()<br/>checkpoint-100"]
    E --> H["merge_adapter()<br/>checkpoint-200"]
    F --> I["merge_adapter()<br/>checkpoint-300"]
    
    G --> J["output/checkpoint-100/<br/>merged model"]
    H --> K["output/checkpoint-200/<br/>merged model"]
    I --> L["output/checkpoint-300/<br/>merged model"]
```

**Batch Checkpoint Merging**: Iterate through all checkpoints and merge each one separately.

The function [finetuning/sft/merge_adapter.py:6-12]() walks the checkpoint directory tree, identifies folders starting with `checkpoint-`, and merges each one to the output directory with the same folder structure.

Sources: [finetuning/sft/merge_adapter.py:6-12]()

---

## Checkpoint Structure

PEFT training produces lightweight checkpoints containing only adapter weights, while merged models contain full model weights.

### Adapter Checkpoint Layout

```
checkpoint-N/
├── adapter_config.json          # LoRA configuration
├── adapter_model.safetensors    # Adapter weights (~1-100 MB)
├── optimizer.pt                 # Optimizer state
├── rng_state.pth               # Random state for reproducibility
├── scheduler.pt                # LR scheduler state
└── trainer_state.json          # Training metrics
```

**Adapter Checkpoint**: Contains only trained adapter parameters, not full model weights. Typically 100-1000x smaller than full model checkpoints.

### Merged Model Layout

```
merged_model/
├── config.json                  # Model configuration
├── model.safetensors           # Full merged weights (~GB-TB)
├── generation_config.json      # Generation settings
├── tokenizer.json              # Tokenizer vocabulary
├── tokenizer_config.json       # Tokenizer configuration
└── special_tokens_map.json     # Special token mappings
```

**Merged Model**: Standard model directory with full weights after adapter merging. Can be loaded directly with `AutoModelForCausalLM` without PEFT.

Sources: [finetuning/sft/merge_adapter.py:14-24](), [finetuning/sft/train.py:240-242]()

---

## Shell Script Usage

### Training with LoRA

Execute PEFT training using the LoRA-specific script:

```bash
DATA_PATH="/path/to/processed/sft.jsonl"
PRETRAINED_MODEL="/path/to/Qwen2.5-Coder-7B"
OUTPUT_DIR="/path/to/checkpoints/lora_adapters"

bash ./scripts/sft_qwencoder_with_lora.sh \
    ${DATA_PATH} \
    ${PRETRAINED_MODEL} \
    ${OUTPUT_DIR}
```

The script [finetuning/sft/scripts/sft_qwencoder_with_lora.sh:51-76]() configures distributed training with:
- `PEFT_CONFIG_FOLDER="./configs/lora"` pointing to adapter configuration
- `--use_peft True` enabling PEFT mode
- `--peft_config_path ${PEFT_CONFIG_FOLDER}` specifying config location

Sources: [finetuning/sft/scripts/sft_qwencoder_with_lora.sh:34-76]()

### Merging Adapters

Merge trained adapters into the base model:

```bash
BASE_MODEL_PATH="/path/to/Qwen2.5-Coder-7B"
TRAIN_ADAPTERS_PATH="/path/to/checkpoints/lora_adapters"
OUTPUT_PATH="/path/to/merged_model"

bash ./scripts/merge_adapter.sh \
    ${BASE_MODEL_PATH} \
    ${TRAIN_ADAPTERS_PATH} \
    ${OUTPUT_PATH}
```

The script [finetuning/sft/scripts/merge_adapter.sh:1-11]() invokes `merge_adapter.py` which:
1. Merges all intermediate checkpoints (`checkpoint-N/`) individually
2. Merges the final checkpoint (root adapter directory)
3. Saves each merged model to corresponding output subdirectories

Sources: [finetuning/sft/scripts/merge_adapter.sh:1-11](), [finetuning/sft/merge_adapter.py:33-39]()

---

## Dependencies

PEFT training requires the following key packages from [finetuning/sft/requirements.txt:60]():

| Package | Version | Purpose |
|---------|---------|---------|
| `peft` | 0.14.0 | Parameter-efficient fine-tuning library |
| `transformers` | 4.51.0 | Model loading and training infrastructure |
| `deepspeed` | 0.14.5 | Distributed training optimization |
| `torch` | 2.4.0 | PyTorch framework |

The `peft` library provides the core functionality:
- `PeftConfig` for loading adapter configurations
- `get_peft_model()` for wrapping base models
- `AutoPeftModelForCausalLM` for loading trained adapters
- `merge_and_unload()` for combining adapters with base weights

Sources: [finetuning/sft/requirements.txt:60](), [finetuning/sft/requirements.txt:86](), [finetuning/sft/requirements.txt:14](), [finetuning/sft/requirements.txt:1]()

---

## Parameter Efficiency Analysis

PEFT dramatically reduces trainable parameters compared to full fine-tuning:

```mermaid
graph LR
    A["Base Model<br/>7B parameters"] --> B{"Training Mode"}
    
    B -->|"Full Fine-tuning"| C["7B trainable<br/>100% parameters<br/>~28GB memory"]
    
    B -->|"LoRA (r=8)"| D["~4M trainable<br/>0.057% parameters<br/>~3GB memory"]
    
    B -->|"LoRA (r=16)"| E["~8M trainable<br/>0.114% parameters<br/>~4GB memory"]
    
    style C fill:#ffcccc
    style D fill:#ccffcc
    style E fill:#ccffcc
```

**Memory Requirements by Training Mode**: PEFT reduces memory usage by 80-90% while maintaining performance.

When `get_peft_model()` is called, the model's `print_trainable_parameters()` method (invoked at [finetuning/sft/train.py:219]()) logs the reduction in trainable parameters. For a 7B parameter model with rank-8 LoRA:
- **Trainable parameters**: ~4 million (adapters only)
- **Total parameters**: ~7 billion (base + adapters)
- **Percentage trainable**: ~0.057%

This reduction enables training on consumer GPUs and faster iteration cycles during model development.

Sources: [finetuning/sft/train.py:215-219](), [finetuning/sft/configs/lora/adapter_config.json:22]()

---

# Page: Training Data and Dataset Preparation

# Training Data and Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/dpo/README.md](finetuning/dpo/README.md)
- [finetuning/dpo/configs/ds_config_zero1.json](finetuning/dpo/configs/ds_config_zero1.json)
- [finetuning/dpo/configs/ds_config_zero2.json](finetuning/dpo/configs/ds_config_zero2.json)
- [finetuning/dpo/configs/ds_config_zero3.json](finetuning/dpo/configs/ds_config_zero3.json)
- [finetuning/dpo/requirements.txt](finetuning/dpo/requirements.txt)
- [finetuning/dpo/scripts/dpo_qwencoder.sh](finetuning/dpo/scripts/dpo_qwencoder.sh)
- [finetuning/dpo/train.py](finetuning/dpo/train.py)
- [finetuning/dpo/utils.py](finetuning/dpo/utils.py)
- [finetuning/sft/binarize_data.py](finetuning/sft/binarize_data.py)
- [finetuning/sft/configs/default_offload_opt_param.json](finetuning/sft/configs/default_offload_opt_param.json)

</details>



This document covers the data preparation pipeline for fine-tuning Qwen3-Coder models, including data format specifications, preprocessing workflows, tokenization procedures, and dataset loading mechanisms. The system supports both Supervised Fine-tuning (SFT) and Direct Preference Optimization (DPO) training paradigms with multiple data formats optimized for different memory and performance requirements.

For information about the actual training processes that consume this prepared data, see [Supervised Fine-tuning (SFT)](#5.1) and [Direct Preference Optimization (DPO)](#5.2).

## Data Formats and Structure

The Qwen3-Coder training system supports multiple data formats to accommodate different use cases and performance requirements:

### Supported Data Formats

| Format | File Extension | Use Case | Memory Efficiency | Load Speed |
|--------|----------------|----------|-------------------|------------|
| JSONL | `.jsonl` | Development, small datasets | Low | Slow |
| NumPy | `.npy` | Medium datasets, cross-platform | Medium | Medium |
| Memory-mapped | `.mmap` | Large datasets, production | High | Fast |

### SFT Data Structure

SFT training data follows the ChatML conversation format with role-based messages:

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Write a Python function to calculate fibonacci numbers."},
    {"role": "assistant", "content": "def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)"}
  ],
  "only_last_turn_loss": true
}
```

### DPO Data Structure

DPO training requires preference pairs with prompt, chosen, and rejected responses:

```json
{
  "prompt": "Write a function to sort a list",
  "chosen": "def sort_list(lst):\n    return sorted(lst)",
  "rejected": "def sort_list(lst):\n    lst.sort()\n    return lst"
}
```

**Sources:** [finetuning/sft/binarize_data.py:24-103](), [finetuning/dpo/train.py:153-164](), [finetuning/dpo/README.md:17-25]()

## Data Preprocessing Pipeline

### Data Processing Flow

```mermaid
flowchart TD
    A["Raw JSONL Data"] --> B["chatml_format_preprocess"]
    B --> C["Tokenization"]
    C --> D{"Output Format?"}
    
    D -->|JSONL| E["write_jsonl_file"]
    D -->|NPY| F["convert_to_uint32/int32"]
    D -->|MMAP| G["save_mmap"]
    
    F --> H["NumPy Array Storage"]
    G --> I["Memory-mapped Files"]
    E --> J["JSONL Output"]
    
    K["Multi-worker Processing"] --> B
    L["Chunked File Reading"] --> B
    
    style B fill:#f9f
    style C fill:#f9f
```

The preprocessing pipeline uses multiprocessing for efficient handling of large datasets through the `multi_tasks_from_file` function, which splits files into chunks and processes them in parallel.

### Tokenization and Chat Template Processing

The `chatml_format_preprocess` function converts conversational data into tokenized sequences suitable for training:

```mermaid
flowchart LR
    A["Raw Messages"] --> B["Add Special Tokens"]
    B --> C["Apply Chat Template"]
    C --> D["Generate Input IDs"]
    C --> E["Generate Labels"]
    D --> F["Attention Mask"]
    E --> G["Loss Masking"]
    
    H["<|im_start|>"] --> B
    I["<|im_end|>"] --> B
    J["<|fim_prefix|>"] --> B
    K["<|repo_name|>"] --> B
```

The system uses specific ignore indices (`IGNORE_INDEX = -100`) to mask tokens that shouldn't contribute to the loss calculation, typically user inputs and system prompts.

**Sources:** [finetuning/sft/binarize_data.py:24-103](), [finetuning/sft/utils/utils.py:103-127](), [finetuning/sft/binarize_data.py:14-21]()

## Dataset Classes and Loading

### Dataset Class Hierarchy

```mermaid
classDiagram
    class Dataset {
        +__len__()
        +__getitem__(index)
    }
    
    class SupervisedDataset {
        +input_ids: List
        +labels: List
        +tokenizer: PreTrainedTokenizer
        +__init__(data_path, tokenizer, args)
    }
    
    class MMAPSupervisedDataset {
        +input_ids: memmap
        +labels: memmap  
        +lengths: memmap
        +model_max_length: int
        +__init__(data_path, tokenizer, args)
    }
    
    class BufferedJsonlDataset {
        +data_path: str
        +buffer_size: int
        +__iter__()
    }
    
    Dataset <|-- SupervisedDataset
    Dataset <|-- MMAPSupervisedDataset
    IterableDataset <|-- BufferedJsonlDataset
```

### Memory-Mapped Dataset Implementation

For large-scale training, the `MMAPSupervisedDataset` class provides efficient memory-mapped access to preprocessed data:

- **Input IDs**: Stored in `{path}.input_ids.mmap` 
- **Labels**: Stored in `{path}.labels.mmap`
- **Lengths**: Stored in `{path}.lengths.mmap`
- **Shape metadata**: JSON files with `n_samples` and `max_len`

The memory-mapped approach allows training on datasets larger than available RAM while maintaining fast access times.

**Sources:** [finetuning/sft/utils/training_datasets.py:12-40](), [finetuning/sft/utils/training_datasets.py:42-94](), [finetuning/sft/binarize_data.py:142-167]()

## Data Collation and Batching

### DataCollatorForSupervisedDataset

The `DataCollatorForSupervisedDataset` handles batching and padding for training:

```mermaid
flowchart LR
    A["Batch Instances"] --> B["Extract input_ids & labels"]
    B --> C["pad_sequence with tokenizer.pad_token_id"]
    B --> D["pad_sequence with IGNORE_INDEX"]
    C --> E["Generate attention_mask"]
    D --> F["Padded Labels"]
    E --> G["Training Batch"]
    F --> G
```

The collator ensures proper padding alignment and generates attention masks for efficient batch processing during training.

**Sources:** [finetuning/sft/train.py:91-107]()

## Data Preprocessing Commands

### Binarization Script Usage

The `binarize_data.py` script provides command-line data preprocessing:

```bash
python binarize_data.py \
    --input_path ./raw/sft.jsonl \
    --output_path ./processed/sft \
    --workers 64 \
    --chunk_size 107374182400 \
    --max_len 8192 \
    --tokenizer_path ./pretrained_models/qwen/Qwen2.5-Coder-7B/ \
    --save_format .mmap
```

### Multiprocessing Configuration

The preprocessing pipeline uses configurable multiprocessing through several utility functions:

- `multi_read`: Basic parallel file reading
- `multi_tasks_from_file`: Advanced task-based parallel processing  
- `read_file_from_position_with_chatml_format_processor`: ChatML-specific processing

**Sources:** [finetuning/sft/binarize_data.py:189-198](), [finetuning/sft/binarize_data.py:169-187](), [finetuning/sft/utils/utils.py:103-127]()

## DPO Data Preparation

### DPO Dataset Processing

DPO training requires specialized data preparation that applies chat templates to preference pairs:

```mermaid
flowchart TD
    A["DPO JSONL Data"] --> B["process_sample Function"]
    B --> C["Apply Chat Template to Prompt"]
    C --> D["Create Preference Example"]
    D --> E["DPOTrainer Dataset"]
    
    F["System Prompt"] --> B
    G["User Prompt"] --> B
    H["Chosen Response"] --> D
    I["Rejected Response"] --> D
```

The system applies a standard system prompt ("You are Qwen, created by Alibaba Cloud. You are a helpful assistant.") and formats the data using `tokenizer.apply_chat_template`.

### DPO Memory-Mapped Support

The DPO trainer includes experimental support for memory-mapped datasets through the `MMAPDataset` class, though this requires custom `_prepare_dataset` handling.

**Sources:** [finetuning/dpo/train.py:153-164](), [finetuning/dpo/train.py:48-100](), [finetuning/dpo/train.py:139-152]()

## Performance Optimizations

### Chunked File Processing

Large files are processed in configurable chunks to balance memory usage and parallelization efficiency. The `chunk_size` parameter (default 0.1 * 2^30 bytes) controls this behavior.

### Data Format Selection Guidelines

- **JSONL**: Use for datasets < 1GB, development, and debugging
- **NPY**: Use for datasets 1-100GB with moderate memory constraints  
- **MMAP**: Use for datasets > 100GB, production training, limited memory environments

### Tokenizer Configuration

The preprocessing system configures tokenizers with Qwen3-Coder specific settings:

- `pad_token`: `<|endoftext|>`
- `eos_token`: `<|im_end|>`
- Additional special tokens: `<|fim_prefix|>`, `<|fim_middle|>`, `<|fim_suffix|>`, `<|repo_name|>`, `<|file_sep|>`

**Sources:** [finetuning/sft/binarize_data.py:194](), [finetuning/sft/binarize_data.py:204-216](), [finetuning/sft/train.py:220-230]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py)
- [qwencoder-eval/instruct/README.md](qwencoder-eval/instruct/README.md)
- [qwencoder-eval/instruct/evaluate.sh](qwencoder-eval/instruct/evaluate.sh)

</details>



The Evaluation Framework provides a comprehensive, modular system for testing Qwen3-Coder models across diverse coding benchmarks. It implements a unified `Task` abstraction that standardizes dataset loading, prompt generation, model inference, and metric computation. The framework supports multiple inference backends (vLLM, OpenAI API, HuggingFace Transformers) and enables parallel execution across different benchmark types.

For details on specific benchmark categories, see:
- SQL Generation Benchmarks: [Bird and Spider](#6.2)
- Code Generation and Instruction Following: [CodeArena, IFEvalCode](#6.3)
- Fill-in-the-Middle Benchmarks: [HumanEval-infilling, CCEval](#6.4)
- Repository-level Benchmarks: [ExecRepoBench](#6.5)

For information on the Task abstraction and evaluation orchestration patterns, see [Evaluation System Architecture](#6.1).

---

## System Architecture

The evaluation framework is built around three core abstractions: the `Task` interface, the `TASK_REGISTRY` pattern for task discovery, and pluggable generation backends.

### Task Abstraction and Registry Pattern

```mermaid
graph TB
    subgraph "Task Interface"
        Task["Task (ABC)<br/>base.py"]
        Task -->|"abstract methods"| Methods["get_dataset()<br/>get_prompt(doc)<br/>get_reference(doc)<br/>postprocess_generation()<br/>process_results()"]
    end
    
    subgraph "Concrete Tasks"
        SpiderDev["SpiderDev<br/>spider_dev.py"]
        BirdDev["BirdDev<br/>bird_dev.py"]
        SqlTaskBase["SqlTaskBase<br/>sql_task_base.py"]
        OtherTasks["Other Task Classes"]
    end
    
    subgraph "Task Registry"
        Registry["TASK_REGISTRY<br/>tasks/__init__.py"]
        GetTask["get_task(task_name)"]
    end
    
    Task --> SqlTaskBase
    SqlTaskBase --> SpiderDev
    SqlTaskBase --> BirdDev
    Task --> OtherTasks
    
    SpiderDev --> Registry
    BirdDev --> Registry
    OtherTasks --> Registry
    
    Registry --> GetTask
    GetTask --> Evaluator["Evaluator<br/>evaluator.py"]
```

**Task Base Class**

The `Task` abstract base class defines the evaluation interface. Each benchmark implements this interface to integrate with the framework.

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83]()

Key abstract methods:
- `get_dataset()`: Returns the evaluation dataset as an iterable
- `get_prompt(doc)`: Constructs the prompt for a single example
- `get_reference(doc)`: Extracts the ground truth reference
- `postprocess_generation(generation, idx)`: Cleans up model output
- `process_results(generations, references)`: Computes evaluation metrics

Each `Task` subclass sets `DATASET_PATH` and `DATASET_NAME` class attributes to specify the dataset location (HuggingFace Hub path or local JSON file).

**Task Registry**

The `TASK_REGISTRY` dictionary maps string identifiers to Task classes, enabling dynamic task loading:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:9-28]()

```python
TASK_REGISTRY = {
    "spider-dev": spider_dev.SpiderDev,
    "bird-dev": bird_dev.BirdDev
}
```

The `get_task(task_name, args)` function retrieves and instantiates tasks, automatically passing relevant arguments based on the task's constructor signature using introspection.

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:1-29]()

---

### Generation Backend Architecture

The framework supports three inference backends with a unified interface. Each backend implements a generation function that accepts a `Task`, dataset, model, tokenizer, and arguments:

```mermaid
graph LR
    subgraph "Generation Backends"
        HF["parallel_generations()<br/>HuggingFace + Accelerate"]
        VLLM["vllm_generation()<br/>vLLM Engine"]
        OpenAI["openai_generation()<br/>OpenAI API"]
    end
    
    subgraph "Backend Selection"
        Evaluator["Evaluator.__init__()"]
        BackendArg["args.backend"]
    end
    
    subgraph "Common Interface"
        Input["task, dataset,<br/>model, tokenizer,<br/>n_tasks, args"]
        Output["generations<br/>List[List[str]]"]
    end
    
    BackendArg -->|"vllm"| VLLM
    BackendArg -->|"openai"| OpenAI
    BackendArg -->|"default"| HF
    
    Evaluator --> BackendArg
    
    Input --> HF
    Input --> VLLM
    Input --> OpenAI
    
    HF --> Output
    VLLM --> Output
    OpenAI --> Output
```

**HuggingFace Backend** (`parallel_generations`)

Uses HuggingFace Transformers with Accelerate for distributed generation:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:46-158]()

Features:
- Distributed generation across multiple GPUs via Accelerate
- Custom stopping criteria (`EndOfFunctionCriteria`, `TooLongFunctionCriteria`)
- Support for 4-bit/8-bit quantized models
- Chat mode via `ChatTokenizedDataset` or completion mode via `TokenizedDataset`
- Beam search and sampling strategies

**vLLM Backend** (`vllm_generation`)

Uses vLLM for high-throughput inference:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:178-209]()

Features:
- Ray-based distributed execution
- `SamplingParams` for generation control
- Automatic batching and paging for efficient memory usage
- Stops on predefined EOS tokens: `[";", "<pad>", "<|endoftext|>", "</s>", "<|im_end|>"]`

**OpenAI API Backend** (`openai_generation`)

Asynchronous generation using OpenAI-compatible API endpoints:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:212-252]()

Features:
- Async/await pattern with `AsyncOpenAI` client
- Automatic retry logic on failures
- Progress tracking via `tqdm_asyncio`
- Configurable base URL and API key from environment variables

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:46-252](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:32-101]()

---

## Evaluation Lifecycle

The evaluation process follows a standardized pipeline from dataset loading through metric computation:

```mermaid
graph TD
    Start["Evaluator.evaluate(task_name)"]
    
    Start --> GetTask["get_task(task_name, args)"]
    GetTask --> LoadDataset["task.get_dataset()"]
    
    LoadDataset --> GenText["generate_text()"]
    
    subgraph "Generation Phase"
        GenText --> BuildPrompts["Build prompts:<br/>task.get_prompt(doc)"]
        BuildPrompts --> SelectBackend{Backend?}
        
        SelectBackend -->|vllm| VLLMGen["vllm_generation()"]
        SelectBackend -->|openai| OpenAIGen["openai_generation()"]
        SelectBackend -->|default| HFGen["parallel_generations()"]
        
        VLLMGen --> RawGen["Raw generations"]
        OpenAIGen --> RawGen
        HFGen --> RawGen
        
        RawGen --> Postprocess["task.postprocess_generation()"]
    end
    
    Postprocess --> GetRefs["Extract references:<br/>task.get_reference(doc)"]
    
    GetRefs --> SaveGen{Save generations?}
    SaveGen -->|yes| SaveFile["Write to JSON"]
    SaveGen -->|no| Compute
    SaveFile --> Compute
    
    Compute["task.process_results(<br/>generations, references)"]
    Compute --> Results["Return metrics dict"]
```

**Phase 1: Task Initialization**

The `Evaluator` retrieves the task from the registry and loads the dataset:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:59-64]()

The task's `get_dataset()` method returns an iterable (typically a HuggingFace Dataset split) and references are extracted for each example.

**Phase 2: Prompt Construction**

For each dataset example, `task.get_prompt(doc)` constructs the input prompt. The prompt format varies by task:
- **SQL tasks**: Schema + question + "SELECT " prefix
- **Chat tasks**: Messages formatted with chat template
- **FIM tasks**: Prefix and suffix with special tokens

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:26-27]()

**Phase 3: Generation**

The evaluator selects the appropriate backend and generates completions. The `Evaluator.__init__()` method initializes the model based on `args.backend`:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:36-51]()

Generation produces a list of lists: `generations[i][j]` is the j-th completion for the i-th task.

**Phase 4: Post-processing**

Task-specific post-processing cleans up model outputs. For SQL tasks, this includes:
- Removing newlines and semicolons
- Stopping at stop tokens
- Appending database ID as metadata

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:42-56]()

**Phase 5: Metric Computation**

The task's `process_results()` method compares generations against references and returns evaluation metrics. This is task-dependent (e.g., execution accuracy, denotational equivalence, exact match).

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:59-128](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:23-59]()

---

## Dataset and Prompt Management

The framework provides utilities for efficient dataset handling and prompt formatting across different interaction modes.

### Tokenized Datasets

```mermaid
graph TB
    subgraph "Dataset Classes"
        TokenizedDataset["TokenizedDataset<br/>utils.py"]
        ChatTokenizedDataset["ChatTokenizedDataset<br/>utils.py"]
    end
    
    subgraph "Prompt Modes"
        Normal["Normal Completion<br/>str prompt"]
        Infill["Fill-in-Middle<br/>dict: prefix, suffix"]
        Instruction["Instruction Tuning<br/>dict: instruction, context"]
        Chat["Chat Messages<br/>list of dicts"]
    end
    
    subgraph "Processing"
        Tokenize["Tokenizer.encode()"]
        ChatTemplate["tokenizer.apply_chat_template()"]
        DataLoader["PyTorch DataLoader"]
    end
    
    Normal --> TokenizedDataset
    Infill --> TokenizedDataset
    Instruction --> TokenizedDataset
    Chat --> ChatTokenizedDataset
    
    TokenizedDataset --> Tokenize
    ChatTokenizedDataset --> ChatTemplate
    
    Tokenize --> DataLoader
    ChatTemplate --> DataLoader
    
    DataLoader --> Generation["complete_code()"]
```

**TokenizedDataset**

Handles standard completion, fill-in-middle, and instruction-tuning modes:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:13-158]()

Key features:
- Detects prompt format from `task.get_prompt()` return type:
  - `str`: Normal completion mode
  - `dict` with keys `{"prefix", "suffix"}`: Infill mode
  - `dict` with keys `{"instruction", "context"}`: Instruction mode
- Creates multiple copies of each prompt (controlled by `n_copies`)
- Handles encoder-decoder models via separate encoder prompts
- Supports custom instruction tokens for delimiters

**ChatTokenizedDataset**

Specialized for chat-formatted prompts:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:160-253]()

Uses `tokenizer.apply_chat_template()` to format messages with the model's chat template. Tracks input string lengths for accurate post-processing.

**Generation with Stopping Criteria**

The `complete_code()` function orchestrates generation with custom stopping logic:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:301-420]()

Custom stopping criteria:
- `EndOfFunctionCriteria`: Stops when any task-specific stop string appears
- `TooLongFunctionCriteria`: Prevents runaway generation by limiting length to a multiplier of input length

The function also handles:
- Parsing infill completions to extract middle content
- Parsing instruction-tuned outputs to extract code blocks
- Removing special tokens and prefixes

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:13-420](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:17-82]()

---

## SQL Benchmark Implementation

The SQL benchmarks (Bird and Spider) demonstrate the Task abstraction with specialized result comparison logic.

### SQL Task Structure

```mermaid
graph TD
    subgraph "Task Hierarchy"
        SqlTaskBase["SqlTaskBase<br/>sql_task_base.py"]
        SpiderDev["SpiderDev<br/>DATASET_PATH: spider-dev.json"]
        BirdDev["BirdDev<br/>DATASET_PATH: bird-dev.json"]
        BirdDevNoKG["BirdDevNoKG<br/>DATASET_PATH: bird-dev-nokg.json"]
    end
    
    subgraph "Data Format"
        DatasetItem["doc = {<br/>  'instruction': str,<br/>  'output': str,<br/>  'db_id': str<br/>}"]
    end
    
    subgraph "Prompt Construction"
        Prompt["instruction + '\\nSELECT '"]
    end
    
    subgraph "Post-processing"
        CleanSQL["Remove newlines,<br/>semicolons, </s>"]
        AppendDB["Append '\\t----- SQL-EVAL -----\\t{db_id}'"]
    end
    
    subgraph "Evaluation"
        Comparator["comparator.py<br/>result_eq()"]
        Denotational["Denotational<br/>Equivalence Check"]
    end
    
    SqlTaskBase --> SpiderDev
    SqlTaskBase --> BirdDev
    SqlTaskBase --> BirdDevNoKG
    
    DatasetItem --> Prompt
    Prompt --> Generation["Model Generation"]
    Generation --> CleanSQL
    CleanSQL --> AppendDB
    AppendDB --> Comparator
    Comparator --> Denotational
```

**SqlTaskBase Implementation**

The base class for SQL tasks defines standard stop words and output formatting:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:7-60]()

Stop words include `[";", "</s>", "<pad>", "<|endoftext|>", "Question:", "Answer:"]` to prevent the model from continuing beyond the query.

The `get_prompt()` method appends `"SELECT "` to the instruction, providing a prefix to encourage SQL generation.

Post-processing:
1. Replace newlines with spaces
2. Remove semicolons and `</s>` tokens
3. Stop at any stop token
4. Append a special separator and database ID for execution/comparison

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:42-56]()

**Concrete Task Classes**

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py:1-7]()
[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py:1-12]()

These minimal subclasses only need to specify the dataset path. All other behavior is inherited from `SqlTaskBase`.

**Denotational Equivalence Checking**

The SQL comparator implements sophisticated result equivalence checking that accounts for column and row permutations:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/sql_suites/comparator.py:61-106]()

Algorithm:
1. **Quick rejection**: Check if unordered rows match as sets (fast path)
2. **Column permutation search**: Enumerate possible column permutations
3. **Constraint optimization**: Sample rows to prune impossible permutations
4. **Row permutation check**: For each valid column permutation, check if row multisets match

Helper functions:
- `unorder_row()`: Sorts values within a row for comparison
- `quick_rej()`: Fast set-based rejection
- `multiset_eq()`: Checks if two lists have the same element counts
- `permute_tuple()`: Reorders tuple elements according to a permutation

The `result_eq()` function returns `True` if the two SQL results are denotationally equivalent (same data, possibly different column/row order).

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:1-60](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py:1-7](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py:1-12](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/sql_suites/comparator.py:1-114]()

---

## Benchmark Organization

The evaluation framework organizes benchmarks into two main categories with separate directory structures:

### Directory Structure

| Directory | Purpose | Benchmark Types |
|-----------|---------|-----------------|
| `qwencoder-eval/base/` | Base model evaluation (pre-instruction-tuning) | SQL (Bird, Spider), Code Completion (CCEval), FIM benchmarks, Repository-level (ExecRepoBench) |
| `qwencoder-eval/instruct/` | Instruction-tuned model evaluation | CodeArena, IFEvalCode, EvalPlus, BigCodeBench, MultiPL-E, Aider, LiveCodeBench, CRUXEval |

### Instruct Evaluation Suite

The instruct directory contains a unified evaluation script that runs multiple benchmarks:

[qwencoder-eval/instruct/evaluate.sh:1-35]()

The script orchestrates evaluation across multiple conda environments (one per benchmark for dependency isolation):

```bash
cd ${ROOT_DIR}/eval-dev-quality
bash test.sh ${MODEL_DIR} ${TP} ${OUTPUT_DIR}/eval-dev-quality

cd ${ROOT_DIR}/aider;
bash test.sh ${MODEL_DIR} ${TP} ${OUTPUT_DIR}/aider

cd ${ROOT_DIR}/multipl_e/chat;
bash test.sh ${MODEL_DIR} ${TP} ${OUTPUT_DIR}/MultiPL-E
# ... additional benchmarks
```

Each benchmark subdirectory contains:
- `requirements.txt`: Benchmark-specific dependencies
- `test.sh`: Execution script
- Evaluation code specific to that benchmark

### Quantization Evaluation

The instruct benchmarks include comprehensive quantization testing across multiple formats:

[qwencoder-eval/instruct/README.md:35-92]()

Evaluated quantization methods:
- AWQ (Activation-aware Weight Quantization)
- GPTQ (Int8, Int4)
- GGUF (Q8_0, Q6_K, Q5_K_M, Q5_0, Q4_K_M, Q4_0, Q3_K_M, Q2_K)

The README documents performance metrics across:
- **Python benchmarks**: HumanEval (HE), HumanEval+ (HE+), MBPP, MBPP+, BigCodeBench, LiveCodeBench
- **Multi-language benchmarks**: Python, Java, C++, C#, TypeScript, JavaScript, PHP, Bash
- **Specialized tasks**: Aider (code editing), CRUXEval (code reasoning), Spider/Bird (SQL)

**Sources:** [qwencoder-eval/instruct/evaluate.sh:1-35](), [qwencoder-eval/instruct/README.md:1-93]()

---

## Configuration and Arguments

The evaluation framework uses dataclass-based configuration for consistent parameter management.

### EvalArguments

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py:5-35]()

Core configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prefix` | str | `""` | Prefix to add to prompts (e.g., `"<\| file ext=.py \|>\n"` for InCoder) |
| `do_sample` | bool | `False` | Enable sampling from output distribution |
| `temperature` | float | `0.2` | Sampling temperature |
| `top_k` | int | `0` | Top-k filtering parameter |
| `top_p` | float | `0.95` | Nucleus sampling parameter |
| `n_samples` | int | `1` | Number of completions per task |
| `num_beams` | int | `1` | Beam search width |
| `seed` | int | `0` | Random seed |

Additional arguments are typically passed via command-line and include:
- `model`: Model name or path
- `backend`: Generation backend (`"vllm"`, `"openai"`, or default HuggingFace)
- `max_new_tokens`: Maximum tokens to generate
- `batch_size`: Batch size for generation
- `limit`: Number of tasks to evaluate (default: all)
- `limit_start`: Starting index in dataset
- `save_generations_path`: Path to save generated outputs
- `allow_code_execution`: Permission flag for code execution metrics

### Evaluator Configuration

The `Evaluator` class initializes models based on backend selection:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:34-51]()

**vLLM backend:**
```python
self.model = LLM(
    model=args.model,
    max_model_len=8192,
    trust_remote_code=True,
    distributed_executor_backend='ray',
    tensor_parallel_size=int(os.getenv("VLLM_N_GPUS", 1)),
)
```

**OpenAI backend:**
```python
self.model = AsyncOpenAI(
    base_url=os.getenv("OPENAI_API_BASE"),
    api_key=os.getenv("OPENAI_API_KEY"),
)
```

Environment variables control distributed execution (`VLLM_N_GPUS`), API endpoints (`OPENAI_API_BASE`), and code execution permissions (`HF_ALLOW_CODE_EVAL`).

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py:1-35](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:32-128]()

---

## Extension Pattern

Adding a new benchmark requires implementing the `Task` interface and registering it in the task registry.

### Implementing a Custom Task

```mermaid
graph TB
    subgraph "1. Extend Task"
        CreateClass["class MyTask(Task)"]
        SetPaths["DATASET_PATH = '...'<br/>DATASET_NAME = '...'"]
    end
    
    subgraph "2. Implement Required Methods"
        GetDataset["get_dataset()<br/>return self.dataset['split']"]
        GetPrompt["get_prompt(doc)<br/>return formatted_prompt"]
        GetRef["get_reference(doc)<br/>return ground_truth"]
        Postprocess["postprocess_generation()<br/>return cleaned_output"]
        ProcessResults["process_results()<br/>return {'metric': value}"]
    end
    
    subgraph "3. Register Task"
        UpdateRegistry["TASK_REGISTRY['my-task']<br/>= MyTask"]
    end
    
    subgraph "4. Use Task"
        GetTask["task = get_task('my-task')"]
        RunEval["evaluator.evaluate('my-task')"]
    end
    
    CreateClass --> SetPaths
    SetPaths --> GetDataset
    GetDataset --> GetPrompt
    GetPrompt --> GetRef
    GetRef --> Postprocess
    Postprocess --> ProcessResults
    ProcessResults --> UpdateRegistry
    UpdateRegistry --> GetTask
    GetTask --> RunEval
```

**Step 1: Create Task Class**

Inherit from `Task` and specify dataset location:

```python
from code_eval.base import Task

class MyTask(Task):
    DATASET_PATH = "path/to/dataset"  # HF Hub path or local JSON
    DATASET_NAME = None  # Optional subset name
    
    def __init__(self):
        super().__init__(
            stop_words=["my", "stop", "tokens"],
            requires_execution=False
        )
```

**Step 2: Implement Abstract Methods**

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:38-83]()

```python
def get_dataset(self):
    """Return the split to evaluate on"""
    return self.dataset["test"]

def get_prompt(self, doc):
    """Format the input prompt"""
    return f"Question: {doc['question']}\nAnswer:"

def get_reference(self, doc):
    """Extract ground truth"""
    return doc["answer"]

def postprocess_generation(self, generation, idx):
    """Clean up model output"""
    return generation.strip()

def process_results(self, generations, references):
    """Compute metrics"""
    correct = sum(
        gen[0] == ref 
        for gen, ref in zip(generations, references)
    )
    return {"exact_match": correct / len(references)}
```

**Step 3: Register Task**

Add the task to the registry in `tasks/__init__.py`:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:9-12]()

```python
TASK_REGISTRY = {
    # ... existing tasks
    "my-task": MyTask,
}
```

**Step 4: Run Evaluation**

```python
evaluator = Evaluator(args)
results = evaluator.evaluate("my-task")
```

The framework handles all dataset loading, prompt batching, generation, post-processing, and metric computation automatically.

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:1-29]()

---

# Page: Evaluation System Architecture

# Evaluation System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py)

</details>



This document covers the architectural design and implementation of the Qwen3-Coder evaluation framework. This system provides a unified infrastructure for running code generation benchmarks across multiple task types (SQL generation, code completion, instruction following) and backend engines (vLLM, OpenAI API). For specific benchmark implementations, see [SQL Generation Benchmarks](#6.2) and [Code Generation and Instruction Following Benchmarks](#6.3).

## System Overview

The evaluation system is built around a modular architecture that separates concerns between task definition, generation backends, and evaluation logic. The core design enables pluggable components for different model backends while maintaining consistent interfaces for benchmark execution.

```mermaid
flowchart TD
    subgraph "Entry Points"
        CLI["CLI Interface"]
        Args["EvalArguments"]
    end
    
    subgraph "Core Orchestration"
        Evaluator["Evaluator Class"]
        TaskRegistry["TASK_REGISTRY"]
    end
    
    subgraph "Backend Abstraction"
        VLLMBackend["vLLM Backend"]
        OpenAIBackend["OpenAI API Backend"]
    end
    
    subgraph "Task Framework"
        BaseTask["Task (Abstract Base)"]
        SqlTaskBase["SqlTaskBase"]
        SpiderDev["SpiderDev Task"]
        BirdDev["BirdDev Task"]
    end
    
    subgraph "Generation Pipeline"
        TokenizedDataset["TokenizedDataset"]
        ChatTokenizedDataset["ChatTokenizedDataset"] 
        GenerationUtils["Generation Utilities"]
    end
    
    subgraph "Evaluation Engine"
        ProcessResults["process_results()"]
        Comparator["SQL Comparator"]
        MetricCalculation["Metric Calculation"]
    end
    
    CLI --> Args
    Args --> Evaluator
    Evaluator --> TaskRegistry
    TaskRegistry --> BaseTask
    BaseTask --> SqlTaskBase
    SqlTaskBase --> SpiderDev
    SqlTaskBase --> BirdDev
    
    Evaluator --> VLLMBackend
    Evaluator --> OpenAIBackend
    
    VLLMBackend --> TokenizedDataset
    VLLMBackend --> ChatTokenizedDataset
    OpenAIBackend --> GenerationUtils
    
    SpiderDev --> ProcessResults
    BirdDev --> ProcessResults
    ProcessResults --> Comparator
    ProcessResults --> MetricCalculation
    
    style Evaluator fill:#e1f5fe
    style BaseTask fill:#f3e5f5
    style TaskRegistry fill:#fff3e0
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:32-52](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:9-14](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-26]()

## Core Evaluator Architecture

The `Evaluator` class serves as the central orchestrator, managing backend initialization, text generation, and evaluation coordination. It abstracts over different inference backends while providing a unified interface for benchmark execution.

```mermaid
flowchart LR
    subgraph "Evaluator Initialization"
        EvalArgs["EvalArguments"]
        BackendCheck{"args.backend == 'vllm'?"}
        VLLMInit["LLM(model, max_model_len=8192, trust_remote_code=True)"]
        OpenAIInit["AsyncOpenAI(base_url, api_key)"]
        TokenizerInit["AutoTokenizer.from_pretrained()"]
    end
    
    subgraph "Generation Flow"
        GenerateText["generate_text()"]
        GetTask["tasks.get_task()"]
        GetDataset["task.get_dataset()"]
        BackendGeneration{"Backend Type?"}
        VLLMGen["vllm_generation()"]
        OpenAIGen["openai_generation()"]
    end
    
    subgraph "Evaluation Flow"  
        Evaluate["evaluate()"]
        CheckExecution{"task.requires_execution?"}
        ProcessResults["task.process_results()"]
        SaveResults["Save Generations/References"]
    end
    
    EvalArgs --> BackendCheck
    BackendCheck -->|Yes| VLLMInit
    BackendCheck -->|No| OpenAIInit
    VLLMInit --> TokenizerInit
    
    GenerateText --> GetTask
    GetTask --> GetDataset
    GetDataset --> BackendGeneration
    BackendGeneration -->|vLLM| VLLMGen
    BackendGeneration -->|OpenAI| OpenAIGen
    
    Evaluate --> GenerateText
    GenerateText --> CheckExecution
    CheckExecution --> ProcessResults
    ProcessResults --> SaveResults
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:34-51](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:59-101](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:103-128]()

## Backend Integration System

The system supports two primary inference backends with different characteristics and use cases. The backend abstraction allows seamless switching between local GPU inference and API-based generation.

| Backend | Implementation | Configuration | Use Case |
|---------|---------------|---------------|----------|
| `vllm` | Local GPU inference via vLLM library | `tensor_parallel_size`, `max_model_len=8192` | High-throughput local evaluation |
| `openai` | Async API calls via OpenAI client | `OPENAI_API_BASE`, `OPENAI_API_KEY` | Remote model evaluation |

### vLLM Backend Configuration

```mermaid
flowchart TD
    VLLMConfig["vLLM Configuration"]
    ModelLoad["LLM(model=args.model)"]
    GPUConfig["tensor_parallel_size from VLLM_N_GPUS"]
    MemoryConfig["max_model_len=8192"]
    DistributedConfig["distributed_executor_backend='ray'"]
    
    VLLMConfig --> ModelLoad
    ModelLoad --> GPUConfig
    ModelLoad --> MemoryConfig  
    ModelLoad --> DistributedConfig
    
    subgraph "Generation Parameters"
        SamplingParams["SamplingParams"]
        MaxTokens["max_tokens=args.max_new_tokens"]
        Temperature["temperature=0.0"]
        TopP["top_p=1.0"] 
        StopTokens["stop=EOS"]
    end
    
    VLLMConfig --> SamplingParams
    SamplingParams --> MaxTokens
    SamplingParams --> Temperature
    SamplingParams --> TopP
    SamplingParams --> StopTokens
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:36-44](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:175-196]()

### OpenAI API Backend Configuration

The OpenAI backend uses async processing for efficient API utilization with automatic retry logic for failed requests.

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:45-50](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:212-252]()

## Task Abstraction Framework

The task framework provides a standardized interface for implementing different evaluation benchmarks. All tasks inherit from the abstract `Task` base class and implement required methods for prompt generation, reference extraction, and result processing.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +DATASET_PATH: str
        +DATASET_NAME: str
        +stop_words: list
        +requires_execution: bool
        +get_dataset()* 
        +get_prompt(doc)*
        +get_reference(doc)*
        +postprocess_generation(generation, idx)*
        +process_results(generations, references)*
    }
    
    class SqlTaskBase {
        +stop_words: [";", "</s>", "<pad>", etc.]
        +requires_execution: False
        +get_dataset() 
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +_stop_at_stop_token(decoded_string, stop_tokens)
    }
    
    class SpiderDev {
        +DATASET_PATH: "sql_suites/data/spider-dev/spider-dev.json"
        +DATASET_NAME: None
    }
    
    class BirdDev {
        +DATASET_PATH: "sql_suites/data/bird-dev/bird-dev.json"
        +DATASET_NAME: None
    }
    
    Task <|-- SqlTaskBase
    SqlTaskBase <|-- SpiderDev  
    SqlTaskBase <|-- BirdDev
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:7-60](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py:4-6](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py:4-11]()

## Task Registry and Discovery

Tasks are registered in a centralized registry that enables dynamic task loading and discovery. The registry maps string identifiers to task classes and handles instantiation with appropriate parameters.

```mermaid
flowchart LR
    subgraph "Task Registration"
        TaskRegistry["TASK_REGISTRY = {'spider-dev': SpiderDev, 'bird-dev': BirdDev}"]
        AllTasks["ALL_TASKS = sorted(list(TASK_REGISTRY))"]
    end
    
    subgraph "Task Discovery"
        GetTask["get_task(task_name, args)"]
        InspectSignature["inspect.signature(TASK_REGISTRY[task_name])"]
        KwargsBuilder["kwargs = {}"]
        TaskInstantiation["TASK_REGISTRY[task_name](**kwargs)"]
    end
    
    TaskRegistry --> GetTask
    GetTask --> InspectSignature
    InspectSignature --> KwargsBuilder
    KwargsBuilder --> TaskInstantiation
    
    subgraph "Parameter Injection"
        PromptParam["if 'prompt' in signature: kwargs['prompt'] = args.prompt"]
        DataPathParam["if 'load_data_path' in signature: kwargs['load_data_path'] = args.load_data_path"]
    end
    
    KwargsBuilder --> PromptParam
    KwargsBuilder --> DataPathParam
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:9-28]()

## Generation Pipeline Architecture

The generation pipeline handles tokenization, batching, and text generation with support for different modes (completion, chat, fill-in-middle). The pipeline abstracts over different tokenization strategies while maintaining consistent interfaces.

```mermaid
flowchart TD
    subgraph "Dataset Tokenization"
        ChatMode{"args.chat_mode?"}
        ChatTokenizedDataset["ChatTokenizedDataset"]
        TokenizedDataset["TokenizedDataset"]
        ApplyChatTemplate["tokenizer.apply_chat_template()"]
        StandardTokenize["tokenizer()"]
    end
    
    subgraph "Generation Modes"
        InfillMode["INFILL_MODE"]
        InstructionMode["INSTRUCTION_MODE"] 
        CompletionMode["Completion Mode (default)"]
        MakeInfillPrompt["_make_infill_prompt()"]
        MakeInstructionPrompt["_make_instruction_prompt()"]
    end
    
    subgraph "Stopping Criteria"
        EndOfFunctionCriteria["EndOfFunctionCriteria"]
        TooLongFunctionCriteria["TooLongFunctionCriteria"]
        StopWords["task.stop_words"]
        CheckFunction["task.check_fn()"]
    end
    
    subgraph "Generation Parameters"
        GenKwargs["gen_kwargs"]
        DoSample["do_sample"]
        Temperature["temperature"]
        MaxTokens["max_new_tokens"]
        NumBeams["num_beams"]
    end
    
    ChatMode -->|Yes| ChatTokenizedDataset
    ChatMode -->|No| TokenizedDataset
    ChatTokenizedDataset --> ApplyChatTemplate
    TokenizedDataset --> StandardTokenize
    
    TokenizedDataset --> InfillMode
    TokenizedDataset --> InstructionMode
    TokenizedDataset --> CompletionMode
    InfillMode --> MakeInfillPrompt
    InstructionMode --> MakeInstructionPrompt
    
    StandardTokenize --> EndOfFunctionCriteria
    EndOfFunctionCriteria --> StopWords
    EndOfFunctionCriteria --> CheckFunction
    StandardTokenize --> TooLongFunctionCriteria
    
    GenKwargs --> DoSample
    GenKwargs --> Temperature
    GenKwargs --> MaxTokens
    GenKwargs --> NumBeams
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:13-158](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:160-254](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:17-44]()

## SQL Evaluation Infrastructure

For SQL generation tasks, the system includes specialized comparison logic that handles semantic equivalence checking between generated and reference SQL queries through execution-based evaluation.

```mermaid
flowchart TD
    subgraph "SQL Processing Pipeline"
        SQLGeneration["Generated SQL"]
        PostProcess["postprocess_generation()"]
        AddDBID["Add DB ID with SPECIAL_SEPERATOR"]
        StopTokenCleanup["Remove stop tokens, newlines"]
    end
    
    subgraph "Result Comparison"
        ResultEq["result_eq()"]
        QuickRej["quick_rej() - Fast rejection"]
        UnorderRow["unorder_row() - Sort row elements"]
        PermutationSearch["Search column permutations"]
        MultisetEq["multiset_eq() - Bag equality"]
    end
    
    subgraph "Constraint Generation"
        GetConstraintPermutation["get_constraint_permutation()"]
        SampleRows["Sample 20 random rows"]
        ConstrainColumns["Constrain permutation space"]
        ProductConstraints["product(*perm_constraints)"]
    end
    
    SQLGeneration --> PostProcess
    PostProcess --> AddDBID
    PostProcess --> StopTokenCleanup
    
    AddDBID --> ResultEq
    ResultEq --> QuickRej
    QuickRej --> UnorderRow
    QuickRej --> PermutationSearch
    PermutationSearch --> GetConstraintPermutation
    GetConstraintPermutation --> SampleRows
    SampleRows --> ConstrainColumns
    ConstrainColumns --> ProductConstraints
    PermutationSearch --> MultisetEq
```

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:42-56](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py:61-106](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py:43-57]()

## Execution Safety and Validation

The evaluation system includes safety measures for code execution and validation mechanisms to ensure reliable evaluation results.

| Safety Feature | Implementation | Purpose |
|----------------|----------------|---------|
| Code execution warning | `_WARNING` constant with disclaimer | Inform users about code execution risks |
| Execution permission | `allow_code_execution` flag | Explicit opt-in for code execution |
| Environment variables | `HF_ALLOW_CODE_EVAL=1` | Enable Hugging Face code evaluation |
| Tokenizer parallelism | `TOKENIZERS_PARALLELISM=false` | Prevent multiprocessing conflicts |

**Sources**: [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:9-25](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:105-125]()

---

# Page: SQL Generation Benchmarks

# SQL Generation Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_bird.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_bird.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_spider.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_spider.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/utils.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/utils.py)

</details>



This document covers the SQL generation evaluation system for Qwen3-Coder, which assesses the model's ability to generate syntactically correct and semantically accurate SQL queries from natural language questions. The system supports two major benchmarks: BIRD (with external knowledge) and Spider (cross-domain), using execution-based evaluation against real databases.

For information about other code generation benchmarks, see [Code Generation and Instruction Following Benchmarks](#6.3). For repository-level evaluation capabilities, see [Repository-level and Execution Benchmarks](#6.5).

## Supported Datasets

The evaluation system supports two primary SQL generation benchmarks:

| Dataset | External Knowledge | Schema Examples | Comparison Method | Task Variants |
|---------|-------------------|-----------------|-------------------|---------------|
| **BIRD** | Yes (evidence field) | 0 rows | Set comparison | `bird-dev`, `bird-dev-nokg`, `bird-dev-chat`, `bird-dev-chat-cot` |
| **Spider** | No | 3 rows | Order-aware comparison | `spider-dev`, `spider-dev-chat`, `spider-dev-chat-cot` |

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_bird.py:9-10](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_spider.py:7](), [qwencoder-eval/instruct/bird-spider/code_eval/tasks/__init__.py:13-22]()

## Data Preprocessing Pipeline

### Dataset Structure Creation

Both BIRD and Spider datasets undergo preprocessing to create a standardized format for evaluation:

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        A["data_raw/bird/dev.json"]
        B["data_raw/bird/dev_databases/"]
        C["data_raw/spider/dev.json"] 
        D["data_raw/spider/database/"]
    end
    
    subgraph "Preprocessing Scripts"
        E["preprocess_bird.py::process_data"]
        F["preprocess_spider.py::process_data"]
        G["utils.py::extract_create_table_prompt"]
    end
    
    subgraph "Processed Outputs"
        H["data/bird-dev/bird-dev.json"]
        I["data/bird-dev/bird-dev-nokg.json"]
        J["data/bird-dev/golden.sql"]
        K["data/bird-dev/database/"]
        L["data/spider-dev/spider-dev.json"]
        M["data/spider-dev/golden.sql"]
        N["data/spider-dev/database/"]
    end
    
    A --> E
    B --> E
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    
    C --> F
    D --> F
    F --> G
    F --> L
    F --> M
    F --> N
```

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_bird.py:42-86](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_spider.py:34-75]()

### Prompt Generation

The preprocessing system generates database-aware prompts using the `create_codex_prompt` function:

**BIRD Prompt Structure:**
```
CREATE TABLE statements + schema
-- External Knowledge: {evidence}
-- Using valid SQLite and understanding External Knowledge, answer the following questions for the tables provided above.
Question: {question}
```

**Spider Prompt Structure:**
```
CREATE TABLE statements + schema + 3 example rows
-- Using valid SQLite, answer the following questions for the tables provided above.
Question: {question}
```

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_bird.py:12-25](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/preprocess_spider.py:10-17](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/utils.py:25-55]()

## Execution-Based Evaluation System

### SQL Execution and Comparison

The evaluation system executes both generated and gold standard SQL queries against SQLite databases and compares results:

```mermaid
flowchart TD
    subgraph "Input Files"
        A["gen_sqls (Generated SQL)"]
        B["gold_sqls (Ground Truth)"]  
        C["database/*.sqlite"]
    end
    
    subgraph "Execution Pipeline"
        D["utils.py::read_packed_sql"]
        E["eval.py::execute_sql"]
        F["eval.py::execute_model"]
        G["comparator.py::result_eq"]
    end
    
    subgraph "Parallel Processing"
        H["eval.py::run_sqls_parallel"]
        I["process_map (multiprocessing)"]
    end
    
    subgraph "Result Analysis"
        J["eval.py::compute_score"]
        K["eval.py::find_detail"]
        L["Executable Rate"]
        M["Accuracy Score"]
        N["Error Categories"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> F
    F --> E
    E --> G
    F --> H
    H --> I
    I --> J
    J --> K
    J --> L
    J --> M
    J --> N
```

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:19-38](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:56-83](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/utils.py:8-22]()

### Comparison Methods

The system uses dataset-specific comparison strategies implemented in `comparator.py`:

**Spider Comparison:**
- Order-sensitive comparison using `result_eq` function
- Detects `ORDER BY` clauses to determine if row order matters
- Handles column permutations for equivalent results

**BIRD Comparison:**
- Set-based comparison (order-insensitive)
- Simple set equality check: `set(predicted_res) == set(ground_truth_res)`

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:30-36](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py:60-106]()

### Error Classification

The evaluation system categorizes SQL execution errors into specific types:

| Error Type | Description |
|------------|-------------|
| `ambiguous column name` | Column reference is unclear |
| `no such column` | Referenced column doesn't exist |
| `no such table` | Referenced table doesn't exist |
| `no such function` | SQL function is not recognized |
| `syntax error` | Invalid SQL syntax |
| `others` | Unclassified errors |
| `timeout` | Execution exceeded time limit |

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:41-53](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:64-70]()

## Task Integration Framework

### Task Class Hierarchy

The SQL generation benchmarks integrate with the broader evaluation framework through task classes:

```mermaid
flowchart TD
    subgraph "Base Task Classes"
        A["sql_task_base.py::SqlTaskBase"]
        B["sql_task_chat_base.py::SqlTaskChatBase"] 
        C["sql_task_chat_cot_base.py::SqlTaskChatCotBase"]
    end
    
    subgraph "BIRD Tasks"
        D["bird_dev.py::BirdDev"]
        E["bird_dev.py::BirdDevNoKG"]
        F["bird_dev_chat.py::BirdDevChat"]
        G["bird_dev_chat_cot.py::BirdDevChat"]
    end
    
    subgraph "Spider Tasks" 
        H["spider_dev.py::SpiderDev"]
        I["spider_dev_chat.py::SpiderDevChat"]
        J["spider_dev_chat_cot.py::SpiderDevChat"]
    end
    
    subgraph "Task Registry"
        K["__init__.py::TASK_REGISTRY"]
        L["__init__.py::get_task"]
    end
    
    A --> D
    A --> E
    A --> H
    B --> F
    B --> I
    C --> G
    C --> J
    
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L
```

**Sources:** [qwencoder-eval/instruct/bird-spider/code_eval/tasks/__init__.py:13-38](), [qwencoder-eval/instruct/bird-spider/code_eval/tasks/spider_dev.py:4-6]()

### Dataset Path Configuration

Each task class specifies its dataset path using the `DATASET_PATH` attribute:

- **SpiderDev:** `"sql_suites/data/spider-dev/spider-dev.json"`
- **BirdDev:** Uses corresponding BIRD dataset paths
- **Chat variants:** Use the same data but apply chat templates
- **CoT variants:** Enable chain-of-thought reasoning

**Sources:** [qwencoder-eval/instruct/bird-spider/code_eval/tasks/spider_dev.py:5]()

## Evaluation Metrics and Output

### Primary Metrics

The system computes two main metrics:

1. **Executable Rate:** Percentage of generated SQL queries that execute without errors
2. **Accuracy Score:** Percentage of executable queries that produce correct results

### Result Storage Format

Evaluation results are stored in JSON format containing:

```json
{
  "acc": {"all": 0.XX},
  "exec": {"all": 0.XX}, 
  "nums": {"all": N},
  "error_counter": {
    "syntax error": X,
    "no such table": Y,
    ...
  }
}
```

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:93-120](), [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:164-171]()

### Command Line Interface

The evaluation system provides command-line access through `eval.py`:

```bash
python eval.py \
  --gen_sqls path/to/generated.sql \
  --gold_sqls path/to/golden.sql \
  --db_root path/to/databases \
  --mode [bird|spider] \
  --num_workers 64 \
  --exec_time_out 30.0
```

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/eval.py:136-146]()

---

# Page: Code Generation and Instruction Following Benchmarks

# Code Generation and Instruction Following Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/instruct/CodeArena/README.md](qwencoder-eval/instruct/CodeArena/README.md)
- [qwencoder-eval/instruct/CodeArena/eval_arena.sh](qwencoder-eval/instruct/CodeArena/eval_arena.sh)
- [qwencoder-eval/instruct/CodeArena/eval_arena_models.sh](qwencoder-eval/instruct/CodeArena/eval_arena_models.sh)
- [qwencoder-eval/instruct/CodeArena/infer_vllm.py](qwencoder-eval/instruct/CodeArena/infer_vllm.py)
- [qwencoder-eval/instruct/CodeArena/judge_models.py](qwencoder-eval/instruct/CodeArena/judge_models.py)
- [qwencoder-eval/instruct/CodeArena/utils/tasktype_to_levels.json](qwencoder-eval/instruct/CodeArena/utils/tasktype_to_levels.json)
- [qwencoder-eval/instruct/CodeArena/utils/utils.py](qwencoder-eval/instruct/CodeArena/utils/utils.py)
- [qwencoder-eval/instruct/README.md](qwencoder-eval/instruct/README.md)
- [qwencoder-eval/instruct/evaluate.sh](qwencoder-eval/instruct/evaluate.sh)
- [qwencoder-eval/instruct/ifevalcode/infer_models.py](qwencoder-eval/instruct/ifevalcode/infer_models.py)

</details>



This document covers the code generation and instruction-following evaluation benchmarks in the Qwen3-Coder system. These benchmarks assess the model's ability to generate correct code from natural language instructions and follow complex coding directives across multiple programming languages and task types.

For SQL-specific generation benchmarks, see [SQL Generation Benchmarks](#6.2). For fill-in-the-middle code completion evaluation, see [Fill-in-the-Middle Benchmarks](#6.4).

## Overview

The code generation and instruction following evaluation framework encompasses multiple specialized benchmarks designed to test different aspects of code generation capabilities:

```mermaid
flowchart TD
    subgraph "Instruction Following Benchmarks"
        A["IFEvalCode"]
        B["CodeArena"] 
        C["Aider"]
    end
    
    subgraph "Code Generation Benchmarks"
        D["HumanEval/HumanEval+"]
        E["MBPP/MBPP+"]
        F["BigCodeBench"]
        G["LiveCodeBench"]
        H["MultiPL-E"]
    end
    
    subgraph "Reasoning Benchmarks"
        I["CRUXEval-Input"]
        J["CRUXEval-Output"]
    end
    
    K["evaluate.sh"] --> A
    K --> B
    K --> C
    K --> D
    K --> E
    K --> F
    K --> G
    K --> H
    K --> I
    K --> J
    
    A --> L["infer_models.py"]
    B --> M["infer_vllm.py"]
    B --> N["judge_models.py"]
```

**Benchmark Overview**

Sources: [qwencoder-eval/instruct/evaluate.sh:1-35](), [qwencoder-eval/instruct/README.md:38-92]()

| Benchmark | Purpose | Languages | Evaluation Method |
|-----------|---------|-----------|-------------------|
| IFEvalCode | Instruction following in Chinese/English | Python | Execution-based |
| CodeArena | Human preference alignment | 40+ languages | GPT-4 judging |
| HumanEval/+ | Function-level code generation | Python | Unit test execution |
| MBPP/+ | Basic programming problems | Python | Test case validation |
| BigCodeBench | Complex coding tasks | Python | Execution + analysis |
| LiveCodeBench | Recent coding challenges | Python | Dynamic evaluation |
| MultiPL-E | Cross-language code generation | 8+ languages | Test execution |
| Aider | Code editing and modification | Multiple | Diff-based scoring |
| CRUXEval | Code reasoning and understanding | Python | Logic validation |

## IFEvalCode System

IFEvalCode evaluates instruction-following capabilities in code generation tasks, testing models on both Chinese and English prompts with identical underlying coding requirements.

### Architecture

```mermaid
flowchart TD
    A["IFEvalCode.jsonl"] --> B["unpack_data()"]
    B --> C["Chinese prompt + zh_prompt"]
    B --> D["English prompt + en_prompt"]
    
    C --> E["apply_chat_template()"]
    D --> E
    
    E --> F["vllm.LLM.generate()"]
    E --> G["API inference"]
    
    F --> H["Response processing"]
    G --> H
    
    H --> I["Output JSONL with chinese_response/english_response"]
    
    J["infer_models.py"] --> B
    J --> E
    J --> H
```

**IFEvalCode Processing Pipeline**

Sources: [qwencoder-eval/instruct/ifevalcode/infer_models.py:25-126]()

### Data Format

The benchmark processes prompts in both languages with standardized suffixes:

```python
zh_prompt = "\n\n注意如果你需要使用标准库，你需要自行导入。\n\n请在第一个代码块中返回所有的完整代码。"
en_prompt = "\n\nNote that if you need to use the standard library, you need to import it yourself. \n\nPlease return all the complete code in the first code block."
```

Each data object contains:
- `chinese_question`: Original prompt in Chinese
- `english_question`: Equivalent prompt in English  
- `chinese_response`: Model output for Chinese prompt
- `english_response`: Model output for English prompt

Sources: [qwencoder-eval/instruct/ifevalcode/infer_models.py:27-40]()

### Inference Pipeline

The system supports both local vLLM inference and API-based evaluation through `infer_models.py`:

```mermaid
flowchart TD
    A["parse_args()"] --> B{"use_api flag"}
    
    B -->|true| C["OpenAI Client"]
    B -->|false| D["vllm.LLM"]
    
    C --> E["load_cached_api_objs()"]
    E --> F["multi_tasks_from_objs()"]
    F --> G["chat_task()"]
    
    D --> H["AutoTokenizer.from_pretrained()"]
    H --> I{"chat_template"}
    I -->|auto| J["apply_chat_template()"]
    I -->|codellama| K["codellama_template.format_map()"]
    
    J --> L["enable_thinking for qwen3"]
    K --> M["SamplingParams"]
    L --> M
    
    M --> N["model.generate()"]
    N --> O["outputs[0].text"]
    
    G --> P["write_jsonl_file()"]
    O --> P
```

**Inference Modes and Code Paths**

**Local Inference** ([qwencoder-eval/instruct/ifevalcode/infer_models.py:86-118]()):
- Instantiates `vllm.LLM` with `tensor_parallel_size` and `max_model_len` parameters
- Uses `vllm.SamplingParams(temperature=0.0, top_p=0.95, max_tokens=model_max_len)` 
- Supports Qwen3-specific `enable_thinking` parameter in `apply_chat_template()`

**API Inference** ([qwencoder-eval/instruct/ifevalcode/infer_models.py:73-85]()):
- Calls `load_cached_api_objs()` to avoid re-processing completed samples
- Uses `multi_tasks_from_objs()` with configurable `workers` and `chunk_size` for parallel requests
- Supports custom `base_url` and `api_key` for OpenAI-compatible endpoints

**Template Application Logic**:
- **Standard models**: `tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)`
- **Qwen3 models**: Adds `enable_thinking=args.enable_thinking` parameter check at line 99-100
- **CodeLlama**: Uses custom template at lines 96-97: `"<s>[INST] <<SYS>>\n{system_prompt}\n<</SYS>>\n\n{instruction} [/INST]"`

Sources: [qwencoder-eval/instruct/ifevalcode/infer_models.py:8-134]()

## CodeArena System

CodeArena implements a comprehensive human preference evaluation framework using GPT-4 as a judge to assess code generation quality across diverse tasks and programming languages.

### Dataset Structure and Taxonomy

CodeArena contains 397 high-quality samples spanning 40 categories and 40+ programming languages, curated from real user queries. The dataset uses a two-level hierarchical taxonomy defined in `tasktype_to_levels.json`.

```mermaid
flowchart TD
    A["CodeArena_v1.jsonl<br/>397 samples"] --> B["id, messages, difficulty, programming_language"]
    
    B --> C["tasktype_to_levels.json"]
    C --> D["Main Categories"]
    C --> E["Sub Categories"]
    
    D --> F["Development and Programming"]
    D --> G["Tools, Environments, and Practices"]
    D --> H["Specialized Computing Areas"]
    D --> I["User Interface and User Experience"]
    D --> J["Databases and Data Handling"]
    D --> K["Emerging Technologies and Applications"]
    
    F --> L["Code Management<br/>242 tasks"]
    F --> M["API and Library Management<br/>39 tasks"]
    F --> N["Application Development<br/>87 tasks"]
    F --> O["Testing and Debugging<br/>17 tasks"]
    F --> P["Automation and Scripting<br/>22 tasks"]
    
    G --> Q["Development Tools and Environments"]
    G --> R["Code Quality and Maintenance"]
    G --> S["Testing and Debugging"]
    G --> T["Software Design and Architecture"]
    
    U["wash_tag()"] --> C
    V["calculate_classified_score()"] --> D
    V --> E
```

**CodeArena Hierarchical Task Taxonomy**

**Data Format** ([qwencoder-eval/instruct/CodeArena/README.md:22-32]()):
```json
{
    "id": "60670a8d9b1e39dd845fb1639d0d8b86",
    "messages": "[{'role': 'user', 'content': '...'}]",
    "gpt-4-turbo-2024-04-09_response": "...",
    "difficulty": "easy",
    "programming_language": ["JavaScript"]
}
```

**Category Mapping** ([qwencoder-eval/instruct/CodeArena/utils/tasktype_to_levels.json:1-100]()):
The `tasktype_to_levels.json` file maps each task type (e.g., "code refactoring", "api integration") to hierarchical categories. The `wash_tag()` function normalizes task type strings by replacing hyphens with spaces and converting to lowercase before lookup.

Sources: [qwencoder-eval/instruct/CodeArena/README.md:1-43](), [qwencoder-eval/instruct/CodeArena/utils/tasktype_to_levels.json:1-300](), [qwencoder-eval/instruct/CodeArena/judge_models.py:145-166]()

### Judging Pipeline

The evaluation system implements pairwise comparison using GPT-4 as judge through a multi-stage workflow:

```mermaid
flowchart TD
    A["eval_arena.sh"] --> B["infer_vllm.py"]
    B --> C["vllm.LLM.generate()"]
    C --> D["results.jsonl"]
    
    D --> E["judge_models.py"]
    E --> F["load_data()"]
    F --> G["load_cached_objs()"]
    
    G --> H["multi_tasks_from_objs()"]
    H --> I["start_judgements()"]
    I --> J["start_judgement()"]
    
    J --> K["Game 0: Model vs Baseline"]
    J --> L["Game 1: Baseline vs Model"]
    
    K --> M["call_gpt4o()"]
    L --> M
    
    M --> N["get_score()"]
    N --> O["regex_pattern.findall()"]
    O --> P["Score: A>>B | A>B | A=B | A<B | A<<B"]
    
    P --> Q["loose_score()"]
    Q --> R["Win/Tie/Loss"]
    
    S["judge_config.yaml"] --> M
    T["--baseline_name"] --> J
```

**CodeArena Judging System Architecture**

**Pipeline Stages**:

1. **Inference Stage** ([qwencoder-eval/instruct/CodeArena/eval_arena.sh:18-20]()):
   - Checks if `OUTPUT_PATH` exists to avoid re-inference
   - Calls `infer_vllm.py` with model path, tensor parallel size, and max length
   
2. **Judgment Stage** ([qwencoder-eval/instruct/CodeArena/eval_arena.sh:22-24]()):
   - Executes `judge_models.py` with `--judgement_only` flag
   - Parallelizes judging with `--workers 64`
   - Uses `judge_config.yaml` for prompt templates and scoring patterns

3. **Evaluation Stage** ([qwencoder-eval/instruct/CodeArena/eval_arena.sh:25-27]()):
   - Runs `judge_models.py` with `--evaluation_only` flag
   - Computes final metrics and category breakdowns

**Key Functions**:
- `start_judgement()`: Orchestrates `num_games=2` pairwise comparisons with position swapping
- `call_gpt4o()`: Wraps OpenAI API calls with retry logic
- `get_score()`: Extracts score from judgment text using regex pattern matching
- `loose_score()`: Implements weighted scoring (2 points for `>>`, 1 point for `>`)

Sources: [qwencoder-eval/instruct/CodeArena/judge_models.py:29-84](), [qwencoder-eval/instruct/CodeArena/eval_arena.sh:1-28](), [qwencoder-eval/instruct/CodeArena/utils/utils.py:25-36]()

### Scoring Mechanism

The system uses a sophisticated scoring approach:

1. **Pairwise Games**: Each comparison runs 2 games with position swapping to reduce bias
2. **Score Extraction**: Regex pattern matching on GPT-4 judgments: `["A>>B", "A>B", "A=B", "A<B", "A<<B"]`
3. **Loose Scoring**: Weighted scoring system where `>>` = 2 points, `>` = 1 point

```python
def loose_score(scores):
    win = 0
    for i in range(len(scores)):
        if i % 2 == 0:  # Model first
            if scores[i] in ["A>>B", "B<<A"]: win -= 2
            elif scores[i] in ["A>B", "B<A"]: win -= 1
            # ... (opposite for baseline first)
```

**Final Metrics**:
- Overall score: `(2 * wins + ties) / (2 * total_samples)`  
- Win rate: `wins / total_samples`
- Tie rate: `ties / total_samples`

Sources: [qwencoder-eval/instruct/CodeArena/judge_models.py:188-227]()

### Configuration System

The judging system uses `judge_config.yaml` loaded via `make_config()` for all evaluation parameters:

```mermaid
flowchart TD
    A["judge_config.yaml"] --> B["make_config()"]
    B --> C["config_kwargs dict"]
    
    C --> D["system_prompt"]
    C --> E["prompt_template list"]
    C --> F["regex_pattern"]
    C --> G["number_of_judgment_attempts"]
    
    D --> H["start_judgement()"]
    E --> H
    F --> I["re.compile()"]
    G --> H
    
    H --> J["GPT-4o API Call"]
    J --> K["get_score()"]
    I --> K
    
    K --> L["Score Extraction"]
    L --> M["Retry if try_again=True"]
```

**Configuration Loading and Usage Flow**

**Configuration Structure** ([qwencoder-eval/instruct/CodeArena/judge_models.py:11-15]()):
```python
def make_config(config_file):
    config_kwargs = {}
    with open(config_file, "r") as f:
        config_kwargs = yaml.load(f, Loader=yaml.SafeLoader)
    return config_kwargs
```

**Key Configuration Elements**:
- `system_prompt`: Instructions for GPT-4 judge on evaluation criteria
- `prompt_template`: List of template strings with placeholders for `{question_1}`, `{answer_1}`, `{answer_2}`
- `regex_pattern`: Compiled at line 234 to extract scores like `"A>>B"`, `"A>B"`, etc.
- `number_of_judgment_attempts`: Retry count for unclear judgments (lines 59-76)

**Template Formatting** ([qwencoder-eval/instruct/CodeArena/judge_models.py:38-56]()):
The system builds `prompt_args` dictionary dynamically:
- Question fields: `question_1`, `question_2`, etc.
- Answer fields: `answer_1`, `answer_2`, etc. (with position swapping for game rounds)
- Reference answers: `ref_answer_1`, `ref_answer_2`, etc. (if provided)

**Retry Logic**: If `get_score()` returns `try_again=True`, the system appends a continuation prompt and retries up to `number_of_judgment_attempts` times.

Sources: [qwencoder-eval/instruct/CodeArena/judge_models.py:11-77](), [qwencoder-eval/instruct/CodeArena/eval_arena.sh:9-17]()

## Evaluation Pipeline Integration

The complete evaluation pipeline integrates multiple benchmarks through a unified shell script:

```mermaid
flowchart TD
    A["evaluate.sh"] --> B["eval-dev-quality/test.sh"]
    A --> C["aider/test.sh"] 
    A --> D["multipl_e/chat/test.sh"]
    A --> E["eval_plus/test.sh"]
    A --> F["BigCodeBench/test.sh"]
    A --> G["cruxeval/test.sh"]
    A --> H["livecode_bench/test.sh"]
    
    I["MODEL_DIR"] --> A
    J["OUTPUT_DIR"] --> A
    K["TP (tensor_parallel_size)"] --> A
    
    B --> L["Code Quality Metrics"]
    C --> M["Code Editing Performance"] 
    D --> N["Multi-language Results"]
    E --> O["HumanEval/MBPP Scores"]
    F --> P["Complex Task Performance"]
    G --> Q["Code Reasoning Scores"]
    H --> R["Live Benchmark Results"]
```

**Unified Evaluation Pipeline**

Sources: [qwencoder-eval/instruct/evaluate.sh:1-35]()

### Benchmark Execution

Each benchmark follows a consistent pattern:

1. **Model Loading**: Uses `MODEL_DIR` parameter for model path
2. **Parallel Inference**: Configurable `tensor_parallel_size` for vLLM
3. **Output Organization**: Results stored in structured `OUTPUT_DIR` hierarchy
4. **Metric Calculation**: Each benchmark computes domain-specific metrics

**Common Parameters**:
- `MODEL_DIR`: Path to model files
- `TP`: Tensor parallel size for distributed inference  
- `OUTPUT_DIR`: Base directory for all evaluation results

Sources: [qwencoder-eval/instruct/evaluate.sh:1-12]()

## Performance Metrics

The framework generates comprehensive performance reports across all benchmarks:

### Python Code Generation

| Metric | Description | Benchmark |
|--------|-------------|-----------|
| Pass@1 | Percentage of problems solved on first attempt | HumanEval, MBPP |
| Pass@k | Success rate across k generations | HumanEval+, MBPP+ |
| ES (Execution Success) | Code execution without errors | BigCodeBench |
| Accuracy | Task completion rate | LiveCodeBench |

### Multi-language Performance

The system evaluates across 8+ programming languages:
- Python, Java, C++, C#, TypeScript, JavaScript, PHP, Bash

### Instruction Following Metrics  

**CodeArena Scoring**:
- Win Rate: Percentage of pairwise comparisons won
- Tie Rate: Percentage of tied comparisons  
- Category-specific performance across task types

**Aider Metrics**:
- Whole task success rate
- Diff-based editing accuracy

Sources: [qwencoder-eval/instruct/README.md:38-92]()

---

# Page: Fill-in-the-Middle Benchmarks

# Fill-in-the-Middle Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/base/benchmarks/fim-bench/README.md](qwencoder-eval/base/benchmarks/fim-bench/README.md)
- [qwencoder-eval/base/benchmarks/fim-bench/cceval/cceval.py](qwencoder-eval/base/benchmarks/fim-bench/cceval/cceval.py)
- [qwencoder-eval/base/benchmarks/fim-bench/cclongeval/cclong.py](qwencoder-eval/base/benchmarks/fim-bench/cclongeval/cclong.py)
- [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py](qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py)
- [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/fim_singleline.jsonl](qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/fim_singleline.jsonl)
- [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/preprocess.py](qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/preprocess.py)
- [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/train.parquet](qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/train.parquet)
- [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/humaneval_fim.py](qwencoder-eval/base/benchmarks/fim-bench/hm_fim/humaneval_fim.py)
- [qwencoder-eval/base/benchmarks/fim-bench/repoeval/repoeval.py](qwencoder-eval/base/benchmarks/fim-bench/repoeval/repoeval.py)
- [qwencoder-eval/base/benchmarks/fim-bench/run_hm_fim.sh](qwencoder-eval/base/benchmarks/fim-bench/run_hm_fim.sh)
- [qwencoder-eval/base/benchmarks/fim-bench/utils.py](qwencoder-eval/base/benchmarks/fim-bench/utils.py)

</details>



This document provides a comprehensive overview of the Fill-in-the-Middle (FIM) benchmarks used to evaluate the Qwen3-Coder model's code completion capabilities. FIM is a specific type of code completion task where the model is given both a prefix (code before the completion point) and a suffix (code after the completion point), and must generate the appropriate code in the middle.

For information about other evaluation frameworks, see [Code Generation Benchmarks](#6.3) and [Repository-level Benchmarks](#6.5).

## 1. Overview of FIM Benchmarks

Fill-in-the-Middle (FIM) benchmarks evaluate a model's ability to complete code when given both preceding and following context. This is distinct from standard autoregressive generation where only the preceding context is available. FIM tasks are particularly relevant for real-world coding scenarios where developers often need to insert code between existing sections.

The Qwen3-Coder evaluation framework includes several FIM benchmarks:

1. **HumanEval-Infilling**: Single-line code completion based on the HumanEval dataset
2. **CrossCodeEval (CCEval)**: Multi-language code completion with cross-file context
3. **CrossCodeLongEval (CCLongEval)**: Long-context code completion with cross-file context
4. **RepoEval**: Repository-level code completion with multi-file context

Sources: [qwencoder-eval/base/benchmarks/fim-bench/README.md:1-51](), [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/humaneval_fim.py:115-188]()

## 2. FIM Benchmark Architecture

The FIM benchmarks follow a consistent evaluation architecture that processes input data, generates completions, and evaluates the results against ground truth.

### FIM Benchmark System Architecture
```mermaid
flowchart TD
    subgraph "Input Processing"
        DATA["JSONL Dataset Files"]
        TOKENIZER["AutoTokenizer.from_pretrained"]
        PROMPT["prepare_prompt()"]
    end

    subgraph "Model Inference"
        VLLM["LLM(model, tensor_parallel_size)"]
        SAMPLING["SamplingParams(temperature=0)"]
        GENERATION["llm.generate()"]
    end

    subgraph "Evaluation Functions"
        EM["cal_exact_match()"]
        ES["cal_edit_sim()"]
        ES_REPO["cal_edit_sim_repoeval()"]
        PROCESS["process_examples()"]
    end

    subgraph "Metric Computation"
        MULTILANG["compute_metric_stmt_multilang()"]
        SINGLE["compute_metric_stmt()"]
    end

    DATA --> TOKENIZER
    TOKENIZER --> PROMPT
    PROMPT --> VLLM
    SAMPLING --> VLLM
    VLLM --> GENERATION
    GENERATION --> PROCESS
    PROCESS --> EM
    PROCESS --> ES
    PROCESS --> ES_REPO
    EM --> MULTILANG
    ES --> MULTILANG
    ES_REPO --> SINGLE

    RESULTS["results.json + detailed_results.json"]
    
    MULTILANG --> RESULTS
    SINGLE --> RESULTS
```

### FIM Benchmark Core Functions
```mermaid
classDiagram
    class humaneval_fim {
        +humaneval_fim(custom_args)
        +evaluate_results(results_file)
        +print_results_table(results)
    }
    
    class cceval {
        +cceval(custom_args)
        +build_dataset(args)
        +model_inference(args)
    }
    
    class repoeval {
        +repoeval(custom_args)
        +build_dataset(args) 
        +model_inference(args)
    }
    
    class cclongeval {
        +cclongeval(custom_args)
        +build_dataset(args)
        +model_inference(args)
    }
    
    class eval_metric {
        +compute_metric_stmt()
        +compute_metric_stmt_multilang()
        +cal_exact_match()
        +cal_edit_sim()
        +cal_edit_sim_repoeval()
        +process_examples()
    }
    
    class utils {
        +prepare_prompt()
    }
```

Sources: [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/humaneval_fim.py:115-188](), [qwencoder-eval/base/benchmarks/fim-bench/cceval/cceval.py:23-159](), [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py:173-476](), [qwencoder-eval/base/benchmarks/fim-bench/utils.py:6-41]()

## 3. FIM Token Format

Qwen3-Coder uses special tokens to mark the prefix, middle, and suffix sections in FIM tasks. The token format varies based on the model being evaluated.

```mermaid
flowchart LR
    subgraph "FIM Token Format"
        PREFIX["Prefix Token"] --> LEFT["Left Context"]
        LEFT --> SUFFIX["Suffix Token"]
        SUFFIX --> RIGHT["Right Context"]
        RIGHT --> MIDDLE["Middle Token"]
        MIDDLE --> COMPLETION["Model Completion"]
    end
```

The specific tokens used depend on the model:

| Model | Prefix Token | Middle Token | Suffix Token |
|-------|-------------|--------------|--------------|
| Qwen | `<\|fim_prefix\|>` | `<\|fim_middle\|>` | `<\|fim_suffix\|>` |
| Qwen1.5 | `<fim_prefix>` | `<fim_middle>` | `<fim_suffix>` |
| DeepSeek | `<｜fim▁begin｜>` | `<｜fim▁end｜>` | `<｜fim▁hole｜>` |

Sources: [qwencoder-eval/base/benchmarks/fim-bench/utils.py:1-41]()

## 4. HumanEval-Infilling Benchmark

The HumanEval-Infilling benchmark evaluates the model's ability to complete single lines of code in various programming languages.

### 4.1 Dataset Structure

The HumanEval-Infilling dataset is derived from the original HumanEval dataset and contains code samples with intentional gaps that need to be filled.

```mermaid
classDiagram
    class HumanEvalFIMSample {
        name: String
        language: String
        prompt: String
        suffix: String
        canonical_solution: String
        tests: String
    }
```

Each sample contains:
- `name`: Identifier for the problem
- `language`: Programming language (Python, Java, JavaScript)
- `prompt`: Code before the gap (prefix)
- `suffix`: Code after the gap (suffix)
- `canonical_solution`: The correct code to fill the gap
- `tests`: Test cases to verify the solution

Sources: [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/data/fim_singleline.jsonl:1-11]()

### 4.2 Evaluation Process

The HumanEval-Infilling benchmark follows this evaluation process:

### HumanEval FIM Evaluation Pipeline
```mermaid
flowchart TD
    JSONL["fim_singleline.jsonl"] --> LOAD["Load with json.loads()"]
    LOAD --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    TOKENIZER --> PROMPT["prepare_prompt(tokenizer, 'line_completion')"]
    PROMPT --> VLLM["LLM(model, tensor_parallel_size=tp)"]
    VLLM --> PARAMS["SamplingParams(temperature=0, max_tokens=gen_length)"]
    PARAMS --> GENERATE["llm.generate(prompts, sampling_params)"]
    GENERATE --> PROCESS["output.outputs[0].text"]
    PROCESS --> EVAL["evaluate_results(results_file)"]
    EVAL --> METRICS["Calculate per-language:
    - exact_match_rate
    - average_edit_similarity"]
    METRICS --> TABLE["print_results_table()"]
    METRICS --> JSON["results.json output"]
```

The `humaneval_fim()` function performs the complete evaluation:

| Step | Implementation | Key Parameters |
|------|----------------|----------------|
| Model Loading | `LLM(model_name_or_path, tensor_parallel_size=args.tp)` | `trust_remote_code=True` |
| Prompt Preparation | `prepare_prompt(tokenizer, "line_completion", model_type)` | `codelm_leftright_context` |
| Generation | `llm.generate(prompts, sampling_params)` | `temperature=0, max_tokens=64` |
| Evaluation | `evaluate_results(results_file)` | Per-language exact match and similarity |
| Output | `print_results_table(results)` | Rich table format with overall results |

Sources: [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/humaneval_fim.py:115-188](), [qwencoder-eval/base/benchmarks/fim-bench/hm_fim/humaneval_fim.py:23-85](), [qwencoder-eval/base/benchmarks/fim-bench/run_hm_fim.sh:9-13]()

## 5. CrossCodeEval (CCEval)

CrossCodeEval evaluates code completion across multiple programming languages with cross-file context.

### 5.1 Supported Languages and Tasks

CCEval supports multiple programming languages and completion tasks:

| Languages | Tasks |
|-----------|-------|
| Python | Line Completion |
| Java | Function Completion |
| C# | API Completion |
| TypeScript | |

```mermaid
flowchart LR
    subgraph "CCEval Tasks"
        LINE["Line Completion"] 
        FUNC["Function Completion"]
        API["API Completion"]
    end
    
    subgraph "Languages"
        PY["Python"]
        JAVA["Java"]
        CS["C#"]
        TS["TypeScript"]
    end
    
    PY --> LINE
    PY --> FUNC
    PY --> API
    JAVA --> LINE
    JAVA --> FUNC
    JAVA --> API
    CS --> LINE
    CS --> FUNC
    CS --> API
    TS --> LINE
    TS --> FUNC
    TS --> API
```

Sources: [qwencoder-eval/base/benchmarks/fim-bench/cceval/cceval.py:108-109]()

### 5.2 Evaluation Process

The CCEval benchmark follows this evaluation process:

### CCEval Evaluation Pipeline
```mermaid
flowchart TD
    subgraph "Dataset Building"
        LANGS["args.languages (python, java, csharp, typescript)"]
        TASK["args.task (line_completion, function_completion, api_completion)"]
        PROMPT_FILE["task_prompt_file = args.prompt_file.replace('LANGUAGE', language)"]
        BUILD["build_dataset(args)"]
    end
    
    subgraph "Model Inference"
        VLLM["LLM(model, tensor_parallel_size=args.tp, distributed_executor_backend='ray')"]
        PARAMS["SamplingParams(temperature=0, top_p=1, max_tokens=args.gen_length)"]
        GENERATE["llm.generate(prompts, sampling_params)"]
    end
    
    subgraph "Post-processing"
        EXTRACT["cur_pred.outputs[0].text.split('<|fim_pad|>')[0].split('<|file_sep|>')[0]"]
        SAVE["prediction.jsonl per language/task"]
    end
    
    subgraph "Evaluation"
        COMPUTE["compute_metric_stmt_multilang(args)"]
        METRICS["Per-language EM, ES, ES_RepoEval"]
        AGGREGATE["Weighted average across languages"]
    end

    LANGS --> BUILD
    TASK --> BUILD
    PROMPT_FILE --> BUILD
    BUILD --> VLLM
    VLLM --> PARAMS
    PARAMS --> GENERATE
    GENERATE --> EXTRACT
    EXTRACT --> SAVE
    SAVE --> COMPUTE
    COMPUTE --> METRICS
    METRICS --> AGGREGATE
```

The `cceval()` function coordinates the multi-language evaluation:

| Function | Purpose | Key Implementation |
|----------|---------|-------------------|
| `build_dataset()` | Load and prepare prompts | `task_prompt_file.replace('LANGUAGE', language)` |
| `model_inference()` | Generate completions | `enforce_eager=True, distributed_executor_backend="ray"` |
| `compute_metric_stmt_multilang()` | Calculate metrics | Per-language processing with `ts_lib.replace('LANGUAGE', language)` |

Sources: [qwencoder-eval/base/benchmarks/fim-bench/cceval/cceval.py:23-98](), [qwencoder-eval/base/benchmarks/fim-bench/cceval/cceval.py:100-159](), [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py:341-476]()

## 6. CrossCodeLongEval (CCLongEval)

CrossCodeLongEval extends CCEval to evaluate code completion in long-context scenarios with cross-file context.

### 6.1 Supported Tasks

CCLongEval supports the same tasks as CCEval but with longer context:

- Line Completion
- Function Completion
- API Completion
- Chunk Completion (additional task)

The evaluation process is similar to CCEval but with longer context windows.

Sources: [qwencoder-eval/base/benchmarks/fim-bench/cclongeval/cclong.py:18-140]()

## 7. RepoEval

RepoEval evaluates code completion at the repository level, considering multi-file context and cross-file dependencies.

### 7.1 Supported Tasks

RepoEval supports the following tasks:

- Line Completion
- Function Completion
- API Completion
- Chunk Completion

```mermaid
flowchart TD
    subgraph "RepoEval Architecture"
        DATA["Repository Data"] --> BUILD["Build Dataset
        (build_dataset)"]
        BUILD --> INFERENCE["Model Inference
        (model_inference)"]
        INFERENCE --> COMPUTE["Compute Metrics
        (compute_metric_stmt)"]
        COMPUTE --> RESULTS["Results JSON"]
    end
```

Sources: [qwencoder-eval/base/benchmarks/fim-bench/repoeval/repoeval.py:20-142]()

## 8. Evaluation Metrics

The FIM benchmarks use several metrics to evaluate model performance, implemented in `eval_metric.py`:

### 8.1 Code Tokenization

Before metric calculation, code is tokenized using `tokenize_code()` to handle formatting differences:

| Tokenization Step | Implementation |
|-------------------|----------------|
| Symbol separation | `re.sub(r"([^A-Za-z0-9_])", r" \1 ", code)` |
| CamelCase splitting | `re.sub(r"([a-z])([A-Z])", r"\1 \2", code)` |
| Whitespace normalization | `re.sub(r"\s+", " ", code)` |
| Quote normalization | Replace `"` and `'` with `` ` `` |

### 8.2 Exact Match (EM)

Exact Match measures tokenized exact matching between predictions and ground truth:

```
def cal_exact_match(references, hypotheses):
    em_score = []
    for pred, gold in zip(hypotheses, references):
        em_score.append(tokenize_code(pred) == tokenize_code(gold))
    return np.mean(em_score)
```

### 8.3 Edit Similarity (ES)

Edit Similarity uses fuzzy string matching with `fuzz.ratio()` from the `fuzzywuzzy` library:

```
def cal_edit_sim(references, hypotheses):
    total = len(references)
    edit_sim = 0.0
    for pred, gt in zip(hypotheses, references):
        pred = pred.strip()
        gt = gt.strip()
        edit_sim += fuzz.ratio(pred, gt)
    return edit_sim / total
```

### 8.4 RepoEval Edit Similarity

RepoEval uses normalized edit distance with `editdistance.eval()`:

```
def cal_edit_sim_repoeval(references, hypotheses):
    total = len(references)
    edit_sim = 0.0
    for pred, gt in zip(hypotheses, references):
        pred = pred.strip()
        gt = gt.strip()
        if max(len(pred), len(gt)) == 0:
            continue
        edit_sim += 1 - editdistance.eval(pred, gt) / max(len(pred), len(gt))
    return edit_sim / total
```

### 8.5 Function Completion Processing

For function completion tasks, `get_function_completion()` extracts function bodies using tree-sitter parsing:

| Processing Step | Implementation |
|----------------|----------------|
| Parse validation | `get_valid_completion()` with `is_parse_valid()` |
| Function extraction | `get_functions()` using tree-sitter AST |
| Body extraction | Extract from `function_definition` nodes |

### 8.6 Metric Computation Pipeline

The `process_examples()` function handles task-specific processing before metric calculation:

```mermaid
flowchart LR
    SAMPLE["Model Prediction"] --> TASK{"Task Type?"}
    TASK -->|"function_completion"| PARSE["get_valid_completion()"]
    TASK -->|"other"| TRUNCATE["Truncate to target lines"]
    PARSE --> EXTRACT["get_function_completion()"]
    EXTRACT --> METRICS["Calculate EM, ES, ES_RepoEval"]
    TRUNCATE --> METRICS
```

Sources: [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py:21-83](), [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py:43-58](), [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py:163-204](), [qwencoder-eval/base/benchmarks/fim-bench/eval_metric.py:140-171]()

## 9. Running FIM Benchmarks

The FIM benchmarks can be run using the provided shell scripts:

### 9.1 HumanEval-Infilling

```bash
bash ./run_hm_fim.sh <model_path> <output_dir> <tp>
```

### 9.2 CrossCodeEval

```bash
bash ./run_cceval.sh <model_path> <output_dir> <tp>
```

### 9.3 CrossCodeLongEval

```bash
bash ./run_cclongeval.sh <model_path> <output_dir> <tp>
```

### 9.4 RepoEval

```bash
bash ./run_repoeval.sh <model_path> <output_dir> <tp>
```

Parameters:
- `<model_path>`: Path to the pretrained model
- `<output_dir>`: Directory to save evaluation results
- `<tp>`: Number of GPUs for tensor parallelism

Sources: [qwencoder-eval/base/benchmarks/fim-bench/README.md:1-51](), [qwencoder-eval/base/benchmarks/fim-bench/run_hm_fim.sh:1-13]()

## 10. Context Modes

The FIM benchmarks support different context modes controlled by the `model_type` parameter:

1. `codelm_leftright_context`: Uses left and right context without cross-file context
2. `codelm_right_cfc_left`: Uses left and right context with cross-file context

```mermaid
flowchart LR
    subgraph "Context Modes"
        direction TB
        subgraph "codelm_leftright_context"
            LEFT1["Left Context"] --> RIGHT1["Right Context"]
        end
        
        subgraph "codelm_right_cfc_left"
            LEFT2["Left Context"] --> RIGHT2["Right Context"]
            RIGHT2 --> CFC["Cross-File Context"]
        end
    end
```

Key parameters:
- `cfc_seq_length`: Maximum length for cross-file context (default: 512)
- `right_context_length`: Maximum length for right context (default: 512)
- `gen_length`: Length of code completion to generate (default: 50)
- `max_seq_length`: Maximum total sequence length (default: 2048)

Sources: [qwencoder-eval/base/benchmarks/fim-bench/utils.py:1-41](), [qwencoder-eval/base/benchmarks/fim-bench/README.md:17-27]()

---

# Page: Repository-level and Execution Benchmarks

# Repository-level and Execution Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/base/benchmarks/ExecRepoBench/README.md](qwencoder-eval/base/benchmarks/ExecRepoBench/README.md)
- [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py](qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py)
- [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py](qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py)

</details>



This document covers ExecRepoBench, a repository-level benchmark that evaluates code completion models through executable code testing with multi-file context. The benchmark validates both syntactic correctness and functional correctness by executing completed code within isolated conda environments and running repository-specific test suites.

The benchmark consists of two main components:
- **Sample Creation and Environment Management**: [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py]() - Creates test samples using multi-level grammar-based masking and manages conda environments
- **Generation and Evaluation Pipeline**: [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py]() - Generates code completions using vLLM and validates execution correctness

For general evaluation framework architecture, see [Evaluation System Architecture](#6.1). For other code generation benchmarks, see [Code Generation and Instruction Following Benchmarks](#6.3) and [Fill-in-the-Middle Benchmarks](#6.4).

## ExecRepoBench Overview

ExecRepoBench is a repository-level benchmark containing 1,200 samples from active Python repositories. Unlike traditional code completion benchmarks that only check syntactic correctness, ExecRepoBench validates generated code through actual execution within the repository's environment using `subprocess.run()` to execute `evaluate_repo.py` test scripts.

### End-to-End Benchmark Pipeline

```mermaid
flowchart TD
    subgraph repos["Repository Preparation"]
        A[repo_root_path] --> B["glob.glob recursively"]
        B --> C["Filter .py files"]
        C --> D["utils.safe_read_files"]
    end
    
    subgraph create["Sample Creation - create_test_repo.py"]
        E["create_samples"] --> F["prepare_multi_level_completion"]
        F --> G["tree_sitter_languages.get_parser"]
        G --> H["traverse_tree node"]
        H --> I["Sample multi_level_nodes"]
        I --> J["utils.get_relevance context ranking"]
    end
    
    subgraph sample["Test Sample dict"]
        K["test_sample"] --> L["repo_name str"]
        K --> M["file_name str"] 
        K --> N["prefix_code str"]
        K --> O["suffix_code str"]
        K --> P["middle_code str ground truth"]
        K --> Q["context_code List[Tuple]"]
        K --> R["fill_type str"]
    end
    
    subgraph gen["Generation Pipeline - eval.py"]
        S["generate_samples"] --> T["get_prompt with tokenizer"]
        T --> U["vllm.LLM model"]
        U --> V["vllm.SamplingParams"]
        V --> W["model.generate"]
        W --> X["generated_middle_code str"]
    end
    
    subgraph exec["Execution Validation - eval.py"]
        Y["evaluate_correctness"] --> Z["tempfile.TemporaryDirectory"]
        Z --> AA["utils.copy_src_to_dest"]
        AA --> AB["write completed code"]
        AB --> AC["subprocess.run evaluate_repo.py"]
        AC --> AD["is_pass float and stderr str"]
    end
    
    A --> E
    E --> K
    K --> S
    S --> X
    X --> Y
    Y --> AD
```

The pipeline consists of four stages:
1. **Repository Preparation**: Load Python files from repositories using `glob.glob()` with recursive search
2. **Sample Creation**: Use `prepare_multi_level_completion()` with tree-sitter parsing and grammar-based masking
3. **Generation**: Format prompts with `get_prompt()` and generate completions using `vllm.LLM`
4. **Validation**: Execute completed code with `evaluate_correctness()` and return binary pass/fail results

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:192-262](), [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:260-305](), [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:36-61]()

## Multi-level Grammar-based Completion

The benchmark employs a tree-sitter-based masking strategy through `prepare_multi_level_completion()` to identify different types of code constructs for masking. This approach creates realistic completion scenarios at various abstraction levels using AST node analysis.

### Node Type Classification and Sampling

| Node Category | Tree-sitter Types in `utils.language_symbols` | Sampling Ratio in `_sampling_ratio` | `NODE_TYPE2LEVEL` Mapping |
|---------------|-------------------|----------------|------------------|
| Imports | `IMPORT_TYPE` | 0.1 | statement |
| Comments | `COMMENT_TYPE` | 0.05 | statement |
| Control Flow (if/for/while) | `IF_STATEMENT_TYPE`, `FOR_STATEMENT_TYPE`, `WHILE_STATEMENT_TYPE` | 0.15, 0.15, 0.1 | block |
| Functions/Classes | `FUNCTION_TYPE`, `CLASS_TYPE` | 0.1 each | block |
| Expressions | `ASSIGNMENT_STATEMENT_TYPE`, `EXPRESSION_STATEMENT_TYPE` | 0.05 each | expression |
| Returns | `RETURN_STATEMENT_TYPE` | 0.1 | statement |

### Grammar Analysis and Masking Pipeline

```mermaid
flowchart TD
    subgraph parse["Tree-sitter Parsing"]
        A["code bytes.encode utf8"] --> B["tree_sitter_languages.get_parser language"]
        B --> C["parser.parse code_bytes"]
        C --> D["tree.root_node"]
    end
    
    subgraph traverse["AST Traversal - traverse_tree"]
        D --> E["cursor = node.walk"]
        E --> F["cursor.goto_first_child"]
        F --> G["yield cursor.node"]
        G --> H["cursor.goto_next_sibling"]
    end
    
    subgraph classify["Node Classification"]
        G --> I["import_nodes list"]
        G --> J["comment_nodes list"] 
        G --> K["if_statement_nodes list"]
        G --> L["for_statement_nodes list"]
        G --> M["while_statement_nodes list"]
        G --> N["class_nodes list"]
        G --> O["function_nodes list"]
        G --> P["assignment_nodes list"]
        G --> Q["expression_nodes list"]
        G --> R["return_statement_nodes list"]
    end
    
    subgraph sample["Sampling Strategy"]
        S["multi_level_nodes list of 10 lists"] --> T["_sampling_ratio dict"]
        I --> S
        J --> S
        K --> S
        L --> S
        M --> S
        N --> S
        O --> S
        P --> S
        Q --> S
        R --> S
        T --> U["sampling_ratio / np.sum"]
        U --> V["np.random.choice p=sampling_ratio"]
        V --> W["chosen_type_idx int"]
    end
    
    subgraph mask["Masking Selection"]
        W --> X["chosen_type_nodes = multi_level_nodes[idx]"]
        X --> Y["np.random.choice from chosen_type_nodes"]
        Y --> Z["masked_node tree_sitter.Node"]
        Z --> AA["prefix = code_bytes[:start_byte]"]
        Z --> AB["middle = code_bytes[start:end]"]
        Z --> AC["suffix = code_bytes[end_byte:]"]
    end
```

The `prepare_multi_level_completion()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:57-156]() implements this logic:
1. Parse code with `tree_sitter_languages.get_parser(language)` 
2. Traverse AST using `traverse_tree(root_node)` cursor-based traversal
3. Classify nodes into 10 categories using `utils.language_symbols[language]` mappings
4. Sample node type with probability proportional to `_sampling_ratio` dict
5. Randomly select specific node from chosen category
6. Extract `prefix_code`, `middle_code`, `suffix_code` using byte offsets

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:57-156](), [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:39-56](), [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:118-156](), [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:220-240]()

## Test Environment Setup

The `prepare_test_repo_environment()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:301-320]() creates isolated conda environments for each repository to handle different dependency requirements and avoid conflicts during execution testing.

### Environment Creation Pipeline

```mermaid
flowchart TD
    subgraph loop["Repository Loop"]
        A["os.listdir repo_root_path"] --> B["for repo_name in repo_names"]
        B --> C["skip if repo_name == build or startswith ."]
    end
    
    subgraph path["PATH Configuration"]
        D["os.environ[PATH] = conda_dir/bin: + os.environ[PATH]"]
        D --> E["Base conda available"]
    end
    
    subgraph conda["Conda Environment Creation"]
        E --> F["if not os.path.exists env_dir/envs/repo_name"]
        F --> G["subprocess.run conda create -p env_dir/envs/repo_name python=3.9 -y"]
        G --> H["os.environ[PATH] = env_dir/envs/repo_name/bin: + os.environ[PATH]"]
    end
    
    subgraph deps["Dependency Installation"]
        H --> I["if os.path.exists repo_root_path/repo_name/requirements.txt"]
        I --> J["subprocess.run cd repo; pip install -r requirements.txt"]
        J --> K["subprocess.run cd repo; pip install -e ."]
        K --> L["subprocess.run pip install pytest pytest-cov pytest-benchmark"]
        L --> M["pip install coincidence cssutils docutils openpyxl hypothesis pycodestyle"]
    end
    
    C --> D
```

Each repository environment setup includes:
1. **Base Conda**: Create Python 3.9 environment at `env_dir/envs/repo_{repo_name}` using `subprocess.run()`
2. **Repository Dependencies**: Install from `requirements.txt` if exists using `pip install -r`
3. **Editable Install**: Install repository package with `pip install -e .` at [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:317]()
4. **Testing Frameworks**: Install `pytest`, `pytest-cov`, `pytest-benchmark` at [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:318]()
5. **Additional Tools**: Install `coincidence`, `cssutils`, `docutils`, `openpyxl`, `hypothesis`, `pycodestyle`

The `os.environ["PATH"]` is modified twice:
- Line 308: Add `conda_dir/bin` for conda command availability
- Line 312: Add `env_dir/envs/repo_{repo_name}/bin` for pip installation in correct environment

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:301-320](), [qwencoder-eval/base/benchmarks/ExecRepoBench/README.md:10-20]()

## Execution-based Evaluation

The core innovation of ExecRepoBench is its execution-based validation through `evaluate_correctness()` at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:36-61](). Instead of just checking syntax, it verifies that generated code works correctly within the repository context by running tests.

### Correctness Evaluation Pipeline

```mermaid
flowchart TD
    subgraph input["Input Data"]
        A["obj dict with keys"] --> B["repo_name str"]
        A --> C["file_name str"]
        A --> D["prefix_code str"]
        A --> E["generated_middle_code str or middle_code"]
        A --> F["suffix_code str"]
    end
    
    subgraph prep["Code Preparation"]
        D --> G["code = prefix_code + middle_code + suffix_code"]
        E --> G
        F --> G
    end
    
    subgraph temp["Temporary Repository Setup"]
        G --> H["with tempfile.TemporaryDirectory as executable_repo_root_path"]
        H --> I["utils.copy_src_to_dest repo_dir executable_repo_root_path repo_name"]
        I --> J["masked_file = executable_repo_root_path/file_name"]
        J --> K["open masked_file w .write code"]
    end
    
    subgraph env["Environment Configuration"]
        K --> L["os.environ[PATH] = env_path/repo_name/bin: + os.environ[PATH]"]
        L --> M["os.chdir executable_repo_root_path/repo_name"]
    end
    
    subgraph exec["Test Execution"]
        M --> N["subprocess.run python evaluate_repo.py shell=True"]
        N --> O["stdout=subprocess.PIPE stderr=subprocess.PIPE"]
        O --> P["timeout=240 seconds"]
    end
    
    subgraph result["Result Processing"]
        P --> Q["try results = subprocess.run"]
        Q --> R["except subprocess.TimeoutExpired"]
        R --> S["return 0.0 The command timed out"]
        Q --> T["if results.returncode != 0"]
        T --> U["return 0.0 results.stderr.decode utf8"]
        Q --> V["return 1.0 empty string"]
    end
```

The `evaluate_correctness()` function performs the following steps:

1. **Code Assembly**: Concatenate `prefix_code + middle_code + suffix_code` to form complete file at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:42]()
2. **Temporary Copy**: Use `tempfile.TemporaryDirectory()` context manager and `utils.copy_src_to_dest()` to create isolated repository copy
3. **File Overwrite**: Write completed code to `masked_file` path at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:48-49]()
4. **Environment Setup**: 
   - Set `os.environ["PATH"]` to prepend `env_path/repo_{repo_name}/bin` at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:52]()
   - Change directory with `os.chdir()` at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:53]()
5. **Test Execution**: Run `python evaluate_repo.py` with `subprocess.run()` at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:56]()
   - `timeout=240` seconds to prevent hanging
   - Capture `stdout` and `stderr` pipes
6. **Result Validation**:
   - Return `(1.0, "")` if `results.returncode == 0` (success)
   - Return `(0.0, stderr)` if `returncode != 0` (test failure)
   - Return `(0.0, timeout_message)` if `subprocess.TimeoutExpired` exception

### Parallel Evaluation Orchestration

The `evaluate_objs_correctness()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:63-68]() wraps `evaluate_correctness()` for parallel execution:

```mermaid
flowchart TD
    subgraph worker["Worker Function - evaluate_objs_correctness"]
        A["objs list worker_id workers args"] --> B["for obj in tqdm.tqdm objs position=worker_id"]
        B --> C["is_pass stderr = evaluate_correctness obj args"]
        C --> D["obj[is_pass] = is_pass"]
        C --> E["obj[stderr] = stderr"]
        D --> F["return objs"]
        E --> F
    end
    
    subgraph main["Main Evaluation - evaluate_all_correctness"]
        G["utils.read_jsonl_file args.output_path"] --> H["for obj in tqdm.tqdm objs"]
        H --> I["obj[es] = evaluate_es_score obj"]
        I --> J["utils.multi_tasks_from_objs objs workers task chunk_size args"]
        J --> K["results dict pass_at_1 es"]
        K --> L["results_dict = collections.defaultdict list"]
        L --> M["for obj in objs results_dict[obj[fill_type]].append obj"]
        M --> N["for k in results_dict: results[k:es] results[k:pass@1]"]
    end
```

The `evaluate_all_correctness()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:76-103]() orchestrates parallel evaluation:
- Calculate Edit Similarity scores with `evaluate_es_score()` before execution
- Use `utils.multi_tasks_from_objs()` with `workers` parameter for parallel processing
- Compute overall `pass_at_1` and `es` metrics
- Generate per-`fill_type` breakdown metrics for different completion categories

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:36-61](), [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:63-68](), [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:76-103](), [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:321-343]()

## Sample Creation and Context Ranking

The `create_samples()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:192-262]() creates test samples with ranked contextual information to simulate realistic development scenarios where developers have access to related files.

### Sample Generation Loop

```mermaid
flowchart TD
    subgraph iteration["Sample Iteration Loop - while i < n_samples"]
        A["np.random.choice python_repo_files.keys"] --> B["masked_file str"]
        B --> C["code = python_repo_files[masked_file]"]
    end
    
    subgraph context["Context Collection"]
        C --> D["context_code = {} dict"]
        D --> E["for file_name in python_repo_files"]
        E --> F["if file_name != masked_file"]
        F --> G["new_file_name = file_name.replace repo_root_path"]
        G --> H["context_code[new_file_name] = file_code"]
    end
    
    subgraph masking["Masking Strategy - based on i value"]
        C --> I["if i < 3: random_lines_to_mask max_masked_line=1"]
        C --> J["elif i < 6: random_lines_to_mask max_masked_line=10"]
        C --> K["elif i < 9: random_spans_to_mask max_masked_char=30"]
        C --> L["else: prepare_multi_level_completion"]
        I --> M["fill_type = Random Single-line"]
        J --> N["fill_type = Random Multi-line"]
        K --> O["fill_type = Random Span"]
        L --> P["fill_type = grammar-based: node_level"]
    end
    
    subgraph ranking["Relevance Ranking"]
        H --> Q["utils.get_relevance created_sample tokenizer"]
        Q --> R["relevance scores list"]
        R --> S["sorted_index = np.argsort relevance"]
        S --> T["sorted_context_code_files = [sorted_context_code_files[index]][::-1]"]
    end
    
    subgraph sample["created_sample dict"]
        U["created_sample"] --> V["repo_name str"]
        U --> W["file_name str"] 
        U --> X["prefix_code str"]
        U --> Y["suffix_code str"]
        U --> Z["middle_code str"]
        U --> AA["context_code List[Tuple] sorted"]
        U --> AB["fill_type str"]
        T --> AA
        M --> AB
        N --> AB
        O --> AB
        P --> AB
    end
    
    subgraph filter["Quality Filters"]
        Z --> AC["len middle_code.strip > 10"]
        Z --> AD["len middle_code.strip < 512"]
        Z --> AE["middle_code.strip not in middle_code_set"]
        Z --> AF["# not in middle_code"]
        AC --> AG["continue if fail"]
        AD --> AG
        AE --> AG
        AF --> AG
        AG --> AH["test_data.append created_sample"]
        AH --> AI["middle_code_set.add"]
    end
```

The benchmark creates `n_samples=100` samples per repository with the following distribution:
- Samples 0-2: Single-line completions using `create_prefix_suffix_code(random_lines_to_mask=True, max_masked_line=1)`
- Samples 3-5: Multi-line completions using `create_prefix_suffix_code(random_lines_to_mask=True, max_masked_line=10)`
- Samples 6-8: Random span completions using `create_prefix_suffix_code(random_spans_to_mask=True, max_masked_char=30)`
- Samples 9-99: Grammar-based completions using `prepare_multi_level_completion(code, language="python")`

Quality filters at [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:241-242]():
- `len(middle_code.strip()) > 10` - Minimum 10 characters
- `len(middle_code.strip()) < 512` - Maximum 512 characters  
- `middle_code.strip() not in middle_code_set` - No duplicates
- `"#" not in middle_code` - No comment-only completions

Context ranking uses `utils.get_relevance()` with tokenizer-based similarity, then sorts files by relevance score using `np.argsort(relevance)[::-1]` for descending order.

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:192-262](), [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:206-220](), [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:252-258]()

## Generation Pipeline and Prompt Formatting

The `generate_samples()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:260-305]() implements the code generation pipeline using vLLM for efficient batch inference.

### Model-Specific Prompt Construction

The `get_prompt()` function at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:113-258]() constructs prompts based on model architecture using model-specific templates:

```mermaid
flowchart TD
    subgraph input["Input Processing"]
        A["obj dict tokenizer args"] --> B["context_code_files List[Tuple]"]
        A --> C["prefix_code str"]
        A --> D["suffix_code str"]
    end
    
    subgraph context["Context Token Management"]
        B --> E["context_code list"]
        B --> F["context_code_tokens = 0"]
        F --> G["for file_name, file_code in context_code_files"]
        G --> H["cur_tokens = tokenizer.tokenize file_code"]
        H --> I["if len cur_tokens + context_code_tokens < args.max_context_tokens"]
        I --> J["context_code.append file_name file_code"]
        I --> K["else utils.truncate_prompt side=right"]
        J --> L["if args.context_order == close: context_code = context_code[::-1]"]
    end
    
    subgraph truncate["Prefix/Suffix Truncation"]
        C --> M["max_in_file_tokens = args.max_tokens - args.max_generation_tokens - args.max_context_tokens"]
        M --> N["prefix_code = utils.truncate_prompt max_num_tokens=max_in_file_tokens//2 side=left"]
        D --> O["suffix_code = utils.truncate_prompt max_num_tokens=max_in_file_tokens//2 side=right"]
    end
    
    subgraph format["Model-Specific Formatting"]
        P["if codeqwen1.5-base in args.model_name"] --> Q["repo_start = <repo_name>obj[repo_name]"]
        Q --> R["repo_content += <file_sep>f c"]
        R --> S["prompt_template.CODEQWEN_BASE_TEMPLATE.format"]
        
        T["elif qwen2.5-coder-base- in args.model_name"] --> U["repo_start = <|repo_name|>obj[repo_name]"]
        U --> V["repo_content += <|file_sep|>f c"]
        V --> W["prompt_template.QWEN_CODER_TEMPLAT.format"]
        
        X["elif starcoder- in args.model_name"] --> Y["if prompt_with_suffix: get_continue_prompt_with_suffix"]
        Y --> Z["else: prompt_template.CODEQWEN_BASE_TEMPLATE.format"]
        
        AA["elif deepseek-coder in args.model_name"] --> AB["repo_content = [f content]"]
        AB --> AC["prompt_template.DEEPSEEK_CODER_BASE_TEMPLATE.format"]
        
        AD["elif qwen2.5-coder-C in args.model_name"] --> AE["prompt_template.REPO_COMPLETE_TEMPLATE.format"]
        AE --> AF["tokenizer.apply_chat_template messages add_generation_prompt"]
    end
    
    L --> P
    L --> T
    L --> X
    L --> AA
    L --> AD
```

### Prompt Template Strategies

The benchmark supports multiple prompt formats:

| Model Name Pattern | Template | Special Tokens | Context Ordering |
|-------------------|----------|----------------|------------------|
| `qwen2.5-coder-base-*` | `QWEN_CODER_TEMPLAT` | `<\|repo_name\|>`, `<\|file_sep\|>` | Supports `args.context_order` |
| `codeqwen1.5-base` | `CODEQWEN_BASE_TEMPLATE` | `<repo_name>`, `<file_sep>` | Supports `args.context_order` |
| `deepseek-coder` | `DEEPSEEK_CODER_BASE_TEMPLATE` | `#` for file headers | No special repo tokens |
| `starcoder-*`, `starcoder2-*` | `STARCODER2_BASE_TEMPLATE` or suffix-based | `<repo_name>`, `<file_sep>` | Conditional suffix format |
| `qwen2.5-coder-C` (Instruct) | `REPO_COMPLETE_TEMPLATE` + `apply_chat_template` | System/user messages | Chat-based formatting |
| Other models | `get_continue_prompt_with_suffix` | `## filename` prefix | Suffix as comments |

### Context Ordering Strategy

The `args.context_order` parameter at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:131-133]() controls context file ordering:
- `"close"`: Reverse order (`context_code[::-1]`) - most relevant files last (closest to target)
- `"far"`: Original order - most relevant files first

### vLLM Generation Pipeline

```mermaid
flowchart TD
    subgraph load["Model Loading"]
        A["vllm.LLM model=args.model_dir"] --> B["tensor_parallel_size=args.tensor_parallel_size"]
        B --> C["worker_use_ray=True"]
        C --> D["trust_remote_code=True"]
        D --> E["enforce_eager=True"]
    end
    
    subgraph params["Sampling Parameters"]
        F["vllm.SamplingParams"] --> G["temperature=0.0"]
        G --> H["top_p=0.95"]
        H --> I["max_tokens=args.max_generation_tokens"]
        I --> J["extra_params stop_token_ids"]
    end
    
    subgraph gen["Batch Generation"]
        K["prompts = [obj[input] for obj in objs]"] --> L["outputs = model.generate prompts sampling_params"]
        L --> M["for obj, o in zip objs outputs"]
        M --> N["obj[generated_middle_code] = o.outputs[0].text"]
    end
    
    subgraph save["Output Saving"]
        N --> O["generated_objs.append obj"]
        O --> P["utils.write_jsonl_file generated_objs args.output_path"]
    end
    
    E --> L
    J --> L
```

The generation pipeline at [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:292-304]():
1. Initialize `vllm.LLM` with tensor parallelism and Ray workers
2. Configure `vllm.SamplingParams` with `temperature=0.0` for deterministic greedy decoding
3. Add model-specific `stop_token_ids` (e.g., `<file_sep>` for CodeQwen)
4. Batch generate with `model.generate(prompts, sampling_params)`
5. Extract `o.outputs[0].text` for each output
6. Save results to JSONL with `utils.write_jsonl_file()`

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:113-258](), [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:260-305](), [qwencoder-eval/base/benchmarks/ExecRepoBench/eval.py:292-304]()

## Command Line Interface

ExecRepoBench provides a comprehensive CLI for benchmark management:

| Action | Purpose | Key Parameters |
|--------|---------|----------------|
| `prepare_environments` | Setup conda environments for all repositories | `--repo_root_path`, `--conda_dir`, `--env_dir` |
| `prepare_repo_test_data` | Generate test samples from repositories | `--tokenizer_path`, `--testset_path` |
| `verify_all_repo_correctness` | Run execution validation on all samples | `--eval_workers`, `--output_path` |
| `output_environments` | Export environment requirements | `--env_dir` |

Example usage for evaluation:
```bash
python create_test_repo.py \
  --action verify_all_repo_correctness \
  --eval_workers 8 \
  --repo_root_path ./repos/ \
  --env_dir ./envs/ \
  --output_path ./results/verify.jsonl
```

Sources: [qwencoder-eval/base/benchmarks/ExecRepoBench/create_test_repo.py:385-409](), [qwencoder-eval/base/benchmarks/ExecRepoBench/README.md:17-38]()