# Page: Overview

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

# Page: Model Family

# Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)
- [model_cards/internlm2_20b.md](model_cards/internlm2_20b.md)
- [model_cards/internlm2_7b.md](model_cards/internlm2_7b.md)
- [model_cards/internlm_20b.md](model_cards/internlm_20b.md)
- [model_cards/internlm_7b.md](model_cards/internlm_7b.md)

</details>



## Overview and Purpose

This document provides a comprehensive overview of the InternLM model family - a series of large language models (LLMs) developed by Shanghai AI Laboratory. It covers the various generations, parameter sizes, and specialized variants within the InternLM ecosystem. For information about system architecture and components, see [System Architecture](#1.2).

The InternLM model family has evolved through multiple generations, with each iteration introducing significant improvements in capabilities, context length handling, and specialized functionality.

Sources: [README.md:40-47](), [README.md:72-77]()

## Model Generations Timeline

InternLM has evolved through several major generations, each bringing substantial improvements:

```mermaid
timeline
    title InternLM Model Family Evolution
    section First Generation
        2023-07-06 : InternLM-7B : Base and Chat variants
        2023-09-20 : InternLM-20B : Base and Chat variants
    section Second Generation
        2024-01-17 : InternLM2-7B & 20B : Enhanced reasoning and coding
        2024-01-31 : InternLM2-1.8B : More efficient deployment
        2024-01-23 : InternLM2-Math : Specialized math reasoning
        2024-07-19 : InternLM2-Reward : Reward models for RLHF
    section Generation 2.5
        2024-07-03 : InternLM2.5-7B : Improved reasoning and long context
        2024-08-01 : InternLM2.5-1.8B & 20B : Completed the 2.5 series
    section Third Generation
        2025-01-15 : InternLM3-8B-Instruct : Deep thinking capabilities
```

Sources: [README.md:49-65](), [README.md:73-77](). [README.md:108-121]()

## Model Family Hierarchy

The following diagram illustrates the hierarchical structure of the InternLM model family, showing the different generations, parameter sizes, and specialized variants:

```mermaid
graph TD
    subgraph "InternLM Family"
        InternLM["InternLM Project"]
        
        subgraph "InternLM (Gen 1)"
            IL1_7B["InternLM-7B"]
            IL1_7B_Chat["InternLM-7B-Chat"]
            IL1_20B["InternLM-20B"]
            IL1_20B_Chat["InternLM-20B-Chat"]
        end
        
        subgraph "InternLM2 (Gen 2)"
            subgraph "InternLM2-1.8B Series"
                IL2_1_8B["InternLM2-1.8B (Base)"]
                IL2_1_8B_Chat_SFT["InternLM2-1.8B-Chat-SFT"]
                IL2_1_8B_Chat["InternLM2-1.8B-Chat"]
                IL2_1_8B_Reward["InternLM2-1.8B-Reward"]
            end
            
            subgraph "InternLM2-7B Series"
                IL2_7B_Base["InternLM2-Base-7B"]
                IL2_7B["InternLM2-7B"]
                IL2_7B_Chat_SFT["InternLM2-7B-Chat-SFT"]
                IL2_7B_Chat["InternLM2-7B-Chat"]
                IL2_7B_Math["InternLM2-7B-Math"]
                IL2_7B_Reward["InternLM2-7B-Reward"]
            end
            
            subgraph "InternLM2-20B Series"
                IL2_20B_Base["InternLM2-Base-20B"]
                IL2_20B["InternLM2-20B"]
                IL2_20B_Chat_SFT["InternLM2-20B-Chat-SFT"]
                IL2_20B_Chat["InternLM2-20B-Chat"]
                IL2_20B_Math["InternLM2-20B-Math"]
                IL2_20B_Reward["InternLM2-20B-Reward"]
            end
        end
        
        subgraph "InternLM2.5 (Gen 2.5)"
            IL2_5_1_8B["InternLM2.5-1.8B"]
            IL2_5_1_8B_Chat["InternLM2.5-1.8B-Chat"]
            IL2_5_7B["InternLM2.5-7B"]
            IL2_5_7B_Chat["InternLM2.5-7B-Chat"]
            IL2_5_7B_Chat_1M["InternLM2.5-7B-Chat-1M"]
            IL2_5_20B["InternLM2.5-20B"]
            IL2_5_20B_Chat["InternLM2.5-20B-Chat"]
        end
        
        subgraph "InternLM3 (Gen 3)"
            IL3_8B_Instruct["InternLM3-8B-Instruct"]
        end
        
        InternLM --> IL1_7B
        InternLM --> IL1_20B
        InternLM --> IL2_1_8B
        InternLM --> IL2_7B_Base
        InternLM --> IL2_20B_Base
        InternLM --> IL2_5_1_8B
        InternLM --> IL2_5_7B
        InternLM --> IL2_5_20B
        InternLM --> IL3_8B_Instruct
        
        IL1_7B --> IL1_7B_Chat
        IL1_20B --> IL1_20B_Chat
        
        IL2_1_8B --> IL2_1_8B_Chat_SFT
        IL2_1_8B_Chat_SFT --> IL2_1_8B_Chat
        IL2_1_8B --> IL2_1_8B_Reward
        
        IL2_7B_Base --> IL2_7B
        IL2_7B_Base --> IL2_7B_Chat_SFT
        IL2_7B_Chat_SFT --> IL2_7B_Chat
        IL2_7B_Base --> IL2_7B_Math
        IL2_7B_Base --> IL2_7B_Reward
        
        IL2_20B_Base --> IL2_20B
        IL2_20B_Base --> IL2_20B_Chat_SFT
        IL2_20B_Chat_SFT --> IL2_20B_Chat
        IL2_20B_Base --> IL2_20B_Math
        IL2_20B_Base --> IL2_20B_Reward
        
        IL2_5_1_8B --> IL2_5_1_8B_Chat
        IL2_5_7B --> IL2_5_7B_Chat
        IL2_5_7B_Chat --> IL2_5_7B_Chat_1M
        IL2_5_20B --> IL2_5_20B_Chat
    end
    
    classDef base fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef chat fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef special fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class IL1_7B,IL1_20B,IL2_1_8B,IL2_7B_Base,IL2_7B,IL2_20B_Base,IL2_20B,IL2_5_1_8B,IL2_5_7B,IL2_5_20B base
    class IL1_7B_Chat,IL1_20B_Chat,IL2_1_8B_Chat,IL2_7B_Chat,IL2_20B_Chat,IL2_5_1_8B_Chat,IL2_5_7B_Chat,IL2_5_20B_Chat,IL3_8B_Instruct chat
    class IL2_7B_Math,IL2_20B_Math,IL2_1_8B_Reward,IL2_7B_Reward,IL2_20B_Reward,IL2_5_7B_Chat_1M special
```

Sources: [README.md:72-142](). [model_cards/internlm2_7b.md:5-10](), [model_cards/internlm2_20b.md:5-10](), [model_cards/internlm2_1.8b.md:5-9](), [model_cards/internlm2.5_7b.md:5-9]()

## Model Types and Training Pipeline

The InternLM models follow a specific training and fine-tuning pipeline that results in different model types for different use cases:

```mermaid
flowchart LR
    subgraph "Foundation Models"
        Base["Base Models
        (e.g., InternLM2-Base-7B)"]
    end
    
    subgraph "Enhanced Base Models"
        Enhanced["Enhanced Models
        (e.g., InternLM2-7B)"]
    end
    
    subgraph "Fine-tuned Models"
        SFT["Supervised Fine-Tuned
        (e.g., InternLM2-Chat-7B-SFT)"]
        Chat["Chat Models with RLHF
        (e.g., InternLM2-Chat-7B)"]
        Math["Specialized Math Models
        (e.g., InternLM2-Math-7B)"]
        LongContext["Long Context Models
        (e.g., InternLM2.5-7B-Chat-1M)"]
    end
    
    subgraph "Training Stages"
        Pretrain["Pretraining"]
        DomainEnhance["Domain-Enhanced
        Pretraining"]
        SFTrain["Supervised
        Fine-Tuning"]
        RLHFrain["RLHF"]
        SpecializedTrain["Specialized
        Training"]
        ContextExtend["Context
        Extension"]
    end
    
    Pretrain --> Base
    Base --> DomainEnhance
    DomainEnhance --> Enhanced
    
    Base --> SFTrain
    Enhanced --> SFTrain
    SFTrain --> SFT
    
    SFT --> RLHFrain
    RLHFrain --> Chat
    
    Base --> SpecializedTrain
    Enhanced --> SpecializedTrain
    SpecializedTrain --> Math
    
    Chat --> ContextExtend
    ContextExtend --> LongContext
    
    RewardModels["Reward Models
    (e.g., InternLM2-7B-Reward)"]
    
    Base --> RewardModels
    RewardModels --> RLHFrain
```

Sources: [README.md:95-104](), [model_cards/internlm2_7b.md:5-10](), [model_cards/internlm2_20b.md:5-10](), [README.md:108-121]()

## Model Variants and Capabilities

### Parameter Sizes

InternLM models come in different parameter sizes to accommodate various resource constraints and performance needs:

| Parameter Size | Variants | Key Characteristics |
|----------------|----------|---------------------|
| 1.8B | InternLM2-1.8B, InternLM2.5-1.8B | Efficient deployment with good performance |
| 7B | InternLM-7B, InternLM2-7B, InternLM2.5-7B | Balance of performance and efficiency |
| 8B | InternLM3-8B | Latest generation with enhanced reasoning |
| 20B | InternLM-20B, InternLM2-20B, InternLM2.5-20B | Higher performance for complex tasks |

Sources: [README.md:72-142](), [model_cards/internlm2_1.8b.md:5-15](), [model_cards/internlm2_7b.md:5-15](), [model_cards/internlm2_20b.md:5-15]()

### Model Type Descriptions

InternLM offers several model types tailored for different use cases:

| Model Type | Description | Use Cases |
|------------|-------------|-----------|
| **Base** | Foundation models with high adaptation flexibility | Fine-tuning for specific domains |
| **Enhanced Base** | Further pretrained with domain-enhanced corpus | General applications requiring good language capabilities |
| **Chat-SFT** | Models only with supervised fine-tuning | Research on alignment techniques |
| **Chat** | Fully aligned models with RLHF | User-facing conversational applications |
| **Math** | Specialized for mathematical reasoning | Mathematical problem solving |
| **Reward** | Models for reinforcement learning feedback | Training other models via RLHF |
| **Chat-1M** | Long context models supporting up to 1M tokens | Applications requiring extensive context |
| **Instruct** | Models with deep thinking capabilities | Complex reasoning tasks |

Sources: [README.md:95-104](), [model_cards/internlm2_7b.md:7-10](), [model_cards/internlm2_20b.md:7-10](), [model_cards/internlm2.5_7b.md:7-9]()

### Context Window Lengths

| Model Generation | Context Window Size | Notes |
|------------------|---------------------|-------|
| InternLM (Gen 1) | 8K tokens | Base capability |
| InternLM2 (Gen 2) | Up to 200K tokens | "Finding needle in haystack" capability |
| InternLM2.5-7B-Chat-1M | 1M tokens | Specialized long-context variant |
| InternLM3 | 8K+ tokens | Focus on deep thinking capabilities |

Sources: [model_cards/internlm_7b.md:7-8](), [model_cards/internlm2_7b.md:14](), [model_cards/internlm2.5_7b.md:14]()

## Generation Highlights

Each generation of InternLM models introduces distinct improvements and capabilities:

### InternLM (First Generation)

- **Released**: July-September 2023
- **Key Features**: 
  - 8K context window
  - Trillions of high-quality tokens for training
  - Strong knowledge base
- **Available Models**: 7B and 20B parameter variants

Sources: [model_cards/internlm_7b.md:5-9](), [model_cards/internlm_20b.md:5-13]()

### InternLM2 (Second Generation)

- **Released**: January 2024
- **Key Features**:
  - Support for ultra-long contexts up to 200K characters
  - Significant improvements in reasoning, mathematics, and coding
  - Introduction of specialized Math models and Reward models
- **Available Models**: 1.8B, 7B, and 20B parameter variants

Sources: [model_cards/internlm2_7b.md:5-15](), [model_cards/internlm2_20b.md:5-15](), [model_cards/internlm2_1.8b.md:5-15]()

### InternLM2.5 (Generation 2.5)

- **Released**: July-August 2024
- **Key Features**:
  - Outstanding reasoning capability, especially for mathematics
  - 1M context window in specialized variants
  - Stronger tool use capabilities with web information gathering
- **Available Models**: 1.8B, 7B, and 20B parameter variants

Sources: [model_cards/internlm2.5_7b.md:5-15](), [README.md:95-104]()

### InternLM3 (Third Generation)

- **Released**: January 2025
- **Key Features**:
  - Enhanced performance at reduced training cost (4 trillion high-quality tokens)
  - Deep thinking mode for complex reasoning via long chain-of-thought
  - Normal response mode for fluent interaction
- **Available Models**: 8B parameter variant with instruction tuning

Sources: [README.md:40-47](), [README.md:73-77]()

## Special Capabilities

### Deep Thinking Mode

InternLM3 introduces a special "Deep Thinking Mode" that enables the model to solve complex reasoning tasks through extended thinking:

```mermaid
sequenceDiagram
    participant User
    participant InternLM3 as "InternLM3-8B-Instruct"
    participant Thinking as "Deep Thinking Process"
    
    User->>InternLM3: Complex reasoning task
    activate InternLM3
    InternLM3->>Thinking: Activate deep thinking mode
    activate Thinking
    Note over Thinking: Deep Understanding phase
    Note over Thinking: Multi-angle Analysis
    Note over Thinking: Systematic Thinking
    Note over Thinking: Rigorous Proof
    Note over Thinking: Repeated Verification
    Thinking-->>InternLM3: Structured solution
    deactivate Thinking
    InternLM3->>User: Comprehensive answer
    deactivate InternLM3
```

Sources: [README.md:46-47](), [README.md:367-420]()

### InternLM2-Reward Models

The InternLM2-Reward series consists of specialized models for reinforcement learning from human feedback (RLHF):

| Model | Parameter Size | RewardBench Score |
|-------|----------------|-------------------|
| InternLM2-1.8B-Reward | 1.8B | 80.6 |
| InternLM2-7B-Reward | 7B | 86.6 |
| InternLM2-20B-Reward | 20B | 89.5 |

These models were trained on 2.4 million preference samples and are designed to guide the refinement of chat models through the RLHF process.

Sources: [README.md:113](), [README.md:115-119]()

## Performance Benchmarks

The InternLM models have demonstrated strong performance across various benchmark evaluations. Here's a summary of key results for the latest models:

### InternLM3-8B-Instruct Benchmarks

| Benchmark Category | Test | InternLM3-8B-Instruct | Qwen2.5-7B-Instruct | Llama3.1-8B-Instruct |
|--------------------|------|------------------------|---------------------|----------------------|
| General | CMMLU (0-shot) | **83.1** | 75.8 | 53.9 |
| | MMLU (0-shot) | 76.6 | **76.8** | 71.8 |
| Reasoning | GPQA-Diamond (0-shot) | **37.4** | 33.3 | 24.2 |
| | DROP (0-shot) | **83.1** | 80.4 | 81.6 |
| | KOR-Bench (0-shot) | **56.4** | 44.6 | 47.7 |
| Math | MATH-500 (0-shot)* | **83.0** | 72.4 | 48.4 |
| Coding | HumanEval (Pass@1) | 82.3 | **85.4** | 72.0 |
| Chat | AlpacaEval 2.0 (LC WinRate) | **51.1** | 30.3 | 25.0 |
| | MT-Bench-101 (Score 1-10) | **8.59** | 8.49 | 8.37 |

\* Evaluated with Thinking Mode

Sources: [README.md:147-167]()

### InternLM2.5-7B Benchmarks

| Benchmark | InternLM2.5-7B | LLaMA-3-8B | Yi-1.5-9B |
|-----------|----------------|------------|-----------|
| MMLU (5-shot) | **71.6** | 66.4 | 71.6 |
| CMMLU (5-shot) | **79.1** | 51.0 | 74.1 |
| MATH (4-shot) | **34.0** | 16.4 | 31.9 |
| GSM8K (4-shot) | **74.8** | 54.3 | 74.5 |
| GPQA (0-shot) | **31.3** | 31.3 | 27.8 |

Sources: [model_cards/internlm2.5_7b.md:31-41]()

## Model Availability

InternLM models are available on multiple platforms:

| Platform | Description | URL Format |
|----------|-------------|------------|
| Hugging Face | Transformers-compatible models | `https://huggingface.co/internlm/[model-name]` |
| ModelScope | Alternative model hosting | `https://modelscope.cn/models/Shanghai_AI_Laboratory/[model-name]` |
| OpenXLab | Supports both HF and original formats | `https://openxlab.org.cn/models/detail/OpenLMLab/[model-name]` |
| Modelers | Community platform (InternLM3) | `https://modelers.cn/models/Intern/[model-name]` |

Sources: [README.md:75-77](), [README.md:85-92](), [README.md:131-142]()

## Licensing

The InternLM model family is licensed under Apache-2.0 for both code and model weights.

Sources: [README.md:556-558]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



This document provides a comprehensive overview of the InternLM system architecture, explaining the core components and how they interact to support the development, training, deployment, and usage of InternLM language models. For information about specific models in the InternLM family, see [Model Family](#1.1). For installation instructions, see [Installation](#1.3).

## Model Architecture Overview

InternLM consists of a family of large language models (LLMs) with different parameter sizes and specializations. The architecture follows a transformer-based decoder-only design, similar to other modern LLMs.

```mermaid
flowchart TD
    subgraph "InternLM Model Architecture"
        Token[/"Input Tokens"/] --> Embedding["Token Embeddings"]
        Embedding --> Layers["Transformer Decoder Layers"]
        Layers --> LMHead["Language Model Head"]
        LMHead --> NextToken[/"Next Token Prediction"/]
        
        subgraph "Transformer Layer Structure"
            Input["Layer Input"] --> Attn["Self-Attention"]
            Attn --> FFN["Feed-Forward Network"]
            FFN --> Output["Layer Output"]
            
            subgraph "Self-Attention"
                AttentionInputs["Input"] --> QKV["Q/K/V Projections"]
                QKV --> Scores["Attention Scores"]
                Scores --> Weighted["Weighted Values"]
                Weighted --> AttentionOutput["Attention Output"]
            end
        end
    end
```

Sources: README.md, model_cards/internlm2.5_7b.md, model_cards/internlm2_1.8b.md

## System Component Overview

The InternLM system consists of several interconnected components that support the full lifecycle of language models from development to deployment.

```mermaid
flowchart TB
    subgraph "InternLM Ecosystem"
        Models["InternLM Models"]
        
        subgraph "Training & Fine-tuning"
            Training["InternEvo"]
            Finetune["XTuner"]
            LLamaFactory["LLaMA-Factory"]
            Swift["Swift"]
        end
        
        subgraph "Inference & Deployment"
            Transformers["Transformers"]
            LMDeploy["LMDeploy"]
            SGLang["SGLang"]
            Ollama["Ollama"]
            vLLM["vLLM"]
        end
        
        subgraph "Applications & Interfaces"
            WebDemo["Web Demo"]
            Chat["Chat Interface"]
            Agents["Agent System"]
            PAL["PAL Inference"]
            OpenAOE["OpenAOE Group Chat"]
        end
        
        subgraph "Evaluation & Testing"
            DailyTests["Daily Tests"]
            Benchmarks["OpenCompass Evaluation"]
        end
    end
    
    Models --> Training
    Models --> Finetune
    Models --> LLamaFactory
    Models --> Swift
    
    Training --> Models
    Finetune --> Models
    
    Models --> Transformers
    Models --> LMDeploy
    Models --> SGLang
    Models --> Ollama
    Models --> vLLM
    
    Transformers --> WebDemo
    Transformers --> Chat
    Transformers --> Agents
    Transformers --> PAL
    
    LMDeploy --> WebDemo
    LMDeploy --> Chat
    
    Models --> DailyTests
    Models --> Benchmarks
    
    Transformers --> OpenAOE
    vLLM --> OpenAOE
```

Sources: README.md

## Model Development Pipeline

The InternLM model development follows a comprehensive pipeline from training to deployment:

```mermaid
flowchart LR
    subgraph "Development" 
        PT["Pre-training with InternEvo"]
        FT["Fine-tuning with XTuner"]
        QA["Quality Assurance"]
    end
    
    subgraph "Evaluation"
        MT["Model Testing"]
        BE["Benchmark Evaluation with OpenCompass"]
    end
    
    subgraph "Deployment"
        MC["Model Conversion"]
        MD["Model Deployment"]
    end
    
    subgraph "Serving"
        API["API Server"]
        WEB["Web Interface"]
        CLI["Command Line"]
    end
    
    PT --> FT
    FT --> QA
    QA --> MT
    MT --> BE
    BE --> MC
    MC --> MD
    MD --> API
    MD --> WEB
    MD --> CLI
```

Sources: README.md

## Model Family Hierarchy

InternLM models are organized in a hierarchical manner, with different generations, parameter sizes, and specialized variants.

```mermaid
graph TD
    InternLM["InternLM Project"] --> InternLM2["InternLM2"]
    InternLM --> InternLM2_5["InternLM2.5"]
    InternLM --> InternLM3["InternLM3"]
    
    InternLM2 --> InternLM2_1_8B["InternLM2-1.8B"]
    InternLM2 --> InternLM2_7B["InternLM2-7B"]
    InternLM2 --> InternLM2_20B["InternLM2-20B"]
    
    InternLM2_5 --> InternLM2_5_1_8B["InternLM2.5-1.8B"]
    InternLM2_5 --> InternLM2_5_7B["InternLM2.5-7B"]
    InternLM2_5 --> InternLM2_5_20B["InternLM2.5-20B"]
    
    InternLM3 --> InternLM3_8B["InternLM3-8B-Instruct"]
    
    subgraph "Model Variants"
        InternLM2_7B --> Base_7B["Base Model"]
        InternLM2_7B --> Chat_7B["Chat Model"]
        InternLM2_7B --> Math_7B["Math Model"]
        InternLM2_7B --> Reward_7B["Reward Model"]
        
        InternLM3_8B --> Instruct_8B["Instruct Model"]
    end
```

Sources: README.md

## Inference and Usage Flow

InternLM models can be used through various interfaces and tools, as illustrated in the following flow diagram:

```mermaid
flowchart TB
    User(["User"])
    
    subgraph "Interface Options"
        HF["Hugging Face Transformers"]
        LD["LMDeploy"]
        VL["vLLM"]
        SG["SGLang"]
        OL["Ollama"]
    end
    
    subgraph "Usage Modes"
        Conv["Conversation Mode"]
        Think["Thinking Mode"]
    end
    
    subgraph "Applications"
        WD["Streamlit Web Demo"]
        AOE["OpenAOE Group Chat"]
        AS["Agent System"]
        PI["PAL Inference"]
    end
    
    User --> Interface["Interface Options"]
    Interface --> HF
    Interface --> LD
    Interface --> VL
    Interface --> SG
    Interface --> OL
    
    User --> UsageMode["Usage Modes"]
    UsageMode --> Conv
    UsageMode --> Think
    
    User --> Apps["Applications"]
    Apps --> WD
    Apps --> AOE
    Apps --> AS
    Apps --> PI
    
    HF --> Models["InternLM Models"]
    LD --> Models
    VL --> Models
    SG --> Models
    OL --> Models
    
    Conv --> Models
    Think --> Models
    
    WD --> HF
    AOE --> HF
    AS --> HF
    PI --> HF
```

Sources: README.md

## Technical Implementation Details

### Model Technical Specifications

The table below outlines the key technical specifications for different InternLM model sizes:

| Parameter | InternLM3-8B | InternLM2.5-7B | InternLM2-20B | InternLM2-1.8B |
|-----------|--------------|----------------|---------------|----------------|
| Parameters | 8 billion    | 7 billion      | 20 billion    | 1.8 billion    |
| Context Length | Regular    | Up to 1M tokens | Up to 200K tokens | Up to 200K tokens |
| Training Tokens | 4 trillion | N/A | N/A | N/A |
| Architecture | Transformer Decoder | Transformer Decoder | Transformer Decoder | Transformer Decoder |
| Attention Mechanism | Standard | Standard | Standard | Standard |
| Hardware Requirement | 16GB+ VRAM | 16GB+ VRAM | 40GB+ VRAM | 4GB+ VRAM |

Sources: README.md, model_cards/internlm2.5_7b.md, model_cards/internlm2_1.8b.md

### Primary Use Cases and Mode Support

InternLM models support different usage modes, which are optimized for different use cases:

| Model | Conversation Mode | Thinking Mode | Long Context Support | Tool Usage |
|-------|-------------------|---------------|---------------------|------------|
| InternLM3-8B-Instruct | ✓ | ✓ | Regular | ✓ |
| InternLM2.5-7B-Chat | ✓ | ✓ | Regular | ✓ |
| InternLM2.5-7B-Chat-1M | ✓ | ✓ | Up to 1M tokens | ✓ |
| InternLM2-20B-Chat | ✓ | ✓ | Up to 200K tokens | ✓ |
| InternLM2-1.8B-Chat | ✓ | ✓ | Up to 200K tokens | Limited |

Sources: README.md

## Integration Architecture

The following diagram illustrates how InternLM integrates with various tools in the broader AI ecosystem:

```mermaid
flowchart TB
    InternLM["InternLM Models"]
    
    subgraph "Training Tools"
        XTuner["XTuner"]
        LLaMAFactory["LLaMA-Factory"]
        Swift["Swift"]
        InternEvo["InternEvo"]
    end
    
    subgraph "Inference Engines"
        Transformers["Transformers"]
        LMDeploy["LMDeploy"]
        vLLM["vLLM"]
        SGLang["SGLang"]
        Ollama["Ollama"]
    end
    
    subgraph "Application Frameworks"
        Langchain["Langchain"]
        LlamaIndex["LlamaIndex"]
        OpenWebUI["open-webui"]
        LazyLLM["LazyLLM"]
    end
    
    InternLM --- XTuner
    InternLM --- LLaMAFactory
    InternLM --- Swift
    InternLM --- InternEvo
    
    InternLM --- Transformers
    InternLM --- LMDeploy
    InternLM --- vLLM
    InternLM --- SGLang
    InternLM --- Ollama
    
    Transformers --> Langchain
    LMDeploy --> Langchain
    vLLM --> Langchain
    
    Transformers --> LlamaIndex
    Ollama --> LlamaIndex
    
    Transformers --> OpenWebUI
    Ollama --> OpenWebUI
    
    Transformers --> LazyLLM
```

Sources: README.md

## User Interaction Flows

### Standard Conversation Mode Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface as Interface (Transformers/LMDeploy/vLLM/etc.)
    participant Model as InternLM Model
    participant Tokenizer
    
    User->>Interface: Send message
    Interface->>Tokenizer: Tokenize input
    Tokenizer->>Model: Forward tokenized input
    Model->>Model: Generate response tokens
    Model->>Tokenizer: Return generated tokens
    Tokenizer->>Interface: Detokenize to text
    Interface->>User: Display response
```

Sources: README.md

### Thinking Mode Flow

The Thinking Mode is a specialized feature that allows models to perform deep reasoning for complex problems:

```mermaid
sequenceDiagram
    participant User
    participant Interface as Interface
    participant Model as InternLM Model
    participant ThinkingProcess as Thinking Process
    
    User->>Interface: Send complex problem
    Interface->>Model: Forward with thinking system prompt
    Model->>ThinkingProcess: Deep Understanding
    ThinkingProcess->>ThinkingProcess: Multi-angle Analysis
    ThinkingProcess->>ThinkingProcess: Systematic Thinking
    ThinkingProcess->>ThinkingProcess: Rigorous Proof
    ThinkingProcess->>ThinkingProcess: Verification
    ThinkingProcess->>Model: Formulate detailed solution
    Model->>Interface: Return comprehensive solution
    Interface->>User: Display solution
```

Sources: README.md

## Hardware and Performance Considerations

Optimal performance of InternLM models depends on hardware specifications. The table below provides guidance on hardware requirements:

| Model | Minimum GPU VRAM | Recommended GPU VRAM | Quantization Options | Inference Library |
|-------|------------------|----------------------|----------------------|-------------------|
| InternLM3-8B | 8GB | 16GB | 4-bit, 8-bit | Transformers, LMDeploy, vLLM |
| InternLM2.5-7B | 8GB | 16GB | 4-bit, 8-bit | Transformers, LMDeploy, vLLM |
| InternLM2.5-7B-1M | 16GB | 24GB+ | 4-bit, 8-bit | LMDeploy, vLLM |
| InternLM2-20B | 20GB | 40GB+ | 4-bit, 8-bit | Transformers, LMDeploy, vLLM |
| InternLM2-1.8B | 4GB | 8GB | 4-bit, 8-bit | Transformers, LMDeploy, vLLM |

Sources: README.md

## Conclusion

The InternLM system architecture provides a comprehensive framework for developing, training, evaluating, and deploying large language models. The architecture is designed to be flexible, supporting multiple model sizes, specialized variants, and deployment options. The system components work together seamlessly to enable both standard conversation mode and deep thinking mode for complex problem-solving.

The modular design allows users to choose the most appropriate interfaces and tools based on their specific requirements, from high-performance deployment with LMDeploy to easy local setup with Ollama. The architecture also supports integration with various AI ecosystem tools, making InternLM models versatile for a wide range of applications.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [chat/lmdeploy.md](chat/lmdeploy.md)
- [chat/lmdeploy_zh_cn.md](chat/lmdeploy_zh_cn.md)
- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing and setting up InternLM models and tools. For information about the available models, see [Model Family](#1.1), and for details on the system architecture, see [System Architecture](#1.2).

## Overview

InternLM offers several installation paths depending on your intended use case. This document covers:

1. Basic requirements and core installation
2. Installation for inference and model serving
3. Installation for fine-tuning models

The diagram below illustrates the main installation paths:

```mermaid
flowchart TD
    User(["User"]) --> Purpose["Choose Installation Purpose"]
    Purpose --> Basic["Basic Usage"]
    Purpose --> Finetune["Fine-tuning"]
    Purpose --> Inference["Deployment/Serving"]
    
    Basic --> InstallBase["Install Base Requirements"]
    InstallBase --> Transformers["Use with Transformers"]
    
    Finetune --> ChooseFT["Choose Framework"]
    ChooseFT --> XTuner["XTuner"]
    ChooseFT --> InternEvo["InternEvo"]
    
    Inference --> ChooseInf["Choose Framework"]
    ChooseInf --> HF["Hugging Face"]
    ChooseInf --> LMD["LMDeploy"]
    ChooseInf --> Other["Other Frameworks"]
    Other --> vLLM["vLLM"]
    Other --> SGLang["SGLang"]
    Other --> Ollama["Ollama"]
```

Sources: [requirements.txt:1-4]()

## System Requirements

### Hardware Requirements

- **For inference with 7B models**:
  - Minimum: CUDA-capable GPU with 10GB+ VRAM
  - Recommended: NVIDIA A10 or better
  
- **For fine-tuning 7B models**:
  - With QLoRA: Single GPU with 8GB+ VRAM
  - Full fine-tuning: Multiple GPUs with 40GB+ combined VRAM

### Software Requirements

- **Operating Systems**: Linux (recommended), macOS, Windows
- **Python**: 3.8 or later (3.10 recommended)
- **CUDA**: For GPU acceleration (when applicable)

## Basic Installation

The core requirements for using InternLM models with Hugging Face Transformers:

1. Create a Python environment (recommended):

```bash
# Using conda
conda create -n internlm python=3.10
conda activate internlm

# Or using virtualenv
python -m venv internlm_env
source internlm_env/bin/activate  # On Windows: internlm_env\Scripts\activate
```

2. Install the basic dependencies:

```bash
pip install sentencepiece streamlit "transformers>=4.38"
```

3. Verify the installation by loading a model:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("internlm/internlm2-7b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("internlm/internlm2-7b", trust_remote_code=True)

# Test with a simple prompt
prompt = "Hello, I am"
inputs = tokenizer(prompt, return_tensors="pt")
outputs = model.generate(**inputs, max_length=30)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

Sources: [requirements.txt:1-4]()

## Installation for Inference and Deployment

The following diagram shows the integration between InternLM models and various inference frameworks:

```mermaid
flowchart TB
    subgraph "InternLM_Models" ["InternLM Models"]
        InternLM2["InternLM2 Models"]
        InternLM25["InternLM2.5 Models"]
        InternLM3["InternLM3 Models"]
    end
    
    subgraph "Inference_Frameworks" ["Inference Frameworks"]
        Transformers["transformers.AutoModelForCausalLM"]
        LMDeploy["lmdeploy.pipeline"]
        vLLM["vllm.LLM"]
        SGLang["sglang.Runtime"]
        Ollama["ollama.Client"]
    end
    
    subgraph "Applications" ["Applications"]
        WebUI["Streamlit Web Demo"]
        API["RESTful API Service"]
        BatchInference["Batch Inference"]
        Chat["Chat Interface"]
    end
    
    InternLM2 --> Transformers
    InternLM25 --> Transformers
    InternLM3 --> Transformers
    
    InternLM2 --> LMDeploy
    InternLM25 --> LMDeploy
    InternLM3 --> LMDeploy
    
    InternLM2 --> vLLM
    InternLM25 --> vLLM
    InternLM3 --> vLLM
    
    InternLM2 --> SGLang
    InternLM25 --> SGLang
    InternLM3 --> SGLang
    
    InternLM2 --> Ollama
    InternLM25 --> Ollama
    InternLM3 --> Ollama
    
    Transformers --> WebUI
    Transformers --> Chat
    
    LMDeploy --> API
    LMDeploy --> BatchInference
    LMDeploy --> WebUI
    
    vLLM --> API
    vLLM --> BatchInference
    
    SGLang --> API
    SGLang --> BatchInference
    
    Ollama --> Chat
    Ollama --> API
```

### Using LMDeploy

[LMDeploy](https://github.com/InternLM/lmdeploy) is an efficient toolkit designed for compressing, deploying, and serving LLM models.

1. Install LMDeploy:

```bash
pip install lmdeploy>=0.2.1
```

2. Use batch inference with a simple pipeline:

```python
from lmdeploy import pipeline
pipe = pipeline("internlm/internlm2_5-7b-chat")
response = pipe(["Hi, please introduce yourself", "Shanghai is"])
print(response)
```

3. For long text inference (extrapolating to 200K tokens):

```python
from lmdeploy import pipeline, TurbomindEngineConfig
engine_config = TurbomindEngineConfig(session_len=200000,
                                     rope_scaling_factor=2.0)
pipe = pipeline("internlm/internlm2_5-7b-chat", backend_engine=engine_config)
```

4. Deploy as a service:

```bash
# Start the API server
lmdeploy serve api_server internlm/internlm2_5-7b-chat

# In another terminal, test with the client
lmdeploy serve api_client http://0.0.0.0:23333
```

Sources: [chat/lmdeploy.md:9-59](), [chat/lmdeploy_zh_cn.md:9-59]()

## Installation for Fine-tuning

### Using XTuner

[XTuner](https://github.com/InternLM/xtuner) is a recommended toolkit for fine-tuning InternLM models. It supports fine-tuning 7B models on a single 8GB GPU using techniques like QLoRA.

1. Create a dedicated environment:

```bash
conda create --name xtuner-env python=3.10 -y
conda activate xtuner-env
```

2. Install XTuner with DeepSpeed integration for better performance:

```bash
pip install -U 'xtuner[deepspeed]>=0.1.22'
```

3. Verify the installation by listing available configs:

```bash
xtuner list-cfg -p internlm2
```

4. Test XTuner's chat functionality:

```bash
xtuner chat internlm/internlm2_5-chat-7b --prompt-template internlm2_chat
```

Sources: [finetune/README.md:12-88](), [finetune/README_zh-CN.md:11-89]()

### Using InternEvo

[InternEvo](https://github.com/InternLM/InternEvo/) is a powerful training framework that supports large-scale pre-training and fine-tuning. Installation and usage details for InternEvo will be documented in future updates.

Sources: [finetune/README.md:90-92](), [finetune/README_zh-CN.md:91-93]()

## Integration with Other Frameworks

InternLM models can be integrated with various frameworks:

| Framework | Installation | Primary Use Case |
|-----------|--------------|-----------------|
| Hugging Face | `pip install transformers>=4.38 sentencepiece` | General inference and integration |
| LMDeploy | `pip install lmdeploy>=0.2.1` | Efficient serving and deployment |
| vLLM | `pip install vllm` | High-throughput inference |
| SGLang | `pip install "sglang[all]"` | Structured generation |
| Ollama | See [Ollama website](https://ollama.com/) | Local deployment |

## Troubleshooting

### Out of Memory Errors

If you encounter CUDA out of memory errors:

1. Use quantization with LMDeploy:
   ```python
   from lmdeploy import pipeline, TurbomindEngineConfig
   engine_config = TurbomindEngineConfig(use_quant_llm=True)
   pipe = pipeline("internlm/internlm2_5-7b-chat", backend_engine=engine_config)
   ```

2. With Hugging Face, use quantization libraries like `bitsandbytes`:
   ```bash
   pip install bitsandbytes
   ```
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       "internlm/internlm2-7b",
       trust_remote_code=True,
       load_in_8bit=True  # Quantize to 8-bit
   )
   ```

### Import or Dependency Errors

1. Verify your Python version (3.8+ required, 3.10 recommended)
2. Check for package version conflicts
3. Install missing dependencies

## Verification

To verify your installation, try loading a model and generating some text using the code examples provided in each section above.

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)
- [model_cards/internlm2_20b.md](model_cards/internlm2_20b.md)
- [model_cards/internlm2_7b.md](model_cards/internlm2_7b.md)
- [model_cards/internlm_20b.md](model_cards/internlm_20b.md)
- [model_cards/internlm_7b.md](model_cards/internlm_7b.md)

</details>



This page provides a comprehensive overview of the InternLM model family, including all generations, parameter sizes, and specialized variants. It covers the technical specifications, capabilities, and performance characteristics of each model, as well as their availability across different platforms. For information about using these models in your applications, see [Usage and Interfaces](#3).

## Model Family Overview

InternLM is a series of large language models (LLMs) developed by Shanghai AI Laboratory, with multiple generations and parameter sizes optimized for different scenarios. The model family has evolved from the first generation released in 2023 to the third generation (InternLM3) in 2025, with intermediate releases (InternLM2 and InternLM2.5) adding significant improvements in various capabilities.

```mermaid
graph TD
    subgraph "InternLM Model Evolution"
        InternLM1["InternLM (2023)"]
        InternLM2["InternLM2 (2024)"]
        InternLM2_5["InternLM2.5 (2024)"]
        InternLM3["InternLM3 (2025)"]
        
        InternLM1 --> InternLM2
        InternLM2 --> InternLM2_5
        InternLM2_5 --> InternLM3
    end
    
    subgraph "Parameter Sizes"
        Size1_8B["1.8B Parameters"]
        Size7B["7B Parameters"]
        Size8B["8B Parameters"]
        Size20B["20B Parameters"]
    end
    
    subgraph "Model Types"
        Base["Base Models"]
        Chat["Chat Models"]
        Instruct["Instruct Models"]
        Math["Math Models"]
        Reward["Reward Models"]
        LongContext["Long Context Models"]
    end
    
    InternLM1 --- Size7B & Size20B
    InternLM2 --- Size1_8B & Size7B & Size20B
    InternLM2_5 --- Size1_8B & Size7B & Size20B
    InternLM3 --- Size8B
    
    InternLM1 --- Base & Chat
    InternLM2 --- Base & Chat & Math & Reward
    InternLM2_5 --- Base & Chat & LongContext
    InternLM3 --- Instruct
```

Sources: [README.md:40-42](), [README.md:71-76](), [README.md:78-106](), [README.md:108-144]()

## Model Naming Convention

InternLM models follow a consistent naming convention that indicates their generation, parameter size, and specific version:

```mermaid
graph LR
    subgraph "Model Name Structure"
        direction LR
        Generation["Generation<br>(InternLM/InternLM2/InternLM2.5/InternLM3)"]
        Modifier["Modifier<br>(optional)"]
        Size["Parameter Size<br>(1.8B/7B/8B/20B)"]
        Type["Type<br>(optional)"]
        
        Generation --> Modifier
        Modifier --> Size
        Size --> Type
    end
    
    subgraph "Examples"
        Example1["InternLM2-Base-7B"]
        Example2["InternLM2-7B"]
        Example3["InternLM2-Chat-7B"]
        Example4["InternLM2.5-7B-Chat-1M"]
        Example5["InternLM3-8B-Instruct"]
    end
    
    Example1 -.- Generation
    Example2 -.- Generation
    Example3 -.- Generation
    Example4 -.- Generation
    Example5 -.- Generation
    
    classDef example fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Example1,Example2,Example3,Example4,Example5 example;
```

- **Generation**: Indicates the model's generation (InternLM, InternLM2, InternLM2.5, InternLM3)
- **Modifier** (optional): Additional identifiers like "Base" for foundation models
- **Parameter Size**: The number of parameters (1.8B, 7B, 8B, 20B)
- **Type** (optional): The model's purpose or specialization:
  - No suffix: Enhanced base model (better than Base)
  - Chat: Fine-tuned for conversation
  - Chat-1M: Fine-tuned for conversation with 1M token context
  - SFT: Supervised fine-tuned version
  - Instruct: Instruction-following model
  - Math: Specialized for mathematical reasoning
  - Reward: Used for reinforcement learning

Sources: [README.md:71-144](), [model_cards/internlm2_7b.md:5-10](), [model_cards/internlm2_20b.md:5-10]()

## Model Taxonomy by Generation

### InternLM3 Models

The latest generation, InternLM3, is represented by the 8B-parameter instruction model designed for general-purpose usage and advanced reasoning.

| Model | Parameters | Description | Release Date |
|-------|------------|-------------|--------------|
| InternLM3-8B-Instruct | 8B | Instruction-following model with deep thinking capabilities | January 2025 |

**Key Features:**
- Trained on 4 trillion high-quality tokens (75% less training cost than similar models)
- State-of-the-art performance on reasoning and knowledge-intensive tasks
- Outperforms Llama3.1-8B and Qwen2.5-7B on many benchmarks
- Supports both "deep thinking mode" for complex reasoning and "normal response mode" for fluent interactions

Sources: [README.md:40-47](), [README.md:71-77]()

### InternLM2.5 Models

InternLM2.5 represents a mid-cycle update with significant improvements in reasoning capabilities and long-context support.

| Model | Parameters | Description | Release Date |
|-------|------------|-------------|--------------|
| InternLM2.5-1.8B | 1.8B | Base model with enhanced reasoning | August 2024 |
| InternLM2.5-1.8B-Chat | 1.8B | Chat model with better instruction following | August 2024 |
| InternLM2.5-7B | 7B | Base model with strong reasoning capabilities | July 2024 |
| InternLM2.5-7B-Chat | 7B | Chat model optimized for practical scenarios | July 2024 |
| InternLM2.5-7B-Chat-1M | 7B | Long-context version supporting 1M tokens | July 2024 |
| InternLM2.5-20B | 20B | Base model with advanced capabilities | August 2024 |
| InternLM2.5-20B-Chat | 20B | Chat model for complex scenarios | August 2024 |

**Key Features:**
- Outstanding reasoning capability, especially in mathematics
- 1M context window for the 7B-Chat-1M variant
- Enhanced tool usage for interacting with external resources
- Strong performance on benchmarks like MMLU, CMMLU, and MATH

Sources: [README.md:78-106](), [model_cards/internlm2.5_7b.md:3-16]()

### InternLM2 Models

InternLM2 represented a major advancement over the first generation, with comprehensive improvements across all capabilities.

| Model | Parameters | Description | Release Date |
|-------|------------|-------------|--------------|
| InternLM2-1.8B | 1.8B | Base model with flexible adaptation | January 2024 |
| InternLM2-Chat-1.8B-SFT | 1.8B | SFT-only version | January 2024 |
| InternLM2-Chat-1.8B | 1.8B | RLHF-tuned chat model | February 2024 |
| InternLM2-Base-7B | 7B | Foundation model for adaptation | January 2024 |
| InternLM2-7B | 7B | Enhanced base model | January 2024 |
| InternLM2-Chat-7B-SFT | 7B | SFT-only version | January 2024 |
| InternLM2-Chat-7B | 7B | RLHF-tuned chat model | January 2024 |
| InternLM2-Base-20B | 20B | Foundation model with strongest capabilities | January 2024 |
| InternLM2-20B | 20B | Enhanced base model | January 2024 |
| InternLM2-Chat-20B-SFT | 20B | SFT-only version | January 2024 |
| InternLM2-Chat-20B | 20B | RLHF-tuned chat model | January 2024 |

**Specialized Variants:**
- **InternLM2-Reward**: Reward models (1.8B, 7B, 20B) trained on 2.4M preference samples for RLHF
- **InternLM2-Math**: Models specialized for mathematical reasoning (7B, 20B)

**Key Features:**
- Support for ultra-long contexts up to 200,000 characters
- Significant improvements in reasoning, mathematics, and coding
- Leading performance among open-source models in similar parameter ranges

Sources: [README.md:108-144](), [model_cards/internlm2_7b.md:3-16](), [model_cards/internlm2_20b.md:3-16](), [model_cards/internlm2_1.8b.md:3-15]()

### InternLM (First Generation)

The original InternLM models established the foundation for the model family.

| Model | Parameters | Description | Release Date |
|-------|------------|-------------|--------------|
| InternLM-7B | 7B | Base model trained on high-quality tokens | July 2023 |
| InternLM-Chat-7B | 7B | Chat model with alignment | December 2023 |
| InternLM-20B | 20B | Deeper architecture with 60 layers | September 2023 |
| InternLM-Chat-20B | 20B | Aligned chat model with 16k context | December 2023 |

**Key Features:**
- 8k context window length for 7B models, 16k for 20B models
- Comprehensive training on trillions of tokens
- Strong performance in Chinese and English language tasks

Sources: [model_cards/internlm_7b.md:3-9](), [model_cards/internlm_20b.md:3-13]()

## Model Architecture and Training

InternLM models share a common architectural foundation based on the transformer architecture, with differences in depth, parameter count, and training objectives.

```mermaid
flowchart TD
    subgraph "InternLM Training Pipeline"
        PT["Pre-training<br>High-quality tokens"] --> CP["Continued Pre-training<br>Domain-enhanced corpus"]
        CP --> SFT["Supervised Fine-Tuning<br>Human instructions/responses"]
        SFT --> RLHF["Reinforcement Learning<br>from Human Feedback"]
    end
    
    subgraph "Model Variants"
        Base["Base Models"] --- PT
        Enhanced["Enhanced Models"] --- CP
        Chat_SFT["Chat-SFT Models"] --- SFT
        Chat["Chat Models"] --- RLHF
    end
    
    subgraph "Training Data"
        GeneralData["General Domain Data"]
        SpecializedData["Domain-Enhanced Corpus"]
        InstructionData["Instruction Data"]
        PreferenceData["Preference Data<br>(2.4M samples)"]
        
        GeneralData --> PT
        SpecializedData --> CP
        InstructionData --> SFT
        PreferenceData --> RLHF
    end
```

**Training Process:**

1. **Base Models** undergo pre-training on trillions of general-domain tokens
2. **Enhanced Models** receive additional pre-training with domain-specific data
3. **Chat-SFT Models** are fine-tuned with supervised learning on instruction-response pairs
4. **Chat Models** undergo further optimization with RLHF to align with human preferences

**Architectural Highlights:**
- InternLM3-8B: Trained on 4 trillion high-quality tokens
- InternLM2.5-7B-Chat-1M: Extended context window to 1M tokens
- InternLM2 models: Support for up to 200,000 character context windows
- InternLM-20B: 60-layer architecture vs. 32-40 layers in conventional models

Sources: [README.md:42-47](), [README.md:98-100](), [model_cards/internlm2_7b.md:12-15](), [model_cards/internlm_20b.md:7-10]()

## Model Capabilities and Performance

The InternLM models have been evaluated across multiple benchmarks, with newer generations showing significant improvements over earlier ones.

### Common Evaluation Benchmarks

| Benchmark | Description | Focus Area |
|-----------|-------------|------------|
| MMLU | Multi-task Language Understanding | General knowledge |
| CMMLU | Chinese Multi-task Language Understanding | Chinese knowledge |
| MATH | Mathematical problem solving | Mathematical reasoning |
| GSM8K | Grade School Math problems | Mathematical reasoning |
| BBH | Big Bench Hard tasks | Reasoning |
| HumanEval | Programming problem solving | Coding |
| AGIEval | AGI evaluation benchmark | General reasoning |

### Performance Comparison

Below is a comparison of selected InternLM models on key benchmarks:

| Model | MMLU | CMMLU | MATH | GSM8K | HumanEval |
|-------|------|-------|------|-------|-----------|
| InternLM3-8B-Instruct | 76.6 | 83.1 | 83.0* | - | 82.3 |
| InternLM2.5-7B-Chat | 72.8 | 78.0 | 60.1 | 86.0 | - |
| InternLM2-Chat-20B | 66.5 | - | 31.9 | 79.6 | 67.1 |
| InternLM2-Chat-7B | 63.7 | - | 23.0 | 70.7 | 59.8 |
| InternLM-Chat-7B | 52.6 | 52.0 | 5.0 | 36.2 | 15.9 |

*\* Using Thinking Mode*

Sources: [README.md:146-171](), [model_cards/internlm2_7b.md:28-41](), [model_cards/internlm2_20b.md:28-43](), [model_cards/internlm2.5_7b.md:28-56](), [model_cards/internlm_7b.md:18-36]()

## Special Capabilities

InternLM models have developed several special capabilities across generations:

### Deep Thinking Mode

InternLM3-8B-Instruct introduces a "deep thinking mode" for solving complex reasoning tasks via long chains of thought. This mode can be activated by using a specialized system prompt that guides the model through systematic thinking and rigorous reasoning processes.

```python
thinking_system_prompt = """You are an expert mathematician with extensive experience in mathematical competitions. You approach problems through systematic thinking and rigorous reasoning. When solving problems, follow these thought processes:
## Deep Understanding
...
## Multi-angle Analysis
...
## Systematic Thinking
...
## Rigorous Proof
...
## Repeated Verification
...
"""
```

Sources: [README.md:369-420]()

### Long Context Support

InternLM models have progressively improved context window support:

- InternLM (first gen): 8k context window
- InternLM2: Up to 200,000 characters
- InternLM2.5-7B-Chat-1M: 1 million token context window

The long context capabilities allow for:
- Searching for information in very lengthy documents
- Multi-document reasoning
- Extended conversation history

Sources: [README.md:14](), [model_cards/internlm2_7b.md:14](), [model_cards/internlm2.5_7b.md:14]()

### Tool Usage

InternLM2.5 models have enhanced capabilities for interacting with external tools:
- Support for gathering information from 100+ web pages
- Improved tool selection and reflection
- Better instruction following for tool utilization

Sources: [model_cards/internlm2.5_7b.md:15]()

## Model Availability

InternLM models are available from multiple sources, making them accessible through different platforms:

| Platform | Description |
|----------|-------------|
| 🤗 Hugging Face | Standard models in Transformers format |
| ModelScope | Alternative download source |
| OpenXLab | Available in both HF and original formats |
| Modelers | Alternative platform for InternLM3 models |

All models are licensed under Apache-2.0, allowing for both research and commercial use.

### Requirements

- Python >= 3.8
- PyTorch >= 1.12.0 (2.0.0+ recommended)
- Transformers >= 4.38

Sources: [README.md:71-142](), [README.md:174-178](), [README.md:556-558]()

## Model Integration with Inference Frameworks

InternLM models can be used with various inference frameworks for deployment:

```mermaid
graph TD
    subgraph "InternLM Models"
        InternLM3["InternLM3"]
        InternLM2_5["InternLM2.5"]
        InternLM2["InternLM2"]
        InternLM["InternLM"]
    end
    
    subgraph "Inference Frameworks"
        Transformers["Hugging Face<br>Transformers"]
        LMDeploy["LMDeploy"]
        vLLM["vLLM"]
        SGLang["SGLang"]
        Ollama["Ollama"]
    end
    
    InternLM3 --> Transformers & LMDeploy & vLLM & SGLang & Ollama
    InternLM2_5 --> Transformers & LMDeploy & vLLM & SGLang & Ollama
    InternLM2 --> Transformers & LMDeploy & vLLM & SGLang & Ollama
    InternLM --> Transformers & LMDeploy
    
    subgraph "Usage Examples"
        Regular["Regular Conversation"]
        Thinking["Thinking Mode"]
        LongContext["Long Context Processing"]
        ToolUse["Tool Usage"]
    end
    
    Transformers --> Regular & Thinking & LongContext & ToolUse
    LMDeploy --> Regular & Thinking & LongContext
    vLLM --> Regular & Thinking
    SGLang --> Regular & Thinking
    Ollama --> Regular & Thinking
```

Example integration with Transformers:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, trust_remote_code=True, torch_dtype=torch.float16)
```

Sources: [README.md:183-216](), [README.md:220-256](), [README.md:258-333]()

## Future Development

The InternLM family continues to evolve with regular releases of new model generations and improvements. Each generation has built upon the previous one with enhanced capabilities, larger context windows, and specialized versions for different tasks.

Based on the historical development pattern, future improvements are likely to focus on:
- Further optimization of parameter efficiency
- Enhanced reasoning capabilities
- Expanded multilingual support
- Specialized domain expertise
- Extended context handling

Sources: [README.md:49-69]()

---

# Page: InternLM3 Models

# InternLM3 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [chat/README.md](chat/README.md)
- [chat/README_zh-CN.md](chat/README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



## Purpose and Scope

This document provides technical details about the InternLM3 model series, with particular focus on the InternLM3-8B-Instruct model that has been open-sourced. For information about previous generation models, see [InternLM2.5 Models](#2.2) and [InternLM2 Models](#2.3).

## Overview

InternLM3 represents the third generation of the InternLM (书生·浦语) model family, developed by Shanghai AI Laboratory. The InternLM3-8B-Instruct model has been designed for general-purpose usage and advanced reasoning capabilities.

```mermaid
flowchart TB
    subgraph "InternLM Model Evolution"
        InternLM2["InternLM2 Series"]
        InternLM2_5["InternLM2.5 Series"]
        InternLM3["InternLM3 Series"]
        
        InternLM2 --> InternLM2_5
        InternLM2_5 --> InternLM3
        
        subgraph "InternLM3 Models"
            InternLM3_8B["InternLM3-8B-Instruct"]
        end
    end
    
    InternLM3 --- InternLM3_8B
```

Sources: [README.md:40-47](). [README.md:72-77]()

## Key Characteristics

InternLM3 has been designed with the following distinguishing features:

1. **Enhanced Performance with Reduced Training Cost**:
   - Achieves state-of-the-art performance on reasoning and knowledge-intensive tasks
   - Surpasses models like Llama3.1-8B and Qwen2.5-7B
   - Trained on only 4 trillion high-quality tokens, saving more than 75% of the training cost compared to similar-scale LLMs

2. **Dual Reasoning Modes**:
   - Deep thinking mode for complex reasoning tasks via long chain-of-thought
   - Normal response mode for fluent user interactions

```mermaid
flowchart LR
    subgraph "InternLM3-8B-Instruct"
        subgraph "Architecture"
            Params["8B Parameters"]
            Training["4T Tokens Training"]
        end
        
        subgraph "Operational Modes"
            ConvMode["Conversation Mode"]
            ThinkMode["Thinking Mode"]
        end
    end
    
    ConvMode --> Features1["Fluent Interactions"]
    ConvMode --> Features2["General Tasks"]
    
    ThinkMode --> Features3["Complex Reasoning"]
    ThinkMode --> Features4["Long Chain-of-Thought"]
    ThinkMode --> Features5["Mathematical Problem Solving"]
```

Sources: [README.md:42-47](). [README.md:368-420]()

## Performance

InternLM3 has been comprehensively evaluated using the open-source evaluation tool [OpenCompass](https://github.com/internLM/OpenCompass/). The model demonstrates strong performance across multiple domains, particularly excelling in reasoning, mathematics, and instruction-following tasks.

### Benchmark Results

| Benchmark    | Category                        | InternLM3-8B-Instruct | Qwen2.5-7B-Instruct | Llama3.1-8B-Instruct | GPT-4o-mini |
|--------------|--------------------------------|----------------------|---------------------|----------------------|-------------|
| CMMLU        | General Knowledge (0-shot)      | **83.1**             | 75.8                | 53.9                 | 66.0        |
| MMLU         | General Knowledge (0-shot)      | 76.6                 | **76.8**            | 71.8                 | 82.7        |
| GPQA-Diamond | Scientific Reasoning (0-shot)   | **37.4**             | 33.3                | 24.2                 | 42.9        |
| DROP         | Reading Comprehension (0-shot)  | **83.1**             | 80.4                | 81.6                 | 85.2        |
| MATH-500     | Mathematical Reasoning (0-shot) | **83.0***            | 72.4                | 48.4                 | 74.0        |
| HumanEval    | Coding (Pass@1)                 | 82.3                 | **85.4**            | 72.0                 | 86.6        |
| MT-Bench-101 | Chat Quality (Score 1-10)       | **8.59**             | 8.49                | 8.37                 | 8.87        |

\* Evaluated using Thinking Mode

Sources: [README.md:148-171]()

## Model Variants

Currently, the InternLM3 series includes only the InternLM3-8B-Instruct model, which is available through multiple repositories:

| Model                   | Transformers | ModelScope | Modelers |
|-------------------------|--------------|------------|----------|
| InternLM3-8B-Instruct   | [🤗 internlm3-8b-instruct](https://huggingface.co/internlm/internlm3-8b-instruct) | [internlm3-8b-instruct](https://www.modelscope.cn/models/Shanghai_AI_Laboratory/internlm3-8b-instruct/summary) | [internlm3-8b-instruct](https://modelers.cn/models/Intern/internlm3-8b-instruct) |

Sources: [README.md:76-77]()

## Usage Modes

InternLM3 supports two primary modes of operation that can be selected based on the intended use case:

### Conversation Mode

The standard mode for general-purpose interactions, providing balanced responses for most use cases. This mode is optimized for fluent dialogues and typical user queries.

### Thinking Mode

A specialized mode for complex reasoning tasks, particularly for mathematical and scientific problem-solving. The Thinking Mode employs a systematic approach to break down problems and provide detailed step-by-step solutions.

```mermaid
flowchart TB
    User([User])
    
    subgraph "InternLM3-8B-Instruct"
        subgraph "Mode Selection"
            ConvMode["Conversation Mode"]
            ThinkMode["Thinking Mode"]
        end
        
        subgraph "Processing"
            Tokenizer["Tokenization"]
            Generation["Text Generation"]
            Formatting["Response Formatting"]
        end
    end
    
    User -->|"Regular Query"| ConvMode
    User -->|"Complex Reasoning Task"| ThinkMode
    
    ConvMode --> Tokenizer
    ThinkMode --> Tokenizer
    
    Tokenizer --> Generation
    Generation --> Formatting
    Formatting --> Response["Model Response"]
    
    Response --> User
```

The Thinking Mode is particularly useful for mathematical problem-solving, where it follows these systematic steps:
1. Deep Understanding - thoroughly analyzing the problem
2. Multi-angle Analysis - exploring different approaches
3. Systematic Thinking - breaking complex problems into manageable steps
4. Rigorous Proof - providing detailed justifications
5. Repeated Verification - checking the solution

Sources: [README.md:182-366](). [README.md:368-420]()

## Integration Methods

InternLM3 can be integrated into applications using multiple inference engines:

```mermaid
flowchart LR
    Model["InternLM3-8B-Instruct"]
    
    subgraph "Inference Engines"
        Transformers["Hugging Face Transformers"]
        LMDeploy["LMDeploy"]
        SGLang["SGLang"]
        Ollama["Ollama"]
        vLLM["vLLM"]
    end
    
    Model --> Transformers
    Model --> LMDeploy
    Model --> SGLang
    Model --> Ollama
    Model --> vLLM
    
    Transformers --> Applications1["Web Interfaces"]
    Transformers --> Applications2["Python Applications"]
    LMDeploy --> Applications3["API Server"]
    LMDeploy --> Applications4["Batch Inference"]
    SGLang --> Applications5["OpenAI Compatible API"]
    Ollama --> Applications6["CLI Applications"]
    vLLM --> Applications7["High-throughput Serving"]
```

Sources: [README.md:184-215](). [README.md:219-254](). [README.md:258-288](). [README.md:292-332]()

### Transformers Integration

The standard way to use InternLM3 is through the Hugging Face Transformers library:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, trust_remote_code=True, torch_dtype=torch.float16)
model = model.eval()

# For conversation mode
system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"},
]

tokenized_chat = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_tensors="pt")
generated_ids = model.generate(tokenized_chat, max_new_tokens=1024, temperature=1, repetition_penalty=1.005, top_k=40, top_p=0.8)
```

Sources: [README.md:187-215](). [chat/README.md:11-38]()

### LMDeploy Integration

For optimized inference and serving, LMDeploy provides a streamlined workflow:

```python
import lmdeploy
model_dir = "internlm/internlm3-8b-instruct"
pipe = lmdeploy.pipeline(model_dir)
response = pipe("Please tell me five scenic spots in Shanghai")
```

LMDeploy can also be used to launch an OpenAI-compatible API server:

```bash
lmdeploy serve api_server internlm/internlm3-8b-instruct --model-name internlm3-8b-instruct --server-port 23333
```

Sources: [README.md:219-255]()

### Other Integrations

The model can also be used with:

- **SGLang**: For flexible and efficient inference
- **Ollama**: For simplified local deployment
- **vLLM**: For high-throughput serving

Each integration method has its own advantages and is suitable for different use cases.

Sources: [README.md:257-366]()

## System Requirements

To use InternLM3-8B-Instruct, the following requirements apply:

- Python >= 3.8
- PyTorch >= 1.12.0 (2.0.0 and above are recommended)
- Transformers >= 4.38
- ~16GB of GPU VRAM for FP16 inference
- ~8GB of GPU VRAM when using 4-bit quantization

For resource-constrained environments, 4-bit or 8-bit quantization can be used through bitsandbytes:

```python
# 8-bit quantization
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True, load_in_8bit=True)

# 4-bit quantization
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True, load_in_4bit=True)
```

Sources: [README.md:175-178](). [README.md:194-199]()

## Limitations

Although efforts have been made to ensure the safety of the model during training, it may still produce unexpected outputs due to its size and probabilistic generation. Generated responses might sometimes contain biases, discrimination, or other harmful content. Users should exercise caution when deploying the model and should not propagate problematic content.

Sources: [README.md:171-172]()

---

# Page: InternLM2.5 Models

# InternLM2.5 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)
- [model_cards/internlm2_20b.md](model_cards/internlm2_20b.md)
- [model_cards/internlm2_7b.md](model_cards/internlm2_7b.md)
- [model_cards/internlm_20b.md](model_cards/internlm_20b.md)
- [model_cards/internlm_7b.md](model_cards/internlm_7b.md)

</details>



This document provides a comprehensive technical overview of the InternLM2.5 model series, including its variants, capabilities, and performance characteristics. For information about other model generations in the InternLM family, see [InternLM3 Models](#2.1) or [InternLM2 Models](#2.3).

## Model Overview

InternLM2.5 represents the 2.5th generation of the InternLM series, released by Shanghai AI Laboratory between July and August 2024. It includes models in three parameter sizes (1.8B, 7B, and 20B) with variants optimized for different use cases. The InternLM2.5 series builds upon the foundation of InternLM2 with enhanced capabilities in reasoning, long context processing, and tool utilization.

```mermaid
graph TD
    subgraph "InternLM2.5 Model Family"
        InternLM2_5["InternLM2.5"]
        
        InternLM2_5 --> Size_1_8B["InternLM2.5-1.8B"]
        InternLM2_5 --> Size_7B["InternLM2.5-7B"]
        InternLM2_5 --> Size_20B["InternLM2.5-20B"]
        
        Size_1_8B --> Base_1_8B["Base Model\nGeneral-purpose foundation model"]
        Size_1_8B --> Chat_1_8B["Chat Model\nSFT + RLHF optimized"]
        
        Size_7B --> Base_7B["Base Model\nGeneral-purpose foundation model"]
        Size_7B --> Chat_7B["Chat Model\nSFT + RLHF optimized"]
        Size_7B --> Chat_7B_1M["Chat-1M Model\nSupports 1M token context window"]
        
        Size_20B --> Base_20B["Base Model\nGeneral-purpose foundation model"]
        Size_20B --> Chat_20B["Chat Model\nSFT + RLHF optimized"]
    end
```

Sources: [README.md:79-101](). [model_cards/internlm2.5_7b.md:1-9]()

## Model Variants and Capabilities

### Available Models

The following table summarizes all available InternLM2.5 models with their release dates and repository links:

| Model | Release Date | HuggingFace | ModelScope | OpenXLab (HF) | OpenXLab (Original) |
|-------|-------------|-------------|------------|---------------|---------------------|
| **InternLM2.5-1.8B** | 2024-08-05 | [internlm2_5-1_8b](https://huggingface.co/internlm/internlm2_5-1_8b) | [internlm2_5-1_8b](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-1_8b/summary) | Available | Available |
| **InternLM2.5-1.8B-Chat** | 2024-08-05 | [internlm2_5-1_8b-chat](https://huggingface.co/internlm/internlm2_5-1_8b-chat) | [internlm2_5-1_8b-chat](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/summary) | Available | Available |
| **InternLM2.5-7B** | 2024-07-03 | [internlm2_5-7b](https://huggingface.co/internlm/internlm2_5-7b) | [internlm2_5-7b](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-7b/summary) | Available | Available |
| **InternLM2.5-7B-Chat** | 2024-07-03 | [internlm2_5-7b-chat](https://huggingface.co/internlm/internlm2_5-7b-chat) | [internlm2_5-7b-chat](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-7b-chat/summary) | Available | Available |
| **InternLM2.5-7B-Chat-1M** | 2024-07-03 | [internlm2_5-7b-chat-1m](https://huggingface.co/internlm/internlm2_5-7b-chat-1m) | [internlm2_5-7b-chat-1m](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-7b-chat-1m/summary) | Available | Available |
| **InternLM2.5-20B** | 2024-08-05 | [internlm2_5-20b](https://huggingface.co/internlm/internlm2_5-20b) | [internlm2_5-20b](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-20b/summary) | Available | Available |
| **InternLM2.5-20B-Chat** | 2024-08-05 | [internlm2_5-20b-chat](https://huggingface.co/internlm/internlm2_5-20b-chat) | [internlm2_5-20b-chat](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm2_5-20b-chat/summary) | Available | Available |

Sources: [README.md:84-92](), [README_zh-CN.md:84-92]()

### Model Types

Each parameter size offers specific variants optimized for different use cases:

1. **Base Models (InternLM2.5-{size})**: 
   - Foundation models pretrained on general domain data and domain-enhanced corpus
   - Provide state-of-the-art performance in evaluations
   - Recommended as the starting point for most applications

2. **Chat Models (InternLM2.5-{size}-Chat)**:
   - Built on top of the base models with supervised fine-tuning (SFT) and online reinforcement learning from human feedback (RLHF)
   - Optimized for instruction following, conversational interactions, and function calling
   - Recommended for downstream applications requiring direct user interaction

3. **Long Context Model (InternLM2.5-7B-Chat-1M)**:
   - Available only for the 7B parameter size
   - Supports 1 million token context windows
   - Maintains performance comparable to the standard chat model

Sources: [README.md:96-100](), [README_zh-CN.md:96-100](), [model_cards/internlm2.5_7b.md:5-9]()

### Key Capabilities

InternLM2.5 models offer several advanced capabilities that distinguish them from previous generations and competing models:

```mermaid
graph TD
    subgraph "InternLM2.5 Key Capabilities"
        Reasoning["Strong Reasoning\nState-of-the-art performance on\nmathematical reasoning tasks"]
        LongContext["Long Context Processing\nUp to 1M tokens\nExcellent 'needle in haystack' retrieval"]
        ToolUse["Enhanced Tool Use\nBetter instruction following\nTool selection and reflection\nMulti-page information gathering"]
    end
```

1. **Outstanding reasoning capability**: The models demonstrate state-of-the-art performance on mathematical reasoning tasks, surpassing models like Llama3 and Gemma2-9B on benchmarks such as MATH, GSM8K, and GPQA.

2. **1M Context window**: The 7B-Chat-1M variant supports a context window of up to 1 million tokens, enabling it to process extremely long documents and maintain context over extended conversations. It performs nearly perfectly on "needle in the haystack" tasks and shows leading performance on long-context benchmarks.

3. **Stronger tool utilization**: The models exhibit improved capabilities in following instructions for tool use, selecting appropriate tools, and reflecting on tool outcomes. They can gather information from more than 100 web pages, making them particularly effective for agent-based applications.

Sources: [model_cards/internlm2.5_7b.md:11-15]()

## Performance Evaluation

InternLM2.5 models have been extensively evaluated using the OpenCompass benchmark framework, demonstrating competitive or superior performance compared to models of similar parameter counts.

### Base Model Performance

| Benchmark     | InternLM2.5-7B | LLaMA-3-8B | Yi-1.5-9B |
|---------------|----------------|------------|-----------|
| MMLU (5-shot) | **71.6**       | 66.4       | 71.6      |
| CMMLU (5-shot)| **79.1**       | 51.0       | 74.1      |
| BBH (3-shot)  | 70.1           | 59.7       | 71.1      |
| MATH (4-shot) | **34.0**       | 16.4       | 31.9      |
| GSM8K (4-shot)| **74.8**       | 54.3       | 74.5      |
| GPQA (0-shot) | **31.3**       | 31.3       | 27.8      |

### Chat Model Performance

| Benchmark          | InternLM2.5-7B-Chat | Llama3-8B-Instruct | Gemma2-9B-IT | Yi-1.5-9B-Chat | GLM-4-9B-Chat | Qwen2-7B-Instruct |
|--------------------|--------------------|-------------------|--------------|----------------|---------------|-------------------|
| MMLU (5-shot)      | **72.8**           | 68.4              | 70.9         | 71.0           | 71.4          | 70.8              |
| CMMLU (5-shot)     | 78.0               | 53.3              | 60.3         | 74.5           | 74.5          | 80.9              |
| BBH (3-shot CoT)   | **71.6**           | 54.4              | 68.2         | 69.6           | 69.6          | 65.0              |
| MATH (0-shot CoT)  | **60.1**           | 27.9              | 46.9         | 51.1           | 51.1          | 48.6              |
| GSM8K (0-shot CoT) | 86.0               | 72.9              | 88.9         | 80.1           | 85.3          | 82.9              |
| GPQA (0-shot)      | **38.4**           | 26.1              | 33.8         | 37.9           | 36.9          | 38.4              |

Note: Bold values indicate the best performance in each row among the compared models.

Sources: [model_cards/internlm2.5_7b.md:29-56]()

## Integration and Usage

InternLM2.5 models can be used with various inference frameworks. The following diagram illustrates the main integration options:

```mermaid
graph TD
    subgraph "InternLM2.5 Integration Ecosystem"
        InternLM2_5["InternLM2.5 Models"]
        
        InternLM2_5 --> Transformers["HuggingFace Transformers\nStandard Python interface"]
        InternLM2_5 --> LMDeploy["LMDeploy\nOptimized inference toolkit"]
        InternLM2_5 --> VLLM["vLLM\nHigh-throughput inference"]
        InternLM2_5 --> SGLang["SGLang\nStructured generation"]
        InternLM2_5 --> Ollama["Ollama\nLocal deployment"]
        
        Transformers --> Applications["Applications"]
        LMDeploy --> Applications
        VLLM --> Applications
        SGLang --> Applications
        Ollama --> Applications
    end
```

### Example: Using with Transformers

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# Load tokenizer and model
model_dir = "internlm/internlm2_5-7b-chat"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir, 
    trust_remote_code=True, 
    torch_dtype=torch.float16
)

# Prepare conversation
messages = [
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"},
]

# Generate response
tokenized_chat = tokenizer.apply_chat_template(
    messages, 
    tokenize=True, 
    add_generation_prompt=True, 
    return_tensors="pt"
)
generated_ids = model.generate(
    tokenized_chat, 
    max_new_tokens=1024, 
    temperature=1, 
    repetition_penalty=1.005, 
    top_k=40, 
    top_p=0.8
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(tokenized_chat, generated_ids)
]
response = tokenizer.batch_decode(generated_ids)[0]
print(response)
```

Sources: [README.md:187-216]()

### Example: Using with LMDeploy

LMDeploy is a toolkit for compressing, deploying, and serving large language models with optimized inference.

```python
import lmdeploy
model_dir = "internlm/internlm2_5-7b-chat"
pipe = lmdeploy.pipeline(model_dir)
response = pipe("Please tell me five scenic spots in Shanghai")
print(response)
```

You can also launch an OpenAI-compatible server with LMDeploy:

```bash
lmdeploy serve api_server internlm/internlm2_5-7b-chat --model-name internlm2_5-7b-chat --server-port 23333
```

Sources: [README.md:220-241]()

### Example: Using with vLLM

vLLM provides high-throughput and memory-efficient inference for LLMs.

```python
from vllm import LLM, SamplingParams

llm = LLM(model="internlm/internlm2_5-7b-chat")
sampling_params = SamplingParams(
    temperature=1, 
    repetition_penalty=1.005, 
    top_k=40, 
    top_p=0.8
)

prompts = [
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]

outputs = llm.chat(
    prompts,
    sampling_params=sampling_params,
    use_tqdm=False
)
print(outputs)
```

Sources: [README.md:336-365]()

## System Requirements

To use InternLM2.5 models, the following minimum requirements apply:

- Python >= 3.8
- PyTorch >= 1.12.0 (2.0.0 and above are recommended)
- Transformers >= 4.38

Sources: [README.md:175-178](), [README_zh-CN.md:175-178]()

## Limitations

Despite the advanced capabilities of InternLM2.5 models, users should be aware of certain limitations:

- The models may produce unexpected outputs due to their size and the probabilistic nature of language generation.
- Generated responses may contain biases, discrimination, or other harmful content in some contexts.
- Users are advised not to propagate such content and the project does not take responsibility for consequences resulting from the dissemination of harmful information.

Sources: [README.md:102-102](), [README_zh-CN.md:102-102]()

## License

InternLM2.5 models are released under the Apache-2.0 license.

Sources: [README.md:558-558]()

---

# Page: InternLM2 Models

# InternLM2 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)
- [model_cards/internlm2_20b.md](model_cards/internlm2_20b.md)
- [model_cards/internlm2_7b.md](model_cards/internlm2_7b.md)
- [model_cards/internlm_20b.md](model_cards/internlm_20b.md)
- [model_cards/internlm_7b.md](model_cards/internlm_7b.md)

</details>



This document provides detailed information about the InternLM2 model series, the second generation of the InternLM family of large language models. It covers the model variants, technical specifications, capabilities, and availability of InternLM2 models. For information about InternLM2.5 models, see [InternLM2.5 Models](#2.2), and for information about InternLM3 models, see [InternLM3 Models](#2.1).

## Model Overview

InternLM2 represents the second generation of the InternLM model family, offering significant improvements over the first generation in reasoning, mathematics, and coding capabilities. The InternLM2 series includes models of different parameter sizes (1.8B, 7B, and 20B) and variants optimized for different use cases.

### Key Technical Features

- **Ultra-long context support**: Effectively handles contexts up to 200,000 characters
- **Enhanced reasoning capabilities**: Significant improvements in various reasoning tasks
- **Comprehensive performance**: Strong abilities across mathematics, coding, and general knowledge tasks
- **Flexible adaptation**: Base models provide starting points for downstream applications

## Model Variants and Architecture

InternLM2 is available in multiple variants across three parameter sizes, each designed for specific use cases and deployment scenarios.

```mermaid
graph TD
    subgraph "InternLM2 Model Family"
        InternLM2["InternLM2"]
        
        subgraph "Parameter Sizes"
            Size1["1.8B Parameters"]
            Size2["7B Parameters"]
            Size3["20B Parameters"]
        end
        
        InternLM2 --> Size1
        InternLM2 --> Size2
        InternLM2 --> Size3
        
        subgraph "Model Types"
            Base["Base Models"]
            SFT["Chat-SFT Models"]
            Chat["Chat Models"]
            Math["Math Models"]
            Reward["Reward Models"]
        end
        
        Size1 --> Base1["InternLM2-1.8B"]
        Size1 --> SFT1["InternLM2-Chat-1.8B-SFT"]
        Size1 --> Chat1["InternLM2-Chat-1.8B"]
        Size1 --> Reward1["InternLM2-1.8B-Reward"]
        
        Size2 --> Base2["InternLM2-Base-7B"]
        Size2 --> Base2a["InternLM2-7B"]
        Size2 --> SFT2["InternLM2-Chat-7B-SFT"]
        Size2 --> Chat2["InternLM2-Chat-7B"]
        Size2 --> Math2["InternLM2-Math-7B"]
        Size2 --> Reward2["InternLM2-7B-Reward"]
        
        Size3 --> Base3["InternLM2-Base-20B"]
        Size3 --> Base3a["InternLM2-20B"]
        Size3 --> SFT3["InternLM2-Chat-20B-SFT"]
        Size3 --> Chat3["InternLM2-Chat-20B"]
        Size3 --> Math3["InternLM2-Math-20B"]
        Size3 --> Reward3["InternLM2-20B-Reward"]
        
        classDef recommended fill:#f9f9f9,stroke:#333,stroke-width:2px;
        class Chat1,Chat2,Chat3,Base2a,Base3a recommended;
    end
```

Sources: [README.md:123-142]()(README.md:123-142), [model_cards/internlm2_7b.md:5-10]()(model_cards/internlm2_7b.md:5-10), [model_cards/internlm2_20b.md:5-10]()(model_cards/internlm2_20b.md:5-10), [model_cards/internlm2_1.8b.md:5-9]()(model_cards/internlm2_1.8b.md:5-9)

### Model Variants Explained

1. **Base Models**:
   - **InternLM2-Base-(1.8B/7B/20B)**: Foundation models with high-quality pretraining and adaptation flexibility
   - **InternLM2-(7B/20B)**: Further pretrained with general domain and domain-enhanced corpus for improved performance

2. **Chat Models**:
   - **InternLM2-Chat-(1.8B/7B/20B)-SFT**: Intermediate models after supervised fine-tuning (SFT)
   - **InternLM2-Chat-(1.8B/7B/20B)**: Final chat models aligned through online RLHF, optimized for instruction following and conversational interactions

3. **Specialized Models**:
   - **InternLM2-Math-(7B/20B)**: Models specifically optimized for mathematical reasoning tasks
   - **InternLM2-(1.8B/7B/20B)-Reward**: Reward models trained on preference samples, used in the RLHF process

```mermaid
flowchart TD
    subgraph "Training & Fine-tuning Pipeline"
        Base["Base Model\nInternLM2-Base"]
        DomPre["Domain-Enhanced\nPretraining"]
        SFT["Supervised\nFine-tuning"]
        RLHF["Reinforcement Learning\nfrom Human Feedback"]
        
        Base --> DomPre
        DomPre --> Gen["General Purpose\nInternLM2"]
        Base --> SFT
        SFT --> ChatSFT["Chat-SFT Model\nInternLM2-Chat-SFT"]
        ChatSFT --> RLHF
        
        Reward["Reward Model\nInternLM2-Reward"]
        RLHF --> ChatFinal["Final Chat Model\nInternLM2-Chat"]
        
        Reward --> RLHF
    end
```

Sources: [README.md:113-119]()(README.md:113-119), [model_cards/internlm2_7b.md:7-10]()(model_cards/internlm2_7b.md:7-10), [model_cards/internlm2_20b.md:7-10]()(model_cards/internlm2_20b.md:7-10)

## Technical Specifications

### Model Architectures

The InternLM2 models are built with different parameter sizes to accommodate various computational requirements and use cases:

| Model Variant | Parameters | Recommended Use Cases |
|---------------|------------|----------------------|
| InternLM2-1.8B | 1.8 billion | Resource-constrained environments, edge devices, affordable deployment |
| InternLM2-7B | 7 billion | Research, general applications, balanced performance and resource usage |
| InternLM2-20B | 20 billion | High-performance applications requiring advanced reasoning and capabilities |

Each model size represents a different trade-off between computational requirements and model capabilities, with larger models generally offering better performance but requiring more computational resources.

Sources: [README.md:128-142]()(README.md:128-142), [model_cards/internlm2_1.8b.md:5-15]()(model_cards/internlm2_1.8b.md:5-15)

### Context Window

A distinctive feature of InternLM2 models is their ultra-long context window capability:

- Supports context lengths of up to 200,000 characters
- Nearly perfect performance on "finding a needle in a haystack" tests with long inputs
- Leading performance among open-source models on long-text benchmarks like LongBench and L-Eval

This long context window enables the model to process and reason over much larger documents and conversations than most comparable models.

Sources: [model_cards/internlm2_7b.md:14-15]()(model_cards/internlm2_7b.md:14-15), [model_cards/internlm2_20b.md:14-15]()(model_cards/internlm2_20b.md:14-15), [model_cards/internlm2_1.8b.md:13-14]()(model_cards/internlm2_1.8b.md:13-14)

## Performance and Capabilities

### Benchmark Results

InternLM2 models have been extensively evaluated using the OpenCompass evaluation framework across various benchmarks that test different capabilities:

#### InternLM2-1.8B Performance

| Dataset | InternLM2-1.8B | InternLM2-Chat-1.8B-SFT | InternLM2-Chat-1.8B |
|---------|----------------|--------------------------|---------------------|
| MMLU    | 46.9           | 47.1                     | 44.1                |
| AGIEval | 33.4           | 38.8                     | 34.6                |
| BBH     | 37.5           | 35.2                     | 34.3                |
| GSM8K   | 31.2           | 39.7                     | 34.3                |
| MATH    | 5.6            | 11.8                     | 10.7                |
| HumanEval | 25.0         | 32.9                     | 29.3                |
| MBPP    | 22.2           | 23.2                     | 27.0                |

#### InternLM2-7B and InternLM2-20B Performance

| Dataset | InternLM2-7B | InternLM2-Chat-7B | InternLM2-20B | InternLM2-Chat-20B | ChatGPT | GPT-4 |
|---------|--------------|-------------------|---------------|-------------------|---------|-------|
| MMLU    | 65.8         | 63.7              | 67.7          | 66.5              | 69.1    | 83.0  |
| AGIEval | 49.9         | 47.2              | 53.0          | 50.3              | 39.9    | 55.1  |
| BBH     | 65.0         | 61.2              | 72.1          | 68.3              | 70.1    | 86.7  |
| GSM8K   | 70.8         | 70.7              | 76.1          | 79.6              | 78.2    | 91.4  |
| MATH    | 20.2         | 23.0              | 25.5          | 31.9              | 28.0    | 45.8  |
| HumanEval | 43.3       | 59.8              | 48.8          | 67.1              | 73.2    | 74.4  |
| MBPP    | 51.8         | 51.4              | 63.0          | 65.8              | 78.9    | 79.0  |

These benchmark results show that InternLM2 models perform strongly across various domains, with the 20B models approaching or exceeding the performance of ChatGPT on several benchmarks.

Sources: [model_cards/internlm2_7b.md:30-40]()(model_cards/internlm2_7b.md:30-40), [model_cards/internlm2_20b.md:30-40]()(model_cards/internlm2_20b.md:30-40), [model_cards/internlm2_1.8b.md:26-37]()(model_cards/internlm2_1.8b.md:26-37)

### InternLM2-Reward Models

The InternLM2-Reward series consists of reward models trained on 2.4 million preference samples, available in 1.8B, 7B, and 20B sizes:

| Model | RewardBench Score |
|-------|-------------------|
| InternLM2-1.8B-Reward | 80.6 |
| InternLM2-7B-Reward | 86.6 |
| InternLM2-20B-Reward | 89.5 |

These models were applied in the PPO training process of the chat models to improve their alignment with human preferences.

Sources: [README.md:113-119]()(README.md:113-119)

## Model Availability

### Download Sources

InternLM2 models are available from multiple sources in different formats:

#### Hugging Face Transformers Format

| Model | Hugging Face Link |
|-------|------------------|
| InternLM2-1.8B | internlm/internlm2-1_8b |
| InternLM2-Chat-1.8B-SFT | internlm/internlm2-chat-1_8b-sft |
| InternLM2-Chat-1.8B | internlm/internlm2-chat-1_8b |
| InternLM2-Base-7B | internlm/internlm2-base-7b |
| InternLM2-7B | internlm/internlm2-7b |
| InternLM2-Chat-7B-SFT | internlm/internlm2-chat-7b-sft |
| InternLM2-Chat-7B | internlm/internlm2-chat-7b |
| InternLM2-Base-20B | internlm/internlm2-base-20b |
| InternLM2-20B | internlm/internlm2-20b |
| InternLM2-Chat-20B-SFT | internlm/internlm2-chat-20b-sft |
| InternLM2-Chat-20B | internlm/internlm2-chat-20b |
| InternLM2-1.8B-Reward | internlm/internlm2-1_8b-reward |
| InternLM2-7B-Reward | internlm/internlm2-7b-reward |
| InternLM2-20B-Reward | internlm/internlm2-20b-reward |

The models are also available on ModelScope and OpenXLab platforms in both Hugging Face format and original InternEvo format.

Sources: [README.md:132-142]()(README.md:132-142), [model_cards/internlm2_7b.md:19-24]()(model_cards/internlm2_7b.md:19-24), [model_cards/internlm2_20b.md:19-24]()(model_cards/internlm2_20b.md:19-24), [model_cards/internlm2_1.8b.md:18-22]()(model_cards/internlm2_1.8b.md:18-22), [README.md:117-119]()(README.md:117-119)

### Format Information

The models are available in two primary formats:

1. **HF Format**: Used by Hugging Face in the transformers library
2. **Origin Format**: The native format adopted by the InternLM team in the InternEvo framework

The HF format is more widely compatible with popular inference frameworks, while the Origin format may be preferred for users working directly with the InternEvo framework.

Sources: [model_cards/internlm2_7b.md:26]()(model_cards/internlm2_7b.md:26), [model_cards/internlm2_20b.md:26]()(model_cards/internlm2_20b.md:26)

## Usage Recommendations

### Recommended Models by Use Case

Based on the model descriptions and performance benchmarks, here are the recommended models for different use cases:

| Use Case | Recommended Model | Alternatives |
|----------|-------------------|-------------|
| General-purpose applications | InternLM2-7B or InternLM2-20B | InternLM2-1.8B (for resource constraints) |
| Conversational AI/Chatbots | InternLM2-Chat-7B or InternLM2-Chat-20B | InternLM2-Chat-1.8B (for resource constraints) |
| Mathematical reasoning | InternLM2-Math-7B or InternLM2-Math-20B | - |
| Research on alignment | InternLM2-Chat-7B-SFT or InternLM2-Chat-20B-SFT | InternLM2-Chat-1.8B-SFT |
| Reward modeling for RLHF | InternLM2-7B-Reward or InternLM2-20B-Reward | InternLM2-1.8B-Reward |

The InternLM2-Chat models are particularly recommended for downstream applications as they have been optimized for instruction following, conversation, and function calling through RLHF.

Sources: [model_cards/internlm2_7b.md:7-10]()(model_cards/internlm2_7b.md:7-10), [model_cards/internlm2_20b.md:7-10]()(model_cards/internlm2_20b.md:7-10), [model_cards/internlm2_1.8b.md:7-9]()(model_cards/internlm2_1.8b.md:7-9)

### Limitations

While the InternLM2 models demonstrate strong capabilities across many domains, they have certain limitations that users should be aware of:

- Despite efforts to ensure model safety during training, these models may still generate unexpected outputs due to their size and probabilistic generation nature
- Generated responses may contain biases, discrimination, or harmful content in some contexts
- The model's performance on specialized domains outside its training distribution may be limited
- Users should not propagate harmful content generated by the model
- The developers take no responsibility for consequences resulting from the dissemination of harmful information

Sources: [README.md:102-103]()(README.md:102-103), [README.md:171-172]()(README.md:171-172)

## Technical Requirements

To use InternLM2 models, the following software requirements should be met:

- Python >= 3.8
- PyTorch >= 1.12.0 (2.0.0 and above are recommended)
- Transformers >= 4.38

Lower parameter models (1.8B) can run on consumer-grade hardware, while the larger models (7B, 20B) will require more substantial computational resources, particularly for full-precision inference.

Sources: [README.md:175-177]()(README.md:175-177)

## Release Timeline

The InternLM2 models were released in the following order:

```mermaid
timeline
    title "InternLM2 Release Timeline"
    section 2024
        January : "InternLM2-7B & 20B" : "InternLM2-Chat-7B & 20B" : "InternLM2-Base-7B & 20B"
        January 17 : "InternLM2-Chat-7B-SFT & 20B-SFT"
        January 23 : "InternLM2-Math-7B & 20B"
        January 31 : "InternLM2-1.8B" : "InternLM2-Chat-1.8B-SFT"
        February 19 : "InternLM2-Chat-1.8B"
        March 26 : "InternLM2 Technical Report"
        July 19 : "InternLM2-Reward Models (1.8B, 7B, 20B)"
```

Sources: [README.md:50-67]()(README.md:50-67)

This chronological view shows the progressive release of the InternLM2 model family, starting with the core 7B and 20B models and expanding to include smaller parameter versions and specialized models.

---

# Page: Usage and Interfaces

# Usage and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [chat/README.md](chat/README.md)
- [chat/README_zh-CN.md](chat/README_zh-CN.md)
- [chat/chat_format.md](chat/chat_format.md)
- [chat/chat_format_zh-CN.md](chat/chat_format_zh-CN.md)
- [chat/web_demo.py](chat/web_demo.py)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



This page describes the various ways to interact with and use InternLM models. It covers the different interfaces, usage modes, and integration methods available for working with the InternLM model family. For information about specific models and their capabilities, see [Models](#2).

## Overview of Usage Interfaces

InternLM models can be accessed through multiple interfaces, each designed for different use cases and deployment scenarios. The following diagram illustrates the primary interfaces and how they relate to the underlying models:

```mermaid
flowchart TD
    User([User])
    
    subgraph "Direct API Interfaces"
        HF["Hugging Face Transformers"]
        LD["LMDeploy"]
        VL["vLLM"]
        SG["SGLang"]
        OL["Ollama"]
    end
    
    subgraph "Application Interfaces"
        WD["Web Demo (Streamlit)"]
        AOE["OpenAOE Group Chat"]
        AS["Agent Systems"]
        PAL["PAL Inference"]
    end
    
    subgraph "Models"
        InternLM3["InternLM3 Models"]
        InternLM2_5["InternLM2.5 Models"]
        InternLM2["InternLM2 Models"]
    end
    
    User --> HF
    User --> LD
    User --> VL
    User --> SG
    User --> OL
    User --> WD
    User --> AOE
    User --> AS
    User --> PAL
    
    HF --> InternLM3
    HF --> InternLM2_5
    HF --> InternLM2
    
    LD --> InternLM3
    LD --> InternLM2_5
    LD --> InternLM2
    
    VL --> InternLM3
    VL --> InternLM2_5
    VL --> InternLM2
    
    SG --> InternLM3
    SG --> InternLM2_5
    SG --> InternLM2
    
    OL --> InternLM3
    OL --> InternLM2_5
    OL --> InternLM2
    
    WD --> HF
    AOE --> HF
    AS --> HF
    PAL --> HF
```

Sources: [README.md:22-29](), [README.md:179-256]()

## Usage Modes

InternLM models support two main interaction modes: Conversation Mode (standard chat) and Thinking Mode (deep reasoning). Each mode is optimized for different types of tasks.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Model Interaction Modes"
        subgraph "Normal Response Mode"
            NR_Input["User Query"]
            NR_Process["Standard Processing"]
            NR_Output["Fluent Conversational Response"]
        end
        
        subgraph "Deep Thinking Mode"
            DT_Input["Complex Problem"]
            DT_Process["Deep Understanding<br/>Multi-angle Analysis<br/>Systematic Thinking<br/>Rigorous Proof<br/>Verification"]
            DT_Output["Detailed Chain-of-Thought Solution"]
        end
    end
    
    User --> NR_Input
    User --> DT_Input
    
    NR_Input --> NR_Process --> NR_Output --> User
    DT_Input --> DT_Process --> DT_Output --> User
```

Sources: [README.md:42-47](), [README.md:366-387]()

### Normal Response Mode

The normal response mode is designed for fluid user interactions and typical conversational exchanges. This is the default mode for chat models.

### Deep Thinking Mode

The deep thinking mode is specialized for complex reasoning tasks, particularly mathematical problems and step-by-step deduction. It follows a structured approach to problem-solving, including deep understanding, multi-angle analysis, systematic thinking, rigorous proof, and verification.

Sources: [README.md:367-420]()

## Interface Options

### Transformers Interface

The Hugging Face Transformers library is the primary interface for accessing InternLM models in Python applications.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant GPU as "GPU Resources"
    
    User->>Tokenizer: Initialize (model_dir, trust_remote_code=True)
    User->>Model: Initialize (model_dir, trust_remote_code=True, torch_dtype=torch.float16)
    Note over Model,GPU: Optional: Load in 4-bit/8-bit to save memory
    User->>User: Prepare messages array with system prompt and user input
    User->>Tokenizer: apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
    Tokenizer->>User: tokenized_chat
    User->>Model: generate(tokenized_chat, max_new_tokens=1024, temperature=1, etc.)
    Model->>User: generated_ids
    User->>Tokenizer: batch_decode(generated_ids)
    Tokenizer->>User: decoded response text
```

Example Usage:
```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, trust_remote_code=True, torch_dtype=torch.float16)
model = model.eval()

messages = [
    {"role": "system", "content": "You are an AI assistant whose name is InternLM (书生·浦语)."},
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"},
]
tokenized_chat = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_tensors="pt")
generated_ids = model.generate(tokenized_chat, max_new_tokens=1024, temperature=1, repetition_penalty=1.005, top_k=40, top_p=0.8)
generated_ids = [output_ids[len(input_ids):] for input_ids, output_ids in zip(tokenized_chat, generated_ids)]
response = tokenizer.batch_decode(generated_ids)[0]
```

Sources: [README.md:183-216](), [chat/README.md:11-38]()

### Web Demo

InternLM provides a Streamlit-based web interface for interactive conversation with the models. This interface supports switching between normal response and deep thinking modes.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Web Demo Components"
        Streamlit["Streamlit UI"]
        ModelCache["Cached Model (st.cache_resource)"]
        ModelConfig["Generation Config"]
        MessageHistory["Session State (st.session_state)"]
        RenderLogic["Response Rendering"]
    end
    
    subgraph "Core Functionality"
        LoadModel["load_model()"]
        GenerateInteractive["generate_interactive()"]
        CombineHistory["combine_history()"]
    end
    
    User -->|"Input query"| Streamlit
    User -->|"Switch mode"| ModelConfig
    User -->|"Adjust parameters"| ModelConfig
    
    Streamlit --> LoadModel
    LoadModel --> ModelCache
    
    Streamlit --> MessageHistory
    Streamlit --> CombineHistory
    CombineHistory --> GenerateInteractive
    MessageHistory --> CombineHistory
    ModelConfig --> GenerateInteractive
    ModelCache --> GenerateInteractive
    
    GenerateInteractive --> RenderLogic
    RenderLogic --> Streamlit
    Streamlit -->|"Display response"| User
```

To run the web demo:
```bash
pip install streamlit
pip install transformers>=4.48
streamlit run ./chat/web_demo.py
```

The web demo allows users to:
- Toggle between normal response and deep thinking modes
- Compare responses from both modes side by side
- Adjust generation parameters (max length, temperature, top-p)
- View chat history

Sources: [chat/web_demo.py:1-438](), [chat/README.md:72-84]()

### LMDeploy for Inference

LMDeploy is a toolkit for efficient deployment and serving of LLM models, optimized for production environments.

```mermaid
flowchart TD
    User([User])
    
    subgraph "LMDeploy Usage Patterns"
        BatchInference["Batch Inference"]
        APIServer["API Server (OpenAI Compatible)"]
    end
    
    subgraph "LMDeploy Components"
        Pipeline["Pipeline Constructor"]
        ChatTemplate["ChatTemplateConfig"]
        GenConfig["GenerationConfig"]
        APIHandler["API Handler"]
    end
    
    User -->|"Python code"| BatchInference
    User -->|"HTTP requests"| APIServer
    
    BatchInference --> Pipeline
    APIServer --> APIHandler
    ChatTemplate --> Pipeline
    GenConfig --> Pipeline
    
    Pipeline --> Model[(InternLM Model)]
    APIHandler --> Model
    
    Model --> BatchInference
    Model --> APIServer
    
    BatchInference -->|"Text response"| User
    APIServer -->|"JSON response"| User
```

#### Batch Inference Example:
```python
import lmdeploy
model_dir = "internlm/internlm3-8b-instruct"
pipe = lmdeploy.pipeline(model_dir)
response = pipe("Please tell me five scenic spots in Shanghai")
print(response)
```

#### API Server Example:
```bash
# Start server
lmdeploy serve api_server internlm/internlm3-8b-instruct --model-name internlm3-8b-instruct --server-port 23333

# Client request
curl http://localhost:23333/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "model": "internlm3-8b-instruct",
    "messages": [
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"}
    ]
    }'
```

Sources: [README.md:219-256]()

### Other Inference Engines

InternLM models can be served through various other inference engines, each with different characteristics:

#### SGLang

SGLang provides high-performance inference and an OpenAI-compatible API.

```python
# Start server
python3 -m sglang.launch_server --model internlm/internlm3-8b-instruct --trust-remote-code --chat-template internlm2-chat

# Client code
import openai
client = openai.Client(base_url="http://127.0.0.1:30000/v1", api_key="EMPTY")
response = client.chat.completions.create(
    model="default",
    messages=[
        {"role": "system", "content": "You are a helpful AI assistant"},
        {"role": "user", "content": "List 3 countries and their capitals."},
    ],
    temperature=0,
    max_tokens=64,
)
```

Sources: [README.md:257-289]()

#### Ollama

Ollama provides an easy way to run InternLM models locally.

```python
import ollama

system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""

messages = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]

stream = ollama.chat(
    model='internlm/internlm3-8b-instruct',
    messages=messages,
    stream=True,
)

for chunk in stream:
  print(chunk['message']['content'], end='', flush=True)
```

Sources: [README.md:291-332]()

#### vLLM

vLLM is optimized for high-throughput inference.

```python
from vllm import LLM, SamplingParams
llm = LLM(model="internlm/internlm3-8b-instruct")
sampling_params = SamplingParams(temperature=1, repetition_penalty=1.005, top_k=40, top_p=0.8)
system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""
prompts = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]
outputs = llm.chat(prompts, sampling_params=sampling_params, use_tqdm=False)
```

Sources: [README.md:334-365]()

## Interface Comparison

The following table compares the different interfaces for using InternLM models:

| Interface | Ease of Use | Performance | Flexibility | Best For |
|-----------|-------------|-------------|------------|----------|
| Transformers | Medium | Standard | High | Research, fine-tuning, customization |
| Web Demo | High | Standard | Low | Quick testing, demonstrations, interactive exploration |
| LMDeploy | Medium | High | Medium | Production deployment, efficiency-focused applications |
| SGLang | Medium | High | Medium | OpenAI API-compatible applications |
| Ollama | High | Medium | Low | Personal use, local deployment, simple integration |
| vLLM | Medium | Very High | Medium | High-volume inference, production serving |

Sources: [README.md:179-365]()

## Special Use Cases

### OpenAOE Group Chat

OpenAOE enables multi-LLM group chat experiences, allowing interaction with multiple models in a conversational setting.

```mermaid
flowchart TD
    User([User])
    
    subgraph "OpenAOE Framework"
        Controller["Group Chat Controller"]
        ModelSelector["Model Selector"]
        ConversationManager["Conversation Manager"]
    end
    
    subgraph "Model Participants"
        InternLM["InternLM Models"]
        OtherLLM1["Other LLM 1"]
        OtherLLM2["Other LLM 2"]
    end
    
    User -->|"Input prompt"| Controller
    Controller --> ModelSelector
    ModelSelector --> InternLM
    ModelSelector --> OtherLLM1
    ModelSelector --> OtherLLM2
    
    InternLM -->|"Response"| ConversationManager
    OtherLLM1 -->|"Response"| ConversationManager
    OtherLLM2 -->|"Response"| ConversationManager
    
    ConversationManager --> Controller
    Controller -->|"Group conversation"| User
```

Sources: [README.md:27]()

### Agent System for Mathematical Problems

InternLM supports specialized agent systems for solving complex mathematical problems.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Agent System for MATH Problems"
        Problem["Problem Analysis"]
        Planning["Solution Planning"]
        StepByStep["Step-by-Step Execution"]
        Verification["Result Verification"]
    end
    
    User -->|"Math problem"| Problem
    Problem --> Planning
    Planning --> StepByStep
    StepByStep --> Verification
    Verification -->|"Verified solution"| User
```

Sources: [README.md:28]()

### PAL Inference

Program-Aided Language (PAL) inference enables the model to solve problems by generating executable code.

```mermaid
flowchart TD
    User([User])
    
    subgraph "PAL Inference System"
        Problem["Problem Understanding"]
        CodeGen["Code Generation"]
        Execution["Code Execution"]
        Interpretation["Result Interpretation"]
    end
    
    User -->|"Problem requiring computation"| Problem
    Problem --> CodeGen
    CodeGen --> Execution
    Execution --> Interpretation
    Interpretation -->|"Solution with reasoning"| User
```

Sources: [README.md:29]()

## Chat Format and Templates

InternLM uses a chat format similar to ChatML with special tokens to handle different roles and actions. The format supports system prompts, user inputs, assistant responses, and environment feedback.

```mermaid
flowchart TD
    subgraph "Chat Template Structure"
        SystemPrompt["System Prompt<br/>(Model Instructions)"]
        UserMessage["User Message<br/>(Input Query)"]
        AssistantResponse["Assistant Response<br/>(Model Output)"]
        
        subgraph "Special Tokens"
            ImStart["&lt;|im_start|&gt;<br/>(Start of Message)"]
            ImEnd["&lt;|im_end|&gt;<br/>(End of Message)"]
            ActionStart["&lt;|action_start|&gt;<br/>(Start of Tool Use)"]
            ActionEnd["&lt;|action_end|&gt;<br/>(End of Tool Use)"]
            Interpreter["&lt;|interpreter|&gt;<br/>(Code Interpreter)"]
            Plugin["&lt;|plugin|&gt;<br/>(External Tool)"]
        end
    end
    
    SystemPrompt --> UserMessage --> AssistantResponse
    
    ImStart -.-> SystemPrompt
    ImEnd -.-> SystemPrompt
    ImStart -.-> UserMessage
    ImEnd -.-> UserMessage
    ImStart -.-> AssistantResponse
    ImEnd -.-> AssistantResponse
    
    ActionStart -.-> AssistantResponse
    ActionEnd -.-> AssistantResponse
    Interpreter -.-> AssistantResponse
    Plugin -.-> AssistantResponse
```

The standard format for chat exchanges follows this pattern:

```
<|im_start|>system
You are an AI assistant whose name is InternLM (书生·浦语).
<|im_end|>
<|im_start|>user
Please tell me five scenic spots in Shanghai
<|im_end|>
<|im_start|>assistant
[Model generated response here]
<|im_end|>
```

Sources: [chat/chat_format.md:1-224](), [chat/chat_format_zh-CN.md:1-221]()

## Summary

InternLM models can be accessed through a variety of interfaces, each offering different trade-offs in terms of ease of use, performance, and flexibility. The choice of interface depends on the specific use case, deployment requirements, and level of customization needed.

For detailed information about specific interfaces, refer to the following pages:
- [Transformers Interface](#3.1)
- [Web Demo](#3.2)
- [LMDeploy for Inference](#3.3)
- [OpenAOE Group Chat](#3.4)
- [Agent System](#3.5)
- [PAL Inference](#3.6)

---

# Page: Transformers Interface

# Transformers Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [chat/README.md](chat/README.md)
- [chat/README_zh-CN.md](chat/README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



This page documents how to use the InternLM model family with the Hugging Face Transformers library. The Transformers interface provides a standardized way to load and interact with InternLM models for inference, chatting, and reasoning tasks.

For information about serving models with LMDeploy, see [LMDeploy for Inference](#3.3).

## Supported Models

The Transformers interface supports all InternLM model variants across different generations:

| Model Family | Available Variants | Parameter Sizes | Key Features |
|--------------|-------------------|-----------------|--------------|
| InternLM3    | InternLM3-8B-Instruct | 8B | Deep thinking capability, advanced reasoning |
| InternLM2.5  | Base, Chat, Chat-1M | 1.8B, 7B, 20B | 1M context window, robust reasoning |
| InternLM2    | Base, Chat, Chat-SFT | 1.8B, 7B, 20B | Long context, strong math and coding |
| InternLM2-Reward | Reward models | 1.8B, 7B, 20B | Used for RLHF training of chat models |

Sources: [README.md:71-144]()

## Basic Model Usage

### Loading a Model

The basic workflow to load an InternLM model using Transformers:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir, 
    trust_remote_code=True, 
    torch_dtype=torch.float16  # Load in float16 to save memory
)
model = model.eval()
```

Sources: [README.md:187-200](), [chat/README.md:10-24]()

### Simple Text Generation

For basic text generation without chat formatting:

```python
# Tokenize input text
input_text = "Please explain what InternLM is."
input_ids = tokenizer.encode(input_text, return_tensors="pt")

# Generate response
generated_ids = model.generate(
    input_ids, 
    max_new_tokens=512,
    temperature=1,
    repetition_penalty=1.005,
    top_k=40, 
    top_p=0.8
)

# Decode and print response
response = tokenizer.decode(generated_ids[0][input_ids.shape[1]:], skip_special_tokens=True)
print(response)
```

Sources: [README.md:208-215]()

## Chat Mode

### Multi-turn Conversation

For interactive conversations, format messages using roles and the chat template:

```python
# Define system prompt and messages
system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语).
- InternLM (书生·浦语) is a conversational language model that is developed by Shanghai AI Laboratory (上海人工智能实验室). It is designed to be helpful, honest, and harmless.
- InternLM (书生·浦语) can understand and communicate fluently in the language chosen by the user such as English and 中文."""

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"},
]

# Apply chat template to format messages
tokenized_chat = tokenizer.apply_chat_template(
    messages, 
    tokenize=True, 
    add_generation_prompt=True, 
    return_tensors="pt"
)

# Generate response
generated_ids = model.generate(
    tokenized_chat, 
    max_new_tokens=1024, 
    temperature=1, 
    repetition_penalty=1.005, 
    top_k=40, 
    top_p=0.8
)

# Extract generated content only
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(tokenized_chat, generated_ids)
]

# Decode response
response = tokenizer.batch_decode(generated_ids)[0]
print(response)
```

Sources: [README.md:200-215](), [chat/README.md:26-37]()

## Thinking Mode

InternLM3 supports a specialized "thinking mode" for complex reasoning, particularly useful for mathematical and logical problem-solving:

```python
# Define thinking system prompt (truncated for brevity)
thinking_system_prompt = """You are an expert mathematician with extensive experience in mathematical competitions. You approach problems through systematic thinking and rigorous reasoning. When solving problems, follow these thought processes:
## Deep Understanding
Take time to fully comprehend the problem before attempting a solution...
## Multi-angle Analysis
Before solving, conduct thorough analysis...
## Systematic Thinking
Plan your solution path...
# [additional instructions omitted for brevity]
"""

messages = [
    {"role": "system", "content": thinking_system_prompt},
    {"role": "user", "content": "Given the function\(f(x)=\mathrm{e}^{x}-ax - a^{3}\),\n(1) When \(a = 1\), find the equation of the tangent line to the curve \(y = f(x)\) at the point \((1,f(1))\).\n(2) If \(f(x)\) has a local minimum and the minimum value is less than \(0\), determine the range of values for \(a\)."},
]

# Apply chat template and generate with more tokens for thorough reasoning
tokenized_chat = tokenizer.apply_chat_template(
    messages, 
    tokenize=True, 
    add_generation_prompt=True, 
    return_tensors="pt"
)

# Generate with expanded token limit for detailed reasoning
generated_ids = model.generate(tokenized_chat, max_new_tokens=8192)
```

Sources: [README.md:373-450]()

## Memory Optimization

For deployment on resource-constrained devices, InternLM models support quantization:

### 8-bit and 4-bit Quantization

```python
# First, install the quantization library
# pip install -U bitsandbytes

# 8-bit quantization
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",
    trust_remote_code=True,
    load_in_8bit=True
)

# 4-bit quantization (even more memory efficient)
# InternLM3 8B in 4bit uses approximately 8GB GPU memory
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",
    trust_remote_code=True,
    load_in_4bit=True
)
```

Sources: [README.md:194-199](), [chat/README.md:21-25]()

## Generation Parameters

Customize text generation with various parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|---------------|
| `max_new_tokens` | Maximum tokens to generate | 512, 1024, 8192 |
| `temperature` | Controls randomness | 0.7-1.0 |
| `repetition_penalty` | Reduces repetition | 1.0-1.2 |
| `top_k` | Limits to top k tokens | 40, 50 |
| `top_p` | Nucleus sampling threshold | 0.8, 0.9 |

Example usage:

```python
generated_ids = model.generate(
    tokenized_chat,
    max_new_tokens=1024,
    temperature=1,
    repetition_penalty=1.005,
    top_k=40,
    top_p=0.8
)
```

Sources: [README.md:208-209]()

## System Requirements

To use the Transformers interface with InternLM models:

- Python >= 3.8
- PyTorch >= 1.12.0 (2.0.0+ recommended)
- Transformers >= 4.38

Sources: [README.md:173-178]()

## Workflow Diagrams

### Transformers Interface Processing Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        userInput["User Input Text"]
        modelResponse["Model Response Text"]
    end
    
    subgraph "Transformers API"
        tokenizer["AutoTokenizer"]
        model["AutoModelForCausalLM"]
        template["apply_chat_template()"]
        generate["model.generate()"]
        decode["tokenizer.batch_decode()"]
    end
    
    subgraph "Internal Model Processing"
        embeds["Token Embeddings"]
        attention["Multi-head Attention"]
        feedforward["Feed-forward Networks"]
        logits["Token Logits"]
        sampling["Sampling (top_k, top_p)"]
    end
    
    userInput --> tokenizer
    tokenizer --> template
    template --> embeds
    embeds --> attention
    attention --> feedforward
    feedforward --> logits
    logits --> sampling
    sampling --> generate
    generate --> decode
    decode --> modelResponse
```

Sources: [README.md:187-215](), [chat/README.md:10-37]()

### Chat Processing Sequence

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    
    User->>App: Send message
    App->>App: Format messages with roles
    
    App->>Tokenizer: tokenizer.apply_chat_template(messages)
    Note right of Tokenizer: Formats conversation<br>according to model's<br>expected chat pattern
    Tokenizer->>App: Return tokenized_chat
    
    App->>Model: model.generate(tokenized_chat)
    Note right of Model: Applies temperature,<br>top_k, top_p, etc.<br>for generation
    Model->>App: Return generated_ids
    
    App->>Tokenizer: tokenizer.batch_decode(generated_ids)
    Tokenizer->>App: Return decoded text
    
    App->>User: Display response
```

Sources: [README.md:200-215](), [chat/README.md:26-37]()

### InternLM Model Hierarchy and Transformers Integration

```mermaid
graph TD
    subgraph "User Application Layer"
        appCode["User Python Code"]
        webDemo["Web Demo Interface"]
    end
    
    subgraph "Transformers Interface"
        tokenizer["AutoTokenizer"]
        model["AutoModelForCausalLM"]
        chatTemplate["apply_chat_template()"]
        generate["generate()"]
    end
    
    subgraph "InternLM Model Family"
        InternLM3["InternLM3 Models"]
        InternLM2_5["InternLM2.5 Models"]
        InternLM2["InternLM2 Models"]
        
        InternLM3 --> InternLM3_8B["InternLM3-8B-Instruct"]
        
        InternLM2_5 --> Size1["1.8B Variants"]
        InternLM2_5 --> Size2["7B Variants"]
        InternLM2_5 --> Size3["20B Variants"]
        
        Size2 --> Base7B["InternLM2.5-7B"]
        Size2 --> Chat7B["InternLM2.5-7B-Chat"]
        Size2 --> Chat7B1M["InternLM2.5-7B-Chat-1M"]
        
        InternLM2 --> Base["Base Models"]
        InternLM2 --> SFT["SFT Models"]
        InternLM2 --> Chat["Chat Models"]
        InternLM2 --> Reward["Reward Models"]
    end
    
    appCode --> tokenizer
    appCode --> model
    webDemo --> tokenizer
    webDemo --> model
    
    tokenizer --> chatTemplate
    model --> generate
    
    tokenizer --> InternLM3
    tokenizer --> InternLM2_5
    tokenizer --> InternLM2
    model --> InternLM3
    model --> InternLM2_5
    model --> InternLM2
```

Sources: [README.md:71-144](), [model_cards/internlm2.5_7b.md:1-26](), [model_cards/internlm2_1.8b.md:1-23]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/README.md](chat/README.md)
- [chat/README_zh-CN.md](chat/README_zh-CN.md)
- [chat/chat_format.md](chat/chat_format.md)
- [chat/chat_format_zh-CN.md](chat/chat_format_zh-CN.md)
- [chat/web_demo.py](chat/web_demo.py)

</details>



The Web Demo is a Streamlit-based interface for interacting with InternLM models, particularly the InternLM3-8B-Instruct model. It provides an intuitive chat interface with customizable generation parameters and supports multiple inference modes.

For information about using InternLM models directly with the Hugging Face Transformers library, see the Transformers Interface [3.1](#3.1). For efficient deployment and serving, see LMDeploy for Inference [3.3](#3.3).

## Installation and Setup

To run the Web Demo, install the required dependencies and start the Streamlit application:

```bash
pip install streamlit
pip install transformers>=4.48
streamlit run ./chat/web_demo.py
```

For deployment to a server, specify the server address and port:

```bash
streamlit run ./chat/web_demo.py --server.address=0.0.0.0 --server.port 7860
```

Note: As mentioned in the code comments, using `python path/to/web_demo.py` directly is not recommended and may cause unexpected issues.

Sources: [chat/web_demo.py:13-15](), [chat/README.md:77-79](), [chat/README_zh-CN.md:75-77]()

## Architecture

### System Components

The Web Demo consists of several core components that work together to provide a responsive chat interface:

```mermaid
graph TD
    User["User"] --> StreamlitUI["StreamlitUI"]
    StreamlitUI --> ModelLoader["ModelLoader\n(load_model)"]
    ModelLoader --> InternLM["InternLM3Model"]
    ModelLoader --> Tokenizer["AutoTokenizer"]
    StreamlitUI --> SessionState["SessionState\n(messages, deepthink_messages)"]
    StreamlitUI --> GenConfig["GenerationConfig\n(prepare_generation_config)"]
    InternLM --> Generator["InteractiveGenerator\n(generate_interactive)"]
    Generator --> StreamlitUI
    StreamlitUI --> Postprocessor["Postprocessor\n(postprocess)"]
    Postprocessor --> StreamlitUI
```

The key components include:
- **StreamlitUI**: The user interface built with Streamlit
- **ModelLoader**: Caches and loads the InternLM3 model and tokenizer
- **SessionState**: Maintains conversation history for different inference modes
- **GenerationConfig**: Controls text generation parameters
- **InteractiveGenerator**: Handles token-by-token text generation with streaming
- **Postprocessor**: Formats and enhances the display of model responses

Sources: [chat/web_demo.py:180-188](), [chat/web_demo.py:192-209](), [chat/web_demo.py:49-164](), [chat/web_demo.py:171-177]()

### Interaction Flow

The following diagram illustrates the data flow during a conversation with the Web Demo:

```mermaid
sequenceDiagram
    participant User
    participant UI as "StreamlitUI"
    participant State as "SessionState"
    participant Model as "InternLM3Model"
    
    User->>UI: Enter message
    UI->>State: Append to messages and deepthink_messages
    UI->>UI: combine_history(prompt, deepthink)
    
    loop Token Generation
        UI->>Model: generate_interactive(prompt, config)
        Model->>Model: Sample next token
        Model->>UI: Yield partial response
        UI->>UI: postprocess(response)
        UI->>User: Display partial response + "▌" (cursor)
    end
    
    UI->>State: Store final response
    UI->>User: Display complete response
```

This streaming approach provides a more engaging user experience by showing the model's response as it's being generated, similar to modern chat interfaces.

Sources: [chat/web_demo.py:403-418](), [chat/web_demo.py:324-335]()

## Features

### Parameter Controls

The Web Demo provides several adjustable generation parameters through the sidebar interface:

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| Max Length | 8-32768 | 32768 | Maximum number of tokens to generate |
| Top P | 0.0-1.0 | 0.8 | Nucleus sampling threshold for diversity |
| Temperature | 0.0-1.0 | 0.7 | Sampling temperature (higher = more random) |

These parameters are defined in the `GenerationConfig` dataclass and can be adjusted in real-time to control the model's output.

Sources: [chat/web_demo.py:38-46](), [chat/web_demo.py:192-209]()

### Inference Modes

The Web Demo supports two distinct inference modes:

1. **Normal Response**: Standard conversational responses optimized for general dialogue
2. **Deep Thinking**: Enhanced mode for mathematical reasoning with structured problem-solving steps

The Deep Thinking mode adds specialized system instructions that guide the model to approach problems with systematic reasoning, thorough analysis, and rigorous verification.

Sources: [chat/web_demo.py:241-286](), [chat/web_demo.py:199-202]()

### Response Comparison

A unique feature of the Web Demo is the ability to compare responses from both inference modes side by side. Users can toggle the "compare" button below any assistant message to view how the model approaches the same query under different reasoning frameworks.

Sources: [chat/web_demo.py:351-362](), [chat/web_demo.py:400-401]()

## Implementation Details

### Model Loading

The model and tokenizer are efficiently loaded using Streamlit's caching mechanism:

```python
@st.cache_resource
def load_model():
    model_path = 'internlm/internlm3-8b-instruct'
    model = AutoModelForCausalLM.from_pretrained(model_path,
                                               trust_remote_code=True).to(
                                                   torch.bfloat16).cuda()
    tokenizer = AutoTokenizer.from_pretrained(model_path,
                                            trust_remote_code=True)
    return model, tokenizer
```

This ensures the model is loaded only once and reused across different user sessions, significantly improving performance.

Sources: [chat/web_demo.py:180-188]()

### Chat Formatting

The Web Demo uses specific templates to format the conversation according to the InternLM chat protocol:

```python
user_prompt = '<|im_start|>user\n{user}<|im_end|>\n'
robot_prompt = '<|im_start|>assistant\n{robot}<|im_end|>\n'
cur_query_prompt = '<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n'
```

These templates structure the conversation history with specific markers that the model is trained to recognize, ensuring proper context understanding.

Sources: [chat/web_demo.py:212-215](), [chat/web_demo.py:218-298](), [chat/chat_format.md:9-18](), [chat/chat_format_zh-CN.md:9-18]()

### Interactive Generation

The `generate_interactive` function implements token-by-token generation with streaming capabilities:

1. Tokenizes the input prompt and prepares model inputs
2. Runs generation in a loop, producing one token at a time
3. Applies configured sampling parameters (temperature, top_p)
4. Yields partial responses as they're generated
5. Stops when an end-of-sequence token is encountered

This approach provides a responsive interface where users can see the model's thinking process in real time.

Sources: [chat/web_demo.py:49-164]()

### Response Visualization

The `postprocess` function enhances the display of model responses:

```python
def postprocess(text, add_prefix=True, deepthink=False):
    text = re.sub(r'\\\(|\\\)', r'$', text)
    text = re.sub(r'\\\[|\\\]', r'$$', text)
    if add_prefix:
        text = (':red[[Deep Thinking]]\n\n'
              if deepthink else ':blue[[Normal Response]]\n\n') + text
    return text
```

This function:
1. Converts LaTeX delimiters to proper formatting for mathematical expressions
2. Adds colored headers to distinguish between inference modes
3. Ensures a consistent and readable display format

Sources: [chat/web_demo.py:171-177]()

## Usage Guide

### Basic Chat Interaction

1. Start the demo with `streamlit run ./chat/web_demo.py`
2. Type your message in the input box at the bottom of the page
3. View the model's response as it's generated in real time
4. Continue the conversation with follow-up messages

### Using Different Inference Modes

1. Select the desired mode ("Normal Response" or "Deep Thinking") from the sidebar radio button
2. For general questions, "Normal Response" provides concise answers
3. For mathematical problems or complex reasoning tasks, "Deep Thinking" offers detailed step-by-step explanations

### Comparing Responses

1. After receiving a response, click the "compare" toggle beneath the assistant's message
2. This will display both inference modes' responses side by side in separate columns
3. Use this feature to understand how different reasoning approaches affect the model's output

### Adjusting Generation Parameters

1. Use the sliders in the sidebar to customize the generation:
   - Increase Temperature for more creative and diverse responses
   - Decrease Temperature for more deterministic and focused outputs
   - Adjust Top P to control the diversity of token selection
   - Modify Max Length for longer or shorter completions

### Clearing Conversation History

Click the "Clear Chat History" button in the sidebar to start a fresh conversation.

Sources: [chat/web_demo.py:166-169](), [chat/web_demo.py:380-433]()

## Example Display

When running the Web Demo, users will see a clean interface with the model title at the top, a chat area in the center, and control options in the sidebar. Messages are displayed with user and assistant avatars for easy identification, and the response comparison feature presents outputs in a two-column layout.

Sources: [chat/README.md:84](), [chat/README_zh-CN.md:82](), [chat/web_demo.py:307-311]()

## Customization

### Using Different Models

To use a different InternLM model variant, modify the `model_path` in the `load_model` function:

```python
# Change to use a different model, e.g.:
model_path = 'internlm/internlm2-7b-chat'  # Instead of internlm3-8b-instruct
```

### Adding Custom Inference Modes

The architecture supports adding new inference modes by:
1. Extending the radio button options in `prepare_generation_config`
2. Adding corresponding logic in the `combine_history` function
3. Updating the message rendering to handle the new mode

### Hardware Considerations

While the Web Demo is configured to use GPU acceleration with `torch.bfloat16` precision, it can be modified for different hardware setups. For systems with limited GPU memory, consider implementing quantization options similar to those mentioned in the README files.

Sources: [chat/README.md:17-23](), [chat/README_zh-CN.md:19-25]()

---

# Page: LMDeploy for Inference

# LMDeploy for Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [chat/README.md](chat/README.md)
- [chat/README_zh-CN.md](chat/README_zh-CN.md)
- [chat/lmdeploy.md](chat/lmdeploy.md)
- [chat/lmdeploy_zh_cn.md](chat/lmdeploy_zh_cn.md)
- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)
- [requirements.txt](requirements.txt)

</details>



## Overview

LMDeploy is an efficient, user-friendly toolkit designed for compressing, deploying, and serving Large Language Models (LLMs) in the InternLM ecosystem. Developed by the MMRazor and MMDeploy teams, it provides optimized inference capabilities for InternLM models, focusing on performance, efficiency, and deployment flexibility. This page covers how to use LMDeploy for inference with InternLM models, from basic local inference to deploying production-ready API services.

For information about other inference options like Transformers, SGLang, and vLLM, see [Transformers Interface](#3.1).

Sources: [README.md:218-221, 253-256], [chat/lmdeploy.md:5-7]

## LMDeploy in the InternLM Ecosystem

LMDeploy serves as a key deployment component within the InternLM stack, providing optimized inference paths for InternLM models.

```mermaid
flowchart TD
    subgraph "InternLM Models"
        internlm2["InternLM2 Models"]
        internlm2_5["InternLM2.5 Models"]
        internlm3["InternLM3 Models"]
    end

    subgraph "Inference Engines"
        lmdeploy["LMDeploy"]
        transformers["Transformers"]
        vllm["vLLM"]
        sglang["SGLang"]
        ollama["Ollama"]
    end

    subgraph "Deployment Options"
        api["API Server"]
        pipeline["Pipeline"]
        turbomind["TurboMind Engine"]
    end

    subgraph "Applications"
        web_demo["Web Demo"]
        chat_interface["Chat Interface"]
        batch_processing["Batch Processing"]
    end

    internlm2 --> lmdeploy
    internlm2_5 --> lmdeploy
    internlm3 --> lmdeploy

    lmdeploy --> pipeline
    lmdeploy --> api
    lmdeploy --> turbomind

    pipeline --> batch_processing
    api --> web_demo
    api --> chat_interface

    classDef focus fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class lmdeploy,pipeline,api,turbomind focus;
```

Sources: [README.md:219-221, 228-237, 239-242]

## Installation

Install LMDeploy with pip (requires Python 3.8+):

```bash
pip install lmdeploy>=0.2.1
```

Sources: [chat/lmdeploy.md:11-15], [chat/lmdeploy_zh_cn.md:11-15]

## Core Components and Architecture

LMDeploy consists of several key components that work together to provide efficient inference capabilities.

```mermaid
flowchart TB
    subgraph "LMDeploy Architecture"
        pipeline["Pipeline\n(High-level interface)"]
        
        subgraph "Engines"
            turbomind["TurboMind Engine\n(CUDA-optimized)"]
            pytorch["PyTorch Engine\n(Reference)"]
        end
        
        subgraph "Serving"
            api_server["API Server\n(OpenAI-compatible)"]
            api_client["API Client"]
        end
        
        subgraph "Core Features"
            engine_config["Engine Configuration"]
            gen_config["Generation Configuration"]
            dynamic_ntk["Dynamic NTK\n(Long-context support)"]
            quant["Quantization"]
        end
    end
    
    pipeline --> turbomind
    pipeline --> pytorch
    turbomind --> api_server
    api_server --> api_client
    
    engine_config --> turbomind
    gen_config --> pipeline
    dynamic_ntk --> turbomind
    quant --> turbomind
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class pipeline,turbomind,api_server primary;
```

Sources: [chat/lmdeploy.md:19-41], [README.md:228-237]

## Inference Options

### Offline Batch Inference

LMDeploy's pipeline interface provides a simple way to perform batch inference on a list of prompts:

```python
from lmdeploy import pipeline
pipe = pipeline("internlm/internlm2_5-7b-chat")
response = pipe(["Hi, pls intro yourself", "Shanghai is"])
print(response)
```

For single prompt inference:

```python
import lmdeploy
model_dir = "internlm/internlm3-8b-instruct"
pipe = lmdeploy.pipeline(model_dir)
response = pipe("Please tell me five scenic spots in Shanghai")
print(response)
```

Sources: [README.md:222-235], [chat/lmdeploy.md:19-26], [chat/lmdeploy_zh_cn.md:19-26]

### Long Context Inference

LMDeploy implements dynamic NTK (Neural Tangent Kernel) to support long text inference. The following example shows how to configure LMDeploy to handle texts up to 200K tokens with InternLM2 models:

```python
from lmdeploy import pipeline, TurbomindEngineConfig, GenerationConfig
engine_config = TurbomindEngineConfig(session_len=200000,
                                     rope_scaling_factor=2.0)
pipe = pipeline("internlm/internlm2_5-7b-chat", backend_engine=engine_config)
gen_config = GenerationConfig(top_p=0.8,
                             top_k=40,
                             temperature=0.8,
                             max_new_tokens=1024)
response = pipe(prompt, gen_config=gen_config)
print(response)
```

Key parameters include:
- `session_len`: Maximum number of tokens in a session
- `rope_scaling_factor`: Scaling factor for RoPE (Rotary Position Embedding)
- `top_p`, `top_k`, `temperature`: Sampling parameters for text generation
- `max_new_tokens`: Maximum number of tokens to generate

Sources: [chat/lmdeploy.md:28-41], [chat/lmdeploy_zh_cn.md:28-41]

### Model Inference Flow

The following diagram illustrates how a prompt flows through LMDeploy during inference:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "LMDeploy Pipeline"
    participant Engine as "TurboMind Engine"
    participant Model as "InternLM Model"
    
    User->>Pipeline: Send prompt(s)
    
    Pipeline->>Pipeline: Apply chat template
    Pipeline->>Engine: Forward processed prompt
    
    Engine->>Engine: Setup inference session
    Engine->>Engine: Configure generation parameters
    
    loop Token Generation
        Engine->>Model: Compute next token
        Model->>Engine: Return token logits
        Engine->>Engine: Apply sampling (top_k, top_p, temperature)
        Engine->>Engine: Select next token
        Engine->>Engine: Check stop criteria
    end
    
    Engine->>Pipeline: Return generated tokens
    Pipeline->>Pipeline: Post-process response
    Pipeline->>User: Return final response
```

Sources: [README.md:222-236], [chat/lmdeploy.md:19-41]

## API Server Deployment

LMDeploy can package models as services with RESTful APIs that are compatible with OpenAI's interfaces.

### Starting the API Server

Launch the server with a simple command:

```bash
lmdeploy serve api_server internlm/internlm3-8b-instruct --model-name internlm3-8b-instruct --server-port 23333
```

The default port is 23333 if not specified.

Sources: [README.md:236-240], [chat/lmdeploy.md:47-51], [chat/lmdeploy_zh_cn.md:47-51]

### Interacting with the API Server

#### Using the API Client

You can use the built-in client to interact with the server:

```bash
lmdeploy serve api_client http://0.0.0.0:23333
```

Sources: [README.md:245-247], [chat/lmdeploy.md:53-57], [chat/lmdeploy_zh_cn.md:53-57]

#### Using cURL

You can also send requests directly using cURL:

```bash
curl http://localhost:23333/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "model": "internlm3-8b-instruct",
    "messages": [
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"}
    ]
    }'
```

Sources: [README.md:245-253]

#### API Server Architecture

```mermaid
flowchart LR
    client["API Client"]
    curl["cURL"]
    python["Python Client"]
    
    subgraph "API Server (port 23333)"
        rest["RESTful API\n(OpenAI Compatible)"]
        swagger["Swagger UI"]
        engine["TurboMind Engine"]
        model["InternLM Model"]
    end
    
    client --> rest
    curl --> rest
    python --> rest
    
    rest --> engine
    swagger --- rest
    engine --> model
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class rest,engine,model primary;
```

Sources: [README.md:236-254], [chat/lmdeploy.md:47-59], [chat/lmdeploy_zh_cn.md:47-59]

## InternLM Model Support

LMDeploy supports various InternLM model variants, with specific optimizations for each model family:

| Model Family | Supported Models | Special Features |
|--------------|------------------|------------------|
| InternLM3    | InternLM3-8B-Instruct | Standard inference with up to 8K context |
| InternLM2.5  | InternLM2.5-7B, InternLM2.5-7B-Chat, InternLM2.5-7B-Chat-1M | Long context support (up to 1M tokens) |
| InternLM2    | InternLM2-1.8B through InternLM2-20B variants | Long context support (up to 200K tokens) |

Sources: [README.md:71-106], [model_cards/internlm2.5_7b.md:1-23], [model_cards/internlm2_1.8b.md:1-22]

## Comparison with Other Inference Options

InternLM supports multiple inference backends, each with different characteristics:

| Inference Engine | Key Features | Best For |
|------------------|--------------|----------|
| LMDeploy | CUDA-optimized, dynamic NTK, API server | Production deployment, long-context applications |
| Transformers | High compatibility, flexible configuration | Research, prototyping |
| vLLM | Parallel inference, PagedAttention | High-throughput applications |
| SGLang | DSL for generation, chat templates | Structured generation tasks |
| Ollama | Desktop applications, local models | Personal use, offline applications |

Sources: [README.md:183-365]

## Advanced Usage

### Function Calling

InternLM2.5 and above support function calling capabilities when deployed with LMDeploy. This enables models to interact with external tools and APIs.

### Multi-GPU Deployment

For larger models or high-throughput applications, LMDeploy supports multi-GPU inference with tensor parallelism.

### Swagger UI

LMDeploy API server provides a Swagger UI interface at `http://0.0.0.0:23333` that allows you to explore and test available APIs interactively.

Sources: [chat/lmdeploy.md:59], [chat/lmdeploy_zh_cn.md:59], [model_cards/internlm2.5_7b.md:15]

## Conclusion

LMDeploy offers a comprehensive solution for deploying InternLM models, from simple local inference to production-ready API servers. Its optimized inference engine, support for long contexts, and OpenAI-compatible API make it an excellent choice for deploying InternLM models in various scenarios.

For more detailed information about LMDeploy, refer to the [LMDeploy documentation](https://lmdeploy.readthedocs.io/en/latest/).

Sources: [chat/lmdeploy.md:7-8], [chat/lmdeploy_zh_cn.md:7-8]

---

# Page: OpenAOE Group Chat

# OpenAOE Group Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/compass_support.svg](assets/compass_support.svg)
- [assets/license.svg](assets/license.svg)
- [assets/logo.svg](assets/logo.svg)
- [chat/openaoe.md](chat/openaoe.md)
- [chat/openaoe_zh_cn.md](chat/openaoe_zh_cn.md)

</details>



This document describes OpenAOE, a multi-LLM group chat framework that enables simultaneous communication with multiple large language models. It details how to install, configure, and use OpenAOE with InternLM models, as well as how it integrates with the broader InternLM ecosystem.

## Introduction

OpenAOE is a framework that allows users to chat with multiple LLMs (both commercial and open-source) simultaneously. It provides both a backend API and a web-based user interface to accommodate different usage scenarios.

The framework currently supports a wide range of models including:
- InternLM models: internlm2_5-7b-chat, IntenLM-Chat-7B
- Commercial models: GPT-3.5, GPT-4, Google PaLM, MiniMax, Claude, Spark, and others

OpenAOE enables comparison of responses from different models, facilitating model evaluation, response comparison, and enhanced interaction experiences.

Sources: [chat/openaoe.md:5-9](), [chat/openaoe_zh_cn.md:5-9]()

## Architecture

OpenAOE is designed with a clear separation between frontend and backend components, allowing for flexible deployment and usage.

```mermaid
flowchart TB
    subgraph "OpenAOE System"
        direction TB
        User(("User")) -- "Interacts with" --> WebUI["Web UI"]
        WebUI <--> BackendAPI["Backend API"]
        BackendAPI -- "Manages LLM interactions" --> ConfigLoader["Config Loader"]
        ConfigLoader -- "Loads model configs" --> ConfigFile[("config-template.yaml")]
        BackendAPI -- "Sends prompts to" --> ModelConnectors["Model Connectors"]
    end

    subgraph "LLM Models"
        direction TB
        ModelConnectors -- "Connects to" --> InternLM["InternLM Models"]
        ModelConnectors -- "Connects to" --> Commercial["Commercial LLMs"]
    end

    subgraph "InternLM Models"
        InternLM2_5["internlm2_5-7b-chat"]
        InternLM_Chat["internlm-chat-7b"]
    end

    subgraph "Commercial LLMs"
        GPT["GPT-3.5/4"]
        PaLM["Google PaLM"]
        Claude["Claude"]
        Others["Other APIs"]
    end
```

The key components of the architecture are:

1. **Web UI**: User-facing interface for interacting with multiple models simultaneously
2. **Backend API**: Core component that manages conversations and distributes prompts to different models
3. **Config Loader**: Reads model configuration details from the YAML configuration file
4. **Model Connectors**: Interface with different LLM endpoints, handling the differences in API structures

Sources: [chat/openaoe.md:7-9](), [chat/openaoe_zh_cn.md:7-9]()

## Installation Methods

OpenAOE provides three different installation methods to accommodate various user preferences and environments.

### Using pip

```
pip install -U openaoe
openaoe -f /path/to/your/config-template.yaml
```

### Using Docker

Option 1: Pull the pre-built image:
```
docker pull opensealion/openaoe:latest
docker run -p 10099:10099 -v /path/to/your/config-template.yaml:/app/config.yaml --name OpenAOE opensealion/openaoe:latest
```

Option 2: Build locally:
```
git clone https://github.com/internlm/OpenAOE
cd OpenAOE
docker build . -f docker/Dockerfile -t openaoe:latest
docker run -p 10099:10099 -v /path/to/your/config-template.yaml:/app/config.yaml --name OpenAOE openaoe:latest
```

### From Source Code

```
git clone https://github.com/internlm/OpenAOE
cd OpenAOE
pip install -r openaoe/backend/requirements.txt
python -m openaoe.main -f /path/to/your/config-template.yaml
```

Sources: [chat/openaoe.md:11-82](), [chat/openaoe_zh_cn.md:11-86]()

## Configuration

The configuration file is central to OpenAOE's operation and must be provided at startup. This YAML file contains the necessary information for connecting to different LLM providers.

```mermaid
flowchart LR
    subgraph "Configuration File Structure"
        direction TB
        Config["config-template.yaml"] --> ModelConfigs["Model Configurations"]
        Config --> SystemSettings["System Settings"]
        
        ModelConfigs --> InternLMSettings["InternLM Settings"]
        ModelConfigs --> CommercialSettings["Commercial API Settings"]
        
        InternLMSettings --> APIurl["API URLs"]
        InternLMSettings --> ModelPaths["Model Paths"]
        
        CommercialSettings --> APIKeys["API Keys/Tokens"]
        CommercialSettings --> Endpoints["Endpoint URLs"]
        
        SystemSettings --> PortConfig["Port Configuration"]
        SystemSettings --> LoggingConfig["Logging Configuration"]
    end
```

The configuration template can be found at `openaoe/backend/config/config-template.yaml` in the source repository. You'll need to customize this file with your specific model access details before running OpenAOE.

Key configuration elements include:
- API URLs for accessing models
- API keys and tokens for commercial services
- Model paths for local models
- System configuration settings

Sources: [chat/openaoe.md:84-88](), [chat/openaoe_zh_cn.md:84-86]()

## User Interaction Flow

The following diagram illustrates how a user interacts with multiple LLMs through the OpenAOE interface:

```mermaid
sequenceDiagram
    actor "User" as User
    participant "OpenAOE WebUI" as WebUI
    participant "OpenAOE Backend" as Backend
    participant "InternLM Models" as InternLM
    participant "Commercial LLMs" as CommLLMs
    
    User->>WebUI: Enter prompt/question
    WebUI->>Backend: Send prompt to backend
    Backend->>InternLM: Send prompt to InternLM models
    Backend->>CommLLMs: Send same prompt to commercial LLMs
    InternLM-->>Backend: Return responses
    CommLLMs-->>Backend: Return responses
    Backend-->>WebUI: Aggregate all model responses
    WebUI-->>User: Display responses from all models
    User->>WebUI: Continue conversation
    Note over WebUI,Backend: Conversation history maintained per model
```

This interaction pattern allows users to:
1. Send a single prompt to multiple models simultaneously
2. Compare responses from different models in real-time
3. Engage in ongoing conversations with all models
4. Evaluate model performance for specific tasks

Sources: [chat/openaoe.md:7-9](), [chat/openaoe_zh_cn.md:7-9]()

## Integration with InternLM Ecosystem

OpenAOE integrates with the broader InternLM ecosystem as one of the available interfaces for interacting with InternLM models.

```mermaid
flowchart TB
    subgraph "InternLM Ecosystem"
        direction TB
        Models["InternLM Models"] --> Interfaces["User Interfaces"]
        
        subgraph "User Interfaces"
            Transformers["Hugging Face Transformers"]
            WebDemo["Streamlit Web Demo"]
            OpenAOE["OpenAOE Group Chat"]
            LMDeploy["LMDeploy Interface"]
        end
        
        subgraph "LLM Group Chat"
            OpenAOE --> SingleModel["Single Model View"]
            OpenAOE --> MultiModel["Multi-Model Comparison"]
            OpenAOE --> ThirdParty["Third-Party LLM Integration"]
        end
    end
```

Within the InternLM ecosystem, OpenAOE serves several unique purposes:

1. **Model Comparison Tool**: Allows users to directly compare InternLM models against other commercial and open-source models
2. **Evaluation Framework**: Enables subjective evaluation of model responses across different tasks
3. **Multi-LLM Interface**: Provides a standardized way to interact with multiple LLMs through a single interface

OpenAOE complements other interfaces in the ecosystem like the Transformers interface ([see Interface section](#3.1)) and the Streamlit Web Demo ([see Web Demo section](#3.2)).

Sources: [chat/openaoe.md:7-9](), [chat/openaoe_zh_cn.md:7-9]()

## System Requirements

OpenAOE has the following system requirements:

- Python >= 3.9
- Node.js and npm (only if building the frontend from source)
- Docker (only for Docker-based installation)
- Internet connectivity (for accessing commercial LLM APIs)

For local model inference, appropriate hardware resources (RAM, GPU) are needed based on the models you intend to run.

Sources: [chat/openaoe.md:13-14](), [chat/openaoe_zh_cn.md:17-18]()

## Future Development

The OpenAOE framework is under active development, with continuous improvements being made to enhance its capabilities and model support. The open-source nature of the project allows for community contributions and extensions.

Future development areas may include:
- Support for additional LLM models as they become available
- Enhanced group chat capabilities with model coordination
- Advanced evaluation and comparison features
- Integration with other components of the InternLM ecosystem

Sources: [chat/openaoe.md:7-9](), [chat/openaoe_zh_cn.md:7-9]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/README_zh-CN.md](agent/README_zh-CN.md)
- [agent/requirements.txt](agent/requirements.txt)
- [agent/streaming_inference.py](agent/streaming_inference.py)

</details>



## Purpose and Scope

The Agent System is a framework within the InternLM ecosystem that enables InternLM models to solve complex tasks through tool utilization, particularly focusing on mathematical problem-solving via code execution. This system provides a structured approach for the models to analyze problems, generate Python code for solutions, and return formatted answers. The Agent System demonstrates how InternLM2.5-Chat models can achieve high performance on mathematical reasoning tasks by leveraging programmatic capabilities.

This page documents the architecture, implementation, and usage of the Agent System for solving mathematical problems. For information about other interfaces to InternLM models, see [Web Demo](#3.2) or [PAL Inference](#3.6).

Sources: [agent/README.md:1-17](), [agent/README_zh-CN.md:1-17]()

## System Architecture

The Agent System is built on Lagent, a framework for developing language model agents with tool-using capabilities. The system integrates InternLM models with an IPython interpreter to enable code execution for problem-solving.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "Agent System Components"
        direction TB
        User["User"]
        Prob["Mathematical Problem"]
        Agent["Internlm2Agent"]
        IPython["IPythonInteractiveManager"]
        Protocol["Internlm2Protocol"]
        Result["Solution Result"]
        
        User -->|"inputs"| Prob
        Prob -->|"processed by"| Agent
        Agent -->|"uses"| IPython
        Agent -->|"follows"| Protocol
        IPython -->|"returns"| Result
        Result -->|"formatted for"| User
    end
```

Sources: [agent/streaming_inference.py:507-535](), [agent/README.md:19-26]()

### Component Relationships

```mermaid
classDiagram
    class Internlm2Agent {
        llm
        protocol
        interpreter_executor
        max_turn
        batch_chat()
    }
    
    class ActionExecutor {
        actions
        execute()
    }
    
    class IPythonInteractiveManager {
        max_workers
        ci_lock
        exec()
        reset()
    }
    
    class LLMBackend {
        <<interface>>
        generate()
    }
    
    class LMDeployPipeline {
        path
        model_name
        meta_template
        pipeline_cfg
    }
    
    class HFTransformer {
        path
        meta_template
    }
    
    class Internlm2Protocol {
        meta_prompt
        interpreter_prompt
    }
    
    Internlm2Agent --> ActionExecutor: uses
    ActionExecutor --> IPythonInteractiveManager: contains
    Internlm2Agent --> Internlm2Protocol: follows
    Internlm2Agent --> LLMBackend: uses
    LMDeployPipeline --|> LLMBackend: implements
    HFTransformer --|> LLMBackend: implements
```

Sources: [agent/streaming_inference.py:39-41](), [agent/streaming_inference.py:507-535]()

## Workflow and Functionality

The Agent System enables InternLM models to solve mathematical problems through a multi-turn interaction process involving code generation and execution.

### Problem-Solving Process

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Internlm2Agent"
    participant LLM as "InternLM Model"
    participant Python as "IPythonInteractiveManager"
    participant Evaluator as "MathEvaluator"
    
    User->>Agent: Input math problem
    Agent->>LLM: Forward problem
    LLM->>Agent: Generate reasoning
    Agent->>LLM: Request code solution
    LLM->>Agent: Return Python code
    Agent->>Python: Execute code
    Python->>Agent: Return execution results
    Agent->>LLM: Analyze results
    LLM->>Agent: Generate final answer
    Agent->>User: Return solution
    User->>Evaluator: Submit for evaluation
    Evaluator->>User: Return accuracy score
```

Sources: [agent/streaming_inference.py:538-592]()

### Example Interaction Flow

The following table illustrates a typical interaction flow for solving a mathematical problem:

| Step | Role | Action |
|------|------|--------|
| 1 | User | Inputs a mathematical problem |
| 2 | Model | Analyzes the problem and formulates a solution approach |
| 3 | Model | Generates Python code to solve the problem |
| 4 | IPython | Executes the code and returns the result |
| 5 | Model | Formats the final answer with LaTeX notation |
| 6 | System | Extracts and evaluates the answer |

Sources: [agent/README.md:41-80](), [agent/README_zh-CN.md:41-80]()

## Implementation Details

### Agent Initialization

The Agent System is initialized by creating an instance of `Internlm2Agent` with a language model backend, protocol for interaction, and executor for tools:

```mermaid
flowchart LR
    subgraph "init_agent Function"
        Init["init_agent()"]
        Backend["backend selection"]
        Model["model initialization"]
        Agent["agent creation"]
        
        Init -->|"determines"| Backend
        Backend -->|"configures"| Model
        Model -->|"powers"| Agent
    end
    
    subgraph "Backend Options"
        LMDeploy["LMDeployPipeline"]
        HF["HFTransformer"]
    end
    
    Backend -->|"lmdeploy"| LMDeploy
    Backend -->|"hf"| HF
    
    LMDeploy -->|"creates"| Agent
    HF -->|"creates"| Agent
```

Sources: [agent/streaming_inference.py:507-535]()

### Key Components

1. **Internlm2Agent**: The main agent class that coordinates interactions between the language model and tools.
2. **IPythonInteractiveManager**: Executes Python code generated by the model to solve problems.
3. **Internlm2Protocol**: Defines the communication protocol between the user, model, and tools.
4. **LMDeployPipeline/HFTransformer**: Language model backends for inference.

Sources: [agent/streaming_inference.py:39-41](), [agent/streaming_inference.py:507-535]()

## Usage and Configuration

### Setting Up the Agent System

To use the Agent System for mathematical problem-solving:

1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run inference on the MATH dataset:
   ```bash
   python streaming_inference.py \
     --backend=lmdeploy \
     --model_path=internlm/internlm2_5-7b-chat \
     --tp=1 \
     --temperature=1.0 \
     --top_k=1 \
     --output_path=math_lmdeploy.jsonl \
     --do_eval
   ```

Sources: [agent/README.md:19-37](), [agent/requirements.txt:1-11]()

### Configuration Options

The Agent System supports various configuration options through command-line arguments:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--backend` | Inference framework to use (lmdeploy, hf) | lmdeploy |
| `--model_path` | Path or name to the model | internlm/internlm2-chat-7b |
| `--tp` | Number of tensor parallelism | 1 |
| `--temperature` | Temperature for next token prediction | 0.1 |
| `--top_p` | Parameter for Top-P Sampling | 0.8 |
| `--top_k` | Parameter for Top-K Sampling | 40 |
| `--max_turn` | Maximum interaction rounds | 5 |
| `--max_new_tokens` | Maximum generated tokens | 512 |

Sources: [agent/streaming_inference.py:58-132]()

## Performance and Results

InternLM2.5-Chat demonstrates strong performance on mathematical reasoning tasks when integrated with the code interpreter through the Agent System.

### Benchmark Results on MATH

| Model | Tool-Integrated | MATH Score |
|:-----:|:--------------:|:----------:|
| InternLM2-Chat-7B | ✓ | 45.1 |
| InternLM2-Chat-20B | ✓ | 51.2 |
| InternLM2.5-7B-Chat | ✓ | 63.0 |
| gpt-4-0125-preview | ✗ | 64.2 |

The evaluation process analyzes the model's ability to solve various types of mathematical problems and generates accuracy scores based on correct answers.

Sources: [agent/README.md:8-16](), [agent/streaming_inference.py:594-665]()

## Evaluation System

The Agent System includes a robust evaluation framework for assessing model performance on mathematical problems:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        Input["JSONL Results File"]
        Process["evaluate() Function"]
        Compare["Mathematical Equality Check"]
        Report["Performance Metrics"]
        
        Input -->|"loads"| Process
        Process -->|"performs"| Compare
        Compare -->|"generates"| Report
    end
    
    subgraph "Math Equality Methods"
        Numeric["Numerical Equality"]
        Symbolic["Symbolic Equality"]
    end
    
    Compare -->|"uses"| Numeric
    Compare -->|"uses"| Symbolic
```

The evaluation system supports both numerical equality checking (for direct number comparisons) and symbolic equality checking (for mathematical expressions) to determine if the model's answers are correct.

Sources: [agent/streaming_inference.py:594-665](), [agent/streaming_inference.py:372-504]()

## Practical Applications

The Agent System demonstrates the capability of InternLM models to:

1. Solve complex mathematical problems through step-by-step reasoning
2. Generate and execute code for problem-solving
3. Format results in mathematical notation
4. Provide explanations for the solution process

These capabilities extend beyond mathematics to general data analysis and problem-solving tasks that benefit from programmatic approaches.

Sources: [agent/README.md:7-16](), [agent/README_zh-CN.md:7-16]()

---

# Page: PAL Inference

# PAL Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/lagent.md](agent/lagent.md)
- [agent/lagent_zh-CN.md](agent/lagent_zh-CN.md)
- [agent/pal_inference.md](agent/pal_inference.md)
- [agent/pal_inference.py](agent/pal_inference.py)
- [agent/pal_inference_zh-CN.md](agent/pal_inference_zh-CN.md)

</details>



PAL Inference is a system that enables InternLM models to solve mathematical reasoning problems by generating and executing Python code. PAL (Program-Aided Language) is an approach where language models generate executable code that calculates the answer to a problem, rather than producing the answer directly. This approach is particularly effective for mathematical reasoning tasks where step-by-step calculation is required.

For information about other agent systems in InternLM, see [Agent System](#3.5).

## System Overview

The PAL Inference system takes a mathematical problem as input, prompts a language model to generate Python code that solves the problem, and then executes that code to obtain the answer. It's primarily designed for evaluation on datasets like GSM8K (Grade School Math 8K), which contains grade school math word problems.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User"] -->|"Math Problem"| Prompt["Prompt Construction"]
    end
    
    subgraph "Language Model"
        Prompt -->|"Formatted Prompt"| Model["InternLM Model"]
        Model -->|"Generated Response"| CodeExtractor["Code Extraction"]
    end
    
    subgraph "Code Execution Space"
        CodeExtractor -->|"Python Code"| Executor["Python Interpreter"]
        Executor -->|"Execution Result"| Answer["Numerical Answer"]
    end
    
    Answer -->|"Solution"| User
```

Sources: [agent/pal_inference.py:302-372](), [agent/pal_inference.md:1-5]()

## Core Components

The PAL Inference system consists of several key components that work together:

```mermaid
classDiagram
    class PALInterface {
        +model: AutoModelForCausalLM
        +tokenizer: AutoTokenizer
        +generation_config: GenerationConfig
        +runtime: GenericRuntime
        +generate(prompt): string
        +process_generation_to_code(gens): List[string]
        +run(prompt, time_out): Any
        +execute(code): Any
    }
    
    class GenericRuntime {
        +GLOBAL_DICT: dict
        +LOCAL_DICT: dict
        +HEADERS: List
        +exec_code(code_piece): None
        +eval_code(expr): Any
        +answer: Any
    }
    
    class Timeout {
        +seconds: int
        +error_message: string
        +timeout_handler(signum, frame)
        +__enter__()
        +__exit__(error_type, value, traceback)
    }
    
    class GenerationConfig {
        +max_length: int
        +top_p: float
        +temperature: float
        +do_sample: bool
        +repetition_penalty: float
    }
    
    PALInterface --> GenericRuntime: "uses"
    PALInterface ..> Timeout: "uses for code execution"
    PALInterface --> GenerationConfig: "configured with"
```

Sources: [agent/pal_inference.py:139-146](), [agent/pal_inference.py:272-299](), [agent/pal_inference.py:114-136](), [agent/pal_inference.py:302-376]()

### PALInterface

The `PALInterface` class is the central component that coordinates the entire workflow:

1. It takes a prompt containing a mathematical problem
2. Sends the prompt to the language model to generate code
3. Extracts the code from the model's response
4. Executes the code using the `GenericRuntime`
5. Returns the result

Sources: [agent/pal_inference.py:302-376]()

### GenericRuntime

The `GenericRuntime` class provides the execution environment for the generated Python code. It maintains global and local variable dictionaries and handles the execution of code snippets and evaluation of expressions.

Sources: [agent/pal_inference.py:272-299]()

### Timeout

The `Timeout` class implements a timeout mechanism to prevent infinite loops or long-running code executions by setting a maximum execution time.

Sources: [agent/pal_inference.py:114-136]()

### Generation Process

The code generation process is handled by the `generate_interactive` function, which uses the model to generate code based on the input prompt. This function is responsible for the token-by-token generation with parameters like temperature and top-p sampling.

Sources: [agent/pal_inference.py:149-269]()

## Workflow

The following sequence diagram illustrates the complete workflow of the PAL Inference system:

```mermaid
sequenceDiagram
    participant User
    participant PALInterface as "PALInterface"
    participant Model as "InternLM Model"
    participant CodeExtractor as "Code Extractor"
    participant GenericRuntime as "GenericRuntime"
    participant PythonInterpreter as "Python Interpreter"
    
    User->>PALInterface: run(prompt, time_out)
    PALInterface->>Model: generate(prompt)
    Model-->>PALInterface: generated_response
    PALInterface->>CodeExtractor: process_generation_to_code(response)
    CodeExtractor-->>PALInterface: python_code
    
    PALInterface->>GenericRuntime: execute(code)
    
    activate GenericRuntime
    GenericRuntime->>PythonInterpreter: exec_code(code)
    PythonInterpreter-->>GenericRuntime: execution_result
    GenericRuntime->>PythonInterpreter: eval_code(answer_expr)
    PythonInterpreter-->>GenericRuntime: final_answer
    deactivate GenericRuntime
    
    GenericRuntime-->>PALInterface: answer
    PALInterface-->>User: result
```

Sources: [agent/pal_inference.py:335-351](), [agent/pal_inference.py:360-372]()

## Command-line Interface

The PAL Inference system is primarily designed to be used as a command-line tool with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | Path to the pre-trained LLM | Required |
| `out_dir` | Output folder for generated code | Required |
| `--dataset` | Dataset for code generation | gsm8k |
| `--max_length` | Maximum input token length | 2048 |
| `--top_p` | Probability threshold | 0.8 |
| `--eoh` | End of human token | "" |
| `--eoa` | End of assistant token | "" |
| `--eos` | End of system token | "" |
| `--temperature`, `-t` | Sampling temperature | 1.0 |
| `--time_out` | Maximum execution time (seconds) | 100 |
| `--verbose`, `-v` | Print code error information | Optional |
| `--append`, `-a` | Append output to history | Optional |

Sources: [agent/pal_inference.py:42-111](), [agent/pal_inference.md:7-38]()

### Example Usage

```bash
python tools/pal_inference.py internlm/internlm-chat-7b ./output -v
```

This command runs PAL inference using the InternLM-Chat-7B model, saves outputs to the `./output` directory, and prints error information for failed code executions.

Sources: [agent/pal_inference.md:40-44]()

## Prompt Format

The system uses a specific prompt format with few-shot examples to help the model understand the task. The prompt template includes:

1. System instructions explaining the task
2. Example math problems with their Python solutions
3. The target math problem to be solved

The prompt template is defined in the `PROMPT` constant in the code:

```
<|System|>:You are a helpful assistant which use tools to solve mathematical reasoning questions. The tools you can use are:
PythonExecutor: It can execute Python code. The code must be a function, and the function name must be 'solution'. The example format is as follows:
```python
def solution():
    variable_names_with_real_meaning = func(variable)
    return variable_names_with_real_meaning
```{eos}
<|User|>:{question}{eoh}
<|Bot|>:
```

Sources: [agent/pal_inference.py:402-446]()

## Output Format

The output is saved as a JSON file with each line containing:

- The input question
- The correct answer (target)
- The executed answer from the generated code
- The score (1 if correct, 0 if incorrect)
- The Python code block generated by the model

Example output:

```json
{
    "question": "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?",
    "target": 18.0,
    "answer": 18.0,
    "score": 1,
    "generation": ["```python\ndef solution():\n    eggs_per_day = 16\n    eggs_per_breakfast = 3\n    eggs_per_muffin = 4\n    eggs_used = eggs_per_day - eggs_per_breakfast - eggs_per_muffin\n    eggs_sold = eggs_used\n    price_per_egg = 2\n    eggs_made = eggs_sold * price_per_egg\n    result = eggs_made\n    return result\n```"]
}
```

Sources: [agent/pal_inference.md:46-56](), [agent/pal_inference.py:487-508]()

## Performance

The PAL approach significantly improves the performance of InternLM on mathematical reasoning tasks. On the GSM8K dataset:

| Method | InternLM-Chat-7B |
|--------|------------------|
| w/o tool | 34.5% |
| w tool | 39.2% |

This represents a ~13.6% relative improvement when using the PAL approach compared to using the model without tool assistance.

Sources: [agent/pal_inference.md:58-63](), [agent/pal_inference_zh-CN.md:58-63]()

---

# Page: Development and Training

# Development and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/lmdeploy.md](chat/lmdeploy.md)
- [chat/lmdeploy_zh_cn.md](chat/lmdeploy_zh_cn.md)
- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [requirements.txt](requirements.txt)
- [tools/README.md](tools/README.md)
- [tools/convert2llama.py](tools/convert2llama.py)

</details>



This document covers the essential components, workflows, and tools for developing and training InternLM models. It provides technical guidance for users who want to understand the training process, fine-tune existing models, or convert models between different formats. For information about using pre-trained models, see [Usage and Interfaces](#3).

## Development and Training Framework

InternLM models can be developed and trained using specialized tools that target different use cases and scales. This section outlines the primary frameworks available in the ecosystem.

### Development Tool Overview

```mermaid
flowchart TD
    InternEvo["InternEvo Framework"] --> PreTraining["Pre-training"]
    XTuner["XTuner"] --> FineTuning["Fine-tuning"]
    Convert2llama["tools/convert2llama.py"] --> ModelConversion["Model Format Conversion"]
    
    PreTraining --> InternLMModels["InternLM Models"]
    FineTuning --> InternLMModels
    InternLMModels --> ModelConversion --> LlamaFormat["LLaMA Format Models"]
```

*Diagram: Key development tools in the InternLM ecosystem*

Sources: [finetune/README.md](), [tools/README.md]()

The InternLM development workflow typically involves:

1. **Pre-training** with InternEvo for building large-scale foundational models
2. **Fine-tuning** with XTuner to adapt models for specific tasks or to improve performance
3. **Model conversion** with tools like `convert2llama.py` to transform models into compatible formats

## Fine-tuning with XTuner

[XTuner](https://github.com/InternLM/xtuner) is the recommended tool for fine-tuning InternLM models. It offers efficient, flexible fine-tuning capabilities with minimal computational requirements.

### Key Features

- Fine-tune 7B models on a single 8GB GPU or larger models (70B+) across multiple nodes
- Support for various fine-tuning techniques including QLoRA, LoRA, and full-parameter tuning
- Integration with DeepSpeed for advanced optimization strategies
- Seamless compatibility with deployment (LMDeploy) and evaluation tools (OpenCompass)

### Installation

```bash
# Create a Python 3.10 environment
conda create --name xtuner-env python=3.10 -y
conda activate xtuner-env

# Install XTuner with DeepSpeed integration
pip install -U 'xtuner[deepspeed]>=0.1.22'
```

### Fine-tuning Workflow

The XTuner fine-tuning workflow follows a clear progression from configuration to deployment:

```mermaid
flowchart LR
    ConfigPhase["Configuration Phase"] --> TrainingPhase["Training Phase"] --> ConversionPhase["Conversion Phase"] --> UsagePhase["Usage Phase"]
    
    ConfigPhase --- ListConfig["xtuner list-cfg -p internlm2"]
    ConfigPhase --- CopyConfig["xtuner copy-cfg CONFIG_NAME SAVE_PATH"]
    TrainingPhase --- Train["xtuner train CONFIG_NAME_OR_PATH --deepspeed deepspeed_zero2"]
    ConversionPhase --- Convert["xtuner convert pth_to_hf CONFIG_NAME_OR_PATH PTH SAVE_PATH"]
    UsagePhase --- Chat["xtuner chat NAME_OR_PATH_TO_LLM --prompt-template internlm2_chat"]
```

*Diagram: The XTuner fine-tuning pipeline*

Sources: [finetune/README.md:36-88]()

#### Configuration Phase

1. List available configuration templates:
   ```bash
   xtuner list-cfg -p internlm2
   ```

2. Copy and customize a configuration:
   ```bash
   xtuner copy-cfg CONFIG_NAME SAVE_PATH
   ```

#### Training Phase

Start the fine-tuning process:
```bash
# Single GPU
xtuner train CONFIG_NAME_OR_PATH --deepspeed deepspeed_zero2

# Multiple GPUs with distributed training
NPROC_PER_NODE=NUM_GPUS xtuner train CONFIG_NAME_OR_PATH --deepspeed deepspeed_zero2

# SLURM environment
srun SRUN_ARGS xtuner train CONFIG_NAME_OR_PATH --launcher slurm --deepspeed deepspeed_zero2
```

The `--deepspeed` argument enables DeepSpeed optimizations like ZeRO-1, ZeRO-2, or ZeRO-3.

#### Conversion Phase

After training, convert the saved PTH model to a HuggingFace-compatible format:
```bash
xtuner convert pth_to_hf CONFIG_NAME_OR_PATH PTH SAVE_PATH
```

#### Usage Phase

Test your fine-tuned model with the built-in chat interface:
```bash
xtuner chat NAME_OR_PATH_TO_LLM --prompt-template internlm2_chat
```

Sources: [finetune/README.md:36-88]()

## Pre-training with InternEvo

[InternEvo](https://github.com/InternLM/InternEvo/) is a powerful training framework designed for large-scale pre-training and fine-tuning of foundation models. It's particularly useful for training larger models or when you need more control over the training process than what XTuner provides.

This section is currently under development. For the latest information, please refer to the InternEvo repository.

Sources: [finetune/README.md:90-92]()

## Model Conversion Tools

InternLM provides tools for converting models between different formats to ensure compatibility with various deployment options and toolkits.

### Converting InternLM2 to LLaMA Format

The `convert2llama.py` script allows you to convert InternLM2 models in HuggingFace format to LLaMA-compatible models in HuggingFace format. This conversion is useful for integration with tools that are specifically designed for LLaMA models.

```mermaid
flowchart TD
    InternLM2["InternLM2 HF Format"] --> ConvertFunction["convert() function"]
    ConvertFunction --> LoadWeights["weight_load() function"]
    LoadWeights --> TransformWeights["Weight Transformation"]
    TransformWeights --> SaveOutput["Save Transformed Model"]
    
    TransformWeights --- SplitWQKV["Split WQKV matrices (lines 92-109)"]
    TransformWeights --- RenameKeys["Rename keys to LLaMA format (lines 111-132)"]
    SaveOutput --- SaveState["Save weights (lines 140-147)"]
    SaveOutput --- SaveTokenizer["Save tokenizer (line 156)"]
    SaveOutput --- SaveConfig["save_conifg() function (line 160)"]
```

*Diagram: Weight transformation flow in convert2llama.py*

Sources: [tools/convert2llama.py:53-162]()

#### Key Transformations

The conversion process performs several key transformations:

1. **Weight Matrix Splitting**: InternLM2 uses a single `WQKV` matrix for efficiency, which is split into separate `WQ`, `WK`, and `WV` matrices for LLaMA compatibility [tools/convert2llama.py:92-109]()

2. **Key Renaming**: Attention and feed-forward keys are renamed to match LLaMA's naming conventions [tools/convert2llama.py:111-132]()

3. **Configuration Adaptation**: Model configuration is adapted to be compatible with LLaMA standards [tools/convert2llama.py:34-50]()

#### Usage

```bash
python tools/convert2llama.py --src /path/to/internlm2/ckpt --tgt /path/to/target/ckpt
```

The script processes each model file, converting the weights and saving them in LLaMA-compatible format, along with the tokenizer and configuration.

#### Performance Note

While conversion to LLaMA format provides compatibility benefits, it's worth noting that InternLM2's native format is optimized for training efficiency. The integrated `WQKV` matrix design offers approximately a 5% speed increase during training compared to separate matrices, which can lead to significant cost savings in large-scale training scenarios.

Sources: [tools/README.md:1-16](), [tools/convert2llama.py:1-178]()

## NPU Support

InternLM provides support for training and inference on Neural Processing Units (NPUs). This section covers configuration and optimization for NPU-based training.

This section is currently under development. Future updates will include details on NPU-specific configurations, best practices, and performance optimizations.

## Integration with Deployment Tools

After training or fine-tuning a model, you'll likely want to deploy it for inference. InternLM models can be deployed using various tools, with [LMDeploy](https://github.com/InternLM/lmdeploy) being the recommended option for efficient serving.

### LMDeploy Integration

LMDeploy provides efficient model deployment capabilities with support for features like:

- Offline batch processing for efficient inference
- Dynamic ntk support for processing texts up to 200K tokens in length
- REST API server deployment with OpenAI-compatible endpoints

Basic usage example:

```python
from lmdeploy import pipeline
pipe = pipeline("internlm/internlm2_5-7b-chat")
response = pipe(["Hi, pls intro yourself", "Shanghai is"])
print(response)
```

For more information about deployment options, see [LMDeploy for Inference](#3.3).

Sources: [chat/lmdeploy.md:1-59](), [chat/lmdeploy_zh_cn.md:1-59]()

## Summary

The InternLM development and training ecosystem offers comprehensive tools for every stage of the model lifecycle:

| Tool | Primary Use | Key Features |
|------|-------------|--------------|
| InternEvo | Pre-training and large-scale fine-tuning | Supports large-scale distributed training |
| XTuner | Efficient fine-tuning | Low resource requirements, supports QLoRA, LoRA, and full-parameter fine-tuning |
| convert2llama.py | Model format conversion | Converts InternLM2 models to LLaMA format |
| LMDeploy | Model deployment | Efficient serving with API compatibility |

By leveraging these tools, you can develop, train, fine-tune, and deploy InternLM models for a wide range of applications.

---

# Page: Fine-tuning with XTuner

# Fine-tuning with XTuner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/lmdeploy.md](chat/lmdeploy.md)
- [chat/lmdeploy_zh_cn.md](chat/lmdeploy_zh_cn.md)
- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides comprehensive guidance on fine-tuning InternLM models using XTuner, a lightweight yet powerful toolkit specifically designed for efficient fine-tuning of large language models (LLMs) and visual language models (VLMs). For information about large-scale training with InternEvo, see [Training Ecosystem](#5.1).

Sources: [finetune/README.md:5-9](), [finetune/README_zh-CN.md:5-9]()

## Overview of XTuner

XTuner is a toolkit that enables efficient fine-tuning of InternLM models with minimal computational resources while maintaining high performance. It integrates with the broader InternLM ecosystem and supports various training algorithms.

```mermaid
graph TB
    subgraph "Fine-tuning with XTuner"
        InternLM["InternLM Models"]
        XTuner["XTuner Fine-tuning"]
        DeepSpeed["DeepSpeed Optimization"]
        LMDeploy["LMDeploy Deployment"]
        OpenCompass["OpenCompass Evaluation"]
        VLMEvalKit["VLMEvalKit"]
    end
    
    InternLM --> XTuner
    XTuner --> InternLM
    DeepSpeed --> XTuner
    
    XTuner --> LMDeploy
    XTuner --> OpenCompass
    XTuner --> VLMEvalKit
```

### Key Features

- Fine-tune InternLM models on hardware with as little as 8GB GPU memory
- Support for multi-node training of models exceeding 70B parameters
- Multiple fine-tuning algorithms:
  - QLoRA (Quantized Low-Rank Adaptation)
  - LoRA (Low-Rank Adaptation)
  - Full-parameter fine-tuning
- Integration with DeepSpeed for training optimization using ZeRO techniques
- Seamless integration with deployment tools (LMDeploy) and evaluation frameworks (OpenCompass, VLMEvalKit)

Sources: [finetune/README.md:14-18](), [finetune/README_zh-CN.md:14-18]()

## Installation

XTuner requires Python 3.10 or later. Follow these steps to install XTuner with DeepSpeed integration:

1. Create a Python virtual environment:
   ```bash
   conda create --name xtuner-env python=3.10 -y
   conda activate xtuner-env
   ```

2. Install XTuner with DeepSpeed support:
   ```bash
   pip install -U 'xtuner[deepspeed]>=0.1.22'
   ```

Sources: [finetune/README.md:22-33](), [finetune/README_zh-CN.md:22-33]()

## Fine-tuning Workflow

The XTuner fine-tuning process follows a three-step workflow: configuration, training, and model conversion.

```mermaid
flowchart LR
    subgraph "XTuner Workflow"
        direction LR
        A["1. Prepare Config"] --> B["2. Train Model"]
        B --> C["3. Convert Model"]
    end
    
    A --> A1["xtuner list-cfg -p internlm2"]
    A --> A2["xtuner copy-cfg CONFIG_NAME SAVE_PATH"]
    
    B --> B1["Single GPU: xtuner train CONFIG_NAME"]
    B --> B2["Multi-GPU: NPROC_PER_NODE=N xtuner train CONFIG_NAME"]
    B --> B3["SLURM: srun xtuner train CONFIG_NAME --launcher slurm"]
    
    C --> D["xtuner convert pth_to_hf CONFIG PTH SAVE_PATH"]
    
    D --> E["Deployment & Usage"]
```

### Step 1: Prepare Configuration

XTuner provides ready-to-use configurations for fine-tuning different InternLM models. You can list all available configurations for InternLM2 with:

```bash
xtuner list-cfg -p internlm2
```

If the pre-defined configurations don't meet your requirements, you can customize them:

```bash
xtuner copy-cfg CONFIG_NAME SAVE_PATH
vi SAVE_PATH/CONFIG_NAME_copy.py
```

Sources: [finetune/README.md:39-50](), [finetune/README_zh-CN.md:37-48]()

### Step 2: Start Fine-tuning

With your configuration ready, you can start the fine-tuning process:

```bash
xtuner train CONFIG_NAME_OR_PATH
```

For example, to fine-tune InternLM2.5-Chat-7B on the oasst1 dataset using QLoRA:

```bash
# Single GPU
xtuner train internlm2_5_chat_7b_qlora_oasst1_e3 --deepspeed deepspeed_zero2

# Multiple GPUs with distributed training
NPROC_PER_NODE=${GPU_NUM} xtuner train internlm2_5_chat_7b_qlora_oasst1_e3 --deepspeed deepspeed_zero2

# Using SLURM for cluster training
srun ${SRUN_ARGS} xtuner train internlm2_5_chat_7b_qlora_oasst1_e3 --launcher slurm --deepspeed deepspeed_zero2
```

The `--deepspeed` flag enables DeepSpeed optimizations with strategies like ZeRO-1, ZeRO-2, or ZeRO-3. Remove this flag if you don't want to use DeepSpeed.

Sources: [finetune/README.md:52-68](), [finetune/README_zh-CN.md:50-66]()

### Step 3: Convert the Model

After training, convert the saved checkpoint (PTH format) to the HuggingFace format for ease of use:

```bash
xtuner convert pth_to_hf CONFIG_NAME_OR_PATH PTH_FILE_OR_DIR SAVE_PATH
```

Sources: [finetune/README.md:70-74](), [finetune/README_zh-CN.md:68-72]()

## Fine-tuning Methods

XTuner supports multiple fine-tuning approaches, each with different trade-offs between performance, memory efficiency, and computational requirements.

```mermaid
graph TD
    FT["XTuner Fine-tuning Methods"]
    FT --> Full["full-parameter"]
    FT --> LoRA["LoRA"]
    FT --> QLoRA["QLoRA"]
    
    Full --> FullDesc["- Updates all model weights\n- High memory requirements\n- Optimal performance"]
    
    LoRA --> LoRADesc["- Freezes pretrained weights\n- Adds trainable rank decomposition matrices\n- Reduced memory footprint"]
    
    QLoRA --> QLoRADesc["- Quantizes model to 4-bit\n- Adds trainable LoRA adapters\n- Minimal memory requirements (8GB GPU)"]
```

### QLoRA (Quantized Low-Rank Adaptation)

QLoRA quantizes the pre-trained model weights to 4-bit precision while keeping trainable LoRA adapters in 16-bit precision. This dramatically reduces memory usage, enabling fine-tuning of 7B parameter models on consumer GPUs with as little as 8GB VRAM.

### LoRA (Low-Rank Adaptation)

LoRA freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the model. This significantly reduces the number of trainable parameters, enabling efficient fine-tuning with reduced memory requirements.

### Full-parameter Fine-tuning

This traditional approach updates all model parameters during training. While it provides optimal performance, it requires substantial GPU memory and computational resources, making it practical only for smaller models or when using advanced techniques like model parallelism.

Sources: [finetune/README.md:14-16](), [finetune/README_zh-CN.md:14-16]()

## Using Fine-tuned Models

After fine-tuning and converting your model, you can use XTuner's built-in chat interface to interact with it:

```bash
xtuner chat NAME_OR_PATH_TO_LLM [optional arguments]
```

For example, to chat with the original InternLM2.5-Chat-7B model:

```bash
xtuner chat internlm/internlm2_5-chat-7b --prompt-template internlm2_chat
```

Or, to chat with your fine-tuned model:

```bash
xtuner chat PATH_TO_YOUR_CONVERTED_MODEL --prompt-template internlm2_chat
```

Sources: [finetune/README.md:76-88](), [finetune/README_zh-CN.md:74-88]()

## Integration with Other Tools

XTuner integrates seamlessly with other components in the InternLM ecosystem:

### LMDeploy for Inference and Deployment

After fine-tuning your model, you can deploy it using LMDeploy for efficient inference:

```bash
# Install LMDeploy
pip install lmdeploy>=0.2.1

# Start API server with your fine-tuned model
lmdeploy serve api_server PATH_TO_YOUR_CONVERTED_MODEL

# Connect to the server for inference
lmdeploy serve api_client http://0.0.0.0:23333
```

Alternatively, you can use the Python API for batch inference:

```python
from lmdeploy import pipeline
pipe = pipeline("PATH_TO_YOUR_CONVERTED_MODEL")
response = pipe(["Hi, please introduce yourself", "Shanghai is"])
print(response)
```

Sources: [chat/lmdeploy.md:9-26](), [chat/lmdeploy_zh_cn.md:9-26]()

### OpenCompass for Evaluation

You can evaluate your fine-tuned model's performance using OpenCompass, a comprehensive evaluation framework for LLMs.

### VLMEvalKit for Visual Language Models

For multimodal models, VLMEvalKit provides specialized evaluation tools.

Sources: [finetune/README.md:18](), [finetune/README_zh-CN.md:18]()

## Best Practices and Optimization Tips

When fine-tuning InternLM models with XTuner, consider these optimization strategies:

1. **Memory optimization:**
   - Use QLoRA for large models on limited hardware
   - Enable DeepSpeed with appropriate ZeRO optimization level
   - Reduce batch size and implement gradient accumulation if needed

2. **Performance optimization:**
   - Experiment with different LoRA ranks (typically 8, 16, or 32)
   - Adjust learning rate for your specific use case
   - Fine-tune the number of training epochs

3. **Multi-node training:**
   - For very large models (>70B parameters), use SLURM with multiple nodes
   - Configure DeepSpeed ZeRO-3 for maximum memory efficiency

Sources: [finetune/README.md:15](), [finetune/README_zh-CN.md:15]()

## Comparison of Training Options

| Approach | Memory Requirements | Training Speed | Performance | Use Case |
|----------|---------------------|----------------|-------------|----------|
| QLoRA | Very Low (8GB+) | Medium | Good | Consumer GPUs, large models |
| LoRA | Low to Medium | Fast | Better | Mid-range hardware |
| Full Fine-tuning | High | Slow | Best | High-end hardware, small models |
| DeepSpeed ZeRO-3 | Medium | Medium | Best | Multi-GPU/node setups |

Sources: [finetune/README.md:14-16](), [finetune/README_zh-CN.md:14-16]()

## Technical Implementation Details

XTuner manages the complexity of fine-tuning by providing a simplified interface while handling the technical details under the hood. The system orchestrates model loading, optimization strategy selection, training loop management, and model conversion.

When using the QLoRA approach, XTuner quantizes the model (typically to 4-bit precision) and adds trainable LoRA adapters at key attention layers. The QLoRA technique allows for fine-tuning large models on consumer hardware that would otherwise be impossible due to memory constraints.

Sources: [finetune/README.md:14-16](), [finetune/README_zh-CN.md:14-16]()

## Conclusion

XTuner provides a flexible and efficient framework for fine-tuning InternLM models across a wide range of hardware configurations. By supporting techniques like QLoRA and DeepSpeed integration, XTuner makes it possible to fine-tune large language models on consumer hardware while maintaining good performance. The integration with the broader InternLM ecosystem ensures that fine-tuned models can be easily deployed and evaluated.

---

# Page: Model Conversion Tools

# Model Conversion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/README.md](tools/README.md)
- [tools/convert2llama.py](tools/convert2llama.py)

</details>



## Purpose and Scope

This page documents the tools available in the InternLM repository for converting between different model formats. Currently, the primary tool is `convert2llama.py`, which transforms InternLM2 models in Hugging Face format into LLaMA-compatible models, enabling compatibility with various frameworks and inference engines in the LLaMA ecosystem.

## Convert2LLaMA Tool

The `convert2llama.py` script provides a straightforward way to convert InternLM2 models to the LLaMA format, allowing users to leverage the broader ecosystem of tools and optimizations built for LLaMA models.

### How It Works

The conversion process performs several key transformations:

1. Loads the InternLM2 model configuration and weights
2. Checks compatibility (models with bias cannot be converted)
3. Transforms weight matrices, particularly splitting the combined attention weights
4. Renames parameters to match LLaMA's naming conventions
5. Saves the converted model, configuration, and tokenizer

```mermaid
flowchart TD
    A["InternLM2 Checkpoint"] --> B["Load Configuration"]
    B --> C{"Compatibility Check"}
    C -- "Compatible" --> D["Load Weights"]
    C -- "Incompatible" --> E["Error: Cannot convert models with bias"]
    D --> F["Transform Parameters"]
    F --> G["Save Configuration"]
    F --> H["Save Tokenizer"]
    F --> I["Save Transformed Weights"]
    G & H & I --> J["LLaMA-Compatible Checkpoint"]
```

**Conversion Workflow Diagram**

Sources: [tools/convert2llama.py:53-162]()

### Weight Transformation Details

The most significant transformation occurs in the attention mechanism. InternLM2 uses a combined `wqkv` weight matrix for efficiency, while LLaMA uses separate matrices for query, key, and value projections.

```mermaid
flowchart LR
    subgraph "InternLM2 Format"
        A1["wqkv weight"]
        A2["attention.wo"]
        A3["feed_forward.w1"]
        A4["feed_forward.w2"]
        A5["feed_forward.w3"]
        A6["attention_norm"]
        A7["ffn_norm"]
        A8["tok_embeddings"]
        A9["output"]
    end
    
    subgraph "LLaMA Format"
        B1["self_attn.q_proj"]
        B2["self_attn.k_proj"]
        B3["self_attn.v_proj"]
        B4["self_attn.o_proj"]
        B5["mlp.gate_proj"]
        B6["mlp.down_proj"]
        B7["mlp.up_proj"]
        B8["input_layernorm"]
        B9["post_attention_layernorm"]
        B10["model.embed_tokens.weight"]
        B11["lm_head.weight"]
    end
    
    A1 --> B1 & B2 & B3
    A2 --> B4
    A3 --> B5
    A4 --> B6
    A5 --> B7
    A6 --> B8
    A7 --> B9
    A8 --> B10
    A9 --> B11
```

**Weight Mapping Diagram**

Sources: [tools/convert2llama.py:90-134]()

The transformation of the attention weights involves:

1. Reshaping the `wqkv` matrix into a 4D tensor
2. Splitting it into separate query, key, and value matrices
3. Reshaping each resulting matrix back to the format expected by LLaMA

For grouped-query attention, the system properly handles the mapping between InternLM2's implementation and LLaMA's expected format.

### Parameter Mapping Table

| InternLM2 Parameter | LLaMA Parameter |
|---------------------|-----------------|
| `wqkv` | Split into `self_attn.q_proj`, `self_attn.k_proj`, `self_attn.v_proj` |
| `attention.wo` | `self_attn.o_proj` |
| `feed_forward.w1` | `mlp.gate_proj` |
| `feed_forward.w2` | `mlp.down_proj` |
| `feed_forward.w3` | `mlp.up_proj` |
| `attention_norm` | `input_layernorm` |
| `ffn_norm` | `post_attention_layernorm` |
| `tok_embeddings` | `model.embed_tokens.weight` |
| `output` | `lm_head.weight` |

Sources: [tools/convert2llama.py:90-134]()

## Usage Instructions

To convert an InternLM2 model to LLaMA format, use the following command:

```
python convert2llama.py --src /path/to/internlm2/ckpt --tgt /path/to/target/ckpt
```

Where:
- `--src` specifies the path to the InternLM2 checkpoint directory
- `--tgt` specifies the destination path for the converted LLaMA checkpoint

Sources: [tools/README.md:9-11](), [tools/convert2llama.py:165-178]()

## Performance Considerations

While conversion to LLaMA format enables broader compatibility, there are performance tradeoffs to consider:

- InternLM2's native format with the combined `Wqkv` matrix is approximately **5% faster** during training compared to LLaMA's separate matrices
- For performance-critical applications, particularly during resource-intensive pre-training, using the native InternLM2 format is recommended

Sources: [tools/README.md:13-15]()

## Supported File Formats

The conversion tool supports both PyTorch binary (`.bin`) and SafeTensors (`.safetensors`) formats:

- For PyTorch binary files, the tool uses `torch.load()` and `torch.save()`
- For SafeTensors files, the tool uses the SafeTensors library's `safe_open()` and `save_file()` functions

The tool automatically detects and preserves the original file format during conversion.

Sources: [tools/convert2llama.py:12-31](), [tools/convert2llama.py:81-147]()

---

# Page: NPU Support

# NPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/npu/lf_training_loss_compare.png](assets/npu/lf_training_loss_compare.png)
- [assets/npu/lf_training_loss_npu.png](assets/npu/lf_training_loss_npu.png)
- [assets/npu/openmind_fused_ops.png](assets/npu/openmind_fused_ops.png)
- [assets/npu/openmind_train_loss_compare.png](assets/npu/openmind_train_loss_compare.png)
- [assets/npu/openmind_train_memory.png](assets/npu/openmind_train_memory.png)
- [assets/npu/xtuner_training_loss_compare.png](assets/npu/xtuner_training_loss_compare.png)
- [ecosystem/README_npu.md](ecosystem/README_npu.md)
- [ecosystem/README_npu_zh-CN.md](ecosystem/README_npu_zh-CN.md)

</details>



This page documents the support for running InternLM models on Ascend Neural Processing Units (NPUs), covering both training and inference workflows. It details the environment setup, supported frameworks, and performance considerations when using InternLM models with Ascend NPUs.

## Overview

InternLM provides native support for Ascend NPUs through various frameworks, enabling efficient training, fine-tuning, and inference. Currently, the InternLM3-8B-Instruct model is supported on NPU.

```mermaid
flowchart TB
    subgraph "NPU Support Overview"
        Model["InternLM3-8B-Instruct"]
        
        subgraph "Training & Fine-tuning"
            Xtuner["XTuner (LoRA)"]
            LLamaFactory["LLaMA-Factory (Full/LoRA)"]
            OpenMind["openMind (Full/LoRA/QLoRA)"]
        end
        
        subgraph "Inference"
            Transformers["Hugging Face Transformers"]
            LLamaFactoryInf["LLaMA-Factory"]
            OpenMindInf["openMind"]
        end
        
        Model --> Xtuner
        Model --> LLamaFactory
        Model --> OpenMind
        Model --> Transformers
        Model --> LLamaFactoryInf
        Model --> OpenMindInf
    end
```

Sources: [ecosystem/README_npu.md:36-47](), [ecosystem/README_npu.md:42-48]()

## Environment Setup

### Installing Ascend CANN Toolkit and Kernels

Before using InternLM models on NPU, you need to install the Ascend CANN Toolkit and Kernels:

```bash
# Replace the URL with the URL corresponding to the CANN version and device model
# Install CANN Toolkit
wget https://ascend-repo.obs.cn-east-2.myhuaweicloud.com/Milan-ASL/Milan-ASL%20V100R001C17SPC701/Ascend-cann-toolkit_8.0.RC1.alpha001_linux-"$(uname -i)".run
bash Ascend-cann-toolkit_8.0.RC1.alpha001_linux-"$(uname -i)".run --install

# Install CANN Kernels
wget https://ascend-repo.obs.cn-east-2.myhuaweicloud.com/Milan-ASL/Milan-ASL%20V100R001C17SPC701/Ascend-cann-kernels-910b_8.0.RC1.alpha001_linux.run
bash Ascend-cann-kernels-910b_8.0.RC1.alpha001_linux.run --install

# Set environment variables
source /usr/local/Ascend/ascend-toolkit/set_env.sh
```

Sources: [ecosystem/README_npu.md:50-68]()

## Supported Frameworks

InternLM models can be used with various frameworks on Ascend NPU. This section details the setup and usage of each framework.

```mermaid
flowchart LR
    subgraph "Ascend NPU"
        NPU["Ascend NPU"]
    end
    
    subgraph "Frameworks"
        XT["XTuner"]
        LF["LLaMA-Factory"]
        HF["Transformers"]
        OM["openMind"]
    end
    
    subgraph "Features"
        Train["Training"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["QLoRA Fine-tuning"]
        Inference["Inference"]
    end
    
    NPU --> XT
    NPU --> LF
    NPU --> HF
    NPU --> OM
    
    XT --> LoRA
    XT --> Inference
    
    LF --> Train
    LF --> LoRA
    LF --> Inference
    
    HF --> Inference
    
    OM --> Train
    OM --> LoRA
    OM --> QLoRA
    OM --> Inference
```

Sources: [ecosystem/README_npu.md:70-370]()

### XTuner

XTuner supports LoRA fine-tuning and inference of InternLM models on Ascend NPUs.

#### Installation

```bash
git clone https://github.com/InternLM/xtuner.git
cd xtuner
```

Modify `requirements/runtime.txt` with the following changes:

```text
bitsandbytes==0.42.0
torchvision==0.19.0
numpy==1.26.4
```

Then install XTuner:

```bash
pip install -e '.[all]'
```

**Note**: Ensure that the `torch` version is compatible with the `torch_npu` version.

Sources: [ecosystem/README_npu.md:70-96]()

#### LoRA Fine-tuning

To fine-tune InternLM3-8B-Instruct with LoRA using XTuner:

1. Create a configuration file:

```bash
xtuner copy-cfg internlm2_5_chat_7b_qlora_oasst1_e3 .
mv internlm2_5_chat_7b_qlora_oasst1_e3_copy.py internlm3_8b_instruct_lora_oasst1_e10.py
```

2. Modify the configuration file to use the InternLM3 model:

```python
pretrained_model_name_or_path = 'internlm/internlm3-8b-instruct'
max_epochs = 10
# ... additional configuration ...
```

3. Start fine-tuning:

```bash
NPROC_PER_NODE=8 xtuner train internlm3_8b_instruct_lora_oasst1_e10.py --deepspeed deepspeed_zero2
```

Sources: [ecosystem/README_npu.md:98-138]()

#### Converting and Merging Models

After fine-tuning, convert and merge your models:

```bash
# Convert to HF format
xtuner convert pth_to_hf internlm3_8b_instruct_lora_oasst1_e10.py ./work_dirs/internlm3_8b_instruct_lora_oasst1_e10/iter_xxx.pth ./work_dirs/convert_output

# Merge with the original model
xtuner convert merge $model_path ./work_dirs/convert_output ./work_dirs/merge_output --max-shard-size 2GB

# Chat with the merged model
cp path_to_your_model/modeling_internlm3.py ./work_dirs/merge_output
xtuner chat ./work_dirs/merge_output --prompt-template internlm2_chat
```

Sources: [ecosystem/README_npu.md:145-168]()

### LLaMA-Factory

LLaMA-Factory supports both inference and full parameter fine-tuning of InternLM models on Ascend NPUs.

#### Installation

```bash
git clone --depth 1 https://github.com/hiyouga/LLaMA-Factory.git
cd LLaMA-Factory
pip install -e ".[torch-npu,metrics]"
```

Sources: [ecosystem/README_npu.md:170-178]()

#### Inference

1. Create an inference configuration file:

```yaml
model_name_or_path: xxx # Support only local loading. Set this parameter to the local weight path of InternLM3-8B-Instruct.
trust_remote_code: true
template: intern3
```

2. Run inference:

```bash
llamafactory-cli chat examples/inference/internlm3_8b_instruct.yaml
```

Sources: [ecosystem/README_npu.md:180-194]()

#### Fine-tuning

1. Create a fine-tuning configuration file:

```yaml
### model
model_name_or_path: xxx # Support only local loading. Set this parameter to the local weight path of InternLM3-8B-Instruct.
trust_remote_code: true

### method
stage: sft
do_train: true
finetuning_type: full
deepspeed: examples/deepspeed/ds_z3_config.json

# ... additional configuration ...
```

2. Start fine-tuning:

```bash
llamafactory-cli train examples/train_full/internlm3_8b_instruct_full_sft.yaml
```

Sources: [ecosystem/README_npu.md:196-247]()

### Transformers

Hugging Face Transformers can be used for inference of InternLM models on Ascend NPUs.

Create an inference script:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
# Set `torch_dtype=torch.float16` to load model in float16, otherwise it will be loaded as float32 and might cause OOM Error.
model = AutoModelForCausalLM.from_pretrained(model_dir, trust_remote_code=True, torch_dtype=torch.float16).npu()
model = model.eval()

# ... rest of the script for tokenization and generation ...
```

Run the inference script:

```bash
python inference_internlm3_instruct_8b.py
```

Sources: [ecosystem/README_npu.md:259-301]()

### openMind Library

The openMind Library is an open-source suite that natively supports fine-tuning, inference, evaluation, and deployment of large language models on Ascend NPUs.

#### Installation

```bash
git clone -b dev https://gitee.com/ascend/openmind.git
cd openmind
pip install -e .[pt]
```

Sources: [ecosystem/README_npu.md:303-321]()

#### Fine-tuning

Start fine-tuning with openMind:

```bash
openmind-cli train examples/internlm3/train_sft_full_internlm3.yaml
```

Sources: [ecosystem/README_npu.md:323-329]()

#### Inference

Run inference with openMind:

```bash
openmind-cli run Intern/internlm3-8b-instruct --task text-generation --input '{"text_inputs":"What is AI?","max_length":512}' --trust_remote_code 1
```

Sources: [ecosystem/README_npu.md:361-368]()

## Performance Characteristics

Using Ascend NPUs for InternLM models offers various performance benefits. This section highlights key performance characteristics observed when using different frameworks.

### Accuracy Comparison

When comparing the training loss between NPU and GPU implementations, the average relative error is within 2%, demonstrating that the NPU implementation maintains model accuracy.

![NPU vs GPU Training Loss](../assets/npu/openmind_train_loss_compare.png)

Sources: [ecosystem/README_npu.md:331-341](), [ecosystem/README_npu.md:142-143](), [ecosystem/README_npu.md:252-257]()

### Memory Optimization

Using different fine-tuning approaches like QLoRA can significantly reduce device memory usage on NPUs. QLoRA fine-tuning can reduce memory consumption by approximately 40% compared to full parameter fine-tuning.

![Memory Consumption](../assets/npu/openmind_train_memory.png)

Sources: [ecosystem/README_npu.md:342-348]()

### Performance with Fused Operators

The openMind Library automatically enables Ascend NPU fused operators during training, leading to performance improvements without requiring manual code modifications.

![Training Samples per Second](../assets/npu/openmind_fused_ops.png)

Sources: [ecosystem/README_npu.md:349-357]()

## Framework Comparison

The table below compares the features available in each framework when using InternLM models on Ascend NPUs:

| Framework | Full Fine-tuning | LoRA | QLoRA | Inference | Automatic Fused Operators |
|-----------|-----------------|------|-------|-----------|---------------------------|
| XTuner | ❌ | ✅ | ❌ | ✅ | ❌ |
| LLaMA-Factory | ✅ | ✅ | ❌ | ✅ | ❌ |
| Transformers | ❌ | ❌ | ❌ | ✅ | ❌ |
| openMind | ✅ | ✅ | ✅ | ✅ | ✅ |

Sources: [ecosystem/README_npu.md:70-370]()

## NPU Integration Architecture

The following diagram illustrates how InternLM integrates with Ascend NPUs through various frameworks:

```mermaid
flowchart TB
    subgraph "Hardware Layer"
        NPU["Ascend NPU"]
    end
    
    subgraph "System Layer"
        CANN["Ascend CANN Toolkit"]
        Kernels["Ascend Kernels"]
    end
    
    subgraph "Framework Layer"
        TorchNPU["torch_npu"]
    end
    
    subgraph "Application Layer"
        XTuner["XTuner"]
        LLamaFactory["LLaMA-Factory"]
        Transformers["Transformers"]
        OpenMind["openMind Library"]
    end
    
    subgraph "Model Layer"
        InternLM["InternLM3-8B-Instruct"]
    end
    
    NPU --> CANN
    NPU --> Kernels
    CANN --> TorchNPU
    Kernels --> TorchNPU
    
    TorchNPU --> XTuner
    TorchNPU --> LLamaFactory
    TorchNPU --> Transformers
    TorchNPU --> OpenMind
    
    XTuner --> InternLM
    LLamaFactory --> InternLM
    Transformers --> InternLM
    OpenMind --> InternLM
```

Sources: [ecosystem/README_npu.md:36-370]()

## Data Processing Workflow

The following diagram shows the end-to-end workflow for training and inference on Ascend NPUs:

```mermaid
flowchart LR
    subgraph "Training Workflow"
        direction TB
        Data["Training Data"]
        Tokenization["Tokenization"]
        Optimizer["Optimizer Configuration"]
        Train["Training"]
        SaveModel["Save Model"]
        
        Data --> Tokenization
        Tokenization --> Train
        Optimizer --> Train
        Train --> SaveModel
    end
    
    subgraph "Model Conversion"
        direction TB
        ConvertHF["Convert to HF Format"]
        MergeModel["Merge with Base Model"]
        FinalModel["Final Model"]
        
        SaveModel --> ConvertHF
        ConvertHF --> MergeModel
        MergeModel --> FinalModel
    end
    
    subgraph "Inference Workflow"
        direction TB
        InputText["Input Text"]
        Preprocess["Tokenize Input"]
        ModelInference["Model Inference"]
        Postprocess["Detokenize Output"]
        OutputText["Generated Response"]
        
        InputText --> Preprocess
        Preprocess --> ModelInference
        ModelInference --> Postprocess
        Postprocess --> OutputText
    end
    
    FinalModel --> ModelInference
```

Sources: [ecosystem/README_npu.md:98-301]()

---

# Page: Ecosystem and Integration

# Ecosystem and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/README_zh-CN.md](ecosystem/README_zh-CN.md)

</details>



This page provides a comprehensive overview of the broader ecosystem around InternLM models and how to integrate them with various tools and frameworks. It covers the three main areas of the ecosystem: training tools, inference engines, and application frameworks that work with InternLM models.

For specific details on fine-tuning with XTuner, refer to [Fine-tuning with XTuner](#4.1). For information about using specific interfaces like Transformers, see [Usage and Interfaces](#3).

## Ecosystem Overview

The InternLM ecosystem consists of a rich set of tools and frameworks that enable users to train, deploy, and build applications with InternLM models. These components are designed to work together seamlessly, providing a comprehensive solution for working with large language models.

```mermaid
flowchart TB
    InternLM["InternLM Models"]
    
    subgraph "Training Tools"
        InternEvo["InternEvo - Pretraining"]
        XTuner["XTuner - Finetuning"]
        LLaMAFactory["LLaMA-Factory - Training"]
        Swift["Swift - MLLMs Training"]
    end
    
    subgraph "Inference Engines"
        LMDeploy["LMDeploy - Efficient Deployment"]
        vLLM["vLLM - High Throughput Inference"]
        SGLang["SGLang - Fast Serving"]
        Ollama["Ollama - Local Deployment"]
        llamacpp["llama.cpp - C/C++ Inference"]
        Llamafile["llamafile - Executable Models"]
        TGI["TGI - Hugging Face Inference"]
        mlx["mlx - Apple Silicon Inference"]
    end
    
    subgraph "Application Frameworks"
        Langchain["Langchain - LLM Applications"]
        LlamaIndex["LlamaIndex - Context-augmented Apps"]
        OpenWebUI["open-webui - Self-hosted Platform"]
        LazyLLM["LazyLLM - Multi-agent Applications"]
    end
    
    InternLM --- InternEvo
    InternLM --- XTuner
    InternLM --- LLaMAFactory
    InternLM --- Swift
    
    InternLM --- LMDeploy
    InternLM --- vLLM
    InternLM --- SGLang
    InternLM --- Ollama
    InternLM --- llamacpp
    InternLM --- Llamafile
    InternLM --- TGI
    InternLM --- mlx
    
    LMDeploy --> Langchain
    vLLM --> Langchain
    Ollama --> Langchain
    
    Ollama --> LlamaIndex
    
    LMDeploy --> OpenWebUI
    Ollama --> OpenWebUI
    
    LMDeploy --> LazyLLM
    Ollama --> LazyLLM
```

Sources: [ecosystem/README.md:1-8](). [ecosystem/README_zh-CN.md:1-8]()

## Training Ecosystem

The training ecosystem provides tools for pre-training and fine-tuning InternLM models.

### InternEvo

InternEvo is an open-source lightweight training framework that supports model pre-training without extensive dependencies. It enables pre-training on large-scale clusters with thousands of GPUs, including full support for training all InternLM models.

Key features:
- Single codebase for large-scale pre-training
- Support for all InternLM model variants
- Efficient training on distributed systems

Sources: [ecosystem/README.md:11-15](). [ecosystem/README_zh-CN.md:11-15]()

### XTuner

XTuner is an efficient, flexible, and full-featured toolkit for fine-tuning large models, specifically optimized for InternLM models.

Key features:
- Efficient parameter-efficient fine-tuning (PEFT)
- Support for various fine-tuning methods
- Optimized for InternLM model architecture

Sources: [ecosystem/README.md:17-21](). [ecosystem/README_zh-CN.md:17-21]()

### LLaMA-Factory

LLaMA-Factory is an open-source, easy-to-use fine-tuning and training framework for LLMs that fully supports InternLM models.

Example usage:
```bash
llamafactory-cli train \
    --model_name_or_path internlm/internlm2-chat-1_8b \
    --quantization_bit 4 --stage sft  --lora_target all \
    --dataset 'identity,alpaca_en_demo' --template intern2 \
    --output_dir output --do_train
```

Sources: [ecosystem/README.md:23-33](). [ecosystem/README_zh-CN.md:23-33]()

### Swift

Swift is a framework that supports training, inference, evaluation, and deployment of both LLMs and multimodal large models (MLLMs).

Example usage:
```bash
swift sft --model_type internlm2-1_8b-chat \
    --model_id_or_path Shanghai_AI_Laboratory/internlm2-chat-1_8b \
    --dataset AI-ModelScope/blossom-math-v2 --output_dir output
```

Sources: [ecosystem/README.md:35-43](). [ecosystem/README_zh-CN.md:35-43]()

## Inference Ecosystem

The inference ecosystem provides a variety of tools for deploying and serving InternLM models.

```mermaid
flowchart LR
    subgraph "Model Formats"
        HFFormat["Hugging Face Format"]
        GGUF["GGUF Format"]
        TensorRT["TensorRT Format"]
    end
    
    subgraph "Inference Engines"
        LMDeploy["LMDeploy"]
        vLLM["vLLM"]
        SGLang["SGLang"]
        TGI["Text Generation Inference"]
        llamacpp["llama.cpp"]
        Ollama["Ollama"]
        Llamafile["llamafile"]
        mlx["mlx"]
    end
    
    subgraph "Deployment Targets"
        Server["Server Deployment"]
        API["API Endpoint"]
        LocalApp["Local Application"]
        Mobile["Mobile Device"]
        Edge["Edge Device"]
        AppleSilicon["Apple Silicon"]
    end
    
    HFFormat --> LMDeploy
    HFFormat --> vLLM
    HFFormat --> SGLang
    HFFormat --> TGI
    HFFormat --> Ollama
    
    HFFormat --> GGUF
    GGUF --> llamacpp
    GGUF --> Llamafile
    
    HFFormat --> mlx
    HFFormat --> TensorRT
    
    LMDeploy --> Server
    LMDeploy --> API
    vLLM --> Server
    vLLM --> API
    SGLang --> Server
    SGLang --> API
    TGI --> Server
    TGI --> API
    
    llamacpp --> LocalApp
    llamacpp --> Edge
    llamacpp --> Mobile
    
    Ollama --> LocalApp
    Llamafile --> LocalApp
    
    mlx --> AppleSilicon
```

Sources: [ecosystem/README.md:45-237](). [ecosystem/README_zh-CN.md:45-237]()

### LMDeploy

LMDeploy is an efficient toolkit for compressing, deploying, and serving large language models. It is optimized for InternLM models and provides high-performance inference.

Example usage:
```python
from lmdeploy import pipeline
pipe = pipeline("internlm/internlm3-8b-instruct")
response = pipe(["Hi, pls intro yourself", "Shanghai is"])
print(response)
```

Sources: [ecosystem/README.md:47-58](). [ecosystem/README_zh-CN.md:47-58]()

### vLLM

vLLM is a high-throughput and memory-efficient inference and serving engine for LLMs, with full support for InternLM models.

Example usage:
```python
from vllm import LLM, SamplingParams

# Sample prompts
prompts = [
    "Hello, my name is",
    "The future of AI is",
]
# Create sampling parameters
sampling_params = SamplingParams(temperature=0.8, top_p=0.95)

# Create an LLM
llm = LLM(model="internlm/internlm3-8b-instruct", trust_remote_code=True)
# Generate text from prompts
outputs = llm.generate(prompts, sampling_params)
```

Sources: [ecosystem/README.md:60-93](). [ecosystem/README_zh-CN.md:60-93]()

### SGLang

SGLang is a fast serving framework for large language models and vision language models. It provides optimized serving capabilities for InternLM models.

Example server launch:
```shell
python3 -m sglang.launch_server --model internlm/internlm3-8b-instruct --trust-remote-code --chat-template internlm2-chat
```

Example API call:
```shell
curl http://127.0.0.1:30000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer EMPTY" \
  -d '{
    "model": "internlm/internlm3-8b-instruct",
    "messages": [{"role": "user", "content": "Introduce Shanghai"}],
    "stream": false
  }' \
  --no-buffer
```

Sources: [ecosystem/README.md:95-115](). [ecosystem/README_zh-CN.md:95-115]()

### Text Generation Inference (TGI)

TGI is a toolkit developed by Hugging Face for deploying and serving LLMs. It provides a simple way to deploy InternLM models using Docker.

Example deployment:
```shell
model="internlm/internlm2_5-chat-7b"
volume=$PWD/data # Share volume with Docker to avoid redownloading weights

docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
  ghcr.io/huggingface/text-generation-inference:2.0 --model-id $model
```

Sources: [ecosystem/README.md:117-135](). [ecosystem/README_zh-CN.md:117-135]()

### llama.cpp

llama.cpp is a C/C++ inference framework for running LLMs with minimal setup and state-of-the-art performance on various hardware platforms. It supports running converted InternLM models.

Usage workflow:
1. Build llama.cpp from source
2. Convert InternLM models to GGUF format
3. Run inference with the converted model

Sources: [ecosystem/README.md:137-145](). [ecosystem/README_zh-CN.md:137-145]()

### Ollama

Ollama bundles model weights, configuration, and data into a single package defined by a Modelfile. It simplifies the setup and execution of LLMs locally in both CPU and GPU modes.

Example Modelfile for InternLM3:
```shell
FROM ./internlm3-8b-instruct.gguf
TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ .Response }}<|im_end|>"""

PARAMETER stop "<|action_end|>"
PARAMETER stop "<|im_end|>"

SYSTEM """You are an AI assistant whose name is InternLM (书生·浦语).
- InternLM (书生·浦语) is a conversational language model that is developed by Shanghai AI Laboratory (上海人工智能实验室). It is designed to be helpful, honest, and harmless.
- InternLM (书生·浦语) can understand and communicate fluently in the language chosen by the user such as English and 中文.
"""
```

Creating and using the model:
```shell
ollama create internlm3:8b-instruct -f ./Modelfile
ollama run internlm3:8b-instruct
```

Sources: [ecosystem/README.md:147-177](). [ecosystem/README_zh-CN.md:147-177]()

### llamafile

llamafile allows you to convert LLM weights into executable files by combining llama.cpp and Cosmopolitan Libc. This enables easy deployment and distribution of InternLM models as standalone executables.

Deployment workflow:
1. Convert InternLM model to GGUF format using llama.cpp
2. Create a llamafile executable with the model weights
3. Run the executable to start a local server with web interface

Sources: [ecosystem/README.md:179-216](). [ecosystem/README_zh-CN.md:179-216]()

### MLX

MLX is an array framework developed by Apple for machine learning research on Apple silicon. It enables efficient inference of InternLM models on Apple devices.

Example usage:
```python
from mlx_lm import load, generate
tokenizer_config = {"trust_remote_code": True}
model, tokenizer = load("internlm/internlm2-chat-1_8b", tokenizer_config=tokenizer_config)
response = generate(model, tokenizer, prompt="write a story", verbose=True)
```

Sources: [ecosystem/README.md:218-237](). [ecosystem/README_zh-CN.md:218-237]()

## Application Frameworks

Application frameworks provide higher-level abstractions for building applications with InternLM models.

```mermaid
flowchart TB
    InternLM["InternLM Models"]
    
    subgraph "Inference Engines"
        LMDeploy["LMDeploy - API Server"]
        vLLM["vLLM - API Server"]
        Ollama["Ollama - Local API"]
    end
    
    subgraph "Application Frameworks"
        Langchain["Langchain"]
        subgraph "Langchain Components"
            LCChains["Chains"]
            LCAgents["Agents"]
            LCRetrieval["Retrieval"]
            LCMemory["Memory"]
        end
        
        LlamaIndex["LlamaIndex"]
        subgraph "LlamaIndex Components"
            LIIndexes["Indexes"]
            LIRetrieval["Retrieval"]
            LIQuery["Query Engine"]
            LIAgent["Agent"]
        end
        
        OpenWebUI["open-webui"]
        subgraph "OpenWebUI Features"
            UIChat["Chat Interface"]
            UIRAG["RAG System"]
            UIFiles["Document Management"]
        end
        
        LazyLLM["LazyLLM"]
        subgraph "LazyLLM Components"
            LLTrainable["TrainableModule"]
            LLWeb["WebModule"]
            LLPipeline["Pipeline"]
            LLRetriever["Retriever"]
        end
    end
    
    subgraph "End Applications"
        ChatApp["Chat Applications"]
        RAGApp["Retrieval-Augmented Generation"]
        AgentApp["Agent Applications"]
        CustomApp["Custom Applications"]
    end
    
    InternLM --> LMDeploy
    InternLM --> vLLM
    InternLM --> Ollama
    
    LMDeploy --> Langchain
    vLLM --> Langchain
    Ollama --> Langchain
    
    Langchain --> LCChains
    Langchain --> LCAgents
    Langchain --> LCRetrieval
    Langchain --> LCMemory
    
    Ollama --> LlamaIndex
    
    LlamaIndex --> LIIndexes
    LlamaIndex --> LIRetrieval
    LlamaIndex --> LIQuery
    LlamaIndex --> LIAgent
    
    LMDeploy --> OpenWebUI
    Ollama --> OpenWebUI
    
    OpenWebUI --> UIChat
    OpenWebUI --> UIRAG
    OpenWebUI --> UIFiles
    
    LMDeploy --> LazyLLM
    Ollama --> LazyLLM
    
    LazyLLM --> LLTrainable
    LazyLLM --> LLWeb
    LazyLLM --> LLPipeline
    LazyLLM --> LLRetriever
    
    Langchain --> ChatApp
    Langchain --> RAGApp
    Langchain --> AgentApp
    
    LlamaIndex --> RAGApp
    LlamaIndex --> AgentApp
    
    OpenWebUI --> ChatApp
    OpenWebUI --> RAGApp
    
    LazyLLM --> ChatApp
    LazyLLM --> RAGApp
    LazyLLM --> AgentApp
    LazyLLM --> CustomApp
```

Sources: [ecosystem/README.md:239-337](). [ecosystem/README_zh-CN.md:239-337]()

### Langchain

Langchain is a framework for developing applications powered by large language models. It provides a variety of components for building complex LLM-powered applications.

Example integration with InternLM via OpenAI API compatible service:
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

llm = ChatOpenAI(
    model_name="a-model",
    openai_api_key="a dummy key",
    openai_api_base='https://0.0.0.0:23333/v1')
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a world class technical documentation writer."),
    ("user", "{input}")
])

chain = prompt | llm

chain.invoke({"input": "how can langsmith help with testing?"})
```

Best practices:
1. Deploy InternLM with LMDeploy, vLLM, or other OpenAI-compatible API servers
2. Configure Langchain to connect to the API endpoint
3. Build your application using Langchain's components

Sources: [ecosystem/README.md:241-267](). [ecosystem/README_zh-CN.md:241-267]()

### LlamaIndex

LlamaIndex is a framework for building context-augmented LLM applications. It provides tools for indexing and retrieving data to enhance LLM responses with external information.

Integration approach:
- Deploy InternLM using Ollama
- Configure LlamaIndex to use the Ollama endpoint
- Build RAG (Retrieval-Augmented Generation) applications with LlamaIndex components

Sources: [ecosystem/README.md:269-276](). [ecosystem/README_zh-CN.md:269-276]()

### open-webui

Open WebUI is an extensible, feature-rich, and user-friendly self-hosted AI platform designed to run completely offline. It supports Ollama services and other OpenAI API compatible services.

Integration workflow:
1. Start an API service with LMDeploy or Ollama
2. Install and start Open WebUI
3. Configure the OpenAI-like services or Ollama services
4. Begin using InternLM models through the web interface

Sources: [ecosystem/README.md:278-284](). [ecosystem/README_zh-CN.md:278-284]()

### LazyLLM

LazyLLM is a framework for building multi-agent LLM applications with high flexibility and ease of use compared to Langchain and LlamaIndex.

Basic usage:
```python
from lazyllm import TrainableModule, WebModule
# Model will be downloaded automatically if you have an internet connection
m = TrainableModule('internlm2_5-7b-chat')
# Launch a chatbot server
WebModule(m).start().wait()
```

Fine-tuning example:
```python
from lazyllm import TrainableModule, WebModule
m = TrainableModule('internlm2-chat-7b').trainset('/path/to/your_data.json').mode('finetune')
WebModule(m).update().wait()
```

RAG application example:
```python
documents = Document(dataset_path='/file/to/yourpath', embed=lazyllm.TrainableModule('bge-large-zh-v1.5'), create_ui=False)
documents.create_node_group(name="sentences", transform=SentenceSplitter, chunk_size=1024, chunk_overlap=100)
with pipeline() as ppl:
    with parallel().sum as ppl.prl:
        prl.retriever1 = Retriever(documents, group_name="sentences", similarity="cosine", topk=3)
        prl.retriever2 = Retriever(documents, "CoarseChunk", "bm25_chinese", 0.003, topk=3)
    ppl.reranker = Reranker("ModuleReranker", model="bge-reranker-large", topk=1) | bind(query=ppl.input)
    ppl.formatter = (lambda nodes, query: dict(context_str="".join([node.get_content() for node in nodes]), query=query)) | bind(query=ppl.input)
    ppl.llm = lazyllm.TrainableModule("internlm2_5-7b-chat").prompt(lazyllm.ChatPrompter(prompt, extro_keys=["context_str"]))
lazyllm.WebModule(ppl, port=23456).start().wait()
```

Sources: [ecosystem/README.md:286-337](). [ecosystem/README_zh-CN.md:286-337]()

## Integration Patterns and Best Practices

When integrating InternLM models into your applications, there are several common patterns and best practices to consider.

### Common Integration Workflows

```mermaid
flowchart LR
    subgraph "Model Selection"
        Select["Select InternLM Model"]
        Download["Download Model"]
    end
    
    subgraph "Deployment Strategy"
        direction TB
        Local["Local Deployment"]
        Server["Server Deployment"]
        Cloud["Cloud Deployment"]
    end
    
    subgraph "Integration Layer"
        API["API Interface"]
        DirectInference["Direct Integration"]
        Framework["Framework Integration"]
    end
    
    subgraph "Application Type"
        ChatBot["Chatbot"]
        RAG["Retrieval-Augmented Generation"]
        Agent["AI Agent"]
        Custom["Custom Application"]
    end
    
    Select --> Download
    Download --> Local
    Download --> Server
    Download --> Cloud
    
    Local --> API
    Local --> DirectInference
    Server --> API
    Cloud --> API
    
    API --> Framework
    DirectInference --> Framework
    
    Framework --> ChatBot
    Framework --> RAG
    Framework --> Agent
    Framework --> Custom
```

Sources: [ecosystem/README.md](). [ecosystem/README_zh-CN.md]()

### Integration Decision Table

This table provides guidance on which tools to choose based on your specific requirements:

| Requirement | Training Tool | Inference Engine | Application Framework |
|-------------|---------------|------------------|------------------------|
| Pre-training | InternEvo | - | - |
| Fine-tuning | XTuner, LLaMA-Factory, Swift | - | - |
| High-throughput server | - | vLLM, LMDeploy | - |
| Low-latency inference | - | LMDeploy, SGLang | - |
| Local deployment | - | Ollama, llama.cpp, llamafile | - |
| Apple hardware | - | mlx | - |
| Simple chatbot | - | Any | Langchain, LazyLLM |
| RAG applications | - | Any | LlamaIndex, Langchain, LazyLLM |
| Multi-agent systems | - | Any | LazyLLM, Langchain |
| Web interface | - | Any | open-webui |

Sources: [ecosystem/README.md](). [ecosystem/README_zh-CN.md]()

### Best Practices

1. **Model Selection**: Choose the appropriate InternLM model size based on your hardware capabilities and performance requirements.

2. **Deployment Strategy**:
   - For high-performance server deployments, use LMDeploy or vLLM
   - For local deployment, use Ollama or llamafile
   - For Apple hardware, use mlx

3. **Application Development**:
   - For rapid prototyping, use LazyLLM
   - For complex RAG applications, consider LlamaIndex or Langchain
   - For web interfaces, use open-webui

4. **Format Conversion**:
   - For maximum compatibility, use the Hugging Face format
   - For efficiency on consumer hardware, convert to GGUF format

Sources: [ecosystem/README.md](). [ecosystem/README_zh-CN.md]()

---

# Page: Training Ecosystem

# Training Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/lmdeploy.md](chat/lmdeploy.md)
- [chat/lmdeploy_zh_cn.md](chat/lmdeploy_zh_cn.md)
- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/README_zh-CN.md](ecosystem/README_zh-CN.md)
- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the training tools and frameworks that work with InternLM models, enabling both pre-training and fine-tuning capabilities. This page focuses specifically on the training aspects of the InternLM ecosystem. For information about model deployment and inference, see the [Inference Ecosystem](#5.2) page. For applications built on top of InternLM models, see the [Application Frameworks](#5.3) page.

Sources: [ecosystem/README.md:7-7](), [ecosystem/README.md:9-16]()

## Training Ecosystem Overview

The InternLM training ecosystem consists of four primary tools that support different aspects of model training - from large-scale pre-training to efficient fine-tuning. These tools are designed to work seamlessly with InternLM models and provide various capabilities to meet different training needs.

### Training Ecosystem Architecture

```mermaid
flowchart TB
    subgraph "InternLM Model Hub"
        Models["InternLM Models<br>internlm/internlm2-chat-7b<br>internlm/internlm2_5-chat-7b<br>internlm/internlm3-8b-instruct"]
    end
    
    subgraph "Training Framework Components"
        InternEvo["InternEvo<br>Large-scale pre-training<br>github.com/InternLM/InternEvo"]
        XTuner["XTuner<br>Efficient fine-tuning<br>github.com/InternLM/xtuner"]
        LLaMAFactory["LLaMA-Factory<br>Easy-to-use fine-tuning<br>github.com/hiyouga/LLaMA-Factory"]
        Swift["Swift<br>Comprehensive training<br>github.com/modelscope/swift"]
    end
    
    InternEvo --> Models
    Models --> XTuner
    Models --> LLaMAFactory
    Models --> Swift
    
    XTuner --> FineTunedModels["Fine-tuned InternLM Models"]
    LLaMAFactory --> FineTunedModels
    Swift --> FineTunedModels
```

Sources: [ecosystem/README.md:9-16]()

### Training Workflow

```mermaid
flowchart LR
    subgraph "Base Models"
        direction TB
        InternLM2["internlm/internlm2-chat-7b"]
        InternLM2_5["internlm/internlm2_5-chat-7b"]
        InternLM3["internlm/internlm3-8b-instruct"]
    end
    
    subgraph "Training Tools & Techniques"
        direction TB
        InternEvo["InternEvo:<br>Pre-training"]
        XTuner["XTuner:<br>LoRA/QLoRA/Full FT"]
        LLaMAFactory["LLaMA-Factory:<br>Multi-dataset FT"]
        Swift["Swift:<br>LLM/MLLM Training"]
    end
    
    subgraph "Output"
        direction TB
        FullModel["Complete Model"]
        Adapter["LoRA/QLoRA Adapter"]
    end
    
    InternLM2 & InternLM2_5 & InternLM3 --> InternEvo & XTuner & LLaMAFactory & Swift
    InternEvo --> FullModel
    XTuner --> FullModel
    XTuner --> Adapter
    LLaMAFactory --> FullModel
    LLaMAFactory --> Adapter
    Swift --> FullModel
    
    FullModel & Adapter --> Deployment["Deployment:<br>LMDeploy, vLLM, etc."]
```

Sources: [ecosystem/README.md:11-43](), [finetune/README.md:7-9]()

## InternEvo

InternEvo is an open-source lightweight training framework designed specifically for model pre-training without extensive dependencies. It's the primary framework used for pre-training InternLM models and can scale to large clusters with thousands of GPUs.

### Key Features

- Single codebase supporting large-scale distributed training
- Optimized for performance on clusters with thousands of GPUs
- Designed specifically for pre-training large language models
- Used to train all models in the InternLM family

For a quickstart guide on using InternEvo for pre-training and fine-tuning the full series of InternLM models, refer to the official [InternEvo documentation](https://github.com/InternLM/InternEvo/blob/develop/doc/en/usage.md).

Sources: [ecosystem/README.md:11-15]()

## XTuner

XTuner is an efficient, flexible, and full-featured toolkit specifically designed for fine-tuning large models. It focuses on providing efficient fine-tuning capabilities with minimal resource requirements.

### Key Features

- Support for LLM and VLM pre-training/fine-tuning on almost all GPUs
- Capable of fine-tuning InternLM2-7B on a single 8GB GPU
- Support for multi-node fine-tuning of models exceeding 70B parameters
- Implements various training algorithms including QLoRA, LoRA, and full-parameter fine-tuning
- Compatible with DeepSpeed for ZeRO optimization techniques
- Seamless integration with deployment tools like LMDeploy and evaluation toolkits

### Installation

```bash
# Create a Python 3.10 virtual environment
conda create --name xtuner-env python=3.10 -y
conda activate xtuner-env

# Install XTuner with DeepSpeed integration
pip install -U 'xtuner[deepspeed]>=0.1.22'
```

### Fine-tuning Process

XTuner provides many ready-to-use configurations for InternLM models. You can list all available configs for InternLM2 with:

```bash
xtuner list-cfg -p internlm2
```

A typical fine-tuning workflow with XTuner consists of the following steps:

1. Prepare or select a configuration file
2. Start the fine-tuning process
3. Convert the saved model to HuggingFace format

For example, to fine-tune InternLM2.5-Chat-7B with the oasst1 dataset using QLoRA:

```bash
# Single GPU
xtuner train internlm2_5_chat_7b_qlora_oasst1_e3 --deepspeed deepspeed_zero2

# Multiple GPUs
NPROC_PER_NODE=${GPU_NUM} xtuner train internlm2_5_chat_7b_qlora_oasst1_e3 --deepspeed deepspeed_zero2

# Using Slurm
srun ${SRUN_ARGS} xtuner train internlm2_5_chat_7b_qlora_oasst1_e3 --launcher slurm --deepspeed deepspeed_zero2
```

After training, convert the model to HuggingFace format:

```bash
xtuner convert pth_to_hf ${CONFIG_NAME_OR_PATH} ${PTH} ${SAVE_PATH}
```

XTuner also provides a convenient chat interface for interacting with fine-tuned models:

```bash
xtuner chat internlm/internlm2_5-chat-7b --prompt-template internlm2_chat
```

Sources: [ecosystem/README.md:17-21](), [finetune/README.md:7-88]()

## LLaMA-Factory

LLaMA-Factory is an open-source, easy-to-use fine-tuning and training framework for LLMs. It provides a straightforward way to fine-tune InternLM models with various datasets.

### Key Features

- Simple command-line interface for fine-tuning
- Support for different quantization levels
- Ability to use multiple datasets in a single fine-tuning run
- Specialized templates for different model architectures, including InternLM

### Example Usage

Fine-tuning InternLM2-Chat-1.8B with LLaMA-Factory:

```bash
llamafactory-cli train \
    --model_name_or_path internlm/internlm2-chat-1_8b \
    --quantization_bit 4 --stage sft  --lora_target all \
    --dataset 'identity,alpaca_en_demo' --template intern2 \
    --output_dir output --do_train
```

This command:
- Uses the InternLM2-Chat-1.8B model as the base
- Applies 4-bit quantization for efficient training
- Uses Supervised Fine-Tuning (SFT) as the training stage
- Applies LoRA to all target modules
- Uses a combination of 'identity' and 'alpaca_en_demo' datasets
- Uses the specialized 'intern2' template designed for InternLM2
- Saves the output to the 'output' directory

Sources: [ecosystem/README.md:23-33]()

## Swift

Swift is a versatile toolkit that supports training, inference, evaluation, and deployment of both LLMs and multimodal large models (MLLMs). It provides a streamlined interface for fine-tuning InternLM models.

### Key Features

- Support for both LLMs and multimodal models
- Comprehensive functionality covering training, inference, evaluation, and deployment
- Simple command-line interface for Supervised Fine-Tuning (SFT)

### Example Usage

Fine-tuning InternLM2-Chat-1.8B with Swift:

```bash
swift sft --model_type internlm2-1_8b-chat \
    --model_id_or_path Shanghai_AI_Laboratory/internlm2-chat-1_8b \
    --dataset AI-ModelScope/blossom-math-v2 --output_dir output
```

This command:
- Specifies the model type as InternLM2-1.8B-Chat
- Uses the model from the Shanghai AI Laboratory's repository
- Fine-tunes on the 'blossom-math-v2' dataset from AI-ModelScope
- Saves the output to the 'output' directory

Sources: [ecosystem/README.md:35-43]()

## Comparing Training Tools

The following table provides a comparison of the different training tools in the InternLM ecosystem, helping users choose the most appropriate tool for their specific needs:

| Feature | InternEvo | XTuner | LLaMA-Factory | Swift |
|---------|-----------|--------|---------------|-------|
| **Primary Focus** | Large-scale pre-training | Efficient fine-tuning | Easy-to-use fine-tuning | Comprehensive training |
| **Scale** | Thousands of GPUs | Single 8GB GPU to multi-node | Variable | Variable |
| **Supported Models** | InternLM family | LLMs and VLMs | LLMs | LLMs and MLLMs |
| **Key Techniques** | Distributed training | QLoRA, LoRA, full-parameter | Quantization, LoRA | SFT |
| **Integration** | - | LMDeploy, OpenCompass | - | - |
| **Ideal Use Case** | Training from scratch | Resource-constrained fine-tuning | Simple fine-tuning workflow | Multimodal training |

Sources: [ecosystem/README.md:11-43](), [finetune/README.md:7-9](), [finetune/README.md:13-18]()

## Usage Scenarios

### When to Use Each Training Tool

```mermaid
flowchart TD
    Start["Select Training Scenario"]
    
    PreTrain["Large-scale Pre-training<br>or Full-model Fine-tuning"]
    ConstrainedFT["Resource-constrained<br>Fine-tuning"]
    SimpleFT["Simple, Dataset-focused<br>Fine-tuning"]
    MultimodalFT["Multimodal Model<br>Fine-tuning"]
    
    Start --> PreTrain
    Start --> ConstrainedFT
    Start --> SimpleFT
    Start --> MultimodalFT
    
    PreTrain --> InternEvo["Use InternEvo<br>github.com/InternLM/InternEvo"]
    ConstrainedFT --> XTuner["Use XTuner<br>with QLoRA/LoRA<br>github.com/InternLM/xtuner"]
    SimpleFT --> LLaMAFactory["Use LLaMA-Factory<br>github.com/hiyouga/LLaMA-Factory"]
    MultimodalFT --> Swift["Use Swift<br>github.com/modelscope/swift"]
    
    InternEvo --> Deploy["Deploy with LMDeploy<br>or other tools"]
    XTuner --> Deploy
    LLaMAFactory --> Deploy
    Swift --> Deploy
```

Sources: [ecosystem/README.md:11-43](), [finetune/README.md:7-9]()

This diagram illustrates the decision process for selecting the appropriate training tool based on your specific scenario. Each tool has been optimized for certain use cases, though there is some overlap in capabilities between them.

---

# Page: Inference Ecosystem

# Inference Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/README_zh-CN.md](ecosystem/README_zh-CN.md)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



The InternLM Inference Ecosystem encompasses the various frameworks, tools, and platforms that enable efficient deployment and inference with InternLM models. This page documents the different inference options available for deploying and running InternLM models, including standard libraries, optimized engines, and specialized deployment solutions. For information about training infrastructure, see [Training Ecosystem](#5.1).

## Overview of the Inference Ecosystem

InternLM models can be deployed and run through various inference frameworks, each with different capabilities, performance characteristics, and ease of use. The ecosystem supports all InternLM model series, including InternLM3, InternLM2.5, and InternLM2 across various parameter sizes.

```mermaid
graph TD
    subgraph "InternLM Models"
        InternLM3["InternLM3"]
        InternLM2_5["InternLM2.5"]
        InternLM2["InternLM2"]
    end
    
    subgraph "Inference Frameworks"
        Transformers["Transformers"]
        LMDeploy["LMDeploy"]
        vLLM["vLLM"]
        SGLang["SGLang"]
        Ollama["Ollama"]
        llamacpp["llama.cpp"]
        llamafile["llamafile"]
        TGI["Text Generation Inference"]
        mlx["MLX (Apple Silicon)"]
    end
    
    subgraph "Application Frameworks"
        Langchain["Langchain"]
        LlamaIndex["LlamaIndex"]
        OpenWebUI["Open WebUI"]
        LazyLLM["LazyLLM"]
    end
    
    InternLM3 --> Transformers
    InternLM3 --> LMDeploy
    InternLM3 --> vLLM
    InternLM3 --> SGLang
    InternLM3 --> Ollama
    
    InternLM2_5 --> Transformers
    InternLM2_5 --> LMDeploy
    InternLM2_5 --> vLLM
    InternLM2_5 --> SGLang
    InternLM2_5 --> Ollama
    
    InternLM2 --> Transformers
    InternLM2 --> LMDeploy
    InternLM2 --> vLLM
    InternLM2 --> SGLang
    InternLM2 --> Ollama
    
    InternLM3 --> llamacpp
    InternLM2_5 --> llamacpp
    InternLM2 --> llamacpp
    
    llamacpp --> llamafile
    
    InternLM3 --> TGI
    InternLM2_5 --> TGI
    InternLM2 --> TGI
    
    InternLM3 --> mlx
    InternLM2_5 --> mlx
    InternLM2 --> mlx
    
    Transformers --> Langchain
    LMDeploy --> Langchain
    vLLM --> Langchain
    
    Ollama --> LlamaIndex
    
    LMDeploy --> OpenWebUI
    Ollama --> OpenWebUI
    
    Transformers --> LazyLLM
```

Sources: [README.md:45-47](). [ecosystem/README.md:7-9]().

## Core Inference Frameworks

### Transformers (Hugging Face)

Transformers is the standard way to use InternLM models, providing a simple API for loading and running inference with all InternLM model variants. It offers standard model loading, tokenization, and generation capabilities.

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir, 
    trust_remote_code=True, 
    torch_dtype=torch.float16
)

system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"},
]
tokenized_chat = tokenizer.apply_chat_template(
    messages, 
    tokenize=True, 
    add_generation_prompt=True, 
    return_tensors="pt"
)
generated_ids = model.generate(
    tokenized_chat, 
    max_new_tokens=1024, 
    temperature=1, 
    repetition_penalty=1.005, 
    top_k=40, 
    top_p=0.8
)
```

Transformers also supports 4-bit and 8-bit quantization via the `bitsandbytes` library to reduce GPU memory requirements.

Sources: [README.md:185-216]().

### LMDeploy

LMDeploy is a toolkit developed specifically for compressing, deploying, and serving LLMs. It provides efficient inference with high throughput and low latency, with support for OpenAI API compatibility.

```python
import lmdeploy
model_dir = "internlm/internlm3-8b-instruct"
pipe = lmdeploy.pipeline(model_dir)
response = pipe("Please tell me five scenic spots in Shanghai")
print(response)
```

LMDeploy can also start an OpenAI-compatible API server:

```bash
lmdeploy serve api_server internlm/internlm3-8b-instruct --model-name internlm3-8b-instruct --server-port 23333
```

Key capabilities include:
- Efficient token-by-token generation
- Continuous batching for high throughput
- Quantization support
- OpenAI API compatibility
- Support for extra long contexts (up to 1M tokens)

Sources: [README.md:219-256](). [ecosystem/README.md:47-58]().

### vLLM

vLLM is a high-throughput and memory-efficient inference engine for LLMs that leverages PagedAttention for optimized attention computation and memory management.

```python
from vllm import LLM, SamplingParams
llm = LLM(model="internlm/internlm3-8b-instruct")
sampling_params = SamplingParams(
    temperature=1, 
    repetition_penalty=1.005, 
    top_k=40, 
    top_p=0.8
)
system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""
prompts = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]
outputs = llm.chat(prompts, sampling_params=sampling_params)
```

Key capabilities include:
- High throughput with continuous batching
- Memory efficiency with PagedAttention
- OpenAI API compatibility
- Support for tensor parallelism

Sources: [README.md:334-365](). [ecosystem/README.md:60-93]().

### SGLang

SGLang is a fast serving framework for large language models and vision language models that offers efficient inference and an OpenAI-compatible API.

```bash
python3 -m sglang.launch_server --model internlm/internlm3-8b-instruct --trust-remote-code --chat-template internlm2-chat
```

```python
import openai
client = openai.Client(
    base_url="http://127.0.0.1:30000/v1", api_key="EMPTY")

response = client.chat.completions.create(
    model="default",
    messages=[
        {"role": "system", "content": "You are a helpful AI assistant"},
        {"role": "user", "content": "List 3 countries and their capitals."},
    ],
    temperature=0,
    max_tokens=64,
)
```

Key capabilities include:
- Fast serving with concurrent processing
- Support for both LLMs and vision language models
- Efficient batching and streaming
- OpenAI API compatibility

Sources: [README.md:257-289](). [ecosystem/README.md:95-115]().

### Ollama

Ollama bundles model weights, configuration, and data into a single package, optimizing setup and configuration to allow users to easily run LLMs locally in both CPU and GPU modes.

```bash
# Install ollama
curl -fsSL https://ollama.com/install.sh | sh
# Pull the model
ollama pull internlm/internlm3-8b-instruct
```

Python interface:

```python
import ollama

system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""
messages = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]

stream = ollama.chat(
    model='internlm/internlm3-8b-instruct',
    messages=messages,
    stream=True,
)

for chunk in stream:
  print(chunk['message']['content'], end='', flush=True)
```

Ollama integrates well with LlamaIndex and Open WebUI for building applications.

Sources: [README.md:291-332](). [ecosystem/README.md:146-177]().

## Specialized Deployment Solutions

### llama.cpp

llama.cpp is a C/C++ inference framework for LLMs that aims to provide minimal setup with state-of-the-art performance on various hardware platforms.

To use llama.cpp with InternLM models:
1. Build llama.cpp from source
2. Convert InternLM models to GGUF format
3. Run inference with llama.cpp's command-line or C/C++ API

llama.cpp provides excellent quantization options, making it suitable for resource-constrained environments.

Sources: [ecosystem/README.md:137-145]().

### llamafile

llamafile combines llama.cpp with Cosmopolitan Libc to convert LLM weights into standalone executables that can run on multiple platforms without installation.

To create a llamafile for InternLM:
1. Convert the model to GGUF format using llama.cpp
2. Use the llamafile toolkit to package the model into an executable:

```bash
wget https://github.com/Mozilla-Ocho/llamafile/releases/download/0.8.6/llamafile-0.8.6.zip
unzip llamafile-0.8.6.zip

cp llamafile-0.8.6/bin/llamafile internlm3.llamafile

echo "-m
internlm3-8b-instruct.gguf
--host
0.0.0.0
-ngl
999
..." > .args

llamafile-0.8.6/bin/zipalign -j0 \
  internlm3.llamafile \
  internlm3-8b-instruct.gguf \
  .args

rm -rf .args
```

Sources: [ecosystem/README.md:179-216]().

### Text Generation Inference (TGI)

TGI is Hugging Face's toolkit for deploying and serving LLMs, with a focus on performance and scalability.

```bash
model="internlm/internlm2_5-chat-7b"
volume=$PWD/data # share volume with Docker container

docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
  ghcr.io/huggingface/text-generation-inference:2.0 --model-id $model
```

Usage with curl:

```bash
curl 127.0.0.1:8080/generate_stream \
    -X POST \
    -d '{"inputs":"What is Deep Learning?","parameters":{"max_new_tokens":20}}' \
    -H 'Content-Type: application/json'
```

Sources: [ecosystem/README.md:117-135]().

### MLX (for Apple Silicon)

MLX is Apple's framework for machine learning on Apple Silicon, offering optimized performance on Mac devices.

```python
from mlx_lm import load, generate
tokenizer_config = {"trust_remote_code": True}
model, tokenizer = load("internlm/internlm2-chat-1_8b", tokenizer_config=tokenizer_config)
response = generate(model, tokenizer, prompt="write a story", verbose=True)
```

Sources: [ecosystem/README.md:218-238]().

## Workflow Patterns

This section outlines common workflow patterns for deploying InternLM models and integrating them into applications.

```mermaid
flowchart LR
    subgraph "Model Selection"
        ModelSelect["Select InternLM Model"]
        ModelDownload["Download Model"]
    end
    
    subgraph "Inference Framework Selection"
        InferenceSelect["Select Framework"]
        
        subgraph "Framework Options"
            HighPerformance["High Performance
            (vLLM, LMDeploy)"]
            
            SimpleAPI["Simple API
            (Transformers)"]
            
            LocalDeploy["Local Deployment
            (Ollama, llama.cpp)"]
            
            AppleSilicon["Apple Silicon
            (MLX)"]
        end
    end
    
    subgraph "Deployment"
        DirectAPI["Direct API Use"]
        APIServer["OpenAI API Server"]
        Containerization["Containerization"]
    end
    
    subgraph "Application Integration"
        LangchainInt["Langchain"]
        LlamaIndexInt["LlamaIndex"]
        WebUIInt["Web UI"]
        CustomApp["Custom Application"]
    end
    
    ModelSelect --> ModelDownload
    ModelDownload --> InferenceSelect
    
    InferenceSelect --> HighPerformance
    InferenceSelect --> SimpleAPI
    InferenceSelect --> LocalDeploy
    InferenceSelect --> AppleSilicon
    
    HighPerformance --> DirectAPI
    HighPerformance --> APIServer
    SimpleAPI --> DirectAPI
    LocalDeploy --> DirectAPI
    AppleSilicon --> DirectAPI
    
    HighPerformance --> Containerization
    SimpleAPI --> Containerization
    
    DirectAPI --> LangchainInt
    DirectAPI --> CustomApp
    
    APIServer --> LangchainInt
    APIServer --> LlamaIndexInt
    APIServer --> WebUIInt
    
    Containerization --> WebUIInt
```

Sources: [README.md:179-550](). [ecosystem/README.md:239-337]().

## Integration with Application Frameworks

### Langchain

LangChain can connect to InternLM models via OpenAI-compatible APIs provided by LMDeploy, vLLM, or SGLang:

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

llm = ChatOpenAI(
    model_name="a-model",
    openai_api_key="a dummy key",
    openai_api_base='https://0.0.0.0:23333/v1')
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a world class technical documentation writer."),
    ("user", "{input}")
])

chain = prompt | llm

chain.invoke({"input": "how can langsmith help with testing?"})
```

Sources: [ecosystem/README.md:241-267]().

### LlamaIndex

LlamaIndex can be used with Ollama to create context-augmented LLM applications:

```python
import os
os.environ["OLLAMA_HOST"] = "http://localhost:11434"

from llama_index.llms import Ollama
from llama_index.core import Settings

Settings.llm = Ollama(model="internlm/internlm3-8b-instruct")
```

Sources: [ecosystem/README.md:269-276]().

### Open WebUI

Open WebUI is a self-hosted AI platform that supports Ollama services and OpenAI-compatible APIs:

1. Start an API service with LMDeploy or Ollama
2. Install Open WebUI: `pip install open-webui`
3. Launch WebUI: `open-webui serve`
4. Configure the model in the web interface

Sources: [ecosystem/README.md:278-283]().

### LazyLLM

LazyLLM provides a low-code framework for building multi-agent LLM applications:

```python
from lazyllm import TrainableModule, WebModule
m = TrainableModule('internlm2_5-7b-chat')
# Launch a chatbot server
WebModule(m).start().wait()
```

LazyLLM also supports fine-tuning and building RAG applications with minimal code.

Sources: [ecosystem/README.md:285-305]().

## Comparative Analysis

### Feature Comparison

This table compares the features of different inference frameworks in the InternLM ecosystem:

| Framework    | Quantization | Batching | Streaming | OpenAI API | Platform Support | Memory Efficiency |
|--------------|--------------|----------|-----------|------------|------------------|------------------|
| Transformers | 4/8-bit      | Limited  | Yes       | No         | CPU/GPU          | Moderate         |
| LMDeploy     | Yes          | Yes      | Yes       | Yes        | CPU/GPU          | High             |
| vLLM         | Limited      | Yes      | Yes       | Yes        | GPU              | Very High        |
| SGLang       | No           | Yes      | Yes       | Yes        | GPU              | High             |
| Ollama       | Yes          | Limited  | Yes       | No         | CPU/GPU          | Moderate         |
| llama.cpp    | Yes (many)   | Limited  | Yes       | No         | CPU/GPU/Mobile   | High             |
| llamafile    | Yes          | Limited  | Yes       | No         | CPU              | High             |
| TGI          | Yes          | Yes      | Yes       | Partial    | GPU              | High             |
| MLX          | Limited      | Limited  | Yes       | No         | Apple Silicon    | High             |

Sources: [README.md:179-550](). [ecosystem/README.md:1-337]().

### Performance Considerations

When choosing an inference framework, consider the following factors:

1. **Throughput requirements**: vLLM and LMDeploy offer the highest throughput with continuous batching
2. **Latency requirements**: llama.cpp and LMDeploy optimize for low latency
3. **Memory constraints**: vLLM provides the most memory-efficient implementation for GPU inference
4. **Platform requirements**: 
   - For GPU servers: vLLM, LMDeploy, or TGI
   - For CPU servers: llama.cpp or Transformers with CPU offloading
   - For local deployment: Ollama or llamafile
   - For Apple Silicon: MLX

5. **API compatibility**: LMDeploy, vLLM, SGLang, and TGI provide OpenAI-compatible APIs
6. **Long context support**: LMDeploy and vLLM support extra long contexts (up to 1M tokens)

Sources: [README.md:179-550](). [ecosystem/README.md:1-337]().

### Deployment Architecture Examples

```mermaid
flowchart TD
    subgraph "High-Performance Server Deployment"
        HPC["Server with GPUs"]
        VLLM["vLLM"]
        API["OpenAI-compatible API"]
        APP1["Application 1"]
        APP2["Application 2"]
        
        HPC --> VLLM
        VLLM --> API
        API --> APP1
        API --> APP2
    end
    
    subgraph "Local Developer Deployment"
        Laptop["Developer Laptop"]
        Ollama["Ollama"]
        Local["Local Application"]
        
        Laptop --> Ollama
        Ollama --> Local
    end
    
    subgraph "Edge Device Deployment"
        Edge["Edge Device"]
        LlamaCPP["llama.cpp (quantized)"]
        EdgeApp["Edge Application"]
        
        Edge --> LlamaCPP
        LlamaCPP --> EdgeApp
    end
    
    subgraph "Apple Silicon Deployment"
        Mac["MacBook/Mac mini"]
        MLX["MLX"]
        MacApp["Mac Application"]
        
        Mac --> MLX
        MLX --> MacApp
    end
```

Sources: [README.md:179-550](). [ecosystem/README.md:1-337]().

## Getting Started Recommendations

For users new to the InternLM inference ecosystem, here are recommended starting points based on common use cases:

1. **Simplest option**: Use Transformers if you just need basic inference and are familiar with the Hugging Face ecosystem
2. **High-performance server**: Use vLLM for GPU inference with high throughput, or LMDeploy for a balance of features and performance
3. **Local deployment**: Use Ollama for easy setup and integration with applications
4. **Resource-constrained environments**: Use llama.cpp with quantization
5. **Apple Silicon**: Use MLX for optimized performance on Mac

For application development:
1. **RAG applications**: Use LangChain or LlamaIndex with an OpenAI-compatible API
2. **Web interfaces**: Use Open WebUI with Ollama or an OpenAI-compatible API
3. **Multi-agent systems**: Use LazyLLM for easy development of complex applications

Sources: [README.md:179-550](). [ecosystem/README.md:1-337]().

---

# Page: Application Frameworks

# Application Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/README_zh-CN.md](ecosystem/README_zh-CN.md)

</details>



This document describes how to integrate InternLM models with various application frameworks. Application frameworks provide higher-level abstractions and functionality beyond basic model inference, enabling developers to build complex AI-powered applications with features like context augmentation, agent systems, and RAG (Retrieval-Augmented Generation).

For information about inference engines that can be used alongside these frameworks, see [Inference Ecosystem](#5.2).

## Integration Overview

InternLM models can be integrated with various application frameworks through compatible inference engines. The diagram below illustrates the relationship between InternLM models, inference engines, and application frameworks:

```mermaid
flowchart TD
    subgraph "InternLM Models"
        internlm["InternLM Models"]
        internlm2["InternLM2 Series"]
        internlm25["InternLM2.5 Series"]
        internlm3["InternLM3 Series"]
        
        internlm --> internlm2
        internlm --> internlm25
        internlm --> internlm3
    end
    
    subgraph "Inference Engines"
        transformers["Hugging Face Transformers"]
        lmdeploy["LMDeploy"]
        vllm["vLLM"]
        ollama["Ollama"]
        sglang["SGLang"]
    end
    
    subgraph "Application Frameworks"
        langchain["LangChain"]
        llamaindex["LlamaIndex"]
        openwebui["open-webui"]
        lazyllm["LazyLLM"]
    end
    
    internlm --> transformers
    internlm --> lmdeploy
    internlm --> vllm
    internlm --> ollama
    internlm --> sglang
    
    transformers --> langchain
    lmdeploy --> langchain
    vllm --> langchain
    
    transformers --> llamaindex
    ollama --> llamaindex
    
    transformers --> openwebui
    ollama --> openwebui
    lmdeploy --> openwebui
    
    transformers --> lazyllm
```

Sources: [ecosystem/README.md:241-337](), [ecosystem/README_zh-CN.md:241-337]()

## Integration Patterns

There are two primary patterns for integrating InternLM models with application frameworks:

```mermaid
flowchart LR
    subgraph "Pattern 1: API-based Integration"
        model1["InternLM Model"]
        infer1["Inference Engine\n(LMDeploy/vLLM/SGLang)"]
        api["OpenAI-compatible API"]
        frame1["Application Framework\n(LangChain/LlamaIndex)"]
        
        model1 --> infer1
        infer1 --> api
        api --> frame1
    end
    
    subgraph "Pattern 2: Direct Integration"
        model2["InternLM Model"]
        ollama["Ollama"]
        frame2["Application Framework\n(LangChain/LlamaIndex/LazyLLM)"]
        
        model2 --> ollama
        ollama --> frame2
    end
```

Sources: [ecosystem/README.md:241-276](), [ecosystem/README_zh-CN.md:241-276]()

## LangChain Integration

LangChain is a framework for developing applications powered by large language models. It provides components and tools for building complex LLM applications.

### Integration Methods

There are two main ways to integrate InternLM models with LangChain:

1. **OpenAI API Interface**: Use LMDeploy, vLLM, or other compatible inference engines to host an OpenAI-compatible API endpoint.

2. **Local Integration**: Use Ollama to run InternLM models locally and integrate them with LangChain.

### OpenAI API Integration Example

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

llm = ChatOpenAI(
    model_name="a-model",  # Can be any identifier
    openai_api_key="a dummy key",  # Not used for authentication but required
    openai_api_base='https://0.0.0.0:23333/v1')  # Your LMDeploy/vLLM server endpoint

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a world class technical documentation writer."),
    ("user", "{input}")
])

chain = prompt | llm

chain.invoke({"input": "how can langsmith help with testing?"})
```

Sources: [ecosystem/README.md:241-267](), [ecosystem/README_zh-CN.md:241-266]()

## LlamaIndex Integration

LlamaIndex is a framework for building context-augmented LLM applications. It provides data connectors, indexing strategies, and query interfaces to enhance LLMs with external data.

### Integration via Ollama

LlamaIndex primarily uses Ollama as the LLM inference engine for local deployments. To integrate InternLM models:

1. First, convert your InternLM model to GGUF format (see [Inference Ecosystem](#5.2) for details)
2. Create an Ollama model definition for your InternLM model
3. Use the Ollama model with LlamaIndex

#### Integration Flow

```mermaid
flowchart TB
    internlm["InternLM Model"]
    gguf["GGUF Format Model"]
    ollama["Ollama Model"]
    llamaindex["LlamaIndex Application"]
    documents["Document Collection"]
    index["Vector Index"]
    query["User Query"]
    response["Generated Response"]
    
    internlm --> |"Convert"|gguf
    gguf --> |"Load with Modelfile"|ollama
    documents --> |"Index"|index
    
    query --> llamaindex
    index --> llamaindex
    ollama --> llamaindex
    llamaindex --> response
```

Sources: [ecosystem/README.md:269-276](), [ecosystem/README_zh-CN.md:269-276]()

## open-webui Integration

open-webui is an extensible, feature-rich, and user-friendly self-hosted AI platform designed to run completely offline. It supports both Ollama services and OpenAI API-compatible services.

### Setup Process

1. Start an API service using LMDeploy or launch the service with Ollama
2. Install open-webui: `pip install open-webui`
3. Start the webui service: `open-webui serve`
4. Open the webui in your browser and configure the settings for OpenAI-like services or Ollama services
5. Select your InternLM model to begin conversations

### Integration Architecture

```mermaid
flowchart TD
    subgraph "Backend Options"
        lmdeploy["LMDeploy API Server"]
        ollama["Ollama Server"]
    end
    
    subgraph "open-webui"
        webui["WebUI Server"]
        ui["User Interface"]
        config["Configuration"]
    end
    
    user["User"]
    
    lmdeploy --> webui
    ollama --> webui
    webui --> ui
    ui --> config
    config --> |"Configure Backend"|webui
    user --> ui
```

Sources: [ecosystem/README.md:277-284](), [ecosystem/README_zh-CN.md:277-284]()

## LazyLLM Integration

LazyLLM is a low-code framework for building multi-agent LLM applications. It offers high flexibility and ease of use compared to LangChain and LlamaIndex.

### Key Features

- Automatic weight downloading and model deployment
- Simplified handling of special tokens
- Support for both inference and fine-tuning
- Easy RAG application development

### Basic Chatbot Integration

```python
from lazyllm import TrainableModule, WebModule

# Model will be downloaded automatically if you have an internet connection
m = TrainableModule('internlm2_5-7b-chat')

# Launch a chatbot server
WebModule(m).start().wait()
```

### Fine-Tuning Integration

```python
from lazyllm import TrainableModule, WebModule

m = TrainableModule('internlm2-chat-7b').trainset('/path/to/your_data.json').mode('finetune')
WebModule(m).update().wait()
```

### RAG Application Integration

LazyLLM can be used to build sophisticated RAG applications with InternLM models:

```mermaid
flowchart TB
    subgraph "LazyLLM RAG Pipeline"
        query["User Query"]
        document["Document Collection"]
        splitter["Sentence Splitter"]
        retrievers["Parallel Retrievers"]
        reranker["Reranker"]
        formatter["Context Formatter"]
        llm["InternLM Model"]
        response["Final Response"]
        
        document --> splitter
        splitter --> retrievers
        query --> retrievers
        retrievers --> reranker
        reranker --> formatter
        formatter --> llm
        query --> llm
        llm --> response
    end
```

The example provided in the documentation demonstrates a sophisticated RAG application using:
- Document chunking with `SentenceSplitter`
- Parallel retrieval with multiple retrievers
- Reranking of retrieved documents
- Context formatting
- LLM completion using InternLM models

Sources: [ecosystem/README.md:285-337](), [ecosystem/README_zh-CN.md:285-337]()

## Comparison of Application Frameworks

| Framework | Key Features | Integration Methods | Typical Use Cases |
|-----------|--------------|---------------------|-------------------|
| LangChain | Components for chains, agents, and memory | OpenAI API, Ollama | Chatbots, agents, tool usage |
| LlamaIndex | Data connectors, indexing, and querying | Ollama | Document retrieval, knowledge bases |
| open-webui | User-friendly UI, RAG reasoning engine | LMDeploy API, Ollama | Self-hosted chatbots, offline AI |
| LazyLLM | Low-code, multi-agent system | Direct Transformers | Chatbots, RAG, fine-tuning |

Sources: [ecosystem/README.md:241-337](), [ecosystem/README_zh-CN.md:241-337]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daily_tests.yaml](.github/workflows/daily_tests.yaml)
- [.github/workflows/lint_check.yaml](.github/workflows/lint_check.yaml)
- [.github/workflows/sonar.yaml](.github/workflows/sonar.yaml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [assets/solve_puzzle.png](assets/solve_puzzle.png)
- [tests/bamboo.jpeg](tests/bamboo.jpeg)
- [tests/image.webp](tests/image.webp)
- [tests/panda.jpg](tests/panda.jpg)
- [tests/test_hf_model.py](tests/test_hf_model.py)

</details>



This page provides guidelines and information for those who want to contribute to the InternLM project. It covers the code quality standards, testing requirements, contribution workflows, and repository maintenance procedures. For information about InternLM's development ecosystem and training tools, see [Training Ecosystem](#5.1).

## Code Quality and Standards

InternLM follows Google's Python style guide as indicated by the `.pylintrc` configuration. Contributors are expected to adhere to these standards and use the provided pre-commit hooks to ensure code quality before submitting pull requests.

### Pre-commit Hooks

The project uses pre-commit hooks to automate code quality checks. These hooks are defined in the [.pre-commit-config.yaml]() file. To set up pre-commit:

```bash
pip install pre-commit
pre-commit install
```

The following hooks are configured:

| Hook Type | Tool | Purpose |
|-----------|------|---------|
| Linting | flake8 | Checks for PEP8 compliance and other code quality issues |
| Import Sorting | isort | Ensures imports are properly organized |
| Formatting | yapf | Formats code according to style guidelines |
| Spelling | codespell | Checks for spelling errors in code |
| Markdown | mdformat | Ensures consistent Markdown formatting |
| Documentation | docformatter | Formats docstrings for consistency |
| General | Various pre-commit hooks | Checks for trailing whitespace, YAML validity, etc. |

Sources: [.pre-commit-config.yaml]()

### Linting Requirements

The project uses flake8 with specific configuration as seen in [.github/workflows/lint_check.yaml:18-21]():

- Maximum line length: 120 characters
- Ignored errors: F403, F405, W504, W503, E203

Linting checks run automatically on pull requests to ensure code quality.

Sources: [.github/workflows/lint_check.yaml]()

## Testing Infrastructure and CI/CD

InternLM uses a comprehensive test suite and continuous integration to maintain code quality.

Contribution Process Flow

```mermaid
flowchart TD
    Developer["Developer"] --> CreateIssue["Create Issue or Pick Existing One"]
    CreateIssue --> ForkRepo["Fork Repository"]
    ForkRepo --> CreateBranch["Create Branch"]
    CreateBranch --> MakeChanges["Make Changes"]
    MakeChanges --> RunPrecommit["Run Pre-commit Hooks"]
    RunPrecommit --> RunTests["Run Tests"]
    RunTests --> SubmitPR["Submit Pull Request"]
    SubmitPR --> CodeReview["Code Review"]
    CodeReview --> ChangesRequested{"Changes Requested?"}
    ChangesRequested -- "Yes" --> MakeChanges
    ChangesRequested -- "No" --> MergePR["Merge PR"]
    MergePR --> CloseIssue["Close Issue"]
    
    subgraph PrecommitHooks["Pre-commit Hooks (.pre-commit-config.yaml)"]
        Flake8["flake8"]
        Isort["isort"]
        Yapf["yapf"]
        Codespell["codespell"]
        MDFormat["mdformat"]
    end
    
    RunPrecommit --> Flake8
    RunPrecommit --> Isort
    RunPrecommit --> Yapf
    RunPrecommit --> Codespell
    RunPrecommit --> MDFormat
```

Sources: [.pre-commit-config.yaml](), [.github/workflows/lint_check.yaml]()

### Test Suite Overview

The test suite in the `tests/` directory is organized by model type and functionality. Each test class focuses on a specific model type or capability:

| Test Class | Purpose | File |
|------------|---------|------|
| TestChat | Tests chat model functionality | tests/test_hf_model.py |
| TestBase | Tests base model functionality | tests/test_hf_model.py |
| TestMath | Tests math model capabilities | tests/test_hf_model.py |
| TestReward | Tests reward model scoring | tests/test_hf_model.py |
| TestMMModel | Tests multimodal model functionality | tests/test_hf_model.py |
| TestMMVlModel | Tests vision-language model functionality | tests/test_hf_model.py |
| TestXcomposer2d5Model | Tests Xcomposer2.5 model functionality | tests/test_hf_model.py |
| TestChatAwq | Tests AWQ-quantized chat models | tests/test_hf_model.py |

Testing Infrastructure

```mermaid
flowchart TD
    Tests["Tests"] --> LocalTests["Local Tests"]
    Tests --> CITests["CI Tests"]
    
    LocalTests --> PyTest["pytest Command"]
    PyTest --> TestHFModel["tests/test_hf_model.py"]
    
    CITests --> PRTests["PR Tests (lint_check.yaml)"]
    CITests --> DailyTests["Daily Tests (daily_tests.yaml)"]
    
    PRTests --> LintChecks["Lint Checks (flake8, isort)"]
    PRTests --> ModelTests["Model Tests"]
    
    DailyTests --> TransformersTests["Transformers Compatibility (v4.38.0 & latest)"]
    DailyTests --> ModelPerformanceTests["Model Performance Tests"]
    DailyTests --> FeishuNotification["Feishu Notification on Failure"]
    
    subgraph TestComponents["Test Components in test_hf_model.py"]
        TestChat["TestChat - Chat Model Tests"]
        TestBase["TestBase - Base Model Tests"]
        TestMath["TestMath - Math Model Tests"]
        TestReward["TestReward - Reward Model Tests"]
        TestMMModel["TestMMModel - Multimodal Tests"]
        TestMMVlModel["TestMMVlModel - Vision-Language Tests"]
        TestXcomposer["TestXcomposer2d5Model - Composer Tests"]
        TestChatAwq["TestChatAwq - AWQ Model Tests"]
        AssertModel["assert_model() Function"]
    end
    
    ModelTests --> TestComponents
```

Sources: [tests/test_hf_model.py](), [.github/workflows/daily_tests.yaml]()

### Daily Automated Tests

Daily automated tests run via the [.github/workflows/daily_tests.yaml]() workflow to ensure the model's compatibility with various environments and dependencies. Key aspects include:

- Tests run on a specific SLURM partition (`llm_s`)
- Tests use a conda environment (`internlm-model-base`)
- Tests check model loading with multiple transformers versions (4.38.0 and latest)
- Tests install specific dependencies including:
  - torch 2.2.2
  - flash-attention
  - auto-gptq 0.6.0
  - lmdeploy
- Failed tests trigger notifications to team members via Feishu webhook

The tests verify:
- Model loading and inference on GPU
- Chat functionality with various prompts
- Math capabilities
- Reward model scoring
- Multimodal capabilities

Sources: [.github/workflows/daily_tests.yaml:1-72]()

### Running Tests Locally

To run tests locally, use pytest with the following command:

```bash
pytest -s -v --color=yes ./tests/test_hf_model.py
```

This command runs all the tests in the test_hf_model.py file with verbose output.

Sources: [.github/workflows/daily_tests.yaml:53]()

## Issue and PR Management

InternLM uses GitHub's issue and PR system with automated processes to keep the repository organized.

Issue and PR Lifecycle

```mermaid
flowchart TD
    IssueCreated["Issue or PR Created"] --> ActiveDevelopment["Active Development"]
    ActiveDevelopment --> ActivityCheck{"Activity in 7 days? (stale.yml)"}
    ActivityCheck -- "Yes" --> ActiveDevelopment
    ActivityCheck -- "No" --> MarkedStale["Marked as Stale"]
    MarkedStale --> StaleActivityCheck{"Activity in 7 days?"}
    StaleActivityCheck -- "Yes" --> ActiveDevelopment
    StaleActivityCheck -- "No" --> AutoClosed["Automatically Closed"]
    
    subgraph ExemptFromStaleProcess["Exempt From Stale Process"]
        EnhancementLabel["Issues labeled 'enhancement'"]
        PlannedLabel["Issues labeled 'planned'"]
    end
    
    EnhancementLabel --> ActiveDevelopment
    PlannedLabel --> ActiveDevelopment
```

Sources: [.github/workflows/stale.yml]()

### Handling Stale Issues and PRs

The repository uses an automated process defined in [.github/workflows/stale.yml]() to handle stale issues and PRs:

- The stale check runs daily at 01:30 a.m. UTC
- Issues and PRs without activity for 7 days are marked as stale
- If no activity occurs within another 7 days, they are automatically closed
- Issues labeled as "enhancement" or "planned" are exempt from this process
- The stale label is automatically removed when the issue or PR is updated or commented on
- Custom messages are provided for stale and closed issues/PRs
- A maximum of 50 issues/PRs are processed per run

Sources: [.github/workflows/stale.yml:1-33]()

## Code Quality Tools

InternLM uses a variety of tools to maintain code quality throughout the repository.

Code Quality Toolchain

```mermaid
flowchart TD
    CodeQualityTools["Code Quality Tools"] --> Linting["Linting"]
    CodeQualityTools --> Formatting["Formatting"]
    CodeQualityTools --> StaticAnalysis["Static Analysis"]
    CodeQualityTools --> OtherChecks["Other Checks"]
    
    Linting --> Flake8["flake8 (lint_check.yaml)"]
    Linting --> Pylint["pylint (.pylintrc)"]
    
    Formatting --> Isort["isort (pre-commit-config.yaml)"]
    Formatting --> Yapf["yapf (pre-commit-config.yaml)"]
    Formatting --> Docformatter["docformatter (pre-commit-config.yaml)"]
    
    StaticAnalysis --> SonarQube["SonarQube (sonar.yaml)"]
    
    OtherChecks --> PrecommitHooks["pre-commit hooks"]
    OtherChecks --> Codespell["codespell"]
    OtherChecks --> MDFormat["Markdown formatting"]
    
    subgraph LintingConfig["Linting Configuration"]
        MaxLineLength["Max Line Length: 120"]
        IgnoredErrors["Ignored Errors: F403, F405, W504, W503, E203"]
    end
    
    Flake8 --> MaxLineLength
    Flake8 --> IgnoredErrors
```

Sources: [.pre-commit-config.yaml](), [.github/workflows/lint_check.yaml](), [.github/workflows/sonar.yaml](), [.pylintrc]()

### Static Code Analysis

The project uses SonarQube for static code analysis as defined in [.github/workflows/sonar.yaml]() to identify code smells, bugs, and security vulnerabilities. This workflow can be triggered manually and uses the sonarsource/sonarqube-scan-action to perform the analysis.

Sources: [.github/workflows/sonar.yaml:1-17]()

## Repository Maintenance

InternLM uses several GitHub Actions workflows to maintain the repository:

1. **Lint Checking** ([.github/workflows/lint_check.yaml]()):
   - Triggered on push and pull requests to main and develop branches
   - Runs flake8 and isort checks

2. **Daily Tests** ([.github/workflows/daily_tests.yaml]()):
   - Runs daily at 19:48 UTC
   - Tests model compatibility with different transformers versions
   - Notifies via Feishu on failure

3. **Stale Issue Management** ([.github/workflows/stale.yml]()):
   - Runs daily at 01:30 UTC
   - Marks and closes stale issues and PRs

4. **Static Code Analysis** ([.github/workflows/sonar.yaml]()):
   - Manual trigger workflow
   - Runs SonarQube analysis

These automated workflows help maintain code quality and keep the repository organized.

Sources: [.github/workflows/lint_check.yaml](), [.github/workflows/daily_tests.yaml](), [.github/workflows/stale.yml](), [.github/workflows/sonar.yaml]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daily_tests.yaml](.github/workflows/daily_tests.yaml)
- [tests/bamboo.jpeg](tests/bamboo.jpeg)
- [tests/image.webp](tests/image.webp)
- [tests/panda.jpg](tests/panda.jpg)
- [tests/test_hf_model.py](tests/test_hf_model.py)

</details>



This page documents the testing infrastructure and continuous integration processes used in the InternLM project. It describes how models are automatically tested to ensure quality and functionality, and how the CI system is configured to maintain reliability across the codebase.

## Daily Testing Workflow

InternLM implements a daily automated testing system through GitHub Actions to continuously validate model functionality. This ensures models remain compatible with different versions of the Transformers library and perform as expected.

```mermaid
flowchart TD
    trigger["GitHub Actions Trigger"] --> triggerType{"Trigger Type"}
    triggerType -->|"Schedule: 48 19 * * *"| runJob["Run HF_model Job"]
    triggerType -->|"workflow_dispatch"| runJob
    
    runJob --> condaEnv["Create conda environment from internlm-model-base"]
    condaEnv --> installDeps["Install dependencies:
    - transformers (4.38.0 and latest)
    - torch 2.2.2
    - flash_attn 2.5.8
    - lmdeploy 0.5.0"]
    
    installDeps --> runTests["Run tests with pytest:
    srun -p llm_s --gpus-per-task=2 
    pytest -s -v tests/test_hf_model.py"]
    
    runTests --> testResult{"Tests Pass?"}
    testResult -->|"No"| notify["Notify to Feishu"]
    testResult -->|"Yes"| complete["Workflow Complete"]
    
    notify --> cleanup["Remove environment"]
    complete --> cleanup
```

The workflow runs daily at 19:48 UTC and tests two Transformers library versions:
- Specific version (4.38.0)
- Latest version

The workflow executes on a custom runner labeled `t_cluster` and uses SLURM for GPU allocation.

Sources: [.github/workflows/daily_tests.yaml:1-58]()

## Test Suite Architecture

The test suite in `tests/test_hf_model.py` provides comprehensive coverage of different model types and functionalities in the InternLM family.

```mermaid
classDiagram
    class TestBase {
        +test_demo_default(model_name, usefast)
        -assert_model(response)
    }
    
    class TestChat {
        +test_demo_default(model_name, usefast)
        -assert_model(response)
    }
    
    class TestMath {
        +test_demo_default(model_name, usefast)
        -assert_model(response)
    }
    
    class TestMMModel {
        +test_demo_default(model_name)
        -InternLMXComposer2QForCausalLM
    }
    
    class TestMMVlModel {
        +test_demo_default(model_name)
    }
    
    class TestReward {
        +test_demo_default(model_name, usefast)
    }
    
    class TestXcomposer2d5Model {
        +test_video_understanding(model_name)
        +test_multi_image_understanding(model_name)
        +test_high_resolution_default(model_name)
        +test_introduce_web_default(model_name)
        +test_resume_to_webset_default(model_name)
        +test_screen_to_webset_default(model_name)
        +test_write_artical_default(model_name)
    }
    
    class TestChatAwq {
        +test_demo_default(model_name)
    }
    
    class InternLMXComposer2QForCausalLM {
        +layers_block_name: str
        +outside_layer_modules: list
        +inside_layer_modules: list
    }
```

Each test class is responsible for a specific model type and performs functionality verification using a consistent pattern:
1. Load model and tokenizer
2. Process test prompts
3. Validate responses

Sources: [tests/test_hf_model.py:1-344]()

## Model Testing Process

The following diagram illustrates the standard testing flow for InternLM models:

```mermaid
sequenceDiagram
    participant pytest as "pytest"
    participant tokenizer as "AutoTokenizer"
    participant model as "AutoModelForCausalLM"
    participant assert as "assert_model()"

    pytest->>tokenizer: from_pretrained(model_name, trust_remote_code=True)
    pytest->>model: from_pretrained(model_name, torch_dtype=torch.float16, trust_remote_code=True)
    model->>model: eval()
    
    loop For each prompt
        pytest->>tokenizer: Tokenize prompt
        tokenizer-->>pytest: inputs
        pytest->>model: chat(tokenizer, prompt, history)
        model-->>pytest: response, history
        pytest->>assert: assert_model(response)
        assert-->>pytest: Validation result
    end

    loop For streaming test
        pytest->>model: stream_chat(tokenizer, prompt, history)
        model-->>pytest: response chunks, history
        pytest->>assert: assert_model(response)
        assert-->>pytest: Validation result
    end
```

The testing process ensures models can:
1. Load correctly with appropriate precision (typically float16)
2. Process prompts and generate coherent responses
3. Maintain conversation history properly
4. Stream responses incrementally

Sources: [tests/test_hf_model.py:19-63]()

## Tested Model Variants

The test suite covers all major model variants in the InternLM ecosystem:

```mermaid
graph TD
    root["InternLM Models"] --> internlm2["InternLM2"]
    root --> internlm2_5["InternLM2.5"]
    root --> xcomposer["XComposer Series"]
    
    internlm2 --> base2["Base Models:
    - internlm2-7b
    - internlm2-20b
    - internlm2-1_8b"]
    
    internlm2 --> chat2["Chat Models:
    - internlm2-chat-7b
    - internlm2-chat-20b
    - internlm2-chat-1_8b
    - internlm2-chat-20b-4bits"]
    
    internlm2 --> math2["Math Models:
    - internlm2-math-7b
    - internlm2-math-plus-7b
    - internlm2-math-plus-1_8b"]
    
    internlm2 --> reward["Reward Models:
    - internlm2-7b-reward
    - internlm2-20b-reward
    - internlm2-1_8b-reward"]
    
    internlm2_5 --> base2_5["Base Models:
    - internlm2_5-7b
    - internlm2_5-20b"]
    
    internlm2_5 --> chat2_5["Chat Models:
    - internlm2_5-7b-chat
    - internlm2_5-20b-chat
    - internlm2_5-1_8b-chat"]
    
    xcomposer --> xcomp_models["Models:
    - internlm-xcomposer2-7b
    - internlm-xcomposer2-vl-7b
    - internlm-xcomposer2d5-7b"]
    
    xcomposer --> quant_models["Quantized Models:
    - internlm-xcomposer2-7b-4bit
    - internlm-xcomposer2-vl-7b-4bit"]
```

The test infrastructure is designed to accommodate new model variants with minimal changes to the test code. The parametrized testing approach in pytest allows for easy addition of new models to test matrices.

Sources: [tests/test_hf_model.py:22-29, 69-76, 115-120, 155-158, 217-220, 274-277, 350-351, 398-401, 447-450, 478-481, 513-515, 542-543, 568-571, 626-628]()

## Multimodal Testing

Multimodal models require specialized testing procedures to verify their ability to process images, videos, and generate multimodal outputs.

The following table outlines the multimodal testing components:

| Model Type | Test Capabilities | Test Assets | Assertions |
|------------|-----------------|------------|------------|
| XComposer2 | Image understanding | `tests/panda.jpg`, `tests/bamboo.jpeg` | Verify panda detection |
| XComposer2-VL | Vision-language | `tests/image.webp` | Verify text recognition |
| XComposer2.5 | Video understanding | `liuxiang.mp4` | Verify athlete recognition |
| XComposer2.5 | Multi-image understanding | `cars1.jpg`, `cars2.jpg`, etc. | Verify car recognition |
| XComposer2.5 | Web page generation | Text prompt | Verify HTML output |
| XComposer2.5 | Resume to webpage | `resume.md` | Verify HTML conversion |
| XComposer2.5 | Article writing | Text prompt | Verify content generation |

For image processing tests, the workflow includes:
1. Loading image assets 
2. Processing them with the model's vision processor
3. Combining with text prompts
4. Verifying the model's ability to recognize and describe image content

Sources: [tests/test_hf_model.py:150-209, 212-251, 347-607], [tests/panda.jpg](), [tests/bamboo.jpeg]()

## Notification System

The CI system includes an automated notification pipeline for test failures:

```mermaid
flowchart LR
    testFailure["Test Failure"] --> branchCheck{"Branch = develop or main?"}
    branchCheck -->|"Yes"| sendNotification["Send to Feishu"]
    branchCheck -->|"No"| skipNotification["Skip notification"]
    
    sendNotification --> notificationContent["Content includes:
    - Repository name
    - Run ID
    - Link to failed run
    - Tagged responsible user"]
```

The notification system:
1. Only triggers for failures on main production branches
2. Uses Feishu's webhook API to deliver notifications
3. Includes contextual information for rapid debugging

Sources: [.github/workflows/daily_tests.yaml:61-72]()

## Continuous Integration Strategy

The InternLM CI strategy focuses on:

1. **Model Quality Assurance**:
   - Validating that models load correctly
   - Ensuring appropriate output for different input types
   - Verifying correct chat behavior and history tracking
   - Confirming math models can solve basic problems
   - Testing multimodal capabilities for image/video understanding

2. **Compatibility Verification**:
   - Testing with specific and latest transformers versions
   - Verifying quantized model functionality (4-bit models)
   - Testing across different model sizes (1.8B, 7B, 20B parameters)

3. **Reliability Monitoring**:
   - Daily automated testing
   - Immediate notifications for failures
   - Targeted testing of each model family

The CI system is designed to catch regressions early, ensuring the continued reliability of models available through the InternLM repository.

Sources: [.github/workflows/daily_tests.yaml](), [tests/test_hf_model.py]()

---

# Page: Code Quality and Standards

# Code Quality and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint_check.yaml](.github/workflows/lint_check.yaml)
- [.github/workflows/sonar.yaml](.github/workflows/sonar.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [assets/solve_puzzle.png](assets/solve_puzzle.png)

</details>



This page documents the code quality tools, style guidelines, and enforcement mechanisms used within the InternLM repository. It covers the static analysis tools, linters, formatters, pre-commit hooks, and continuous integration checks that ensure consistent code quality across all contributions. For information about contributing to the project, see [Contributing](#6) and for details about testing infrastructure, see [Testing and CI/CD](#6.1).

## Style Guidelines

InternLM follows established Python coding standards with specific customizations to ensure code readability and maintainability.

### Python Style Standards

The codebase adheres primarily to:

1. **PEP 8** - Python's official style guide with some modifications:
   - Maximum line length: 120 characters (rather than 80)
   - Specific exceptions for line length like URLs and imports
   - Special handling for E203 (whitespace before ':')

2. **Google Python Style Guide** - Used as a foundation for further style enforcement through Pylint configuration

3. **Project-specific conventions**:
   - Single quotes are preferred over double quotes for strings
   - Trailing whitespace is prohibited
   - All files must end with a single newline
   - Mixed line endings are standardized to LF (Unix-style)

Sources: [.pre-commit-config.yaml:1-45](), [.pylintrc:1-429](), [.github/workflows/lint_check.yaml:1-27]()

## Code Quality Tools

The InternLM repository employs multiple tools to enforce code quality standards, running at different stages of the development process.

```mermaid
flowchart TD
    subgraph "Code Quality Tools"
        direction LR
        
        subgraph "Linters"
            flake8["flake8
            (PEP 8 verification)"]
            isort["isort
            (import sorting)"]
            pylint["pylint
            (static analysis)"]
        end
        
        subgraph "Formatters"
            yapf["yapf
            (code formatting)"]
            docformatter["docformatter
            (docstring formatting)"]
            mdformat["mdformat
            (markdown formatting)"]
        end
        
        subgraph "Quality Scanners"
            codespell["codespell
            (spelling checker)"]
            sonarqube["SonarQube
            (comprehensive analysis)"]
        end
        
        subgraph "Git Hooks"
            precommit["pre-commit
            (pre-commit checks)"]
            endoffile["end-of-file-fixer"]
            trailing["trailing-whitespace"]
            mergechecker["check-merge-conflict"]
        end
    end
```

Sources: [.pre-commit-config.yaml:1-45](), [.github/workflows/sonar.yaml:1-17]()

### Linters

1. **Flake8**: Enforces PEP 8 style guide with specific configurations:
   - Maximum line length: 120 characters
   - Disabled rules: F403, F405, W504, W503, E203
   
2. **isort**: Ensures imports are sorted alphabetically and separated into sections:
   - Standard library imports
   - Related third-party imports
   - Local application/library specific imports
   - Uses black profile for formatting compatibility

3. **Pylint**: Comprehensive static analysis tool with customized rules based on Google's style guide

Sources: [.github/workflows/lint_check.yaml:17-26](), [.pylintrc:1-429]()

### Formatters

1. **YAPF (Yet Another Python Formatter)**: Automatically formats code according to style rules

2. **docformatter**: Formats docstrings to ensure consistency:
   - Wraps descriptions at 79 characters
   - Applies in-place formatting

3. **mdformat**: Ensures Markdown files follow consistent formatting:
   - Enforces numbered lists
   - Standardizes table widths
   - Uses OpenMMLab-specific Markdown conventions

Sources: [.pre-commit-config.yaml:10-44]()

### Code Quality Scanners

1. **codespell**: Checks code and documentation for common spelling mistakes

2. **SonarQube**: Performs comprehensive code analysis to detect:
   - Code smells (design problems)
   - Bugs
   - Security vulnerabilities
   - Duplicated code

Sources: [.pre-commit-config.yaml:14-17](), [.github/workflows/sonar.yaml:1-17]()

## Continuous Quality Enforcement

InternLM implements a multi-layered approach to enforcing code quality, applying checks at different stages of the development workflow.

```mermaid
flowchart LR
    Dev["Developer"] --> LocalDev["Local Development"]
    LocalDev --> PreCommit["Pre-commit Hooks"]
    PreCommit --> Commit["Git Commit"]
    Commit --> Push["Git Push"]
    Push --> PR["Pull Request"]
    PR --> GHActions["GitHub Actions"]
    
    subgraph "Local Quality Gates"
        LocalDev
        PreCommit
    end
    
    subgraph "CI Quality Gates"
        GHActions --> LintCheck["lint-check
        workflow"]
        GHActions --> SonarScan["SonarQube Scan
        workflow"]
        
        LintCheck --> Flake8Run["Run flake8"]
        LintCheck --> IsortRun["Run isort"]
        
        SonarScan --> SonarAnalysis["Code Analysis"]
    end
    
    PR --> Review["Code Review"]
    Review --> Merge["Merge to main"]
```

Sources: [.github/workflows/lint_check.yaml:1-27](), [.github/workflows/sonar.yaml:1-17](), [.pre-commit-config.yaml:1-45]()

### Pre-commit Hooks

Pre-commit hooks run automatically before each commit to catch issues early:

| Hook | Purpose |
|------|---------|
| flake8 | Checks code against PEP 8 style guide |
| isort | Verifies imports are properly sorted |
| yapf | Ensures code formatting is consistent |
| codespell | Catches spelling errors in code and comments |
| trailing-whitespace | Removes trailing whitespace |
| check-yaml | Validates YAML file syntax |
| end-of-file-fixer | Ensures files end with a single newline |
| requirements-txt-fixer | Sorts requirements files |
| double-quote-string-fixer | Converts double quotes to single quotes |
| check-merge-conflict | Prevents committing merge conflict markers |
| fix-encoding-pragma | Removes unnecessary encoding headers |
| mixed-line-ending | Fixes mixed line endings |
| mdformat | Formats Markdown files consistently |
| docformatter | Formats docstrings |

Sources: [.pre-commit-config.yaml:1-45]()

### GitHub Actions Workflows

Automated workflows ensure code quality standards even if pre-commit hooks aren't used:

1. **lint-check Workflow**:
   - Triggered on push events and pull requests to main and develop branches
   - Runs flake8 with specific configurations
   - Checks isort compliance

2. **SonarQube Workflow**:
   - Triggered manually via workflow dispatch
   - Performs comprehensive code analysis with SonarQube
   - Reports issues to the SonarQube dashboard

Sources: [.github/workflows/lint_check.yaml:1-27](), [.github/workflows/sonar.yaml:1-17]()

## Pylint Configuration

InternLM uses a customized Pylint configuration based on Google's Python style guide. Key features include:

1. **Message Control**:
   - Disables certain warnings that are too restrictive
   - Focuses on high-impact issues

2. **Naming Conventions**:
   - Regular expressions define acceptable naming patterns for:
     - Functions, variables, constants
     - Classes, methods, modules
     - Attributes, arguments

3. **Format Specifications**:
   - 120-character maximum line length
   - 4-space indentation

4. **Documentation Requirements**:
   - Docstrings required for functions/classes over 10 lines
   - Certain patterns exempt from docstring requirements

Sources: [.pylintrc:1-429]()

## Contributing Code

When contributing to InternLM, follow these steps to ensure your code meets quality standards:

1. **Set up pre-commit hooks**:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

2. **Run checks before pushing**:
   - Let pre-commit hooks run automatically, or
   - Run manually with `pre-commit run --all-files`

3. **Address linter warnings**:
   - Fix all flake8 and isort issues
   - Run yapf to format your code automatically

4. **Ensure documentation quality**:
   - Use docformatter for docstrings
   - Use mdformat for Markdown files

5. **Pass all CI checks**:
   - GitHub Actions checks must pass on pull requests
   - Address any SonarQube issues

Sources: [.pre-commit-config.yaml:1-45](), [.github/workflows/lint_check.yaml:1-27]()

## Recommended Development Setup

For the smoothest experience contributing to InternLM, we recommend configuring your development environment with:

1. **Editor/IDE integrations** for:
   - flake8
   - isort
   - yapf
   - pylint

2. **Local pre-commit hooks** to catch issues before pushing

3. **Editor configuration** matching repository settings:
   - Line ending: LF
   - Indent size: 4 spaces
   - Max line length: 120 characters

This setup ensures code will pass quality checks before it reaches CI systems, saving development time and creating a more seamless contribution experience.

Sources: [.pre-commit-config.yaml:1-45](), [.pylintrc:261-289]()

---

# Page: Repository Maintenance

# Repository Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)

</details>



This document outlines the processes and workflows used to maintain the InternLM repository, focusing on issue and pull request management. It provides technical details on the automated systems that help keep the repository organized and responsive to contributor activity.

For information on testing infrastructure and continuous integration, see [Testing and CI/CD](#6.1). For code quality tools and standards, refer to [Code Quality and Standards](#6.2).

## Automated Maintenance Workflows

The InternLM repository employs automated workflows to maintain repository health and ensure timely responses to issues and pull requests.

### Stale Issues and PRs Management

The primary automated maintenance tool is the stale workflow, which manages inactive issues and pull requests to prevent accumulation of stagnant contributions.

```mermaid
flowchart LR
    GHActionsScheduler["GitHub Actions Scheduler"] --> CronJob["Cron Job (30 1 * * *)"]
    CronJob --> StaleWorkflow["actions/stale@v7"]
    StaleWorkflow --> ProcessIssues["Process Issues (50 per run)"]
    StaleWorkflow --> ProcessPRs["Process PRs (50 per run)"]
    ProcessIssues --> MarkIssues["Mark Stale Issues"]
    ProcessIssues --> UnmarkIssues["Unmark Updated Issues"]
    ProcessPRs --> MarkPRs["Mark Stale PRs"]
    ProcessPRs --> UnmarkPRs["Unmark Updated PRs"]
    MarkIssues --> CloseIssues["Close Stale Issues"]
    MarkPRs --> ClosePRs["Close Stale PRs"]
```

Sources: [.github/workflows/stale.yml:1-33]()

The stale workflow is configured in `stale.yml` and runs daily at 01:30 AM (based on the cron setting `30 1 * * *`). It processes up to 50 items per run and performs the following actions:

- Marks issues as stale after 7 days of inactivity (see `days-before-issue-stale: 7` in configuration)
- Marks PRs as stale after 7 days of inactivity (see `days-before-pr-stale: 7`)
- Closes stale issues and PRs after an additional 7 days without activity
- Automatically removes the stale label when items are updated or commented on

Issues labeled as "enhancement" or "planned" are exempt from being marked as stale to ensure planned work isn't prematurely closed.

Sources: [.github/workflows/stale.yml:1-33]()

## Issue Lifecycle Management

Issues in the InternLM repository follow a defined lifecycle from creation to resolution, with automated processes helping manage stale issues.

```mermaid
flowchart TD
    IssueCreated["Issue Created"] --> IssueTriage["Issue Triaged"]
    IssueTriage --> IssueLabeled["Issue Labeled"]
    IssueLabeled --> ActionRequired{"Action Required?"}
    ActionRequired -->|"Yes"| InProgress["In Progress"]
    ActionRequired -->|"No"| WontFix["Won't Fix/Invalid"]
    WontFix --> DaysBeforeStale["7 Days Inactivity"]
    DaysBeforeStale --> StaleIssue["Marked as Stale"]
    StaleIssue --> DaysBeforeClose["7 More Days Inactivity"]
    DaysBeforeClose --> AutoClose["Automatically Closed"]
    InProgress --> PRCreated["PR Created"]
    PRCreated --> IssueResolved["Issue Resolved"]
    IssueResolved --> IssueClosed["Issue Closed"]
    StaleIssue --> IssueUpdated["Issue Updated/Commented"]
    IssueUpdated --> RemoveStale["Stale Label Removed"]
    RemoveStale --> IssueTriage
    
    IssueLabeled -->|"enhancement/planned"| InProgress
```

Sources: [.github/workflows/stale.yml:1-33]()

### Issue Stale Messages

When an issue is marked as stale, a predefined message is automatically added as a comment:

```
This issue is marked as stale because it has been marked as invalid or awaiting response for 7 days without any further response. It will be closed in 7 days if the stale label is not removed or if there is no further response.
```

When a stale issue is closed, the following message is added:

```
This issue is closed because it has been stale for 7 days. Please open a new issue if you have similar issues or you have any new updates now.
```

Sources: [.github/workflows/stale.yml:20-23]()

## Pull Request Lifecycle Management

Pull requests follow a similar lifecycle to issues, with automated processes to ensure timely review and management.

```mermaid
flowchart TD
    PRCreated["PR Created"] --> PRReviewed["PR Reviewed"]
    PRReviewed --> ChangesRequested{"Changes Requested?"}
    ChangesRequested -->|"Yes"| ChangesApplied["Changes Applied"]
    ChangesApplied --> PRReviewed
    ChangesRequested -->|"No"| Approved["Approved"]
    Approved --> Merged["Merged"]
    Merged --> PRClosed["PR Closed"]
    PRReviewed --> DaysBeforeStale["7 Days Inactivity"]
    DaysBeforeStale --> StalePR["Marked as Stale"]
    StalePR --> DaysBeforeClose["7 More Days Inactivity"]
    DaysBeforeClose --> AutoClose["Automatically Closed"]
    StalePR --> PRUpdated["PR Updated/Commented"]
    PRUpdated --> RemoveStale["Stale Label Removed"]
    RemoveStale --> PRReviewed
```

Sources: [.github/workflows/stale.yml:1-33]()

### PR Stale Messages

When a PR is marked as stale, this message is added:

```
This PR is marked as stale because there has been no activity in the past 7 days. It will be closed in 7 days if the stale label is not removed or if there is no further updates.
```

When a stale PR is closed, this message is added:

```
This PR is closed because it has been stale for 7 days. Please reopen this PR if you have any updates and want to keep contributing the code.
```

Sources: [.github/workflows/stale.yml:21-24]()

## Repository Maintenance Best Practices

For maintaining the InternLM repository effectively, the following best practices are recommended:

### Issue Management

| Task | Description |
|------|-------------|
| Triage | Promptly review new issues and assign appropriate labels |
| Labeling | Use "enhancement" or "planned" for features/fixes that should not be auto-closed |
| Response | Provide timely feedback to issue reporters |
| Closing | Close resolved issues with clear resolution comments |

### PR Management

| Task | Description |
|------|-------------|
| Review | Aim to review PRs within 7 days to prevent them being marked stale |
| Feedback | Provide clear, actionable feedback on changes requested |
| Testing | Ensure PRs pass all tests before merging |
| Merging | Use appropriate merge strategy based on PR content |

## Integration with Other Maintenance Systems

The repository maintenance processes integrate with other systems in the InternLM project:

```mermaid
flowchart TB
    RepoMaintenance["Repository Maintenance"] --- CICD["CI/CD Pipeline"]
    RepoMaintenance --- CodeQuality["Code Quality Standards"]
    RepoMaintenance --- TestInfra["Testing Infrastructure"]
    RepoMaintenance --- IssueTracking["Issue Tracking"]
    RepoMaintenance --- PRMgmt["PR Management"]
    
    CICD --- AutoTests["Automated Tests"]
    CodeQuality --- LintRules["Linting Rules"]
    TestInfra --- TestCoverage["Test Coverage"]
    IssueTracking --- IssueLabels["Issue Labels"]
    PRMgmt --- PRReviews["PR Reviews"]
    
    RepoMaintenance --- StaleWorkflow["stale.yml Workflow"]
    StaleWorkflow --- StaleIssues["Stale Issues Management"]
    StaleWorkflow --- StalePRs["Stale PRs Management"]
```

Sources: [.github/workflows/stale.yml:1-33]()

## Conclusion

The InternLM repository maintenance system uses GitHub Actions to automate much of the mundane work of managing stale issues and pull requests. The `stale.yml` workflow is the central component of this system, automatically tracking inactive contributions and taking appropriate actions based on configurable timeframes.

By exempting issues labeled as "enhancement" or "planned," the system ensures that important planned work is not prematurely closed while still maintaining overall repository tidiness.