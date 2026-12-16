# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

minGPT is a minimal PyTorch re-implementation of the GPT (Generative Pre-trained Transformer) architecture, designed for clarity, educational value, and interpretability. This document provides a high-level overview of the minGPT repository, explaining its core components, design philosophy, and basic usage patterns.

For detailed information about the specific components, please refer to:
- [GPT Model Implementation](#2.1)
- [Training System](#2.2)
- [Byte Pair Encoding Tokenizer](#2.3)
- [Configuration System](#2.4)

Sources: [README.md:1-11]()

## What is minGPT?

minGPT is a lightweight implementation of the GPT architecture that prioritizes code readability and simplicity over advanced optimizations. The core model implementation is approximately 300 lines of code, focusing on the essential elements of the Transformer architecture while maintaining full functionality for both training and inference.

The primary goal of minGPT is to provide an accessible, educational implementation that allows users to understand how GPT models work without navigating through complex production code or optimization layers.

Sources: [README.md:6-11]()

## Core Components

minGPT consists of three main Python files that form its foundation:

1. **Model Implementation** (`mingpt/model.py`): Contains the GPT model definition based on the Transformer architecture
2. **Tokenization** (`mingpt/bpe.py`): Implements Byte Pair Encoding to translate between text and sequences of integers
3. **Training System** (`mingpt/trainer.py`): Provides PyTorch training logic including optimization and learning rate scheduling

```mermaid
graph TD
    subgraph "minGPT Core Library"
        Model["model.py<br>GPT Implementation"] 
        Tokenizer["bpe.py<br>BPE Tokenizer"]
        Trainer["trainer.py<br>Training Loop"]
        Utils["utils.py<br>Configuration System"]
    end
    
    Model -->|"uses"| Utils
    Trainer -->|"uses"| Utils
    Trainer -->|"trains"| Model
    Tokenizer -->|"feeds data to"| Model
```

Sources: [README.md:10-11]()

## Code Architecture Mapping

The following diagram maps high-level concepts to their actual implementation in the codebase:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Trans["Transformer Model"]
        Attn["Self-Attention Mechanism"]
        Token["Tokenization"]
        Train["Training Loop"]
        Config["Configuration System"]
    end
    
    subgraph "minGPT Code Implementation"
        GPTClass["GPT class in model.py"]
        Block["Block class in model.py"]
        CausalSelfAttention["CausalSelfAttention<br>class in model.py"]
        BPETokenizer["BPETokenizer class<br>in bpe.py"]
        TrainerClass["Trainer class<br>in trainer.py"]
        CfgNode["CfgNode class<br>in utils.py"]
    end
    
    Trans -->|"implemented as"| GPTClass
    Attn -->|"implemented as"| CausalSelfAttention
    Token -->|"implemented as"| BPETokenizer
    Train -->|"implemented as"| TrainerClass
    Config -->|"implemented as"| CfgNode
    
    GPTClass -->|"contains"| Block
    Block -->|"contains"| CausalSelfAttention
```

Sources: [README.md:10-11]()

## Example Projects

minGPT includes several example projects and demos that showcase different applications:

| Project | Location | Purpose |
|---------|----------|---------|
| Number Addition | `projects/adder` | Trains a GPT model to add multi-digit numbers |
| Character-level LM | `projects/chargpt` | Trains a character-level language model on text data |
| Sorting Demo | `demo.ipynb` | Demonstrates minimal usage in a notebook on a sorting task |
| Text Generation | `generate.ipynb` | Shows how to load pretrained GPT-2 and generate text |

Sources: [README.md:10-16]()

## Basic Usage

### Model Instantiation

To instantiate a GPT-2 model (124M parameter version):

```python
from mingpt.model import GPT
model_config = GPT.get_default_config()
model_config.model_type = 'gpt2'
model_config.vocab_size = 50257  # openai's model vocabulary
model_config.block_size = 1024   # openai's model block_size (context length)
model = GPT(model_config)
```

### Training a Model

To train a GPT model:

```python
# your subclass of torch.utils.data.Dataset
train_dataset = YourDataset()

from mingpt.trainer import Trainer
train_config = Trainer.get_default_config()
train_config.learning_rate = 5e-4
train_config.max_iters = 1000
train_config.batch_size = 32
trainer = Trainer(train_config, model, train_dataset)
trainer.run()
```

Sources: [README.md:27-56]()

## Data and Control Flow

The following diagram illustrates the data and control flow during training and inference in minGPT:

```mermaid
flowchart TD
    subgraph "Training Flow"
        Data["Dataset"] -->|"batches of token sequences"| Trainer["Trainer"]
        Trainer -->|"forward"| Model["GPT Model"]
        Model -->|"logits"| Loss["Loss Calculation"]
        Loss -->|"gradients"| Optimizer["Optimizer"]
        Optimizer -->|"parameter updates"| Model
    end
    
    subgraph "Inference Flow"
        Input["Input Prompt"] -->|"tokenize"| Tokenizer["BPE Tokenizer"]
        Tokenizer -->|"token indices"| ModelInf["GPT Model"]
        ModelInf -->|"next token prediction"| Generator["Token Generator"]
        Generator -->|"append to sequence"| ModelInf
        Generator -->|"final token sequence"| Detokenizer["BPE Detokenizer"]
        Detokenizer -->|"generated text"| Output["Text Output"]
    end
```

Sources: [README.md:6-11](), [README.md:27-56]()

## GPT Model Architecture

The model architecture follows the standard Transformer decoder-only design:

```mermaid
flowchart TD
    Input["Input Token Sequence"] -->|"embedding lookup"| TokenEmbed["Token Embeddings"]
    TokenEmbed --> PosEmbed["+ Position Embeddings"]
    PosEmbed --> Dropout["Embedding Dropout"]
    
    subgraph "Transformer Stack"
        Dropout --> Block1["Block 1"]
        Block1 --> Block2["Block 2"]
        Block2 --> BlockN["Block N"]
        
        subgraph "Block Structure"
            Input1["Input"] --> LN1["Layer Norm 1"]
            LN1 --> Attention["Causal Self-Attention"]
            Attention --> AddAttn["+ Input (Residual)"]
            AddAttn --> LN2["Layer Norm 2"]
            LN2 --> MLP["MLP (FFN)"]
            MLP --> AddMLP["+ AddAttn (Residual)"]
            AddMLP --> Output1["Output"]
        end
    end
    
    BlockN --> FinalLN["Final Layer Norm"]
    FinalLN --> Head["Language Model Head"]
    Head --> Logits["Output Logits"]
```

Sources: [README.md:6-11]()

## Relation to Other GPT Implementations

minGPT is positioned as a simplified alternative to more complex implementations. While it maintains full functionality, it prioritizes code clarity over advanced features or optimizations found in larger implementations.

Notable differences from other implementations:
- Focused on educational purposes rather than production use
- Simplified codebase (approximately 300 lines for core model)
- Clean implementation without extensive branching logic
- Minimal dependencies

Sources: [README.md:6-11](), [README.md:78-85]()

## Integration Capabilities

minGPT can work with pre-trained GPT-2 models from Hugging Face and includes interoperability testing to ensure compatibility. For details on Hugging Face integration, see [Hugging Face Integration](#3.2).

Sources: [README.md:15-16]()

---

# Page: Core Architecture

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

# Page: GPT Model Implementation

# GPT Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mingpt/model.py](mingpt/model.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the GPT model architecture implemented in minGPT. It covers the transformer-based architecture, including token and position embeddings, transformer blocks, attention mechanisms, and the language model head. For information about training the model, see [Training System](#2.2).

## Overview

The minGPT implementation provides a clean, minimalistic PyTorch implementation of the GPT architecture in a single file. It closely follows the design of the original GPT-2 model while maintaining simplicity and readability.

```mermaid
flowchart TD
    Input["Input Token Indices"] --> Embeddings["Token + Position Embeddings"]
    Embeddings --> EmbedDropout["Embedding Dropout"]
    EmbedDropout --> TransformerBlocks["Transformer Blocks"]
    TransformerBlocks --> LayerNormFinal["Final Layer Normalization"]
    LayerNormFinal --> LMHead["Language Model Head"]
    LMHead --> Output["Output Logits"]
```

Sources: [mingpt/model.py:144-151](), [mingpt/model.py:260-274]()

## Core Components

The GPT model consists of several key components:

1. **Token and Position Embeddings**: Convert input token indices to embeddings and add positional information
2. **Transformer Blocks**: A stack of transformer blocks that process the embeddings
3. **Layer Normalization**: Final normalization layer applied after all transformer blocks
4. **Language Model Head**: Linear layer that projects to vocabulary size, producing logits

### GPT Class Structure

The `GPT` class in minGPT inherits from `nn.Module` and implements the complete GPT model.

```mermaid
classDiagram
    class GPT {
        +transformer: nn.ModuleDict
        +lm_head: nn.Linear
        +block_size: int
        +get_default_config()
        +from_pretrained(model_type)
        +configure_optimizers(train_config)
        +forward(idx, targets)
        +generate(idx, max_new_tokens, temperature, do_sample, top_k)
    }
    
    class Transformer {
        +wte: nn.Embedding
        +wpe: nn.Embedding
        +drop: nn.Dropout
        +h: nn.ModuleList[Block]
        +ln_f: nn.LayerNorm
    }
    
    GPT --> Transformer : contains
```

Sources: [mingpt/model.py:95-310]()

## Model Configuration

The GPT model supports various predefined configurations and custom configurations.

### Predefined Model Types

minGPT provides several predefined model configurations:

| Model Type | Layers | Attention Heads | Embedding Dim | Parameters |
|------------|--------|-----------------|---------------|------------|
| gpt-nano   | 3      | 3               | 48            | ~0.1M      |
| gpt-micro  | 4      | 4               | 128           | ~0.3M      |
| gpt-mini   | 6      | 6               | 192           | ~0.85M     |
| openai-gpt | 12     | 12              | 768           | ~117M      |
| gpt2       | 12     | 12              | 768           | ~124M      |
| gpt2-medium| 24     | 16              | 1024          | ~350M      |
| gpt2-large | 36     | 20              | 1280          | ~774M      |
| gpt2-xl    | 48     | 25              | 1600          | ~1558M     |

Sources: [mingpt/model.py:124-142]()

### Default Configuration

The model comes with a default configuration that can be customized:

```python
C = CN()
C.model_type = 'gpt'
C.n_layer = None
C.n_head = None
C.n_embd = None
C.vocab_size = None
C.block_size = None
C.embd_pdrop = 0.1
C.resid_pdrop = 0.1
C.attn_pdrop = 0.1
```

Sources: [mingpt/model.py:98-113]()

## Transformer Block Architecture

The transformer block is the fundamental building block of the GPT model, consisting of attention and feedforward components.

```mermaid
flowchart TD
    Input["Input"] --> LN1["Layer Norm 1"]
    LN1 --> Attention["Causal Self-Attention"]
    Attention --> Add1["Add (Residual Connection)"]
    Input --> Add1
    Add1 --> LN2["Layer Norm 2"]
    LN2 --> FFN["Feed-Forward Network"]
    FFN --> Add2["Add (Residual Connection)"]
    Add1 --> Add2
    Add2 --> Output["Output"]
    
    subgraph "Feed-Forward Network"
        FFN1["Linear (n_embd → 4*n_embd)"] --> GELU["GELU Activation"]
        GELU --> FFN2["Linear (4*n_embd → n_embd)"]
        FFN2 --> FFDropout["Dropout"]
    end
```

Sources: [mingpt/model.py:73-93]()

The Block class implements this architecture, performing two successive operations:
1. Self-attention with residual connection: `x = x + self.attn(self.ln_1(x))`
2. Feed-forward with residual connection: `x = x + self.mlpf(self.ln_2(x))`

The feed-forward network consists of two linear projections with a GELU activation and dropout in between.

## Causal Self-Attention Mechanism

The self-attention mechanism is a key component that allows the model to attend to relevant parts of the input sequence.

```mermaid
flowchart TD
    Input["Input (B,T,C)"] --> QKVProj["QKV Projection (c_attn)"]
    QKVProj --> Split["Split into Q, K, V"]
    Split --> Reshape["Reshape to (B,nh,T,hs)"]
    Reshape --> AttentionScores["Compute Attention Scores (Q×K^T)"]
    AttentionScores --> Scale["Scale by 1/√d_k"]
    Scale --> Mask["Apply Causal Mask"]
    Mask --> Softmax["Softmax"]
    Softmax --> AttentionDropout["Attention Dropout"]
    AttentionDropout --> WeightedSum["Compute Weighted Sum (Att×V)"]
    WeightedSum --> Reshape2["Reshape to (B,T,C)"]
    Reshape2 --> ProjOut["Output Projection (c_proj)"]
    ProjOut --> ResidDropout["Residual Dropout"]
    ResidDropout --> Output["Output (B,T,C)"]
```

Sources: [mingpt/model.py:29-71]()

Key aspects of the implementation:
- Uses a single linear layer `c_attn` to compute Q, K, V projections for efficiency
- Reshapes projections to separate attention heads
- Applies a lower triangular mask (`torch.tril`) to ensure causality
- Applies softmax and attention dropout for regularization
- Computes the weighted sum of values using attention scores
- Projects outputs back to original dimensionality with `c_proj`

## Forward Pass

The forward pass through the GPT model follows these steps:

```mermaid
sequenceDiagram
    participant Input as "Input Tokens (idx)"
    participant Emb as "Embeddings"
    participant Blocks as "Transformer Blocks"
    participant LN as "Final Layer Norm"
    participant LMHead as "Language Model Head"
    participant Output as "Output (logits, loss)"
    
    Input->>Emb: Token indices
    Emb->>Emb: Token embeddings (wte)
    Emb->>Emb: Position embeddings (wpe)
    Emb->>Emb: Combine embeddings + dropout
    Emb->>Blocks: Embedded tokens
    loop Each transformer block
        Blocks->>Blocks: Process through block
    end
    Blocks->>LN: Processed features
    LN->>LMHead: Normalized features
    LMHead->>Output: Calculate logits
    Output->>Output: Calculate loss (if targets provided)
```

Sources: [mingpt/model.py:260-280]()

The forward pass function:
1. Takes token indices and optional targets as input
2. Retrieves token and position embeddings
3. Applies embedding dropout
4. Passes through all transformer blocks
5. Applies final layer normalization
6. Projects to vocabulary size to get logits
7. Calculates cross-entropy loss if targets are provided

## Text Generation

The `generate` method allows the model to generate text by auto-regressively sampling from its output distribution.

```mermaid
flowchart TD
    Start["Start with input sequence idx"] --> ConditionSeq["Get conditioning sequence"]
    ConditionSeq --> Forward["Forward pass through model"]
    Forward --> Logits["Get logits for final position"]
    Logits --> Temperature["Apply temperature scaling"]
    Temperature --> TopK["Optional top-k filtering"]
    TopK --> Softmax["Apply softmax to get probabilities"]
    Softmax --> Sample["Sample or take argmax"]
    Sample --> Append["Append new token to sequence"]
    Append --> Continue{"Generated enough tokens?"}
    Continue -->|No| ConditionSeq
    Continue -->|Yes| End["Return generated sequence"]
```

Sources: [mingpt/model.py:282-310]()

Key generation parameters:
- `max_new_tokens`: Number of tokens to generate
- `temperature`: Controls randomness (lower = more deterministic)
- `do_sample`: Whether to sample from distribution or take argmax
- `top_k`: Limits sampling to top k most likely tokens

## Weight Initialization and Loading Pretrained Models

The model implements proper weight initialization and supports loading pretrained weights from Hugging Face.

### Weight Initialization

```mermaid
flowchart TD
    Start["Start initialization"] --> Linear{"Is module Linear?"}
    Linear -->|Yes| InitLinear["Normal initialization (0.0, 0.02)"]
    Linear -->|No| Embedding{"Is module Embedding?"}
    Embedding -->|Yes| InitEmbedding["Normal initialization (0.0, 0.02)"]
    Embedding -->|No| LayerNorm{"Is module LayerNorm?"}
    LayerNorm -->|Yes| InitLayerNorm["Zeros for bias, ones for weight"]
    LayerNorm -->|No| End["End initialization"]
    
    InitLinear --> ProjectionCheck{"Is residual projection?"}
    ProjectionCheck -->|Yes| ScaledInit["Scaled initialization (0.02/sqrt(2*n_layer))"]
    ProjectionCheck -->|No| End
    InitEmbedding --> End
    InitLayerNorm --> End
    ScaledInit --> End
```

Sources: [mingpt/model.py:153-172]()

Special attention is given to the initialization of the residual projection weights, which are scaled by a factor of `0.02/sqrt(2*n_layer)` to improve training stability, as recommended in the original GPT-2 paper.

### Loading Pretrained Models

The `from_pretrained` class method allows loading weights from Hugging Face's pretrained models:

1. Creates a new minGPT model with matching architecture
2. Loads weights from the Hugging Face model
3. Transposes certain weights to match minGPT's implementation
4. Copies all parameters across

Sources: [mingpt/model.py:174-213]()

## Conclusion

The minGPT implementation provides a clean, educational codebase that replicates the core architecture of GPT models. It balances simplicity and functionality, making it an excellent reference for understanding transformer-based language models.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mingpt/trainer.py](mingpt/trainer.py)

</details>



## Purpose and Scope

The Training System in minGPT provides a generic training infrastructure for transformer models. It handles the training loop, optimization process, callback system, and data loading mechanics. This system is deliberately designed to be agnostic to the specifics of GPT, focusing instead on providing a clean, reusable training framework that could be applied to any neural network architecture.

For details about the GPT model itself, see [GPT Model Implementation](#2.1). For information about the configuration system used to control training parameters, see [Configuration System](#2.4).

## Trainer Component Overview

The training system is primarily implemented through the `Trainer` class, which orchestrates the entire training process.

```mermaid
flowchart TB
    subgraph "Trainer Components"
        config["Configuration (CfgNode)"]
        model["Neural Network Model"]
        dataset["Training Dataset"]
        optimizer["Optimizer"]
        callbacks["Callback System"]
        trainingLoop["Training Loop"]
    end

    dataset -->|"batches of data"| trainingLoop
    config -->|"hyperparameters"| trainingLoop
    config -->|"device settings"| model
    model -->|"forward pass"| trainingLoop
    trainingLoop -->|"backward pass"| model
    trainingLoop -->|"parameter updates"| optimizer
    optimizer -->|"optimizes"| model
    trainingLoop -->|"triggers events"| callbacks
```

Sources: [mingpt/trainer.py:13-109]()

## Trainer Class Design

The `Trainer` class is designed to be simple yet flexible, handling the essential aspects of model training while remaining model-agnostic.

```mermaid
classDiagram
    class Trainer {
        +config: CfgNode
        +model: nn.Module
        +optimizer: Optimizer
        +train_dataset: Dataset
        +callbacks: defaultdict(list)
        +device: str
        +iter_num: int
        +iter_time: float
        +iter_dt: float
        +get_default_config(): CfgNode
        +add_callback(onevent: str, callback): void
        +set_callback(onevent: str, callback): void
        +trigger_callbacks(onevent: str): void
        +run(): void
    }
```

Sources: [mingpt/trainer.py:13-49](), [mingpt/trainer.py:51-109]()

### Configuration System

The `Trainer` provides default configuration values through the `get_default_config` static method, which returns a `CfgNode` object with standard training parameters.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| device | 'auto' | Training device (automatically selects CUDA if available) |
| num_workers | 4 | Number of worker threads for data loading |
| max_iters | None | Maximum number of training iterations |
| batch_size | 64 | Batch size for training |
| learning_rate | 3e-4 | Learning rate for optimizer |
| betas | (0.9, 0.95) | Beta parameters for Adam optimizer |
| weight_decay | 0.1 | Weight decay rate (only applied to matmul weights) |
| grad_norm_clip | 1.0 | Gradient clipping norm |

Sources: [mingpt/trainer.py:15-29]()

### Initialization Process

The `Trainer` initialization process involves:
1. Storing configuration, model, and dataset
2. Setting up device (automatic CUDA detection if configured)
3. Moving the model to the appropriate device
4. Initializing training state variables

Sources: [mingpt/trainer.py:31-49]()

## Training Loop Implementation

The core of the training system is the `run` method, which implements the training loop.

```mermaid
flowchart TD
    Start[/"Start Training"/] --> SetupOptimizer["Setup Optimizer"]
    SetupOptimizer --> SetupDataLoader["Setup DataLoader"]
    SetupDataLoader --> ModelTrain["Set model.train()"]
    ModelTrain --> InitIterators["Initialize Iteration Counters"]
    
    InitIterators --> NextBatch["Fetch Next Batch"]
    NextBatch --> DeviceTransfer["Transfer Batch to Device"]
    DeviceTransfer --> ForwardPass["Forward Pass:\nCompute logits and loss"]
    ForwardPass --> Backprop["Backward Pass:\nCompute Gradients"]
    Backprop --> GradClip["Gradient Clipping"]
    GradClip --> OptStep["Optimizer Step"]
    OptStep --> TriggerCallbacks["Trigger 'on_batch_end' Callbacks"]
    TriggerCallbacks --> UpdateCounters["Update Iteration Counters"]
    
    UpdateCounters --> CheckTermination{"Check Termination\nConditions"}
    CheckTermination -->|"Continue"| NextBatch
    CheckTermination -->|"max_iters reached"| End[/"End Training"/]
```

Sources: [mingpt/trainer.py:61-109]()

### Training Loop Details

1. **Optimizer Setup**: The trainer calls the model's `configure_optimizers` method, allowing models to specify their optimization strategy.

2. **DataLoader Configuration**: Creates a PyTorch DataLoader with:
   - The provided dataset
   - Random sampling with replacement
   - Specified batch size and number of workers
   - Pin memory enabled for faster GPU transfers

3. **Batch Processing**:
   - Fetches batches from the DataLoader
   - Transfers data to the configured device
   - Performs forward pass through the model to get logits and loss
   - Performs backward pass to compute gradients
   - Applies gradient clipping
   - Updates model parameters via optimizer step
   - Triggers callbacks for monitoring/logging

4. **Termination**: The loop continues until `max_iters` is reached (if specified).

Sources: [mingpt/trainer.py:61-109]()

## Callback System

The Trainer includes a flexible callback system that allows monitoring and customizing the training process.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Trainer as "Trainer"
    participant Callbacks as "Callback System"
    participant Model as "Model"
    
    User->>Trainer: add_callback('on_batch_end', callback_fn)
    User->>Trainer: run()
    
    Trainer->>Model: forward pass
    Model-->>Trainer: logits, loss
    Trainer->>Model: backward pass
    Trainer->>Model: optimizer step
    
    Trainer->>Callbacks: trigger_callbacks('on_batch_end')
    Callbacks->>User: execute callback_fn(trainer)
    
    Note over User,Callbacks: Callbacks receive the trainer instance<br>and can access training state
```

Sources: [mingpt/trainer.py:51-59](), [mingpt/trainer.py:101]()

### Callback Methods

The Trainer provides three methods for managing callbacks:

1. **`add_callback(onevent, callback)`**: Adds a new callback function to the specified event, maintaining any existing callbacks.

2. **`set_callback(onevent, callback)`**: Replaces all callbacks for the specified event with the new callback function.

3. **`trigger_callbacks(onevent)`**: Executes all registered callbacks for the specified event, passing the trainer instance as an argument.

This design allows for flexible monitoring, logging, early stopping, and other custom behaviors without modifying the core training loop.

Sources: [mingpt/trainer.py:51-59]()

## Integration with Other Components

The Trainer class is designed to integrate smoothly with other components of the minGPT system:

```mermaid
flowchart TD
    subgraph "Training System"
        Trainer["Trainer Class"]
        TrainerConfig["Trainer Configuration"]
    end
    
    subgraph "Model System"
        GPTModel["GPT Model"]
        ModelOptimizers["Model-specific Optimizers"]
    end
    
    subgraph "Data System"
        Dataset["Training Dataset"]
        DataLoader["PyTorch DataLoader"]
    end
    
    subgraph "Configuration System"
        CfgNode["CfgNode"]
    end
    
    subgraph "User Code"
        ProjectConfig["Project-specific Configuration"]
        Callbacks["Custom Callbacks"]
        CustomDataset["Custom Dataset Implementation"]
    end
    
    CfgNode -->|"provides structure for"| TrainerConfig
    ProjectConfig -->|"customizes"| TrainerConfig
    TrainerConfig -->|"configures"| Trainer
    
    GPTModel -->|"configure_optimizers()"| ModelOptimizers
    ModelOptimizers -->|"used by"| Trainer
    
    CustomDataset -->|"implements"| Dataset
    Dataset -->|"consumed by"| DataLoader
    DataLoader -->|"feeds data to"| Trainer
    
    Callbacks -->|"registered with"| Trainer
    Trainer -->|"trains"| GPTModel
```

Sources: [mingpt/trainer.py:31-49](), [mingpt/trainer.py:61-75]()

### Model Integration

- The Trainer expects the model to implement a `configure_optimizers(config)` method
- The model should also be compatible with the standard PyTorch forward/backward mechanisms
- Models should return both logits and loss for each batch
- The Trainer handles transferring the model to the appropriate device

Sources: [mingpt/trainer.py:42-43](), [mingpt/trainer.py:65](), [mingpt/trainer.py:93]()

### Dataset Requirements

The training dataset must:
- Be compatible with PyTorch's DataLoader
- Return batches that can be separated into inputs (x) and targets (y)
- Implement standard PyTorch Dataset interfaces

Sources: [mingpt/trainer.py:68-75](), [mingpt/trainer.py:84-90]()

## Usage Pattern

The typical usage pattern for the Trainer is:

1. Create configuration for the trainer
2. Initialize model and dataset
3. Create Trainer instance
4. Add any needed callbacks for monitoring/logging
5. Call `run()` to start training

```python
# Example usage pattern (pseudo-code)
config = Trainer.get_default_config()
config.batch_size = 32
config.learning_rate = 1e-4
config.max_iters = 10000

model = GPT(model_config)
dataset = CustomDataset()

trainer = Trainer(config, model, dataset)
trainer.add_callback('on_batch_end', print_progress)
trainer.run()
```

Sources: [mingpt/trainer.py:31-49](), [mingpt/trainer.py:61-109]()

## Summary

The minGPT training system provides a lightweight yet flexible framework for training transformer models. Its key characteristics are:

- Simple, model-agnostic design that could work with any PyTorch neural network
- Configurable training loop with sensible defaults
- Flexible callback system for monitoring and customization
- Efficient data loading and device management
- Clean separation of concerns between model, data, and training logic

This design allows for easy experimentation while providing all necessary components for effective model training.

---

# Page: Byte Pair Encoding Tokenizer

# Byte Pair Encoding Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mingpt/bpe.py](mingpt/bpe.py)

</details>



## Purpose and Overview

The Byte Pair Encoding (BPE) Tokenizer is a key component of minGPT that translates arbitrary UTF-8 text strings into sequences of integers suitable for processing by the GPT model. It serves as the bridge between human-readable text and the numerical input format required by the neural network. This page explains the tokenizer's implementation, architecture, and usage within the minGPT system.

For information about the GPT model implementation that consumes these tokens, see [GPT Model Implementation](#2.1). For details on the training system that uses this tokenizer, see [Training System](#2.2).

Sources: [mingpt/bpe.py:1-9]()

## BPE Tokenization Concept

Byte Pair Encoding is a subword tokenization algorithm that enables models to handle arbitrary text while maintaining a fixed-size vocabulary. It works by starting with individual bytes as tokens and iteratively merging the most frequent pairs of adjacent tokens to form new tokens.

The minGPT implementation uses the same tokenization scheme as OpenAI's GPT-2, which includes:

1. A byte-level fallback mechanism that ensures any text can be encoded
2. A vocabulary of 50,257 tokens (256 individual bytes + 50,000 merged tokens + 1 special `<|endoftext|>` token)
3. Pre-trained merges derived from a large corpus of text

This approach balances vocabulary size with the ability to represent arbitrary text sequences efficiently.

```mermaid
flowchart LR
    subgraph "BPE Tokenization Process"
        direction LR
        A["Raw Text"] --> B["Pre-tokenization"]
        B --> C["Byte Encoding"]
        C --> D["Apply BPE Merges"]
        D --> E["Convert to Token IDs"]
        E --> F["Integer Sequence"]
    end
```

Sources: [mingpt/bpe.py:1-9](), [mingpt/bpe.py:62-64](), [mingpt/bpe.py:161-178]()

## System Architecture

The BPE tokenizer implementation in minGPT consists of two main classes and several supporting functions:

```mermaid
classDiagram
    class "bytes_to_unicode()" {
        <<function>>
        Maps bytes 0-255 to unicode characters
        Returns dictionary mapping
    }
    
    class "get_pairs()" {
        <<function>>
        Extracts bigrams from a sequence
        Returns set of tuples
    }
    
    class "Encoder" {
        byte_encoder: dict
        byte_decoder: dict
        encoder: dict
        decoder: dict
        bpe_ranks: dict
        pat: regex
        cache: dict
        __init__(encoder, bpe_merges)
        bpe(token): string
        encode(text): list[int]
        decode(bpe_idx): string
        encode_and_show_work(text): dict
    }
    
    class "BPETokenizer" {
        encoder: Encoder
        __init__()
        __call__(text, return_tensors): Tensor
        decode(idx): string
    }
    
    class "get_encoder()" {
        <<function>>
        Downloads and loads necessary files
        Returns Encoder instance
    }
    
    bytes_to_unicode() --> Encoder : used by
    get_pairs() --> Encoder : used by
    get_encoder() --> BPETokenizer : creates encoder for
    Encoder --> BPETokenizer : wrapped by
```

Sources: [mingpt/bpe.py:20-49](), [mingpt/bpe.py:51-60](), [mingpt/bpe.py:62-204](), [mingpt/bpe.py:216-253](), [mingpt/bpe.py:257-279]()

## Tokenization Workflow

The complete tokenization process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant BPETokenizer as "BPETokenizer"
    participant Encoder as "Encoder"
    participant ByteTools as "Byte Encoding Functions"
    participant Files as "External BPE Files"
    
    User->>BPETokenizer: text (e.g. "Hello world")
    
    alt First Use
        BPETokenizer->>Files: Request encoder.json
        Files->>BPETokenizer: Token to index mappings
        BPETokenizer->>Files: Request vocab.bpe
        Files->>BPETokenizer: BPE merge rules
    end
    
    BPETokenizer->>Encoder: encode(text)
    Encoder->>Encoder: Find token boundaries using regex
    Note over Encoder: Splits into ["Hello", " world"]
    
    loop For each token
        Encoder->>ByteTools: Encode as UTF-8 bytes
        Note over Encoder: b'Hello', b' world'
        
        Encoder->>ByteTools: Map bytes to unicode
        Note over Encoder: "Hello", "Ġworld"
        
        Encoder->>Encoder: Apply BPE merges
        Note over Encoder: Find and merge frequent pairs
        
        Encoder->>Encoder: Convert BPE tokens to indices
        Note over Encoder: [15496], [995]
    end
    
    Encoder->>BPETokenizer: List of token indices [15496, 995]
    BPETokenizer->>User: PyTorch tensor([[15496, 995]])
```

Sources: [mingpt/bpe.py:161-178](), [mingpt/bpe.py:257-272]()

## Key Components in Detail

### 1. Byte to Unicode Mapping

The tokenizer first converts all text to UTF-8 bytes, then maps each byte to a unicode character. This ensures that:
- All bytes have a printable representation
- The space character is mapped to a special character ('Ġ')
- No information is lost in the encoding process

```
Example mapping:
- byte 32 (space) → 'Ġ' (Unicode character 288)
- byte 33 (!) → '!' (remains unchanged)
- byte 0 → 'Ā' (Unicode character 256)
```

Sources: [mingpt/bpe.py:20-49]()

### 2. Pre-tokenization Pattern

Before applying BPE, the text is split into chunks using a regex pattern that handles:
- Common contractions ('s, 't, 're, etc.)
- Words (sequences of letters)
- Numbers
- Punctuation and other symbols
- Whitespace

This creates the initial boundaries for tokenization.

Sources: [mingpt/bpe.py:74-92]()

### 3. BPE Merge Algorithm

The core of the tokenizer is the BPE algorithm, which:
1. Starts with a sequence of individual characters
2. Identifies all bigrams (pairs of adjacent tokens)
3. Finds the most frequent bigram according to the pre-trained merge ranks
4. Merges this bigram into a single token
5. Repeats until no more merges are possible

```mermaid
flowchart TD
    A["Input: individual characters<br>e.g., ('Ġ', 't', 'h', 'e', 'r', 'e')"] --> B["Get all bigrams<br>{('Ġ','t'), ('t','h'), ('h','e'), ('e','r'), ('r','e')}"]
    B --> C["Find lowest rank bigram<br>e.g., ('t','h')"]
    C --> D["Merge lowest rank bigram<br>('Ġ', 'th', 'e', 'r', 'e')"]
    D --> E["Get new bigrams<br>{('Ġ','th'), ('th','e'), ('e','r'), ('r','e')}"]
    E --> F["Continue until no mergeable bigrams<br>or only one token remains"]
    F --> G["Output: BPE tokens<br>e.g., ('Ġ', 'there')"]
```

Sources: [mingpt/bpe.py:95-159]()

### 4. Token to Integer Conversion

After BPE merges, the resulting tokens are mapped to integer indices using a preloaded dictionary. These integers are what the GPT model actually processes.

The vocabulary contains 50,257 tokens:
- 256 for individual bytes
- 50,000 for merged tokens
- 1 special `<|endoftext|>` token

Sources: [mingpt/bpe.py:173-177](), [mingpt/bpe.py:232-238]()

## PyTorch Integration

To seamlessly work with the rest of minGPT, which uses PyTorch, the `BPETokenizer` class wraps the core `Encoder` functionality. It:

1. Accepts text input and returns PyTorch tensors
2. Provides a decoder to convert token indices back to text
3. Matches the interface style of Hugging Face transformers for interoperability

This wrapper makes it easy to use the tokenizer within the training and inference pipelines.

Sources: [mingpt/bpe.py:257-279]()

## External Resources

The tokenizer depends on two external files downloaded from OpenAI's GPT-2 repository:

1. **encoder.json** - Maps token strings to indices (and vice versa)
2. **vocab.bpe** - Contains the 50,000 BPE merge rules in order of priority

These files are downloaded and cached at runtime if not already present.

```mermaid
flowchart LR
    A["get_encoder() function"] --> B["Check local cache<br>~/.cache/mingpt/"]
    B --> C{"Files exist?"}
    C -->|No| D["Download from OpenAI URLs"]
    D --> E["Save to cache directory"]
    C -->|Yes| E
    E --> F["Load files<br>and create Encoder"]
    F --> G["Return Encoder instance"]
```

Sources: [mingpt/bpe.py:216-253]()

## Usage Example

The following example demonstrates how to use the BPE tokenizer:

```python
# Import and initialize the tokenizer
from mingpt.bpe import BPETokenizer
tokenizer = BPETokenizer()

# Tokenize text to get integer indices as a PyTorch tensor
text = "Hello world!"
tokens = tokenizer(text)  # Returns tensor([[15496, 995, 0]])

# Decode indices back to text
decoded_text = tokenizer.decode(tokens[0])  # Returns "Hello world!"
```

Under the hood, the tokenization process for "Hello world!" would involve:

1. Pre-tokenization: `["Hello", " world", "!"]`
2. Byte encoding and mapping: `["Hello", "Ġworld", "!"]`
3. BPE merges (according to learned rules)
4. Conversion to indices: `[15496, 995, 0]`

Sources: [mingpt/bpe.py:263-271](), [mingpt/bpe.py:274-279](), [mingpt/bpe.py:282-319]()

## Tokenizer Debugging

The tokenizer includes a special method `encode_and_show_work()` that returns all intermediate steps of the tokenization process. This is useful for understanding how text is broken down into tokens and eventually into integers.

For example, when tokenizing "Hello!! I'm Andrej Karpathy. It's 2022. w00t :D 🤗", the method returns details about:
- Initial token splitting
- Byte encoding
- Unicode translation
- BPE merges
- Final integer indices

This debugging tool provides visibility into each transformation step in the tokenization pipeline.

Sources: [mingpt/bpe.py:180-203](), [mingpt/bpe.py:282-319]()

## Integration with minGPT

Within the broader minGPT system, the BPE tokenizer plays a crucial role:

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        A["Raw Text Input"] --> B["BPETokenizer"]
        B --> C["Token Indices"]
        C --> D["GPT Model"]
        D --> E["Output Logits"]
        E --> F["Sample/Argmax"]
        F --> G["New Token Indices"]
        G --> H["Append to Sequence"]
        H -->|Feed back for next token| D
        G --> I["BPETokenizer.decode()"]
        I --> J["Generated Text"]
    end
```

The tokenizer serves as both the entry point for input text and the final step for converting generated token indices back to human-readable text. It ensures that the model can handle arbitrary UTF-8 text input while maintaining a reasonable vocabulary size.

Sources: [mingpt/bpe.py:1-9](), [mingpt/bpe.py:257-279]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mingpt/utils.py](mingpt/utils.py)

</details>



## Purpose and Scope

This document covers minGPT's configuration management system, implemented in `mingpt/utils.py`. The configuration system provides a consistent way to manage hyperparameters, model settings, and training parameters throughout the codebase. It offers hierarchical organization of parameters with command-line override capabilities, making it easy to experiment with different configurations.

For information about the GPT model architecture itself, see [GPT Model Implementation](#2.1). For details about the training process that uses these configurations, see [Training System](#2.2).

## Overview

minGPT uses a lightweight configuration class called `CfgNode` to manage settings hierarchically. This approach allows for organized parameter grouping and easy overriding of specific values during experimentation.

```mermaid
graph TD
    subgraph "Configuration System Components"
        CfgNode["CfgNode Class"]
        SetSeed["set_seed() Function"]
        SetupLogging["setup_logging() Function"]
    end
    
    subgraph "Integration Points"
        ModelConfig["Model Configuration<br>(n_layer, n_head, n_embd, etc.)"]
        TrainerConfig["Trainer Configuration<br>(batch_size, learning_rate, etc.)"]
        SystemConfig["System Configuration<br>(work_dir, device, etc.)"]
    end
    
    CfgNode -->|"instantiates"| ModelConfig
    CfgNode -->|"instantiates"| TrainerConfig
    CfgNode -->|"instantiates"| SystemConfig
    
    SetSeed -->|"ensures reproducibility"| TrainerConfig
    SetupLogging -->|"configures"| SystemConfig
    
    CommandLine[/"Command Line Arguments"/] -->|"overrides values in"| CfgNode
```

Sources: [mingpt/utils.py:31-103]()

## Core Configuration Class

The `CfgNode` class serves as the foundation of the configuration system. It's designed to be simple yet flexible, allowing for nested attributes and easy serialization.

### CfgNode Class Details

```mermaid
classDiagram
    class CfgNode {
        +__init__(**kwargs)
        +__str__()
        -_str_helper(indent)
        +to_dict()
        +merge_from_dict(d)
        +merge_from_args(args)
    }
    
    note for CfgNode "A lightweight configuration class\ninspired by YACS"
```

Sources: [mingpt/utils.py:31-103]()

The `CfgNode` class provides several key methods:
- Initialization with arbitrary keyword arguments
- String representation for pretty-printing
- Conversion to/from dictionaries
- Command-line argument parsing for configuration overrides

## Configuration Structure

minGPT configurations are hierarchically organized by component domains. A typical configuration might look like this:

```mermaid
graph TD
    subgraph "Root Configuration"
        RootConfig["CfgNode"]
        
        subgraph "Model Configuration"
            ModelConfig["model: CfgNode"]
            ModelConfig -->|"n_layer"| Integer1["integer value"]
            ModelConfig -->|"n_head"| Integer2["integer value"] 
            ModelConfig -->|"n_embd"| Integer3["integer value"]
            ModelConfig -->|"dropout"| Float1["float value"]
        end
        
        subgraph "Trainer Configuration"
            TrainerConfig["trainer: CfgNode"]
            TrainerConfig -->|"learning_rate"| Float2["float value"]
            TrainerConfig -->|"batch_size"| Integer4["integer value"]
            TrainerConfig -->|"max_epochs"| Integer5["integer value"]
        end
        
        subgraph "System Configuration"
            SystemConfig["system: CfgNode"]
            SystemConfig -->|"work_dir"| String1["string path"]
            SystemConfig -->|"ckpt_path"| String2["string path"]
            SystemConfig -->|"device"| String3["'cpu' or 'cuda'"]
        end
        
        RootConfig --> ModelConfig
        RootConfig --> TrainerConfig
        RootConfig --> SystemConfig
    end
```

Sources: [mingpt/utils.py:31-57]()

## Creating and Using Configurations

Configurations are typically created by instantiating a `CfgNode` with nested attributes:

```python
# Example configuration creation (not in actual code)
config = CfgNode(
    model=CfgNode(
        n_layer=12,
        n_head=12,
        n_embd=768,
        dropout=0.1
    ),
    trainer=CfgNode(
        batch_size=64,
        learning_rate=3e-4,
        max_epochs=10
    ),
    system=CfgNode(
        work_dir='./work',
        device='cuda'
    )
)
```

Attributes can be accessed directly using dot notation: `config.model.n_layer` or `config.trainer.batch_size`.

Sources: [mingpt/utils.py:37-38](), [mingpt/utils.py:40-53]()

## Command-Line Overrides

One of the most powerful features of minGPT's configuration system is the ability to override configuration values via command-line arguments using the `merge_from_args` method.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Config as "CfgNode"
    participant Obj as "Nested CfgNode Objects"
    
    User->>CLI: "--model.n_layer=24 --trainer.batch_size=32"
    CLI->>Config: merge_from_args(sys.argv[1:])
    
    loop For each arg
        Config->>Config: Split arg at "="
        Config->>Config: Parse value using literal_eval
        Config->>Config: Split key by "."
        Config->>Obj: Navigate to nested object
        Config->>Obj: Set attribute with new value
    end
    
    Note over Config,Obj: Configuration updated with CLI values
```

For example, running a script with:
```
python train.py --model.n_layer=24 --trainer.batch_size=32
```

Will override those specific parameters while keeping all other configuration values unchanged.

Sources: [mingpt/utils.py:62-103]()

## Utility Functions

The configuration system also includes utility functions to support training and experiment reproducibility:

### set_seed

The `set_seed` function ensures reproducibility by setting random seeds for Python's `random`, NumPy, and PyTorch:

```python
def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
```

Sources: [mingpt/utils.py:13-17]()

### setup_logging

The `setup_logging` function handles experiment logging setup:

```python
def setup_logging(config):
    work_dir = config.system.work_dir
    # create the work directory if it doesn't already exist
    os.makedirs(work_dir, exist_ok=True)
    # log the args (if any)
    with open(os.path.join(work_dir, 'args.txt'), 'w') as f:
        f.write(' '.join(sys.argv))
    # log the config itself
    with open(os.path.join(work_dir, 'config.json'), 'w') as f:
        f.write(json.dumps(config.to_dict(), indent=4))
```

This function creates the working directory, logs command-line arguments, and saves the configuration as a JSON file.

Sources: [mingpt/utils.py:19-29]()

## Integration with minGPT Components

The configuration system integrates with other components of minGPT to provide centralized parameter management:

```mermaid
graph TD
    subgraph "Configuration Flow"
        Config["CfgNode Configuration"]
        
        subgraph "Example Projects"
            AddProject["projects/adder"]
            CharProject["projects/chargpt"]
        end
        
        subgraph "Core Components"
            GPTModel["GPT Model"]
            Trainer["Trainer"]
        end
        
        %% Flow from projects to configuration
        AddProject -->|"creates"| Config
        CharProject -->|"creates"| Config
        
        %% Flow from configuration to components
        Config -->|"configures model parameters"| GPTModel
        Config -->|"configures training parameters"| Trainer
        
        %% Configuration saved and logged
        Config -->|"saved as JSON"| ConfigFile["config.json"]
        Config -->|"setup_logging()"| WorkDir["work_dir"]
    end
```

Sources: [mingpt/utils.py:19-29]()

## Example Configuration Usage

The configuration system is typically used in the following pattern within minGPT examples:

1. Create a base configuration with default values
2. Allow command-line overrides for experimentation
3. Use the configuration to initialize model and trainer
4. Save the configuration for reproducibility

Here's an abstract example of this workflow (not actual code):

```
# 1. Create base configuration
config = CfgNode(
    model=CfgNode(...),
    trainer=CfgNode(...),
    system=CfgNode(...)
)

# 2. Override with command line args
config.merge_from_args(sys.argv[1:])

# 3. Set up logging and seed
setup_logging(config)
set_seed(config.system.seed)

# 4. Create model and trainer
model = GPT(config.model)
trainer = Trainer(model, config.trainer)

# 5. Train model
trainer.train()
```

Sources: [mingpt/utils.py:31-103]()

## Configuration Serialization

The configuration system supports serialization to dictionaries and strings:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `to_dict()` | Converts configuration to a dictionary | `dict` |
| `__str__()` | Pretty-prints configuration | `str` |
| `merge_from_dict()` | Updates configuration from a dictionary | None |
| `merge_from_args()` | Updates configuration from command-line arguments | None |

This allows for saving configurations to files, logging them for reproducibility, and initializing configurations from different sources.

Sources: [mingpt/utils.py:40-60]()

## Limitations and Future Improvements

The code contains TODOs indicating planned enhancements to the configuration system:

1. Converting to subclass from a dict like in YACS
2. Implementing freezing to prevent unintended modifications
3. Additional existence/override checks when reading/writing parameters

Sources: [mingpt/utils.py:33-35]()

---

# Page: Using minGPT

# Using minGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.ipynb](generate.ipynb)

</details>



This guide provides practical instructions for using the minGPT library for model configuration, training, and text generation. It focuses on hands-on usage rather than internal architecture details, which can be found in [Core Architecture](#2).

## Installation

To use minGPT, you first need to install it by cloning the repository and installing it as a local package:

```bash
git clone https://github.com/karpathy/minGPT.git
cd minGPT
pip install -e .
```

Sources: [README.md:17-25]()

## Basic Model Configuration

Creating a GPT model requires configuring model parameters using the configuration system. Here's the typical flow:

```mermaid
flowchart TD
    A["Import GPT class"] --> B["Get default configuration"]
    B --> C["Customize configuration"]
    C --> D["Initialize model"]
    D --> E["Move to device (CPU/GPU)"]
    
    subgraph "Common Configuration Parameters"
        F["model_type: Pre-defined model size"]
        G["vocab_size: Size of vocabulary"]
        H["block_size: Context window size"]
        I["n_layer: Number of transformer blocks"]
        J["n_head: Number of attention heads"]
        K["n_embd: Embedding dimension"]
    end
```

Example of configuring a GPT-2 model:

```python
from mingpt.model import GPT

# Get default configuration
model_config = GPT.get_default_config()

# Customize configuration
model_config.model_type = 'gpt2'
model_config.vocab_size = 50257  # OpenAI's model vocabulary
model_config.block_size = 1024   # Context window size

# Initialize model
model = GPT(model_config)
```

Sources: [README.md:29-38]()

## Training a Model

Training a model requires setting up a dataset and configuring the training process:

```mermaid
flowchart LR
    subgraph "Model Setup"
        A["Initialize GPT model"]
    end
    
    subgraph "Data Setup"
        B["Prepare dataset"]
        C["Define data format"]
    end
    
    subgraph "Trainer Setup"
        D["Configure Trainer"]
        E["Set learning rate"]
        F["Set batch size"]
        G["Set iterations"]
    end
    
    subgraph "Training"
        H["Run training loop"]
        I["Monitor progress"]
        J["Save model"]
    end
    
    A --> D
    B --> D
    D --> H
```

The training process in minGPT is handled by the `Trainer` class, which provides a high-level interface for model training:

```python
from mingpt.trainer import Trainer

# Your custom dataset that provides sequences of token indices
train_dataset = YourDataset()

# Configure the trainer
train_config = Trainer.get_default_config()
train_config.learning_rate = 5e-4
train_config.max_iters = 1000
train_config.batch_size = 32

# Initialize and run the trainer
trainer = Trainer(train_config, model, train_dataset)
trainer.run()
```

Your dataset must be a subclass of `torch.utils.data.Dataset` that returns tensors of token indices within the vocabulary range.

Sources: [README.md:40-56]()

## Text Generation

Once you have a trained or pre-trained model, you can use it to generate text:

```mermaid
sequenceDiagram
    participant User
    participant GPT as GPT Model
    participant Tokenizer as BPETokenizer
    
    User->>Tokenizer: Input prompt text
    Tokenizer->>GPT: Convert to token indices
    
    loop For specified number of steps
        GPT->>GPT: Process through transformer
        GPT->>GPT: Get output distribution
        
        alt do_sample=True
            GPT->>GPT: Sample from distribution
        else do_sample=False
            GPT->>GPT: Take most likely token
        end
        
        GPT->>GPT: Append new token to sequence
    end
    
    GPT->>Tokenizer: Complete sequence of indices
    Tokenizer->>User: Decoded text output
```

Example of generating text using a pre-trained model:

```python
import torch
from mingpt.model import GPT
from mingpt.bpe import BPETokenizer

# Load a pre-trained model
model = GPT.from_pretrained('gpt2-medium')
model.eval()
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model.to(device)

# Initialize tokenizer
tokenizer = BPETokenizer()

def generate_text(prompt, num_samples=1, steps=20, do_sample=True):
    # Tokenize the prompt
    x = tokenizer(prompt).to(device)
    
    # Expand for batch dimension if generating multiple samples
    x = x.expand(num_samples, -1)
    
    # Generate text
    y = model.generate(x, max_new_tokens=steps, do_sample=do_sample, top_k=40)
    
    # Decode and return
    outputs = []
    for i in range(num_samples):
        out = tokenizer.decode(y[i].cpu().squeeze())
        outputs.append(out)
    
    return outputs

# Example usage
results = generate_text("Once upon a time", num_samples=3, steps=30)
for result in results:
    print(result)
    print('-' * 40)
```

Sources: [generate.ipynb:66-98]()

## Loading Pre-trained Models

minGPT allows you to load pre-trained models in two ways:

1. **Using minGPT's built-in functionality**:
   ```python
   from mingpt.model import GPT
   
   # Load a pre-trained GPT-2 model
   model = GPT.from_pretrained('gpt2')  # Or 'gpt2-medium', 'gpt2-large', 'gpt2-xl'
   ```

2. **Using Hugging Face integration**:
   ```python
   from transformers import GPT2LMHeadModel, GPT2Tokenizer
   
   # Load model and tokenizer from Hugging Face
   model = GPT2LMHeadModel.from_pretrained('gpt2')
   tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
   ```

```mermaid
flowchart TD
    subgraph "minGPT Loading"
        A1["GPT.from_pretrained()"] --> B1["Load model weights"]
        B1 --> C1["Initialize minGPT model"]
        C1 --> D1["BPETokenizer for text processing"]
    end
    
    subgraph "Hugging Face Loading"
        A2["GPT2LMHeadModel.from_pretrained()"] --> B2["Load model weights"]
        B2 --> C2["Initialize HF model"]
        A3["GPT2Tokenizer.from_pretrained()"] --> D2["Initialize HF tokenizer"]
    end
    
    E["Generate text"] --> F["Return decoded output"]
    
    C1 --> E
    C2 --> E
    D1 --> F
    D2 --> F
```

The interoperability between minGPT and Hugging Face models is tested in the repository's test suite (`tests/test_huggingface_import.py`), ensuring compatibility between the two implementations.

Sources: [generate.ipynb:16-20](), [generate.ipynb:49-58]()

## Complete Generation Example

Here's a complete example from `generate.ipynb` showing how to generate text with multiple samples using a pre-trained model:

```python
import torch
from mingpt.model import GPT
from mingpt.bpe import BPETokenizer
from mingpt.utils import set_seed

# Set seed for reproducibility
set_seed(3407)

# Load model
model_type = 'gpt2-xl'
model = GPT.from_pretrained(model_type)
model.to('cuda')
model.eval()

def generate(prompt='', num_samples=10, steps=20, do_sample=True):
    # Initialize tokenizer
    tokenizer = BPETokenizer()
    
    # Handle empty prompt case
    if prompt == '':
        x = torch.tensor([[tokenizer.encoder.encoder['<|endoftext|>']]], dtype=torch.long)
    else:
        x = tokenizer(prompt).to('cuda')
    
    # Expand for batch processing
    x = x.expand(num_samples, -1)

    # Generate text
    y = model.generate(x, max_new_tokens=steps, do_sample=do_sample, top_k=40)
    
    # Print results
    for i in range(num_samples):
        out = tokenizer.decode(y[i].cpu().squeeze())
        print('-'*80)
        print(out)

# Generate 10 completions for the prompt
generate(prompt='Andrej Karpathy, the', num_samples=10, steps=20)
```

Example output:
```
--------------------------------------------------------------------------------
Andrej Karpathy, the chief of the criminal investigation department, said during a news conference, "We still have a lot of
--------------------------------------------------------------------------------
Andrej Karpathy, the man whom most of America believes is the architect of the current financial crisis. He runs the National Council
...
```

Sources: [generate.ipynb:1-136]()

## Example Project Usage

For more complex usage examples, minGPT includes several example projects:

1. **Character-level Language Model** (`projects/chargpt/chargpt.py`): Trains a GPT model on character-level text data
2. **Number Addition** (`projects/adder/adder.py`): Trains a GPT model to add numbers
3. **Sorting Demo** (`demo.ipynb`): Shows how to train a GPT model to sort numbers

These examples demonstrate how to:
- Create custom datasets
- Configure models for specific tasks
- Set up training loops
- Evaluate model performance

For more details on these examples, see [Example Projects](#4).

Sources: [README.md:10-16]()

## Key Configuration Parameters

When using minGPT, you'll commonly work with these important configuration parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model_type` | Predefined model configuration | 'gpt2', 'gpt2-medium', 'gpt2-large', 'gpt2-xl' |
| `vocab_size` | Size of the vocabulary | 50257 for GPT-2 models |
| `block_size` | Maximum context length | 1024 for GPT-2 models |
| `n_layer` | Number of transformer blocks | 12 (small), 24 (medium), 36 (large), 48 (xl) |
| `n_head` | Number of attention heads | 12 (small), 16 (medium), 20 (large), 25 (xl) |
| `n_embd` | Embedding dimension | 768 (small), 1024 (medium), 1280 (large), 1600 (xl) |
| `learning_rate` | Training learning rate | Typically 3e-4 to 6e-4 |
| `max_iters` | Maximum training iterations | Task dependent |
| `batch_size` | Batch size for training | Depends on available memory |
| `dropout` | Dropout rate | Usually 0.1 |
| `do_sample` | Whether to sample or use greedy decoding | True for creative text, False for deterministic |
| `top_k` | Limits sampling to top k tokens | 40 is common |
| `temperature` | Controls randomness in sampling | 0.8-1.2 typical (lower is more focused) |

Sources: [README.md:29-38](), [README.md:40-56](), [generate.ipynb:66-98]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.ipynb](generate.ipynb)
- [mingpt/model.py](mingpt/model.py)

</details>



This page explains how to use minGPT models to generate text and control the generation process through various parameters. Text generation allows you to provide a prompt and have the model complete it with new text. For information about training minGPT models, see [Training System](#2.2).

## Overview of Text Generation in minGPT

minGPT provides a powerful yet simple system for generating text using pre-trained GPT models. The generation process is implemented in the `generate()` method of the `GPT` class, which takes a starting sequence (prompt) and iteratively predicts new tokens until it has generated the requested number of tokens.

Generation can be done using either:
1. Models trained within minGPT
2. Pre-trained models imported from Hugging Face's transformers library

Sources: [mingpt/model.py:282-310]()

## Text Generation Process

The text generation process in minGPT follows an autoregressive approach where the model generates one token at a time, using previously generated tokens as context for the next prediction.

```mermaid
flowchart TD
    A["Input Prompt"] --> B["Tokenize Prompt"]
    B --> C["Feed Tokens to Model"]
    C --> D["Get Next Token Predictions"]
    D --> E["Apply Temperature"]
    E --> F["Optional: Apply Top-K Filtering"]
    F --> G{"Sampling Strategy"}
    G -->|"do_sample=True"| H["Sample from Distribution"]
    G -->|"do_sample=False"| I["Take Most Likely Token"]
    H --> J["Append Token to Sequence"]
    I --> J
    J --> K{"Enough Tokens?"}
    K -->|"No"| C
    K -->|"Yes"| L["Decode Token Sequence"]
    L --> M["Final Generated Text"]
```

Sources: [mingpt/model.py:282-310]()

## Key Generation Parameters

minGPT's text generation can be controlled using several key parameters:

| Parameter | Description | Default | Effect |
|-----------|-------------|---------|--------|
| `max_new_tokens` | Maximum number of tokens to generate | - | Controls the length of generated text |
| `temperature` | Controls randomness in generation | 1.0 | Higher values (>1.0) increase randomness, lower values (<1.0) make output more deterministic |
| `do_sample` | Whether to sample from distribution | False | If True, samples probabilistically; if False, always takes most likely token |
| `top_k` | Number of highest probability tokens to consider | None | Restricts sampling to only the top k tokens, can improve quality |

Sources: [mingpt/model.py:283-284]()

## Implementation Details

Here's how text generation is implemented in the `GPT` class:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant GPT as "GPT.generate()"
    participant Model as "GPT.forward()"
    participant Sampling as "Sampling Logic"
    
    User->>GPT: idx, max_new_tokens, temperature, do_sample, top_k
    
    loop for each new token
        GPT->>GPT: Crop sequence if too long (> block_size)
        GPT->>Model: Forward pass with current sequence
        Model->>GPT: Return logits
        GPT->>GPT: Get logits for last position
        GPT->>GPT: Apply temperature scaling
        
        alt top_k is specified
            GPT->>Sampling: Apply top-k filtering to logits
        end
        
        GPT->>GPT: Convert logits to probabilities with softmax
        
        alt do_sample=True
            GPT->>Sampling: Sample from probability distribution
        else
            GPT->>Sampling: Take most likely token
        end
        
        Sampling->>GPT: Return next token
        GPT->>GPT: Append token to sequence
    end
    
    GPT->>User: Return complete sequence
```

The implementation uses an iterative approach where:

1. The method processes the conditioning sequence `idx` through the model to get logits
2. It scales the logits by temperature and optionally applies top-k filtering
3. Based on `do_sample`, it either samples from the distribution or takes the most likely token
4. The new token is appended to the sequence, and the process repeats until `max_new_tokens` are generated

Sources: [mingpt/model.py:282-310]()

## Using Text Generation

### Basic Usage

The following example demonstrates how to generate text with a GPT model:

```python
# Load a pre-trained model
model = GPT.from_pretrained('gpt2')
model.eval()  # Set to evaluation mode

# Tokenize your prompt
tokenizer = BPETokenizer()
prompt = "Once upon a time"
x = tokenizer(prompt).to(device)

# Generate text (10 new tokens)
output = model.generate(x, max_new_tokens=10)

# Decode the output tokens to text
generated_text = tokenizer.decode(output[0].cpu().squeeze())
```

Sources: [generate.ipynb:67-98]()

### Generating Multiple Samples

To generate multiple samples from the same prompt:

```mermaid
flowchart TD
    A["Prompt Text"] --> B["Tokenize"]
    B --> C["Expand to Batch Size"]
    C --> D["Generate in Batch"]
    D --> E["Decode Each Sample"]
    E --> F["Return Multiple Completions"]
```

This batch generation process is demonstrated in the `generate.ipynb` notebook, where multiple different completions are generated for the same input prompt.

Sources: [generate.ipynb:67-98]()

## Controlling Generation Quality

The quality and diversity of generated text can be controlled through:

| Method | Implementation | Effect |
|--------|---------------|--------|
| Temperature | Divide logits by temperature before softmax | High: more random, creative<br>Low: more deterministic, focused |
| Top-K Filtering | Keep only top k logits, set others to `-inf` | Prevents sampling unlikely tokens, reducing nonsensical outputs |
| Sampling vs. Greedy | `do_sample` parameter | Sampling: more diverse outputs<br>Greedy: more predictable outputs |

Sources: [mingpt/model.py:295-306]()

## Integration with Hugging Face

minGPT provides interoperability with Hugging Face's transformers library, allowing you to:
1. Load pre-trained GPT-2 models from Hugging Face
2. Use either minGPT's or Hugging Face's generation function

The notebook `generate.ipynb` demonstrates both approaches:

```mermaid
flowchart LR
    subgraph "minGPT"
        A1["GPT.from_pretrained()"]
        B1["BPETokenizer"]
        C1["model.generate()"]
    end
    
    subgraph "Hugging Face"
        A2["GPT2LMHeadModel.from_pretrained()"]
        B2["GPT2Tokenizer"]
        C2["model.generate()"]
    end
    
    D["User Code"] --> A1
    D --> A2
    D --> B1
    D --> B2
    A1 --> C1
    A2 --> C2
    B1 -.->|tokenize/decode| C1
    B2 -.->|tokenize/decode| C2
    C1 --> E["Generated Text"]
    C2 --> E
```

In the notebook, a `use_mingpt` flag determines whether to use minGPT's implementation or Hugging Face's implementation for generation.

Sources: [generate.ipynb:49-57](), [generate.ipynb:67-98]()

## Under the Hood: The Generate Method

The core generation functionality is implemented in the `generate` method of the `GPT` class:

```mermaid
flowchart TD
    A["generate(idx, max_new_tokens, temperature, do_sample, top_k)"] --> B["Loop for max_new_tokens iterations"]
    B --> C["Crop sequence if too long"]
    C --> D["Forward pass through model"]
    D --> E["Extract logits for last position"]
    E --> F["Apply temperature scaling"]
    F --> G{"Is top_k specified?"}
    G -->|"Yes"| H["Apply top-k filtering"]
    G -->|"No"| I["Skip filtering"]
    H --> J["Convert to probabilities with softmax"]
    I --> J
    J --> K{"Do sample?"}
    K -->|"Yes"| L["Sample from distribution"]
    K -->|"No"| M["Take most likely token"]
    L --> N["Append token to sequence"]
    M --> N
    N --> O{"More tokens needed?"}
    O -->|"Yes"| B
    O -->|"No"| P["Return full sequence"]
```

The method is decorated with `@torch.no_grad()` to ensure that no gradients are computed during generation, making it more memory-efficient and faster.

Sources: [mingpt/model.py:282-310]()

## Practical Examples

The repository includes a practical example in `generate.ipynb` that demonstrates:
1. Loading a pre-trained model (either from minGPT or Hugging Face)
2. Setting up a tokenizer
3. Defining a generation function
4. Generating multiple text samples from a prompt

Example output from the notebook shows generating 10 different completions for the prompt "Andrej Karpathy, the", demonstrating how the model produces varied outputs with the same starting point.

Sources: [generate.ipynb:1-136]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mingpt/model.py](mingpt/model.py)
- [tests/test_huggingface_import.py](tests/test_huggingface_import.py)

</details>



This document explains how minGPT interfaces with Hugging Face's transformers library, enabling the use of pre-trained GPT2 models and ensuring compatibility between the two implementations. For information about text generation using minGPT models, see [Text Generation](#3.1).

## Overview

minGPT includes integration with Hugging Face transformers to support:
- Loading pre-trained weights from popular GPT-2 models
- Ensuring tokenization compatibility
- Matching inference behavior between implementations

This integration allows users to leverage pre-trained models from Hugging Face while benefiting from minGPT's lightweight and educational implementation.

```mermaid
graph LR
    subgraph "minGPT Framework"
        minGPT_Model["GPT Model"]
        minGPT_Tokenizer["BPETokenizer"]
    end
    
    subgraph "Hugging Face Transformers"
        HF_Model["GPT2LMHeadModel"]
        HF_Tokenizer["GPT2Tokenizer"]
        HF_Weights["Pre-trained Weights"]
    end
    
    HF_Weights -->|"loaded via from_pretrained()"| minGPT_Model
    minGPT_Model <-->|"compatible outputs"| HF_Model
    minGPT_Tokenizer <-->|"compatible tokenization"| HF_Tokenizer
```

Sources: [mingpt/model.py:174-213]()

## Supported Models

minGPT specifically supports loading the following GPT-2 models from Hugging Face:

| Model Name | Parameters | Layers | Heads | Embedding Dimension |
|------------|------------|--------|-------|---------------------|
| gpt2       | 124M       | 12     | 12    | 768                 |
| gpt2-medium| 350M       | 24     | 16    | 1024                |
| gpt2-large | 774M       | 36     | 20    | 1280                |
| gpt2-xl    | 1558M      | 48     | 25    | 1600                |

Sources: [mingpt/model.py:180](), [mingpt/model.py:126-135]()

## Loading Pre-trained Models

### The `from_pretrained` Method

The `GPT` class provides a `from_pretrained` class method that initializes a minGPT model with weights from a Hugging Face checkpoint:

```mermaid
sequenceDiagram
    title Pre-trained Model Loading Process
    participant User
    participant GPT as "GPT.from_pretrained()"
    participant minGPT as "minGPT Model"
    participant HF as "HF GPT2LMHeadModel"
    
    User->>GPT: Call with model_type (e.g., 'gpt2')
    GPT->>minGPT: Initialize with matching architecture
    GPT->>HF: Load HF model with same model_type
    HF-->>GPT: Return loaded model with pretrained weights
    
    loop For each parameter
        GPT->>GPT: Map and copy weight from HF to minGPT
        Note over GPT: Special handling for transposed Conv1D weights
    end
    
    GPT-->>User: Return initialized minGPT model
```

Sources: [mingpt/model.py:174-213]()

### Weight Mapping Process

When loading weights from Hugging Face, the `from_pretrained` method:

1. Creates a new minGPT model with the appropriate configuration
2. Initializes a Hugging Face GPT2LMHeadModel 
3. Maps and copies parameters between the models

Special handling is required for certain weights:
- Conv1D weights in Hugging Face models need to be transposed to work with minGPT's standard Linear layers
- Parameters are validated to ensure shapes match after any necessary transformations

Sources: [mingpt/model.py:195-211]()

## Tokenization Compatibility

minGPT's `BPETokenizer` is designed to be compatible with Hugging Face's `GPT2Tokenizer`, ensuring that the same input text is tokenized consistently across implementations.

```mermaid
graph TD
    subgraph "Tokenization Process"
        Input["Input Text"]
        
        subgraph "minGPT Path"
            BPE["BPETokenizer"]
            minTokens["Token Indices"]
        end
        
        subgraph "Hugging Face Path"
            HF_BPE["GPT2Tokenizer"]
            hfTokens["Token Indices"]
        end
        
        Input -->|"tokenize()"| BPE
        Input -->|"encode()"| HF_BPE
        BPE --> minTokens
        HF_BPE --> hfTokens
        
        Verify{"Verify Compatibility"}
        minTokens --> Verify
        hfTokens --> Verify
    end
```

Sources: [tests/test_huggingface_import.py:32-39]()

## Usage Example

The following pseudocode demonstrates how to load and use a pre-trained model from Hugging Face:

```python
# Import necessary components
from mingpt.model import GPT
from mingpt.bpe import BPETokenizer

# Load a pre-trained model
model = GPT.from_pretrained('gpt2')
model.eval()  # Set to evaluation mode

# Initialize tokenizer
tokenizer = BPETokenizer()

# Tokenize input text
prompt = "Hello, how are you today?"
tokens = tokenizer(prompt)

# Generate text (see Text Generation page for more details)
output_tokens = model.generate(tokens, max_new_tokens=20, do_sample=True)
output_text = tokenizer.decode(output_tokens[0].cpu().squeeze())
```

This approach allows users to access powerful pre-trained models while using minGPT's streamlined interface.

Sources: [tests/test_huggingface_import.py:14-54]()

## Testing and Verification

To ensure compatibility, minGPT includes test cases that verify:

1. The logits from minGPT and Hugging Face models match for the same input
2. The generated tokens are identical when using the same sampling settings
3. The decoded output text is the same for both implementations

```mermaid
flowchart TD
    Start["Test Integration"] --> Load["Load both minGPT and HF models"]
    Load --> Tokenize["Tokenize input with both tokenizers"]
    Tokenize --> Forward["Forward pass through both models"]
    Forward --> Compare["Compare logits"]
    Compare --> Generate["Generate text from both models"]
    Generate --> CompareTokens["Compare generated token indices"]
    CompareTokens --> Decode["Decode tokens to text"]
    Decode --> CompareText["Compare output text"]
    
    subgraph "Verification Points"
        Compare
        CompareTokens
        CompareText
    end
```

Sources: [tests/test_huggingface_import.py:41-54]()

## Implementation Details

The compatibility between minGPT and Hugging Face is achieved through careful architecture design and parameter mapping. The GPT model implementation in minGPT follows the same core architecture as Hugging Face's GPT-2 models, with:

- Matching transformer block structures
- Compatible attention mechanisms
- Identical weight initialization schemes
- The same tokenization approach based on BPE

Both implementations are designed to produce numerically identical outputs when given the same inputs and initialized with the same weights.

Sources: [mingpt/model.py:1-9](), [mingpt/model.py:95-97]()

This integration makes minGPT an educational yet practical implementation that can leverage the extensive pre-trained model ecosystem provided by Hugging Face.

---

# Page: Example Projects

# Example Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [projects/adder/adder.py](projects/adder/adder.py)
- [projects/chargpt/chargpt.py](projects/chargpt/chargpt.py)

</details>



This page documents the example projects included in minGPT, which demonstrate practical applications of the GPT model implementation. These examples show how to leverage the core components of minGPT for specific machine learning tasks. For information about the core architecture itself, see [Core Architecture](#2), and for general usage instructions, see [Using minGPT](#3).

## Overview of Example Projects

minGPT includes several example projects that showcase different applications:

1. **Number Addition** - Trains a GPT model to learn to add n-digit numbers
2. **Character-level Language Model** - Creates a model that generates text at the character level
3. **Sorting Demonstration** - Shows how to train GPT to sort numbers (in a Jupyter notebook)

These examples follow a common pattern but demonstrate different capabilities of the GPT architecture.

Sources: [README.md:11-15]()`

## Common Project Structure

All example projects follow a similar implementation pattern, leveraging the core minGPT components:

```mermaid
flowchart TD
    subgraph "Example Project Structure"
        Config["Configuration (get_config)"] --> Dataset["Custom Dataset Class"]
        Config --> ModelConfig["Model Configuration"]
        Config --> TrainerConfig["Trainer Configuration"]
        
        Dataset -->|"provides data"| Trainer
        ModelConfig -->|"configures"| Model["GPT Model Instance"]
        TrainerConfig -->|"configures"| Trainer["Trainer Instance"]
        Model -->|"trained by"| Trainer
        
        Trainer -->|"on_batch_end"| Callback["Callback Functions"]
        Callback -->|"evaluation/generation"| Model
    end
    
    subgraph "Core minGPT Components"
        GPTModel["mingpt/model.py\nGPT"] -.->|"instantiated as"| Model
        GPTTrainer["mingpt/trainer.py\nTrainer"] -.->|"instantiated as"| Trainer
        Utils["mingpt/utils.py\nCfgNode"] -.->|"used by"| Config
    end
```

Each example project typically includes:

1. A configuration function that sets up system, data, model, and trainer parameters
2. A custom Dataset class that handles the specific data representation
3. Initialization of the model and trainer
4. Custom callback functions for evaluation or generation
5. A main execution flow that runs the training loop

Sources: [projects/adder/adder.py:17-42](), [projects/chargpt/chargpt.py:16-38]()

## Number Addition Example

The Number Addition example (`projects/adder/adder.py`) trains a GPT model to add n-digit numbers, demonstrating that transformer models can learn algorithmic tasks.

### Problem Representation

The addition problem is represented as a sequence prediction task:

```mermaid
flowchart LR
    subgraph "Addition Problem Example"
        Input["Input: 85 + 50"] --> Encoded["Encoded: 8550"]
        Encoded --> Model["GPT Model"]
        Model --> Prediction["Prediction: 531"]
        Prediction --> Result["Result: 135 (reversed)"]
    end
```

Key aspects of data representation:
- Operands are concatenated (e.g., "85" + "50" → "8550")
- Results are encoded in reverse (e.g., "135" → "531") to make the addition algorithm easier to learn
- All sequences are padded to have consistent length

| Problem | Encoded Sequence | Explanation |
|---------|------------------|-------------|
| 85 + 50 = 135 | "8550531" | First two digits from first number, next two from second number, last three are the result (reversed) |
| 6 + 39 = 45 | "0639054" | Zero-padded first number (06), second number (39), reversed result (54) |

The `AdditionDataset` class ([projects/adder/adder.py:43-119]()) handles this encoding and creates training examples where:
- Input (`x`) is the sequence without the last digit
- Output (`y`) is the sequence shifted by one position
- Loss is masked so that only the digits of the result affect training

Sources: [projects/adder/adder.py:43-119]()

### Model Configuration and Training

The addition example uses a minimal GPT configuration:

```python
# model configuration
C.model = GPT.get_default_config()
C.model.model_type = 'gpt-nano'  # smaller model variant
```

Training process:
1. Dataset is split into train/test sets (80%/20%)
2. Model is configured with vocabulary size 10 (digits 0-9)
3. Training loop executes with periodic evaluation
4. Evaluation converts model predictions back to numbers and compares with ground truth

The evaluation function ([projects/adder/adder.py:145-177]()) demonstrates how the model's digit-by-digit predictions are converted back to complete numbers for verification.

Sources: [projects/adder/adder.py:125-207]()

## Character-level Language Model

The Character-level Language Model example (`projects/chargpt/chargpt.py`) trains a GPT model to generate text one character at a time.

### Data Processing and Model Setup

The character-level approach differs from token-based models by:
1. Processing text at the individual character level
2. Creating a vocabulary of all unique characters in the dataset
3. Using character indices instead of token indices

```mermaid
flowchart TD
    subgraph "Character Language Model Workflow"
        Text["Input Text File"] --> CharDataset["CharDataset Class"]
        CharDataset -->|"create char-to-index mapping"| Encoding["Character Encoding"]
        Encoding -->|"prepare sequences"| TrainingData["Training Data\nx: chars[i:i+block_size]\ny: chars[i+1:i+block_size+1]"]
        
        TrainingData -->|"feed batches"| Model["GPT Model"]
        Model -->|"train"| Trainer["Trainer Loop"]
        
        Trainer -->|"periodic sampling"| Generation["Text Generation"]
        Generation -->|"convert indices back to chars"| Output["Generated Text"]
    end
```

The `CharDataset` class ([projects/chargpt/chargpt.py:42-82]()) handles:
- Creating mappings between characters and indices (`stoi` and `itos`)
- Preparing training examples as sliding windows over the input text
- Converting characters to indices for model input

Sources: [projects/chargpt/chargpt.py:42-82]()

### Text Generation Process

During training, the model periodically generates sample text to demonstrate its learning progress:

1. A context string is provided ("O God, O God!")
2. Characters are converted to indices and passed to the model
3. The model generates 500 new tokens using sampling with temperature and top-k filtering
4. Generated indices are converted back to characters to produce readable text

```python
context = "O God, O God!"
x = torch.tensor([train_dataset.stoi[s] for s in context], dtype=torch.long)[None,...].to(trainer.device)
y = model.generate(x, 500, temperature=1.0, do_sample=True, top_k=10)[0]
completion = ''.join([train_dataset.itos[int(i)] for i in y])
```

The model uses a slightly larger configuration than the adder example:

```python
C.model.model_type = 'gpt-mini'  # medium-sized model variant
```

Sources: [projects/chargpt/chargpt.py:107-128]()

## Sorting Demonstration (demo.ipynb)

The sorting demonstration notebook provides a minimal example of training a GPT model to sort numbers.

This notebook demonstrates:
1. Basic usage of the `GPT` model and `Trainer` classes
2. How to set up a simple dataset for a sorting task
3. Training and evaluation process for algorithmic tasks

The sorting example follows the same overall pattern as the other examples but is presented in an interactive notebook format for educational purposes.

Sources: [README.md:14]()

## Example Projects Comparison

| Project | Task Type | Model Size | Vocabulary | Input/Output Format |
|---------|-----------|------------|------------|---------------------|
| Number Addition | Algorithmic | gpt-nano | 10 (digits 0-9) | Concatenated digits with reversed result |
| Character LM | Language Modeling | gpt-mini | Variable (unique chars in text) | Character sequences with sliding window |
| Sorting Demo | Algorithmic | Varies | Depends on implementation | Number sequences |

Each example demonstrates a different aspect of working with transformer models:
- Addition shows learning algorithmic patterns
- Character LM shows text generation capabilities
- Sorting provides a simple, educational example

Sources: [projects/adder/adder.py:17-42](), [projects/chargpt/chargpt.py:16-38]()

## Integration with Core Components

The example projects show how minGPT can be applied to specific problems by integrating with the core components:

```mermaid
flowchart TD
    subgraph "Example Project Components"
        direction TB
        AddDataset["AdditionDataset"] -.->|"extends"| PyTorchDataset["torch.utils.data.Dataset"]
        CharDataset["CharDataset"] -.->|"extends"| PyTorchDataset
        
        AddProject["adder.py"] -->|"uses"| AddConfig["get_config()"]
        AddProject -->|"creates"| AddDataset
        AddProject -->|"instantiates"| AddModel["GPT Model"]
        AddProject -->|"initializes"| AddTrainer["Trainer"]
        AddProject -->|"registers"| AddCallback["batch_end_callback"]
        
        CharProject["chargpt.py"] -->|"uses"| CharConfig["get_config()"]
        CharProject -->|"creates"| CharDataset
        CharProject -->|"instantiates"| CharModel["GPT Model"]
        CharProject -->|"initializes"| CharTrainer["Trainer"]
        CharProject -->|"registers"| CharCallback["batch_end_callback"]
    end
    
    subgraph "Core minGPT Components"
        Model["mingpt/model.py\nGPT"] <--> AddModel
        Model <--> CharModel
        
        Trainer["mingpt/trainer.py\nTrainer"] <--> AddTrainer
        Trainer <--> CharTrainer
        
        Utils["mingpt/utils.py\nCfgNode"] <--> AddConfig
        Utils <--> CharConfig
    end
```

This structure demonstrates how the extensible design of minGPT allows it to be applied to various tasks while maintaining a consistent architecture.

Sources: [projects/adder/adder.py:125-207](), [projects/chargpt/chargpt.py:86-133]()

---

# Page: Number Addition

# Number Addition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/adder/adder.py](projects/adder/adder.py)

</details>



## Purpose and Scope

This document describes the Number Addition example project in minGPT, which demonstrates how to train a GPT model to perform arithmetic addition of n-digit numbers. The example illustrates how transformer models can learn to perform algorithmic tasks when provided with properly designed training data.

For information about other example projects like the character-level language model, see [Character-level Language Model](#4.2).

## Overview

The Number Addition example (`projects/adder/adder.py`) trains a GPT model to perform basic arithmetic, specifically adding two n-digit numbers. This project demonstrates that transformers can learn algorithmic tasks through sequence prediction, despite not being explicitly designed for mathematical operations.

```mermaid
flowchart TD
    subgraph "Number Addition System"
        Config["get_config()"]
        Dataset["AdditionDataset"]
        GPTModel["GPT Model"]
        Trainer["Trainer"]
        Eval["eval_split()"]
        Callback["batch_end_callback()"]
    end
    
    subgraph "minGPT Core Components"
        CoreGPT["GPT"]
        CoreTrainer["Trainer"]
        CoreUtils["CfgNode"]
    end
    
    Config -->|"configures"| Dataset
    Config -->|"configures"| GPTModel
    Config -->|"configures"| Trainer
    
    Dataset -->|"provides data"| Trainer
    GPTModel -->|"is trained by"| Trainer
    Trainer -->|"periodically calls"| Eval
    Trainer -->|"uses"| Callback
    
    CoreGPT -.->|"instantiated as"| GPTModel
    CoreTrainer -.->|"instantiated as"| Trainer
    CoreUtils -.->|"used by"| Config
```

Sources: [projects/adder/adder.py:19-39](), [projects/adder/adder.py:137-143](), [projects/adder/adder.py:180-203]()

## Data Representation

### Addition Problem Encoding

The key innovation in this example is how addition problems are encoded into sequences that a GPT model can learn:

1. Two n-digit numbers are concatenated
2. The result (sum) is appended in **reverse order**
3. All non-digit characters (like '+' and '=') are omitted

For example, the addition problem "85 + 50 = 135" is encoded as "8550531", where:
- "85" represents the first number
- "50" represents the second number
- "531" represents the result "135" in reverse order

This reverse-order representation makes the addition algorithm easier for the model to learn, as it matches how humans perform addition (working from right to left).

```mermaid
flowchart LR
    subgraph "Addition Problem"
        A["Number A<br>85"]
        B["Number B<br>50"]
        C["Sum A+B<br>135"]
    end
    
    subgraph "Encoded Representation"
        StrA["85"]
        StrB["50"]
        StrC["531<br>(reversed)"]
        Combined["8550531"]
    end
    
    A -->|"encode"| StrA
    B -->|"encode"| StrB
    C -->|"encode & reverse"| StrC
    
    StrA --> Combined
    StrB --> Combined
    StrC --> Combined
```

Sources: [projects/adder/adder.py:43-66]()

### Training Data Preparation

During training, input sequences (x) and target sequences (y) are created:

1. x: All digits except the last one (e.g., "855053")
2. y: All digits except the first one (e.g., "550531")

A masking mechanism is used to only train on predicting the result digits:

```mermaid
flowchart LR
    subgraph "Training Data Generation"
        Combined["8550531"]
        X["Input x<br>855053"]
        Y["Target y<br>550531"]
        MaskedY["Masked y<br>-1-1-1-10"]
    end
    
    Combined -->|"all but last digit"| X
    Combined -->|"all but first digit"| Y
    Y -->|"mask first 2n-1 positions"| MaskedY
```

The mask is applied by setting the first `2*ndigit-1` positions of the target sequence to -1, which causes the loss function to ignore these positions. This ensures the model only learns to predict the sum, not to reproduce the input numbers.

Sources: [projects/adder/adder.py:97-119]()

## Dataset Implementation

The `AdditionDataset` class handles data generation and preprocessing:

```mermaid
classDiagram
    class AdditionDataset {
        +config
        +split (train/test)
        +ixes (problem indices)
        +get_default_config()
        +get_vocab_size()
        +get_block_size()
        +__len__()
        +__getitem__(idx)
    }
```

Key features of the dataset:
- Supports configurable n-digit addition (limited to n≤3 for memory efficiency)
- Automatically splits problems into train/test sets
- Returns properly formatted x/y pairs for training
- Provides vocabulary size (10 for digits 0-9) and block size information

Sources: [projects/adder/adder.py:43-119]()

## Configuration and Setup

The configuration for the Number Addition example includes:

| Configuration Category | Key Parameters |
|------------------------|---------------|
| System | seed, work_dir |
| Data | ndigit (number of digits) |
| Model | model_type ("gpt-nano") |
| Trainer | learning_rate (5e-4) |

The setup process follows these steps:
1. Create configuration
2. Construct train and test datasets
3. Configure and instantiate the GPT model
4. Create a Trainer instance
5. Set up evaluation and callback functions

Sources: [projects/adder/adder.py:19-39](), [projects/adder/adder.py:125-143]()

## Training and Evaluation

### Training Process

The training process uses the standard minGPT training loop with a custom callback:

```mermaid
flowchart TD
    Train["trainer.run()"]
    Callback["batch_end_callback()"]
    Eval["eval_split()"]
    SaveModel["Save model.pt"]
    
    Train -->|"every 10 iterations"| LogLoss["Log loss"]
    Train -->|"every 500 iterations"| Callback
    Callback --> Eval
    Eval -->|"if new top score"| SaveModel
```

The callback function:
- Logs training loss every 10 iterations
- Evaluates model performance every 500 iterations
- Saves the model when a new top score is achieved

Sources: [projects/adder/adder.py:180-207]()

### Evaluation Method

The evaluation process tests the model's ability to correctly perform addition:

```mermaid
sequenceDiagram
    participant Dataset as Test Dataset
    participant Model as GPT Model
    participant Evaluator as eval_split()
    
    Dataset->>Model: First 2n digits (input numbers)
    Model->>Model: Generate next n+1 digits (predicted sum)
    Evaluator->>Evaluator: Decode digits to integers
    Evaluator->>Evaluator: Calculate ground truth (a + b)
    Evaluator->>Evaluator: Compare prediction with ground truth
    Evaluator->>Evaluator: Calculate accuracy
```

The evaluation function:
1. Takes pairs of n-digit numbers from the dataset
2. Feeds only the input numbers to the model
3. Has the model generate the predicted sum
4. Converts the digit sequences to integers
5. Compares predicted sum with actual sum
6. Reports accuracy as percentage of correct predictions

Sources: [projects/adder/adder.py:145-177]()

## Testing and Performance Analysis

The evaluation prints examples of mistakes to provide insight into the model's learning:
```
GPT claims that 85 + 50 = 139 but gt is 135
```

This helps identify patterns in the model's errors and track learning progress.

After training, the model typically achieves high accuracy (often >90%) on the test set, demonstrating that transformers can learn mathematical operations.

Sources: [projects/adder/adder.py:168-173]()

## Key Insights

1. **Representation matters**: The reversed-digit representation of the sum makes the problem easier for the model to learn.

2. **Selective loss application**: Using masking (-1 values) to apply loss only on the output digits focuses training on the actual prediction task.

3. **Algorithmic learning**: The example demonstrates that transformer models can learn algorithmic procedures through sequence prediction.

4. **Discrete reasoning**: Shows that GPT models can operate on discrete mathematical objects, not just natural language.

The Number Addition example serves as an elegant demonstration of applying transformer models to structured tasks beyond traditional language modeling, highlighting the flexibility of the minGPT architecture.

Sources: [projects/adder/adder.py:1-3](), [projects/adder/adder.py:44-66]()

---

# Page: Character-level Language Model

# Character-level Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/chargpt/chargpt.py](projects/chargpt/chargpt.py)
- [projects/chargpt/readme.md](projects/chargpt/readme.md)

</details>



## Purpose and Scope

This document describes the character-level language model implementation in minGPT, as defined in `projects/chargpt/chargpt.py`. Unlike tokenized approaches that use words or subwords, this model works at the individual character level, predicting each next character based on preceding characters. This page covers the data processing, model architecture, training methodology, and text generation capabilities specific to the character-level implementation.

For information about other examples like number addition or sorting, see [Number Addition](#4.1) and [Sorting Demonstration](#4.3).

## System Overview

The character-level language model is one of the example projects in minGPT that demonstrates how to apply the core GPT architecture to character sequences. It provides a complete workflow from data processing to model training and text generation.

```mermaid
flowchart TD
    subgraph "Character-level LM System"
        InputText["Input Text File"] --> CharDataset["CharDataset"]
        CharDataset -->|"character sequences"| GPTModel["GPT Model"]
        GPTModel -->|"predicts next characters"| TextGeneration["Generated Text"]
        Config["Configuration"] -->|"configures"| CharDataset
        Config -->|"configures"| GPTModel
        Config -->|"configures"| TrainerObj["Trainer"]
        GPTModel <-->|"trained by"| TrainerObj
    end
    
    subgraph "minGPT Core Components"
        CoreGPT["mingpt/model.py: GPT"] 
        CoreTrainer["mingpt/trainer.py: Trainer"]
        CoreUtils["mingpt/utils.py: CfgNode"]
    end
    
    CoreGPT -->|"instantiated as"| GPTModel
    CoreTrainer -->|"instantiated as"| TrainerObj
    CoreUtils -->|"used by"| Config
```

Sources: [projects/chargpt/chargpt.py:12-14](), [projects/chargpt/chargpt.py:97-105]()

## CharDataset Implementation

The foundation of the character-level approach is the `CharDataset` class, which handles the processing of raw text into the format required for training the model.

```mermaid
classDiagram
    class CharDataset {
        +config: CfgNode
        +stoi: dict~char, int~
        +itos: dict~int, char~
        +vocab_size: int
        +data: string
        +get_default_config() static
        +get_vocab_size()
        +get_block_size()
        +__len__()
        +__getitem__(idx)
    }
    
    class Dataset {
        <<PyTorch>>
    }
    
    Dataset <|-- CharDataset
```

The `CharDataset` class:

1. Creates character-to-integer mappings:
   - `stoi`: String to integer mapping for encoding
   - `itos`: Integer to string mapping for decoding

2. Processes input text into training examples:
   - Each example is a block of `block_size` characters
   - Input (x): Sequence of character indices
   - Target (y): Same sequence shifted right by one position

3. Provides metadata for model configuration:
   - Vocabulary size (number of unique characters)
   - Block size (context length)

Sources: [projects/chargpt/chargpt.py:42-82]()

## Data Processing Flow

The character-level model processes text data differently than token-based models, operating on the raw character sequence.

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        RawText["Raw Text<br>'hello'"] --> CharMapping["Character Mapping<br>h→0, e→1, l→2, o→3"]
        CharMapping --> Chunking["Chunking<br>blocks of block_size+1"]
        Chunking --> TrainingPairs["Training Pairs<br>x: [h,e,l,l]<br>y: [e,l,l,o]"]
    end
    
    subgraph "Internal Representation"
        TrainingPairs --> InputTensor["Input Tensor<br>[0,1,2,2]"]
        TrainingPairs --> TargetTensor["Target Tensor<br>[1,2,2,3]"]
    end
    
    InputTensor --> Model["GPT Model"]
    TargetTensor --> Loss["Loss Function"]
    Model --> Loss
```

Sources: [projects/chargpt/chargpt.py:74-82]()

## Configuration System

The character-level language model uses a hierarchical configuration structure for managing all settings.

```mermaid
flowchart TD
    RootConfig["Root Config"] --> SystemConfig["System Config<br>seed: 3407<br>work_dir: './out/chargpt'"]
    RootConfig --> DataConfig["Data Config<br>block_size: 128"]
    RootConfig --> ModelConfig["Model Config<br>model_type: 'gpt-mini'<br>vocab_size: from dataset<br>block_size: from dataset"]
    RootConfig --> TrainerConfig["Trainer Config<br>learning_rate: 5e-4"]
```

Key configuration elements include:

| Component | Key Parameters | Description |
|-----------|----------------|-------------|
| System    | seed, work_dir | Controls randomization and output location |
| Data      | block_size     | Length of character sequences for training |
| Model     | model_type     | Pre-defined model size (gpt-mini) |
| Trainer   | learning_rate  | Controls optimization speed |

The configuration is initialized through `get_config()` and can be modified through command-line arguments.

Sources: [projects/chargpt/chargpt.py:18-38](), [projects/chargpt/chargpt.py:90-93]()

## Training Process

The training process integrates the dataset, model, and trainer components to learn character patterns from the input text.

```mermaid
sequenceDiagram
    participant Main as Main Script
    participant Dataset as CharDataset
    participant Model as GPT Model
    participant Trainer as Trainer
    
    Main->>Main: Load configuration
    Main->>Main: Load text from input.txt
    Main->>Dataset: Create dataset with text
    Main->>Model: Initialize with vocab_size and block_size
    Main->>Trainer: Create with model and dataset
    Main->>Trainer: Set callback for monitoring
    Main->>Trainer: Run training
    
    loop Each batch
        Trainer->>Model: Forward pass
        Trainer->>Model: Calculate loss
        Trainer->>Model: Backward pass & optimization
        Trainer->>Main: Execute callback
        
        alt Every 10 iterations
            Main->>Main: Log training statistics
        else Every 500 iterations
            Main->>Model: Generate sample text
            Main->>Main: Display generation
            Main->>Main: Save model checkpoint
        end
    end
```

The training script implements two types of monitoring:
1. **Basic logging**: Every 10 iterations, prints the iteration time and loss
2. **Text generation**: Every 500 iterations, generates a sample text using the current model state

Sources: [projects/chargpt/chargpt.py:86-133](), [projects/chargpt/chargpt.py:108-128]()

## Text Generation

After training, the model can generate new text character by character. The generation process starts with a context string and predicts subsequent characters.

```mermaid
flowchart TD
    Context["Context String<br>'O God, O God!'"] --> Encoding["Character Encoding<br>via stoi mapping"]
    Encoding --> InputTensor["Input Tensor"]
    InputTensor --> GPTModel["model.generate()<br>temperature=1.0<br>do_sample=True<br>top_k=10"]
    GPTModel --> GeneratedIndices["Generated Character Indices"]
    GeneratedIndices --> Decoding["Character Decoding<br>via itos mapping"]
    Decoding --> GeneratedText["Complete Generated Text"]
```

Key generation parameters:
- **temperature**: Controls randomness (higher = more random)
- **do_sample**: When True, samples from probability distribution
- **top_k**: Restricts sampling to top k most likely characters

Sources: [projects/chargpt/chargpt.py:118-122]()

## Using the Character-level Model

To use the character-level language model:

1. Create an `input.txt` file with your desired training text
2. Run the training script:
   ```bash
   python projects/chargpt/chargpt.py
   ```
3. Monitor the output for training progress and generated samples
4. Find the trained model at the specified work directory (default: './out/chargpt')

The script supports various text datasets as mentioned in the readme, with primary support for a user-provided `input.txt` file. Example datasets include:
- Tiny Shakespeare (1.1MB of text)
- Future support planned for text8 and enwik8 benchmarks

Sources: [projects/chargpt/readme.md:1-10](), [projects/chargpt/chargpt.py:96-97]()

## Example Output

During training, the model periodically generates text samples. Starting from the context "O God, O God!", it might generate text that mimics the style and patterns of the training data. The quality of the generated text improves as training progresses, gradually learning the statistical patterns of character sequences in the input text.

Sources: [projects/chargpt/chargpt.py:118-122]()

---

# Page: Sorting Demonstration

# Sorting Demonstration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.ipynb](demo.ipynb)

</details>



## Purpose and Overview

This document explains the `demo.ipynb` notebook, which demonstrates a simple application of minGPT: training a transformer to learn to sort sequences of numbers. This example showcases how a minimal GPT implementation can learn algorithmic tasks beyond natural language processing, using a small dataset and model configuration that can run quickly on consumer hardware.

The notebook serves as an entry point for understanding the basic workflow of configuring, training, and evaluating a minGPT model on a straightforward task.

Sources: [demo.ipynb:4-8]()

## System Architecture

The sorting demonstration consists of the following key components:

```mermaid
flowchart TD
    subgraph "Data Components"
        SortDataset["SortDataset Class"]
        TrainSet["Training Dataset"]
        TestSet["Test Dataset"]
    end
    
    subgraph "Model Components"
        GPTModel["GPT Model (nano)"]
        ModelConfig["Model Configuration"]
    end
    
    subgraph "Training Components"
        Trainer["Trainer Class"]
        TrainerConfig["Training Configuration"]
        Callback["Batch Callback"]
    end
    
    subgraph "Evaluation"
        EvalFn["eval_split Function"]
        ModelGen["Model.generate"]
    end
    
    SortDataset --> TrainSet
    SortDataset --> TestSet
    
    TrainSet --> Trainer
    ModelConfig --> GPTModel
    TrainerConfig --> Trainer
    GPTModel --> Trainer
    Callback --> Trainer
    
    Trainer --> GPTModel
    TestSet --> EvalFn
    GPTModel --> ModelGen
    ModelGen --> EvalFn
```

Sources: [demo.ipynb:11-170]()

## Dataset Implementation

The `SortDataset` class creates training and testing examples for the sorting task. Each example consists of:
- An input sequence: Random integers in the range [0, num_digits-1]
- An expected output sequence: The sorted version of the input

### Dataset Structure and Flow

```mermaid
flowchart LR
    subgraph "Dataset Creation"
        Input["Random Integer Sequence"]
        Split["Train/Test Split Decision"]
        Sorted["Sorted Sequence"]
        Concatenated["Concatenated Sequence"]
        ProcessedIO["Processed x/y Tensors"]
    end
    
    Input -->|"Generate random integers"| Split
    Split -->|"Hash-based split"| Sorted
    Sorted -->|"Sort input sequence"| Concatenated
    Concatenated -->|"Create offset sequences\nMask loss on input positions"| ProcessedIO
    
    subgraph "Example"
        direction TB
        i1["Input: [1,0,1,0,0,0]"]
        o1["Output: [0,0,0,0,1,1]"]
        c1["Concatenated: [1,0,1,0,0,0,0,0,0,0,1,1]"]
        xy["x: [1,0,1,0,0,0,0,0,0,0,1]\ny: [-1,-1,-1,-1,-1,0,0,0,0,1,1]"]
    end
    
    ProcessedIO -.-> xy
```

Key aspects of the dataset implementation:

1. **Data generation**: Random integer sequences are generated with configurable length and number range
2. **Train/Test split**: Uses a hash-based approach to consistently assign examples to either training or test sets
3. **Processing for transformer**: 
   - Concatenates input and sorted output sequences
   - Creates offset sequences for x (input) and y (target)
   - Masks the loss at positions corresponding to the input sequence with -1 values

The dataset is designed to train the model to predict the sorted sequence after reading the input sequence.

Sources: [demo.ipynb:30-89]()

### Key Dataset Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| length | 6 | Number of integers in each sequence |
| num_digits | 3 | Range of integers (0 to num_digits-1) |
| block_size | 2*length-1 | Size of the sequence fed to the transformer |

Sources: [demo.ipynb:41-57]()

## Model Configuration and Training

The demonstration uses a minimal "nano" GPT model, configured specifically for the sorting task.

### Model Setup

```mermaid
flowchart TD
    ModelConfig["GPT Configuration"]
    ModelInst["GPT Model Instance"]
    
    subgraph "Configuration Parameters"
        ModelType["model_type: 'gpt-nano'"]
        VocabSize["vocab_size: dataset.get_vocab_size()"]
        BlockSize["block_size: dataset.get_block_size()"]
    end
    
    ModelType --> ModelConfig
    VocabSize --> ModelConfig
    BlockSize --> ModelConfig
    ModelConfig --> ModelInst
```

The model uses the default "gpt-nano" configuration, which is a small version of the GPT architecture suitable for simple tasks and quick training on modest hardware.

Sources: [demo.ipynb:138-145]()

### Training Process

```mermaid
flowchart TD
    TrainerConfig["Trainer Configuration"]
    TrainerInst["Trainer Instance"]
    BatchCallback["Batch End Callback"]
    
    subgraph "Training Configuration"
        LR["learning_rate: 5e-4"]
        MaxIters["max_iters: 2000"]
        Workers["num_workers: 0"]
    end
    
    LR --> TrainerConfig
    MaxIters --> TrainerConfig
    Workers --> TrainerConfig
    
    TrainerConfig --> TrainerInst
    BatchCallback -->|"Monitor progress"| TrainerInst
    TrainerInst -->|"run()"| Training["Training Loop"]
```

The training process uses the `Trainer` class from minGPT with:
- A relatively high learning rate (5e-4) due to the small model size
- 2000 training iterations
- A callback to monitor progress every 100 iterations

Sources: [demo.ipynb:162-210]()

## Evaluation

After training, the model is evaluated on both the training and test datasets to verify its ability to correctly sort number sequences.

### Evaluation Process

```mermaid
sequenceDiagram
    participant Model as GPT Model
    participant Eval as eval_split Function
    participant Dataset as SortDataset
    
    Eval->>Dataset: Load batch of examples
    loop For each batch
        Dataset->>Eval: Return x (input) and y (solution)
        Eval->>Model: Generate with input sequence
        Model->>Eval: Return generated sequence
        Eval->>Eval: Compare generated with solution
    end
    Eval->>Eval: Calculate accuracy
```

The evaluation:
1. Takes batches of examples from either the training or test dataset
2. Isolates the input pattern from each example
3. Feeds the input to the model's `generate` method to produce a sorted sequence prediction
4. Compares the predicted sequence with the ground truth solution
5. Reports the percentage of correctly sorted sequences

Sources: [demo.ipynb:219-300]()

## Performance and Results

The notebook demonstrates that the trained model achieves 100% accuracy on both training and test sets, showing that it has fully learned the sorting algorithm for the given number range and sequence length.

The evaluation includes:
- Batch evaluation on training data (5000 examples)
- Batch evaluation on test data (5000 examples)
- A specific example demonstration

### Example Demonstration

```
Input sequence:   [0, 0, 2, 1, 0, 1]
Predicted sorted: [0, 0, 0, 1, 1, 2]
Ground truth:     [0, 0, 0, 1, 1, 2]
```

Sources: [demo.ipynb:277-300]()

## Integration with minGPT

The sorting demonstration integrates with the core minGPT framework, specifically using:

1. **Core Model**: Uses `mingpt.model.GPT` for the transformer architecture
2. **Training System**: Uses `mingpt.trainer.Trainer` for the training loop and optimization
3. **Utils**: Uses `mingpt.utils.set_seed` for reproducibility

```mermaid
flowchart TD
    subgraph "minGPT Core"
        Model["mingpt.model.GPT"]
        Trainer["mingpt.trainer.Trainer"]
        Utils["mingpt.utils"]
    end
    
    subgraph "Sorting Demo"
        SortDataset["SortDataset Class"]
        Config["Model/Trainer Configuration"]
        EvalLogic["Evaluation Logic"]
    end
    
    Model <-->|"Instantiate"| SortDataset
    Trainer <-->|"Train model"| SortDataset
    Utils <-->|"Set random seed"| SortDataset
    
    SortDataset -->|"Defines problem"| Config
    Config -->|"Configures"| Model
    Config -->|"Configures"| Trainer
    Model -->|"Generates predictions"| EvalLogic
```

Sources: [demo.ipynb:15-19](), [demo.ipynb:138-145](), [demo.ipynb:162-170]()

## Key Takeaways

1. **Simplicity**: The demonstration shows how a relatively small transformer model can learn algorithmic tasks with minimal code.
2. **Educational Value**: It provides a clear, self-contained example of the complete workflow from data preparation to evaluation.
3. **Performance**: The model achieves perfect accuracy on the sorting task after just 2000 training iterations.
4. **Efficiency**: The example is designed to run quickly on consumer hardware, making it accessible for educational purposes.

This demonstration serves as a practical introduction to using minGPT for tasks beyond traditional language modeling, highlighting the flexibility of the transformer architecture for learning algorithmic patterns.