<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/minGPT · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mingpt/model.py](mingpt/model.py)
- [mingpt/trainer.py](mingpt/trainer.py)

</details>



This document provides an overview of the main architectural components of minGPT and how they fit together. For detailed implementation specifics about individual components, see the respective sub-pages.

## Purpose and Scope

This page focuses on the core architecture of minGPT, explaining how the main components work together to implement a minimal, educational GPT (Generative Pretrained Transformer) system. It covers the high-level design and interactions between components but does not dive into detailed implementations, which are covered in child pages [GPT Model Implementation](#2.1), [Training System](#2.2), [Byte Pair Encoding Tokenizer](#2.3), and [Configuration System](#2.4).

## System Overview

minGPT consists of four primary components that work together to implement a transformer-based language model:

```mermaid
graph TD
    subgraph "Core Components"
        Model["GPT Model<br>(mingpt/model.py)"] 
        Trainer["Training System<br>(mingpt/trainer.py)"]
        BPE["BPE Tokenizer<br>(mingpt/bpe.py)"]
        Config["Configuration System<br>(mingpt/utils.py)"]
    end
    
    Model <-->|"forward/backward"| Trainer
    Config -->|"configuration"| Model
    Config -->|"configuration"| Trainer
    BPE -->|"tokenization"| Model
    
    User["User Code"] --> Model
    User --> Trainer
    User --> BPE
    User --> Config
```

Sources: [mingpt/model.py](), [mingpt/trainer.py](), [README.md:10-16]()

The architecture is designed to be modular and follows a clean separation of concerns:
- The `GPT` model handles the transformer architecture and inference
- The `Trainer` manages the training loop independently of model specifics
- The tokenizer converts between text and token indices
- The configuration system provides a flexible way to configure all components

## Key Components

### GPT Model

The model architecture is defined in `mingpt/model.py` and implements the GPT transformer architecture:

```mermaid
flowchart TD
    Input["Input Token Indices"] --> Embed["Token + Position Embeddings"]
    Embed --> EmbedDrop["Embedding Dropout"]
    EmbedDrop --> Blocks["Transformer Blocks"]
    Blocks --> LNF["Final Layer Norm"]
    LNF --> LMHead["Language Model Head"]
    LMHead --> Output["Output Logits"]
    
    subgraph "Transformer Block"
        direction TB
        BlockIn["Input"] --> LN1["Layer Norm 1"]
        LN1 --> Attn["CausalSelfAttention"]
        Attn --> ResAdd1["+ Residual"]
        BlockIn --> ResAdd1
        ResAdd1 --> LN2["Layer Norm 2"]
        LN2 --> MLP["MLP (Feed Forward)"]
        MLP --> ResAdd2["+ Residual"]
        ResAdd1 --> ResAdd2
    end
```

Key classes:
- `GPT`: Main model class [mingpt/model.py:95-310]()
- `Block`: Transformer block implementation [mingpt/model.py:73-93]()
- `CausalSelfAttention`: Self-attention mechanism [mingpt/model.py:29-71]()
- `NewGELU`: Activation function [mingpt/model.py:21-27]()

Sources: [mingpt/model.py]()

### Training System

The training system is implemented in the `Trainer` class in `mingpt/trainer.py`:

```mermaid
flowchart TB
    Config["TrainerConfig"] --> Trainer["Trainer"]
    Model["GPT Model"] --> Trainer
    Dataset["Dataset"] --> Trainer
    
    subgraph "Training Loop"
        BatchLoad["Load Batch (x, y)"] --> Forward["Forward Pass: model(x, y)"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> GradClip["Gradient Clipping"]
        GradClip --> OptStep["Optimizer Step"]
        OptStep --> Callbacks["Execute Callbacks"]
        Callbacks --> NextIter["Next Iteration"]
    end
    
    Trainer --> BatchLoad
```

The `Trainer` class:
- Sets up the data loading process using PyTorch's `DataLoader`
- Gets the optimizer from the model via `model.configure_optimizers()`
- Manages the main training loop with forward/backward passes
- Handles gradient clipping and parameter updates
- Provides a callback system for monitoring and customization

Sources: [mingpt/trainer.py:13-109]()

### Configuration System

Both the `GPT` and `Trainer` classes use a configuration system based on the `CfgNode` class from `mingpt/utils.py`. The primary configurations include:

| Component | Parameter | Description | Default |
|-----------|-----------|-------------|---------|
| GPT | model_type | Predefined model size (e.g., 'gpt2') | 'gpt' |
| GPT | n_layer | Number of transformer blocks | (varies) |
| GPT | n_head | Number of attention heads | (varies) |
| GPT | n_embd | Embedding dimension | (varies) |
| GPT | vocab_size | Size of vocabulary | (required) |
| GPT | block_size | Maximum context length | (required) |
| Trainer | batch_size | Batch size for training | 64 |
| Trainer | learning_rate | Learning rate | 3e-4 |
| Trainer | max_iters | Maximum training iterations | None |
| Trainer | grad_norm_clip | Gradient clipping value | 1.0 |

Sources: [mingpt/model.py:98-113](), [mingpt/trainer.py:15-29]()

## System Interactions

### Data Flow During Training

The complete data flow during training involves the dataset, trainer, and model:

```mermaid
sequenceDiagram
    participant Dataset as "Dataset"
    participant Trainer as "Trainer"
    participant GPT as "GPT Model"
    participant Optimizer as "Optimizer"
    
    Note over Trainer: Initialization
    Trainer->>GPT: model.configure_optimizers(config)
    GPT-->>Trainer: Return optimizer
    
    loop Until max_iters
        Trainer->>Dataset: Fetch batch
        Dataset-->>Trainer: x, y (token indices)
        Trainer->>GPT: model(x, y)
        GPT-->>Trainer: logits, loss
        Trainer->>GPT: loss.backward()
        Trainer->>Trainer: Clip gradients
        Trainer->>Optimizer: step()
        Trainer->>Trainer: trigger_callbacks('on_batch_end')
    end
```

Sources: [mingpt/trainer.py:61-109](), [mingpt/model.py:260-280]()

### Text Generation Process

The text generation process is implemented in `GPT.generate()` and follows this sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant GPT as "GPT Model"
    
    User->>GPT: generate(idx, max_new_tokens, temperature, ...)
    
    loop For each new token
        GPT->>GPT: Crop sequence if too long
        GPT->>GPT: Forward pass to get logits
        GPT->>GPT: Get logits for last position
        GPT->>GPT: Apply temperature scaling
        
        alt top_k is specified
            GPT->>GPT: Filter to top k logits
        end
        
        GPT->>GPT: Convert to probabilities (softmax)
        
        alt do_sample is true
            GPT->>GPT: Sample from distribution
        else
            GPT->>GPT: Take most likely token (argmax)
        end
        
        GPT->>GPT: Append new token to sequence
    end
    
    GPT-->>User: Return completed sequence
```

Sources: [mingpt/model.py:282-310]()

## Implementation Details

### Attention Mechanism

The causal self-attention mechanism is a key component of the GPT architecture:

```mermaid
flowchart TD
    Input["Input [B,T,C]"] --> QKVProj["QKV Projection (c_attn)"]
    QKVProj --> Split["Split into Q, K, V"]
    Split --> Reshape["Reshape to [B,nh,T,hs]"]
    Reshape --> AttScore["Compute Attention Scores<br>(q @ k.transpose) * scale"]
    AttScore --> Mask["Apply Causal Mask<br>(lower triangular)"]
    Mask --> Softmax["Softmax"]
    Softmax --> AttnDrop["Attention Dropout"]
    AttnDrop --> WeightedSum["Weighted Sum of Values<br>att @ v"]
    WeightedSum --> Reshape2["Reshape to [B,T,C]"]
    Reshape2 --> OutProj["Output Projection (c_proj)"]
    OutProj --> ResidDrop["Residual Dropout"]
```

Sources: [mingpt/model.py:29-71]()

### Model Initialization Patterns

There are two primary ways to initialize a GPT model in minGPT:

```mermaid
flowchart LR
    subgraph "From Scratch"
        Config["GPT.get_default_config()"] --> SetParams["Set required parameters<br>vocab_size, block_size"]
        SetParams --> CreateModel["GPT(config)"]
    end
    
    subgraph "From Pretrained"
        PretrainedType["Select model type<br>'gpt2', 'gpt2-medium', etc."] --> FromPretrained["GPT.from_pretrained(model_type)"]
    end
    
    CreateModel --> UseModel["Use model for<br>training or generation"]
    FromPretrained --> UseModel
```

Sources: [mingpt/model.py:174-213](), [README.md:29-38]()

## Usage Patterns

### Training a Custom Model

The typical process for creating and training a model:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant GPT as "GPT"
    participant Dataset as "Custom Dataset"
    participant Trainer as "Trainer"
    
    User->>GPT: model_config = GPT.get_default_config()
    User->>GPT: Configure model parameters
    User->>GPT: model = GPT(model_config)
    
    User->>Dataset: Create custom dataset
    
    User->>Trainer: train_config = Trainer.get_default_config()
    User->>Trainer: Configure training parameters
    User->>Trainer: trainer = Trainer(train_config, model, dataset)
    User->>Trainer: trainer.run()
    
    loop Training Process
        Trainer->>Dataset: Get batch
        Trainer->>GPT: Forward and backward pass
        Trainer->>GPT: Update parameters
    end
```

Sources: [README.md:41-54]()

### Using a Pretrained Model for Generation

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant GPT as "GPT"
    participant BPE as "BPE Tokenizer"
    
    User->>GPT: model = GPT.from_pretrained('gpt2')
    User->>BPE: Initialize tokenizer
    
    User->>BPE: token_ids = encode(prompt_text)
    User->>GPT: output_ids = model.generate(token_ids, max_new_tokens)
    User->>BPE: output_text = decode(output_ids)
```

Sources: [mingpt/model.py:174-213]()

## Integration with Projects

minGPT is designed to be easily integrated into various projects. The repository includes example projects that demonstrate its use:

```mermaid
graph TD
    subgraph "Core minGPT"
        CoreModel["GPT Model"]
        CoreTrainer["Trainer"]
        CoreConfig["Configuration"]
    end
    
    subgraph "Example Project"
        CustomDataset["Custom Dataset"] -->|provides data| ProjectTrainer["Project-specific Trainer"]
        ProjectConfig["Project Config"] -->|configures| ProjectModel["Project-specific GPT"]
        ProjectConfig -->|configures| ProjectTrainer
        ProjectModel -->|trained by| ProjectTrainer
        ModelEvaluation["Evaluation/Generation"] -->|uses| ProjectModel
    end
    
    CoreModel -.->|instantiated as| ProjectModel
    CoreTrainer -.->|instantiated as| ProjectTrainer
    CoreConfig -.->|used by| ProjectConfig
```

Sources: [README.md:10-16]()

For detailed information about specific components of minGPT, please refer to:
- [GPT Model Implementation](#2.1)
- [Training System](#2.2)
- [Byte Pair Encoding Tokenizer](#2.3)
- [Configuration System](#2.4)

---

