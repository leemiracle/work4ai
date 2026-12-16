<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · page 3 Model Architecture and Checkpoints · fetched 2026-11-26 -->

# Model Architecture and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



This document provides a comprehensive overview of the MAP-NEO language model architecture and the various model checkpoints available in the repository. For information about the data processing pipeline used to prepare training data, see [Matrix Data Pipeline](#2).

## Model Architecture Overview

MAP-NEO is a transformer-based large language model trained from scratch on 4.5T English and Chinese tokens. The architecture follows modern LLM design principles with optimizations for bilingual performance and efficiency.

```mermaid
graph TD
    subgraph "MAP-NEO_Architecture"
        A["Input Embedding Layer"] --> B["Transformer Blocks"]
        B --> C["Output Layer"]
        
        subgraph "Transformer_Block"
            D["Self-Attention"] --> E["Feed Forward Network"]
            E --> F["Layer Normalization"]
        end
    end
    
    subgraph "Tokenization"
        T1["Input Text"] --> T2["Tokenizer"]
        T2 --> T3["Token IDs"]
        T3 --> A
    end
    
    subgraph "Model_Variants"
        C --> V1["MAP-NEO 7B Series"]
        C --> V2["MAP-NEO 2B Series"]
        C --> V3["Scaling Law Models"]
    end
```

MAP-NEO employs a decoder-only transformer architecture similar to models like LLaMA2. The model processes tokenized text through multiple transformer blocks, each containing self-attention mechanisms and feed-forward networks. The architecture is scaled to different parameter counts (7B, 2B, and smaller) to study scaling laws and provide options for different deployment scenarios.

Sources: README.md

## Model Family and Variants

MAP-NEO consists of multiple model variants, forming a comprehensive model family that caters to different use cases and computational constraints.

```mermaid
graph TD
    A["MAP-NEO Model Family"] --> B["MAP-NEO 7B Series"]
    A --> C["MAP-NEO 2B Series"]
    A --> D["Scaling Law Models"]
    
    B --> B1["MAP-NEO 7B Base"]
    B --> B2["MAP-NEO 7B Instruct"]
    B --> B3["MAP-NEO 7B SFT"]
    B --> B4["MAP-NEO 7B Intermediate Checkpoints"]
    B --> B5["MAP-NEO 7B Decay"]
    
    C --> C1["MAP-NEO 2B Base"]
    
    D --> D1["MAP-NEO 980M"]
    D --> D2["MAP-NEO 460M"]
    D --> D3["MAP-NEO 250M"]
```

The model variants differ in their parameter count, training objectives, and fine-tuning approaches. The base models are pre-trained on the general corpus, while instruct and SFT variants are fine-tuned for following instructions and specific tasks.

Sources: README.md

### MAP-NEO 7B Series

The MAP-NEO 7B series represents the flagship models with approximately 7 billion parameters. These models demonstrate performance comparable to LLaMA2 7B while excelling in bilingual (English and Chinese) tasks.

| Model Variant | Description | Parameters | Training Objective |
|---------------|-------------|------------|-------------------|
| MAP-NEO 7B Base | Foundation model trained on 4.5T tokens | ~7B | Next token prediction |
| MAP-NEO 7B Instruct | Fine-tuned for instruction following | ~7B | Instruction following |
| MAP-NEO 7B SFT | Supervised fine-tuned for specific tasks | ~7B | Task-specific optimization |
| MAP-NEO 7B Intermediate | Checkpoints captured during training | ~7B | Training progression study |
| MAP-NEO 7B Decay | Models with learning rate decay variations | ~7B | Training optimization study |

The MAP-NEO 7B Base serves as the foundation model, while the Instruct and SFT variants are specialized for different use cases. The intermediate checkpoints provide valuable resources for studying the progression of model learning during training.

Sources: README.md

### MAP-NEO 2B and Scaling Law Models

To study scaling laws and provide lighter alternatives for resource-constrained environments, MAP-NEO includes smaller model variants with fewer parameters.

| Model Variant | Description | Parameters | Key Characteristics |
|---------------|-------------|------------|---------------------|
| MAP-NEO 2B Base | Medium-sized foundation model | ~2B | Balance of performance and efficiency |
| MAP-NEO 980M | Scaling law study model | ~980M | Performance at sub-1B scale |
| MAP-NEO 460M | Scaling law study model | ~460M | Efficiency-optimized model |
| MAP-NEO 250M | Scaling law study model | ~250M | Minimal viable parameter count |

These smaller models are particularly useful for deployment scenarios with limited computational resources or for studying how model performance scales with parameter count.

Sources: README.md

## Model Performance

The MAP-NEO 7B series demonstrates strong performance across various benchmarks, especially in challenging tasks like reasoning, mathematics, and coding. The models show comparable performance to LLaMA2 7B while excelling in bilingual capabilities.

```mermaid
graph LR
    subgraph "Performance_Categories"
        A["Reasoning Tasks"]
        B["Mathematical Problems"]
        C["Coding Challenges"]
        D["Multilingual Capabilities"]
    end
    
    subgraph "Model_Performance"
        M1["MAP-NEO 7B Base"]
        M2["MAP-NEO 7B Instruct"]
        M3["MAP-NEO 7B SFT"]
    end
    
    M1 --> A
    M1 --> D
    M2 --> A
    M2 --> B
    M2 --> C
    M2 --> D
    M3 --> B
    M3 --> C
```

The evaluation results show that MAP-NEO models perform well across diverse tasks, with specialized variants showing particular strengths in their target domains.

Sources: README.md

## Available Checkpoints

All MAP-NEO model checkpoints are publicly available and can be accessed through Hugging Face. These checkpoints can be used for both research and commercial purposes under the terms specified in the license.

| Model Variant | Hugging Face Repository | Use Case |
|---------------|-------------------------|----------|
| MAP-NEO 7B Base | [m-a-p/neo_7b](https://huggingface.co/m-a-p/neo_7b) | General purpose applications |
| MAP-NEO 7B Instruct | [m-a-p/neo_7b_instruct_v0.1](https://huggingface.co/m-a-p/neo_7b_instruct_v0.1) | Instruction-following assistants |
| MAP-NEO 7B SFT | [m-a-p/neo_7b_sft_v0.1](https://huggingface.co/m-a-p/neo_7b_sft_v0.1) | Task-specific applications |
| MAP-NEO 7B Intermediate | [m-a-p/neo_7b_intermediate](https://huggingface.co/m-a-p/neo_7b_intermediate) | Research on training progression |
| MAP-NEO 7B Decay | [m-a-p/neo_7b_decay](https://huggingface.co/m-a-p/neo_7b_decay) | Research on learning rate strategies |
| MAP-NEO 2B Base | [m-a-p/neo_2b_general](https://huggingface.co/m-a-p/neo_2b_general) | Resource-efficient applications |
| MAP-NEO 980M | [m-a-p/neo_scalinglaw_980M](https://huggingface.co/m-a-p/neo_scalinglaw_980M) | Scaling law research, edge devices |
| MAP-NEO 460M | [m-a-p/neo_scalinglaw_460M](https://huggingface.co/m-a-p/neo_scalinglaw_460M) | Scaling law research, edge devices |
| MAP-NEO 250M | [m-a-p/neo_scalinglaw_250M](https://huggingface.co/m-a-p/neo_scalinglaw_250M) | Scaling law research, edge devices |

Sources: README.md

## Checkpoint Usage and Integration

The MAP-NEO model checkpoints are compatible with the Hugging Face Transformers library, making it straightforward to load and use these models in various applications.

```mermaid
graph TD
    A["Hugging Face Transformers"] --> B["Load MAP-NEO Checkpoint"]
    B --> C["Model Initialization"]
    C --> D["Text Generation"]
    C --> E["Fine-tuning"]
    
    subgraph "Usage_Scenarios"
        D --> F["Direct Inference"]
        D --> G["API Integration"]
        E --> H["Domain Adaptation"]
        E --> I["Task-specific Training"]
    end
```

The checkpoints can be used for direct inference, integrated into applications via APIs, or further fine-tuned for domain-specific tasks. For more detailed information on using the models in practical applications, see the [Getting Started](#5) page.

Sources: README.md

## Relationship with Training Infrastructure

The MAP-NEO models were trained using the Megatron-LM-NEO infrastructure, which is included as a submodule in the repository. This training framework enables efficient large-scale distributed training of transformer models.

```mermaid
graph TD
    A["Matrix Data Pipeline"] --> B["Processed Training Data"]
    B --> C["Megatron-LM-NEO"]
    C --> D["Model Training"]
    D --> E["MAP-NEO Checkpoints"]
    
    subgraph "Megatron-LM-NEO"
        F["Distributed Training"]
        G["Model Parallelism"]
        H["Training Optimization"]
    end
    
    C --- F
    C --- G
    C --- H
```

The Megatron-LM-NEO framework provides the distributed training capabilities necessary for efficiently training large language models. For more details on the training infrastructure, see the [Megatron-LM-NEO](#4) page.

Sources: README.md

## Model Download and Usage

To use the MAP-NEO models, you can download the checkpoints from Hugging Face and load them using the Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Load the model and tokenizer
model_name = "m-a-p/neo_7b"  # or any other MAP-NEO checkpoint
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Generate text
input_text = "The universe is"
input_ids = tokenizer.encode(input_text, return_tensors="pt")
output = model.generate(input_ids, max_length=100)
generated_text = tokenizer.decode(output[0], skip_special_tokens=True)
print(generated_text)
```

For more detailed instructions on how to get started with the MAP-NEO models, please refer to the [Getting Started](#5) page.

Sources: README.md

---

