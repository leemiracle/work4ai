<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 3 Model Architectures · fetched 2026-11-26 -->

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

