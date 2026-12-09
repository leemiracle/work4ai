<!-- source: DeepWiki mcp.deepwiki.com · repo jquesnelle/yarn · page 5 Pre-trained Models · fetched 2026-11-28 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



This page documents the pre-trained models available in the YaRN repository that demonstrate the effectiveness of the YaRN (Yet another RoPE extension) method for efficiently extending the context window of large language models (LLMs).

For details on the underlying YaRN implementation, see [YaRN RoPE Implementation](#2.1). For information about how these models were trained, see [Training Pipeline](#3). For performance evaluations, see [Results and Analysis](#6).

## Overview of Available Models

YaRN extends several popular base models with significantly longer context windows while maintaining performance across extended contexts:

| Base Model | Original Context | YaRN Extended Contexts |
| ---------- | ---------------: | --------------------: |
| LLaMA-2    | 4K tokens        | 32K, 64K, 128K tokens |
| Mistral 7B | 8K tokens        | 64K, 128K tokens     |
| SOLAR 10.7B| 8K tokens        | 32K, 64K tokens      |

### YaRN Extension Process

```mermaid
graph TD
    subgraph "Base Models"
        A1["LLaMA-2-7B (4K)"]
        A2["LLaMA-2-13B (4K)"]
        A3["LLaMA-2-70B (4K)"]
        A4["Mistral-7B-v0.1 (8K)"]
        A5["SOLAR-10.7B (8K)"]
    end
    
    subgraph "YaRN Extension Process"
        B["finetune.py with YaRN parameters"]
    end
    
    subgraph "Extended Context Models"
        C1["Yarn-Llama-2-7b-64k"]
        C2["Yarn-Llama-2-7b-128k"]
        C3["Yarn-Llama-2-13b-64k"]
        C4["Yarn-Llama-2-13b-128k"]
        C5["Yarn-Llama-2-70b-32k"]
        C6["Yarn-Mistral-7b-64k"]
        C7["Yarn-Mistral-7b-128k"]
        C8["Yarn-Solar-10b-32k"]
        C9["Yarn-Solar-10b-64k"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    A5 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    B --> C6
    B --> C7
    B --> C8
    B --> C9
```

Sources: [README.md:10-44]()

## LLaMA Model Variants

LLaMA-2 models fine-tuned with YaRN are available under the Llama 2 license:

| Size | Context | Model Name |
| ---: | ------: | :--------- |
| 7B | 64K | Yarn-Llama-2-7b-64k |
| 7B | 128K | Yarn-Llama-2-7b-128k |
| 13B | 64K | Yarn-Llama-2-13b-64k |
| 13B | 128K | Yarn-Llama-2-13b-128k |
| 70B | 32K | Yarn-Llama-2-70b-32k |

Additionally, 8K context window versions of Llama 2 7B fine-tuned with NTK-aware and YaRN approaches are available:

| Approach | Context | Model Name |
| -------- | ------: | :--------- |
| NTK-aware | 8K | NTK-Llama-2-7b-8k |
| YaRN | 8K | Yarn-Llama-2-7b-8k |

Sources: [README.md:12-25]()

## Mistral Model Variants

Mistral 7B v0.1 models extended with YaRN:

| Size | Context | Model Name |
| ---: | ------: | :--------- |
| 7B | 64K | Yarn-Mistral-7b-64k |
| 7B | 128K | Yarn-Mistral-7b-128k |

Sources: [README.md:27-34]()

## SOLAR Model Variants

The SOLAR 10.7B v1.0 model utilizes depth-up scaling to add layers to Mistral 7B v0.1, potentially improving long context performance on a per-parameter basis. YaRN-extended versions are available:

| Size | Context | Model Name |
| ---: | ------: | :--------- |
| 10.7B | 32K | Yarn-Solar-10b-32k |
| 10.7B | 64K | Yarn-Solar-10b-64k |

Sources: [README.md:36-44]()

## Model Architecture

The YaRN-extended models maintain the same architecture as their base models but with modified Rotary Position Embeddings (RoPE) to support longer context windows. This modification is primarily in the attention mechanism.

### YaRN Model Components

```mermaid
graph TD
    subgraph "YaRN Model Architecture"
        A["Input Tokens"] --> B["Token Embeddings"]
        B --> C["Transformer Blocks"]
        C --> D["Output Layer"]
        
        subgraph "Transformer Block"
            E["Self-Attention with YaRN"] --> F["Feed Forward"]
            F --> G["Layer Norm"]
        end
        
        subgraph "YaRN Self-Attention Implementation"
            H["Query/Key/Value Projection"]
            I["LlamaYaRNScaledRotaryEmbedding"]
            J["scaled_rope.modeling_llama_yarn.LlamaAttention"]
            
            H --> I
            I --> J
        end
        
        C -.-> E
        E -.-> H
    end
```

YaRN uses a hybrid scaling approach for RoPE that combines the benefits of both linear scaling and NTK-aware scaling while addressing their limitations. The implementation can be found in the `scaled_rope/modeling_llama_yarn.py` module.

Sources: [README.md:3-8]()

## Using the Pre-trained Models

These models can be loaded and used through the Hugging Face Transformers library. The YaRN implementation is compatible with standard transformer interfaces.

### Model Loading and Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant ModelLoader as "AutoModelForCausalLM"
    participant YaRNConfig as "LlamaConfig with context_length parameter"
    participant YaRNEmbedding as "LlamaYaRNScaledRotaryEmbedding"
    participant YaRNAttention as "LlamaAttention with YaRN"
    
    User->>Tokenizer: Load tokenizer for YaRN model
    User->>ModelLoader: Load YaRN-extended model
    ModelLoader->>YaRNConfig: Initialize configuration with extended window
    YaRNConfig->>YaRNEmbedding: Setup RoPE with YaRN parameters
    YaRNEmbedding->>YaRNAttention: Enable long context processing
    User->>Tokenizer: Encode long input text
    Tokenizer->>YaRNAttention: Process tokenized input
    YaRNAttention->>User: Return generated output
```

### Example Usage

Here's how to load and use a YaRN-extended model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "NousResearch/Yarn-Llama-2-7b-64k"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Process long input
long_text = "..." # A very long document or conversation
inputs = tokenizer(long_text, return_tensors="pt")
outputs = model.generate(**inputs, max_length=2048)
result = tokenizer.decode(outputs[0])
```

## Training Data

The repository includes access to the tokenized training data used to fine-tune these models:

- LLaMA models: pg_books-tokenized-bos-eos-chunked-65536
- Mistral models: yarn-train-tokenized-16k-mistral

These datasets are derived from the pg19 dataset and Long-Data-Collections, enabling the models to learn from diverse long-context documents.

Sources: [README.md:65-66]()

---

