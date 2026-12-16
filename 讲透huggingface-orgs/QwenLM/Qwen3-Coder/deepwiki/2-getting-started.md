<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Coder · page 2 Getting Started · fetched 2026-11-18 -->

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

