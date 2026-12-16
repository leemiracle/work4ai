<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 2 Core Model Architecture · fetched 2026-11-19 -->

# Core Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modeling.py](modeling.py)
- [modeling_test.py](modeling_test.py)
- [requirements.txt](requirements.txt)

</details>



This page documents the architecture of the BERT (Bidirectional Encoder Representations from Transformers) model, focusing on the internal components, configurations, and interaction patterns that comprise the core model implementation. For information about tokenization and text processing, see [Text Processing and Tokenization](#3), and for using the pre-trained models, see [Fine-tuning BERT](#4).

## Overview

BERT is a transformer-based language model designed to pre-train deep bidirectional representations from unlabeled text. The core architecture is implemented in the `modeling.py` file, which defines the transformer encoder stack and associated components. The model follows the original Transformer architecture described in "Attention is All You Need" with specific modifications for bidirectional representation learning.

```mermaid
flowchart TD
    A["Input Ids"] --> B["Embedding Layer"]
    C["Token Type Ids"] --> B
    B --> D["Transformer Encoder Stack"]
    E["Input Mask"] --> F["Attention Mask"]
    F --> D
    D --> G["Sequence Output"]
    G --> H["Pooled Output"]
    
    G -->|"Token-level tasks"| I["Token Predictions"]
    H -->|"Sequence-level tasks"| J["Sequence Classification"]
```

Sources: [modeling.py:107-233]()

## Configuration System

The BERT model is configured through the `BertConfig` class, which specifies the hyperparameters that define the model architecture, size, and behavior.

### BertConfig Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocab_size` | *required* | Size of the vocabulary |
| `hidden_size` | 768 | Dimension of hidden layers |
| `num_hidden_layers` | 12 | Number of transformer layers |
| `num_attention_heads` | 12 | Number of attention heads |
| `intermediate_size` | 3072 | Size of feed-forward layer |
| `hidden_act` | "gelu" | Activation function |
| `hidden_dropout_prob` | 0.1 | Dropout probability |
| `attention_probs_dropout_prob` | 0.1 | Attention dropout probability |
| `max_position_embeddings` | 512 | Maximum sequence length |
| `type_vocab_size` | 16 | Size of token type vocabulary |
| `initializer_range` | 0.02 | Initializer standard deviation |

The configuration can be loaded from or saved to JSON files using `from_json_file()` and `to_json_string()` methods respectively.

```python
# Example configuration for BERT-Base
config = modeling.BertConfig(
    vocab_size=30522,
    hidden_size=768,
    num_hidden_layers=12,
    num_attention_heads=12,
    intermediate_size=3072
)
```

Sources: [modeling.py:31-104]()

## Model Components

The BERT model consists of several key components that work together to process input text and generate contextual representations.

### BertModel Class

The `BertModel` class is the main implementation of the BERT architecture. It takes input IDs, input masks, and token type IDs, and outputs contextual embeddings that can be used for various downstream tasks.

```mermaid
classDiagram
    class BertModel {
        +embedding_output
        +sequence_output
        +pooled_output
        +all_encoder_layers
        +get_pooled_output()
        +get_sequence_output()
        +get_all_encoder_layers()
        +get_embedding_output()
        +get_embedding_table()
    }
    
    BertModel --> "1" BertConfig : uses
    BertModel --> "N" TransformerLayers : contains
    BertModel --> "1" EmbeddingLayer : contains
    BertModel --> "1" PoolerLayer : contains
```

Sources: [modeling.py:107-261]()

### Embedding System

The embedding system in BERT consists of three types of embeddings that are summed together:

1. **Token Embeddings**: Represent the meaning of each token in the vocabulary
2. **Position Embeddings**: Capture the position of each token in the sequence
3. **Token Type Embeddings**: Distinguish between different segments in the input

```mermaid
flowchart LR
    A["Input IDs"] --> B["Word Embeddings"]
    C["Position"] --> D["Position Embeddings"]
    E["Token Types"] --> F["Token Type Embeddings"]
    
    B --> G["Sum"]
    D --> G
    F --> G
    
    G --> H["Layer Normalization"]
    H --> I["Dropout"]
    I --> J["Embedding Output"]
```

The embedding process is implemented in the `embedding_lookup()` and `embedding_postprocessor()` functions.

Sources: [modeling.py:174-194](), [modeling.py:380-521]()

### Transformer Encoder

The transformer encoder is the core of the BERT model, consisting of multiple transformer layers, each containing a multi-head self-attention mechanism and a feed-forward network.

```mermaid
flowchart TD
    A["Input Tensor"] --> B["Multi-Head Attention"]
    B --> C["Attention Output"]
    C --> D["Add & Normalize"]
    A -->|"Residual Connection"| D
    
    D --> E["Feed-Forward Network"]
    E --> F["Add & Normalize"]
    D -->|"Residual Connection"| F
    
    F --> G["Layer Output"]
    
    subgraph "Transformer Layer"
        B
        C
        D
        E
        F
    end
```

The transformer model is implemented in the `transformer_model()` function, which stacks multiple layers, each with two residual connections and layer normalization operations.

Sources: [modeling.py:754-892]()

### Multi-Head Attention

The multi-head attention mechanism allows the model to attend to information from different representation subspaces at different positions.

```mermaid
flowchart TD
    A["Input Tensor"] --> B["Linear Projection: Query"]
    A --> C["Linear Projection: Key"]
    A --> D["Linear Projection: Value"]
    
    B --> E["Split into Heads"]
    C --> F["Split into Heads"]
    D --> G["Split into Heads"]
    
    E --> H["Scaled Dot-Product Attention"]
    F --> H
    G --> I["Weighted Values"]
    H --> I
    
    I --> J["Concatenate Heads"]
    J --> K["Linear Projection: Output"]
```

The attention mechanism is implemented in the `attention_layer()` function, which computes queries, keys, and values, applies scaled dot-product attention, and combines the results.

Sources: [modeling.py:558-751]()

## Model Outputs

The BERT model produces several outputs that can be used for different downstream tasks:

### 1. Sequence Output

The sequence output is the final hidden state of the transformer encoder, with a shape of `[batch_size, seq_length, hidden_size]`. This output contains contextual embeddings for each token in the sequence and is typically used for token-level tasks like named entity recognition or question answering.

```python
# Access the sequence output
sequence_output = model.get_sequence_output()
```

### 2. Pooled Output

The pooled output is a fixed-dimensional representation of the entire sequence, obtained by applying a linear layer and tanh activation to the first token (the [CLS] token) of the sequence output. It has a shape of `[batch_size, hidden_size]` and is typically used for sequence-level classification tasks.

```python
# Access the pooled output
pooled_output = model.get_pooled_output()
```

### 3. All Encoder Layers

For some applications, it might be useful to access the hidden states from all transformer layers. The `get_all_encoder_layers()` method returns a list of tensors, each with shape `[batch_size, seq_length, hidden_size]`.

Sources: [modeling.py:234-261]()

## Activation Functions

BERT uses the GELU (Gaussian Error Linear Unit) activation function as its default non-linear activation. The GELU function is a smoother version of ReLU that incorporates elements from the Gaussian cumulative distribution function.

```python
def gelu(x):
  cdf = 0.5 * (1.0 + tf.tanh((np.sqrt(2 / np.pi) * (x + 0.044715 * tf.pow(x, 3)))))
  return x * cdf
```

The activation function for the transformer can be specified in the `hidden_act` parameter of the `BertConfig` class. The supported activation functions are:
- "gelu" (default)
- "relu"
- "tanh"
- "linear" (no activation)

Sources: [modeling.py:264-314]()

## Standard Model Configurations

BERT is typically used in two standard configurations:

### BERT-Base

```python
BERT_BASE_CONFIG = {
    "vocab_size": 30522,
    "hidden_size": 768,
    "num_hidden_layers": 12,
    "num_attention_heads": 12,
    "intermediate_size": 3072,
    "hidden_act": "gelu",
    "hidden_dropout_prob": 0.1,
    "attention_probs_dropout_prob": 0.1,
    "max_position_embeddings": 512,
    "type_vocab_size": 16,
    "initializer_range": 0.02
}
```

### BERT-Large

```python
BERT_LARGE_CONFIG = {
    "vocab_size": 30522,
    "hidden_size": 1024,
    "num_hidden_layers": 24,
    "num_attention_heads": 16,
    "intermediate_size": 4096,
    "hidden_act": "gelu",
    "hidden_dropout_prob": 0.1,
    "attention_probs_dropout_prob": 0.1,
    "max_position_embeddings": 512,
    "type_vocab_size": 16,
    "initializer_range": 0.02
}
```

Sources: [modeling.py:31-80]()

## Detailed Architecture Flow

Below is a comprehensive diagram showing the flow of data through the BERT model architecture:

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Input IDs"] 
        M["Input Mask"]
        T["Token Type IDs"]
    end
    
    subgraph "Embedding Layer"
        A --> WE["Word Embeddings"]
        T --> TE["Token Type Embeddings"]
        PE["Position Embeddings"]
        
        WE --> SE["Sum Embeddings"]
        TE --> SE
        PE --> SE
        
        SE --> LN1["Layer Norm"]
        LN1 --> D1["Dropout"]
    end
    
    M --> AM["Attention Mask"]
    D1 --> TL["Transformer Layers"]
    AM --> TL
    
    subgraph "Transformer Layers"
        TL --> L1["Layer 1"]
        L1 --> L2["Layer 2"]
        L2 --> L3["..."]
        L3 --> Ln["Layer n"]
        
        subgraph "Layer Structure" 
            SL["Layer Input"] --> SA["Self-Attention"]
            SA --> AD1["Add & Norm"]
            SL -->|"Residual"| AD1
            
            AD1 --> FF["Feed-Forward"]
            FF --> AD2["Add & Norm"]
            AD1 -->|"Residual"| AD2
        end
    end
    
    Ln --> SO["Sequence Output"]
    SO --> FT["First Token ([CLS])"]
    FT --> DL["Dense Layer"]
    DL --> TA["Tanh Activation"]
    TA --> PO["Pooled Output"]
    
    subgraph "Outputs"
        SO
        PO
    end
```

Sources: [modeling.py:131-232](), [modeling.py:754-892]()

## Usage Example

Below is a simplified example of how to instantiate a BERT model:

```python
# Create a BERT configuration
config = modeling.BertConfig(
    vocab_size=32000,
    hidden_size=768,
    num_hidden_layers=12,
    num_attention_heads=12,
    intermediate_size=3072
)

# Create placeholders for inputs
input_ids = tf.placeholder(tf.int32, shape=[None, max_seq_length])
input_mask = tf.placeholder(tf.int32, shape=[None, max_seq_length])
token_type_ids = tf.placeholder(tf.int32, shape=[None, max_seq_length])

# Instantiate the BERT model
model = modeling.BertModel(
    config=config,
    is_training=True,
    input_ids=input_ids,
    input_mask=input_mask,
    token_type_ids=token_type_ids
)

# Access the outputs
sequence_output = model.get_sequence_output()  # [batch_size, seq_length, hidden_size]
pooled_output = model.get_pooled_output()      # [batch_size, hidden_size]
```

Sources: [modeling.py:107-129](), [modeling.py:234-261]()

## Internal Functions

The BERT implementation includes several utility functions that are used internally:

| Function | Purpose |
|----------|---------|
| `get_shape_list()` | Retrieves tensor shape, preferring static dimensions |
| `reshape_to_matrix()` | Reshapes a tensor to a 2D matrix |
| `reshape_from_matrix()` | Reshapes a matrix back to its original shape |
| `create_initializer()` | Creates a truncated normal initializer |
| `dropout()` | Applies dropout to input tensor |
| `layer_norm()` | Applies layer normalization |
| `layer_norm_and_dropout()` | Combines layer normalization and dropout |
| `create_attention_mask_from_input_mask()` | Converts input mask to attention mask |

These utility functions handle common operations needed throughout the model implementation.

Sources: [modeling.py:344-555](), [modeling.py:895-986]()

---

