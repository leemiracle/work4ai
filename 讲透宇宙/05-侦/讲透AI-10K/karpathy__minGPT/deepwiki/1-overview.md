<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/minGPT · page 1 Overview · fetched 2026-11-19 -->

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

