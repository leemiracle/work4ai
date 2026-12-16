<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/prediction_example.png](figures/prediction_example.png)
- [model/__init__.py](model/__init__.py)
- [model/kronos.py](model/kronos.py)
- [model/module.py](model/module.py)

</details>



This document provides a detailed technical overview of the core architectural components that comprise the Kronos foundation model system. It covers the two-stage design consisting of the tokenizer, autoregressive model, and end-to-end predictor interface, along with their underlying neural network modules and data flow patterns.

For training and fine-tuning these components, see [Fine-tuning Guide](#4). For practical usage examples, see [Web UI](#5). For complete API documentation, see [Examples and Tutorials](#6).

## Two-Stage Architecture Overview

Kronos implements a novel two-stage architecture that separates the quantization of financial time series data from autoregressive generation. This design enables efficient tokenization of continuous OHLCV data while maintaining the expressive power of large language models for sequence modeling.

```mermaid
graph TB
    subgraph "Stage 1: Tokenization"
        [RawData] --> [KT]
        [KT] --> [Encoder]
        [Encoder] --> [BSQ]
        [BSQ] --> [Decoder]
        [Decoder] --> [Tokens]
        
        [RawData]["Raw K-line Data<br/>(OHLCV + Volume/Amount)"]
        [KT]["KronosTokenizer<br/>model/kronos.py:13-178"]
        [Tokens]["Hierarchical Tokens<br/>(s1_tokens, s2_tokens)"]
        
        subgraph "Tokenizer Components"
            [Encoder]["Encoder Transformers<br/>TransformerBlock"]
            [BSQ]["BSQuantizer<br/>Binary Spherical Quantization"]
            [Decoder]["Decoder Transformers<br/>TransformerBlock"]
        end
    end
    
    subgraph "Stage 2: Autoregressive Generation"
        [Tokens] --> [KM]
        [KM] --> [Predictions]
        
        [KM]["Kronos Model<br/>model/kronos.py:180-329"]
        [Predictions]["Token Predictions<br/>(s1_logits, s2_logits)"]
        
        subgraph "Model Components"
            [HE]["HierarchicalEmbedding<br/>model/module.py:424-453"]
            [TE]["TemporalEmbedding<br/>model/module.py:545-572"]
            [TB]["TransformerBlock Stack<br/>model/module.py:474-493"]
            [DH]["DualHead<br/>model/module.py:495-523"]
        end
        
        [KM] --> [HE]
        [KM] --> [TE]
        [HE] --> [TB]
        [TE] --> [TB]
        [TB] --> [DH]
    end
    
    subgraph "End-to-End Interface"
        [Predictions] --> [KP]
        [KP] --> [FinalOutput]
        
        [KP]["KronosPredictor<br/>model/kronos.py:454-522"]
        [FinalOutput]["Financial Forecasts<br/>OHLCV Predictions"]
    end
```

**Sources:** [model/kronos.py:1-522](), [model/module.py:1-578]()

## KronosTokenizer Architecture

The `KronosTokenizer` class implements the first stage of the Kronos architecture, converting continuous financial time series into discrete hierarchical tokens using a hybrid quantization approach. It utilizes a `BSQuantizer` [model/kronos.py:72]() to achieve binary spherical quantization.

```mermaid
graph LR
    subgraph "KronosTokenizer Forward Pass"
        [Input] --> [Embed]
        [Embed] --> [EncStack]
        [EncStack] --> [QuantEmbed]
        [QuantEmbed] --> [BSQ]
        [BSQ] --> [PostQuant]
        [PostQuant] --> [DecStack]
        [DecStack] --> [Head]
        [Head] --> [Output]
        
        [Input]["Input Tensor<br/>(B, T, d_in)"]
        [Embed]["Linear Embedding<br/>self.embed"]
        [EncStack]["Encoder Stack<br/>self.encoder"]
        [QuantEmbed]["Quantization Embedding<br/>self.quant_embed"]
        [BSQ]["BSQuantizer<br/>self.tokenizer"]
        [PostQuant]["Post-Quantization<br/>self.post_quant_embed"]
        [DecStack]["Decoder Stack<br/>self.decoder"]
        [Head]["Output Head<br/>self.head"]
        [Output]["Reconstructed Output<br/>(z_pre, z)"]
    end
    
    subgraph "BSQuantizer Components"
        [BSQ] --> [BinaryQuant]
        [BSQ] --> [EntropyLoss]
        [BSQ] --> [CommitLoss]
        
        [BinaryQuant]["Binary Quantization<br/>bits to {-1, +1}"]
        [EntropyLoss]["Entropy Regularization<br/>codebook_entropy"]
        [CommitLoss]["Commitment Loss<br/>beta parameter"]
    end
```

**Sources:** [model/kronos.py:40-113](), [model/module.py:39-221]()

### Key Methods and Components

| Method | Purpose | Input/Output |
|--------|---------|--------------|
| `forward()` | Full tokenization pipeline | Input: `(B, T, d_in)` → Output: `(z_pre, z), bsq_loss, quantized, z_indices` [model/kronos.py:74-113]() |
| `encode()` | Data to token conversion | Input: `(B, T, d_in)` → Output: `z_indices` [model/kronos.py:142-160]() |
| `decode()` | Token to data reconstruction | Input: `z_indices` → Output: `(B, T, d_in)` [model/kronos.py:161-178]() |
| `indices_to_bits()` | Index to bit representation | Input: `indices` → Output: `bipolar bits` [model/kronos.py:115-140]() |

The tokenizer uses hierarchical quantization with `s1_bits` and `s2_bits` parameters [model/kronos.py:53-54](), creating a total codebook dimension of `s1_bits + s2_bits`. For details, see [KronosTokenizer](#3.1).

**Sources:** [model/kronos.py:115-178](), [model/module.py:39-221]()

## Kronos Model Architecture  

The `Kronos` class implements the autoregressive transformer that operates on the hierarchical tokens produced by the tokenizer. It uses a sophisticated embedding scheme and dependency-aware decoding via the `DualHead` [model/module.py:495]() and `DependencyAwareLayer` [model/module.py:455]().

```mermaid
graph TB
    subgraph "Kronos Model Forward Pass"
        [TokenIds] --> [HierEmbed]
        [TempEmbed] --> [HierEmbed]
        [HierEmbed] --> [TokenDrop]
        
        [TokenIds]["Token IDs<br/>(s1_ids, s2_ids)"]
        [HierEmbed]["HierarchicalEmbedding<br/>self.embedding"]
        [TempEmbed]["TemporalEmbedding<br/>self.time_emb"]
        [TokenDrop]["Token Dropout<br/>self.token_drop"]
        
        subgraph "Transformer Stack"
            [TB1]["TransformerBlock 1"]
            [TB2]["TransformerBlock 2"] 
            [TBN]["TransformerBlock N"]
            [TB1] --> [TB2]
            [TB2] --> [TBN]
        end
        
        [TokenDrop] --> [TB1]
        [TBN] --> [Norm]
        [Norm]["RMSNorm<br/>self.norm"]
        
        subgraph "Dual Decoding"
            [Norm] --> [S1Head]
            [Norm] --> [DepLayer]
            [DepLayer] --> [S2Head]
            
            [S1Head]["S1 Head<br/>self.head"]
            [DepLayer]["DependencyAwareLayer<br/>self.dep_layer"]
            [S2Head]["S2 Conditional Head<br/>self.head.cond_forward"]
        end
        
        [S1Head] --> [S1Logits]
        [S2Head] --> [S2Logits]
        [S1Logits]["s1_logits"]
        [S2Logits]["s2_logits"]
    end
```

**Sources:** [model/kronos.py:239-276](), [model/module.py:424-572]()

### Hierarchical Token Processing

The model processes tokens through a two-level hierarchy:

1. **S1 Tokens**: Primary tokens representing coarse features.
2. **S2 Tokens**: Secondary tokens representing fine-grained details, predicted conditionally.

The `DependencyAwareLayer` [model/module.py:455]() enables S2 token generation to depend on S1 token embeddings. For details, see [Kronos Model](#3.2).

**Sources:** [model/module.py:455-472](), [model/kronos.py:267-275]()

## KronosPredictor Interface

The `KronosPredictor` class [model/kronos.py:454]() provides the end-to-end interface for making financial predictions, combining the tokenizer and model with data preprocessing and postprocessing.

```mermaid
graph LR
    subgraph "KronosPredictor.predict() Pipeline"
        [DataFrame] --> [Validate]
        [Validate] --> [TimeStamps]
        [TimeStamps] --> [Normalize]
        
        [DataFrame]["Input DataFrame<br/>OHLCV data"]
        [Validate]["Data Validation<br/>check columns & NaN"]
        [TimeStamps]["Timestamp Processing<br/>calc_time_stamps()"]
        [Normalize]["Instance Normalization<br/>(x - mean) / std"]
        
        subgraph "Generation Process"
            [ARInf] --> [Sample]
            [Sample] --> [MultiSample]
            
            [ARInf]["auto_regressive_inference()<br/>model/kronos.py:389-441"]
            [Sample]["Sampling Methods<br/>top_k, top_p, temperature"]
            [MultiSample]["Multiple Samples<br/>sample_count parameter"]
        end
        
        [Normalize] --> [ARInf]
        [MultiSample] --> [Denorm]
        
        subgraph "Output Processing"
            [Denorm] --> [OutputDF]
            
            [Denorm]["Denormalization<br/>restore original scale"]
            [OutputDF]["Output DataFrame<br/>predicted OHLCV"]
        end
    end
```

**Sources:** [model/kronos.py:454-522](), [model/kronos.py:389-441]()

### Auto-Regressive Inference

The prediction process uses `auto_regressive_inference()` [model/kronos.py:389]() with features such as:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Dynamic Context | Sliding window with `max_context` | Memory-efficient long sequences [model/kronos.py:404]() |
| Hierarchical Sampling | Separate s1/s2 token generation | Structured token dependencies [model/kronos.py:417-425]() |
| Temperature Scaling | Configurable `T` parameter | Control prediction randomness [model/kronos.py:331]() |
| Top-k/Top-p Filtering | `sample_from_logits()` | Quality control for sampling [model/kronos.py:331-387]() |

For details, see [KronosPredictor](#3.3).

**Sources:** [model/kronos.py:389-441](), [model/kronos.py:331-387]()

## Neural Network Modules

The core components are built using modular neural network blocks:
- **TransformerBlock**: Implements standard transformer layers with attention and FFN [model/module.py:474]().
- **MultiHeadAttention**: Uses Rotary Position Embeddings (RoPE) for temporal awareness [model/module.py:348]().
- **BSQuantizer**: Handles differentiable binary quantization [model/module.py:39]().

For details, see [Neural Network Modules](#3.4).

**Sources:** [model/module.py:39-572]()

---

