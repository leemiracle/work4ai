<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · page 3 Natural Language Processing Models · fetched 2026-11-19 -->

# Natural Language Processing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/modeling/layers/attention.py](official/nlp/modeling/layers/attention.py)
- [official/nlp/modeling/layers/attention_test.py](official/nlp/modeling/layers/attention_test.py)
- [official/nlp/modeling/layers/masked_softmax.py](official/nlp/modeling/layers/masked_softmax.py)
- [official/nlp/modeling/layers/masked_softmax_test.py](official/nlp/modeling/layers/masked_softmax_test.py)
- [official/nlp/modeling/layers/multi_channel_attention.py](official/nlp/modeling/layers/multi_channel_attention.py)
- [official/nlp/modeling/layers/multi_channel_attention_test.py](official/nlp/modeling/layers/multi_channel_attention_test.py)
- [official/nlp/modeling/layers/position_embedding.py](official/nlp/modeling/layers/position_embedding.py)
- [official/nlp/modeling/layers/position_embedding_test.py](official/nlp/modeling/layers/position_embedding_test.py)
- [official/nlp/modeling/layers/rezero_transformer.py](official/nlp/modeling/layers/rezero_transformer.py)
- [official/nlp/modeling/layers/talking_heads_attention.py](official/nlp/modeling/layers/talking_heads_attention.py)
- [official/nlp/modeling/layers/talking_heads_attention_test.py](official/nlp/modeling/layers/talking_heads_attention_test.py)
- [official/nlp/modeling/layers/transformer.py](official/nlp/modeling/layers/transformer.py)
- [official/nlp/modeling/layers/transformer_scaffold.py](official/nlp/modeling/layers/transformer_scaffold.py)
- [official/nlp/modeling/layers/transformer_scaffold_test.py](official/nlp/modeling/layers/transformer_scaffold_test.py)
- [official/nlp/modeling/layers/transformer_test.py](official/nlp/modeling/layers/transformer_test.py)
- [official/nlp/modeling/models/seq2seq_transformer.py](official/nlp/modeling/models/seq2seq_transformer.py)
- [official/nlp/modeling/models/seq2seq_transformer_test.py](official/nlp/modeling/models/seq2seq_transformer_test.py)

</details>



The NLP subsystem in TensorFlow Model Garden provides a comprehensive suite of transformer-based models and building blocks for natural language understanding and generation tasks. The implementation follows a layered architecture, with reusable transformer components at the foundation, configurable encoder networks in the middle layer, and task-specific models at the top.

This page provides an overview of the NLP models and their organization. For detailed information about specific components, see:
- [Transformer Architecture](#3.1) - Core transformer layers and attention mechanisms
- [Encoder Networks](#3.2) - Pre-trained encoder implementations (BERT, ALBERT, XLNet, etc.)
- [NLP Tasks Framework](#3.3) - Task-specific implementations for classification, QA, and generation
- [NLP Data Processing](#3.4) - Data preprocessing pipelines
- [NLP Layers and Components](#3.5) - Reusable building blocks

For information about the training infrastructure, see [Core Training Framework](#2).

## Architecture Overview

The NLP subsystem is organized in a layered architecture that promotes reusability and modularity. From bottom to top, the layers are:

**Diagram: NLP Subsystem Layered Architecture**

```mermaid
graph TB
    subgraph Layer1["Foundation Layer: Transformer Components"]
        TransformerScaffold["TransformerScaffold<br/>official/nlp/modeling/layers/transformer_scaffold.py"]
        TransformerEncoderBlock["TransformerEncoderBlock<br/>official/nlp/modeling/layers/transformer_encoder_block.py"]
        TransformerDecoderBlock["TransformerDecoderBlock<br/>official/nlp/modeling/layers/transformer.py:157-458"]
        MultiHeadAttention["MultiHeadAttention<br/>tf_keras.layers.MultiHeadAttention"]
        CachedAttention["CachedAttention<br/>official/nlp/modeling/layers/attention.py:26-108"]
    end
    
    subgraph Layer2["Encoder Layer: Pre-trained Models"]
        EncoderScaffold["EncoderScaffold<br/>official/nlp/modeling/networks/encoder_scaffold.py"]
        BertEncoder["BertEncoder<br/>official/nlp/modeling/networks/bert_encoder.py"]
        AlbertEncoder["AlbertEncoder<br/>official/nlp/modeling/networks/albert_encoder.py"]
        XLNetEncoder["XLNetBase<br/>official/nlp/modeling/networks/xlnet_base.py"]
    end
    
    subgraph Layer3["Model Layer: Complete Architectures"]
        Seq2SeqTransformer["Seq2SeqTransformer<br/>official/nlp/modeling/models/seq2seq_transformer.py:31-360"]
        BertClassifier["BertClassifier<br/>official/nlp/modeling/models/bert_classifier.py"]
        BertSpanLabeler["BertSpanLabeler<br/>official/nlp/modeling/models/bert_span_labeler.py"]
    end
    
    subgraph Layer4["Task Layer: Training & Inference"]
        SentencePredictionTask["SentencePredictionTask<br/>official/nlp/tasks/sentence_prediction.py"]
        QuestionAnsweringTask["QuestionAnsweringTask<br/>official/nlp/tasks/question_answering.py"]
        MaskedLMTask["MaskedLMTask<br/>official/nlp/tasks/masked_lm.py"]
    end
    
    TransformerScaffold --> EncoderScaffold
    TransformerEncoderBlock --> BertEncoder
    TransformerEncoderBlock --> AlbertEncoder
    MultiHeadAttention --> TransformerEncoderBlock
    CachedAttention --> TransformerDecoderBlock
    
    EncoderScaffold --> BertEncoder
    BertEncoder --> BertClassifier
    BertEncoder --> BertSpanLabeler
    TransformerDecoderBlock --> Seq2SeqTransformer
    
    BertClassifier --> SentencePredictionTask
    BertSpanLabeler --> QuestionAnsweringTask
    BertEncoder --> MaskedLMTask
```

**Sources:** Based on repository structure analysis, [official/nlp/modeling/layers/transformer_scaffold.py:29-360](), [official/nlp/modeling/models/seq2seq_transformer.py:31-651]()

The importance scores from code analysis indicate the relative significance of each component:
- Transformer layers: 125.03 (highest in NLP)
- Task implementations: 118.98
- Data preprocessing: 108.32
- Encoder scaffold: 82.70
- Encoder configurations: 82.62

## Core Component Overview

### Transformer Building Blocks

The foundation layer provides reusable transformer components that implement the core attention mechanism and feedforward networks. Key classes include:

| Class | Location | Purpose |
|-------|----------|---------|
| `TransformerScaffold` | [official/nlp/modeling/layers/transformer_scaffold.py:29-360]() | Base transformer layer with pluggable attention/FFN |
| `TransformerEncoderBlock` | [official/nlp/modeling/layers/transformer_encoder_block.py]() | Standard encoder block (self-attention + FFN) |
| `TransformerDecoderBlock` | [official/nlp/modeling/layers/transformer.py:157-458]() | Decoder block (self-attention + cross-attention + FFN) |
| `CachedAttention` | [official/nlp/modeling/layers/attention.py:26-108]() | Attention with KV caching for autoregressive decoding |
| `ReZeroTransformer` | [official/nlp/modeling/layers/rezero_transformer.py:31-361]() | Transformer with ReZero residual connections |

These components are designed for maximum flexibility through dependency injection and configuration objects. See [Transformer Architecture](#3.1) for detailed documentation.

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:29-360](), [official/nlp/modeling/layers/transformer.py:157-458](), [official/nlp/modeling/layers/attention.py:26-108]()

### Encoder Networks

The encoder layer provides configurable implementations of popular pre-trained language models. The `EncoderScaffold` class serves as a factory for building different encoder architectures from configuration:

- **BERT**: Bidirectional encoder with masked language modeling
- **ALBERT**: Parameter-efficient BERT variant with factorized embeddings and cross-layer parameter sharing
- **XLNet**: Permutation-based language model with relative positional encoding
- **MobileBERT**: Compressed BERT optimized for mobile deployment

All encoders can be loaded from pre-trained checkpoints and fine-tuned for downstream tasks. See [Encoder Networks](#3.2) for details on each encoder architecture and configuration options.

**Sources:** Inferred from repository structure and Diagram 4 in context

### Task-Specific Models

The model layer combines encoders with task-specific heads to create complete models for:

- **Text Classification**: `BertClassifier` for sentence-level or token-level classification
- **Question Answering**: `BertSpanLabeler` for extractive QA with start/end span prediction
- **Sequence Generation**: `Seq2SeqTransformer` for translation and summarization
- **Masked Language Modeling**: Models for pre-training and domain adaptation

See [NLP Tasks Framework](#3.3) for complete documentation of task implementations.

**Sources:** Inferred from repository structure

## Sequence-to-Sequence Models

The `Seq2SeqTransformer` class provides a complete implementation of the transformer architecture for sequence-to-sequence tasks, supporting both training and inference with beam search.

```mermaid
graph TB
    subgraph "Seq2SeqTransformer Model"
        Embedding["OnDeviceEmbedding<br/>vocab_size → embedding_width"]
        PosEmb["RelativePositionEmbedding<br/>Sinusoidal encoding"]
        
        subgraph "Encoder Stack"
            EncLayer["TransformerEncoder<br/>N encoder layers"]
        end
        
        subgraph "Decoder Stack"
            DecLayer["TransformerDecoder<br/>N decoder layers"]
        end
        
        BeamSearch["beam_search.sequence_beam_search<br/>Inference"]
    end
    
    subgraph "Layer Details"
        EncBlock["TransformerEncoderBlock<br/>Self-attention + FFN"]
        DecBlock["TransformerDecoderBlock<br/>Self-attn + Cross-attn + FFN"]
    end
    
    Embedding --> PosEmb
    PosEmb --> EncLayer
    EncLayer --> DecLayer
    DecLayer --> BeamSearch
    
    EncLayer --> EncBlock
    DecLayer --> DecBlock
```

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:31-651]()

### Encoder and Decoder Components

The `TransformerEncoder` creates a stack of `TransformerEncoderBlock` layers, while `TransformerDecoder` creates a stack of `TransformerDecoderBlock` layers. Each decoder block implements three sub-layers:

1. **Self-attention:** Attends to previously generated tokens
2. **Cross-attention:** Attends to encoder outputs  
3. **Feedforward:** Position-wise transformation

The decoder supports flexible attention mechanisms through `self_attention_cls` and `cross_attention_cls` parameters, allowing injection of custom attention implementations.

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:362-644]()

### Beam Search Integration

For inference, the model integrates with the `beam_search` module to generate sequences using beam search with length normalization. The implementation supports both padded decoding (for TPU) and dynamic decoding (for GPU/CPU).

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:246-263]()

## Position Embeddings

Position information is crucial for transformer models since the attention mechanism is permutation-invariant. The framework provides multiple position embedding strategies:

```mermaid
graph TB
    subgraph "Position Embedding Types"
        PositionEmbedding["PositionEmbedding<br/>Learnable absolute positions"]
        RelativePositionEmbedding["RelativePositionEmbedding<br/>Sinusoidal relative positions"]
        RelativePositionBias["RelativePositionBias<br/>T5-style relative bias"]
    end
    
    subgraph "Usage Patterns"
        AbsolutePattern["Input + Position<br/>BERT-style"]
        RelativePattern["Attention bias<br/>T5-style"]
        SinusoidalPattern["Fixed encoding<br/>Original Transformer"]
    end
    
    PositionEmbedding --> AbsolutePattern
    RelativePositionEmbedding --> SinusoidalPattern
    RelativePositionBias --> RelativePattern
```

**Sources:** [official/nlp/modeling/layers/position_embedding.py:28-308]()

### PositionEmbedding

Provides learnable absolute position embeddings similar to BERT. The embeddings are added to token embeddings and support dynamic sequence lengths up to a maximum length.

### RelativePositionEmbedding

Implements the sinusoidal position encoding from the original "Attention Is All You Need" paper, using sine and cosine functions with geometrically increasing wavelengths.

### RelativePositionBias

Implements T5-style relative position bias that modifies attention scores based on relative distances between positions, using bucketed relative position encodings.

**Sources:** [official/nlp/modeling/layers/position_embedding.py:177-308]()

## Specialized Transformer Variants

### ReZeroTransformer

The `ReZeroTransformer` implements the ReZero residual connection method, replacing layer normalization with learnable scalar parameters that gate the residual connections. This approach can improve training dynamics and gradient flow.

```mermaid
graph LR
    subgraph "ReZero Architecture"
        Input["input_tensor"]
        Attention["attention_layer"]
        FFN["feedforward_layers"]
        AlphaAttn["α_attention<br/>Learnable scalar"]
        AlphaFFN["α_ffn<br/>Learnable scalar"]
        Output["output_tensor"]
    end
    
    Input --> Attention
    Attention --> AlphaAttn
    AlphaAttn --> FFN
    FFN --> AlphaFFN
    AlphaFFN --> Output
    
    Input -.-> Output
```

The ReZero approach can optionally share the same scalar parameter between attention and feedforward layers via the `share_rezero` parameter.

**Sources:** [official/nlp/modeling/layers/rezero_transformer.py:31-361]()

### Masked Softmax Utilities

The `MaskedSoftmax` layer provides efficient masking for attention computations, supporting various masking patterns and normalization axes. This is essential for handling variable-length sequences and implementing causal attention masks.

**Sources:** [official/nlp/modeling/layers/masked_softmax.py:38-86]()

## Model Configuration and Extensibility

The transformer architecture is designed for extensibility through several mechanisms:

| Extension Point | Mechanism | Examples |
|----------------|-----------|----------|
| Attention Type | Class injection via `attention_cls` | `CachedAttention`, `TalkingHeadsAttention` |
| Feedforward Network | Class injection via `feedforward_cls` | Custom feedforward blocks |
| Position Encoding | Separate embedding layers | Absolute, relative, or bias-based |
| Normalization | `norm_first` parameter | Pre-norm vs post-norm |

This modular design allows researchers and practitioners to experiment with different architectural components while maintaining compatibility with the broader training infrastructure.

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:155-204](), [official/nlp/modeling/models/seq2seq_transformer.py:496-567]()

---

