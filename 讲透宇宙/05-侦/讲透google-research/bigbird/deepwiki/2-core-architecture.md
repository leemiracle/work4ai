<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bigbird · page 2 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/__init__.py](bigbird/core/__init__.py)
- [bigbird/core/modeling.py](bigbird/core/modeling.py)

</details>



## Purpose and Scope

This document covers the fundamental BigBird components that implement the sparse attention mechanism and transformer architecture. The core architecture consists of model classes, attention mechanisms, and encoder-decoder components that form the foundation for all BigBird applications.

For detailed information about specific model implementations, see [Model Classes](#2.1). For comprehensive coverage of attention mechanisms, see [Attention Mechanisms](#2.2). For encoder and decoder implementation details, see [Encoder and Decoder Components](#2.3).

## Architecture Overview

The BigBird core architecture follows a modular design centered around two main model classes that utilize shared components for embeddings, attention, and encoding/decoding operations.

### Core Architecture Components

```mermaid
graph TB
    subgraph "Model Classes"
        BertModel["BertModel<br/>Bidirectional Encoder"]
        TransformerModel["TransformerModel<br/>Encoder-Decoder"]
    end
    
    subgraph "Shared Components"
        EmbeddingLayer["utils.EmbeddingLayer<br/>Token & Position Embeddings"]
        EncoderStack["encoder.EncoderStack<br/>Multi-layer Encoder"]
        DecoderStack["decoder.DecoderStack<br/>Multi-layer Decoder"]
        AttentionLayer["attention.MultiHeadedAttentionLayer<br/>Sparse Attention"]
    end
    
    subgraph "Utility Components"
        SimpleDenseLayer["utils.SimpleDenseLayer<br/>Pooling & Linear"]
        ConfigValidation["Parameter Validation<br/>& Sequence Padding"]
    end
    
    BertModel --> EmbeddingLayer
    BertModel --> EncoderStack
    BertModel --> SimpleDenseLayer
    
    TransformerModel --> EmbeddingLayer
    TransformerModel --> EncoderStack
    TransformerModel --> DecoderStack
    
    EncoderStack --> AttentionLayer
    DecoderStack --> AttentionLayer
    
    BertModel --> ConfigValidation
    TransformerModel --> ConfigValidation
```

**Sources:** [bigbird/core/modeling.py:20-24](), [bigbird/core/modeling.py:80-99](), [bigbird/core/modeling.py:203-216]()

## Model Classes Overview

The core architecture provides two primary model classes that serve different use cases while sharing common architectural patterns.

### BertModel vs TransformerModel

| Feature | BertModel | TransformerModel |
|---------|-----------|------------------|
| Architecture | Encoder-only | Encoder-Decoder |
| Primary Use | Classification, MLM | Generation, Summarization |
| Token Types | Supported | Not used |
| Pooling | CLS token pooling | Not applicable |
| Output | Sequence + pooled output | Log-probs, logits, predictions |

### Model Initialization Pattern

```mermaid
graph TD
    ModelInit["Model.__init__()"] --> ParamValidation["Parameter Validation<br/>attention_type selection"]
    ParamValidation --> SeqPadding["Sequence Length Padding<br/>block_size alignment"]
    SeqPadding --> ComponentInit["Component Initialization"]
    
    ComponentInit --> EmbedderInit["self.embeder = EmbeddingLayer()"]
    ComponentInit --> EncoderInit["self.encoder = EncoderStack()"]
    ComponentInit --> ModelSpecific["Model-specific Components"]
    
    ModelSpecific --> BertPooler["BertModel: self.pooler"]
    ModelSpecific --> TransDecoder["TransformerModel: self.decoder"]
    
    subgraph "Validation Logic"
        AttentionSwitch["max_encoder_length <= 512<br/>→ attention_type = 'original_full'"]
        BlockAlignment["Sparse attention<br/>→ pad to block_size multiple"]
    end
    
    ParamValidation --> AttentionSwitch
    ParamValidation --> BlockAlignment
```

**Sources:** [bigbird/core/modeling.py:53-99](), [bigbird/core/modeling.py:176-216](), [bigbird/core/modeling.py:65-78](), [bigbird/core/modeling.py:188-201]()

## Attention Strategy and Configuration

The core architecture implements intelligent attention type selection based on sequence length and configuration parameters.

### Attention Type Selection Logic

```mermaid
graph TD
    InputSequence["Input Sequence"] --> LengthCheck{"max_encoder_length <= 512?"}
    
    LengthCheck -->|Yes| OriginalFull["attention_type = 'original_full'<br/>Standard transformer attention<br/>O(n²) complexity"]
    
    LengthCheck -->|No| AttentionConfig{"Configured attention_type?"}
    
    AttentionConfig --> SimulatedSparse["'simulated_sparse'<br/>Masked attention simulation<br/>Development/testing"]
    AttentionConfig --> BlockSparse["'block_sparse'<br/>True sparse computation<br/>O(n) complexity"]
    
    SimulatedSparse --> PaddingCheck["Block alignment check<br/>Pad to block_size multiple"]
    BlockSparse --> PaddingCheck
    
    PaddingCheck --> ModelExecution["Model execution<br/>with selected attention"]
    OriginalFull --> ModelExecution
```

**Sources:** [bigbird/core/modeling.py:65-67](), [bigbird/core/modeling.py:68-78](), [bigbird/core/modeling.py:188-201]()

## Data Flow Architecture

### BertModel Data Flow

```mermaid
graph LR
    InputIds["input_ids<br/>[batch_size, seq_length]"] --> Padding["Sequence Padding<br/>self.pad()"]
    TokenTypes["token_type_ids<br/>(optional)"] --> Padding
    
    Padding --> Embedding["EmbeddingLayer<br/>Token + Position + Type"]
    
    Embedding --> MaskGen["Input Mask Generation<br/>tf.where(input_ids > 0)"]
    MaskGen --> EncoderStack["EncoderStack<br/>Multi-layer processing"]
    
    EncoderStack --> SequenceOutput["sequence_output<br/>[batch_size, seq_length, hidden_size]"]
    SequenceOutput --> CLSExtract["First Token Extraction<br/>[:, 0, :]"]
    CLSExtract --> Pooler["SimpleDenseLayer<br/>Pooling transformation"]
    Pooler --> PooledOutput["pooled_output<br/>[batch_size, hidden_size]"]
    
    SequenceOutput --> Return["Return<br/>(sequence_output, pooled_output)"]
    PooledOutput --> Return
```

**Sources:** [bigbird/core/modeling.py:101-151](), [bigbird/core/modeling.py:120-149]()

### TransformerModel Data Flow

```mermaid
graph TD
    subgraph "Encoding Phase"
        InputIds["input_ids"] --> EncodeMethod["_encode()"]
        EncodeMethod --> EncoderEmbedding["EmbeddingLayer<br/>No token types"]
        EncoderEmbedding --> EncoderStack["EncoderStack"]
        EncoderStack --> EncoderOutput["encoder_output<br/>encoder_mask"]
    end
    
    subgraph "Decoding Phase"
        TargetIds["target_ids"] --> DecodePredict["_decode_and_predict()"]
        EncoderOutput --> DecodePredict
        
        DecodePredict --> TrainingCheck{"training?"}
        TrainingCheck -->|Yes| TeacherForcing["_decode()<br/>Teacher forcing"]
        TrainingCheck -->|No| BeamSearch["_predict()<br/>Beam search"]
        
        TeacherForcing --> DecoderStack["DecoderStack<br/>Causal attention"]
        BeamSearch --> BeamDecoding["left2right_decode()<br/>Incremental generation"]
    end
    
    subgraph "Output Generation"
        DecoderStack --> LogitsGen["Embedding.linear()<br/>Vocabulary projection"]
        BeamDecoding --> LogitsGen
        LogitsGen --> Predictions["(log_probs, logits, pred_ids)"]
    end
```

**Sources:** [bigbird/core/modeling.py:456-468](), [bigbird/core/modeling.py:218-243](), [bigbird/core/modeling.py:420-454]()

## Component Integration Patterns

### Shared Embedding Strategy

Both model classes utilize the same `EmbeddingLayer` with different configurations:

| Parameter | BertModel | TransformerModel |
|-----------|-----------|------------------|
| `use_token_type` | `True` | `False` |
| `num_token_types` | `params["type_vocab_size"]` | `None` |
| `use_position_embeddings` | `True` | `True` |
| `max_position_embeddings` | Configurable | Configurable |

### Variable Scope Management

```mermaid
graph LR
    ModelScope["Model Scope<br/>params['scope']"] --> VariableScope["tf.variable_scope<br/>AUTO_REUSE"]
    VariableScope --> ComponentInit["Component Initialization<br/>Shared variable space"]
    
    ComponentInit --> EmbedderVars["Embedder Variables<br/>Token, position, type embeddings"]
    ComponentInit --> EncoderVars["Encoder Variables<br/>Multi-layer parameters"]
    ComponentInit --> ModelVars["Model-specific Variables<br/>Pooler or decoder"]
```

**Sources:** [bigbird/core/modeling.py:80-81](), [bigbird/core/modeling.py:203-204](), [bigbird/core/modeling.py:60-61](), [bigbird/core/modeling.py:183-184]()

The core architecture establishes a flexible foundation that automatically adapts attention mechanisms based on sequence requirements while maintaining consistent interfaces across different model types. This design enables efficient processing of both short and long sequences through the same codebase with minimal configuration changes.

---

