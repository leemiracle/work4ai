<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [makemore.py](makemore.py)

</details>



This document provides a comprehensive overview of the makemore repository, which implements various character-level language models for generating text similar to a provided dataset.

## Purpose and Scope

Makemore is a flexible, educational tool designed to demonstrate the evolution of language model architectures - from simple bigram models to sophisticated transformers. It takes one text file as input (where each line represents a training example) and generates new, similar text. Common use cases include generating:
- Novel baby names based on existing ones
- Company name ideas
- English-like nonsense words

For specific details on installation and usage, see [Getting Started](#2).

Sources: [makemore.py:1-13](), [README.md:1-7]()

## System Architecture

The repository consists of a single Python file implementing multiple model architectures, along with data processing utilities and a training/generation pipeline.

```mermaid
flowchart TD
    A["Input Text File"] -->|"read"| B["Text Processing"]
    B -->|"create vocabulary"| C["CharDataset"]
    C -->|"split"| C1["Train Dataset"]
    C -->|"split"| C2["Test Dataset"]
    C1 -->|"InfiniteDataLoader"| D["Training Loop"]
    C2 -->|"DataLoader"| E["Evaluation"]
    D -->|"train"| F["Selected Model"]
    E -->|"evaluate"| F
    F -->|"save"| G["Model Checkpoint"]
    G -->|"load"| H["Sampling"]
    H -->|"generate"| I["Generated Text"]
```

Sources: [makemore.py:427-486](), [makemore.py:506-592](), [makemore.py:594-719]()

## Model Hierarchy

Makemore implements multiple language model architectures of increasing complexity, all inheriting from PyTorch's `nn.Module`:

```mermaid
classDiagram
    nn.Module <|-- Bigram
    nn.Module <|-- MLP
    nn.Module <|-- RNN
    nn.Module <|-- BoW
    nn.Module <|-- Transformer
    
    RNN *-- RNNCell
    RNN *-- GRUCell
    
    BoW *-- BoWBlock
    BoWBlock *-- CausalBoW
    
    Transformer *-- Block
    Block *-- CausalSelfAttention
    Block *-- "MLP(in Block)"
    
    class Bigram {
        +logits: Parameter
        +get_block_size()
        +forward(idx, targets)
    }
    
    class ModelConfig {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_embd: int
        +n_embd2: int
        +n_head: int
    }
    
    Bigram ..> ModelConfig
    MLP ..> ModelConfig
    RNN ..> ModelConfig
    BoW ..> ModelConfig
    Transformer ..> ModelConfig
```

Sources: [makemore.py:32-41](), [makemore.py:44-156](), [makemore.py:159-251](), [makemore.py:254-345](), [makemore.py:348-394](), [makemore.py:397-423]()

## Model Architectures

### 1. Bigram Model
The simplest model implementation, a lookup table of probabilities for the next character given the previous one.

### 2. Multi-Layer Perceptron (MLP)
Based on the Bengio et al. 2003 paper, uses a fixed context window and a feedforward neural network.

### 3. Recurrent Neural Networks (RNN and GRU)
Implements both vanilla RNN and Gated Recurrent Unit (GRU) variants that maintain a hidden state through sequences.

### 4. Bag of Words (BoW)
Processes preceding characters through a causal attention-like mechanism.

### 5. Transformer
A full transformer implementation similar to GPT-2, with multi-head self-attention and position embeddings.

For detailed information on each architecture, see [Model Architectures](#3).

Sources: [makemore.py:397-423](), [makemore.py:348-394](), [makemore.py:254-345](), [makemore.py:159-251](), [makemore.py:44-156](), [README.md:8-16]()

## Data Processing

```mermaid
flowchart LR
    A["Input Text File"] -->|"read_file"| B["Raw Text Data"]
    B -->|"splitlines()"| C["Individual Words"]
    C -->|"create_datasets()"| D["CharDataset"]
    D -->|"encode()"| E["Character-level Tokenization"]
    E -->|"split"| F["Train/Test Sets"]
```

Makemore processes input data by:
1. Reading from a text file, assuming one example per line
2. Creating a vocabulary of unique characters
3. Encoding characters as integers
4. Creating train/test splits
5. Handling special tokens for sequence beginnings and endings

The `CharDataset` class manages encoding and decoding between text and integer representations.

Sources: [makemore.py:506-572](), [makemore.py:545-592]()

## Training and Generation

### Training Process
Training occurs through a standard PyTorch training loop:
1. Load a batch of data from the `InfiniteDataLoader`
2. Forward pass through the selected model
3. Calculate loss using cross-entropy
4. Backward pass to compute gradients
5. Update parameters with AdamW optimizer
6. Periodically evaluate on test data and save improved models

### Text Generation
Generated text is created through an autoregressive sampling process:
1. Start with a special token sequence
2. Predict the next character probability distribution 
3. Sample from this distribution (or take the most likely token)
4. Append to the sequence and repeat until completion

The `generate()` function implements this process with temperature controls and top-k sampling options.

Sources: [makemore.py:427-458](), [makemore.py:459-486](), [makemore.py:487-501](), [makemore.py:660-719]()

## Command-Line Interface

```mermaid
sequenceDiagram
    participant User
    participant "makemore.py"
    participant Model
    participant FileSystem
    
    User->>+"makemore.py": "python makemore.py --input-file names.txt --work-dir output"
    "makemore.py"->>+FileSystem: "Read input file"
    FileSystem-->>-"makemore.py": "Return text data"
    "makemore.py"->>+"makemore.py": "Create datasets"
    "makemore.py"->>+Model: "Initialize model"
    
    loop Training
        "makemore.py"->>Model: "Forward pass"
        Model-->>-"makemore.py": "Return logits and loss"
        "makemore.py"->>Model: "Backward pass"
        "makemore.py"->>FileSystem: "Save checkpoint"
        "makemore.py"->>User: "Print progress/samples"
    end
    
    User->>+"makemore.py": "python makemore.py --sample-only"
    "makemore.py"->>+FileSystem: "Load model checkpoint"
    FileSystem-->>-"makemore.py": "Return model parameters"
    "makemore.py"->>+Model: "Generate samples"
    Model-->>-"makemore.py": "Return generated text"
    "makemore.py"->>-User: "Display samples"
```

Makemore is operated through command-line arguments, with main options for:
- Specifying input data and output directory
- Selecting model architecture
- Configuring model parameters
- Setting training parameters
- Controlling text generation behavior

See [Command-Line Interface](#7) for a comprehensive list of all available options.

Sources: [makemore.py:594-621](), [README.md:18-76]()

## Performance and Examples

The default configuration is a compact transformer with ~200K parameters, which can run on basic hardware while still producing creative outputs.

Example output (unique generated names):
```
dontell
khylum
camatena
aeriline
najlah
```

For larger models and more advanced configurations, see [Training Process](#5).

Sources: [README.md:38-75]()

---

