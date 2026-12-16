<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · page 2 ALBERT Model Architecture · fetched 2026-11-24 -->

# ALBERT Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [modeling.py](modeling.py)
- [modeling_test.py](modeling_test.py)

</details>



## Purpose and Scope

This document describes the architecture of ALBERT (A Lite BERT), focusing on its core components and parameter-reduction techniques. ALBERT is a variant of BERT that achieves better parameter efficiency while maintaining or improving performance. This page covers the internal model architecture - for information about fine-tuning ALBERT on downstream tasks, see [Fine-tuning Systems](#4), and for pre-training, see [Pre-training Pipeline](#3).

## Introduction to ALBERT

ALBERT is a transformer-based neural network architecture that modifies BERT to address parameter inefficiency. It introduces two key parameter-reduction techniques:

1. **Factorized Embedding Parameterization**: Separates the size of the embedding layer from the hidden layer
2. **Cross-layer Parameter Sharing**: Shares parameters across layers to reduce model size

These techniques allow ALBERT to scale to larger configurations while using fewer parameters than the original BERT model.

Sources: [README.md:48-51](), [modeling.py:15-18]()

## High-Level Architecture Overview

```mermaid
flowchart TD
    Input["Input Tokens"] --> Embeddings["Embedding Layer"]
    Embeddings --> Encoder["Transformer Encoder"]
    Encoder --> Pooler["Pooler Layer"]
    
    subgraph "AlbertModel Class"
        Embeddings
        Encoder
        Pooler
    end
    
    Embeddings -.- E_desc["Factorized Embedding Layer
    (embedding_size < hidden_size)"]
    
    Encoder -.- T_desc["Transformer with
    Parameter Sharing"]

    Input --> id1["input_ids"]
    Input --> id2["input_mask (optional)"]
    Input --> id3["token_type_ids (optional)"]
    
    Pooler --> op1["sequence_output"]
    Pooler --> op2["pooled_output"]
```

The ALBERT model consists of three main components:
1. **Embedding Layer**: Converts input tokens into vector representations
2. **Transformer Encoder**: Processes the embeddings through multiple transformer layers
3. **Pooler Layer**: Produces final representations for downstream tasks

Sources: [modeling.py:128-296]()

## Configuration System

ALBERT's architecture is controlled by `AlbertConfig`, which defines all hyperparameters for the model:

```mermaid
classDiagram
    class AlbertConfig {
        +int vocab_size
        +int embedding_size
        +int hidden_size
        +int num_hidden_layers
        +int num_hidden_groups
        +int num_attention_heads
        +int intermediate_size
        +int inner_group_num
        +string hidden_act
        +float hidden_dropout_prob
        +float attention_probs_dropout_prob
        +int max_position_embeddings
        +int type_vocab_size
        +float initializer_range
        +from_dict()
        +from_json_file()
        +to_dict()
        +to_json_string()
    }
```

The default configuration matches the `albert_xxlarge` model. The config determines all aspects of model behavior, from embedding dimensionality to the number of attention heads.

ALBERT offers four standard model sizes with pre-trained weights:

| Model | Hidden Size | Embedding Size | Layers | Parameters |
|-------|------------|---------------|--------|------------|
| Base  | 768        | 128           | 12     | 12M        |
| Large | 1024       | 128           | 24     | 18M        |
| xLarge| 2048       | 128           | 24     | 60M        |
| xxLarge| 4096      | 128           | 12     | 235M       |

Sources: [modeling.py:36-125](), [README.md:92-99]()

## Parameter-Reduction Techniques

### Factorized Embedding Parameterization

```mermaid
flowchart LR
    subgraph "BERT Embedding"
        B_Input["Input IDs"] --> B_Embed["Word Embeddings
        (size = hidden_size)"]
    end
    
    subgraph "ALBERT Embedding"
        A_Input["Input IDs"] --> A_Embed["Word Embeddings
        (size = embedding_size)"]
        A_Embed --> A_Project["Project to hidden_size
        via transformer"]
    end
```

Unlike BERT, which uses the same size for both embedding and hidden dimensions, ALBERT factorizes the embedding parameters by:

1. Using a smaller embedding size (`embedding_size`, e.g., 128)
2. Projecting to a larger hidden dimension (`hidden_size`, e.g., 768-4096)

This significantly reduces parameters since vocabulary embeddings are typically large (30K+ words).

In the code, this is implemented in the `embedding_lookup` function and the transformer's initial input mapping.

Sources: [modeling.py:480-525](), [modeling.py:1083-1086]()

### Cross-Layer Parameter Sharing

```mermaid
flowchart TD
    subgraph "BERT Transformer"
        B_Input["Input"] --> B_L1["Layer 1
        (Unique Parameters)"]
        B_L1 --> B_L2["Layer 2
        (Unique Parameters)"]
        B_L2 --> B_L3["..."]
        B_L3 --> B_L12["Layer 12
        (Unique Parameters)"]
    end
    
    subgraph "ALBERT Transformer"
        A_Input["Input"] --> A_G1["Group 1
        (Shared Parameters)"]
        A_G1 --> A_G1_1["Layer 1.1"]
        A_G1 --> A_G1_2["Layer 1.2"]
        A_G1 --> A_G1_3["..."]
        
        A_G1_3 --> A_G2["Group 2
        (Shared Parameters)"]
        A_G2 --> A_G2_1["Layer 2.1"]
        A_G2 --> A_G2_2["Layer 2.2"]
        A_G2 --> A_G2_3["..."]
    end
```

ALBERT shares parameters across layers to further reduce model size. This sharing is controlled by:

1. `num_hidden_groups`: Number of groups for hidden layers; parameters within a group are shared
2. `inner_group_num`: Number of inner repetitions of attention and feed-forward networks in each group

When `num_hidden_groups = 1`, all layers share the same parameters. When `num_hidden_groups = num_hidden_layers`, no parameter sharing occurs (like BERT).

Sources: [modeling.py:1018-1114](), [modeling.py:1091-1110]()

## Core Components

### Embedding Layer

```mermaid
flowchart TD
    I_ids["input_ids"] --> WordEmbed["word_embeddings
    (vocab_size × embedding_size)"]
    
    I_type["token_type_ids"] --> TypeEmbed["token_type_embeddings
    (type_vocab_size × hidden_size)"]
    
    position --> PosEmbed["position_embeddings
    (max_position_embeddings × hidden_size)"]
    
    WordEmbed --> WordEmbedOut["word_embedding_output
    (batch_size × seq_length × embedding_size)"]
    
    WordEmbedOut --> Encoder["transformer_model()"]
    TypeEmbed --> Add("+")
    PosEmbed --> Add
    
    Add --> LayerNorm["layer_norm()"] --> Dropout["dropout()"] --> EmbedOut["embedding_output"]
    
    EmbedOut --> Encoder
```

The embedding layer consists of three components:

1. **Word Embeddings**: Maps token IDs to vectors of size `embedding_size` (smaller than `hidden_size`)
2. **Position Embeddings**: Adds position information (up to `max_position_embeddings`, default 512)
3. **Token Type Embeddings**: Distinguishes between different segments (e.g., question vs answer)

The word embeddings are factorized (smaller dimension), while position and token type embeddings match the hidden size.

Sources: [modeling.py:195-220](), [modeling.py:480-525](), [modeling.py:528-628]()

### Transformer Encoder

```mermaid
flowchart TD
    Input["embedding_output"] --> Map["Map to hidden_size
    (if embedding_size != hidden_size)"]
    
    Map --> L1["Layer Group 1"]
    L1 --> L2["Layer Group 2"]
    L2 --> Ldots["..."]
    Ldots --> LN["Layer Group N"]
    
    subgraph "attention_ffn_block()"
        A_Input["Layer Input"] --> SelfAttention["Self-Attention"]
        SelfAttention --> Add1(("+"))
        A_Input --> Add1
        Add1 --> LN1["Layer Norm"]
        
        LN1 --> FFN["Feed-Forward Network"]
        FFN --> Add2(("+"))
        LN1 --> Add2
        Add2 --> LN2["Layer Norm"]
        LN2 --> A_Output["Layer Output"]
    end
    
    LN --> Output["all_encoder_layers"]
```

The transformer encoder consists of multiple layer groups, each containing:

1. **Multi-head Self-Attention**: Processes each token in context of all other tokens
2. **Feed-Forward Network**: Applies non-linear transformations to the attention outputs
3. **Residual Connections and Layer Normalization**: Stabilizes training

Parameters are shared within each group according to the `num_hidden_groups` and `inner_group_num` configuration.

Sources: [modeling.py:934-1015](), [modeling.py:1018-1114]()

### Self-Attention Mechanism

```mermaid
flowchart TD
    Input["from_tensor / to_tensor"] --> Query["Query Projection
    dense_layer_3d()"]
    Input --> Key["Key Projection
    dense_layer_3d()"]
    Input --> Value["Value Projection
    dense_layer_3d()"]
    
    Query --> Reshape["Reshape to
    [batch, heads, seq_len, head_size]"]
    Key --> Reshape
    Value --> Reshape
    
    Reshape --> Attention["dot_product_attention()
    Q·K^T / sqrt(d_k)"]
    
    Mask["attention_mask"] --> Attention
    
    Attention --> AttOutput["Attention Output"]
    AttOutput --> Project["Project to hidden_size
    dense_layer_3d_proj()"]
    
    Project --> Output["attention_output"]
```

The self-attention mechanism follows the standard transformer approach:

1. Project inputs to query, key, and value vectors
2. Compute scaled dot-product attention scores
3. Apply attention mask if provided
4. Apply softmax and dropout
5. Multiply attention weights with value vectors
6. Project back to hidden dimension

ALBERT uses `num_attention_heads` separate attention heads, each with dimension `hidden_size / num_attention_heads`.

Sources: [modeling.py:790-833](), [modeling.py:837-931]()

### Pooler Layer

```mermaid
flowchart LR
    SeqOutput["sequence_output
    [batch_size, seq_length, hidden_size]"] --> FirstToken["Extract First Token
    (CLS token)"]
    
    FirstToken --> Dense["Dense Layer
    tf.layers.dense()"]
    
    Dense --> Tanh["tanh Activation"] --> PooledOutput["pooled_output
    [batch_size, hidden_size]"]
```

The pooler layer processes the final hidden state of the first token (the [CLS] token) to create a fixed-size representation of the entire input sequence:

1. Extract the first token's vector from the sequence output
2. Apply a dense layer with tanh activation
3. Output the result as the pooled representation

This pooled output is typically used for classification tasks.

Sources: [modeling.py:247-255]()

## Initialization and Interaction

```mermaid
sequenceDiagram
    participant Client
    participant AlbertConfig
    participant AlbertModel
    participant Embedding
    participant Transformer
    participant Pooler
    
    Client->>AlbertConfig: Create config
    Client->>AlbertModel: Create model with config
    AlbertModel->>Embedding: Initialize embedding layers
    Embedding->>AlbertModel: Return embedding_output
    AlbertModel->>Transformer: Process embeddings
    Transformer->>AlbertModel: Return sequence_output
    AlbertModel->>Pooler: Process first token
    Pooler->>AlbertModel: Return pooled_output
    AlbertModel->>Client: Return representations
```

A typical usage flow:

1. Create an `AlbertConfig` instance with desired hyperparameters
2. Instantiate `AlbertModel` with the config and input tensors
3. Retrieve the outputs using getter methods:
   - `get_embedding_output()`: Returns the embedding layer output
   - `get_sequence_output()`: Returns the final encoder layer output
   - `get_pooled_output()`: Returns the pooled representation
   - `get_all_encoder_layers()`: Returns outputs from all encoder layers

Sources: [modeling.py:152-296](), [modeling_test.py:75-117]()

## Available Model Sizes and Performance Characteristics

ALBERT comes in four standard sizes with different computational and memory requirements:

| Model | Parameter Count | Notes |
|-------|----------------|-------|
| base  | 12M | Good balance of size and performance |
| large | 18M | Stronger performance with minimal parameter increase |
| xlarge | 60M | Much stronger performance with moderate parameter increase |
| xxlarge | 235M | Best performance, significant computational requirements |

Despite having fewer parameters than comparable BERT models, ALBERT often achieves better results on benchmarks like GLUE, SQuAD, and RACE due to its more efficient architecture.

Sources: [README.md:67-89]()

## Implementation Notes

- ALBERT uses TensorFlow for implementation, with support for both TPU and GPU training
- The implementation supports optional use of einsum operations for more efficient matrix operations
- Dropout is applied only during training (controlled by the `is_training` flag)
- The model supports TF-Hub loading via module handles

Sources: [modeling.py:152-184](), [README.md:100-121]()

---

