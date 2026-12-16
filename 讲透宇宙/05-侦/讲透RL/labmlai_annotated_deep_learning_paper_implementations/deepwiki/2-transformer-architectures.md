<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 2 Transformer Architectures · fetched 2026-11-13 -->

# Transformer Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/basic/autoregressive_experiment.html](docs/transformers/basic/autoregressive_experiment.html)
- [docs/transformers/feedback/experiment.html](docs/transformers/feedback/experiment.html)
- [docs/transformers/mha.html](docs/transformers/mha.html)
- [docs/transformers/models.html](docs/transformers/models.html)
- [docs/transformers/positional_encoding.html](docs/transformers/positional_encoding.html)
- [labml_nn/normalization/deep_norm/experiment.ipynb](labml_nn/normalization/deep_norm/experiment.ipynb)
- [labml_nn/transformers/basic/autoregressive_experiment.ipynb](labml_nn/transformers/basic/autoregressive_experiment.ipynb)
- [labml_nn/transformers/basic/autoregressive_experiment.py](labml_nn/transformers/basic/autoregressive_experiment.py)
- [labml_nn/transformers/feedback/__init__.py](labml_nn/transformers/feedback/__init__.py)
- [labml_nn/transformers/feedback/experiment.py](labml_nn/transformers/feedback/experiment.py)
- [labml_nn/transformers/label_smoothing_loss.py](labml_nn/transformers/label_smoothing_loss.py)
- [labml_nn/transformers/mha.py](labml_nn/transformers/mha.py)
- [labml_nn/transformers/models.py](labml_nn/transformers/models.py)
- [labml_nn/transformers/positional_encoding.py](labml_nn/transformers/positional_encoding.py)
- [labml_nn/transformers/relative_mha.py](labml_nn/transformers/relative_mha.py)
- [labml_nn/transformers/utils.py](labml_nn/transformers/utils.py)

</details>



This page provides an overview of the transformer architectures implemented in the `labml_nn` repository. It covers the core transformer components, different variants, and how these components interact to form complete models for natural language processing tasks.

The document focuses on the implementation details of transformers rather than theoretical foundations. For information about training transformer models, see the training infrastructure section [Training Infrastructure](#7).

## Core Transformer Architecture

The transformer architecture, introduced in the "Attention Is All You Need" paper, relies on self-attention mechanisms instead of recurrence or convolution. The implementation in this repository follows the original architecture with some variations.

```mermaid
flowchart TD
    subgraph "Transformer Components"
        A["MultiHeadAttention"] --> B["TransformerLayer"]
        C["PositionalEncoding"] --> D["Embeddings"]
        E["FeedForward"] --> B
        D --> F["EncoderDecoder"]
        B --> G["Encoder"]
        B --> H["Decoder"]
        G --> F
        H --> F
    end
    subgraph "Variants"
        F --- I["AutoregressiveTransformer"]
        F --- J["FeedbackTransformer"]
    end
```

Sources: [labml_nn/transformers/mha.py:69-206](), [labml_nn/transformers/models.py:24-207]()

## Multi-Head Attention

Multi-Head Attention is a core component of transformer architectures that enables the model to focus on different parts of the input sequence simultaneously.

```mermaid
flowchart TB
    subgraph "MultiHeadAttention"
        A["Queries (Q)"] --> D["Scaled Dot-Product\nAttention"]
        B["Keys (K)"] --> D
        C["Values (V)"] --> D
        
        D --> E["Attention Outputs"]
        E --> G["Concatenate Heads"]
        G --> H["Linear Projection"]
        
        D -.-> F["Attention Weights"]
    end
    
    subgraph "Implementation Classes"
        MHA["MultiHeadAttention"] --> PMHA["PrepareForMultiHeadAttention"]
        MHA --> AP["attention_projection"]
        MHA --> GS["get_scores"]
    end
```

The implementation consists of the following components:

1. **PrepareForMultiHeadAttention**: Prepares query, key, and value vectors for attention computation
2. **MultiHeadAttention**: The main class that implements the multi-head attention mechanism

### Implementation Details

```
MultiHeadAttention(heads, d_model, dropout_prob=0.1, bias=True)
├── query = PrepareForMultiHeadAttention(d_model, heads, d_k, bias)
├── key = PrepareForMultiHeadAttention(d_model, heads, d_k, bias)
├── value = PrepareForMultiHeadAttention(d_model, heads, d_k, bias)
└── forward(query, key, value, mask=None)
    ├── Compute attention scores: Q·K^T / sqrt(d_k)
    ├── Apply mask (if provided)
    ├── Apply softmax to get attention weights
    └── Compute weighted values and project back
```

Key parameters:
- `heads`: Number of attention heads
- `d_model`: Model dimension
- `d_k`: Dimension per head (d_model / heads)
- `dropout_prob`: Dropout probability

Sources: [labml_nn/transformers/mha.py:33-66](), [labml_nn/transformers/mha.py:69-206]()

## Transformer Layers

The transformer architecture consists of encoder and decoder layers. Each layer has its own set of components.

```mermaid
flowchart TB
    subgraph "TransformerLayer"
        A["Input"] --> B["LayerNorm"]
        B --> C["Self-Attention"]
        C --> D["Add & Dropout"]
        
        subgraph "Decoder Only"
            D --> E["LayerNorm"]
            E --> F["Source Attention"]
            F --> G["Add & Dropout"]
            G --> H["LayerNorm"]
        end
        
        subgraph "Both Encoder & Decoder"
            D --> H["LayerNorm"]
            H --> I["FeedForward"]
            I --> J["Add & Dropout"]
        end
        
        J --> K["Output"]
    end
```

### Encoder

The encoder consists of multiple identical layers, each containing:
1. Multi-Head Self-Attention mechanism
2. Position-wise Feed-Forward Network

### Decoder

The decoder is similar to the encoder but includes an additional attention layer:
1. Masked Multi-Head Self-Attention mechanism
2. Multi-Head Attention over encoder output
3. Position-wise Feed-Forward Network

Sources: [labml_nn/transformers/models.py:60-128](), [labml_nn/transformers/models.py:131-150](), [labml_nn/transformers/models.py:153-172]()

## Positional Encoding

Since transformers do not have recurrence or convolution, they need positional encoding to incorporate sequence order information.

```mermaid
flowchart LR
    subgraph "PositionalEncoding Types"
        A["Fixed Sinusoidal\nPositionalEncoding"] 
        B["Learned\nPositionalEncoding"]
    end
    
    subgraph "Implementation"
        A --> C["get_positional_encoding()"]
        B --> D["EmbeddingsWithLearnedPositionalEncoding"]
        C --> E["EmbeddingsWithPositionalEncoding"]
    end
    
    subgraph "Usage"
        E --> F["Embeddings + PE"]
        D --> F
        F --> G["Transformer Input"]
    end
```

The repository implements two types of positional encodings:

1. **Fixed Sinusoidal Positional Encoding**: Uses sine and cosine functions of different frequencies
   ```
   PE_{pos, 2i} = sin(pos / 10000^{2i/d_model})
   PE_{pos, 2i+1} = cos(pos / 10000^{2i/d_model})
   ```

2. **Learned Positional Encoding**: Embeddings that are learned during training

Sources: [labml_nn/transformers/positional_encoding.py:30-61](), [labml_nn/transformers/models.py:24-39](), [labml_nn/transformers/models.py:42-57]()

## Transformer Variants

The repository implements several transformer variants with different architectural modifications.

### Basic Transformer

The basic transformer follows the architecture described in the "Attention Is All You Need" paper, with encoder and decoder components.

```mermaid
flowchart TB
    subgraph "EncoderDecoder"
        A["Input Tokens"] --> B["Source Embeddings"]
        B --> C["Encoder"]
        C --> D["Memory"]
        
        E["Target Tokens"] --> F["Target Embeddings"]
        F --> G["Decoder"]
        D --> G
        G --> H["Generator"]
        H --> I["Output Probabilities"]
    end
```

Source: [labml_nn/transformers/models.py:193-224]()

### Autoregressive Transformer

The autoregressive transformer is designed for text generation tasks, using only the encoder part of the transformer with causal masking.

```mermaid
flowchart LR
    subgraph "AutoregressiveTransformer"
        A["Input Tokens"] --> B["src_embed"]
        B --> C["encoder"]
        C --> D["generator"]
        D --> E["Output Logits"]
    end
    
    subgraph "Masking"
        F["subsequent_mask()"] --> G["Causal Masking"]
        G --> C
    end
```

Source: [labml_nn/transformers/basic/autoregressive_experiment.py:26-60]()

### Feedback Transformer

The feedback transformer adds recurrence to the transformer architecture by allowing each layer to attend to the outputs of all layers from previous time steps.

```mermaid
flowchart TB
    subgraph "FeedbackTransformer"
        A["Input Sequence"] --> B["Token Embeddings"]
        B --> C["For each input token"]
        
        C --> D["Layer Outputs"]
        D --> E["Memory Vector\n(Weighted Sum)"]
        E --> F["Cache Keys & Values"]
        F --> G["Next Token"]
        
        G --> C
    end
    
    subgraph "FeedbackAttention"
        H["Query"] --> J["Attention Scores"]
        I["Memory Keys/Values"] --> J
        J --> K["Attention Output"]
    end
```

Feedback Transformer has two implementations:
1. Original Feedback Transformer: Stores weighted sum of all layer outputs
2. Updated Feedback Transformer (with shared KV): Pre-computes and caches keys and values for better performance

Sources: [labml_nn/transformers/feedback/__init__.py:198-250](), [labml_nn/transformers/feedback/__init__.py:444-530]()

## Training and Configuration

The repository provides configurations and utilities for training transformer models.

```mermaid
flowchart TB
    subgraph "Training Components"
        A["NLPAutoRegressionConfigs"] --> B["Transformer Configs"]
        B --> C["Model Parameters"]
        
        D["Data Loaders"] --> E["Training Loop"]
        F["Optimizer"] --> E
        C --> E
        
        E --> G["Trained Model"]
    end
    
    subgraph "Example Configuration"
        H["Tiny Shakespeare"] --> I["Character Tokenizer"]
        I --> J["Batch Size/Sequence Length"]
        J --> K["Transformer Parameters"]
        K --> L["Noam Optimizer"]
    end
```

Common configuration parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| tokenizer | Type of tokenizer | 'character' |
| seq_len | Context/sequence length | 512 |
| batch_size | Batch size for training | 16 |
| d_model | Dimension of model | 256 |
| n_heads | Number of attention heads | 16 |
| d_ff | Dimension of feed-forward network | 1024 |
| optimizer | Optimizer type | 'Noam' |
| epochs | Number of training epochs | 32 |

Sources: [labml_nn/transformers/basic/autoregressive_experiment.ipynb:113-190](), [labml_nn/transformers/feedback/experiment.py:113-129]()

## Model Initialization and Generation

The typical workflow for using a transformer model involves:

1. Initialize model components (embeddings, attention, layers)
2. Construct encoder/decoder or autoregressive model
3. Create masks for attention (e.g., subsequent_mask for autoregressive generation) 
4. Pass inputs through the model
5. Generate outputs (typically using top-k or sampling)

Example model initialization for autoregressive transformer:

```python
model = AutoregressiveTransformer(
    encoder=transformer.encoder,
    src_embed=transformer.src_embed,
    generator=transformer.generator
)
```

Sources: [labml_nn/transformers/basic/autoregressive_experiment.py:96-105](), [labml_nn/transformers/utils.py:13-18]()

## Conclusion

The transformer implementations in the `labml_nn` repository provide modular and customizable components that can be combined to create various transformer architectures. The code is designed to be easy to understand and extend, making it suitable for research and educational purposes.

For practical applications, users can choose the appropriate transformer variant based on their specific task requirements and performance constraints.

---

