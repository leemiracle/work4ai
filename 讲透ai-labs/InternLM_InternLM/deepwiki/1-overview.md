<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



This document provides an introduction to the InternLM repository, which contains a family of large language models (LLMs) developed by Shanghai AI Laboratory. The repository includes the models themselves, along with code for inference, evaluation, and example applications. This overview covers the model family structure, system architecture, and available interfaces for using the models.

For installation instructions, please see [Installation](#1.3).

## InternLM Model Family

InternLM (书生·浦语 in Chinese) encompasses multiple generations of large language models with varying parameter sizes and capabilities. The family has evolved through several generations, each improving upon the previous one in terms of capabilities and performance.

```mermaid
flowchart TD
    InternLM["InternLM Family"]
    
    InternLM --> InternLM3["InternLM3 (Current)"]
    InternLM --> InternLM2_5["InternLM2.5"]
    InternLM --> InternLM2["InternLM2"]
    
    InternLM3 --> InternLM3_8B["InternLM3-8B-Instruct"]
    
    InternLM2_5 --> InternLM2_5_1_8B["InternLM2.5-1.8B"]
    InternLM2_5 --> InternLM2_5_7B["InternLM2.5-7B"]
    InternLM2_5 --> InternLM2_5_20B["InternLM2.5-20B"]
    
    InternLM2 --> InternLM2_1_8B["InternLM2-1.8B"]
    InternLM2 --> InternLM2_7B["InternLM2-7B"]
    InternLM2 --> InternLM2_20B["InternLM2-20B"]
    
    subgraph "Model Types"
        Base["Base Models<br>Foundation models pre-trained<br>on large corpus"]
        Chat["Chat Models<br>Fine-tuned for dialogue<br>with instruction following"]
        Math["Math Models<br>Specialized for<br>mathematical reasoning"]
        Reward["Reward Models<br>For reinforcement learning<br>from human feedback"]
        LongContext["Long Context Models<br>Supporting 1M tokens"]
    end
    
    InternLM2_5_7B --> Base
    InternLM2_5_7B --> Chat
    InternLM2_5_7B --> LongContext
```

Sources: [README.md:41-48](), [README.md:72-144]()

### Key Characteristics

Each generation of InternLM models has specific characteristics:

- **InternLM3**: The current generation, featuring the 8B-Instruct model with enhanced reasoning capabilities and efficient training (only 4 trillion tokens). Supports both deep thinking mode for complex reasoning and normal response mode for conversation.

- **InternLM2.5**: A transitional generation with improved performance over InternLM2, available in 1.8B, 7B, and 20B parameter sizes. Features include outstanding reasoning capability, 1M token context window support, and stronger tool use.

- **InternLM2**: The second generation, with strong capabilities in long-context processing, reasoning, and coding. Available in 1.8B, 7B, and 20B parameter sizes.

For each parameter size, multiple versions are typically available:
- **Base models**: Pre-trained foundation models
- **Chat models**: Fine-tuned for dialogue with instruction following
- **SFT models**: Models after supervised fine-tuning
- **Long-context models**: Support for processing very long inputs (up to 1M tokens)
- **Reward models**: Used for reinforcement learning from human feedback

Sources: [README.md:42-47](), [model_cards/internlm2.5_7b.md:4-16](), [model_cards/internlm2_1.8b.md:4-15]()

## System Architecture

InternLM operates within a broader ecosystem of tools for training, inference, and application deployment.

```mermaid
flowchart TB
    subgraph "InternLM Models"
        InternLM3["InternLM3"]
        InternLM2_5["InternLM2.5"]
        InternLM2["InternLM2"]
    end
    
    subgraph "Training & Fine-tuning"
        InternEvo["InternEvo<br>Pre-training"]
        XTuner["XTuner<br>Fine-tuning"]
        Swift["Swift<br>Fine-tuning"]
    end
    
    subgraph "Inference Engines"
        Transformers["Hugging Face<br>Transformers"]
        LMDeploy["LMDeploy<br>Efficient Inference"]
        SGLang["SGLang"]
        Ollama["Ollama"]
        vLLM["vLLM"]
    end
    
    subgraph "Applications"
        WebDemo["Streamlit<br>Web Demo"]
        OpenAOE["OpenAOE<br>Group Chat"]
        AgentSystem["Agent for<br>MATH Problems"]
        PAL["PAL Inference<br>Mathematical Reasoning"]
    end
    
    InternLM3 --> Transformers
    InternLM3 --> LMDeploy
    InternLM3 --> SGLang
    InternLM3 --> Ollama
    InternLM3 --> vLLM
    
    InternLM2_5 --> Transformers
    InternLM2_5 --> LMDeploy
    InternLM2_5 --> SGLang
    InternLM2_5 --> Ollama
    InternLM2_5 --> vLLM
    
    InternLM2 --> Transformers
    InternLM2 --> LMDeploy
    InternLM2 --> SGLang
    InternLM2 --> Ollama
    InternLM2 --> vLLM
    
    InternEvo --> InternLM3
    InternEvo --> InternLM2_5
    InternEvo --> InternLM2
    
    XTuner --> InternLM3
    XTuner --> InternLM2_5
    XTuner --> InternLM2
    
    Swift --> InternLM3
    Swift --> InternLM2_5
    Swift --> InternLM2
    
    Transformers --> WebDemo
    Transformers --> OpenAOE
    Transformers --> AgentSystem
    Transformers --> PAL
    
    LMDeploy --> WebDemo
    vLLM --> OpenAOE
```

Sources: [README.md:180-365]()

## Usage Interfaces

The InternLM models can be used through various interfaces and frameworks, providing flexibility for different use cases.

```mermaid
flowchart LR
    User(("User"))
    
    subgraph "Inference Frameworks"
        Transformers["Hugging Face<br>Transformers"]
        LMDeploy["LMDeploy"]
        SGLang["SGLang"]
        Ollama["Ollama"]
        vLLM["vLLM"]
    end
    
    subgraph "Interaction Modes"
        Normal["Conversation<br>Mode"]
        Thinking["Deep Thinking<br>Mode"]
    end
    
    subgraph "Application Interfaces"
        WebDemo["Web Demo"]
        API["API Server"]
        CLI["Command Line"]
        OpenAOE["OpenAOE<br>Group Chat"]
    end
    
    User --> Transformers
    User --> LMDeploy
    User --> SGLang
    User --> Ollama
    User --> vLLM
    
    Transformers --> Normal
    Transformers --> Thinking
    LMDeploy --> Normal
    LMDeploy --> Thinking
    SGLang --> Normal
    SGLang --> Thinking
    Ollama --> Normal
    Ollama --> Thinking
    vLLM --> Normal
    vLLM --> Thinking
    
    Normal --> WebDemo
    Normal --> API
    Normal --> CLI
    Normal --> OpenAOE
    
    Thinking --> WebDemo
    Thinking --> API
    Thinking --> CLI
```

Sources: [README.md:182-554]()

### Inference Frameworks

InternLM models can be used with several inference frameworks:

1. **Hugging Face Transformers**: Standard interface for transformer-based models
2. **LMDeploy**: Toolkit for compressing, deploying, and serving LLMs efficiently
3. **SGLang**: Framework for structured generation and language tasks
4. **Ollama**: Tool for running LLMs locally
5. **vLLM**: High-throughput and memory-efficient inference engine

### Interaction Modes

InternLM models support two primary interaction modes:

1. **Conversation Mode**: Standard chat interface for general-purpose interactions
2. **Deep Thinking Mode**: Specialized mode for complex reasoning tasks, particularly for mathematical problem-solving

## Model Availability

InternLM models are available on multiple platforms:

| Platform | Description |
|----------|-------------|
| Hugging Face | Standard repository for ML models |
| ModelScope | ModelScope model repository |
| OpenXLab | Shanghai AI Lab's model platform |
| Modelers | Platform for model deployment |

Sources: [README.md:72-144]()

## Performance

The InternLM models are evaluated on various benchmarks using the open-source evaluation tool [OpenCompass](https://github.com/internLM/OpenCompass/). Performance metrics cover dimensions including:

- General knowledge (CMMLU, MMLU)
- Reasoning (GPQA, DROP, HellaSwag)
- Mathematical ability (MATH, AIME)
- Coding skills (LiveCodeBench, HumanEval)
- Instruction following (IFEval)
- Long-context understanding (RULER)
- Chat experience (AlpacaEval, WildBench)

Sources: [README.md:146-171]()

## System Requirements

Minimum requirements for using InternLM models:

- Python >= 3.8
- PyTorch >= 1.12.0 (2.0.0 and above are recommended)
- Transformers >= 4.38

Additional dependencies may be required for specific inference frameworks.

Sources: [README.md:174-178]()

## License

Code and model weights in the InternLM repository are licensed under the Apache License, Version 2.0. Users should refer to the LICENSE file for complete licensing information.

Sources: [README.md:556-558](), [LICENSE:1-213]()

---

