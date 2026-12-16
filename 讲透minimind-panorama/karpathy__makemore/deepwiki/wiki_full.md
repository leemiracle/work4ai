# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [makemore.py](makemore.py)
- [names.txt](names.txt)

</details>



This guide walks you through installing makemore and using it to train character-level language models and generate text. For detailed information about the specific model architectures available, see [Model Architectures](#3).

## Installation and Requirements

makemore is designed to be lightweight with minimal dependencies. The only requirement is PyTorch.

```bash
pip install torch
```

No installation is required for makemore itself; simply clone the repository:

```bash
git clone https://github.com/karpathy/makemore
cd makemore
```

Sources: [README.md:6]()

## Basic Usage

The basic workflow of makemore consists of:
1. Providing an input text file (with one example per line)
2. Training a language model
3. Generating new examples

```mermaid
flowchart LR
    A["Input File\n(one example per line)"] --> B["makemore.py"]
    B --> C["Training Loop"]
    C --> D["Saved Model"]
    D --> E["Generated Examples"]
    C -.-> F["Training Progress\n& Samples"]
```

Sources: [makemore.py:2-4](), [README.md:18-38]()

### Quick Start Example

To train a model using the included `names.txt` dataset (containing 32K common names):

```bash
python makemore.py -i names.txt -o names
```

This will:
- Train a Transformer model (default)
- Save outputs, logs, and model checkpoints to the `names` directory
- Print sample generations periodically during training

To generate samples from a previously trained model:

```bash
python makemore.py -i names.txt -o names --sample-only
```

Sources: [README.md:34-42](), [makemore.py:597-602]()

## Command-Line Arguments

makemore offers numerous configuration options through command-line arguments. Here are the key parameters:

### System and I/O Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--input-file`, `-i` | `names.txt` | Input file with examples (one per line) |
| `--work-dir`, `-o` | `out` | Output working directory for logs and models |
| `--resume` | False | Resume optimization from existing model |
| `--sample-only` | False | Only generate samples from trained model |
| `--num-workers`, `-n` | 4 | Number of data workers for training/testing |
| `--max-steps` | -1 | Maximum number of training steps (-1 for infinite) |
| `--device` | `cpu` | Compute device (e.g., cpu, cuda, cuda:2, mps) |
| `--seed` | 3407 | Random seed for reproducibility |

### Model Configuration Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--type` | `transformer` | Model architecture (bigram, mlp, rnn, gru, bow, transformer) |
| `--n-layer` | 4 | Number of layers |
| `--n-head` | 4 | Number of attention heads (for transformer) |
| `--n-embd` | 64 | Embedding dimension |
| `--n-embd2` | 64 | Secondary embedding dimension |

### Training Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--batch-size`, `-b` | 32 | Batch size for training |
| `--learning-rate`, `-l` | 5e-4 | Learning rate |
| `--weight-decay`, `-w` | 0.01 | Weight decay for regularization |

### Sampling Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--top-k` | -1 | Top-k sampling parameter (-1 for no top-k) |

Sources: [makemore.py:597-618]()

## Input Data Format

makemore expects a simple text file format where **each line contains one complete example**. For instance, the included `names.txt` looks like:

```
emma
olivia
ava
isabella
sophia
...
```

### Data Processing Flow

```mermaid
flowchart TD
    A["Input Text File"] -->|"create_datasets()"| B["Character Encoding"]
    B -->|"Build vocabulary"| C["CharDataset Creation"]
    C -->|"Split data (90/10)"| D["Train Dataset"]
    C -->|"Split data (90/10)"| E["Test Dataset"]
    D --> F["InfiniteDataLoader"]
    E --> G["Regular DataLoader"]
    F --> H["Training Loop"]
    G --> I["Evaluation"]
```

When processing input data, makemore:
1. Reads the text file
2. Creates a vocabulary of all unique characters
3. Converts characters to integer indices
4. Splits the data into training (90%) and test (10%) sets
5. Wraps the data in dataset objects for training and evaluation

Sources: [makemore.py:506-572](), [makemore.py:628-632]()

## Model Selection and Initialization

makemore supports multiple model architectures of increasing complexity. The default is a Transformer, but you can specify a different model using the `--type` argument.

```mermaid
classDiagram
    ModelConfig <-- Bigram: configures
    ModelConfig <-- MLP: configures
    ModelConfig <-- RNN: configures
    ModelConfig <-- BoW: configures
    ModelConfig <-- Transformer: configures
    
    class ModelConfig {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_embd: int
        +n_embd2: int
        +n_head: int
    }
    
    class Bigram {
        +Simple lookup table
        +get_block_size()
        +forward()
    }
    
    class MLP {
        +Multi-layer perceptron
        +get_block_size()
        +forward()
    }
    
    class RNN {
        +Recurrent neural network
        +get_block_size()
        +forward()
    }
    
    class BoW {
        +Bag of words model
        +get_block_size()
        +forward()
    }
    
    class Transformer {
        +Transformer architecture
        +get_block_size()
        +forward()
    }
```

Available models, from simplest to most complex:

1. **Bigram**: Simple lookup table of character pairs
2. **MLP**: Multi-layer perceptron following Bengio et al. 2003
3. **RNN/GRU**: Recurrent neural networks
4. **BoW**: Bag of words model
5. **Transformer**: Modern transformer architecture (default)

Example of selecting a specific model:

```bash
python makemore.py -i names.txt -o names --type gru
```

Sources: [makemore.py:31-41](), [makemore.py:635-651]()

## Training Process

When you run makemore without the `--sample-only` flag, training begins automatically. The training loop:

1. Loads batches of data
2. Performs forward and backward passes
3. Updates model parameters
4. Periodically evaluates the model on test data
5. Saves the best model (lowest test loss)
6. Generates samples to show progress

```mermaid
sequenceDiagram
    participant User
    participant makemore
    participant Model
    participant Filesystem
    
    User->>makemore: python makemore.py -i names.txt -o names
    makemore->>Filesystem: Read input file
    makemore->>makemore: create_datasets()
    makemore->>Model: Initialize model
    
    loop Training Loop
        makemore->>Model: Forward pass (model(X, Y))
        Model-->>makemore: Return logits and loss
        makemore->>Model: Backward pass (loss.backward())
        makemore->>Model: Update parameters (optimizer.step())
        
        alt Every 500 steps
            makemore->>Model: Evaluate on test set
            makemore->>Filesystem: Save best model
        end
        
        alt Every 200 steps
            makemore->>Model: Generate samples
            makemore->>User: Display samples
        end
    end
```

Training progress is displayed in the terminal and also logged to TensorBoard in the specified working directory.

Sources: [makemore.py:670-718](), [makemore.py:488-501]()

## Generating Samples

### During Training

During training, samples are automatically generated every 200 steps and displayed in the terminal.

### From a Saved Model

To generate samples from a previously trained model:

```bash
python makemore.py -i names.txt -o names --sample-only
```

This will:
1. Load the model from the specified working directory
2. Generate 50 samples
3. Display them categorized as "in train" (seen during training), "in test" (in test set), or "new" (novel generations)

### Controlling Generation

The sampling process can be controlled with these parameters:

- `--top-k`: Limits sampling to the top K most probable next characters (-1 for no limit)

Sources: [makemore.py:427-457](), [makemore.py:459-485](), [makemore.py:603](), [makemore.py:607-608]()

## Understanding Output and Saving

All outputs are saved to the working directory specified with `-o`:

- **Model checkpoint**: Saved as `model.pt` when test loss improves
- **TensorBoard logs**: Training and test loss metrics
- **Generated samples**: Displayed in terminal during training and when using `--sample-only`

To analyze the training progress, you can use TensorBoard:

```bash
tensorboard --logdir=names
```

Sources: [makemore.py:625-626](), [makemore.py:700-709]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [makemore.py](makemore.py)

</details>



This document provides a technical overview of the various language model architectures implemented in the makemore repository. It covers the structure, implementation details, and key characteristics of each model class. For information about data processing, see [Data Processing](#4), and for details on the training process, see [Training Process](#5).

## Model Configuration

All models in makemore use a common configuration class called `ModelConfig` that centralizes hyperparameter settings. This class defines parameters that control model dimensions, depth, and other architectural features.

```mermaid
classDiagram
    class ModelConfig {
        +int block_size
        +int vocab_size
        +int n_layer
        +int n_embd
        +int n_embd2
        +int n_head
    }
    ModelConfig --> Bigram
    ModelConfig --> MLP
    ModelConfig --> RNN
    ModelConfig --> BoW
    ModelConfig --> Transformer
```

**Key configuration parameters:**
- `block_size`: Maximum length of input sequences
- `vocab_size`: Size of the vocabulary (number of unique characters + special tokens)
- `n_layer`: Number of layers (for Transformer and other deep models)
- `n_embd`: Primary embedding dimension
- `n_embd2`: Secondary embedding dimension used in some models
- `n_head`: Number of attention heads (for Transformer)

Sources: [makemore.py:32-40]()

## Model Hierarchy

Makemore implements a progression of increasingly sophisticated neural language models, from simple bigram models to complex Transformer architectures. All models inherit from PyTorch's `nn.Module` base class.

```mermaid
classDiagram
    nn.Module <|-- Bigram
    nn.Module <|-- MLP
    nn.Module <|-- RNN
    nn.Module <|-- BoW
    nn.Module <|-- Transformer
    
    class Bigram {
        +nn.Parameter logits
        +forward(idx, targets)
    }
    
    class MLP {
        +nn.Embedding wte
        +nn.Sequential mlp
        +forward(idx, targets)
    }
    
    class RNN {
        +nn.Parameter start
        +nn.Embedding wte
        +RNNCell/GRUCell cell
        +nn.Linear lm_head
        +forward(idx, targets)
    }
    
    class BoW {
        +nn.Embedding wte
        +nn.Embedding wpe
        +BoWBlock context_block
        +nn.Linear lm_head
        +forward(idx, targets)
    }
    
    class Transformer {
        +nn.ModuleDict transformer
        +nn.Linear lm_head
        +forward(idx, targets)
    }
```

Sources: [makemore.py:399-423](), [makemore.py:350-394](), [makemore.py:303-345](), [makemore.py:206-251](), [makemore.py:114-156]()

## Bigram Model

The Bigram model is the simplest architecture in makemore, implementing a bigram language model where each character's probability depends only on the previous character.

### Implementation

The Bigram model consists of a single learnable parameter matrix (`logits`) of shape `[vocab_size, vocab_size]` that directly stores the log probabilities of transitioning from one character to another.

```mermaid
graph TD
    subgraph "Bigram Model Architecture"
        A["Previous Character"] --> B["Lookup in logits matrix"]
        B --> C["Next Character Probability Distribution"]
    end
```

Key features:
- Extremely simple architecture with a single parameter matrix
- No hidden representations or embeddings
- Block size of 1 (only considers the immediately preceding character)
- No gradient-based training needed (could be trained by counting occurrences)

Sources: [makemore.py:399-423]()

## MLP Model

The MLP (Multi-Layer Perceptron) model follows the architecture described in Bengio et al. 2003 and represents an early neural language model approach.

### Implementation

The MLP model encodes a fixed window of previous characters using embeddings, concatenates these vectors, and feeds them through a multi-layer perceptron to predict the next character.

```mermaid
graph TD
    A["Input Characters"] --> B["Token Embeddings"]
    B --> C["Concatenate Embeddings"]
    C --> D["MLP Layers"]
    D --> E["Output Logits"]
    
    subgraph "MLP Architecture Details"
        D1["Linear Layer"] --> D2["Tanh Activation"]
        D2 --> D3["Linear Layer"]
    end
```

Key features:
- Fixed context window of size `block_size`
- Special `<BLANK>` token for padding at the beginning of sequences
- Two-layer neural network with tanh activation
- Concatenation of all embeddings in the context window

Sources: [makemore.py:350-394]()

## RNN and GRU Models

The RNN module implements both vanilla Recurrent Neural Networks and Gated Recurrent Units (GRUs), providing sequential processing of input data.

### Implementation

Both RNN and GRU models maintain a hidden state that gets updated at each time step, allowing them to capture dependencies across arbitrary distances.

```mermaid
graph TD
    A["Input Sequence"] --> B["Token Embeddings"]
    B --> C["Initial Hidden State"]
    
    subgraph "Recurrent Processing"
        C --> D["RNN/GRU Cell"]
        D --> E["Updated Hidden State"]
        E --> D
    end
    
    E --> F["Linear Layer"]
    F --> G["Output Logits"]
    
    subgraph "Cell Types"
        R["RNNCell: Simple tanh recurrence"]
        G["GRUCell: Gates control information flow"]
    end
```

Differences between cell types:
- **RNNCell**: Simple recurrence using a tanh activation function
- **GRUCell**: More complex recurrence with reset and update gates that help mitigate the vanishing gradient problem

The RNN class is initialized with a cell type parameter that determines whether to use a simple RNN cell or a GRU cell.

Sources: [makemore.py:254-345]()

## BoW Model

The BoW (Bag of Words) model implements a causal bag of words approach, averaging previous token embeddings to predict the next token.

### Implementation

The BoW model uses a causal attention mechanism to compute weighted averages of previous token embeddings, similar to a simplified self-attention mechanism in Transformers.

```mermaid
graph TD
    A["Input Sequence"] --> B["Token Embeddings"]
    A --> C["Position Embeddings"]
    B --> D["Combined Embeddings"]
    C --> D
    
    subgraph "Causal BoW Processing"
        D --> E["CausalBoW Attention"]
        E --> F["Context Representation"]
        F --> G["Feed-forward Layer"]
    end
    
    G --> H["Output Logits"]
```

Key components:
- **CausalBoW**: Computes attention weights ensuring only previous tokens influence predictions
- **BoWBlock**: Combines causal attention with a feed-forward network
- Uses both token and position embeddings similar to Transformer models

Sources: [makemore.py:161-251]()

## Transformer Model

The Transformer model implements the architecture from the "Attention is All You Need" paper and is the most sophisticated model in the makemore codebase. It follows the same design as GPT (Generative Pre-trained Transformer).

### Implementation

The Transformer model consists of stacked self-attention layers with feed-forward neural networks, using position embeddings to capture sequence order.

```mermaid
graph TD
    A["Input Sequence"] --> B["Token Embeddings"]
    A --> C["Position Embeddings"]
    B --> D["Add"]
    C --> D
    
    subgraph "Transformer Blocks (n_layer)"
        D --> E["Layer Normalization"]
        E --> F["Causal Self-Attention"]
        F --> G["Add & Norm"]
        G --> H["Feed-forward Network"]
        H --> I["Add & Norm"]
    end
    
    I --> J["Layer Normalization"]
    J --> K["Linear Head"]
    K --> L["Output Logits"]
```

Key components:
- **CausalSelfAttention**: Multi-head self-attention with causal masking
- **Block**: A Transformer block containing attention and feed-forward modules
- **LayerNorm**: Layer normalization for stable training
- Uses residual connections throughout the network

Transformer block internals:
- Pre-normalization architecture with LayerNorm before each sub-module
- Multi-head attention splits queries, keys, and values into multiple heads
- Feed-forward network with GELU activation

Sources: [makemore.py:43-156]()

## Model Selection and Usage

Models can be selected using the `--type` command-line argument. Each model has different characteristics and is suitable for different applications.

| Model Type | Command Argument | Best For | Complexity |
|------------|------------------|----------|------------|
| Bigram     | `--type bigram`  | Baseline/educational | Very Low |
| MLP        | `--type mlp`     | Short-range dependencies | Low |
| RNN        | `--type rnn`     | Sequential data, medium context | Medium |
| GRU        | `--type gru`     | Sequential data, longer context | Medium-High |
| BoW        | `--type bow`     | Capturing word-level patterns | Medium |
| Transformer| `--type transformer` | Long-range dependencies | High |

The model instantiation happens in the main code section:

```python
if args.type == 'transformer':
    model = Transformer(config)
elif args.type == 'bigram':
    model = Bigram(config)
# and so on for other model types
```

Sources: [makemore.py:638-651]()

## Performance Characteristics

The different model architectures have varying capacity, computational requirements, and ability to capture contextual information:

| Model Type | Parameters (typical) | Context Length | Training Speed | Generation Speed |
|------------|----------------------|----------------|----------------|------------------|
| Bigram     | vocab_size²          | 1              | Very Fast      | Very Fast        |
| MLP        | ~10-50K              | Fixed window   | Fast           | Fast             |
| RNN/GRU    | ~10-100K             | Unlimited      | Medium         | Medium           |
| BoW        | ~50-200K             | block_size     | Medium         | Medium           |
| Transformer| ~100K-1M+            | block_size     | Slower         | Medium           |

Each architecture represents a point in the trade-off space between modeling capacity, computational efficiency, and ease of optimization.

Sources: [makemore.py:399-423](), [makemore.py:350-394](), [makemore.py:303-345](), [makemore.py:206-251](), [makemore.py:114-156]()

---

# Page: Bigram Model

# Bigram Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



The Bigram Model is the simplest language model implemented in makemore. It predicts the next character based solely on the previous character by learning transition probabilities between characters.

For more advanced language models that can capture longer contextual dependencies, see the [MLP Model](#3.2), [RNN and GRU Models](#3.3), [BoW Model](#3.4), and [Transformer Model](#3.5).

## Conceptual Overview

A bigram model is a statistical language model that operates on the principle that the probability of a character depends only on the immediately preceding character. This is a first-order Markov model where each state (character) transition depends only on the current state, not on the sequence of states that preceded it.

### Bigram Model Structure

```mermaid
graph LR
    A["Input Character Index (i)"] --> B["Lookup in Logits Matrix<br/>self.logits[i]"]
    B --> C["Output Logits for Next Character<br/>self.logits[i, :]"]
    C --> D["Apply Softmax<br/>F.softmax(logits, dim=-1)"]
    D --> E["Probabilities for Next Character<br/>P(next character | current character = i)"]
```

Sources: [makemore.py:399-423]()

## Implementation Details

The Bigram model is implemented as the `Bigram` class in makemore.py. It inherits from PyTorch's `nn.Module` and consists primarily of a single parameter matrix.

```
class Bigram(nn.Module):
    """
    Bigram Language Model 'neural net', simply a lookup table of logits for the
    next character given a previous character.
    """

    def __init__(self, config):
        super().__init__()
        n = config.vocab_size
        self.logits = nn.Parameter(torch.zeros((n, n)))
```

Key components of the implementation:

1. **Parameter Matrix**: A single learnable parameter matrix called `logits` of size `vocab_size × vocab_size`. Each row `i` corresponds to a previous character, and each element `logits[i, j]` represents the unnormalized probability (logit) of character `j` following character `i`.

2. **Forward Method**: Takes input indices `idx` and optional target indices, and returns logits for the next character along with the optional loss.

```
def forward(self, idx, targets=None):
    # 'forward pass', lol
    logits = self.logits[idx]

    # if we are given some desired targets also calculate the loss
    loss = None
    if targets is not None:
        loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1), ignore_index=-1)

    return logits, loss
```

3. **Block Size**: The model returns a block size of 1, indicating it only needs one previous character to make predictions.

```
def get_block_size(self):
    return 1  # this model only needs one previous character to predict the next
```

Sources: [makemore.py:399-423]()

## Bigram Matrix Visualization

```mermaid
graph TB
    subgraph "Bigram Model: self.logits Matrix"
        A["Rows: Previous Character<br/>Columns: Next Character<br/>Values: Logits (Unnormalized Probabilities)"]
    end
    
    subgraph "Generation Example"
        B["1. Start with Character 'a'"]
        B --> C["2. Look Up Row for 'a' in Logits Matrix"]
        C --> D["3. Apply Softmax to Get Probabilities:<br/>P('a' → 'b') = 0.2<br/>P('a' → 'c') = 0.3<br/>P('a' → 'd') = 0.5"]
        D --> E["4. Sample Next Character: 'd'"]
        E --> F["5. Current Sequence: 'ad'"]
        F --> G["6. Look Up Row for 'd' in Logits Matrix"]
        G --> H["7. Apply Softmax to Get Probabilities:<br/>P('d' → 'a') = 0.1<br/>P('d' → 'e') = 0.6<br/>P('d' → 'z') = 0.3"]
        H --> I["8. Sample Next Character: 'e'"]
        I --> J["9. Current Sequence: 'ade'"]
    end
```

Sources: [makemore.py:399-423](), [makemore.py:428-457]()

## Training Process

The Bigram model uses the same training loop as other models in makemore. During training, the model learns the transition probabilities between characters in the training data:

1. Character sequences are encoded as integer indices using the `CharDataset` class.
2. The model processes input-target pairs where each input is a character and each target is the next character.
3. The `forward` method calculates logits and loss using cross-entropy.
4. Gradients are computed and the optimizer updates the `logits` matrix.

The training loop can be found at [makemore.py:670-718]() and is invoked when running makemore with the `--type bigram` argument.

Sources: [makemore.py:670-718](), [makemore.py:506-572]()

## Text Generation

Text generation with the Bigram model follows a simple process implemented in the `generate` function [makemore.py:428-457]().

### Generation Process

```mermaid
graph TB
    A["Start with Seed Index (e.g., Start Token)"] --> B["Forward Pass Through Bigram Model<br/>logits, _ = model(idx_cond)"]
    B --> C["Apply Temperature and Top-K Filtering<br/>logits = logits / temperature"]
    C --> D["Convert to Probabilities<br/>probs = F.softmax(logits, dim=-1)"]
    D --> E["Sample Next Character<br/>idx_next = torch.multinomial(probs, num_samples=1)"]
    E --> F["Append to Generated Sequence<br/>idx = torch.cat((idx, idx_next), dim=1)"]
    F --> G{"Max Tokens Reached?"}
    G -->|"No"| B
    G -->|"Yes"| H["Return Generated Sequence"]
```

The key parameters affecting generation are:

- **Temperature**: Controls randomness in sampling. Higher values (e.g., 1.0) produce more diverse output, while lower values produce more deterministic output.
- **Top-K**: Optional parameter to restrict sampling to only the top-k most likely next characters.
- **do_sample**: Boolean indicating whether to sample according to probabilities or take the most likely character.

Sources: [makemore.py:428-457](), [makemore.py:459-485]()

## Model Comparison

The Bigram model is the simplest model in makemore's hierarchy. Here's how it compares to the other models:

```mermaid
graph TB
    A["Models in makemore (Increasing Complexity)"] --> B["Bigram<br/>Context Length: 1<br/>Parameters: vocab_size²"]
    A --> C["MLP<br/>Context Length: block_size<br/>Parameters: O(block_size * vocab_size * n_embd)"]
    A --> D["RNN/GRU<br/>Context Length: Unlimited<br/>Parameters: O(n_embd * n_embd2)"]
    A --> E["BoW<br/>Context Length: block_size<br/>Parameters: O(vocab_size * n_embd)"]
    A --> F["Transformer<br/>Context Length: block_size<br/>Parameters: O(n_layer * n_head * n_embd²)"]
```

| Model | Context Length | Parameter Count | Parameter Sharing |
|-------|---------------|----------------|-------------------|
| Bigram | 1 | vocab_size² | None |
| MLP | block_size | O(block_size * vocab_size * n_embd) | Limited |
| RNN/GRU | Unlimited | O(n_embd * n_embd2) | Extensive |
| BoW | block_size | O(vocab_size * n_embd) | Limited |
| Transformer | block_size | O(n_layer * n_head * n_embd²) | Extensive |

Sources: [makemore.py:399-423](), [makemore.py:350-394](), [makemore.py:304-345](), [makemore.py:206-251](), [makemore.py:114-156]()

## Strengths and Limitations

### Strengths
- **Simplicity**: Easy to understand, implement, and debug
- **Efficiency**: Fast to train with minimal computational requirements
- **Baseline Performance**: Provides a good baseline for comparing more complex models
- **Minimal Parameters**: Number of parameters scales as O(vocab_size²)

### Limitations
- **Limited Context**: Only considers the immediately preceding character, making it unable to capture patterns that span multiple characters
- **No Parameter Sharing**: Each transition probability is learned independently
- **Poor Generalization**: May not generalize well to character combinations not seen during training
- **Simple Patterns Only**: Cannot capture linguistic structures that span multiple characters

For tasks requiring more sophisticated language modeling capabilities, consider using the more advanced models available in makemore.

Sources: [makemore.py:399-423]()

---

# Page: MLP Model

# MLP Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the Multi-Layer Perceptron (MLP) language model implementation in makemore. The MLP model serves as a stepping stone between the simple Bigram model (see [Bigram Model](#3.1)) and more complex architectures like RNNs and Transformers. It processes a fixed-size context window of previous tokens to predict the next token in a sequence.

Sources: [makemore.py:350-394]()

## Overview

The MLP model implements a neural language model as described in the seminal paper by Bengio et al. (2003). It represents an early neural approach to language modeling that significantly outperformed traditional n-gram methods. Unlike the simple Bigram model, the MLP model:

1. Learns distributed representations (embeddings) for tokens
2. Considers a context of multiple previous tokens
3. Uses a neural network to model complex relationships between inputs and outputs

Sources: [makemore.py:350-357]()

## Architecture

```mermaid
flowchart TD
    subgraph "MLP_Model"
        input["Input Tokens<br>(b, t)"] --> embed["Token Embeddings<br>wte"]
        embed --> roll["Roll Tokens<br>for Context Window"]
        roll --> concat["Concatenate Embeddings<br>(b, t, n_embd * block_size)"]
        concat --> hidden["Hidden Layer<br>Linear + Tanh<br>(n_embd2)"]
        hidden --> output["Output Layer<br>Linear<br>(vocab_size)"]
        output --> logits["Logits<br>(b, t, vocab_size)"]
    end
```

The MLP model architecture consists of:

1. An embedding layer for token representations
2. A mechanism to gather embeddings for the previous `block_size` tokens 
3. A simple feed-forward neural network with one hidden layer and tanh activation
4. An output layer that produces logits for next token prediction

Sources: [makemore.py:350-394](), [makemore.py:366-370]()

## Implementation Details

### Class Definition

The MLP model is implemented as a class that inherits from PyTorch's `nn.Module`. It takes a configuration object that specifies parameters like vocabulary size, embedding dimensions, and block size.

```mermaid
classDiagram
    class MLP {
        -block_size: int
        -vocab_size: int
        -wte: nn.Embedding
        -mlp: nn.Sequential
        +get_block_size()
        +forward(idx, targets)
    }
    MLP --|> nn.Module
    MLP -- ModelConfig
    class ModelConfig {
        +block_size: int
        +vocab_size: int
        +n_embd: int
        +n_embd2: int
    }
```

Sources: [makemore.py:350-351](), [makemore.py:359-370]()

### Key Components

1. **Token Embedding Table**: 
   - Implemented as `self.wte = nn.Embedding(config.vocab_size + 1, config.n_embd)`
   - The +1 in vocabulary size accommodates a special `<BLANK>` token used for positions before the beginning of the sequence

2. **MLP Neural Network**:
   - Sequential model with two linear layers and a tanh activation
   - First layer: `nn.Linear(self.block_size * config.n_embd, config.n_embd2)`
   - Activation: `nn.Tanh()`
   - Output layer: `nn.Linear(config.n_embd2, self.vocab_size)`

Sources: [makemore.py:363-370]()

### Forward Pass

The forward pass processes input token indices to produce next-token predictions:

```mermaid
sequenceDiagram
    participant Input as "Input Tokens (idx)"
    participant Embed as "Embedding Layer (wte)"
    participant Roll as "Token Rolling"
    participant MLP as "MLP Layers"
    participant Output as "Logits & Loss"
    
    Input->>Embed: Get embeddings for tokens
    loop For each position in block_size
        Embed->>Roll: Roll tokens to shift context
        Roll->>Roll: Replace first token with <BLANK>
        Roll->>Embed: Get embeddings for shifted tokens
    end
    Embed->>MLP: Concatenate all embeddings
    MLP->>Output: Compute logits
    Note over Output: Calculate loss if targets provided
```

During the forward pass:
1. For each position in the `block_size` context window:
   - The embedding for current tokens is retrieved
   - The tokens are rolled (shifted) to the right
   - The first token is replaced with a special `<BLANK>` token
   - This process creates a contextual window of the previous tokens
2. All embeddings are concatenated along the embedding dimension
3. The concatenated vector is passed through the MLP
4. Logits for next token prediction are computed
5. If targets are provided, cross-entropy loss is calculated

Sources: [makemore.py:376-393]()

## Data Flow

```mermaid
flowchart LR
    data[["Input Text"]] --> chars["Character Encoding"]
    chars --> tok["Token Indices<br>(b, t)"]
    
    subgraph "MLP_Model_Processing"
        tok --> ctx["Context Window<br>Previous block_size Tokens"]
        ctx --> emb["Token Embeddings<br>(b, t, n_embd)"]
        emb --> cat["Concatenated Embeddings<br>(b, t, block_size*n_embd)"]
        cat --> hid["Hidden Layer<br>(b, t, n_embd2)"]
        hid --> out["Output Layer<br>(b, t, vocab_size)"]
    end
    
    out --> pred["Next Token Prediction"]
    pred --> gen["Generated Text"]
```

Sources: [makemore.py:376-384](), [makemore.py:386-387]()

## Context Handling

A unique aspect of the MLP model implementation is how it handles the context window:

1. Instead of using explicit position embeddings, it implements a token rolling mechanism
2. For each token in the context, it:
   - Gets embeddings for the current token positions
   - Rolls (shifts) the token indices
   - Replaces the first token with a special `<BLANK>` token (vocab_size)
3. This allows the model to "see" the previous `block_size` tokens at each position

This approach differs from other models in the codebase, which use more sophisticated context mechanisms.

Sources: [makemore.py:377-383]()

## Comparison with Other Models

```mermaid
flowchart TD
    subgraph "Model_Complexity"
        direction LR
        bigram["Bigram<br>Lookup Table"] --> mlp["MLP<br>Feed-forward NN"]
        mlp --> rnn["RNN/GRU<br>Recurrent NN"]
        rnn --> bow["BoW<br>Attention-like"]
        bow --> transformer["Transformer<br>Self-attention"]
    end

    subgraph "Context_Handling"
        direction LR
        b_ctx["1 Token<br>No Memory"] --> m_ctx["Fixed Window<br>No Memory"]
        m_ctx --> r_ctx["Variable Window<br>Hidden State Memory"]
        r_ctx --> bw_ctx["Causal BoW<br>Weighted Average"]
        bw_ctx --> t_ctx["Self-attention<br>Position-aware"]
    end
```

The MLP model represents a fundamental advancement over the Bigram model by:
1. Learning distributed representations (embeddings) for tokens
2. Considering multiple previous tokens as context
3. Using a neural network to model non-linear relationships

However, it has limitations compared to more advanced models:
1. No explicit memory mechanism (unlike RNN/GRU)
2. Fixed context window size (unlike Transformer attention)
3. No position-aware representation (unlike Transformer positional encoding)

Sources: [makemore.py:349-394](), [makemore.py:396-423](), [makemore.py:253-345]()

## Configuration and Usage

The MLP model is configured using the `ModelConfig` class, which defines parameters such as:
- `block_size`: Length of the input sequence/context window
- `vocab_size`: Size of the vocabulary
- `n_embd`: Dimension of token embeddings
- `n_embd2`: Dimension of the hidden layer

To use the MLP model in makemore:

```bash
python makemore.py --type mlp --input-file names.txt
```

Additional configuration options can be specified:
- `--n-embd`: Size of token embeddings
- `--n-embd2`: Size of hidden layer
- `--block-size`: Context window size (automatically determined by dataset)

Sources: [makemore.py:32-40](), [makemore.py:642-643]()

## Training and Generation

The MLP model is trained using:
- Cross-entropy loss function
- AdamW optimizer
- Batch processing of token sequences

Once trained, the model can generate new sequences by:
1. Starting with an initial token (typically a start token)
2. Repeatedly predicting the next token based on the previous context
3. Optionally applying temperature sampling or top-k filtering
4. Stopping when a special end token is generated or a maximum length is reached

Sources: [makemore.py:390-392](), [makemore.py:427-457]()

## References

- Bengio, Y., Ducharme, R., Vincent, P., & Jauvin, C. (2003). A neural probabilistic language model. Journal of machine learning research, 3(Feb), 1137-1155.
- Implementation in makemore: [makemore.py:350-394]()

---

# Page: RNN and GRU Models

# RNN and GRU Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



This page documents the Recurrent Neural Network (RNN) and Gated Recurrent Unit (GRU) language model implementations in the makemore codebase. These models provide sequential processing capabilities for character-level language modeling, enabling the system to generate new words by learning patterns in existing ones. For other model architectures like Transformers or MLPs, see [Model Architectures](#3).

## Overview

RNN and GRU models are two types of recurrent neural networks that process sequences by maintaining and updating a hidden state. In the makemore codebase, both variants are implemented within a single `RNN` class that uses different cell types.

```mermaid
flowchart TD
    A["Input Word"] --> B["Character Embeddings"]
    B --> C["RNN/GRU Cell"]
    D["Previous Hidden State"] --> C
    C --> E["New Hidden State"]
    E --> F["Output Layer"]
    F --> G["Character Predictions"]
    E --> |"Feed to next timestep"| C
    
    classDef node fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G node;
```

Sources: [makemore.py:254-259](), [makemore.py:303-345]()

## Implementation Structure

The RNN/GRU implementation consists of three main classes:

1. `RNNCell`: The basic RNN cell implementation
2. `GRUCell`: The more sophisticated GRU cell implementation
3. `RNN`: The main model class that uses either cell type

```mermaid
classDiagram
    class RNN {
        +block_size: int
        +vocab_size: int
        +start: Parameter
        +wte: Embedding
        +cell: RNNCell|GRUCell
        +lm_head: Linear
        +get_block_size()
        +forward(idx, targets)
    }
    
    class RNNCell {
        +xh_to_h: Linear
        +forward(xt, hprev)
    }
    
    class GRUCell {
        +xh_to_z: Linear
        +xh_to_r: Linear
        +xh_to_hbar: Linear
        +forward(xt, hprev)
    }
    
    RNN --> RNNCell: uses
    RNN --> GRUCell: uses
    nn.Module <|-- RNN
    nn.Module <|-- RNNCell
    nn.Module <|-- GRUCell
```

Sources: [makemore.py:261-301](), [makemore.py:303-345]()

## Cell Types

### RNN Cell

The vanilla RNN cell is the simpler version of the two recurrent units. It takes the current input and previous hidden state, concatenates them, and passes them through a single linear layer followed by a tanh activation.

```mermaid
flowchart LR
    A["Input (xt)"] --> C["Concatenate"]
    B["Previous Hidden State (hprev)"] --> C
    C --> D["Linear Layer"]
    D --> E["tanh Activation"]
    E --> F["New Hidden State (ht)"]
```

Sources: [makemore.py:261-275]()

### GRU Cell

The GRU (Gated Recurrent Unit) cell is more sophisticated and addresses some of the limitations of vanilla RNNs. It uses gating mechanisms to control information flow, which helps with learning long-range dependencies and mitigates the vanishing gradient problem.

```mermaid
flowchart TD
    A["Input (xt)"] --> |"Concatenate"| C1["xh"]
    B["Previous Hidden State (hprev)"] --> |"Concatenate"| C1
    
    C1 --> D1["Reset Gate (r)"]
    D1 --> E1["sigmoid"]
    E1 --> F1["r * hprev"]
    
    A --> |"Concatenate"| C2["xhr"]
    F1 --> |"Concatenate"| C2
    C2 --> D2["Candidate Hidden State (hbar)"]
    D2 --> E2["tanh"]
    
    C1 --> D3["Update Gate (z)"]
    D3 --> E3["sigmoid"]
    
    E2 --> F2["Blend"]
    E3 --> F2
    B --> F2
    F2 --> G["New Hidden State (ht)"]
```

Sources: [makemore.py:277-301]()

## Main RNN Model

The `RNN` class implements the full recurrent neural network language model. It initializes with either an `RNNCell` or `GRUCell` based on the specified `cell_type`.

### Key Components

| Component | Description |
|-----------|-------------|
| `start` | A learnable parameter representing the initial hidden state |
| `wte` | Token embedding table that converts character indices to vectors |
| `cell` | Either an `RNNCell` or `GRUCell` instance |
| `lm_head` | Linear layer that converts hidden states to logits for prediction |

Sources: [makemore.py:303-316]()

### Forward Pass

The forward pass in the RNN model processes the input sequence one token at a time:

1. Embed all input tokens using the embedding table
2. Initialize the hidden state with the learned `start` parameter
3. Loop through each time step:
   - Extract the embedding for the current time step
   - Pass the embedding and previous hidden state to the cell
   - Store the resulting hidden state for use in the next step
4. Process all hidden states through the language model head
5. Calculate loss if targets are provided

```mermaid
sequenceDiagram
    participant Input as "Input Sequence"
    participant Embed as "Embedding Layer"
    participant Cell as "RNN/GRU Cell"
    participant LMHead as "Language Model Head"
    participant Output as "Output/Loss"
    
    Input->>Embed: Get embeddings for all tokens
    
    loop For each timestep
        Embed->>Cell: Process current token
        Note over Cell: Update hidden state
    end
    
    Cell->>LMHead: Process all hidden states
    LMHead->>Output: Calculate logits and loss
```

Sources: [makemore.py:320-345]()

## Model Configuration and Initialization

The RNN/GRU models are configured using the `ModelConfig` class and initialized in the main section of the code:

```mermaid
flowchart LR
    A["ModelConfig"] --> B["RNN"]
    C["'rnn'/'gru' cell_type"] --> B
    B --> D["Model Training/Inference"]
```

Configuration options include:

| Parameter | Description |
|-----------|-------------|
| `block_size` | Maximum sequence length to process |
| `vocab_size` | Size of the character vocabulary |
| `n_embd` | Size of the token embeddings |
| `n_embd2` | Size of the hidden states |

Sources: [makemore.py:32-40](), [makemore.py:644-647]()

## Data Flow in Training

During training, the model processes input sequences and learns to predict the next character:

```mermaid
flowchart TD
    A["Input Characters"] --> B["Character Embeddings"]
    B --> C["RNN/GRU Processing"]
    D["Initial Hidden State"] --> C
    C --> E["Final Hidden States"]
    E --> F["Linear Language Model Head"]
    F --> G["Output Logits"]
    H["Target Characters"] --> I["Loss Calculation"]
    G --> I
    I --> J["Backpropagation"]
```

Sources: [makemore.py:320-345](), [makemore.py:674-685]()

## Comparison with Other Models

The RNN and GRU models sit between simpler models (Bigram, MLP) and more complex models (Transformer) in the makemore architecture:

| Model | Complexity | Sequential Processing | Parameter Efficiency |
|-------|------------|------------------------|----------------------|
| Bigram | Very Low | No | High |
| MLP | Low | No | Medium |
| RNN | Medium | Yes | Medium |
| GRU | Medium-High | Yes | Medium |
| Transformer | High | Parallel | Low |

Sources: [makemore.py:644-651]()

## Usage Example

To use the RNN or GRU model in makemore:

```bash
# Train a vanilla RNN model
python makemore.py --type rnn --n-layer 2 --n-embd 64 --n-embd2 128

# Train a GRU model
python makemore.py --type gru --n-layer 2 --n-embd 64 --n-embd2 128
```

Sources: [makemore.py:594-619]()

## Implementation Details

### RNNCell Implementation

The `RNNCell` implements a simple recurrent unit:

```
x_t, h_{t-1} → concatenate → linear → tanh → h_t
```

Where:
- `x_t` is the input at the current time step
- `h_{t-1}` is the hidden state from the previous time step
- `h_t` is the new hidden state

Sources: [makemore.py:261-275]()

### GRUCell Implementation

The `GRUCell` implements the gated recurrent unit with the following gates:

1. **Reset Gate (r)**: Controls how much of the previous hidden state to use
2. **Update Gate (z)**: Controls how much of the previous hidden state to keep vs. update

The calculation flow:
```
r = σ(W_r·[x_t, h_{t-1}])
h̃ = tanh(W_h·[x_t, r * h_{t-1}])
z = σ(W_z·[x_t, h_{t-1}])
h_t = (1-z) * h_{t-1} + z * h̃
```

Sources: [makemore.py:277-301]()

---

# Page: BoW Model

# BoW Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



This page provides a detailed explanation of the Bag of Words (BoW) model implementation in the makemore repository. The BoW model is a language model architecture that represents a middle ground between simpler models like Bigram and MLP, and more complex models like RNN/GRU and Transformer. For information about other model architectures, see [Model Architectures](#3).

## Overview

The BoW model in makemore is not a traditional Bag of Words model as used in classical NLP (which simply counts token occurrences). Instead, it's an autoregressive language model that uses a causal attention-like mechanism to consider only previous tokens when predicting the next token.

```mermaid
graph TD
    A["Input Tokens"] --> B["Token Embeddings (wte)"]
    A --> C["Position Embeddings (wpe)"]
    B --> |"+"| D["Combined Embeddings"]
    C --> |"+"| D
    D --> E["BoWBlock"]
    E --> F["Language Model Head (lm_head)"]
    F --> G["Output Logits"]
    G --> H["Next Token Prediction"]
```

Sources: [makemore.py:206-251]()

## Architecture Components

The BoW model consists of three main components:

1. **BoW class**: The primary language model class
2. **BoWBlock class**: Processes embeddings using causal attention and MLP
3. **CausalBoW class**: Implements the causal attention mechanism

```mermaid
classDiagram
    nn.Module <|-- BoW
    BoW *-- BoWBlock
    BoWBlock *-- CausalBoW
    
    class BoW {
        +wte: Embedding
        +wpe: Embedding
        +context_block: BoWBlock
        +lm_head: Linear
        +get_block_size()
        +forward(idx, targets)
    }
    
    class BoWBlock {
        +cbow: CausalBoW
        +mlp: ModuleDict
        +forward(x)
    }
    
    class CausalBoW {
        +block_size: int
        +bias: Buffer
        +forward(x)
    }
```

Sources: [makemore.py:161-251]()

## BoW Class

The main `BoW` class implements the full language model:

```mermaid
graph TD
    subgraph "BoW Model"
        A["Input Tokens<br>(b, t)"] --> B["Token Embeddings<br>wte(idx)"]
        C["Position Indices<br>(1, t)"] --> D["Position Embeddings<br>wpe(pos)"]
        B --> |"+"| E["Combined Embeddings<br>(b, t, n_embd)"]
        D --> |"+"| E
        E --> F["BoWBlock<br>context_block(x)"]
        F --> G["Language Model Head<br>lm_head(x)"]
        G --> H["Output Logits<br>(b, t, vocab_size)"]
    end
```

Key properties:
- `wte`: Token embedding table that converts token IDs to vectors
- `wpe`: Position embedding table that encodes position information
- `context_block`: The BoWBlock instance that processes embeddings
- `lm_head`: Linear layer that projects to vocabulary size for next token prediction

Sources: [makemore.py:206-251]()

## BoWBlock Class

The `BoWBlock` class combines the CausalBoW attention mechanism with an MLP:

```mermaid
graph TD
    A["Input<br>(b, t, n_embd)"] --> B["CausalBoW<br>cbow(x)"]
    B --> |"+"| C["Residual Connection<br>x + cbow(x)"]
    C --> D["MLP<br>mlpf(x)"]
    D --> |"+"| E["Residual Connection<br>x + mlpf(x)"]
    
    subgraph "MLP"
        F["Linear<br>c_fc: n_embd → n_embd2"] --> G["Tanh<br>F.tanh()"]
        G --> H["Linear<br>c_proj: n_embd2 → n_embd"]
    end
```

Key components:
- `cbow`: CausalBoW module that implements causal attention
- `mlp`: ModuleDict containing two linear layers and tanh activation
- Residual connections that add the input to the output of each component

Sources: [makemore.py:185-204]()

## CausalBoW Class

The `CausalBoW` class implements a causal attention mechanism that ensures each position only attends to itself and previous positions:

```mermaid
graph TD
    A["Input Features<br>(b, t, n_embd)"] --> B["Create Attention Matrix<br>(b, t, t)"]
    B --> C["Apply Causal Mask<br>(Lower Triangular)"]
    C --> D["Softmax<br>F.softmax(att, dim=-1)"]
    D --> E["Weighted Average<br>att @ x"]
    E --> F["Output Features<br>(b, t, n_embd)"]
```

Key operations:
1. Creates a zero attention matrix
2. Applies a causal mask (lower triangular) to enforce the autoregressive property
3. Applies softmax to get probabilities over previous positions
4. Performs a weighted average of input features

Sources: [makemore.py:161-183]()

## Implementation Details

### Initialization

The BoW model is initialized with a `ModelConfig` object containing parameters like:
- `block_size`: Maximum sequence length
- `vocab_size`: Size of vocabulary
- `n_embd`: Embedding dimension
- `n_embd2`: MLP intermediate dimension

```python
def __init__(self, config):
    super().__init__()
    self.block_size = config.block_size
    self.vocab_size = config.vocab_size
    self.wte = nn.Embedding(config.vocab_size, config.n_embd)
    self.wpe = nn.Embedding(config.block_size, config.n_embd)
    self.context_block = BoWBlock(config)
    self.lm_head = nn.Linear(config.n_embd, self.vocab_size)
```

Sources: [makemore.py:213-224]()

### Forward Pass

The forward pass performs these steps:
1. Embed input tokens using `wte`
2. Embed positions using `wpe`
3. Add token and position embeddings
4. Process through the `context_block` (BoWBlock)
5. Project to vocabulary size using `lm_head`
6. Calculate loss if targets are provided

Sources: [makemore.py:229-251]()

## Usage in makemore

The BoW model can be selected using the `--type bow` argument when running makemore:

```
python makemore.py --type bow --input-file names.txt
```

It's initialized in the main section of makemore.py:

```python
elif args.type == 'bow':
    model = BoW(config)
```

Sources: [makemore.py:648-649]()

## Comparison with Other Models

| Feature | Bigram | MLP | BoW | RNN/GRU | Transformer |
|---------|--------|-----|-----|---------|------------|
| Complexity | Very Low | Low | Medium | Medium-High | High |
| Context Understanding | Minimal | Limited | Medium | Good | Excellent |
| Parameter Efficiency | Excellent | Good | Medium | Medium | Low |
| Position Awareness | None | Limited | Yes | Implicit | Yes |
| Attention Mechanism | No | No | Simple Causal | No | Multi-head Causal |

The BoW model represents a stepping stone between simpler architectures like MLP and more complex ones like Transformers. It incorporates a simplified version of the attention mechanism found in Transformers while maintaining computational efficiency.

Sources: [makemore.py:159-251](), [makemore.py:43-157](), [makemore.py:350-394](), [makemore.py:254-345](), [makemore.py:399-423]()

## Implementation Insights

The CausalBoW mechanism bears a strong resemblance to causal self-attention in Transformers, as noted in the code comment:

```
Causal bag of words. Averages the preceding elements and looks suspiciously like
a CausalAttention module you'd find in a transformer, for no apparent reason at all ;)
```

The key difference is that the CausalBoW implementation doesn't compute query, key, and value projections. Instead, it directly uses a softmax over masked positions to compute weights for averaging previous token representations.

Sources: [makemore.py:161-165]()

This architecture demonstrates how ideas from complex models like Transformers can be simplified while still retaining some of their beneficial properties, creating a model with a good balance of expressiveness and computational efficiency.

---

# Page: Transformer Model

# Transformer Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



## Purpose and Scope

This document provides a technical explanation of the Transformer model implementation in the makemore repository. The Transformer model represents the most sophisticated language model architecture in makemore, implementing the attention-based model design popularized by GPT-2. This page details the architecture, components, and operational flow of the Transformer model for generating character sequences.

For information about other language model implementations, refer to:
- [Bigram Model](#3.1) - Simple next-character prediction using counts
- [MLP Model](#3.2) - Fixed-window neural network approach
- [RNN and GRU Models](#3.3) - Recurrent architectures
- [BoW Model](#3.4) - Bag of Words implementation

## Architecture Overview

The Transformer model in makemore follows the decoder-only architecture similar to GPT-2, with some simplifications for educational purposes. It transforms input character tokens into output probability distributions over the vocabulary.

### Transformer Model Architecture Diagram
```mermaid
flowchart TD
    inputTokens["Input Tokens"] --> tokenEmb["Token Embeddings (wte)"]
    inputTokens --> posEmb["Position Embeddings (wpe)"]
    
    tokenEmb --> addEmb["+"]
    posEmb --> addEmb
    
    addEmb --> transformerBlocks["Transformer Blocks (h) x n_layer"]
    
    transformerBlocks --> layerNorm["Final Layer Norm (ln_f)"]
    layerNorm --> lmHead["Language Model Head (lm_head)"]
    lmHead --> outputLogits["Output Logits"]
```
Sources: [makemore.py:114-156]()

## Key Components

### Transformer Class

The `Transformer` class defines the overall structure of the model. It inherits from PyTorch's `nn.Module` and orchestrates the flow of data through the model components.

Key attributes:
- `block_size`: Maximum sequence length the model can process
- `transformer`: ModuleDict containing the core components:
  - `wte`: Token embedding table (maps token IDs to vectors)
  - `wpe`: Position embedding table (encodes position information)
  - `h`: List of transformer blocks
  - `ln_f`: Final layer normalization
- `lm_head`: Linear layer that projects hidden states to vocabulary logits

Sources: [makemore.py:114-132]()

### Block Class

Each transformer block contains a self-attention layer followed by a feed-forward network (MLP), both with residual connections and layer normalization.

### Transformer Block Structure
```mermaid
flowchart TD
    input["Input"] --> ln1["Layer Norm 1 (ln_1)"]
    ln1 --> attention["Causal Self-Attention (attn)"]
    attention --> add1["+"]
    input --> add1
    
    add1 --> ln2["Layer Norm 2 (ln_2)"]
    ln2 --> mlp["MLP"]
    mlp --> add2["+"]
    add1 --> add2
    
    add2 --> output["Output"]
```
Sources: [makemore.py:93-112]()

The MLP component consists of:
- `c_fc`: First linear layer expanding dimensions (n_embd → 4*n_embd)
- `c_proj`: Second linear layer projecting back (4*n_embd → n_embd)
- `act`: NewGELU activation function

Sources: [makemore.py:101-107]()

### CausalSelfAttention Class

This class implements multi-head self-attention with a causal mask to preserve autoregressive properties (each position can only attend to itself and previous positions).

### Causal Self-Attention Mechanism
```mermaid
flowchart TD
    input["Input"] --> proj["QKV Projection (c_attn)"]
    proj --> split["Split into Q, K, V"]
    
    split --> q["Query (Q)"]
    split --> k["Key (K)"]
    split --> v["Value (V)"]
    
    q --> reshape1["Reshape to Multiple Heads"]
    k --> reshape2["Reshape to Multiple Heads"]
    v --> reshape3["Reshape to Multiple Heads"]
    
    reshape1 --> attn["Attention Scores Q×K^T/√d_k"]
    reshape2 --> attn
    
    attn --> mask["Apply Causal Mask (bias)"]
    mask --> softmax["Softmax"]
    
    softmax --> weighted["Weighted Values Softmax×V"]
    reshape3 --> weighted
    
    weighted --> concat["Concatenate Heads"]
    concat --> outProj["Output Projection (c_proj)"]
    outProj --> output["Output"]
```
Sources: [makemore.py:53-91]()

Key operations:
1. Project input to query, key, and value matrices
2. Reshape and transpose to separate attention heads
3. Calculate scaled dot-product attention
4. Apply causal mask (lower triangular matrix)
5. Apply softmax and perform weighted aggregation
6. Reshape and project back to original dimensions

Sources: [makemore.py:73-90]()

### Activation Function

The Transformer uses the `NewGELU` activation function, which is an implementation of the Gaussian Error Linear Unit used in modern transformer models.

```python
def forward(self, x):
    return 0.5 * x * (1.0 + torch.tanh(math.sqrt(2.0 / math.pi) * (x + 0.044715 * torch.pow(x, 3.0))))
```

Sources: [makemore.py:45-51]()

## Model Forward Pass

The forward pass through the Transformer model processes input tokens to produce next-token predictions.

### Transformer Forward Pass Flow
```mermaid
flowchart TD
    inputTokens["Input Tokens (idx)"] --> tokenEmb["Token Embeddings"]
    inputTokens --> posEmb["Position Embeddings"]
    
    tokenEmb --> add1["+"]
    posEmb --> add1
    
    add1 --> block1["Transformer Block 1"]
    block1 --> block2["Transformer Block 2"]
    block2 --> blockN["... Block n_layer"]
    
    blockN --> layerNorm["Final Layer Norm"]
    layerNorm --> lmHead["Language Model Head"]
    lmHead --> logits["Output Logits"]
    
    logits --> loss["Loss Calculation (if targets provided)"]
```
Sources: [makemore.py:136-156]()

Steps:
1. Look up token embeddings for input indices
2. Add position embeddings to token embeddings
3. Pass through transformer blocks sequentially
4. Apply final layer normalization
5. Project to vocabulary space via the language model head
6. Calculate cross-entropy loss if targets are provided

## Text Generation

The `generate` function implements autoregressive text generation using the trained Transformer model:

1. Feed a conditioning sequence through the model
2. Get logits for the next token prediction
3. Apply temperature scaling (controls randomness)
4. Optionally filter with top-k sampling
5. Sample from resulting probability distribution
6. Append new token to sequence and repeat

Sources: [makemore.py:428-457]()

## Configuration Parameters

The Transformer model is configured using the `ModelConfig` class:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `block_size` | Maximum sequence length | Based on dataset |
| `vocab_size` | Size of vocabulary | Based on dataset |
| `n_layer` | Number of transformer blocks | 4 |
| `n_embd` | Embedding dimension | 64 |
| `n_embd2` | Dimension of intermediate layers | 64 |
| `n_head` | Number of attention heads | 4 |

Sources: [makemore.py:32-40]()

## Implementation Notes

The makemore implementation of the Transformer makes several simplifications compared to production models:
- No dropout layers (since models are small for educational purposes)
- No weight decay distinctions (simplified optimization)
- Reduced default sizes (n_embd=64 vs 768+ in production models)

These simplifications make the code more accessible while maintaining the core architectural principles.

Sources: [makemore.py:1-13]()

## Comparison with Other Models

### Model Characteristics Table

| Model | Context Length | Parameter Efficiency | Long-Range Dependencies | Training Speed |
|-------|---------------|---------------------|-------------------------|---------------|
| Bigram | 1 character | Very high | None | Very fast |
| MLP | Fixed window | Medium | Limited by window | Fast |
| RNN/GRU | Unlimited | High | Difficult (vanishing gradients) | Medium |
| BoW | Fixed window | Medium | Unordered | Medium |
| Transformer | Fixed window | Low | Very good | Slow |

The Transformer excels at capturing long-range dependencies through its attention mechanism, but at the cost of higher computational requirements.

## Usage in makemore

To use the Transformer model in makemore:

```bash
python makemore.py --type transformer --n-layer 4 --n-head 4 --n-embd 64
```

Additional parameters like `--n-layer` and `--n-head` can be adjusted to control model capacity.

Sources: [makemore.py:596-651]()

The Transformer model represents the most powerful architecture in the makemore repository and follows the design patterns that have enabled major advances in language modeling over recent years.

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)
- [names.txt](names.txt)

</details>



This document provides a detailed explanation of how the makemore system processes input data, focusing specifically on character encoding, dataset creation, and data management for training language models. For information about the training process itself, see [Training Process](#5), and for text generation details, see [Text Generation](#6).

## Overview

The makemore system processes text data to train character-level language models that can generate new text samples. Input data typically consists of a text file with one word or name per line. The system processes this data by:

1. Reading and preprocessing the input text
2. Creating a vocabulary of unique characters
3. Encoding words as sequences of integers
4. Creating training and test datasets
5. Providing data loading mechanisms for model training

```mermaid
flowchart TD
    A["Input Text File"] -->|"read"| B["Text Preprocessing"]
    B -->|"extract unique chars"| C["Vocabulary Creation"]
    C -->|"map chars to indices"| D["Character Encoding"]
    D -->|"convert words to indices"| E["Dataset Creation"]
    E -->|"split data"| F1["Train Dataset"]
    E -->|"split data"| F2["Test Dataset"]
    F1 -->|"InfiniteDataLoader"| G["Training Process"]
    F2 -->|"DataLoader"| H["Evaluation"]
```

Sources: [makemore.py:545-571](), [makemore.py:506-543](), [makemore.py:574-591]()

## Input Data Processing

The data processing pipeline begins with reading and preprocessing the input text file:

```mermaid
flowchart LR
    A["Input File"] -->|"read()"| B["Raw Text"]
    B -->|"splitlines()"| C["Line Separation"]
    C -->|"strip() whitespace"| D["Clean Words"]
    D -->|"filter empty strings"| E["Filtered Words"]
    E -->|"extract unique chars"| F["Character Set"]
    F -->|"determine max length"| G["Dataset Parameters"]
```

Sources: [makemore.py:545-558]()

The preprocessing steps include:
1. Reading the input file as text
2. Splitting the text into lines (one word per line)
3. Stripping leading/trailing whitespace
4. Removing empty strings
5. Determining the set of unique characters
6. Finding the maximum word length

The system then reports statistics about the dataset, including:
- Number of examples
- Maximum word length
- Number of unique characters
- The vocabulary (all unique characters)

Sources: [makemore.py:547-559]()

## Character Encoding

The `CharDataset` class handles the encoding and decoding between characters and integer indices:

```mermaid
classDiagram
    class "CharDataset" {
        +words: List[str]
        +chars: List[char]
        +max_word_length: int
        +stoi: Dict[char, int]
        +itos: Dict[int, char]
        +__len__()
        +contains(word): bool
        +get_vocab_size(): int
        +get_output_length(): int
        +encode(word): Tensor
        +decode(ix): str
        +__getitem__(idx): Tuple[Tensor, Tensor]
    }
```

Sources: [makemore.py:506-543]()

Key components of character encoding:

1. **Character-to-Index Mapping (`stoi`)**: Maps each character to a unique integer index starting from 1
   - Index 0 is reserved as a special token

2. **Index-to-Character Mapping (`itos`)**: The inverse mapping for decoding

3. **Encoding Process**: Converts a word into a tensor of integer indices
   ```
   "hello" → [8, 5, 12, 12, 15]  (example indices)
   ```

4. **Decoding Process**: Converts a tensor of indices back into a string
   ```
   [8, 5, 12, 12, 15] → "hello"
   ```

Sources: [makemore.py:512-533]()

## Dataset Creation

The `create_datasets` function splits the input data into training and test sets:

```mermaid
flowchart TD
    A["Input Words"] -->|"random permutation"| B["Shuffled Words"]
    B -->|"split 90/10"| C1["Training Words"]
    B -->|"split 90/10"| C2["Test Words"]
    C1 -->|"CharDataset constructor"| D1["Train Dataset"]
    C2 -->|"CharDataset constructor"| D2["Test Dataset"]
    D1 --> E["Return Datasets"]
    D2 --> E
```

Sources: [makemore.py:545-571]()

The dataset creation process:
1. Shuffles all words using a random permutation
2. Takes 90% of words for training (up to a maximum of 1000 words for testing)
3. Creates separate `CharDataset` instances for training and testing

For each word in the dataset, the `__getitem__` method of `CharDataset` returns:
- An input tensor `x`: Contains the encoded word with a leading zero (start token)
- A target tensor `y`: Contains the encoded word shifted by one position (for next character prediction)

Sources: [makemore.py:535-543](), [makemore.py:562-570]()

## Data Format for Model Training

When accessing a word from the `CharDataset`, it is transformed into a format suitable for training:

```mermaid
flowchart LR
    A["Word: 'hello'"] -->|"encode()"| B["Indices: [8,5,12,12,15]"]
    B -->|"prepare x"| C["x: [0,8,5,12,12,15,0,...,0]"]
    B -->|"prepare y"| D["y: [8,5,12,12,15,0,-1,...,-1]"]
    
    subgraph "Example Tensors (block_size=10)"
        C
        D
    end
```

Sources: [makemore.py:535-543]()

The transformation process:
1. The input tensor `x` starts with a 0 (start token) followed by the encoded word
2. The target tensor `y` contains the encoded word followed by a 0 (end token)
3. The remaining positions in both tensors are padded:
   - `x` is padded with zeros
   - `y` is padded with -1 (which masks the loss for these positions)
4. Both tensors have length `max_word_length + 1`

Sources: [makemore.py:535-543]()

## Data Loading for Training

The makemore system uses a custom `InfiniteDataLoader` class for training:

```mermaid
classDiagram
    class "InfiniteDataLoader" {
        +train_loader: DataLoader
        +data_iter: Iterator
        +__init__(dataset, **kwargs)
        +next(): Batch
    }
    
    class "DataLoader" {
        +dataset: Dataset
        +batch_size: int
        +sampler: Sampler
        +num_workers: int
    }
    
    "InfiniteDataLoader" --> "DataLoader": wraps
    "DataLoader" --> "RandomSampler": uses
    "DataLoader" --> "CharDataset": loads from
```

Sources: [makemore.py:574-591]()

Key features of the data loading mechanism:
1. Uses PyTorch's `RandomSampler` with replacement to continuously sample from the dataset
2. Wraps PyTorch's `DataLoader` to handle batching and multiprocessing
3. Provides a `next()` method to get the next batch indefinitely (never runs out of data)
4. Used in the training loop for continuous iteration over the training data

Each returned batch contains:
- A batch of input tensors (`X`) of shape `[batch_size, max_word_length+1]`
- A batch of target tensors (`Y`) of the same shape

Sources: [makemore.py:574-591](), [makemore.py:666](), [makemore.py:675-677]()

## Data Flow in the Overall System

The following diagram illustrates how data processing fits within the overall makemore system:

```mermaid
flowchart TD
    A["Input File"] -->|"create_datasets()"| B["CharDataset Creation"]
    B -->|"Train Dataset"| C["InfiniteDataLoader"]
    B -->|"Test Dataset"| D["Evaluation DataLoader"]
    
    C -->|"batch.next()"| E["Training Loop"]
    D -->|"iterate batches"| F["Model Evaluation"]
    
    E -->|"X, Y = batch"| G["Model Forward Pass"]
    G -->|"logits, loss"| H["Backward Pass & Update"]
    
    F -->|"calculate loss"| I["Test Performance"]
    
    subgraph "Model Training"
        E
        G
        H
        F
        I
    end
    
    subgraph "Data Processing"
        A
        B
        C
        D
    end
```

Sources: [makemore.py:628-632](), [makemore.py:665-677](), [makemore.py:487-501]()

## Technical Implementation Details

### Vocabulary and Block Size

The vocabulary size and block size are determined from the dataset:

```python
vocab_size = train_dataset.get_vocab_size()       # Number of unique characters + 1
block_size = train_dataset.get_output_length()    # Maximum word length + 1
```

These values are passed to the `ModelConfig` and used to initialize the language model.

Sources: [makemore.py:630-632](), [makemore.py:635-637]()

### Dataset to Model Interface

The `CharDataset` provides several methods that facilitate interaction with the language models:

| Method | Return Value | Purpose |
|--------|--------------|---------|
| `get_vocab_size()` | int | Returns the size of the vocabulary (unique characters + 1) |
| `get_output_length()` | int | Returns the maximum sequence length (max word length + 1) |
| `encode(word)` | torch.Tensor | Converts a word to a tensor of integer indices |
| `decode(indices)` | str | Converts integer indices back to a word |
| `contains(word)` | bool | Checks if a word exists in the dataset |

Sources: [makemore.py:518-533]()

## Command-Line Interface for Data Input

Data input is controlled through command-line arguments:

```
--input-file, -i     Input file with text, one item per line (default: names.txt)
--work-dir, -o      Output working directory (default: out)
```

These parameters control where the input data is read from and where the model checkpoints and logs are saved.

Sources: [makemore.py:599-600]()

## Summary

The data processing system in makemore:

1. Takes a text file with one word per line as input
2. Creates a vocabulary of unique characters
3. Encodes words as sequences of integer indices
4. Creates separate datasets for training and testing
5. Provides efficient data loading for training and evaluation
6. Interfaces with the model training process through well-defined methods

This data processing pipeline serves as the foundation for training the various language model architectures in makemore, providing a consistent interface regardless of the model type used.

Sources: [makemore.py:506-571](), [makemore.py:574-591](), [makemore.py:628-632]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



This document provides a detailed explanation of the training process in the makemore repository. It covers how data is loaded, how models are trained, evaluated, and saved during training. For information about specific model architectures, see [Model Architectures](#3), and for details about text generation after training, see [Text Generation](#6).

## Training Process Overview

The makemore repository implements a flexible training pipeline that works with multiple model architectures. The training process follows a standard machine learning workflow with some specialized components for handling character-level text data.

```mermaid
flowchart TD
    A["names.txt<br>(Input Data)"] --> B["CharDataset"]
    B --> C["InfiniteDataLoader"]
    C --> D["Training Loop"]
    D --> E["Model Forward Pass"]
    E --> F["Loss Calculation"]
    F --> G["Backward Pass"]
    G --> H["Parameter Update"]
    H --> D
    
    D --> I["Periodic Evaluation"]
    I --> J["Model Checkpointing"]
    
    D --> K["Periodic Sampling"]
    
    subgraph "Every 500 Steps"
        I
        J
    end
    
    subgraph "Every 200 Steps"
        K
    end
```

Sources: [makemore.py:667-718]()

## Dataset and Data Loading

### CharDataset

The training process begins with input data that is processed into a `CharDataset`. This dataset handles:

1. Character encoding/decoding
2. Vocabulary creation
3. Padding sequences to uniform length
4. Creating input/target pairs for training

```mermaid
classDiagram
    class CharDataset {
        +words: List[str]
        +chars: List[char]
        +max_word_length: int
        +stoi: Dict[char, int]
        +itos: Dict[int, char]
        +encode(word): Tensor
        +decode(indices): str
        +__getitem__(idx): Tuple[Tensor, Tensor]
        +get_vocab_size(): int
        +get_output_length(): int
        +contains(word): bool
    }
```

The `__getitem__` method of `CharDataset` prepares training examples by:
1. Taking a word from the dataset
2. Converting it to token indices
3. Creating input sequence `x` with a starting token (0) followed by the word
4. Creating target sequence `y` with the word followed by a stop token (0)
5. Setting remaining positions in `y` to -1 to mask the loss

Sources: [makemore.py:506-543](), [makemore.py:545-572]()

### InfiniteDataLoader

A custom `InfiniteDataLoader` class provides an endless stream of randomly sampled batches for training:

```mermaid
flowchart TD
    A["CharDataset"] --> B["RandomSampler<br>(with replacement)"]
    B --> C["DataLoader"]
    C --> D["InfiniteDataLoader.next()"]
    D --> E["Training Batch"]
    E --> D
```

The loader ensures training can continue indefinitely without exhausting the dataset.

Sources: [makemore.py:574-591](), [makemore.py:665]()

## Model Forward Pass and Loss Calculation

Each model implements a `forward` method that:

1. Takes input sequences (`idx`)
2. Optionally takes target sequences (`targets`)
3. Computes logits (unnormalized predictions)
4. If targets are provided, calculates cross-entropy loss

```mermaid
flowchart LR
    A["Input Batch (idx)"] --> B["Model.forward()"]
    C["Target Batch (targets)"] --> B
    B --> D["Logits"]
    B --> E["Loss"]
    
    subgraph "Model Specific Implementation"
        B
    end
```

The loss calculation uses PyTorch's `F.cross_entropy` with `ignore_index=-1` to mask padded positions.

Sources: [makemore.py:136-156](), [makemore.py:246-251](), [makemore.py:320-345](), [makemore.py:376-394](), [makemore.py:414-423]()

## Optimization

The training process uses the AdamW optimizer with the following default parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | 5e-4 | Controls step size during optimization |
| Weight Decay | 0.01 | L2 regularization strength |
| Betas | (0.9, 0.99) | Exponential decay rates for moment estimates |
| Epsilon | 1e-8 | Small constant for numerical stability |

The optimization step follows the standard PyTorch procedure:
1. Zero gradients
2. Backward pass to compute gradients
3. Optimizer step to update weights

Sources: [makemore.py:662](), [makemore.py:682-685]()

## Training Loop

The main training loop iteratively:

1. Samples batches using the `InfiniteDataLoader`
2. Transfers the batch to the target device (CPU/CUDA/MPS)
3. Performs a forward pass through the model to get logits and loss
4. Computes gradients with backpropagation
5. Updates model parameters
6. Logs progress
7. Periodically evaluates on train/test sets
8. Saves improved model checkpoints
9. Samples from the model to demonstrate generation capability

```mermaid
sequenceDiagram
    participant L as "Training Loop"
    participant D as "InfiniteDataLoader"
    participant M as "Model"
    participant O as "Optimizer"
    participant E as "Evaluator"
    participant F as "File System"
    
    loop Until max_steps
        L->>D: batch_loader.next()
        D-->>L: X, Y batch
        L->>M: model(X, Y)
        M-->>L: logits, loss
        L->>M: zero_grad()
        L->>L: loss.backward()
        L->>O: optimizer.step()
        
        alt Every 500 steps
            L->>E: evaluate(model, train_dataset)
            E-->>L: train_loss
            L->>E: evaluate(model, test_dataset)
            E-->>L: test_loss
            
            alt test_loss < best_loss
                L->>F: Save model checkpoint
                L->>L: Update best_loss
            end
        end
        
        alt Every 200 steps
            L->>M: print_samples()
        end
    end
```

Sources: [makemore.py:667-718]()

## Evaluation

The evaluation process:

1. Switches the model to evaluation mode
2. Creates a DataLoader for the dataset
3. Runs batches through the model without gradient computation
4. Collects losses
5. Calculates and returns the mean loss
6. Resets the model to training mode

The evaluation is performed every 500 training steps on both training and test datasets to monitor progress and detect overfitting.

Sources: [makemore.py:487-501](), [makemore.py:697-709]()

## Model Checkpointing

The training process saves model checkpoints based on validation performance:

1. Every 500 steps, the model is evaluated on the test dataset
2. If the test loss is better than the previous best loss, the model is saved
3. Checkpoints are saved to `{work_dir}/model.pt`

This ensures that training preserves the model with the best generalization performance, not just the final model.

```mermaid
flowchart TD
    A["Evaluation on Test Set"] --> B{"Is test_loss < best_loss?"}
    B -->|Yes| C["Save model to {work_dir}/model.pt"]
    C --> D["Update best_loss"]
    B -->|No| E["Continue Training"]
```

Sources: [makemore.py:704-709]()

## Progress Monitoring

The training process provides three forms of progress monitoring:

1. **Regular logging**: Every 10 steps, the current loss and step time are printed
2. **TensorBoard logging**: Train and test losses are recorded to TensorBoard every 500 steps
3. **Sample generation**: Every 200 steps, sample outputs are generated and categorized as:
   - In training set
   - In test set
   - New (not seen before)

This provides both quantitative metrics and qualitative examples to assess model progress.

Sources: [makemore.py:693-694](), [makemore.py:699-703](), [makemore.py:712-713](), [makemore.py:459-485]()

## Command-Line Training Configuration

The training process can be configured through multiple command-line arguments that control:

- Data input/output paths
- Model architecture selection
- Model hyperparameters (layers, heads, embedding dimensions)
- Training parameters (batch size, learning rate, weight decay)
- Device selection (CPU/CUDA/MPS)
- Early stopping via max_steps

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Data Configuration"]
    A --> C["Model Configuration"]
    A --> D["Training Configuration"]
    A --> E["Hardware Configuration"]
    
    B --> B1["--input-file"]
    B --> B2["--work-dir"]
    
    C --> C1["--type (bigram|mlp|rnn|gru|bow|transformer)"]
    C --> C2["--n-layer"]
    C --> C3["--n-head"]
    C --> C4["--n-embd/n-embd2"]
    
    D --> D1["--batch-size"]
    D --> D2["--learning-rate"]
    D --> D3["--weight-decay"]
    D --> D4["--max-steps"]
    
    E --> E1["--device"]
    E --> E2["--num-workers"]
```

Sources: [makemore.py:596-619]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



This document explains how makemore generates text using trained language models. It covers the generation process, sampling methods, and how to use text generation functionality.

For information about the training process itself, see [Training Process](#5), and for details about specific model architectures, see [Model Architectures](#3).

## Generation Process Overview

Text generation in makemore produces new text sequences one token (character) at a time in an autoregressive fashion. The process begins with a start token and iteratively generates new tokens until a stop condition is met.

```mermaid
flowchart TD
    A["Initialize with<br>start token [0]"] --> B["Feed sequence<br>to model"]
    B --> C["Get logits<br>for next token"]
    C --> D["Apply temperature<br>and sampling controls"]
    D --> E["Add new token<br>to sequence"]
    E --> F{"Stop token or<br>max length reached?"}
    F -- "No" --> B
    F -- "Yes" --> G["Return<br>generated sequence"]
```

Sources: [makemore.py:429-457](), [makemore.py:459-485]()

## Implementation Details

The core text generation functionality is implemented in the `generate()` function:

```mermaid
sequenceDiagram
    participant User
    participant Generator as "generate()"
    participant Model
    
    User->>Generator: Call with model, initial tokens
    loop For each new token (up to max_new_tokens)
        Generator->>Generator: Crop sequence if exceeds block_size
        Generator->>Model: Forward pass
        Model-->>Generator: Return logits
        Generator->>Generator: Extract final position logits
        Generator->>Generator: Scale logits by temperature
        opt If top-k is specified
            Generator->>Generator: Keep only top-k logits
        end
        Generator->>Generator: Apply softmax to get probabilities
        alt do_sample=True
            Generator->>Generator: Sample from distribution
        else do_sample=False
            Generator->>Generator: Take most likely token
        end
        Generator->>Generator: Append token to sequence
    end
    Generator-->>User: Return completed sequence
```

Sources: [makemore.py:429-457]()

The `generate()` function takes these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | The trained language model | Required |
| `idx` | Initial sequence of token indices | Required |
| `max_new_tokens` | Number of new tokens to generate | Required |
| `temperature` | Controls randomness | 1.0 |
| `do_sample` | Use probabilistic sampling | False |
| `top_k` | Limit sampling to top-k tokens | None |

## Controlling Generation Output

### Temperature Scaling

Temperature controls the "creativity" of the generated text by scaling the logits before they're converted to probabilities:

```python
logits = logits[:, -1, :] / temperature
```

| Temperature | Effect |
|-------------|--------|
| < 1.0 | More conservative, focused outputs |
| = 1.0 | Standard model predictions |
| > 1.0 | More diverse, surprising outputs |

### Sampling Methods

Two sampling approaches are available:

1. **Greedy sampling** (`do_sample=False`):
   ```python
   _, idx_next = torch.topk(probs, k=1, dim=-1)
   ```
   Always selects the most probable token.

2. **Probabilistic sampling** (`do_sample=True`):
   ```python
   idx_next = torch.multinomial(probs, num_samples=1)
   ```
   Randomly samples from the probability distribution, enabling variety in outputs.

### Top-k Filtering

Top-k filtering restricts sampling to only the k most likely next tokens:

```python
if top_k is not None:
    v, _ = torch.topk(logits, top_k)
    logits[logits < v[:, [-1]]] = -float('Inf')
```

This prevents the model from selecting unlikely tokens that might produce nonsensical output.

Sources: [makemore.py:429-457]()

## From Tokens to Text

The generated token indices are converted to readable text through the dataset's `decode` method:

```mermaid
flowchart LR
    A["Token Indices<br>[0, 4, 7, 12, 3]"] --> B["dataset.decode()"]
    B --> C["Map indices to characters<br>using itos dictionary"]
    C --> D["Join characters<br>into string"]
    D --> E["Human-readable text<br>'hello'"]
```

The decoding process:
1. Takes a sequence of token indices
2. Maps each index to its corresponding character using the dataset's `itos` (index-to-string) dictionary
3. Joins the characters into a readable string

Sources: [makemore.py:531-533](), [makemore.py:459-485]()

## Sample Categorization

After generating samples, makemore categorizes them to help evaluate the model:

```mermaid
flowchart TD
    A["Generated Text<br>Samples"] --> B{"In Training<br>Dataset?"}
    B -- "Yes" --> C["Training<br>Samples"]
    B -- "No" --> D{"In Test<br>Dataset?"}
    D -- "Yes" --> E["Test<br>Samples"]
    D -- "No" --> F["New<br>Samples"]
```

This categorization helps assess:
- **Memorization**: How much the model reproduces training examples
- **Generalization**: How well it produces examples similar to test data
- **Creativity**: Its ability to generate novel examples

The categorization is performed in the `print_samples()` function, which:
1. Generates the requested number of samples
2. Processes each sample (removing start tokens and cropping at stop tokens)
3. Decodes the token sequences to text
4. Checks if each sample exists in the training or test datasets
5. Prints the samples grouped by category

Sources: [makemore.py:459-485]()

## Using Text Generation

### Command-line Usage

To generate samples from a trained model:

```
python makemore.py --sample-only --work-dir <directory> [--top-k <k>]
```

Parameters:
- `--sample-only`: Flag to only generate samples without training
- `--work-dir`: Directory containing the trained model checkpoint
- `--top-k`: Optional parameter for top-k filtering (default: -1, meaning no filtering)

Example:
```
python makemore.py --sample-only --work-dir output --top-k 10
```

When using `--sample-only`, the system:
1. Loads the model from the specified directory
2. Generates 50 samples (hardcoded in the `print_samples` function)
3. Categorizes and displays the samples by group

Sources: [makemore.py:594-720](), [makemore.py:459-485]()

### During Training

During model training, samples are automatically generated every 200 steps:

```python
if step > 0 and step % 200 == 0:
    print_samples(num=10)
```

This provides visibility into how generation quality improves as training progresses.

Sources: [makemore.py:712-713]()

## Practical Tips

For best results when generating text:

1. **Model selection**: Different architectures have different generation characteristics:
   - **Bigram models**: Simple next-character prediction based only on previous character
   - **MLP models**: Use a fixed context window of previous characters
   - **RNN/GRU models**: Capture longer dependencies through recurrent state
   - **Transformer models**: Model complex patterns with attention mechanisms

2. **Temperature tuning**:
   - Start with temperature=1.0 
   - Lower (e.g., 0.7) for more predictable output
   - Higher (e.g., 1.3) for more creative but potentially less coherent output

3. **Top-k sampling**:
   - Values between 5-40 work well for most cases
   - Lower values (5-10) produce more "safe" output
   - Higher values allow more diversity

4. **Sample evaluation**:
   - A good model should produce a mix of training, test, and new samples
   - Too many training samples suggests memorization
   - Too many bizarre new samples suggests underfitting

Sources: [makemore.py:429-457](), [makemore.py:459-485](), [makemore.py:594-720]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [makemore.py](makemore.py)

</details>



This document provides a comprehensive guide to the command-line interface (CLI) of the makemore repository. It covers all available command-line arguments and options, explains how to use them effectively, and illustrates the interaction between the CLI and the rest of the system. For information about the text generation process itself, see [Text Generation](#6).

## Overview

The makemore CLI allows users to interact with the character-level language models implemented in the repository. Through the CLI, users can:

1. Train various model architectures (Bigram, MLP, RNN, GRU, BoW, or Transformer)
2. Configure model hyperparameters
3. Generate text samples from trained models
4. Control training and sampling processes

Sources: [makemore.py:594-599]()

## Basic Usage

### Training a Model

To train a model using the default settings (transformer model):

```bash
python makemore.py --input-file names.txt --work-dir output
```

Or using the shorthand flags:

```bash
python makemore.py -i names.txt -o output
```

### Generating Samples Only

To generate samples from an already trained model without performing any training:

```bash
python makemore.py -i names.txt -o output --sample-only
```

Sources: [makemore.py:657-659](), [README.md:34-42]()

## CLI Architecture

The diagram below shows how the CLI interfaces with the rest of the makemore system:

```mermaid
flowchart TD
    subgraph "CLI Layer"
        A["argparse.ArgumentParser"]
        B["Command Line Arguments"]
    end
    
    subgraph "Core Components"
        C["Dataset Creation"]
        D["Model Initialization"]
        E["Training Loop"]
        F["Sampling/Generation"]
    end
    
    subgraph "I/O Operations"
        G["Input Text File"]
        H["Model Checkpoints"]
        I["Generated Samples"]
    end
    
    B -->|"--input-file"| G
    B -->|"--work-dir"| H
    B -->|"--type"| D
    B -->|"--n-layer, --n-embd, etc."| D
    B -->|"--batch-size, --learning-rate"| E
    B -->|"--top-k"| F
    B -->|"--sample-only"| F
    
    G --> C
    C --> D
    D --> E
    E --> H
    H --> F
    F --> I
```

Sources: [makemore.py:594-719]()

## Command Line Arguments

The command-line arguments are organized into several categories:

### System and I/O Arguments

| Argument | Shorthand | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| `--input-file` | `-i` | str | `names.txt` | Input file with training examples (one per line) |
| `--work-dir` | `-o` | str | `out` | Output working directory for logs and model checkpoints |
| `--resume` | - | flag | `False` | Resume optimization from existing model in the work directory |
| `--sample-only` | - | flag | `False` | Sample from the model without training |
| `--num-workers` | `-n` | int | `4` | Number of data workers for both train/test |
| `--max-steps` | - | int | `-1` | Maximum number of optimization steps to run (-1 for infinite) |
| `--device` | - | str | `cpu` | Device to use for compute (e.g., `cpu`, `cuda`, `cuda:2`, `mps`) |
| `--seed` | - | int | `3407` | Random seed for reproducibility |

Sources: [makemore.py:598-606]()

### Model Configuration Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--type` | str | `transformer` | Model architecture to use (`bigram`, `mlp`, `rnn`, `gru`, `bow`, `transformer`) |
| `--n-layer` | int | `4` | Number of layers in the model |
| `--n-head` | int | `4` | Number of attention heads (for transformer model) |
| `--n-embd` | int | `64` | Number of feature channels in the model |
| `--n-embd2` | int | `64` | Number of feature channels elsewhere in the model |

Sources: [makemore.py:609-614]()

### Optimization Arguments

| Argument | Shorthand | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| `--batch-size` | `-b` | int | `32` | Batch size during optimization |
| `--learning-rate` | `-l` | float | `5e-4` | Learning rate |
| `--weight-decay` | `-w` | float | `0.01` | Weight decay for regularization |

Sources: [makemore.py:616-618]()

### Sampling Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--top-k` | int | `-1` | Top-k for sampling (-1 means no top-k restriction) |

Sources: [makemore.py:608]()

## User Interaction Flow

The diagram below illustrates the interaction flow between the user and the makemore system through the CLI:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "ArgumentParser" as AP
    participant "create_datasets" as CD
    participant "ModelConfig" as MC
    participant "Model" as M
    participant "Training Loop" as TL
    participant "generate" as G
    
    U->>AP: python makemore.py with args
    AP->>AP: Parse arguments
    
    alt Sample Only Mode
        AP->>M: Load model from checkpoint
        M->>G: Generate samples
        G->>U: Display generated samples
    else Training Mode
        AP->>CD: Create datasets from input file
        CD->>MC: Configure model parameters
        MC->>M: Initialize model
        
        loop Training Loop
            M->>TL: Forward/backward pass
            TL->>M: Update parameters
            
            alt Every 200 steps
                TL->>G: Generate samples
                G->>U: Display samples
            end
            
            alt Every 500 steps
                TL->>M: Evaluate model
                M->>AP: Save checkpoint if improved
            end
        end
    end
```

Sources: [makemore.py:594-719]()

## Common Command-Line Examples

### Training Different Model Architectures

```bash
# Train a bigram model
python makemore.py -i names.txt -o out_bigram --type bigram

# Train an MLP model
python makemore.py -i names.txt -o out_mlp --type mlp

# Train an RNN model
python makemore.py -i names.txt -o out_rnn --type rnn

# Train a GRU model
python makemore.py -i names.txt -o out_gru --type gru

# Train a Bag of Words model
python makemore.py -i names.txt -o out_bow --type bow

# Train a transformer model (default)
python makemore.py -i names.txt -o out_transformer --type transformer
```

Sources: [makemore.py:638-651]()

### Configuring Model Size

```bash
# Train a larger transformer model
python makemore.py -i names.txt -o out_large --type transformer --n-layer 8 --n-head 8 --n-embd 128 --n-embd2 128

# Train a smaller, faster model
python makemore.py -i names.txt -o out_small --type transformer --n-layer 2 --n-head 2 --n-embd 32 --n-embd2 32
```

Sources: [makemore.py:634-637]()

### Adjusting Training Parameters

```bash
# Train with a larger batch size
python makemore.py -i names.txt -o out_big_batch -b 128

# Train with a different learning rate
python makemore.py -i names.txt -o out_lr -l 1e-3

# Train for a specific number of steps
python makemore.py -i names.txt -o out_steps --max-steps 10000
```

Sources: [makemore.py:616-618](), [makemore.py:605]()

### GPU Training

```bash
# Train on the first CUDA GPU
python makemore.py -i names.txt -o out_gpu --device cuda

# Train on a specific GPU
python makemore.py -i names.txt -o out_gpu2 --device cuda:1

# Train on Apple Silicon (M1/M2)
python makemore.py -i names.txt -o out_mps --device mps
```

Sources: [makemore.py:606]()

## CLI Implementation Details

The CLI is implemented using Python's `argparse` library and is defined in the main section of `makemore.py`. The argument parser is created and configured at lines 597-618, and the parsed arguments are used throughout the training and sampling process.

```mermaid
classDiagram
    class "argparse.ArgumentParser" {
        +add_argument()
        +parse_args()
    }
    
    class "args" {
        +input_file: str
        +work_dir: str
        +resume: bool
        +sample_only: bool
        +num_workers: int
        +max_steps: int
        +device: str
        +seed: int
        +top_k: int
        +type: str
        +n_layer: int
        +n_head: int
        +n_embd: int
        +n_embd2: int
        +batch_size: int
        +learning_rate: float
        +weight_decay: float
    }
    
    class "ModelConfig" {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_embd: int
        +n_embd2: int
        +n_head: int
    }
    
    "argparse.ArgumentParser" --> "args": creates
    "args" --> "ModelConfig": configures
```

Sources: [makemore.py:597-619](), [makemore.py:32-40]()

## CLI Execution Flow

When `makemore.py` is executed, the CLI follows a specific flow depending on the provided arguments:

1. Parse command-line arguments
2. Set up the system (random seed, working directory, TensorBoard)
3. Create datasets from the input file
4. Initialize the model based on type and configuration
5. If `--resume` or `--sample-only` is specified, load the model from the checkpoint
6. If `--sample-only` is specified, generate samples and exit
7. Otherwise, enter the training loop:
   - Train the model
   - Periodically evaluate the model and save checkpoints
   - Periodically generate and display samples

Sources: [makemore.py:594-719]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms of the makemore repository, attribution requirements, and references to academic works that informed its development. For information about using the software, see [Getting Started](#2).

## License Terms

Makemore is distributed under the MIT License, one of the most permissive open-source licenses available.

### MIT License Details

The full text of the license can be found in the [LICENSE:1-21]() file in the repository. The license grants:

- Permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software
- Freedom to deal with the software without restriction
- No warranty of any kind

The only requirement is that the original copyright notice and permission notice must be included in all copies or substantial portions of the software.

```mermaid
flowchart TD
    A["MIT License"] --> B["Permissions"]
    A --> C["Requirements"]
    A --> D["Limitations"]
    
    B --> B1["Use"]
    B --> B2["Copy"]
    B --> B3["Modify"]
    B --> B4["Distribute"]
    B --> B5["Sublicense"]
    B --> B6["Sell copies"]
    
    C --> C1["Include Copyright Notice"]
    C --> C2["Include License Text"]
    
    D --> D1["No Warranty"]
    D --> D2["No Liability"]
```

Sources: [LICENSE:1-21]()

### Copyright Holder

The copyright for makemore is held by Andrej Karpathy (2022) as specified in the LICENSE file.

## Proper Attribution

When using or referencing makemore in your own projects, the following attribution approaches are recommended:

### Code Attribution

When incorporating makemore code into your project, you must include the original MIT License text and copyright notice as per the license requirements.

### Repository Citation

When citing makemore in academic work, you may use the following format:

```
Karpathy, A. (2022). makemore [Computer software]. Retrieved from https://github.com/karpathy/makemore
```

## Relationship to Codebase Components

The MIT License applies to all components of the makemore repository, including all model implementations.

```mermaid
flowchart LR
    A["LICENSE file"] --> B["makemore.py"]
    
    B --> M1["Bigram Model"]
    B --> M2["MLP Model"]
    B --> M3["CNN Model"]
    B --> M4["RNN & GRU Models"]
    B --> M5["Transformer Model"]
    
    A -.-> M1
    A -.-> M2
    A -.-> M3
    A -.-> M4
    A -.-> M5
```

Sources: [LICENSE:1-21](), [README.md:9-16]()

## Academic References

Makemore acknowledges several key academic papers that informed its implementation. These references are valuable for understanding the theoretical foundations of the model architectures.

### Referenced Academic Works

The implementation of makemore draws from multiple academic papers, which are cited in the [README.md:9-16](). The chart below shows which papers informed each model architecture in the codebase:

```mermaid
graph TD
    subgraph "Code Entities"
        C1["makemore.py: Bigram"]
        C2["makemore.py: MLP"]
        C3["makemore.py: CNN"]
        C4["makemore.py: RNN"]
        C5["makemore.py: LSTM"]
        C6["makemore.py: GRU"]
        C7["makemore.py: Transformer"]
    end
    
    subgraph "Academic Publications"
        P1["Bengio et al. 2003"]
        P2["DeepMind WaveNet 2016"]
        P3["Mikolov et al. 2010"]
        P4["Graves et al. 2014"]
        P5["Kyunghyun Cho et al. 2014"]
        P6["Vaswani et al. 2017"]
    end
    
    C2 --- P1
    C3 --- P2
    C4 --- P3
    C5 --- P4
    C6 --- P5
    C7 --- P6
```

Sources: [README.md:9-16]()

## Full Paper Citations

For those interested in exploring the academic foundations of makemore, here are the complete citations for the papers referenced in the README:

| Model | Paper Citation |
|-------|----------------|
| MLP | Bengio, Y., Ducharme, R., Vincent, P., & Jauvin, C. (2003). A neural probabilistic language model. Journal of Machine Learning Research, 3, 1137-1155. |
| CNN | Oord, A. V. D., et al. (2016). WaveNet: A generative model for raw audio. arXiv preprint arXiv:1609.03499. |
| RNN | Mikolov, T., et al. (2010). Recurrent neural network based language model. Proceedings of Interspeech. |
| LSTM | Graves, A. (2014). Generating sequences with recurrent neural networks. arXiv preprint arXiv:1308.0850. |
| GRU | Cho, K., et al. (2014). Learning phrase representations using RNN encoder-decoder for statistical machine translation. arXiv preprint arXiv:1409.1259. |
| Transformer | Vaswani, A., et al. (2017). Attention is all you need. Advances in Neural Information Processing Systems. |

Sources: [README.md:9-16]()

## Attribution Requirements Summary

The following table summarizes what is required vs. permitted when using makemore:

| Action | Status | Notes |
|--------|--------|-------|
| Commercial use | Permitted | You may use makemore in commercial projects |
| Modification | Permitted | You may modify the code |
| Distribution | Permitted | You may distribute original or modified versions |
| Private use | Permitted | You may use it privately |
| Include license | Required | You must include the original license text |
| Include copyright notice | Required | You must include the copyright notice |
| State changes | Not required | You don't need to document your changes |
| Provide warranty | Not required | No warranty is provided or required |

Sources: [LICENSE:1-21]()

## Educational Purpose

As noted in [README.md:6](), makemore is "mostly intended for educational purposes." While the MIT License permits commercial use, users should be aware of this primary educational intent.