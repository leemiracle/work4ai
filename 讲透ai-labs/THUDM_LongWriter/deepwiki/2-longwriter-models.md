<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongWriter · page 2 LongWriter Models · fetched 2026-11-19 -->

# LongWriter Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_jp.md](README_jp.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

This document provides technical details about the LongWriter models, which are designed to generate ultra-long-form content (10,000+ words) from long context LLMs. The document covers model architecture, capabilities, deployment options, and technical specifications for two primary models: LongWriter-glm4-9b and LongWriter-llama3.1-8b.

For information about how these models are trained, see [Training Pipeline](#3). For details on how training data is constructed, see [AgentWrite Pipeline](#4). For deployment instructions, see [Deployment Options](#5).

## Model Variants

LongWriter offers two primary model variants, based on different foundation models:

| Model | Base Model | Paper Reference | Parameters | Special Capabilities |
|-------|------------|-----------------|------------|----------------------|
| LongWriter-glm4-9b | GLM-4-9B | "LongWriter-9B-DPO" | 9B | Optimized generation quality with DPO tuning |
| LongWriter-llama3.1-8b | Meta-Llama-3.1-8B | "LongWriter-8B" | 8B | Enhanced generation efficiency |

Both models are designed to handle ultra-long text generation tasks, with the ability to produce coherent content exceeding 10,000 words.

Sources: [README.md:32-34]()

## Model Architecture Overview

```mermaid
flowchart TD
    subgraph "LongWriter System"
        FoundationModels["Foundation Models"]
        LWModels["LongWriter Models"]
        Deployment["Deployment Options"]
        
        subgraph "Foundation Models"
            GLM["GLM-4-9B"]
            Llama["Meta-Llama-3.1-8B"]
        end
        
        subgraph "LongWriter Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        subgraph "Deployment Options"
            Trans["Transformers API"]
            VLLM["vLLM Inference"]
            Web["Web Demo"]
        end
        
        GLM --> LW1
        Llama --> LW2
        
        LW1 --> Trans
        LW1 --> VLLM
        LW1 --> Web
        
        LW2 --> Trans
        LW2 --> VLLM
        LW2 --> Web
    end
```

The diagram shows the relationship between foundation models, LongWriter models, and deployment options. The LongWriter models are built upon their respective foundation models through fine-tuning, and can be deployed through several methods.

Sources: [README.md:32-49]()

## Model Integration in Training Pipeline

```mermaid
flowchart LR
    subgraph "Training"
        Data["LongWriter-6k Dataset"]
        Process["Data Processing"]
        Train["LoRA Training"]
        BaseModels["Base Models"]
        LWModels["LongWriter Models"]
        
        subgraph "Data Processing"
            Tokenize["Pre-tokenization"]
            Sort["Sort and Group"]
        end
        
        subgraph "Base Models"
            GLM["GLM-4-9B"]
            Llama["Meta-Llama-3.1-8B"]
        end
        
        subgraph "LongWriter Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        Data --> Tokenize
        Tokenize --> Sort
        Sort --> Train
        
        GLM --> Train
        Llama --> Train
        
        Train --> LW1
        Train --> LW2
    end
```

This diagram illustrates how the LongWriter models fit into the training pipeline. The process starts with the LongWriter-6k dataset, which undergoes pre-tokenization and organization before being used to fine-tune the base models (GLM-4-9B and Meta-Llama-3.1-8B) to create the LongWriter models.

Sources: [README.md:62-68]()

## Technical Implementation

The LongWriter models are implemented using the Transformers library. They can be loaded and used with the following code:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                             torch_dtype=torch.bfloat16, 
                                             trust_remote_code=True, 
                                             device_map="auto")
model = model.eval()

# Generate long-form content
query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
```

The models use the `chat()` method for generating responses, which accepts parameters such as:
- `tokenizer`: The tokenizer associated with the model
- `query`: The input text prompt
- `history`: Chat history for maintaining context (empty list for initial interactions)
- `max_new_tokens`: Maximum number of tokens to generate (up to 32,768 for ultra-long content)
- `temperature`: Controls randomness in generation (lower values produce more deterministic outputs)

Sources: [README.md:35-44]()

## Performance Characteristics

### Generation Capacity

LongWriter models are specifically designed for generating ultra-long content:

| Feature | Capability |
|---------|------------|
| Maximum generation length | 10,000+ words |
| Token limit | Up to 32,768 tokens |
| Coherence maintenance | High coherence throughout long documents |

### Speed Benchmarks

When deployed with vLLM, LongWriter models achieve remarkable generation speed:

| Deployment Method | Generation Speed |
|-------------------|-----------------|
| Standard Transformers | Regular LLM speed |
| vLLM Deployment | 10,000+ words in one minute |

Sources: [README.md:18](), [README.md:49]()

## Evaluation Metrics

LongWriter models are evaluated using two specialized benchmarks:

1. **LongBench-Write**: Focuses on measuring both output quality and length
2. **LongWrite-Ruler**: A lightweight stress test for maximum output length

The evaluation combines two primary metrics:
- $S_q$: Quality score (assessed by GPT-4o as judge)
- $S_l$: Length score (measuring maximum length capabilities)

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Models["LongWriter Models"]
        Benchmarks["Evaluation Benchmarks"]
        Metrics["Evaluation Metrics"]
        Results["Assessment Results"]
        
        subgraph "Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        subgraph "Benchmarks"
            LBW["LongBench-Write"]
            LWR["LongWrite-Ruler"]
        end
        
        subgraph "Metrics"
            SQ["Quality Score (Sq)"]
            SL["Length Score (Sl)"]
        end
        
        Models --> Benchmarks
        Benchmarks --> Metrics
        Metrics --> Results
    end
```

This diagram shows how LongWriter models are evaluated through specialized benchmarks that measure both quality and length, producing comprehensive assessment results.

Sources: [README.md:71-77]()

## Deployment Options

LongWriter models support three deployment methods:

### 1. Transformers Deployment

Standard deployment using the Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                            torch_dtype=torch.bfloat16, 
                                            trust_remote_code=True, 
                                            device_map="auto")
model = model.eval()
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768)
```

### 2. vLLM Deployment

High-speed deployment using vLLM:

```python
# See vllm_inference.py for implementation details
# Can generate 10,000+ words in just one minute
```

### 3. Web Demo Deployment

Interactive interface through Gradio:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

```mermaid
flowchart TB
    subgraph "Deployment Architecture"
        Models["LongWriter Models"]
        Methods["Deployment Methods"]
        Performance["Performance Characteristics"]
        
        subgraph "Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        subgraph "Methods"
            Trans["transformers.model.chat()"]
            VLLM["vllm_inference.py"]
            WebDemo["trans_web_demo.py"]
        end
        
        subgraph "Performance"
            Standard["Standard Speed"]
            Fast["Fast (10,000+ words/minute)"]
            Interactive["Interactive UI"]
        end
        
        LW1 --> Trans
        LW1 --> VLLM
        LW1 --> WebDemo
        
        LW2 --> Trans
        LW2 --> VLLM
        LW2 --> WebDemo
        
        Trans --> Standard
        VLLM --> Fast
        WebDemo --> Interactive
    end
```

This diagram illustrates the three deployment options for LongWriter models and their associated performance characteristics.

Sources: [README.md:32-49]()

## Model Performance Examples

LongWriter models have demonstrated impressive capabilities in creating coherent, ultra-long content across various domains. The models can generate comprehensive guides, stories, and instructional content with remarkable coherence maintained throughout the entire document.

Examples from test cases include:
- A 6,176-word tragic love story
- A 10,691-word comprehensive China travel guide

These examples showcase the models' ability to maintain thematic consistency, structural coherence, and contextual awareness across thousands of words, making them suitable for applications requiring detailed, in-depth content generation.

Sources: [README.md:84-687]()

## Technical Requirements

To successfully deploy LongWriter models, the following technical requirements must be met:

| Requirement | Specification |
|-------------|---------------|
| Transformers version | ≥ 4.43.0 |
| PyTorch | Latest stable version |
| CUDA support | Required for GPU acceleration |
| Memory | 24GB+ VRAM recommended for optimal performance |
| Additional libraries | vLLM (optional, for high-speed inference) |

Sources: [README.md:31-32]()

## Conclusion

LongWriter models represent a significant advancement in long-form content generation capabilities for large language models. By utilizing specialized training techniques on the LongWriter-6k dataset, these models can generate coherent, detailed content exceeding 10,000 words. The two model variants (LongWriter-glm4-9b and LongWriter-llama3.1-8b) offer flexible options for different deployment scenarios, with particularly impressive performance when deployed using vLLM for high-speed inference.

The models serve as a critical component in the broader LongWriter ecosystem, working together with the training pipeline, AgentWrite data construction system, and evaluation benchmarks to deliver comprehensive long-text generation capabilities.

---

