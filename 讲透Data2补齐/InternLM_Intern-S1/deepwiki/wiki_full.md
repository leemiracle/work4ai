# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Intern-S1 repository, a scientific multimodal foundation model system that combines state-of-the-art language and vision capabilities. The repository contains two main model variants: Intern-S1 (235B MoE language model with 6B vision encoder) and Intern-S1-mini (8B language model with 0.3B vision encoder), along with deployment infrastructure, fine-tuning capabilities, and advanced features.

For detailed model architecture information, see [Model Architecture](#2). For deployment-specific guidance, see [Deployment Options](#4). For advanced capabilities like tool calling and thinking mode, see [Advanced Features](#5). For fine-tuning procedures, see [Fine-tuning Guide](#6).

## System Architecture

The Intern-S1 system follows a modular architecture that integrates multiple components for multimodal AI inference and deployment.

### Core Model Components

```mermaid
graph TB
    subgraph "Model Variants"
        IS1["internlm/Intern-S1<br/>235B MoE + 6B Vision"]
        IS1M["internlm/Intern-S1-mini<br/>8B LM + 0.3B Vision"]
        IS1FP8["internlm/Intern-S1-FP8<br/>Memory Optimized"]
        IS1GGUF["internlm/Intern-S1-GGUF<br/>CPU Inference"]
    end
    
    subgraph "Processing Pipeline"
        AP["AutoProcessor.from_pretrained()"]
        ACM["AutoModelForCausalLM.from_pretrained()"]
        ACT["processor.apply_chat_template()"]
        GEN["model.generate()"]
        DEC["processor.decode()"]
    end
    
    subgraph "Input Modalities"
        TXT["Text Input<br/>{'type': 'text'}"]
        IMG["Image Input<br/>{'type': 'image'}"]
        VID["Video Input<br/>{'type': 'video'}"]
        SCI["Scientific Data<br/>Dynamic Tokenizer"]
    end
    
    subgraph "Advanced Features"
        TC["Tool Calling<br/>tool_calls"]
        TM["Thinking Mode<br/>enable_thinking"]
        ET["Extra Body<br/>enable_thinking=False"]
    end
    
    IS1 --> AP
    IS1M --> AP
    IS1FP8 --> AP
    IS1GGUF --> AP
    
    AP --> ACM
    ACM --> ACT
    
    TXT --> ACT
    IMG --> ACT
    VID --> ACT
    SCI --> ACT
    
    ACT --> GEN
    GEN --> DEC
    
    TC --> GEN
    TM --> ACT
    ET --> GEN
```

Sources: [README.md:153-241](), [README_zh-CN.md:152-240]()

### Model Capabilities

Intern-S1 demonstrates exceptional performance across both general and scientific benchmarks, with particular strength in multimodal reasoning tasks.

| Capability Category | Key Features | Performance Highlights |
|-------------------|--------------|----------------------|
| **Language Reasoning** | MMLU-Pro, GPQA, IFEval | 83.5%, 77.3%, 86.7% |
| **Vision Understanding** | MMMU, MMStar, MathVision | 77.7%, 74.9%, 62.5% |
| **Scientific Tasks** | ChemBench, MatBench, Physics | 83.4%, 75.0%, 44.0% |
| **Mathematical Reasoning** | MathVista, AIME2025 | 81.5%, 86.0% |
| **Specialized Domains** | ProteinLMBench, MicroVQA | 63.1%, 63.9% |

The system supports dynamic tokenization for scientific data including molecular formulas, protein sequences, and seismic signals, enabling native understanding of specialized scientific notation.

Sources: [README.md:52-116](), [README_zh-CN.md:51-117]()

## Deployment Infrastructure

The repository provides comprehensive deployment options through multiple inference frameworks with varying hardware requirements.

### Deployment Ecosystem

```mermaid
graph LR
    subgraph "Model Repositories"
        HF["🤗HuggingFace<br/>internlm/*"]
        MS["ModelScope<br/>Shanghai_AI_Laboratory/*"]
    end
    
    subgraph "Inference Engines"
        LMD["lmdeploy serve api_server<br/>--reasoning-parser intern-s1<br/>--tool-call-parser intern-s1"]
        VLLM["vllm serve<br/>--tensor-parallel-size 8<br/>--trust-remote-code"]
        SGL["sglang.launch_server<br/>--model-path<br/>--tp 8"]
        OLL["ollama pull internlm/interns1<br/>ollama run internlm/interns1"]
    end
    
    subgraph "Hardware Configurations"
        A100["A100: 8 GPUs<br/>Full Model"]
        H800["H800: 4-8 GPUs<br/>FP8 Model"]
        H100["H100: 4-8 GPUs<br/>FP8 Model"]
        H200["H200: 2-4 GPUs<br/>FP8 Model"]
    end
    
    subgraph "API Interface"
        OPENAI["OpenAI Compatible API<br/>chat/completions<br/>localhost:11434/v1"]
        CLIENT["OpenAI Client<br/>client.chat.completions.create()"]
    end
    
    HF --> LMD
    HF --> VLLM
    HF --> SGL
    HF --> OLL
    MS --> LMD
    MS --> VLLM
    MS --> SGL
    
    A100 --> LMD
    H800 --> LMD
    H100 --> VLLM
    H200 --> VLLM
    
    LMD --> OPENAI
    VLLM --> OPENAI
    SGL --> OPENAI
    OLL --> OPENAI
    
    OPENAI --> CLIENT
```

Sources: [README.md:254-288](), [README_zh-CN.md:253-287]()

### Hardware Requirements

| Model Variant | A100 (GPUs) | H800 (GPUs) | H100 (GPUs) | H200 (GPUs) |
|---------------|-------------|-------------|-------------|-------------|
| `internlm/Intern-S1` | 8 | 8 | 8 | 4 |
| `internlm/Intern-S1-FP8` | - | 4 | 4 | 2 |
| `internlm/Intern-S1-mini` | 1 | 1 | 1 | 1 |
| `internlm/Intern-S1-mini-FP8` | - | 1 | 1 | 1 |

Sources: [README.md:247-252](), [README_zh-CN.md:246-251]()

## Advanced Features Overview

The system includes sophisticated capabilities for enhanced reasoning and external tool integration.

### Tool Calling Integration

The models support OpenAI-compatible tool calling through structured function definitions and execution pipelines. Key implementation details include:

- **Function Registration**: Tools defined with `type: 'function'` and parameter schemas
- **Execution Pipeline**: `tool_calls` responses with `function.arguments` and `tool_call_id`
- **Response Integration**: Tool results appended as `role: 'tool'` messages

### Thinking Mode Control

Intern-S1 features configurable thinking mode for enhanced reasoning:

- **Default Behavior**: Thinking mode enabled by default
- **Template Control**: `enable_thinking=False` in `apply_chat_template()`
- **Runtime Control**: `extra_body={"enable_thinking": False}` in API requests
- **Framework Variations**: Different syntax for `vllm` and `sglang` via `chat_template_kwargs`

Sources: [README.md:292-511](), [README_zh-CN.md:291-510]()

## Recommended Parameters

The system includes optimized sampling parameters for both model variants:

**Intern-S1**:
- `top_p = 1.0`
- `top_k = 50` 
- `min_p = 0.0`
- `temperature = 0.7`

**Intern-S1-mini**:
- `top_p = 1.0`
- `top_k = 50`
- `min_p = 0.0`
- `temperature = 0.8`

Sources: [README.md:123-143](), [README_zh-CN.md:122-142]()

## Repository Structure

The codebase follows Apache 2.0 licensing and includes comprehensive documentation in both English and Chinese. Key components include model checkpoints, deployment scripts, fine-tuning configurations, and evaluation frameworks using `OpenCompass` and `VLMEvalkit`.

For implementation details of specific components, refer to the specialized documentation pages covering model architecture ([Model Architecture](#2)), deployment procedures ([Deployment Options](#4)), advanced features ([Advanced Features](#5)), and fine-tuning workflows ([Fine-tuning Guide](#6)).

Sources: [README.md:1-536](), [README_zh-CN.md:1-535]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document describes the technical architecture of the Intern-S1 family of models, including their core components, data flow, and integration patterns. It covers the structural design of both Intern-S1 and Intern-S1-mini models, their training approach, and how they integrate with the transformers library for inference.

For information about getting started with basic usage, see [Getting Started](#3). For deployment configuration details, see [Deployment Options](#4). For advanced capabilities like tool calling, see [Advanced Features](#5).

## Architecture Overview

The Intern-S1 family consists of two main model variants built on a modular multimodal architecture that combines large language models with vision encoders and dynamic tokenization capabilities.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        TXT["Text Input"]
        IMG["Image Input"] 
        VID["Video Input"]
        SCI["Scientific Data<br/>(Molecules, Proteins)"]
    end
    
    subgraph "Core Components"
        AP["AutoProcessor<br/>from_pretrained()"]
        DT["Dynamic Tokenizer"]
        VE["Vision Encoder"]
        LM["Language Model"]
    end
    
    subgraph "Model Variants"
        subgraph "Intern-S1"
            VE1["InternViT 6B<br/>Vision Encoder"]
            LM1["Qwen3 235B MoE<br/>Language Model"]
        end
        
        subgraph "Intern-S1-mini"
            VE2["0.3B Vision Encoder"]
            LM2["8B Language Model"]
        end
    end
    
    subgraph "Output Generation"
        CHAT["apply_chat_template()"]
        GEN["model.generate()"]
        DEC["processor.decode()"]
    end
    
    TXT --> AP
    IMG --> AP
    VID --> AP
    SCI --> AP
    
    AP --> DT
    AP --> VE
    
    DT --> LM1
    DT --> LM2
    VE --> VE1
    VE --> VE2
    VE1 --> LM1
    VE2 --> LM2
    
    LM1 --> CHAT
    LM2 --> CHAT
    CHAT --> GEN
    GEN --> DEC
```

**Sources:** [README.md:21-25](), [README.md:153-175](), [README.md:179-202](), [README.md:208-241]()

## Core Components

### Language Model Foundation

The Intern-S1 architecture is built upon different language model foundations depending on the variant:

| Model Variant | Language Model | Parameters | Architecture |
|---------------|----------------|------------|--------------|
| Intern-S1 | Qwen3 | 235B MoE | Mixture of Experts |
| Intern-S1-mini | Custom | 8B | Dense |

The language models serve as the primary reasoning and text generation components, accessed through the transformers `AutoModelForCausalLM` interface.

### Vision Encoder

Both model variants include vision encoders for multimodal input processing:

| Model Variant | Vision Encoder | Parameters | Capabilities |
|---------------|----------------|------------|--------------|
| Intern-S1 | InternViT | 6B | Image and video processing |
| Intern-S1-mini | Custom | 0.3B | Image and video processing |

The vision encoders process visual inputs (images and videos) and generate embeddings that are integrated with the language model's processing pipeline.

### Dynamic Tokenizer

The dynamic tokenizer is a key architectural component that enables native understanding of specialized scientific data formats:

- **Molecular formulas**: Chemical structure representation
- **Protein sequences**: Biological sequence data  
- **Seismic signals**: Scientific measurement data

This component extends traditional text tokenization to handle domain-specific scientific notation directly within the model's vocabulary.

**Sources:** [README.md:33](), [README_zh-CN.md:33]()

## Model Integration Architecture

### Transformers Library Integration

```mermaid
graph LR
    subgraph "Model Loading"
        MN["model_name<br/>'internlm/Intern-S1'"]
        AP["AutoProcessor.from_pretrained()"]
        AM["AutoModelForCausalLM.from_pretrained()"]
    end
    
    subgraph "Input Processing"
        MSG["messages<br/>[{role, content}]"]
        ACT["apply_chat_template()"]
        OPTS["add_generation_prompt=True<br/>tokenize=True<br/>return_tensors='pt'"]
    end
    
    subgraph "Generation Pipeline"
        INP["inputs.to(device)"]
        GEN["model.generate(**inputs)"]
        DEC["processor.decode()"]
    end
    
    subgraph "Output"
        OUT["decoded_output"]
    end
    
    MN --> AP
    MN --> AM
    MSG --> ACT
    OPTS --> ACT
    AP --> ACT
    ACT --> INP
    INP --> GEN
    AM --> GEN
    GEN --> DEC
    AP --> DEC
    DEC --> OUT
```

**Sources:** [README.md:153-175](), [README.md:179-202](), [README.md:208-241]()

### Message Format and Processing

The models accept structured message formats that support multiple content types:

```mermaid
graph TB
    subgraph "Message Structure"
        MSG["messages = [{}]"]
        ROLE["role: 'user'"]
        CONTENT["content: []"]
    end
    
    subgraph "Content Types"
        TXT_TYPE["type: 'text'<br/>text: string"]
        IMG_TYPE["type: 'image'<br/>url: string"]
        VID_TYPE["type: 'video'<br/>url: string"]
    end
    
    subgraph "Processing"
        TEMPLATE["apply_chat_template()"]
        TOKENIZE["tokenize=True"]
        TENSOR["return_tensors='pt'"]
    end
    
    MSG --> ROLE
    MSG --> CONTENT
    CONTENT --> TXT_TYPE
    CONTENT --> IMG_TYPE
    CONTENT --> VID_TYPE
    
    TXT_TYPE --> TEMPLATE
    IMG_TYPE --> TEMPLATE
    VID_TYPE --> TEMPLATE
    
    TEMPLATE --> TOKENIZE
    TOKENIZE --> TENSOR
```

**Sources:** [README.md:161-168](), [README.md:187-195](), [README.md:216-227]()

## Training Architecture

### Pre-training Data Pipeline

The models underwent extensive pre-training on a large-scale multimodal dataset:

| Component | Scale | Composition |
|-----------|-------|-------------|
| Total Tokens | 5T | Multimodal data |
| Scientific Tokens | 2.5T | Specialized scientific domains |
| General Tokens | 2.5T | General multimodal content |

### Training Strategy

```mermaid
graph TB
    subgraph "Base Models"
        QWEN["Qwen3 235B MoE"]
        INTERNVIT["InternViT 6B"]
    end
    
    subgraph "Training Data"
        MULTI["5T Token Dataset"]
        SCI["2.5T Scientific Tokens"]
        GEN["2.5T General Tokens"]
    end
    
    subgraph "Training Process"
        PRETRAIN["Continued Pre-training"]
        INTEGRATE["Multimodal Integration"]
        OPTIMIZE["Scientific Domain Optimization"]
    end
    
    subgraph "Output Models"
        S1["Intern-S1"]
        S1M["Intern-S1-mini"]
    end
    
    QWEN --> PRETRAIN
    INTERNVIT --> INTEGRATE
    MULTI --> PRETRAIN
    SCI --> OPTIMIZE
    GEN --> PRETRAIN
    
    PRETRAIN --> S1
    INTEGRATE --> S1
    OPTIMIZE --> S1
    
    PRETRAIN --> S1M
    INTEGRATE --> S1M
    OPTIMIZE --> S1M
```

**Sources:** [README.md:23](), [README_zh-CN.md:23]()

## Model Deployment Architecture

### Hardware Requirements

The model architecture requires specific hardware configurations for optimal deployment:

| Model | A100 GPUs | H800 GPUs | H100 GPUs | H200 GPUs |
|-------|-----------|-----------|-----------|-----------|
| Intern-S1 (BF16) | 8 | 8 | 8 | 4 |
| Intern-S1-FP8 | - | 4 | 4 | 2 |
| Intern-S1-mini (BF16) | 1 | 1 | 1 | 1 |
| Intern-S1-mini-FP8 | - | 1 | 1 | 1 |

### Inference Engine Integration

```mermaid
graph TB
    subgraph "Model Repositories"
        HF["HuggingFace<br/>internlm/Intern-S1"]
        MS["ModelScope<br/>Shanghai_AI_Laboratory/Intern-S1"]
    end
    
    subgraph "Inference Engines"
        LMD["lmdeploy serve api_server"]
        VLLM["vllm serve"]
        SGL["sglang.launch_server"]
        OLL["ollama run"]
    end
    
    subgraph "API Interface"
        OPENAI["OpenAI Compatible API<br/>/v1/chat/completions"]
    end
    
    subgraph "Advanced Features"
        TOOLS["--tool-call-parser intern-s1"]
        REASON["--reasoning-parser intern-s1"]
        THINK["enable_thinking parameter"]
    end
    
    HF --> LMD
    HF --> VLLM
    HF --> SGL
    HF --> OLL
    MS --> LMD
    MS --> VLLM
    MS --> SGL
    MS --> OLL
    
    LMD --> OPENAI
    VLLM --> OPENAI
    SGL --> OPENAI
    OLL --> OPENAI
    
    LMD --> TOOLS
    LMD --> REASON
    OPENAI --> THINK
```

**Sources:** [README.md:256-288](), [README.md:245-253]()

## Advanced Architecture Features

### Thinking Mode Integration

The architecture includes a thinking mode capability that can be controlled through the chat template system:

- **Default State**: Enabled by default for enhanced reasoning
- **Control Method**: `enable_thinking` parameter in `apply_chat_template()`
- **API Integration**: Configurable through `extra_body` parameters in OpenAI-compatible APIs

### Tool Calling Architecture

The models support structured tool calling through the OpenAI-compatible API interface:

- **Function Definition**: JSON schema-based tool definitions
- **Execution Flow**: Model generates tool calls, external system executes, results fed back
- **Parser Integration**: `--tool-call-parser intern-s1` flag in deployment engines

**Sources:** [README.md:455-464](), [README.md:292-451](), [README.md:466-511]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document provides a comprehensive guide to installing and running Intern-S1 models for basic inference tasks using the Transformers library. It covers model loading, input preparation, and generation for text, image, and video inputs.

For advanced deployment options and serving configurations, see [Deployment Options](#4). For specialized features like tool calling and thinking mode, see [Advanced Features](#5). For customizing models through fine-tuning, see [Fine-tuning Guide](#6).

## Prerequisites

Before getting started with Intern-S1, ensure you have the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥3.8 | Runtime environment |
| transformers | ≥4.53.0 | Model loading and inference |
| torch | Latest | Deep learning framework |
| decord | Latest | Video processing (for video inputs) |

**Hardware Requirements**

| Model | Memory | Recommended GPU |
|-------|--------|-----------------|
| Intern-S1-mini | ~16GB | Single A100/H100/H800/H200 |
| Intern-S1 | ~480GB | 8x A100 or 4x H800/H100 or 2x H200 |

Sources: [README.md:149](), [README.md:247-252]()

## Model Loading Process

The following diagram illustrates the core components and workflow for loading and using Intern-S1 models:

### Model Initialization Flow

```mermaid
flowchart TD
    subgraph "Model Selection"
        S1["internlm/Intern-S1<br/>235B MoE + 6B Vision"] 
        S1M["internlm/Intern-S1-mini<br/>8B LM + 0.3B Vision"]
        FP8["internlm/Intern-S1-FP8<br/>Memory Optimized"]
    end
    
    subgraph "Transformers Loading"
        AP["AutoProcessor.from_pretrained()"]
        AM["AutoModelForCausalLM.from_pretrained()"]
        TC["trust_remote_code=True"]
        DM["device_map='auto'"]
        DT["torch_dtype='auto'"]
    end
    
    subgraph "Core Objects"
        PROC["processor"]
        MODEL["model"]
    end
    
    S1 --> AP
    S1M --> AP
    FP8 --> AP
    
    AP --> TC
    AM --> TC
    AM --> DM
    AM --> DT
    
    AP --> PROC
    AM --> MODEL
    
    PROC --> "Ready for Inference"
    MODEL --> "Ready for Inference"
```

Sources: [README.md:157-159](), [README.md:183-185](), [README.md:212-214]()

## Basic Inference Pipeline

The inference process follows a standardized pattern regardless of input modality:

### Inference Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Messages as "messages[]"
    participant Processor as "processor"
    participant Model as "model"
    participant Output
    
    User->>Messages: "Create message structure"
    Note right of Messages: role, content, type
    
    Messages->>Processor: "apply_chat_template()"
    Note right of Processor: add_generation_prompt=True<br/>tokenize=True<br/>return_dict=True
    
    Processor->>Model: "generate()"
    Note right of Model: max_new_tokens=32768<br/>sampling parameters
    
    Model->>Processor: "decode()"
    Note right of Processor: skip_special_tokens=True
    
    Processor->>Output: "decoded_output"
    Output->>User: "Final response"
```

Sources: [README.md:169-174](), [README.md:196-201](), [README.md:228-240]()

## Text Input Example

The simplest inference case involves text-only input:

```python
from transformers import AutoProcessor, AutoModelForCausalLM
import torch

model_name = "internlm/Intern-S1-mini"  # or "internlm/Intern-S1"
processor = AutoProcessor.from_pretrained(model_name, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_name, device_map="auto", torch_dtype="auto", trust_remote_code=True)

messages = [
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "Explain quantum entanglement in simple terms."},
        ],
    }
]

inputs = processor.apply_chat_template(
    messages, 
    add_generation_prompt=True, 
    tokenize=True, 
    return_dict=True, 
    return_tensors="pt"
).to(model.device, dtype=torch.bfloat16)

generate_ids = model.generate(**inputs, max_new_tokens=32768)
decoded_output = processor.decode(
    generate_ids[0, inputs["input_ids"].shape[1]:], 
    skip_special_tokens=True
)
print(decoded_output)
```

Sources: [README.md:153-174]()

## Multimodal Input Examples

### Image Input

For image-based queries, include an image URL in the content array:

```python
messages = [
    {
        "role": "user", 
        "content": [
            {"type": "image", "url": "http://images.cocodataset.org/val2017/000000039769.jpg"},
            {"type": "text", "text": "Please describe the image explicitly."},
        ],
    }
]
```

Sources: [README.md:187-194]()

### Video Input

Video processing requires the `decord` library:

```bash
pip install decord
```

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "url": "https://huggingface.co/datasets/hf-internal-testing/fixtures_videos/resolve/main/tennis.mp4",
            },
            {"type": "text", "text": "What type of shot is the man performing?"},
        ],
    }
]

inputs = processor.apply_chat_template(
    messages,
    return_tensors="pt",
    add_generation_prompt=True,
    video_load_backend="decord",
    tokenize=True,
    return_dict=True,
).to(model.device, dtype=torch.float16)
```

Sources: [README.md:206](), [README.md:216-236]()

## Recommended Sampling Parameters

### Input Processing and Generation Configuration

```mermaid
graph LR
    subgraph "Input Configuration"
        CT["apply_chat_template()"]
        AGP["add_generation_prompt=True"]
        TOK["tokenize=True"]
        RD["return_dict=True"]
        RT["return_tensors='pt'"]
    end
    
    subgraph "Generation Parameters"
        subgraph "Intern-S1"
            TP1["top_p=1.0"]
            TK1["top_k=50"] 
            MP1["min_p=0.0"]
            T1["temperature=0.7"]
        end
        
        subgraph "Intern-S1-mini"
            TP2["top_p=1.0"]
            TK2["top_k=50"]
            MP2["min_p=0.0"] 
            T2["temperature=0.8"]
        end
        
        MNT["max_new_tokens=32768"]
    end
    
    CT --> AGP
    AGP --> TOK
    TOK --> RD
    RD --> RT
    
    RT --> TP1
    RT --> TP2
    TP1 --> MNT
    TP2 --> MNT
```

### Parameter Details

**For Intern-S1:**
- `top_p = 1.0`
- `top_k = 50`
- `min_p = 0.0`
- `temperature = 0.7`

**For Intern-S1-mini:**
- `top_p = 1.0` 
- `top_k = 50`
- `min_p = 0.0`
- `temperature = 0.8`

Sources: [README.md:127-143]()

## Message Structure

All inputs follow a consistent message format:

| Field | Type | Description |
|-------|------|-------------|
| `role` | string | "user", "assistant", or "system" |
| `content` | array | List of content objects |
| `content[].type` | string | "text", "image", or "video" |
| `content[].text` | string | Text content (for type="text") |
| `content[].url` | string | Media URL (for type="image"/"video") |

Sources: [README.md:161-167](), [README.md:188-194](), [README.md:217-226]()

## Error Handling and Common Issues

### Version Compatibility
Ensure `transformers >= 4.53.0` to avoid compatibility issues with model loading and tokenization.

### Memory Management
For large models, use appropriate GPU memory management:
- Set `device_map="auto"` for automatic device placement
- Use `torch_dtype="auto"` for optimal precision
- Consider FP8 variants for memory-constrained environments

### Trust Remote Code
Always include `trust_remote_code=True` when loading Intern-S1 models, as they contain custom modeling code.

Sources: [README.md:149](), [README.md:158]()

## Next Steps

After successfully running basic inference:

1. **Deployment**: For production use cases, see [Deployment Options](#4) for serving with lmdeploy, vllm, sglang, or ollama
2. **Advanced Features**: Explore [Tool Calling](#5.1) and [Thinking Mode](#5.2) for enhanced capabilities  
3. **Customization**: Learn [Fine-tuning](#6) to adapt models for specific domains
4. **Development**: Set up the [Development Environment](#7) for contributing or advanced usage

Sources: [README.md:254-288](), [README.md:290-511]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document provides comprehensive guidance for deploying Intern-S1 and Intern-S1-mini models in production environments. It covers hardware requirements, supported inference engines, model formats, and configuration options for creating OpenAI-compatible API servers.

For information about basic model loading and inference using transformers, see [Getting Started](#3). For advanced features like tool calling and thinking mode configuration, see [Advanced Features](#5).

## Overview

The Intern-S1 model family supports deployment through multiple inference engines, each optimized for different hardware configurations and use cases. All deployment options provide OpenAI-compatible APIs for seamless integration with existing applications.

```mermaid
graph TB
    subgraph "Model Repositories"
        HF["🤗 HuggingFace<br/>internlm/Intern-S1"]
        MS["🔶 ModelScope<br/>Shanghai_AI_Laboratory/Intern-S1"]
    end
    
    subgraph "Model Formats"
        BF16["BF16 Models<br/>internlm/Intern-S1"]
        FP8["FP8 Models<br/>internlm/Intern-S1-FP8"]
        GGUF["GGUF Models<br/>internlm/Intern-S1-GGUF"]
    end
    
    subgraph "Inference Engines"
        LMD["lmdeploy<br/>serve api_server"]
        VLLM["vllm<br/>serve"]
        SGL["sglang<br/>launch_server"]
        OLL["ollama<br/>run"]
    end
    
    subgraph "API Layer"
        API["OpenAI Compatible API<br/>/v1/chat/completions"]
    end
    
    HF --> BF16
    HF --> FP8
    HF --> GGUF
    MS --> BF16
    MS --> FP8
    MS --> GGUF
    
    BF16 --> LMD
    FP8 --> LMD
    BF16 --> VLLM
    FP8 --> VLLM
    BF16 --> SGL
    FP8 --> SGL
    GGUF --> OLL
    
    LMD --> API
    VLLM --> API
    SGL --> API
    OLL --> API
```

**Deployment Architecture Overview**

Sources: [README.md:243-288](), [README_zh-CN.md:242-287]()

## Hardware Requirements

The minimum hardware requirements vary significantly based on the model variant and precision format chosen for deployment.

| Model | A100 (GPUs) | H800 (GPUs) | H100 (GPUs) | H200 (GPUs) |
|-------|-------------|-------------|-------------|-------------|
| `internlm/Intern-S1` | 8 | 8 | 8 | 4 |
| `internlm/Intern-S1-FP8` | - | 4 | 4 | 2 |
| `internlm/Intern-S1-mini` | 1 | 1 | 1 | 1 |
| `internlm/Intern-S1-mini-FP8` | - | 1 | 1 | 1 |

**Key Hardware Considerations:**

- **Full Precision Models**: Require more GPU memory but offer maximum compatibility
- **FP8 Models**: Provide significant memory savings with minimal quality loss on supported hardware
- **Mini Variants**: Designed for single-GPU deployment while maintaining strong performance

Sources: [README.md:245-252](), [README_zh-CN.md:244-251]()

## Model Formats and Repositories

Intern-S1 models are available in multiple formats across different repositories to accommodate various deployment scenarios.

```mermaid
graph LR
    subgraph "Intern-S1 Full Model"
        S1_BF16["internlm/Intern-S1<br/>BF16 Format"]
        S1_FP8["internlm/Intern-S1-FP8<br/>FP8 Format"]
        S1_GGUF["internlm/Intern-S1-GGUF<br/>GGUF Format"]
    end
    
    subgraph "Intern-S1-mini Model"
        MINI_BF16["internlm/Intern-S1-mini<br/>BF16 Format"]
        MINI_FP8["internlm/Intern-S1-mini-FP8<br/>FP8 Format"]
        MINI_GGUF["internlm/Intern-S1-mini-GGUF<br/>GGUF Format"]
    end
    
    subgraph "Repository Mirrors"
        HF_REPO["HuggingFace Hub<br/>internlm/*"]
        MS_REPO["ModelScope<br/>Shanghai_AI_Laboratory/*"]
    end
    
    S1_BF16 --> HF_REPO
    S1_FP8 --> HF_REPO
    S1_GGUF --> HF_REPO
    MINI_BF16 --> HF_REPO
    MINI_FP8 --> HF_REPO
    MINI_GGUF --> HF_REPO
    
    S1_BF16 --> MS_REPO
    S1_FP8 --> MS_REPO
    S1_GGUF --> MS_REPO
    MINI_BF16 --> MS_REPO
    MINI_FP8 --> MS_REPO
```

**Model Format Selection Guide**

Sources: [README.md:37-49](), [README_zh-CN.md:37-49]()

## Inference Engine Deployment

### LMDeploy

LMDeploy provides optimized inference with built-in support for Intern-S1 specific features including reasoning parsing and tool calling.

```bash
lmdeploy serve api_server internlm/Intern-S1 --reasoning-parser intern-s1 --tool-call-parser intern-s1 --tp 8
```

**Key LMDeploy Parameters:**
- `--reasoning-parser intern-s1`: Enables specialized reasoning parsing for Intern-S1
- `--tool-call-parser intern-s1`: Configures tool calling functionality
- `--tp 8`: Sets tensor parallelism for multi-GPU deployment

```mermaid
graph TB
    subgraph "LMDeploy Deployment Flow"
        CMD["lmdeploy serve api_server"]
        MODEL["internlm/Intern-S1"]
        PARAMS["--reasoning-parser intern-s1<br/>--tool-call-parser intern-s1<br/>--tp 8"]
        SERVER["API Server<br/>http://0.0.0.0:23333"]
    end
    
    subgraph "Client Integration"
        OPENAI["OpenAI Client<br/>base_url=http://0.0.0.0:23333/v1"]
        FEATURES["enable_thinking<br/>tool_calls<br/>chat.completions.create"]
    end
    
    CMD --> MODEL
    CMD --> PARAMS
    MODEL --> SERVER
    PARAMS --> SERVER
    SERVER --> OPENAI
    OPENAI --> FEATURES
```

**LMDeploy Integration Architecture**

Sources: [README.md:256-260](), [README_zh-CN.md:255-259]()

### VLLM

VLLM offers high-throughput inference with efficient memory management and tensor parallelism support.

```bash
vllm serve internlm/Intern-S1 --tensor-parallel-size 8 --trust-remote-code
```

**Key VLLM Parameters:**
- `--tensor-parallel-size 8`: Distributes model across 8 GPUs
- `--trust-remote-code`: Enables custom model code execution

For thinking mode control with VLLM, use the `chat_template_kwargs` configuration:

```python
extra_body={
    "chat_template_kwargs": {"enable_thinking": False}
}
```

Sources: [README.md:262-266](), [README_zh-CN.md:261-265](), [README.md:505-511](), [README_zh-CN.md:504-510]()

### SGLang

SGLang provides flexible inference with advanced grammar and generation control capabilities.

```bash
python3 -m sglang.launch_server \
    --model-path internlm/Intern-S1 \
    --trust-remote-code \
    --tp 8 \
    --grammar-backend none
```

**Key SGLang Parameters:**
- `--model-path`: Specifies the model repository path
- `--tp 8`: Configures tensor parallelism
- `--grammar-backend none`: Disables grammar constraints for general use

Sources: [README.md:268-276](), [README_zh-CN.md:267-275]()

### Ollama

Ollama specializes in local deployment with simplified model management and GGUF format support.

```bash
# Install ollama
curl -fsSL https://ollama.com/install.sh | sh

# Fetch model
ollama pull internlm/interns1

# Run model
ollama run internlm/interns1

# API endpoint: http://localhost:11434/v1
```

**Ollama Deployment Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant Ollama as "Ollama CLI"
    participant Registry as "Model Registry"
    participant Server as "Local Server"
    participant Client as "OpenAI Client"
    
    User->>Ollama: "ollama pull internlm/interns1"
    Ollama->>Registry: Download GGUF model
    Registry-->>Ollama: Model files
    
    User->>Ollama: "ollama run internlm/interns1"
    Ollama->>Server: Start local server
    Server-->>Ollama: "http://localhost:11434"
    
    User->>Client: Configure base_url
    Client->>Server: "/v1/chat/completions"
    Server-->>Client: Model response
```

**Ollama Local Deployment Sequence**

Sources: [README.md:278-288](), [README_zh-CN.md:277-287]()

## OpenAI API Compatibility

All inference engines provide OpenAI-compatible APIs, enabling seamless integration with existing applications using the OpenAI Python client.

```python
from openai import OpenAI

client = OpenAI(
    api_key="EMPTY",
    base_url="http://0.0.0.0:23333/v1"  # LMDeploy endpoint
)

response = client.chat.completions.create(
    model=model_name,
    messages=messages,
    max_tokens=32768,
    temperature=0.7,
    top_p=0.8,
    extra_body={
        "enable_thinking": False,
        "spaces_between_special_tokens": False
    }
)
```

### Engine-Specific Configuration

**LMDeploy Configuration:**
- Direct support for `enable_thinking` parameter
- Built-in reasoning and tool call parsers
- Native support for Intern-S1 specific features

**VLLM/SGLang Configuration:**
- Use `chat_template_kwargs` for thinking mode control
- Requires `trust_remote_code=True` for custom model implementations

```mermaid
graph TB
    subgraph "API Compatibility Layer"
        CLIENT["OpenAI Python Client"]
        ENDPOINT["/v1/chat/completions"]
    end
    
    subgraph "Engine-Specific Adaptations"
        LMD_CONFIG["LMDeploy<br/>enable_thinking: bool<br/>reasoning-parser: intern-s1"]
        VLLM_CONFIG["VLLM/SGLang<br/>chat_template_kwargs<br/>enable_thinking: bool"]
        OLLAMA_CONFIG["Ollama<br/>Standard OpenAI params<br/>localhost:11434"]
    end
    
    subgraph "Model Features"
        THINKING["Thinking Mode Control"]
        TOOLS["Tool Calling"]
        MULTIMODAL["Multimodal Input"]
    end
    
    CLIENT --> ENDPOINT
    ENDPOINT --> LMD_CONFIG
    ENDPOINT --> VLLM_CONFIG
    ENDPOINT --> OLLAMA_CONFIG
    
    LMD_CONFIG --> THINKING
    LMD_CONFIG --> TOOLS
    VLLM_CONFIG --> THINKING
    OLLAMA_CONFIG --> MULTIMODAL
```

**Cross-Engine API Compatibility**

Sources: [README.md:412-503](), [README_zh-CN.md:411-502](), [README.md:466-511](), [README_zh-CN.md:465-510]()

## Performance Optimization

### Recommended Sampling Parameters

For optimal generation quality, use the following hyperparameters:

**Intern-S1:**
```python
top_p = 1.0
top_k = 50
min_p = 0.0
temperature = 0.7
```

**Intern-S1-mini:**
```python
top_p = 1.0
top_k = 50
min_p = 0.0
temperature = 0.8
```

### Memory and Throughput Considerations

- **FP8 Models**: Reduce memory usage by ~50% with minimal quality degradation
- **Tensor Parallelism**: Scale across multiple GPUs using `--tp` or `--tensor-parallel-size`
- **Batch Processing**: Configure batch sizes based on available GPU memory
- **Context Length**: Maximum supported context is 32,768 tokens

Sources: [README.md:123-143](), [README_zh-CN.md:122-142]()

## Troubleshooting Common Issues

### Version Compatibility
- **LMDeploy**: Requires version ≥0.9.2
- **VLLM**: Requires version ≥0.10.1
- **Transformers**: Requires version ≥4.53.0

### GPU Memory Requirements
- Monitor GPU memory usage during initialization
- Use FP8 models for memory-constrained environments
- Consider model sharding for very large deployments

### Network Configuration
- Ensure proper firewall rules for API endpoints
- Configure load balancing for production deployments
- Set appropriate timeout values for large context processing

Sources: [README.md:256](), [README.md:262](), [README.md:149](), [README_zh-CN.md:255](), [README_zh-CN.md:261](), [README_zh-CN.md:148]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document covers the advanced capabilities of Intern-S1 models beyond basic text, image, and video generation. The features described here extend the model's functionality to interact with external systems and control internal reasoning processes.

For basic model usage and deployment setup, see [Getting Started](#3) and [Deployment Options](#4). For specific implementation details of these features, see [Tool Calling](#5.1) and [Thinking Mode](#5.2).

## Overview

Intern-S1 models provide two primary advanced features that enhance their capabilities beyond standard language model functionality:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Tool Calling | Enable interaction with external APIs and functions | OpenAI-compatible function calling protocol |
| Thinking Mode | Control internal reasoning process visibility | Parameter-based toggle in generation pipeline |

Both features are accessible through OpenAI-compatible API endpoints when using supported deployment frameworks.

Sources: [README.md:290-511](), [README_zh-CN.md:289-510]()

## Tool Calling Architecture

Tool calling enables Intern-S1 models to extend their capabilities by invoking external functions and APIs. The system follows the OpenAI function calling specification, making it compatible with existing toolchains.

```mermaid
graph TB
    subgraph "Client Application"
        USER["User Request"]
        TOOLS["Tool Definitions"]
        FUNCS["Function Implementations"]
    end
    
    subgraph "API Layer"
        OPENAI["OpenAI Compatible API"]
        MSGS["Message History"]
    end
    
    subgraph "Model Processing"
        INTERN["Intern-S1 Model"]
        PARSER["Tool Call Parser"]
        GEN["Response Generation"]
    end
    
    subgraph "Deployment Framework"
        LMDEPLOY["lmdeploy --tool-call-parser intern-s1"]
        VLLM["vllm"]
        SGLANG["sglang"]
    end
    
    USER --> OPENAI
    TOOLS --> OPENAI
    OPENAI --> MSGS
    MSGS --> INTERN
    INTERN --> PARSER
    PARSER --> GEN
    GEN --> OPENAI
    OPENAI --> FUNCS
    FUNCS --> MSGS
    
    LMDEPLOY --> INTERN
    VLLM --> INTERN
    SGLANG --> INTERN
```

The tool calling workflow processes function definitions through the `tools` parameter in API requests, generates structured function calls, and handles execution results through the conversation context.

Sources: [README.md:292-451](), [README_zh-CN.md:293-450]()

## Thinking Mode Control

Thinking mode provides visibility into the model's internal reasoning process. When enabled, the model generates explicit reasoning steps before producing the final response.

```mermaid
graph LR
    subgraph "Input Processing"
        MSGS["messages"]
        TEMPLATE["apply_chat_template"]
        THINKING["enable_thinking parameter"]
    end
    
    subgraph "Generation Pipeline"
        PROMPT["Formatted Prompt"]
        REASON["Reasoning Process"]
        RESPONSE["Final Response"]
    end
    
    subgraph "Control Mechanisms"
        TOKENIZER["tokenizer.apply_chat_template"]
        API["API extra_body"]
        KWARGS["chat_template_kwargs"]
    end
    
    MSGS --> TEMPLATE
    THINKING --> TEMPLATE
    TEMPLATE --> PROMPT
    PROMPT --> REASON
    REASON --> RESPONSE
    
    TOKENIZER --> THINKING
    API --> THINKING
    KWARGS --> THINKING
```

The thinking mode can be controlled at multiple levels in the processing pipeline, from direct tokenizer usage to API-level parameters.

Sources: [README.md:453-511](), [README_zh-CN.md:452-510]()

## Deployment Integration

Advanced features integrate with the deployment infrastructure through framework-specific configurations:

| Framework | Tool Calling Support | Thinking Mode Control | Configuration |
|-----------|---------------------|----------------------|---------------|
| lmdeploy | Native parser support | `extra_body.enable_thinking` | `--tool-call-parser intern-s1` |
| vllm | Standard API support | `chat_template_kwargs` | `--trust-remote-code` |
| sglang | Standard API support | `chat_template_kwargs` | `--grammar-backend none` |
| ollama | Standard API support | Standard API support | Default configuration |

```mermaid
graph TB
    subgraph "Framework Configuration"
        LMD_CMD["lmdeploy serve api_server<br/>--reasoning-parser intern-s1<br/>--tool-call-parser intern-s1"]
        VLLM_CMD["vllm serve<br/>--trust-remote-code"]
        SGL_CMD["sglang.launch_server<br/>--grammar-backend none"]
    end
    
    subgraph "API Interface"
        CHAT_API["chat/completions endpoint"]
        TOOLS_PARAM["tools parameter"]
        EXTRA_BODY["extra_body parameters"]
    end
    
    subgraph "Model Features"
        TOOL_EXEC["Tool Execution"]
        THINK_CTRL["Thinking Control"]
        RESP_GEN["Response Generation"]
    end
    
    LMD_CMD --> CHAT_API
    VLLM_CMD --> CHAT_API
    SGL_CMD --> CHAT_API
    
    CHAT_API --> TOOLS_PARAM
    CHAT_API --> EXTRA_BODY
    
    TOOLS_PARAM --> TOOL_EXEC
    EXTRA_BODY --> THINK_CTRL
    TOOL_EXEC --> RESP_GEN
    THINK_CTRL --> RESP_GEN
```

Sources: [README.md:256-288](), [README_zh-CN.md:255-287]()

## API Parameters

The advanced features are controlled through specific parameters in the OpenAI-compatible API:

### Tool Calling Parameters
- `tools`: Array of function definitions following OpenAI schema
- `tool_calls`: Generated function call requests in model responses
- `role: "tool"`: Message role for function execution results

### Thinking Mode Parameters
- `extra_body.enable_thinking`: Boolean control for lmdeploy (default: `true`)
- `extra_body.chat_template_kwargs.enable_thinking`: Boolean control for vllm/sglang
- `tokenizer.apply_chat_template(..., enable_thinking=False)`: Direct tokenizer control

Sources: [README.md:419-427](), [README.md:466-511](), [README_zh-CN.md:418-426](), [README_zh-CN.md:465-510]()

---

# Page: Tool Calling

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document covers the implementation and usage of tool calling functionality in Intern-S1 models. Tool calling enables the model to extend its capabilities by invoking external functions and APIs during inference.

For information about the thinking mode feature that can be used alongside tool calling, see [Thinking Mode](#5.2).

## Overview

Tool calling in Intern-S1 follows the OpenAI API specification, enabling compatibility with existing OpenAI-based tooling and workflows. The feature allows the model to:

- Recognize when external functions need to be called based on user requests
- Generate properly formatted function calls with appropriate parameters
- Process function results and incorporate them into subsequent responses

The implementation is supported across all major inference engines including `lmdeploy`, `vllm`, `sglang`, and `ollama`.

## Tool Definition Format

Tools are defined using the OpenAI function calling schema. Each tool requires:

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | Must be "function" |
| `function.name` | string | Function identifier |
| `function.description` | string | Natural language description of function purpose |
| `function.parameters` | object | JSON Schema defining function parameters |

**Function Parameter Schema Structure:**
```
{
  "type": "object",
  "properties": {
    "parameter_name": {
      "type": "string|number|boolean",
      "description": "Parameter description",
      "enum": ["option1", "option2"]  // Optional for constrained values
    }
  },
  "required": ["required_parameter_names"]
}
```

Sources: [README.md:347-404](), [README_zh-CN.md:346-403]()

## Tool Calling Workflow

```mermaid
sequenceDiagram
    participant C as "OpenAI Client"
    participant API as "Inference API"
    participant M as "Intern-S1 Model"
    participant F as "Function Handler"
    
    C->>API: "chat.completions.create(tools=tools_list)"
    API->>M: "Process user message + tool definitions"
    M->>API: "Response with tool_calls"
    API->>C: "ChatCompletion with tool_calls array"
    
    loop "For each tool_call"
        C->>F: "Execute function(arguments)"
        F->>C: "Return function result"
        C->>C: "Format as tool message"
    end
    
    C->>API: "chat.completions.create(messages + tool_results)"
    API->>M: "Process with tool results"
    M->>API: "Final response incorporating results"
    API->>C: "ChatCompletion with final answer"
```

Sources: [README.md:408-450](), [README_zh-CN.md:407-449]()

## Deployment Configuration

### LMDeploy Integration

The `lmdeploy` inference engine provides native support for Intern-S1 tool calling through specialized parsers:

```bash
lmdeploy serve api_server internlm/Intern-S1 --reasoning-parser intern-s1 --tool-call-parser intern-s1 --tp 8
```

**Key Parameters:**
- `--tool-call-parser intern-s1`: Enables Intern-S1-specific tool calling format parsing
- `--reasoning-parser intern-s1`: Handles thinking mode integration with tool calls

### VLLM and SGLang Configuration

For `vllm` and `sglang` deployments, tool calling works through the standard OpenAI-compatible API without additional parser flags:

**VLLM:**
```bash
vllm serve internlm/Intern-S1 --tensor-parallel-size 8 --trust-remote-code
```

**SGLang:**
```bash
python3 -m sglang.launch_server --model-path internlm/Intern-S1 --trust-remote-code --tp 8 --grammar-backend none
```

Sources: [README.md:256-276](), [README_zh-CN.md:255-275]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        OC["OpenAI Client"]
        TL["tools list"]
        MH["Message Handler"]
    end
    
    subgraph "API Gateway"
        CCE["chat.completions.create()"]
        EB["extra_body parameters"]
    end
    
    subgraph "Inference Engine"
        LMD["lmdeploy"]
        VLLM["vllm"] 
        SGL["sglang"]
        TCP["tool-call-parser"]
    end
    
    subgraph "Model Processing"
        IS1["Intern-S1 Model"]
        TCG["Tool Call Generation"]
        RG["Response Generation"]
    end
    
    subgraph "Function Execution"
        FH["Function Handler"]
        JSON["JSON Parser"]
        TR["Tool Results"]
    end
    
    OC --> CCE
    TL --> CCE
    MH --> CCE
    EB --> CCE
    
    CCE --> LMD
    CCE --> VLLM
    CCE --> SGL
    
    LMD --> TCP
    TCP --> IS1
    VLLM --> IS1
    SGL --> IS1
    
    IS1 --> TCG
    TCG --> RG
    RG --> FH
    
    FH --> JSON
    JSON --> TR
    TR --> MH
```

Sources: [README.md:254-288](), [README.md:300-451]()

## Message Flow and Data Structures

The tool calling implementation processes messages through several key data structures:

### Tool Call Response Structure
```
response.choices[0].message.tool_calls = [
  {
    "id": "call_id_string",
    "function": {
      "name": "function_name",
      "arguments": "json_string"
    }
  }
]
```

### Tool Result Message Format
```
{
  "role": "tool",
  "name": "function_name", 
  "content": "json_result_string",
  "tool_call_id": "call_id_string"
}
```

**Processing Steps:**
1. Parse `tool_call.function.arguments` using `json.loads()`
2. Execute function with parsed arguments
3. Serialize result using `json.dumps(result, ensure_ascii=False)`
4. Append tool message to conversation history

Sources: [README.md:431-440](), [README_zh-CN.md:430-439]()

## Function Execution Pattern

```mermaid
graph LR
    subgraph "Function Registry"
        GFN["get_function_by_name()"]
        GCT["get_current_temperature()"]
        GTD["get_temperature_date()"]
    end
    
    subgraph "Execution Flow"
        TC["tool_call"]
        JSON_PARSE["json.loads(arguments)"]
        FUNC_EXEC["function(**args)"]
        JSON_DUMP["json.dumps(result)"]
    end
    
    subgraph "Message Construction"
        TM["tool message"]
        MSG_APPEND["messages.append()"]
        NEXT_REQ["next API request"]
    end
    
    TC --> JSON_PARSE
    JSON_PARSE --> GFN
    GFN --> GCT
    GFN --> GTD
    GCT --> FUNC_EXEC
    GTD --> FUNC_EXEC
    FUNC_EXEC --> JSON_DUMP
    JSON_DUMP --> TM
    TM --> MSG_APPEND
    MSG_APPEND --> NEXT_REQ
```

Sources: [README.md:341-345](), [README.md:431-440]()

## Integration with Thinking Mode

Tool calling can be combined with thinking mode control through the `extra_body` parameter:

**LMDeploy:**
```python
extra_body=dict(spaces_between_special_tokens=False, enable_thinking=False)
```

**VLLM/SGLang:**
```python
extra_body={"chat_template_kwargs": {"enable_thinking": False}}
```

This allows fine-grained control over whether the model uses internal reasoning steps when processing tool calling requests.

Sources: [README.md:426](), [README.md:507-511](), [README_zh-CN.md:425](), [README_zh-CN.md:506-510]()

---

# Page: Thinking Mode

# Thinking Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document covers the thinking mode feature in Intern-S1 models, which enhances reasoning capabilities through controlled deep reasoning processes. For information about tool calling functionality, see [Tool Calling](#5.1).

## Overview

Thinking mode is an advanced reasoning feature in Intern-S1 that enables enhanced reasoning capabilities to generate higher-quality responses. The model uses this mode by default to perform deeper analysis before generating final responses, similar to chain-of-thought reasoning but integrated directly into the model's generation process.

### Key Characteristics

- **Default Behavior**: Thinking mode is enabled by default for all Intern-S1 models
- **Dynamic Control**: Can be toggled on/off during inference without model reloading
- **Cross-Platform Support**: Works across all supported inference engines (lmdeploy, vllm, sglang, ollama)
- **API Integration**: Controllable through OpenAI-compatible API parameters

Sources: [README.md:453-455](), [README_zh-CN.md:454]()

## Control Mechanisms

### Transformers Library Control

When using the transformers library directly, thinking mode can be controlled through the `enable_thinking` parameter in the chat template application:

```python
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    enable_thinking=False  # think mode indicator
)
```

The same parameter works with the processor's `apply_chat_template` method for multimodal inputs.

Sources: [README.md:457-463](), [README_zh-CN.md:456-462]()

### API Server Control

#### LMDeploy Integration

When deploying models with LMDeploy, thinking mode can be controlled dynamically through the `extra_body` parameter in API requests:

```python
response = client.chat.completions.create(
    model=model_name,
    messages=messages,
    temperature=0.7,
    top_p=0.8,
    max_tokens=2048,
    extra_body={
        "enable_thinking": False,
    }
)
```

Sources: [README.md:492-501](), [README_zh-CN.md:490-500]()

#### VLLM and SGLang Integration

For vllm and sglang deployments, the parameter is configured through `chat_template_kwargs`:

```python
extra_body={
    "chat_template_kwargs": {"enable_thinking": False}
}
```

Sources: [README.md:507-511](), [README_zh-CN.md:505-509]()

## Implementation Architecture

### Thinking Mode Control Flow

```mermaid
graph TD
    USER["User Request"] --> API["API Endpoint"]
    API --> PARSE["Parameter Parser"]
    PARSE --> CHECK{"enable_thinking?"}
    CHECK -->|true| THINK["Thinking Mode Pipeline"]
    CHECK -->|false| DIRECT["Direct Generation"]
    THINK --> TEMPLATE["Chat Template Processing"]
    DIRECT --> TEMPLATE
    TEMPLATE --> MODEL["Model Generation"]
    MODEL --> RESPONSE["Response Output"]
```

Sources: [README.md:453-511](), [README_zh-CN.md:454-509]()

### Deployment Integration Matrix

```mermaid
graph LR
    subgraph "Control Methods"
        TRANS["tokenizer.apply_chat_template<br/>enable_thinking=False"]
        LMAPI["extra_body<br/>enable_thinking=False"]
        VLLMAPI["chat_template_kwargs<br/>enable_thinking=False"]
    end
    
    subgraph "Inference Engines"
        LMD["lmdeploy"]
        VLLM["vllm"]
        SGL["sglang"]
        OLLAMA["ollama"]
    end
    
    subgraph "Models"
        IS1["Intern-S1"]
        IS1M["Intern-S1-mini"]
    end
    
    TRANS --> IS1
    TRANS --> IS1M
    LMAPI --> LMD
    VLLMAPI --> VLLM
    VLLMAPI --> SGL
    
    LMD --> IS1
    LMD --> IS1M
    VLLM --> IS1
    VLLM --> IS1M
    SGL --> IS1
    SGL --> IS1M
    OLLAMA --> IS1
    OLLAMA --> IS1M
```

Sources: [README.md:254-288](), [README.md:457-511](), [README_zh-CN.md:253-287](), [README_zh-CN.md:456-509]()

## Integration with Advanced Features

### Tool Calling Compatibility

Thinking mode works seamlessly with tool calling functionality. When both features are used together, the `enable_thinking` parameter can be set alongside tool definitions:

```python
response = client.chat.completions.create(
    model=model_name,
    messages=messages,
    max_tokens=32768,
    temperature=0.8,
    top_p=0.8,
    stream=False,
    extra_body=dict(spaces_between_special_tokens=False, enable_thinking=False),
    tools=tools
)
```

Sources: [README.md:425-426](), [README.md:447-448](), [README_zh-CN.md:424-425](), [README_zh-CN.md:446-447]()

### Parameter Configuration

| Engine | Control Method | Parameter Location | Default Value |
|--------|---------------|-------------------|---------------|
| Transformers | `apply_chat_template` | Function parameter | `True` |
| LMDeploy | API request | `extra_body.enable_thinking` | `True` |
| VLLM | API request | `extra_body.chat_template_kwargs.enable_thinking` | `True` |
| SGLang | API request | `extra_body.chat_template_kwargs.enable_thinking` | `True` |

### Performance Implications

When thinking mode is enabled (default):
- **Higher Quality**: Enhanced reasoning leads to more accurate responses
- **Increased Latency**: Additional processing time for reasoning steps
- **Resource Usage**: Slightly higher computational requirements

When thinking mode is disabled:
- **Faster Response**: Direct generation without reasoning overhead
- **Lower Latency**: Reduced processing time
- **Standard Quality**: Regular model performance without enhanced reasoning

Sources: [README.md:453-455](), [README_zh-CN.md:454]()

## Usage Patterns

### Development and Testing

During development, you may want to disable thinking mode for faster iteration:

```python
# Quick testing without thinking mode
inputs = processor.apply_chat_template(
    messages, 
    add_generation_prompt=True, 
    tokenize=True, 
    return_dict=True, 
    return_tensors="pt",
    enable_thinking=False
)
```

### Production Deployment

For production use cases requiring highest quality responses, keep thinking mode enabled (default) or explicitly enable it:

```python
# Production deployment with explicit thinking mode
response = client.chat.completions.create(
    model=model_name,
    messages=messages,
    extra_body={"enable_thinking": True}
)
```

Sources: [README.md:457-463](), [README.md:492-501](), [README_zh-CN.md:456-462](), [README_zh-CN.md:490-500]()

---

# Page: Fine-tuning Guide

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sft.md](docs/sft.md)

</details>



This document provides a comprehensive guide for fine-tuning the Intern-S1-mini model using the LLaMA-Factory framework. The guide covers both parameter-efficient fine-tuning with LoRA (Low-Rank Adaptation) and full supervised fine-tuning approaches.

For information about model deployment and inference optimization, see [Deployment Options](#4). For advanced model capabilities that can be enhanced through fine-tuning, see [Advanced Features](#5).

## Overview

The Intern-S1 repository supports fine-tuning of the Intern-S1-mini model through integration with LLaMA-Factory, a unified framework for efficient fine-tuning of large language models. The system provides two distinct approaches:

- **LoRA SFT**: Parameter-efficient fine-tuning that freezes the base model and trains low-rank adaptation layers
- **Full SFT**: Complete model fine-tuning with optional DeepSpeed integration for distributed training

### Fine-tuning Architecture

```mermaid
graph TB
    subgraph "LLaMA-Factory Framework"
        LF["llamafactory-cli"]
        CONFIG["YAML Configuration"]
        TRAINER["SFTTrainer"]
    end
    
    subgraph "Intern-S1-mini Model Components"
        VM["Vision Model<br/>freeze_vision_tower: true"]
        MMP["Multi-Modal Projector<br/>freeze_multi_modal_projector: true"]
        LM["Language Model<br/>freeze_language_model: false"]
    end
    
    subgraph "Fine-tuning Methods"
        LORA["LoRA Adapter<br/>lora_rank: 8<br/>lora_target: all"]
        FULL["Full SFT<br/>finetuning_type: full"]
        DS["DeepSpeed<br/>ds_z3_config.json"]
    end
    
    subgraph "Training Data"
        DATASETS["mllm_demo,identity,alpaca_en_demo"]
        TEMPLATE["intern_s1"]
        CUTOFF["cutoff_len: 2048"]
    end
    
    CONFIG --> LF
    LF --> TRAINER
    
    TRAINER --> VM
    TRAINER --> MMP
    TRAINER --> LM
    
    LM --> LORA
    LM --> FULL
    FULL --> DS
    
    DATASETS --> TRAINER
    TEMPLATE --> TRAINER
    CUTOFF --> TRAINER
```

Sources: [docs/sft.md:1-130]()

## Prerequisites

Before starting the fine-tuning process, ensure the following requirements are met:

| Requirement | Specification | Notes |
|-------------|---------------|--------|
| Python Package | `transformers>=4.55.2` | Required for model compatibility |
| Framework | LLaMA-Factory | See integration PR for setup details |
| GPU Memory | ≥22GB | For single GPU training |
| CUDA | Compatible version | For GPU acceleration |

### Environment Setup

The fine-tuning process requires the LLaMA-Factory framework with Intern-S1 support. The integration enables the `intern_s1` template and model compatibility through the `trust_remote_code: true` configuration.

Sources: [docs/sft.md:3, 129]()

## LoRA SFT Configuration

LoRA (Low-Rank Adaptation) provides parameter-efficient fine-tuning by training small adapter layers while keeping the base model frozen. This approach significantly reduces memory requirements and training time.

### Configuration Structure

```mermaid
graph LR
    subgraph "Model Configuration"
        MODEL["model_name_or_path: internlm/Intern-S1-mini"]
        TRUST["trust_remote_code: true"]
    end
    
    subgraph "LoRA Method Settings"
        STAGE["stage: sft"]
        TYPE["finetuning_type: lora"]
        RANK["lora_rank: 8"]
        TARGET["lora_target: all"]
    end
    
    subgraph "Freeze Configuration"
        FVT["freeze_vision_tower: true"]
        FMMP["freeze_multi_modal_projector: true"]
        FLM["freeze_language_model: false"]
    end
    
    subgraph "Training Parameters"
        BATCH["per_device_train_batch_size: 1"]
        GRAD["gradient_accumulation_steps: 2"]
        LR["learning_rate: 1.0e-5"]
        EPOCHS["num_train_epochs: 3.0"]
    end
    
    MODEL --> TYPE
    TRUST --> TYPE
    TYPE --> RANK
    TYPE --> TARGET
    
    FVT --> FLM
    FMMP --> FLM
    FLM --> BATCH
    
    BATCH --> GRAD
    GRAD --> LR
    LR --> EPOCHS
```

The LoRA configuration file `examples/train_full/interns1_mini_lora_sft.yaml` defines the complete training setup with the following key parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `lora_rank` | 8 | Dimensionality of LoRA adaptation layers |
| `lora_target` | all | Apply LoRA to all applicable layers |
| `freeze_vision_tower` | true | Keep vision encoder frozen |
| `freeze_multi_modal_projector` | true | Keep projection layers frozen |
| `freeze_language_model` | false | Allow language model adaptation |

Sources: [docs/sft.md:7-59]()

### LoRA Training Execution

The LoRA fine-tuning process uses the `llamafactory-cli` command with specific environment variables:

```bash
CUDA_VISIBLE_DEVICES=0 DISABLE_VERSION_CHECK=1 llamafactory-cli train examples/train_full/interns1_lora_sft.yaml
```

The command structure includes:
- `CUDA_VISIBLE_DEVICES=0`: Restricts training to a single GPU
- `DISABLE_VERSION_CHECK=1`: Bypasses version compatibility checks
- `llamafactory-cli train`: Invokes the LLaMA-Factory training interface

Sources: [docs/sft.md:63-65]()

## Full SFT Configuration

Full supervised fine-tuning updates all trainable parameters of the language model while maintaining frozen vision components. This approach provides maximum adaptation capability but requires more computational resources.

### DeepSpeed Integration

```mermaid
graph TB
    subgraph "Full SFT Configuration"
        CONFIG_FULL["interns1_mini_full_sft.yaml"]
        FTYPE["finetuning_type: full"]
        DS_CONFIG["deepspeed: examples/deepspeed/ds_z3_config.json"]
    end
    
    subgraph "DeepSpeed ZeRO Stage 3"
        Z3["Zero Redundancy Optimizer"]
        PARTITION["Parameter Partitioning"]
        OFFLOAD["CPU/NVMe Offloading"]
    end
    
    subgraph "Training Execution"
        CLI["llamafactory-cli train"]
        TORCHRUN["FORCE_TORCHRUN=1"]
        MULTI_GPU["Multi-GPU Distribution"]
    end
    
    CONFIG_FULL --> FTYPE
    FTYPE --> DS_CONFIG
    DS_CONFIG --> Z3
    
    Z3 --> PARTITION
    PARTITION --> OFFLOAD
    
    CLI --> TORCHRUN
    TORCHRUN --> MULTI_GPU
    MULTI_GPU --> Z3
```

The full SFT configuration enables complete parameter updates with DeepSpeed ZeRO Stage 3 for memory optimization. Key differences from LoRA include:

| Configuration | LoRA SFT | Full SFT |
|---------------|----------|----------|
| `finetuning_type` | lora | full |
| `deepspeed` | Not specified | `examples/deepspeed/ds_z3_config.json` |
| Memory usage | Lower | Higher |
| Adaptation capability | Parameter-efficient | Complete |

Sources: [docs/sft.md:69-119]()

### Full SFT Training Execution

Full SFT supports both single-node and distributed training configurations:

```bash
# Standard execution
DISABLE_VERSION_CHECK=1 llamafactory-cli train examples/train_full/interns1_mini_full_sft.yaml

# Force distributed execution
DISABLE_VERSION_CHECK=1 FORCE_TORCHRUN=1 llamafactory-cli train examples/train_full/interns1_mini_full_sft.yaml
```

The `FORCE_TORCHRUN=1` environment variable enables distributed training coordination for multi-GPU setups.

Sources: [docs/sft.md:123-127]()

## Dataset and Template Configuration

Both LoRA and Full SFT use identical dataset configurations optimized for multimodal training:

### Dataset Pipeline

```mermaid
graph LR
    subgraph "Dataset Sources"
        MLLM["mllm_demo"]
        IDENTITY["identity"]
        ALPACA["alpaca_en_demo"]
    end
    
    subgraph "Processing Configuration"
        TEMPLATE["template: intern_s1"]
        CUTOFF["cutoff_len: 2048"]
        SAMPLES["max_samples: 1000"]
        CACHE["overwrite_cache: true"]
    end
    
    subgraph "DataLoader Settings"
        PREPROC["preprocessing_num_workers: 16"]
        DATALOAD["dataloader_num_workers: 4"]
    end
    
    MLLM --> TEMPLATE
    IDENTITY --> TEMPLATE
    ALPACA --> TEMPLATE
    
    TEMPLATE --> CUTOFF
    CUTOFF --> SAMPLES
    SAMPLES --> CACHE
    
    CACHE --> PREPROC
    PREPROC --> DATALOAD
```

| Parameter | Value | Function |
|-----------|--------|----------|
| `dataset` | `mllm_demo,identity,alpaca_en_demo` | Comma-separated dataset list |
| `template` | `intern_s1` | Chat template for Intern-S1 format |
| `cutoff_len` | 2048 | Maximum sequence length |
| `max_samples` | 1000 | Training sample limit |
| `preprocessing_num_workers` | 16 | Parallel preprocessing threads |
| `dataloader_num_workers` | 4 | Data loading worker processes |

Sources: [docs/sft.md:24-31, 85-92]()

## Training Parameters and Optimization

Both fine-tuning approaches share common training hyperparameters optimized for the Intern-S1-mini architecture:

### Optimization Configuration

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `per_device_train_batch_size` | 1 | Batch size per GPU device |
| `gradient_accumulation_steps` | 2 | Gradient accumulation for effective batch size |
| `learning_rate` | 1.0e-5 | Base learning rate |
| `num_train_epochs` | 3.0 | Total training epochs |
| `lr_scheduler_type` | cosine | Cosine annealing scheduler |
| `warmup_ratio` | 0.1 | Learning rate warmup proportion |
| `bf16` | true | Mixed precision training |

### Output and Logging

The training configuration includes comprehensive logging and checkpointing:

| Parameter | Value | Function |
|-----------|--------|----------|
| `output_dir` | `saves/interns1_mini/full/sft` | Model checkpoint directory |
| `logging_steps` | 10 | Logging frequency |
| `save_steps` | 500 | Checkpoint save frequency |
| `plot_loss` | true | Generate loss visualization |
| `overwrite_output_dir` | true | Overwrite existing outputs |

Sources: [docs/sft.md:42-52, 103-113]()

## Hardware Requirements and Considerations

### Memory Requirements

The fine-tuning process has specific hardware requirements based on the chosen approach:

| Method | GPU Memory | Recommended Hardware | Notes |
|--------|------------|---------------------|--------|
| LoRA SFT | ≥22GB | Single A100/H100 | Parameter-efficient approach |
| Full SFT | Higher | Multiple GPUs with DeepSpeed | Requires distributed setup |

### Performance Optimization

For optimal training performance:

1. **Single GPU Training**: Use LoRA SFT with `CUDA_VISIBLE_DEVICES=0`
2. **Multi-GPU Training**: Enable `FORCE_TORCHRUN=1` for distributed coordination
3. **Memory Optimization**: Leverage DeepSpeed ZeRO Stage 3 for full SFT
4. **Mixed Precision**: Enable `bf16: true` for faster training

Sources: [docs/sft.md:58, 126]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This document covers the setup and configuration of the development environment for the Intern-S1 repository. It provides an overview of the Python ecosystem configuration, dependency management strategies, and code quality enforcement tools used in the project.

For detailed instructions on setting up the Python environment and managing dependencies, see [Python Environment Setup](#7.1). For information about configuring and using code quality tools, see [Code Quality Tools](#7.2).

## Overview

The Intern-S1 project follows standard Python development practices with comprehensive tooling for maintaining code quality and consistency. The development environment is configured to support multiple package managers and development workflows while ensuring reproducible builds and consistent code formatting.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Version Control"
        gitignore[".gitignore"]
        precommit[".pre-commit-config.yaml"]
    end
    
    subgraph "Package Managers"
        pip["pip"]
        pipenv["pipenv"]
        poetry["poetry"]
        pdm["pdm"]
        uv["uv"]
        pixi["pixi"]
    end
    
    subgraph "Development Tools"
        jupyter["Jupyter Notebooks"]
        vscode["Visual Studio Code"]
        pycharm["PyCharm"]
        cursor["Cursor"]
        ruff["Ruff"]
    end
    
    subgraph "Code Quality"
        trailing_whitespace["trailing-whitespace"]
        check_yaml["check-yaml"]
        end_of_file_fixer["end-of-file-fixer"]
        mdformat["mdformat"]
        codespell["codespell"]
    end
    
    subgraph "Testing & Coverage"
        pytest[".pytest_cache"]
        coverage[".coverage"]
        tox[".tox"]
        hypothesis[".hypothesis"]
    end
    
    gitignore --> pip
    gitignore --> pipenv
    gitignore --> poetry
    gitignore --> pdm
    gitignore --> uv
    gitignore --> pixi
    
    gitignore --> jupyter
    gitignore --> vscode
    gitignore --> pycharm
    gitignore --> cursor
    gitignore --> ruff
    
    gitignore --> pytest
    gitignore --> coverage
    gitignore --> tox
    gitignore --> hypothesis
    
    precommit --> trailing_whitespace
    precommit --> check_yaml
    precommit --> end_of_file_fixer
    precommit --> mdformat
    precommit --> codespell
```

**Sources:** [.gitignore:1-208](), [.pre-commit-config.yaml:1-26]()

### Ignored Files and Directories

The project maintains a comprehensive `.gitignore` configuration that excludes build artifacts, temporary files, and environment-specific configurations from version control. This ensures a clean repository while supporting diverse development setups.

```mermaid
graph LR
    subgraph "Python Artifacts"
        pycache["__pycache__/"]
        pyc["*.py[cod]"]
        egg_info["*.egg-info/"]
        dist["dist/"]
        build["build/"]
    end
    
    subgraph "Virtual Environments"
        venv[".venv"]
        env["env/"]
        ENV["ENV/"]
        pixi_env[".pixi"]
        pdm_python[".pdm-python"]
    end
    
    subgraph "IDE Configurations"
        vscode_folder[".vscode/"]
        idea_folder[".idea/"]
        spyder[".spyderproject"]
        rope[".ropeproject"]
    end
    
    subgraph "Testing Artifacts"
        pytest_cache[".pytest_cache/"]
        coverage_files[".coverage"]
        tox_dir[".tox/"]
        htmlcov["htmlcov/"]
    end
    
    subgraph "Documentation"
        docs_build["docs/_build/"]
        site["/site"]
        sphinx_build[".pybuilder/"]
    end
    
    subgraph "Tool Caches"
        ruff_cache[".ruff_cache/"]
        mypy_cache[".mypy_cache/"]
        pytype[".pytype/"]
    end
```

**Sources:** [.gitignore:1-208]()

## Package Manager Support

The development environment supports multiple Python package managers to accommodate different developer preferences and deployment scenarios. Each package manager's lock files and configuration directories are appropriately handled in the version control configuration.

| Package Manager | Lock File | Config File | Cache Directory |
|-----------------|-----------|-------------|-----------------|
| `pip` | N/A | `requirements.txt` | N/A |
| `pipenv` | `Pipfile.lock` | `Pipfile` | N/A |
| `poetry` | `poetry.lock` | `pyproject.toml` | N/A |
| `pdm` | `pdm.lock` | `pyproject.toml` | `.pdm-python`, `.pdm-build/` |
| `uv` | `uv.lock` | `pyproject.toml` | N/A |
| `pixi` | `pixi.lock` | `pixi.toml` | `.pixi` |

**Sources:** [.gitignore:90-126]()

## Code Quality Framework

The project implements automated code quality checks through pre-commit hooks that ensure consistent formatting and catch common issues before commits are made.

### Pre-commit Hook Configuration

```mermaid
graph TB
    subgraph "pre-commit-hooks Repository"
        trailing_whitespace_hook["trailing-whitespace"]
        check_yaml_hook["check-yaml"]
        end_of_file_fixer_hook["end-of-file-fixer"]
        check_merge_conflict_hook["check-merge-conflict"]
        fix_encoding_pragma_hook["fix-encoding-pragma"]
        mixed_line_ending_hook["mixed-line-ending"]
    end
    
    subgraph "mdformat Repository"
        mdformat_hook["mdformat"]
        mdformat_openmmlab["mdformat-openmmlab"]
        mdformat_frontmatter["mdformat_frontmatter"]
        linkify_it_py["linkify-it-py"]
    end
    
    subgraph "codespell Repository"
        codespell_hook["codespell"]
    end
    
    precommit_config[".pre-commit-config.yaml"] --> trailing_whitespace_hook
    precommit_config --> check_yaml_hook
    precommit_config --> end_of_file_fixer_hook
    precommit_config --> check_merge_conflict_hook
    precommit_config --> fix_encoding_pragma_hook
    precommit_config --> mixed_line_ending_hook
    
    precommit_config --> mdformat_hook
    mdformat_hook --> mdformat_openmmlab
    mdformat_hook --> mdformat_frontmatter
    mdformat_hook --> linkify_it_py
    
    precommit_config --> codespell_hook
    
    trailing_whitespace_hook --> commit_validation["Commit Validation"]
    check_yaml_hook --> commit_validation
    end_of_file_fixer_hook --> commit_validation
    check_merge_conflict_hook --> commit_validation
    fix_encoding_pragma_hook --> commit_validation
    mixed_line_ending_hook --> commit_validation
    mdformat_hook --> commit_validation
    codespell_hook --> commit_validation
```

**Sources:** [.pre-commit-config.yaml:1-26]()

### Hook Execution Details

The pre-commit configuration defines specific execution parameters for each hook:

- **Line Ending Normalization**: The `mixed-line-ending` hook uses `--fix=lf` to enforce Unix-style line endings
- **Encoding Management**: The `fix-encoding-pragma` hook uses `--remove` to strip encoding pragmas
- **Markdown Formatting**: The `mdformat` hook uses `--number` for numbered lists and includes OpenMMLab-specific extensions
- **Documentation Dependencies**: Additional dependencies include `mdformat-openmmlab`, `mdformat_frontmatter`, and `linkify-it-py`

**Sources:** [.pre-commit-config.yaml:10-21]()

## IDE and Editor Support

The development environment configuration accounts for multiple integrated development environments and code editors commonly used in Python development.

### Supported Development Tools

| Tool Category | Tools | Configuration Files |
|---------------|-------|-------------------|
| **IDEs** | PyCharm, Visual Studio Code, Spyder | `.idea/`, `.vscode/`, `.spyderproject`, `.spyproject` |
| **Notebooks** | Jupyter Notebook, IPython | `.ipynb_checkpoints`, `profile_default/`, `ipython_config.py` |
| **AI Editors** | Cursor | `.cursorignore`, `.cursorindexingignore` |
| **Text Editors** | Rope | `.ropeproject` |

**Sources:** [.gitignore:78-83](), [.gitignore:147-153](), [.gitignore:171-176](), [.gitignore:184-189](), [.gitignore:197-203]()

## Testing and Quality Assurance

The development environment supports comprehensive testing and quality assurance workflows with appropriate exclusions for generated artifacts and cache directories.

### Testing Framework Components

- **Test Execution**: `.pytest_cache/` for pytest caching
- **Coverage Reporting**: `.coverage`, `.coverage.*`, `htmlcov/`, `coverage.xml` for test coverage analysis
- **Test Environments**: `.tox/`, `.nox/` for testing across multiple Python versions
- **Property Testing**: `.hypothesis/` for hypothesis-based testing artifacts

**Sources:** [.gitignore:39-53]()

This development environment configuration ensures a consistent, reproducible, and high-quality development experience while supporting the diverse tooling preferences of contributors to the Intern-S1 project.

---

# Page: Python Environment Setup

# Python Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document covers the Python development environment configuration for the Intern-S1 project, focusing on dependency management, file exclusion patterns, and development tool integration. It explains how the project's `.gitignore` configuration supports clean development workflows and prevents unnecessary files from entering version control.

For information about code quality tools and pre-commit hooks, see [Code Quality Tools](#7.2). For general setup and installation instructions, see [Getting Started](#3).

## Environment Structure and File Management

The Intern-S1 project uses a comprehensive `.gitignore` configuration to maintain a clean repository by excluding generated files, build artifacts, and environment-specific configurations. Understanding these exclusion patterns is essential for setting up an effective development environment.

### Python Compilation and Caching Exclusions

The project excludes standard Python compilation artifacts and caching directories that are automatically generated during development and execution.

| Pattern | Purpose | Generated By |
|---------|---------|--------------|
| `__pycache__/` | Python bytecode cache directories | Python interpreter |
| `*.py[cod]` | Compiled Python files (.pyc, .pyo, .pyd) | Python interpreter |
| `*$py.class` | Jython class files | Jython interpreter |
| `.pytest_cache/` | PyTest cache directory | pytest framework |
| `.mypy_cache/` | MyPy type checker cache | mypy |
| `.ruff_cache/` | Ruff linter cache | ruff |

```mermaid
graph TD
    subgraph "Python Execution"
        PY["Python Source (.py)"]
        INTERP["Python Interpreter"]
        CACHE["__pycache__/"]
        PYC["*.pyc files"]
    end
    
    subgraph "Development Tools"
        PYTEST["pytest"]
        MYPY["mypy"]
        RUFF["ruff"]
        PTCACHE[".pytest_cache/"]
        MYCACHE[".mypy_cache/"]
        RUFFCACHE[".ruff_cache/"]
    end
    
    PY --> INTERP
    INTERP --> CACHE
    INTERP --> PYC
    
    PY --> PYTEST
    PY --> MYPY
    PY --> RUFF
    
    PYTEST --> PTCACHE
    MYPY --> MYCACHE
    RUFF --> RUFFCACHE
```

**Sources:** [.gitignore:1-4](), [.gitignore:51-52](), [.gitignore:157-161](), [.gitignore:191-192]()

### Package Distribution and Build Artifacts

The configuration excludes various packaging and distribution artifacts created during the build process, ensuring that only source code is tracked in version control.

```mermaid
graph LR
    subgraph "Build Process"
        SRC["Source Code"]
        SETUP["setup.py/pyproject.toml"]
        BUILD["build/"]
        DIST["dist/"]
        WHEEL["*.whl"]
        EGGINFO["*.egg-info/"]
    end
    
    subgraph "Installation"
        INSTALLED[".installed.cfg"]
        EGG["*.egg"]
        MANIFEST["MANIFEST"]
    end
    
    SRC --> SETUP
    SETUP --> BUILD
    SETUP --> DIST
    BUILD --> WHEEL
    BUILD --> EGGINFO
    DIST --> INSTALLED
    DIST --> EGG
    BUILD --> MANIFEST
```

**Sources:** [.gitignore:9-27]()

### Virtual Environment Management

The project supports multiple Python virtual environment management tools by excluding their respective directories and configuration files.

| Tool | Excluded Patterns | Purpose |
|------|-------------------|---------|
| venv/virtualenv | `.venv`, `venv/`, `ENV/`, `env/` | Standard virtual environments |
| pipenv | `Pipfile.lock` (commented) | Dependency lock files |
| poetry | `poetry.lock`, `poetry.toml` (commented) | Poetry configuration and locks |
| pdm | `pdm.lock`, `.pdm-python`, `.pdm-build/` | PDM project management |
| uv | `uv.lock` (commented) | UV package manager |
| pixi | `pixi.lock`, `.pixi` | Conda-based environment management |

```mermaid
graph TB
    subgraph "Environment Management Tools"
        VENV["venv/virtualenv"]
        PIPENV["pipenv"]
        POETRY["poetry"]
        PDM["pdm"]
        UV["uv"]
        PIXI["pixi"]
    end
    
    subgraph "Generated Artifacts"
        VENVDIR[".venv/, venv/, ENV/"]
        PIPFILE["Pipfile.lock"]
        POETRYLOCK["poetry.lock"]
        PDMLOCK["pdm.lock, .pdm-python"]
        UVLOCK["uv.lock"]
        PIXILOCK["pixi.lock, .pixi/"]
    end
    
    VENV --> VENVDIR
    PIPENV --> PIPFILE
    POETRY --> POETRYLOCK
    PDM --> PDMLOCK
    UV --> UVLOCK
    PIXI --> PIXILOCK
```

**Sources:** [.gitignore:90-125](), [.gitignore:137-145]()

### Development Tool Integration

The configuration accounts for various development tools and IDEs commonly used in Python development, excluding their configuration and cache files.

#### Testing and Coverage Tools

```mermaid
graph LR
    subgraph "Testing Framework"
        TESTS["Test Files"]
        PYTEST["pytest"]
        TOX["tox"]
        NOX["nox"]
    end
    
    subgraph "Coverage Analysis"
        COV["coverage.py"]
        HTMLCOV["htmlcov/"]
        COVXML["coverage.xml"]
        COVFILE[".coverage"]
    end
    
    subgraph "Generated Artifacts"
        CACHE[".pytest_cache/"]
        TOXDIR[".tox/"]
        NOXDIR[".nox/"]
        HYPOTHESIS[".hypothesis/"]
    end
    
    TESTS --> PYTEST
    TESTS --> TOX
    TESTS --> NOX
    
    PYTEST --> CACHE
    TOX --> TOXDIR
    NOX --> NOXDIR
    PYTEST --> HYPOTHESIS
    
    TESTS --> COV
    COV --> HTMLCOV
    COV --> COVXML
    COV --> COVFILE
```

**Sources:** [.gitignore:39-52]()

#### IDE and Editor Support

The project configuration supports multiple development environments while excluding their specific artifacts:

| Editor/IDE | Excluded Patterns | Notes |
|------------|-------------------|-------|
| PyCharm | `.idea/` (commented) | JetBrains IDE |
| VSCode | `.vscode/` (commented) | Microsoft Visual Studio Code |
| Spyder | `.spyderproject`, `.spyproject` | Scientific Python IDE |
| Rope | `.ropeproject` | Python refactoring library |
| Cursor | `.cursorignore`, `.cursorindexingignore` | AI-powered code editor |

**Sources:** [.gitignore:147-149](), [.gitignore:171-189](), [.gitignore:197-202]()

### AI and Machine Learning Development

Given the nature of the Intern-S1 project as an AI model, the configuration includes exclusions for specialized AI development tools:

```mermaid
graph TD
    subgraph "AI Development Tools"
        JUPYTER["Jupyter Notebooks"]
        MARIMO["Marimo"]
        ABSTRA["Abstra AI Framework"]
        CURSOR["Cursor AI Editor"]
    end
    
    subgraph "Excluded Artifacts"
        CHECKPOINTS[".ipynb_checkpoints"]
        MARIMOFILES["marimo/_static/, marimo/_lsp/"]
        ABSTRADIR[".abstra/"]
        CURSORFILES[".cursorignore"]
    end
    
    JUPYTER --> CHECKPOINTS
    MARIMO --> MARIMOFILES
    ABSTRA --> ABSTRADIR
    CURSOR --> CURSORFILES
```

**Sources:** [.gitignore:78-79](), [.gitignore:178-182](), [.gitignore:197-202](), [.gitignore:204-207]()

## Environment Variables and Configuration

The project excludes environment-specific configuration files that typically contain sensitive information or local settings:

| Pattern | Purpose | Usage |
|---------|---------|--------|
| `.env` | Environment variables | Local development configuration |
| `.envrc` | direnv configuration | Automatic environment loading |
| `local_settings.py` | Django local settings | Framework-specific configuration |
| `.pypirc` | PyPI configuration | Package publishing credentials |

**Sources:** [.gitignore:138-139](), [.gitignore:60](), [.gitignore:194-195]()

## Best Practices for Environment Setup

### Recommended Environment Management

1. **Use Virtual Environments**: Create isolated environments using `venv`, `virtualenv`, or modern tools like `uv` or `pixi`
2. **Environment Variables**: Store sensitive configuration in `.env` files (excluded from version control)
3. **Lock Files**: Consider committing lock files for reproducible builds in production environments
4. **Cache Management**: Allow tools to create cache directories for improved performance

### Development Workflow Integration

The `.gitignore` configuration supports a clean development workflow by ensuring that:

- Only source code and essential configuration files are tracked
- Build artifacts are regenerated as needed
- Environment-specific files remain local to each developer
- Tool caches improve performance without cluttering the repository

**Sources:** [.gitignore:1-207]()

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This document covers the configuration and usage of automated code quality tools in the Intern-S1 repository. The project uses pre-commit hooks to enforce consistent code formatting, detect common issues, and maintain documentation standards. For information about setting up the Python development environment, see [Python Environment Setup](#7.1).

## Pre-commit Hook Configuration

The Intern-S1 project uses pre-commit hooks to automatically validate and format code before commits. The configuration is defined in [.pre-commit-config.yaml:1-26]() and includes three main categories of tools: basic file validation, markdown formatting, and spell checking.

### Hook Repository Structure

```mermaid
graph TB
    subgraph "pre-commit-hooks Repository"
        TWS["trailing-whitespace"]
        CY["check-yaml"]
        EOF["end-of-file-fixer"]
        CMC["check-merge-conflict"]
        FEP["fix-encoding-pragma"]
        MLE["mixed-line-ending"]
    end
    
    subgraph "mdformat Repository"
        MDF["mdformat"]
        MDFO["mdformat-openmmlab"]
        MDFM["mdformat_frontmatter"]
        LIP["linkify-it-py"]
    end
    
    subgraph "codespell Repository"
        CS["codespell"]
    end
    
    subgraph "Configuration Arguments"
        REMOVE["--remove"]
        FIXLF["--fix=lf"]
        NUMBER["--number"]
    end
    
    FEP --> REMOVE
    MLE --> FIXLF
    MDF --> NUMBER
    MDF --> MDFO
    MDF --> MDFM
    MDF --> LIP
```

Sources: [.pre-commit-config.yaml:1-26]()

## Hook Categories and Functions

### File Validation Hooks

The project uses several hooks from `pre-commit/pre-commit-hooks` to ensure basic file consistency:

| Hook ID | Purpose | Configuration |
|---------|---------|---------------|
| `trailing-whitespace` | Removes trailing whitespace from lines | Default settings |
| `check-yaml` | Validates YAML file syntax | Default settings |
| `end-of-file-fixer` | Ensures files end with newline | Default settings |
| `check-merge-conflict` | Detects Git merge conflict markers | Default settings |
| `fix-encoding-pragma` | Removes Python encoding pragmas | `--remove` argument |
| `mixed-line-ending` | Standardizes line endings | `--fix=lf` argument |

### Markdown Formatting

The `mdformat` tool handles markdown file formatting with specialized plugins:

```mermaid
graph LR
    subgraph "mdformat Core"
        MDC["mdformat"]
    end
    
    subgraph "Additional Dependencies"
        MMLAB["mdformat-openmmlab"]
        FRONT["mdformat_frontmatter"]
        LINK["linkify-it-py"]
    end
    
    subgraph "Arguments"
        NUM["--number"]
    end
    
    MDC --> NUM
    MDC --> MMLAB
    MDC --> FRONT
    MDC --> LINK
    
    subgraph "File Processing"
        MDIN["*.md files"]
        MDOUT["Formatted markdown"]
    end
    
    MDIN --> MDC
    MDC --> MDOUT
```

Sources: [.pre-commit-config.yaml:13-21]()

### Spell Checking

The `codespell` hook automatically detects and corrects common spelling mistakes in code and documentation files. It is configured with the default settings from the `codespell-project/codespell` repository at version `v2.1.0`.

Sources: [.pre-commit-config.yaml:22-25]()

## Hook Execution Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Commit"
    participant PC as "pre-commit"
    participant Hooks as "Hook Executors"
    participant Files as "Source Files"
    
    Dev->>Git: "git commit"
    Git->>PC: "Trigger pre-commit"
    PC->>Hooks: "Execute trailing-whitespace"
    Hooks->>Files: "Remove trailing spaces"
    PC->>Hooks: "Execute check-yaml"
    Hooks->>Files: "Validate YAML syntax"
    PC->>Hooks: "Execute end-of-file-fixer"
    Hooks->>Files: "Add final newlines"
    PC->>Hooks: "Execute check-merge-conflict"
    Hooks->>Files: "Check conflict markers"
    PC->>Hooks: "Execute fix-encoding-pragma"
    Hooks->>Files: "Remove encoding pragmas"
    PC->>Hooks: "Execute mixed-line-ending"
    Hooks->>Files: "Fix line endings to LF"
    PC->>Hooks: "Execute mdformat"
    Hooks->>Files: "Format markdown files"
    PC->>Hooks: "Execute codespell"
    Hooks->>Files: "Check spelling"
    PC->>Git: "Return status"
    Git->>Dev: "Commit success/failure"
```

Sources: [.pre-commit-config.yaml:1-26]()

## Repository Configuration Details

### Version Pinning Strategy

Each hook repository is pinned to specific versions to ensure reproducible builds:

- `pre-commit-hooks`: `v4.3.0`
- `mdformat`: `0.7.9`
- `codespell`: `v2.1.0`

### Hook-Specific Arguments

Several hooks include custom arguments to tailor their behavior:

- `fix-encoding-pragma` uses `["--remove"]` to eliminate Python 2 style encoding declarations
- `mixed-line-ending` uses `["--fix=lf"]` to enforce Unix-style line endings
- `mdformat` uses `["--number"]` to enable numbered formatting features

Sources: [.pre-commit-config.yaml:10-17]()

## Integration with Development Workflow

The pre-commit configuration integrates with the overall development environment setup documented in [Python Environment Setup](#7.1). When developers install pre-commit hooks, these tools automatically run before each commit, ensuring code quality standards are maintained consistently across the project.

The configuration supports the multimodal AI development needs of Intern-S1 by maintaining clean documentation (through `mdformat` and `codespell`) and consistent file formatting (through the various file validation hooks), which is particularly important for a project with extensive README files and documentation in multiple languages.

Sources: [.pre-commit-config.yaml:1-26]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/modelscope_logo.png](assets/modelscope_logo.png)
- [assets/title.png](assets/title.png)
- [assets/title_zh.jpg](assets/title_zh.jpg)

</details>



This page provides reference materials for the Intern-S1 project, including licensing information, legal terms, and project assets. This documentation covers the legal framework governing use and distribution of the codebase, as well as visual assets used in project branding and documentation.

For technical implementation details, see [Model Architecture](#2). For deployment configuration, see [Deployment Options](#4).

## Licensing Framework

The Intern-S1 project is distributed under the Apache License, Version 2.0, which governs all source code, documentation, and associated materials in the repository.

### License Structure

```mermaid
graph TB
    subgraph "Legal Framework"
        LICENSE["LICENSE"]
        APACHE["Apache License 2.0"]
        TERMS["Terms and Conditions"]
    end
    
    subgraph "License Scope"
        SOURCE["Source Code"]
        DOCS["Documentation"]
        ASSETS["Project Assets"]
        DERIVATIVES["Derivative Works"]
    end
    
    subgraph "User Rights"
        USE["Use Rights"]
        MODIFY["Modification Rights"]
        DISTRIBUTE["Distribution Rights"]
        PATENT["Patent Grant"]
    end
    
    subgraph "User Obligations"
        NOTICE["License Notice"]
        ATTRIBUTION["Attribution"]
        CHANGES["Change Documentation"]
        WARRANTY["Warranty Disclaimer"]
    end
    
    LICENSE --> APACHE
    APACHE --> TERMS
    
    TERMS --> SOURCE
    TERMS --> DOCS
    TERMS --> ASSETS
    TERMS --> DERIVATIVES
    
    APACHE --> USE
    APACHE --> MODIFY
    APACHE --> DISTRIBUTE
    APACHE --> PATENT
    
    APACHE --> NOTICE
    APACHE --> ATTRIBUTION
    APACHE --> CHANGES
    APACHE --> WARRANTY
```

Sources: [LICENSE:1-202]()

### Key License Terms

The Apache 2.0 license provides the following permissions and requirements:

| Permission | Description | Requirements |
|------------|-------------|--------------|
| **Commercial Use** | Use in commercial applications | Include license notice |
| **Modification** | Modify source code and create derivatives | Document changes made |
| **Distribution** | Distribute copies and derivatives | Include original license |
| **Patent Grant** | Protection from patent litigation | Maintain attribution notices |

### License Definitions

The license defines key terms that govern usage:

- **License**: Terms and conditions defined in [LICENSE:9-10]()
- **Licensor**: Copyright owner granting the license [LICENSE:12-13]()
- **Legal Entity**: Individual or entity exercising permissions [LICENSE:23-24]()
- **Source Form**: Preferred form for modifications [LICENSE:26-28]()
- **Object Form**: Compiled or transformed versions [LICENSE:30-33]()
- **Work**: Original work under license [LICENSE:35-38]()
- **Derivative Works**: Modified or derived works [LICENSE:40-46]()
- **Contribution**: Submitted modifications [LICENSE:48-60]()

Sources: [LICENSE:7-64]()

### Grant of Rights

The license provides two primary grants:

#### Copyright License

The license grants a perpetual, worldwide, non-exclusive, royalty-free copyright license to:
- Reproduce the work
- Prepare derivative works
- Publicly display and perform
- Sublicense and distribute

As specified in [LICENSE:66-71]().

#### Patent License

Contributors grant patent licenses for claims necessarily infringed by their contributions, with termination provisions for patent litigation as defined in [LICENSE:73-87]().

Sources: [LICENSE:66-87]()

### Distribution Requirements

When redistributing the work or derivative works, the following conditions must be met:

1. **License Distribution**: Include copy of license [LICENSE:94-95]()
2. **Change Notices**: Document modifications [LICENSE:97-98]()
3. **Attribution Retention**: Preserve copyright and attribution notices [LICENSE:100-104]()
4. **Notice File**: Include readable copy if NOTICE file exists [LICENSE:106-121]()

Sources: [LICENSE:89-128]()

## Project Assets

The project includes visual assets for branding and documentation purposes, organized within the assets directory structure.

### Asset Organization

```mermaid
graph LR
    subgraph "Asset Structure"
        ASSETS["assets/"]
        LOGOS["Logo Assets"]
        BRANDING["Branding Materials"]
    end
    
    subgraph "Asset Types"
        PNG["PNG Images"]
        VECTOR["Vector Graphics"]
        DOCS_ASSETS["Documentation Assets"]
    end
    
    subgraph "Usage Context"
        README["README Documentation"]
        DEPLOY["Deployment Guides"]
        EXTERNAL["External Platforms"]
    end
    
    ASSETS --> LOGOS
    ASSETS --> BRANDING
    
    LOGOS --> PNG
    BRANDING --> VECTOR
    BRANDING --> DOCS_ASSETS
    
    PNG --> README
    VECTOR --> DEPLOY
    DOCS_ASSETS --> EXTERNAL
    
    MODELSCOPE["modelscope_logo.png"]
    PNG --> MODELSCOPE
```

Sources: [assets/modelscope_logo.png:1]()

### Visual Asset Specifications

The project includes standardized visual assets for consistent branding across platforms:

| Asset | Type | Usage | License Coverage |
|-------|------|-------|------------------|
| ModelScope Logo | PNG | Platform integration | Apache 2.0 |
| Project Logos | Various | Documentation | Apache 2.0 |
| Brand Assets | Multiple formats | External distribution | Apache 2.0 |

### Asset Usage Guidelines

All project assets are subject to the same Apache 2.0 license terms as the source code:

- **Attribution Required**: Maintain original attribution when using assets
- **Modification Permitted**: Assets may be modified under license terms
- **Distribution Allowed**: Can be distributed with proper license notice
- **Commercial Use**: Permitted under license conditions

The trademark provisions in [LICENSE:138-141]() specify that the license does not grant permission to use trade names or trademarks except for reasonable and customary use in describing the work's origin.

Sources: [LICENSE:138-141](), [assets/modelscope_logo.png:1]()

### Reference Implementation

Asset usage in the codebase follows consistent patterns for documentation and platform integration. The ModelScope logo asset demonstrates the standard approach for external platform branding within the project's visual identity system.

Sources: [assets/modelscope_logo.png:1]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive information about the licensing terms and conditions that govern the use, modification, and distribution of the Intern-S1 project. It explains the Apache License 2.0 under which this project is released and outlines the rights, obligations, and restrictions that apply to users and contributors.

For information about project assets and branding materials, see [Assets](#8.2).

## License Type and Overview

The Intern-S1 project is released under the **Apache License, Version 2.0** as specified in the [LICENSE:1-3]() file. This is a permissive open-source license that allows broad usage rights while providing legal protection for both the project maintainers and users.

The Apache 2.0 license is widely adopted in the open-source community and provides a balanced approach between permissive usage rights and necessary legal safeguards. It explicitly grants patent rights and includes provisions for proper attribution and liability protection.

### License Structure and Components

```mermaid
graph TD
    AL["Apache License 2.0"]
    AL --> TERMS["Terms and Conditions"]
    AL --> APPENDIX["Usage Appendix"]
    
    TERMS --> DEF["1. Definitions"]
    TERMS --> COPYRIGHT["2. Grant of Copyright License"]
    TERMS --> PATENT["3. Grant of Patent License"]
    TERMS --> REDIST["4. Redistribution"]
    TERMS --> CONTRIB["5. Submission of Contributions"]
    TERMS --> TRADE["6. Trademarks"]
    TERMS --> DISCLAIM["7. Disclaimer of Warranty"]
    TERMS --> LIABILITY["8. Limitation of Liability"]
    TERMS --> WARRANTY["9. Accepting Warranty"]
    
    DEF --> ENTITIES["Legal Entities & Definitions"]
    COPYRIGHT --> PERMISSIONS["Reproduction & Distribution Rights"]
    PATENT --> PATENTS["Patent Protection & Licensing"]
    REDIST --> CONDITIONS["Distribution Conditions"]
    CONTRIB --> SUBMISSION["Contribution Terms"]
    TRADE --> TRADEMARKS["Trademark Usage"]
    DISCLAIM --> NOWARRANTY["No Warranty Provision"]
    LIABILITY --> NOLIMIT["Liability Limitations"]
    WARRANTY --> ADDITIONAL["Additional Liability Terms"]
```

Sources: [LICENSE:1-176]()

## Key Terms and Definitions

The Apache License 2.0 defines several important terms that govern how the license applies:

| Term | Definition | License Reference |
|------|------------|-------------------|
| **License** | The terms and conditions for use, reproduction, and distribution | [LICENSE:9-10]() |
| **Licensor** | The copyright owner or authorized entity granting the License | [LICENSE:12-14]() |
| **Legal Entity** | Individual or entity exercising permissions, including controlling entities | [LICENSE:15-21]() |
| **Source** | Preferred form for modifications (source code, documentation, config files) | [LICENSE:26-28]() |
| **Object** | Compiled or transformed form of Source (object code, generated docs) | [LICENSE:30-33]() |
| **Work** | The work of authorship made available under the License | [LICENSE:35-38]() |
| **Derivative Works** | Works based on or derived from the original Work | [LICENSE:40-46]() |
| **Contribution** | Authorship work intentionally submitted for inclusion | [LICENSE:48-60]() |
| **Contributor** | Licensor and entities whose contributions are incorporated | [LICENSE:62-64]() |

Sources: [LICENSE:7-64]()

## Permissions and Rights

The Apache License 2.0 grants comprehensive rights to users of the Intern-S1 project:

### Copyright License Grant

Under [LICENSE:66-71](), each contributor grants users a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license** to:

- Reproduce the work
- Prepare derivative works
- Publicly display and perform
- Sublicense and distribute
- Use in both Source and Object form

### Patent License Grant

The license includes explicit patent protection under [LICENSE:73-87](), granting a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable patent license** for:

- Making and using the work
- Offering to sell, selling, importing
- Otherwise transferring the work

The patent license includes defensive termination provisions that terminate patent rights if users initiate patent litigation against the project.

### Permission Flow for Different Use Cases

```mermaid
graph LR
    USER["User/Organization"]
    
    subgraph "Commercial Use"
        COMMERCIAL["Commercial Applications"]
        INTERNAL["Internal Use"]
        RESALE["Resale/Distribution"]
    end
    
    subgraph "Development Activities"
        MODIFY["Modification"]
        DERIVE["Derivative Works"]
        INTEGRATE["Integration"]
    end
    
    subgraph "Distribution Activities"
        DISTRIBUTE["Distribution"]
        SUBLICENSE["Sublicensing"]
        PATENT_USE["Patent Usage"]
    end
    
    USER --> COMMERCIAL
    USER --> DEVELOPMENT["Development Activities"]
    USER --> DISTRIBUTION["Distribution Activities"]
    
    COMMERCIAL --> INTERNAL
    COMMERCIAL --> RESALE
    
    DEVELOPMENT --> MODIFY
    DEVELOPMENT --> DERIVE
    DEVELOPMENT --> INTEGRATE
    
    DISTRIBUTION --> DISTRIBUTE
    DISTRIBUTION --> SUBLICENSE
    DISTRIBUTION --> PATENT_USE
    
    INTERNAL --> ALLOWED["✓ Permitted"]
    RESALE --> ALLOWED
    MODIFY --> ALLOWED
    DERIVE --> CONDITIONS["✓ With Conditions"]
    INTEGRATE --> ALLOWED
    DISTRIBUTE --> CONDITIONS
    SUBLICENSE --> CONDITIONS
    PATENT_USE --> PROTECTED["✓ Protected"]
```

Sources: [LICENSE:66-87]()

## Restrictions and Obligations

While the Apache License 2.0 is permissive, it includes important obligations for redistribution:

### Redistribution Requirements

When redistributing the work or derivative works under [LICENSE:89-128](), you must:

1. **Include License Copy**: Provide recipients with a copy of this License [LICENSE:94-95]()
2. **Mark Modifications**: Add prominent notices stating that files were changed [LICENSE:97-98]()
3. **Preserve Notices**: Retain all copyright, patent, trademark, and attribution notices [LICENSE:100-104]()
4. **Include NOTICE File**: If present, include readable copy of attribution notices [LICENSE:106-121]()

### Trademark Restrictions

The license explicitly **does not grant permission** to use trade names, trademarks, service marks, or product names under [LICENSE:138-141](), except for:

- Reasonable and customary use in describing the work's origin
- Reproducing the content of the NOTICE file

### Compliance Requirements Flow

```mermaid
graph TD
    REDISTRIBUTE["Redistributing Intern-S1"]
    
    REDISTRIBUTE --> CHECK_NOTICE{"NOTICE file exists?"}
    REDISTRIBUTE --> INCLUDE_LICENSE["Include LICENSE file"]
    REDISTRIBUTE --> MARK_CHANGES["Mark any modifications"]
    REDISTRIBUTE --> PRESERVE_NOTICES["Preserve attribution notices"]
    
    CHECK_NOTICE -->|Yes| INCLUDE_NOTICE["Include readable copy of NOTICE"]
    CHECK_NOTICE -->|No| CONTINUE["Continue with other requirements"]
    
    INCLUDE_LICENSE --> COMPLIANT["Compliant Distribution"]
    MARK_CHANGES --> COMPLIANT
    PRESERVE_NOTICES --> COMPLIANT
    INCLUDE_NOTICE --> COMPLIANT
    CONTINUE --> COMPLIANT
    
    COMPLIANT --> PERMITTED["Distribution Permitted"]
```

Sources: [LICENSE:89-128]()

## Warranty and Liability Provisions

The Apache License 2.0 includes important disclaimers and limitations:

### Disclaimer of Warranty

Under [LICENSE:143-151](), the work is provided on an **"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND**, including:

- No warranties of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE
- Users assume all risks associated with using or redistributing the work
- Users are solely responsible for determining appropriateness of use

### Limitation of Liability

The license includes comprehensive liability limitations under [LICENSE:153-163](), stating that contributors shall not be liable for:

- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill, work stoppage, computer failure
- Any commercial damages or losses
- Even if advised of the possibility of such damages

Sources: [LICENSE:143-163]()

## Practical Implications for Users

### Commercial Usage

The Apache License 2.0 allows unrestricted commercial use of Intern-S1, including:

- Using the models in commercial applications
- Integrating into proprietary software products
- Offering services based on the models
- Creating and selling derivative products

### Integration and Modification

Users can freely:

- Modify the source code and model configurations
- Create derivative works and applications
- Integrate with other software systems
- Use in combination with differently licensed software

### Distribution Requirements

When distributing Intern-S1 or derivative works:

- Always include the [LICENSE]() file
- Preserve all copyright and attribution notices
- Clearly mark any modifications made
- Do not use InternLM trademarks without permission

Sources: [LICENSE:66-128]()

## Practical Implications for Contributors

### Contribution Licensing

Under [LICENSE:130-136](), any contribution intentionally submitted becomes subject to the Apache License 2.0 terms unless explicitly stated otherwise. This means:

- Contributions are licensed under the same Apache 2.0 terms
- No additional terms or conditions apply by default
- Separate license agreements with the Licensor can supersede these terms

### Patent Implications

Contributors grant patent licenses for their contributions, providing:

- Patent protection for users of the contributed code
- Defensive patent termination if users initiate patent litigation
- Clear patent rights for the entire work

### Liability Protection

Contributors benefit from:

- Limited liability for their contributions
- Protection from warranty obligations
- Clear terms for acceptable additional liability acceptance

Sources: [LICENSE:130-174]()

---

# Page: Assets

# Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/modelscope_logo.png](assets/modelscope_logo.png)
- [assets/title.png](assets/title.png)
- [assets/title_zh.jpg](assets/title_zh.jpg)

</details>



This document covers the visual assets used in the Intern-S1 project, including logos, images, and branding materials that support documentation and project presentation. These assets are stored in the `assets/` directory and are referenced throughout the project's documentation and README files.

For information about project licensing, see [License](#8.1). For development environment setup, see [Development Environment](#7).

## Asset Organization

The project maintains visual assets in a dedicated `assets/` directory structure to support documentation, branding, and integration with external platforms.

```mermaid
graph TD
    assets["assets/"]
    modelscope_logo["modelscope_logo.png"]
    
    assets --> modelscope_logo
    
    subgraph "Usage Context"
        readme["README files"]
        docs["Documentation"]
        integration["Platform Integration"]
    end
    
    modelscope_logo --> readme
    modelscope_logo --> docs
    modelscope_logo --> integration
```

**Asset Directory Structure**
```
assets/
├── modelscope_logo.png
```

Sources: [assets/modelscope_logo.png:1-40]()

## Available Assets

The project currently includes the following visual assets:

| Asset | File Path | Format | Purpose |
|-------|-----------|--------|---------|
| ModelScope Logo | `assets/modelscope_logo.png` | PNG | Platform branding for ModelScope integration |

### ModelScope Logo

The ModelScope logo asset supports the project's integration with the ModelScope platform, where Intern-S1 models are hosted and distributed.

**Technical Specifications:**
- **File:** `assets/modelscope_logo.png`
- **Format:** PNG with transparency support
- **Color Profile:** sRGB IEC61966-2.1
- **Compression:** Standard PNG compression with gamma correction

```mermaid
graph LR
    subgraph "Asset Properties"
        file["modelscope_logo.png"]
        format["PNG Format"]
        profile["sRGB Color Profile"]
        transparency["Alpha Channel Support"]
    end
    
    subgraph "Usage in Documentation"
        readme_zh["README_zh.md"]
        readme_en["README.md"]
        deployment_docs["Deployment Guides"]
    end
    
    subgraph "Platform Integration"
        modelscope_repo["ModelScope Repository"]
        model_cards["Model Cards"]
        badges["Platform Badges"]
    end
    
    file --> format
    file --> profile
    file --> transparency
    
    file --> readme_zh
    file --> readme_en
    file --> deployment_docs
    
    file --> modelscope_repo
    file --> model_cards
    file --> badges
```

Sources: [assets/modelscope_logo.png:1-40]()

## Asset Integration Patterns

The assets are integrated into the project's documentation ecosystem through standard markdown image referencing and platform-specific formatting.

```mermaid
flowchart TD
    subgraph "Asset Repository"
        assets_dir["assets/"]
        logo_file["modelscope_logo.png"]
    end
    
    subgraph "Documentation System"
        markdown_files["Markdown Files"]
        image_refs["Image References"]
        relative_paths["Relative Path Resolution"]
    end
    
    subgraph "Platform Distribution"
        github_render["GitHub Rendering"]
        modelscope_display["ModelScope Display"]
        cdn_delivery["CDN Delivery"]
    end
    
    assets_dir --> logo_file
    logo_file --> image_refs
    image_refs --> markdown_files
    markdown_files --> relative_paths
    
    relative_paths --> github_render
    relative_paths --> modelscope_display
    relative_paths --> cdn_delivery
```

**Common Integration Patterns:**
- Relative path references: `./assets/modelscope_logo.png`
- Markdown image syntax: `![ModelScope](./assets/modelscope_logo.png)`
- HTML img tags for size control: `<img src="./assets/modelscope_logo.png" width="100">`

Sources: [assets/modelscope_logo.png:1-40]()

## Asset Management Guidelines

### File Naming Conventions
- Use lowercase with underscores for multi-word names
- Include platform or purpose prefix where applicable
- Maintain consistent file extensions (`.png`, `.jpg`, `.svg`)

### Technical Requirements
- **PNG files:** Use for logos and graphics requiring transparency
- **Color profiles:** Maintain sRGB for web compatibility
- **Compression:** Optimize file sizes while preserving quality
- **Dimensions:** Provide appropriate resolution for intended usage

### Repository Integration
Assets are version-controlled alongside source code to ensure consistency across documentation and platform integrations. The centralized `assets/` directory provides a single source of truth for all visual materials.

Sources: [assets/modelscope_logo.png:1-40]()