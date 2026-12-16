<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 2 Model Architecture · fetched 2026-11-22 -->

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

