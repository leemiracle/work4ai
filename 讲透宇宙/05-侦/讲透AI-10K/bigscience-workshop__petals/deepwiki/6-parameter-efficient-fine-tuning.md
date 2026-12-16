<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 6 Parameter-Efficient Fine-Tuning · fetched 2026-11-19 -->

# Parameter-Efficient Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prompt-tuning-personachat.ipynb](examples/prompt-tuning-personachat.ipynb)
- [examples/prompt-tuning-sst2.ipynb](examples/prompt-tuning-sst2.ipynb)
- [src/petals/utils/convert_block.py](src/petals/utils/convert_block.py)
- [src/petals/utils/peft.py](src/petals/utils/peft.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_priority_pool.py](tests/test_priority_pool.py)

</details>



Parameter-Efficient Fine-Tuning (PEFT) in Petals allows users to adapt large language models for specific downstream tasks without the computational and memory expense of full fine-tuning. This is particularly valuable in a distributed system like Petals, where models are split across multiple machines. This page documents the PEFT techniques supported in Petals, their implementation details, and usage patterns.

## Overview

Parameter-Efficient Fine-Tuning enables adaptation of large language models by modifying only a small subset of parameters or by adding a small number of new parameters while keeping the original model weights frozen. In Petals, this allows:

1. Adaptation of distributed models that would be impractical to fully fine-tune
2. Client-side training with relatively modest computational resources
3. Server-side inference with minimal overhead from adapters

```mermaid
graph TD
    subgraph "PEFT in Petals System"
        Client["Client Application"] -->|"Uses"| PEFT["Parameter-Efficient Fine-Tuning"]
        PEFT -->|"Client-side"| PT["Prompt Tuning"]
        PEFT -->|"Server-side"| LA["LoRA Adapters"]
        PT -->|"Keeps base model frozen"| DistModel["DistributedModel"]
        LA -->|"Applied to"| Server["Petals Server"]
        DistModel -->|"Forwards to"| Server
    end
```

Sources: [examples/prompt-tuning-sst2.ipynb:14-17](), [examples/prompt-tuning-personachat.ipynb:14-17]()

## Supported PEFT Techniques

Petals currently supports two main approaches to parameter-efficient fine-tuning:

### Prompt Tuning

Prompt Tuning adds trainable "soft prompt" tokens to the input sequence. These tokens are learned during training while the rest of the model remains frozen on the servers. This approach offers several advantages:

- Simple implementation (training only embedding-like parameters)
- Very parameter-efficient (typically <0.1% of model parameters)
- Maintenance of privacy (base models remain unchanged on servers)

Petals supports two modes of prompt tuning:

1. **Basic Prompt Tuning (`ptune`)**: Adds trainable tokens only at the input
2. **Deep Prompt Tuning (`deep_ptune`)**: Adds separate trainable tokens at each transformer layer for better performance

```mermaid
graph LR
    subgraph "Prompt Tuning Modes"
        Input["Input Tokens"] --> Tokenizer["Tokenizer"]
        
        subgraph "Basic Prompt Tuning (ptune)"
            Tokenizer --> Concat1["Concatenate"]
            PrefixTokens1["Trainable Prefix Tokens"] --> Concat1
            Concat1 --> ModelLayers1["Frozen Model Layers"]
            ModelLayers1 --> Output1["Output"]
        end
        
        subgraph "Deep Prompt Tuning (deep_ptune)"
            Tokenizer --> Concat2["Concatenate"]
            InputPrefix["Input Prefix Tokens"] --> Concat2
            Concat2 --> Layer1["Layer 1"]
            Layer1Prefix["Layer 1 Prefix"] --> Layer1
            Layer1 --> Layer2["Layer 2"]
            Layer2Prefix["Layer 2 Prefix"] --> Layer2
            Layer2 --> Output2["Output"]
        end
    end
```

Sources: [examples/prompt-tuning-sst2.ipynb:95-101](), [examples/prompt-tuning-personachat.ipynb:84-88]()

### LoRA (Low-Rank Adaptation)

LoRA adapts the model by adding low-rank decomposition matrices to specific layers (typically attention layers). These low-rank matrices create an efficient adaptation pathway while the original weights stay frozen.

In Petals, LoRA adapters:
- Can be loaded on the server side
- Support multiple adapters for the same model
- Work with both full-precision and quantized models (INT8, NF4)

```mermaid
graph TD
    subgraph "LoRA in Petals"
        Input["Input"] --> ModelBlock["Model Block"]
        ModelBlock --> LinearLayer["Linear Layer (frozen)"]
        LinearLayer --> MainPath["Main Path (frozen weights W)"]
        LinearLayer --> LoRAPath["LoRA Path (BA weights)"]
        MainPath --> Add["Add"]
        LoRAPath --> Add
        Add --> Output["Output"]
        
        AdapterContext["AdapterContextMixin"] -->|"Controls active adapter"| LoRAPath
        UsingAdapter["using_adapter() Context"] -->|"Sets"| AdapterContext
    end
```

Sources: [src/petals/utils/peft.py:132-170](), [src/petals/utils/peft.py:173-189]()

## Implementation Architecture

The PEFT implementation in Petals is distributed between client and server components:

```mermaid
classDiagram
    class DistributedLlamaForSequenceClassification {
        +pre_seq_len: int
        +tuning_mode: str
        +prefix_encoder: nn.Embedding
        +forward()
    }
    
    class DistributedBloomForCausalLM {
        +pre_seq_len: int
        +tuning_mode: str
        +prefix_encoder: nn.Embedding
        +forward()
    }
    
    class AdapterContextMixin {
        +_context_active_adapter
        +using_adapter()
        +active_adapter
    }
    
    class LoraLinear {
        +lora_A: dict
        +lora_B: dict
        +forward()
    }
    
    class LoraLinear8bitLt {
        +lora_A: dict
        +lora_B: dict
        +forward()
    }
    
    class LoraLinear4bit {
        +lora_A: dict
        +lora_B: dict
        +forward()
    }
    
    DistributedLlamaForSequenceClassification --|> "Client-side"
    DistributedBloomForCausalLM --|> "Client-side"
    
    AdapterContextMixin --|> "Server-side"
    LoraLinear --|> AdapterContextMixin
    LoraLinear8bitLt --|> LoraLinear
    LoraLinear4bit --|> LoraLinear
```

Sources: [src/petals/utils/peft.py:133-167](), [src/petals/utils/peft.py:173-189]()

### Client-Side Implementation

On the client side, prompt tuning is implemented in distributed model classes that:

1. Initialize trainable prefix embeddings based on `pre_seq_len` and `tuning_mode` parameters
2. Modify the forward pass to prepend these trainable tokens to inputs or layer activations
3. Ensure backward passes update only these prefix parameters, not the base model

### Server-Side Implementation

On the server side, LoRA is implemented through:

1. Adapter-aware linear layer replacements (`LoraLinear`, `LoraLinear8bitLt`, `LoraLinear4bit`)
2. Context-based adapter selection via `AdapterContextMixin` and `using_adapter` context manager
3. Functions to load and apply adapters to specific model blocks

## Using PEFT in Petals

### Prompt Tuning Example

Here's how to use prompt tuning for a sentiment classification task with SST-2:

```python
from petals import DistributedLlamaForSequenceClassification
from transformers import LlamaTokenizer

# Initialize tokenizer
tokenizer = LlamaTokenizer.from_pretrained("enoch/llama-65b-hf")
tokenizer.pad_token = tokenizer.unk_token

# Create model with prompt tuning enabled
model = DistributedLlamaForSequenceClassification.from_pretrained(
    "enoch/llama-65b-hf",
    pre_seq_len=8,               # Number of trainable prefix tokens
    tuning_mode="ptune"          # Basic prompt tuning 
).to("cuda")

# Only prefix tokens will be trained, rest of model is frozen
for name, param in model.named_parameters():
    if param.requires_grad:
        print(name, param.requires_grad)
```

Sources: [examples/prompt-tuning-sst2.ipynb:132-141]()

### LoRA Adapter Management

The server-side code for managing LoRA adapters:

```python
from petals.utils.peft import add_adapter_to_block, create_lora_adapter, load_peft, using_adapter

# Prepare block for LoRA adapters
create_lora_adapter(block)

# Load adapter from Hugging Face Hub
adapter_config, adapter_state_dict = load_peft(
    "adapter_repo_id",
    block_idx=block_index,
    cache_dir="path/to/cache"
)

# Add adapter to block
add_adapter_to_block(
    block, 
    block_index, 
    "adapter_name", 
    adapter_config, 
    adapter_state_dict
)

# Use adapter in context
with using_adapter("adapter_name"):
    outputs = block(inputs)
```

Sources: [src/petals/utils/peft.py:192-213](), [src/petals/utils/peft.py:212-261](), [src/petals/utils/convert_block.py:62-72]()

## PEFT Workflows in Petals

The typical workflow for parameter-efficient fine-tuning in Petals involves:

```mermaid
sequenceDiagram
    participant Client
    participant DistModel as Distributed Model
    participant Server as Petals Servers
    
    Note over Client, Server: Prompt Tuning (Client-side)
    
    Client->>DistModel: Initialize with pre_seq_len and tuning_mode
    DistModel->>DistModel: Create trainable prefix parameters
    
    loop Training
        Client->>DistModel: Forward pass with input_ids
        DistModel->>DistModel: Prepend trainable prefix tokens
        DistModel->>Server: Forward through remote blocks
        Server->>DistModel: Return activations
        Client->>DistModel: Compute loss
        Client->>DistModel: Backward pass
        DistModel->>DistModel: Update only prefix parameters
    end
    
    Note over Client, Server: LoRA (Server-side)
    
    Client->>Server: Load LoRA adapter(s)
    Server->>Server: Create adapter-aware linear layers
    
    Client->>Server: Request with adapter context
    Server->>Server: Use specified adapter in forward pass
    Server->>Client: Return adapted outputs
```

Sources: [examples/prompt-tuning-sst2.ipynb:247-259](), [examples/prompt-tuning-personachat.ipynb:247-259]()

## Technical Details

### Memory Usage

PEFT significantly reduces memory requirements compared to full fine-tuning:

| Technique | Parameters for 7B Model | % of Full Model |
|-----------|-------------------------|-----------------|
| Full Fine-tuning | 7 billion | 100% |
| Prompt Tuning (8 tokens) | ~20,000 | ~0.0003% |
| Deep Prompt Tuning (8 tokens) | ~5 million | ~0.07% |
| LoRA (r=8, all attention layers) | ~10 million | ~0.14% |

The `estimate_adapter_memory_per_block` function in `petals.utils.peft` provides a way to calculate memory requirements for adapters.

Sources: [src/petals/utils/peft.py:263-283]()

### Implementation Notes

1. **Adapter Context**: The `AdapterContextMixin` implements thread-local storage for the active adapter, ensuring that the correct adapter is used during forward passes through a context manager.

2. **Loading Adapters**: Adapters are loaded from the Hugging Face Hub using safetensors for security and efficiency.

3. **Quantization Compatibility**: The implementation supports both full-precision and quantized models (8-bit and 4-bit) through specialized LoRA linear layers.

4. **Block Conversion**: When adapters are specified during block conversion, they are applied after any quantization or tensor parallelism.

Sources: [src/petals/utils/peft.py:31-130](), [src/petals/utils/convert_block.py:25-72]()

## Conclusion

Parameter-Efficient Fine-Tuning is a core capability of Petals that enables efficient adaptation of large language models in a distributed setting. By supporting both client-side prompt tuning and server-side LoRA adapters, Petals provides a flexible framework for customizing models for specific tasks while minimizing computational and memory requirements.

To see complete examples of PEFT in action, check the example notebooks for [text classification](examples/prompt-tuning-sst2.ipynb) and [dialogue generation](examples/prompt-tuning-personachat.ipynb) included in the repository.

---

