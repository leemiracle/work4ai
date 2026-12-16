<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 5 Supported Models · fetched 2026-11-19 -->

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/models/bloom/model.py](src/petals/models/bloom/model.py)
- [src/petals/models/llama/model.py](src/petals/models/llama/model.py)

</details>



This page provides a technical overview of the language models currently supported by the Petals distributed inference and fine-tuning system. For information about distributed model configurations, see [Distributed Model Configurations](#5.1). For details on model block optimization techniques, see [Model Block Optimization](#5.2).

## Overview of Supported Models

Petals currently supports distributed execution of several large language model architectures, primarily focusing on decoder-only transformer models. The system implements distributed versions of popular model architectures that maintain compatibility with the Hugging Face Transformers API while distributing computation across multiple servers.

```mermaid
graph TD
    subgraph "Supported Model Architectures"
        BLOOM["BLOOM Models"]
        LLaMA["LLaMA Models"]
        Mixtral["Mixtral Models"]
    end

    subgraph "Implementation Classes"
        DistBloom["DistributedBloomModel<br>DistributedBloomForCausalLM"]
        DistLLaMA["DistributedLlamaModel<br>DistributedLlamaForCausalLM"]
        DistMixtral["DistributedMixtralModel<br>DistributedMixtralForCausalLM"]
    end

    BLOOM --> DistBloom
    LLaMA --> DistLLaMA
    Mixtral --> DistMixtral

    subgraph "Base Infrastructure"
        RemoteSeq["RemoteSequential"]
        DHT["Distributed Hash Table"]
    end

    DistBloom --> RemoteSeq
    DistLLaMA --> RemoteSeq
    DistMixtral --> RemoteSeq
    RemoteSeq --> DHT
```

Sources: [src/petals/models/bloom/model.py:21-111](), [src/petals/models/llama/model.py:20-130]()

## Model Implementation Architecture

Each supported model in Petals follows a consistent implementation pattern that enables distributed execution while maintaining API compatibility with Hugging Face's Transformers library.

```mermaid
classDiagram
    class HFPreTrainedModel {
        Base Hugging Face model
    }
    
    class FromPretrainedMixin {
        Model loading capabilities
    }
    
    class PTuneMixin {
        Parameter-efficient tuning
    }
    
    class RemoteGenerationMixin {
        Distributed text generation
    }
    
    class DistributedModelConfig {
        Extended configuration
    }
    
    class DistributedBaseModel {
        RemoteSequential layers
        forward()
    }
    
    class DistributedCausalLM {
        Text generation
        prepare_inputs_for_generation()
    }
    
    class DistributedClassifier {
        Sequence classification
    }
    
    HFPreTrainedModel <|-- DistributedBaseModel
    FromPretrainedMixin <|-- DistributedBaseModel
    PTuneMixin <|-- DistributedBaseModel
    
    DistributedBaseModel <|-- DistributedCausalLM
    RemoteGenerationMixin <|-- DistributedCausalLM
    
    DistributedBaseModel <|-- DistributedClassifier
    
    DistributedModelConfig --> DistributedBaseModel
```

Sources: [src/petals/models/bloom/model.py:21-33](), [src/petals/models/llama/model.py:20-37]()

## BLOOM Models

Petals supports the BLOOM family of models, originally developed by BigScience. The distributed implementation handles the transformer layers remotely while maintaining the embedding and normalization layers on the client.

### Key Components

- **DistributedBloomModel**: Base model that replaces standard transformer layers with `RemoteSequential`
- **DistributedBloomForCausalLM**: Extension for causal language modeling with text generation capabilities
- **DistributedBloomForSequenceClassification**: Variant for sequence classification tasks

### Implementation Details

The distributed BLOOM implementation inherits from Hugging Face's BLOOM implementation but replaces the transformer layers (`self.h`) with a `RemoteSequential` instance that distributes computation across the swarm. The model keeps embedding layers and layer normalization on the client side.

```mermaid
graph TB
    subgraph "DistributedBloomModel"
        WordEmbed["word_embeddings"]
        WordEmbedLN["word_embeddings_layernorm"]
        RS["h (RemoteSequential)"]
        FinalLN["ln_f"]
    end
    
    subgraph "RemoteSequential"
        Block1["Remote Block 1"]
        Block2["Remote Block 2"]
        BlockN["Remote Block n"]
    end
    
    Input["input_ids"] --> WordEmbed
    WordEmbed --> WordEmbedLN
    WordEmbedLN --> RS
    RS --> Block1
    Block1 --> Block2
    Block2 --> |"..."|BlockN
    BlockN --> FinalLN
    FinalLN --> Output["last_hidden_state"]
```

Sources: [src/petals/models/bloom/model.py:21-111]()

## LLaMA Models

Petals supports the LLaMA family of models, originally developed by Meta AI. Similar to the BLOOM implementation, the distributed LLaMA implementation distributes transformer layers across the network.

### Key Components

- **DistributedLlamaModel**: Base model with distributed transformer layers
- **DistributedLlamaForCausalLM**: Extension for causal language modeling with text generation
- **DistributedLlamaForSequenceClassification**: Variant for classification tasks

### Implementation Details

The LLaMA implementation follows a similar pattern to BLOOM, replacing transformer layers with `RemoteSequential`. It includes compatibility methods to ensure integration with Petals' remote generation infrastructure.

```mermaid
graph TB
    subgraph "DistributedLlamaModel"
        Embed["embed_tokens"]
        RS["layers (RemoteSequential)"]
        Norm["norm"]
    end
    
    subgraph "RemoteSequential"
        Block1["Remote Block 1"]
        Block2["Remote Block 2"]
        BlockN["Remote Block n"]
    end
    
    Input["input_ids"] --> Embed
    Embed --> RS
    RS --> Block1
    Block1 --> Block2
    Block2 --> |"..."|BlockN
    BlockN --> Norm
    Norm --> Output["last_hidden_state"]
```

Sources: [src/petals/models/llama/model.py:20-174]()

## Common Implementation Patterns

All distributed model implementations in Petals share several key features that enable them to operate in a distributed environment while maintaining compatibility with the Hugging Face Transformers API.

### Key Shared Features

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| `RemoteSequential` | Distributes transformer layers across servers | Replaces standard sequential layers in model architecture |
| `FromPretrainedMixin` | Enables loading pre-trained models | Inherits Hugging Face's model loading capabilities |
| `PTuneMixin` | Supports parameter-efficient tuning | Adds prompts that can be tuned while keeping base model frozen |
| `RemoteGenerationMixin` | Enables distributed text generation | Overrides generation methods for distributed operation |
| Custom forward methods | Handles distributed processing | Adapts forward pass for remote execution |
| Attention caching | Improves efficiency | Manages key/value caches across servers |

### Distributed Model Configurations

Each supported model has a corresponding distributed configuration class (e.g., `DistributedBloomConfig`, `DistributedLlamaConfig`) that extends the base configuration with additional parameters relevant to distributed execution.

Sources: [src/petals/models/bloom/model.py:21-33](), [src/petals/models/llama/model.py:20-37]()

## Model Distribution Mechanism

The core mechanism enabling model distribution in Petals is the `RemoteSequential` class, which replaces the standard transformer layers in each model architecture.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant DistModel as "DistributedModel"
    participant RemoteSeq as "RemoteSequential"
    participant DHT as "Distributed Hash Table"
    participant Server1 as "Server (Blocks 1-3)"
    participant Server2 as "Server (Blocks 4-6)"
    
    Client->>DistModel: forward(input_ids)
    DistModel->>DistModel: embeddings = word_embeddings(input_ids)
    DistModel->>RemoteSeq: forward(embeddings)
    RemoteSeq->>DHT: Query for block locations
    DHT-->>RemoteSeq: Server information
    RemoteSeq->>Server1: forward(embeddings, blocks=1-3)
    Server1-->>RemoteSeq: intermediate_output
    RemoteSeq->>Server2: forward(intermediate_output, blocks=4-6)
    Server2-->>RemoteSeq: final_hidden_states
    RemoteSeq-->>DistModel: hidden_states
    DistModel->>DistModel: norm(hidden_states)
    DistModel-->>Client: BaseModelOutput
```

Sources: [src/petals/models/bloom/model.py:85-98](), [src/petals/models/llama/model.py:90-99]()

## Using Supported Models

### Loading Models

Distributed models in Petals use a similar API to Hugging Face Transformers, with extensions to handle distributed operation:

```python
from petals import DistributedBloomForCausalLM, DistributedLlamaForCausalLM

# Load a BLOOM model
bloom_model = DistributedBloomForCausalLM.from_pretrained("bigscience/bloom-petals")

# Load a LLaMA model
llama_model = DistributedLlamaForCausalLM.from_pretrained("meta-llama/Llama-2-70b-hf")
```

### Text Generation

Once loaded, distributed models support the standard Hugging Face generation API:

```python
inputs = tokenizer("Once upon a time", return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=50)
```

### Fine-tuning Support

All supported models can be fine-tuned using Parameter-Efficient Fine-Tuning (PEFT) techniques:

```python
# Load with tuning_mode
model = DistributedLlamaForCausalLM.from_pretrained("meta-llama/Llama-2-70b-hf", tuning_mode="ptune")

# Fine-tune as normal with PEFT parameters only being updated
```

Sources: [src/petals/models/bloom/model.py:111-177](), [src/petals/models/llama/model.py:132-154]()

## Technical Implementation Details

### Model Initialization

When initializing a distributed model, Petals:

1. Prevents initialization of transformer layers by temporarily setting `num_hidden_layers=0`
2. Replaces transformer layers with a `RemoteSequential` instance
3. Sets local parameters (embeddings, layer norms) to non-trainable (`requires_grad_(False)`)
4. Initializes prompts if using parameter-efficient tuning

### Forward Pass Handling

The forward pass in distributed models:

1. Processes input embeddings locally
2. Passes embeddings through the `RemoteSequential` layer, which distributes computation
3. Handles prompt prefixes for parameter-efficient tuning if enabled
4. Processes the final layer normalization locally
5. Returns results in the standard Hugging Face output format

### Key Limitations

The distributed implementation has some limitations compared to standard Hugging Face models:

- No support for custom attention masks (all positions must be attended to)
- No output of attention weights or hidden states
- Must use caching during generation for efficiency

Sources: [src/petals/models/bloom/model.py:40-108](), [src/petals/models/llama/model.py:39-130]()

---

