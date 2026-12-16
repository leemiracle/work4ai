<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · page 4 Model Architecture · fetched 2026-11-24 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/modeling.py](model/modeling.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This page documents the model architecture of ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately). ELECTRA is a transformer-based language model that uses a novel pre-training approach with a generator-discriminator framework for more efficient learning. For information about the pre-training process itself, see [Pre-training Pipeline](#2).

## Overview of ELECTRA Architecture

ELECTRA uses a unique pre-training approach that differs from masked language modeling methods like BERT. Instead of directly predicting masked tokens, ELECTRA trains two models simultaneously:

1. **Generator**: A masked language model that predicts masked tokens in the input
2. **Discriminator**: A model that predicts whether each token in the input was replaced by the generator or is original

```mermaid
flowchart LR
    subgraph "ELECTRA Architecture"
        A["Input Tokens"] --> B["Generator"]
        A --> D["Discriminator"]
        B -->|"Replaced Tokens"| C["Corrupted Sequence"]
        C --> D
        D -->|"Real/Fake Classification"| E["Token Classification"]
    end
```

Sources: [run_pretraining.py:36-218](), [model/modeling.py:112-296]()

## Core Transformer Architecture

ELECTRA builds upon the BERT architecture, using the same transformer encoder structure. The core architecture consists of:

```mermaid
flowchart TD
    subgraph "ELECTRA Transformer Architecture"
        A["Input Tokens"] --> B["Embedding Layer"]
        B --> C["Transformer Encoder"]
        C --> D["Output Representations"]
        
        subgraph "Embedding Layer"
            E["Token\nEmbeddings"] 
            F["Position\nEmbeddings"]
            G["Segment\nEmbeddings"]
            E & F & G --> H["Layer Normalization"]
        end
        
        subgraph "Transformer Encoder Layers 1...N"
            I["Multi-Head\nSelf Attention"]
            J["Feed Forward\nNetwork"]
            I --> K["Add & Norm"]
            K --> J
            J --> L["Add & Norm"]
        end
        
        B --- E
        C --- I
    end
```

Sources: [model/modeling.py:793-927](), [model/modeling.py:136-296]()

### BertConfig Parameters

The model architecture is configured using the `BertConfig` class, which allows for customization of various model dimensions and hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| vocab_size | Size of the vocabulary | - |
| hidden_size | Size of the hidden layers | 768 |
| num_hidden_layers | Number of transformer layers | 12 |
| num_attention_heads | Number of attention heads | 12 |
| intermediate_size | Size of feed-forward layers | 3072 |
| hidden_act | Activation function | "gelu" |
| hidden_dropout_prob | Dropout rate for hidden layers | 0.1 |
| attention_probs_dropout_prob | Dropout rate for attention probabilities | 0.1 |
| max_position_embeddings | Maximum sequence length | 512 |
| type_vocab_size | Number of segment types | 2 |
| initializer_range | Initialization range | 0.02 |

Sources: [model/modeling.py:36-86]()

## ELECTRA Generator-Discriminator Framework

The defining feature of ELECTRA is its generator-discriminator architecture for pre-training. This section details how these components are implemented and interact.

```mermaid
flowchart TD
    subgraph "PretrainingModel"
        A["Input Features"] --> B["Masked Inputs"]
        B --> C["Generator"]
        C --> D["Token Replacement"]
        D --> E["Fake Data"]
        E --> F["Discriminator"]
        F --> G["Real/Fake Classification"]
    end
    
    subgraph "Generator Options"
        H["Uniform Generator"]
        I["Small Generator"]
        J["Full-Sized Generator"]
        K["Two-Tower Generator"]
    end
    
    C --- H & I & J & K
```

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:220-241]()

### Generator Architecture

ELECTRA supports multiple generator configurations:

1. **Uniform Generator**: A baseline that samples replacements uniformly from the vocabulary
2. **Small Generator**: A smaller transformer model (fewer layers, smaller hidden size)
3. **Full-Sized Generator**: Using the same size as the discriminator
4. **Two-Tower Generator**: A specialized architecture for bidirectional context modeling

The generator size is typically a fraction of the discriminator size, configured by:
- `generator_hidden_size`: Fraction of the discriminator's hidden size (default is smaller)
- `generator_layers`: Fraction of the discriminator's layers

```mermaid
flowchart LR
    subgraph "Generator Architecture Options"
        A["BertConfig"] --> B["get_generator_config()"]
        B --> C["Sized Generator"]
        D["Input Tokens"] --> E["build_transformer()"]
        E --> F["BertModel"]
        F --> G["get_masked_lm_output()"]
        G --> H["Token Predictions"]
    end
```

Sources: [run_pretraining.py:338-348](), [run_pretraining.py:80-93](), [run_pretraining.py:164-181]()

### Discriminator Architecture

The discriminator uses the full-sized BERT architecture and is trained to classify whether each token in the input sequence is original or has been replaced by the generator:

```mermaid
flowchart TD
    subgraph "Discriminator"
        A["Input with Replaced Tokens"] --> B["BERT Encoder"]
        B --> C["get_sequence_output()"]
        C --> D["Dense Layer + Activation"]
        D --> E["Token Classification Layer"]
        E --> F["Binary Classification\n(Real/Fake)"]
    end
```

Sources: [run_pretraining.py:100-108](), [run_pretraining.py:183-218]()

## Detailed Component Architecture

### Embedding Layer

ELECTRA uses the same embedding structure as BERT:

1. **Token Embeddings**: Maps input token IDs to vectors
2. **Position Embeddings**: Encodes position information
3. **Token Type (Segment) Embeddings**: Distinguishes between different segments
4. **Layer Normalization and Dropout**: Applied to the sum of the above embeddings

```mermaid
flowchart LR
    subgraph "Embedding Architecture"
        A["Input Ids"] --> B["Token Embeddings"]
        C["Position Ids"] --> D["Position Embeddings"]
        E["Segment Ids"] --> F["Segment Embeddings"]
        B & D & F --> G["Sum"]
        G --> H["Layer Normalization"]
        H --> I["Dropout"]
        I --> J["Embedding Output"]
    end
```

Sources: [model/modeling.py:186-218](), [model/modeling.py:467-560]()

### Self-Attention Mechanism

The multi-head attention mechanism is a key part of the transformer architecture:

```mermaid
flowchart TD
    subgraph "Multi-Head Attention"
        A["Input Representations"] --> B["Query Projection"]
        A --> C["Key Projection"]
        A --> D["Value Projection"]
        
        B --> E["Split into\nAttention Heads"]
        C --> F["Split into\nAttention Heads"]
        D --> G["Split into\nAttention Heads"]
        
        E & F --> H["Scaled Dot-Product\nAttention"]
        H & G --> I["Weighted Values"]
        
        I --> J["Concatenate Heads"]
        J --> K["Output Projection"]
    end
```

Sources: [model/modeling.py:597-790]()

### Transformer Block

Each transformer layer contains:

1. Multi-head self-attention
2. Feed-forward neural network with GELU activation
3. Residual connections and layer normalization

```mermaid
flowchart TD
    subgraph "Transformer Layer"
        A["Input"] --> B["Self-Attention"]
        B --> C["Add & Norm"]
        C --> D["Feed Forward"]
        D --> E["Add & Norm"]
        E --> F["Output"]
        
        A --> |"Residual Connection"| C
        C --> |"Residual Connection"| E
    end
```

Sources: [model/modeling.py:866-920]()

## Token Replacement Strategy

The ELECTRA pre-training task involves strategically replacing tokens based on the generator's predictions:

```mermaid
flowchart LR
    subgraph "Token Replacement Process"
        A["Original Sequence"] --> B["Mask Tokens"]
        B --> C["Generator Predicts\nMasked Tokens"]
        C --> D["Sample from\nGenerator Distribution"]
        D --> E["Replace Masked Tokens\nwith Samples"]
        E --> F["Corrupted Sequence"]
    end
```

Sources: [run_pretraining.py:220-241]()

The key methods involved in token replacement are:
- `_get_fake_data()`: Creates corrupted input by sampling from the generator's output distribution
- `scatter_update()`: Replaces tokens at masked positions with sampled tokens
- `sample_from_softmax()`: Samples tokens from the generator's probability distribution

## Pre-training Objectives

ELECTRA supports multiple pre-training objectives:

1. **ELECTRA Objective**: The discriminator predicts which tokens were replaced by the generator
2. **MLM Objective**: Standard masked language modeling like BERT
3. **Electric Objective**: A variant that incorporates additional log-probabilities from the cloze model

```mermaid
flowchart TD
    subgraph "Pre-training Objectives"
        A["Inputs"] --> B["ELECTRA"]
        A --> C["MLM"]
        A --> D["Electric"]
        
        B --> E["Generator Loss\n(MLM on masked tokens)"]
        B --> F["Discriminator Loss\n(Binary classification)"]
        
        C --> G["MLM Loss\n(Token prediction)"]
        
        D --> H["Electric Loss\n(Incorporating log q)"]
    end
```

Sources: [run_pretraining.py:96-108](), [run_pretraining.py:183-202]()

## Model Variants and Sizes

ELECTRA comes in several pre-configured sizes:

| Model Size | Hidden Size | Layers | Heads | Parameters |
|------------|-------------|--------|-------|------------|
| ELECTRA-Small | 256 | 12 | 4 | ~14M |
| ELECTRA-Base | 768 | 12 | 12 | ~110M |
| ELECTRA-Large | 1024 | 24 | 16 | ~335M |

Generator sizes are typically reduced:
- Generator hidden size: usually 1/3 or 1/4 of the discriminator
- Generator layers: usually 1/2 of the discriminator

Sources: [run_pretraining.py:42-49](), [run_pretraining.py:338-348]()

## Implementation Details

The implementation uses TensorFlow and follows a modular design pattern:

```mermaid
flowchart TD
    subgraph "Key Classes"
        A["BertConfig"] --> B["BertModel"]
        C["PretrainingModel"] --> D["_get_masked_lm_output()"]
        C --> E["_get_discriminator_output()"]
        C --> F["_get_fake_data()"]
        G["build_transformer()"] --> B
    end
```

Key implementation details:
- The model implementation is located primarily in `model/modeling.py` and `run_pretraining.py`
- ELECTRA uses the same transformer encoder as BERT with some additional features
- The generator and discriminator share the same model class (`BertModel`) but can have different configurations
- For efficiency, the generator is typically smaller than the discriminator

Sources: [model/modeling.py:112-296](), [run_pretraining.py:37-162]()

## Summary

ELECTRA's architecture builds on the BERT transformer encoder but introduces a novel generator-discriminator framework that enables more efficient pre-training. The key innovation is replacing the traditional masked language modeling objective with a replaced token detection task, where:

1. A generator model predicts masked tokens (similar to BERT)
2. A discriminator model learns to distinguish between original tokens and generator-replaced ones

This approach provides a learning signal for all tokens in the input, not just the masked ones, making pre-training more efficient and leading to better performance downstream, especially with limited compute resources.

---

