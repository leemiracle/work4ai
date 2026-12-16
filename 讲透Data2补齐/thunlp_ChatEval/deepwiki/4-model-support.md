<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 4 Model Support · fetched 2026-11-22 -->

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/model_support.md](FastChat/docs/model_support.md)
- [FastChat/docs/vicuna_weights_version.md](FastChat/docs/vicuna_weights_version.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of model support in FastChat, covering the architecture for loading and serving large language models, the 50+ models currently supported, and the mechanisms for extending support to new models. 

For specific topics, see:
- Detailed model catalog: [Supported Models List](#4.1)
- Vicuna model weights and versions: [Vicuna Models](#4.2)
- Adding custom model support: [Adding New Model Support](#4.3)
- Memory optimization techniques: [Model Quantization](#4.4)
- High-performance serving: [vLLM Integration](#4.5)

For information about deploying and serving models, see [Core Architecture](#3). For training and fine-tuning models, see [Training & Fine-tuning](#5).

## Model Support Architecture

FastChat's model support is built on two primary abstraction layers that enable broad compatibility across different model architectures and formats:

### Core Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Entry Point<br/>fastchat.serve.cli"]
        WebUI["Web Interface<br/>fastchat.serve.gradio_web_server"]
        API["OpenAI API<br/>fastchat.serve.openai_api_server"]
    end
    
    subgraph "Model Loading Pipeline"
        Adapter["BaseModelAdapter<br/>fastchat/model/model_adapter.py"]
        Registry["Model Registry<br/>get_model_adapter()<br/>register_model_adapter()"]
        Loader["Model Loading<br/>load_model()<br/>AutoTokenizer, AutoModel"]
    end
    
    subgraph "Conversation Management"
        ConvTemplate["Conversation Template<br/>fastchat/conversation.py"]
        ConvRegistry["Template Registry<br/>get_conv_template()<br/>register_conv_template()"]
        PromptBuilder["Prompt Construction<br/>get_prompt(), append_message()"]
    end
    
    subgraph "Worker Types"
        StandardWorker["Standard Worker<br/>fastchat/serve/model_worker.py<br/>ModelWorker class"]
        VLLMWorker["vLLM Worker<br/>fastchat/serve/vllm_worker.py<br/>VLLMWorker class"]
        MultiModelWorker["Multi-Model Worker<br/>fastchat/serve/multi_model_worker.py<br/>PEFT support"]
    end
    
    subgraph "Model Storage"
        HFModels["Hugging Face Hub<br/>lmsys/vicuna-*<br/>meta-llama/Llama-2-*"]
        LocalWeights["Local Model Weights<br/>File System"]
        PEFTAdapters["PEFT Adapters<br/>LoRA weights"]
    end
    
    CLI --> Adapter
    WebUI --> Adapter
    API --> Adapter
    
    Adapter --> Registry
    Registry --> Loader
    Adapter --> ConvTemplate
    ConvTemplate --> ConvRegistry
    ConvRegistry --> PromptBuilder
    
    Loader --> StandardWorker
    Loader --> VLLMWorker
    Loader --> MultiModelWorker
    
    StandardWorker --> HFModels
    StandardWorker --> LocalWeights
    MultiModelWorker --> PEFTAdapters
    VLLMWorker --> HFModels
    
    style Adapter fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConvTemplate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/fastchat/model/model_adapter.py](), [FastChat/fastchat/conversation.py](), [FastChat/fastchat/serve/model_worker.py](), [FastChat/fastchat/serve/vllm_worker.py]()

### Model Adapter System

The `BaseModelAdapter` class in [fastchat/model/model_adapter.py]() defines the interface for loading and configuring models. Each supported model family has a corresponding adapter that handles:

| Adapter Responsibility | Implementation Detail |
|------------------------|----------------------|
| **Model Loading** | Specifies how to load weights via `load_model()` method |
| **Model Path Matching** | Pattern matching on model paths to auto-detect model type |
| **Device Configuration** | GPU allocation, CPU offloading, quantization setup |
| **Generation Parameters** | Default temperature, max tokens, stop sequences |
| **Conversation Template** | Links to the appropriate prompt template |

**Key Model Adapters:**

```mermaid
graph LR
    BaseAdapter["BaseModelAdapter<br/>(Abstract Base)"]
    
    VicunaAdapter["VicunaAdapter<br/>match: vicuna, llama, alpaca"]
    Llama2Adapter["Llama2Adapter<br/>match: Llama-2-*-chat"]
    T5Adapter["T5Adapter<br/>match: fastchat-t5"]
    ChatGLMAdapter["ChatGLMAdapter<br/>match: chatglm"]
    MPTAdapter["MPTChatAdapter<br/>match: mpt-*-chat"]
    FalconAdapter["FalconAdapter<br/>match: falcon"]
    
    BaseAdapter --> VicunaAdapter
    BaseAdapter --> Llama2Adapter
    BaseAdapter --> T5Adapter
    BaseAdapter --> ChatGLMAdapter
    BaseAdapter --> MPTAdapter
    BaseAdapter --> FalconAdapter
    
    style BaseAdapter fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/fastchat/model/model_adapter.py](), [FastChat/docs/model_support.md:49-72]()

### Conversation Template System

The `Conversation` class in [fastchat/conversation.py]() manages prompt formatting for different models. Each template defines:

- **System message**: Initial instruction to the model
- **Roles**: User and assistant role names (e.g., "USER"/"ASSISTANT", "Human"/"Assistant")
- **Separators**: Tokens between turns (e.g., `</s>`, `###`)
- **Stop tokens**: Sequences that signal end of generation

**Example Conversation Templates:**

| Template Name | Model Family | User Role | Assistant Role | Separator | Stop Token |
|---------------|-------------|-----------|----------------|-----------|------------|
| `vicuna_v1.1` | Vicuna v1.1+ | USER | ASSISTANT | `</s>` | `</s>` |
| `llama-2` | Llama 2 Chat | [INST] | [/INST] | `</s>` | `</s>` |
| `chatglm` | ChatGLM | 问 | 答 | `\n` | `</s>` |
| `dolly` | Dolly | ### Instruction | ### Response | `\n\n` | `### End` |
| `oasst_pythia` | OpenAssistant | <\|prompter\|> | <\|assistant\|> | `<\|endoftext\|>` | `<\|endoftext\|>` |

**Sources:** [FastChat/fastchat/conversation.py](), [FastChat/docs/vicuna_weights_version.md:23-48]()

## Supported Model Categories

FastChat supports 50+ models across multiple categories. Models are identified by their Hugging Face repository path or local file system path.

### Primary Model Families

```mermaid
graph TB
    subgraph "LLaMA-Based Models"
        LLaMA["LLaMA/Llama 2<br/>Base Models<br/>7B, 13B, 33B, 70B"]
        Vicuna["Vicuna<br/>v1.5, v1.3, v1.1<br/>4K/16K context"]
        Alpaca["Alpaca<br/>Stanford Alpaca"]
        Guanaco["Guanaco<br/>QLoRA trained"]
        WizardLM["WizardLM<br/>Evol-Instruct"]
        LongChat["LongChat<br/>32K context"]
    end
    
    subgraph "T5-Based Models"
        FastChatT5["FastChat-T5<br/>FLAN-T5 fine-tuned<br/>3B parameter"]
    end
    
    subgraph "Independent Architectures"
        ChatGLM["ChatGLM/ChatGLM2<br/>6B bilingual model"]
        MPT["MPT-7B-Chat<br/>MosaicML"]
        Falcon["Falcon-40B<br/>TII UAE"]
        RWKV["RWKV-4-Raven<br/>RNN architecture"]
        Pythia["Pythia Models<br/>EleutherAI"]
        StableLM["StableLM<br/>Stability AI"]
    end
    
    subgraph "Specialized Models"
        Dolly["Dolly-v2<br/>Databricks"]
        RedPajama["RedPajama-INCITE<br/>Together"]
        Baichuan["Baichuan-7B<br/>Chinese focus"]
        Qwen["Qwen-7B-Chat<br/>Alibaba"]
    end
    
    LLaMA --> Vicuna
    LLaMA --> Alpaca
    LLaMA --> Guanaco
    LLaMA --> WizardLM
    LLaMA --> LongChat
    
    style Vicuna fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FastChatT5 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/docs/model_support.md:3-47](), [FastChat/README.md:100-104]()

### PEFT Adapter Support

FastChat supports Parameter-Efficient Fine-Tuning (PEFT) adapters such as LoRA. Models with `peft` in their path are automatically detected and loaded with the PEFT library. Multiple adapters can share base model weights by setting the environment variable `PEFT_SHARE_BASE_WEIGHTS=true`.

**Usage:**
```bash
# Load a LoRA adapter on top of a base model
python3 -m fastchat.serve.cli --model-path /path/to/lora-adapter-with-peft-in-name
```

**Sources:** [FastChat/docs/model_support.md:43-47]()

## Model Loading Mechanisms

FastChat provides multiple strategies for loading models based on hardware constraints and performance requirements:

### Standard Loading Options

| Method | Command Flag | Memory Requirement | Use Case |
|--------|-------------|-------------------|----------|
| **Single GPU** | Default | 14GB (7B), 28GB (13B) | Standard deployment |
| **Multi-GPU** | `--num-gpus N` | Distributed across GPUs | Large models |
| **CPU Only** | `--device cpu` | 30GB RAM (7B), 60GB RAM (13B) | No GPU available |
| **8-bit Quantization** | `--load-8bit` | ~50% reduction | Memory-constrained GPUs |
| **Metal Backend** | `--device mps` | Mac M1/M2 | Apple Silicon |
| **Intel XPU** | `--device xpu` | Intel Arc GPUs | Intel hardware |

**Example Commands:**

```bash
# Multi-GPU with memory limits
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 \
    --num-gpus 2 --max-gpu-memory 8GiB

# CPU with 8-bit compression and offloading
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 \
    --device cpu --load-8bit --cpu-offloading
```

**Sources:** [FastChat/README.md:106-168]()

### Advanced Quantization

For 4-bit quantization, see [GPTQ 4-bit Quantization](#4.4.1) and [AWQ 4-bit Quantization](#4.4.2). These methods can run 7B models on GPUs with as little as 6GB VRAM.

**Sources:** [FastChat/README.md:169-173]()

## Model Registration and Discovery

### Registration Flow

```mermaid
graph TB
    Start["Model Path Specified<br/>--model-path MODEL_PATH"]
    
    GetAdapter["get_model_adapter()<br/>fastchat/model/model_adapter.py"]
    
    MatchLoop["Iterate Registered Adapters<br/>for adapter in model_adapters"]
    
    CheckMatch{"adapter.match()<br/>Pattern matches path?"}
    
    ReturnAdapter["Return Adapter Instance"]
    
    LoadModel["adapter.load_model()<br/>Load weights + tokenizer"]
    
    GetConv["adapter.get_conv_template()<br/>Get prompt template"]
    
    Ready["Model Ready for Inference"]
    
    Start --> GetAdapter
    GetAdapter --> MatchLoop
    MatchLoop --> CheckMatch
    CheckMatch -->|"Yes"| ReturnAdapter
    CheckMatch -->|"No"| MatchLoop
    ReturnAdapter --> LoadModel
    LoadModel --> GetConv
    GetConv --> Ready
    
    style GetAdapter fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ReturnAdapter fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Functions:**

- `register_model_adapter()` in [fastchat/model/model_adapter.py](): Registers a new adapter
- `get_model_adapter()` in [fastchat/model/model_adapter.py](): Finds appropriate adapter for a model path
- `register_conv_template()` in [fastchat/conversation.py](): Registers a conversation template
- `get_conv_template()` in [fastchat/conversation.py](): Retrieves a template by name

**Sources:** [FastChat/fastchat/model/model_adapter.py](), [FastChat/fastchat/conversation.py](), [FastChat/docs/model_support.md:49-72]()

## Vicuna Model Family

Vicuna is FastChat's flagship model family, fine-tuned from LLaMA base models. Multiple versions exist with different capabilities:

### Version Overview

| Version | Base Model | Context Length | Release Date | Training Data | Hugging Face Repos |
|---------|-----------|----------------|--------------|---------------|-------------------|
| **v1.5** | Llama 2 | 4K, 16K | Aug 2023 | 370M tokens | 7B, 7B-16k, 13B, 13B-16k |
| **v1.3** | LLaMA 1 | 4K | Jun 2023 | 370M tokens | 7B, 13B, 33B |
| **v1.1** | LLaMA 1 | 4K | Apr 2023 | - | 7B, 13B |
| **v0** | LLaMA 1 | 4K | Mar 2023 | - | Delta weights only |

**Key Changes Across Versions:**

- **v1.5**: Llama 2 base, 16K context support via linear RoPE scaling, requires `transformers>=4.31`
- **v1.3**: 2x training data, direct merged weights (no delta)
- **v1.1**: EOS token separator `</s>` instead of `###`, improved loss computation
- **v0**: Delta weights only, requires manual merging with base LLaMA

**Usage:**
```bash
# Vicuna v1.5 with 16K context
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-16k
```

For detailed information, see [Vicuna Models](#4.2).

**Sources:** [FastChat/docs/vicuna_weights_version.md:1-9](), [FastChat/README.md:62-78]()

## Conversation Template Details

### Template Structure

Each conversation template contains these core components:

```python
# Conceptual structure from fastchat/conversation.py
class Conversation:
    name: str                    # Template identifier
    system_template: str         # System prompt format
    system_message: str          # Default system content
    roles: Tuple[str, str]      # (user_role, assistant_role)
    messages: List              # Conversation history
    offset: int                 # Starting index
    sep_style: SeparatorStyle   # Separator format type
    sep: str                    # Primary separator
    sep2: str                   # Secondary separator
    stop_str: str               # Generation stop string
    stop_token_ids: List[int]   # Token IDs to stop on
```

### Vicuna Template Example

The Vicuna v1.1+ template structure:

```
System: A chat between a curious user and an artificial intelligence assistant. 
        The assistant gives helpful, detailed, and polite answers to the user's questions.

USER: {user_message_1}
ASSISTANT: {assistant_message_1}</s>
USER: {user_message_2}
ASSISTANT: {assistant_message_2}</s>
```

**Sources:** [FastChat/docs/vicuna_weights_version.md:23-35](), [FastChat/fastchat/conversation.py]()

## Worker Types and Model Serving

FastChat supports multiple worker implementations for different performance characteristics:

### Worker Comparison

| Worker Type | Class | Performance | Memory | Use Case |
|------------|-------|-------------|---------|----------|
| **Standard** | `ModelWorker` | Baseline | Standard | General purpose |
| **vLLM** | `VLLMWorker` | 10-20x throughput | Optimized | Production serving |
| **Multi-Model** | PEFT support | Efficient switching | Shared base | Multiple LoRA adapters |

### Standard Model Worker

The `ModelWorker` class in [fastchat/serve/model_worker.py]() implements the basic serving interface:

```bash
# Launch a standard worker
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000
```

**Key Methods:**
- `generate_stream()`: Streaming token generation
- `generate_stream_gate()`: Request handling with conversation template
- `get_status()`: Worker health and model info

**Sources:** [FastChat/fastchat/serve/model_worker.py](), [FastChat/README.md:190-219]()

### vLLM Worker

For high-performance serving, the `VLLMWorker` in [fastchat/serve/vllm_worker.py]() integrates the vLLM engine with PagedAttention and continuous batching. See [vLLM Integration](#4.5) for details.

**Sources:** [FastChat/fastchat/serve/vllm_worker.py]()

## Hardware Platform Support

FastChat is optimized for various hardware platforms:

### GPU Support

| Platform | Device Flag | Requirements | Notes |
|----------|-------------|--------------|-------|
| **NVIDIA CUDA** | Default or `--device cuda` | CUDA toolkit | Primary platform |
| **AMD ROCm** | Default | ROCm PyTorch build | See special installation |
| **Intel XPU** | `--device xpu` | Intel Extension for PyTorch | Arc A-Series GPUs |
| **Apple Metal** | `--device mps` | PyTorch >= 2.0 | M1/M2 Silicon |

### CPU and Memory Options

- **CPU-only inference**: `--device cpu` (30-60GB RAM required)
- **8-bit compression**: `--load-8bit` (~50% memory reduction)
- **CPU offloading**: `--cpu-offloading` (requires 8-bit mode on Linux)
- **Model parallelism**: `--num-gpus N` (aggregate GPU memory)

**Sources:** [FastChat/README.md:129-168]()

## Command-Line Usage Examples

### Basic Model Loading

```bash
# Auto-download and run Vicuna 7B
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5

# Local model weights
python3 -m fastchat.serve.cli --model-path /path/to/local/model

# Debug mode to see prompt construction
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --debug
```

### Memory-Constrained Scenarios

```bash
# 8-bit quantization for 16GB GPU
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5 --load-8bit

# Multiple GPUs with explicit memory limits
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5 \
    --num-gpus 2 --max-gpu-memory 8GiB

# Mac M1 with 8-bit
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 \
    --device mps --load-8bit
```

**Sources:** [FastChat/README.md:94-164]()

## Extending Model Support

To add support for a new model, follow the process outlined in [Adding New Model Support](#4.3). The core steps involve:

1. **Create conversation template** in [fastchat/conversation.py]()
2. **Create model adapter** in [fastchat/model/model_adapter.py]()
3. **Register both components** using `register_conv_template()` and `register_model_adapter()`
4. **Test with CLI**: `python3 -m fastchat.serve.cli --model-path YOUR_MODEL_PATH`

**Sources:** [FastChat/docs/model_support.md:49-72]()

## Model Performance Optimizations

FastChat supports multiple optimization strategies for improved throughput and reduced memory:

### Available Optimizations

| Technique | Memory Savings | Speed Impact | Implementation |
|-----------|----------------|--------------|----------------|
| **8-bit Quantization** | ~50% | Slight decrease | `--load-8bit` flag |
| **GPTQ 4-bit** | ~75% | Minimal | See [GPTQ 4-bit](#4.4.1) |
| **AWQ 4-bit** | ~75% | Minimal | See [AWQ 4-bit](#4.4.2) |
| **vLLM Engine** | Optimized | 10-20x increase | See [vLLM Integration](#4.5) |
| **Model Parallelism** | Aggregated | Depends on network | `--num-gpus` |
| **CPU Offloading** | Extends capacity | Slower | `--cpu-offloading` |

For detailed information on each optimization, see their respective documentation pages.

**Sources:** [FastChat/README.md:155-173]()

## Related Documentation

- [Supported Models List](#4.1) - Complete catalog of all 50+ supported models
- [Vicuna Models](#4.2) - Detailed Vicuna weights, versions, and prompt templates
- [Adding New Model Support](#4.3) - Step-by-step guide for custom models
- [Model Quantization](#4.4) - Memory reduction techniques
- [vLLM Integration](#4.5) - High-performance serving with continuous batching
- [Core Architecture](#3) - Overall system architecture and components
- [Training & Fine-tuning](#5) - Model training and data preparation

---

