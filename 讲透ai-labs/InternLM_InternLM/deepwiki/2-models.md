<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM · page 2 Models · fetched 2026-11-19 -->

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

