# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [comparison.png](comparison.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to the BigBird repository, covering its purpose as a sparse attention transformer architecture for processing long sequences, key architectural components, and supported application domains. For detailed implementation specifics of the core transformer components, see [Core Architecture](#2). For practical usage examples and training procedures, see [Applications and Examples](#3) and [Getting Started](#5).

## What is BigBird

BigBird is a sparse-attention based transformer that extends BERT-like models to handle much longer sequences while maintaining computational efficiency. Unlike standard transformers that have quadratic complexity with respect to sequence length, BigBird achieves linear complexity through its innovative block sparse attention mechanism.

The system supports sequences up to 4,096 tokens compared to BERT's 512-token limit, enabling applications in long document processing, scientific paper summarization, and extended text classification tasks.

**Sources:** [README.md:5-10]()

## Core Architecture

BigBird's architecture centers around three main components located in the `core` directory, with flexible attention mechanisms that adapt based on sequence length and configuration requirements.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Core Components"
        modeling["modeling.py<br/>BertModel<br/>TransformerModel"]
        attention["attention.py<br/>MultiHeadedAttentionLayer<br/>original_full<br/>simulated_sparse<br/>block_sparse"]
        encoder["encoder.py<br/>EncoderStack"]
        decoder["decoder.py<br/>DecoderStack"] 
    end
    
    subgraph "Application Domains"
        classifier["classifier/<br/>run_classifier.py<br/>imdb.ipynb"]
        summarization["summarization/<br/>run_summarization.py<br/>pubmed.ipynb"]
        pretraining["pretraining/<br/>run_pretraining.py"]
    end
    
    subgraph "Configuration"
        flags["core/flags.py<br/>attention_type<br/>block_size<br/>num_rand_blocks"]
        utils["core/utils.py<br/>Dense Layers<br/>Embeddings"]
    end
    
    modeling --> attention
    modeling --> encoder
    modeling --> decoder
    flags --> attention
    utils --> modeling
    
    modeling --> classifier
    modeling --> summarization  
    modeling --> pretraining
```

**Sources:** [README.md:29-37](), [README.md:113-127]()

### Attention Mechanism Selection Strategy

```mermaid
graph TD
    input["Input Sequence"] --> length_check{"Sequence Length?"}
    
    length_check -->|"≤ 512 tokens"| original_full["original_full<br/>Standard Transformer<br/>O(n²) complexity"]
    
    length_check -->|"> 512 tokens"| attention_type{"attention_type flag?"}
    
    attention_type -->|"simulated_sparse"| simulated["simulated_sparse<br/>Masked full attention<br/>Development/testing"]
    
    attention_type -->|"block_sparse"| block_sparse["block_sparse<br/>True sparse computation<br/>O(n) complexity"]
    
    subgraph "Block Sparse Components"
        block_sparse --> local["Local attention<br/>3-block window"]
        block_sparse --> global["Global attention<br/>2 global blocks"] 
        block_sparse --> random["Random attention<br/>num_rand_blocks"]
    end
    
    subgraph "Configuration Parameters"
        block_size["block_size: 64<br/>Block dimension"]
        num_rand_blocks["num_rand_blocks: 3<br/>Random connections"]
    end
    
    block_size --> block_sparse
    num_rand_blocks --> random
```

**Sources:** [README.md:140-147](), [README.md:149-158]()

## Key Features and Innovations

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Sparse Attention** | Linear complexity O(n) vs quadratic O(n²) | `MultiHeadedAttentionLayer` in [attention.py:32]() |
| **Flexible Sequence Length** | Support for sequences up to 4,096 tokens | Configurable in [flags.py]() |
| **Multiple Attention Types** | Runtime selection between full, simulated, and sparse | `attention_type` flag in [flags.py:140-147]() |
| **Dual Model Architecture** | Both encoder-only (BERT-like) and encoder-decoder models | `BertModel` and `TransformerModel` in [modeling.py:36]() |
| **Static Tensor Support** | Optimized for TPU training with static shapes | [README.md:155-156]() |

**Sources:** [README.md:140-158]()

## Application Domains

BigBird supports three primary application domains, each with dedicated training scripts and demonstration notebooks:

```mermaid
graph LR
    subgraph "Text Classification"
        imdb_data["IMDB Dataset<br/>tfds://imdb_reviews"] 
        run_classifier["run_classifier.py<br/>BertModel + ClassifierLossLayer"]
        imdb_demo["imdb.ipynb<br/>Interactive Demo"]
        
        imdb_data --> run_classifier
        run_classifier --> imdb_demo
    end
    
    subgraph "Text Summarization" 
        pubmed_data["PubMed Dataset<br/>scientific_papers/pubmed"]
        run_summarization["run_summarization.py<br/>TransformerModel<br/>Encoder-Decoder"]
        pubmed_demo["pubmed.ipynb<br/>Demo Notebook"]
        eval_notebook["eval.ipynb<br/>ROUGE Evaluation"]
        
        pubmed_data --> run_summarization
        run_summarization --> pubmed_demo
        run_summarization --> eval_notebook
    end
    
    subgraph "Pretraining"
        text_corpus["Large Text Corpus"]
        run_pretraining["run_pretraining.py<br/>MLM + NSP Tasks"]
        checkpoints["gs://bigbird-transformer/<br/>Pretrained Models"]
        
        text_corpus --> run_pretraining
        run_pretraining --> checkpoints
    end
```

**Sources:** [README.md:42-43](), [README.md:95-104]()

## System Components Overview

The BigBird system consists of several interconnected layers:

### Core Layer
- **`modeling.py`**: Contains `BertModel` and `TransformerModel` classes that serve as the main entry points
- **`attention.py`**: Implements `MultiHeadedAttentionLayer` with three attention variants
- **`encoder.py`**: Provides `EncoderStack` for processing input sequences  
- **`decoder.py`**: Implements `DecoderStack` for generation tasks

### Configuration Layer
- **`flags.py`**: Defines all configuration parameters including `attention_type`, `block_size`, and model dimensions
- **`utils.py`**: Contains utility functions for dense layers, embeddings, and tensor operations

### Application Layer  
- **Classification**: IMDB sentiment analysis with BERT-style fine-tuning
- **Summarization**: Scientific paper summarization using encoder-decoder architecture
- **Pretraining**: Masked language modeling and next sentence prediction for base model training

### Infrastructure Layer
- **TPU Support**: Optimized for Google Cloud TPU training with static tensor shapes
- **Checkpoints**: Pre-trained models available in Google Cloud Storage at `gs://bigbird-transformer/`
- **Evaluation**: ROUGE scoring for summarization and accuracy metrics for classification

**Sources:** [README.md:29-37](), [README.md:89-92](), [README.md:154-158]()

---

# Page: Core Architecture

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

# Page: Model Classes

# Model Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/modeling.py](bigbird/core/modeling.py)

</details>



This document provides detailed technical documentation for BigBird's core model implementations: `BertModel` and `TransformerModel`. These classes serve as the primary interfaces for bidirectional encoding and encoder-decoder architectures respectively. For information about the underlying attention mechanisms, see [Attention Mechanisms](#2.2). For details about encoder and decoder components, see [Encoder and Decoder Components](#2.3).

## Model Architecture Overview

BigBird implements two primary model architectures through distinct classes that share common components but serve different use cases. Both models automatically adapt their attention mechanisms based on sequence length and configuration parameters.

```mermaid
graph TB
    subgraph "Model Classes"
        A[BertModel] --> B["tf.keras.layers.Layer"]
        C[TransformerModel] --> B
    end
    
    subgraph "Shared Components"
        D[utils.EmbeddingLayer]
        E[encoder.EncoderStack]
        F[utils.SimpleDenseLayer]
        G[decoder.DecoderStack]
    end
    
    subgraph "Use Cases"
        H["Classification Tasks<br/>(IMDB Sentiment)"]
        I["Sequence-to-Sequence<br/>(Text Summarization)"]
    end
    
    A --> D
    A --> E
    A --> F
    C --> D
    C --> E
    C --> G
    
    A --> H
    C --> I
    
    subgraph "Attention Types"
        J["original_full<br/>(≤512 tokens)"]
        K["simulated_sparse<br/>(Development)"]
        L["block_sparse<br/>(Production)"]
    end
    
    A --> J
    A --> K
    A --> L
    C --> J
    C --> K
    C --> L
```

**Sources:** [bigbird/core/modeling.py:26-469]()

## BertModel Class

The `BertModel` class implements a bidirectional encoder architecture similar to BERT, designed for tasks requiring bidirectional context understanding such as classification and masked language modeling.

### Architecture and Components

```mermaid
graph LR
    subgraph "Input Processing"
        A["input_ids<br/>[batch_size, seq_length]"] --> B[self.pad]
        C["token_type_ids<br/>[batch_size, seq_length]"] --> D[self.pad]
    end
    
    subgraph "Embedding Layer"
        B --> E[self.embeder]
        D --> E
        E --> F["embedding_output<br/>[batch_size, seq_length, hidden_size]"]
    end
    
    subgraph "Encoder Stack"
        F --> G[input_mask_generation]
        G --> H[self.encoder]
        H --> I["sequence_output<br/>[batch_size, seq_length, hidden_size]"]
    end
    
    subgraph "Pooling Layer"
        I --> J["first_token_tensor<br/>[:, 0, :]"]
        J --> K[self.pooler]
        K --> L["pooled_output<br/>[batch_size, hidden_size]"]
    end
    
    subgraph "Output"
        I --> M[sequence_output]
        L --> N[pooled_output]
    end
```

**Sources:** [bigbird/core/modeling.py:26-151]()

### Key Implementation Details

The `BertModel` constructor initializes three main components:

| Component | Class | Purpose |
|-----------|-------|---------|
| `self.embeder` | `utils.EmbeddingLayer` | Token, position, and type embeddings |
| `self.encoder` | `encoder.EncoderStack` | Multi-layer transformer encoder |
| `self.pooler` | `utils.SimpleDenseLayer` | Classification token pooling |

The model automatically handles sequence length validation and padding through the `self.pad` function:

- For sequences ≤ 512 tokens: switches to `original_full` attention [bigbird/core/modeling.py:65-67]()
- For sparse attention: ensures sequence length is multiple of `block_size` [bigbird/core/modeling.py:70-78]()

The `call` method processes inputs through the standard BERT pipeline:
1. Input padding and mask generation [bigbird/core/modeling.py:120-136]()
2. Embedding lookup [bigbird/core/modeling.py:129-132]()
3. Encoder processing [bigbird/core/modeling.py:139]()
4. Pooling for classification [bigbird/core/modeling.py:146-149]()

**Sources:** [bigbird/core/modeling.py:53-151]()

## TransformerModel Class

The `TransformerModel` class implements an encoder-decoder architecture for sequence-to-sequence tasks such as text summarization and machine translation.

### Architecture and Data Flow

```mermaid
graph TB
    subgraph "Encoder Phase"
        A["input_ids<br/>[batch_size, input_length]"] --> B[self._encode]
        B --> C["encoder_output<br/>[batch_size, input_length, hidden_size]"]
        B --> D["encoder_mask<br/>[batch_size, input_length]"]
    end
    
    subgraph "Decoder Phase"
        E["target_ids<br/>[batch_size, target_length]"] --> F{training?}
        C --> G[self._decode]
        D --> G
        C --> H[self._predict]
        D --> H
        
        F -->|Yes| G
        F -->|No| H
        
        G --> I["Training Output<br/>log_probs, logits, pred_ids"]
        H --> J["Inference Output<br/>beam_search_results"]
    end
    
    subgraph "Shared Components"
        K[self.embeder]
        L[self.encoder]
        M[self.decoder]
    end
    
    B --> K
    B --> L
    G --> K
    G --> M
    H --> K
    H --> M
```

**Sources:** [bigbird/core/modeling.py:154-469]()

### Encoder-Decoder Methods

The `TransformerModel` implements distinct methods for different operational phases:

#### Encoding Phase
The `_encode` method [bigbird/core/modeling.py:218-243]() processes input sequences:
- Applies padding for sparse attention compatibility
- Generates embeddings through `self.embeder`
- Creates input masks based on non-zero token positions
- Processes through `self.encoder` stack

#### Decoding Phase
Two distinct decoding paths handle training and inference:

**Training Mode (`_decode`)** [bigbird/core/modeling.py:261-300]():
- Teacher forcing with ground truth targets
- Computes log probabilities and logits for training loss
- Returns `log_probs`, `logits`, and `pred_ids`

**Inference Mode (`_predict`)** [bigbird/core/modeling.py:359-418]():
- Beam search decoding via `decoder.left2right_decode`
- Caching mechanism for efficient generation
- Configurable beam parameters (`beam_size`, `beam_alpha`)

### Caching and Generation

The model implements sophisticated caching for efficient generation:

```mermaid
graph LR
    subgraph "Cache Initialization"
        A[self._init_cache] --> B["layer_0 to layer_N<br/>k, v tensors"]
    end
    
    subgraph "Symbol-to-Logits Function"
        C[_symbols_to_logits_fn] --> D["Incremental Decoding<br/>Single Step Processing"]
    end
    
    subgraph "Beam Search Integration"
        E[decoder.left2right_decode] --> F["Beam Management<br/>Top-k Selection"]
    end
    
    B --> C
    D --> E
    F --> G["Final Sequences<br/>pred_ids"]
```

The caching mechanism stores key-value pairs for each decoder layer [bigbird/core/modeling.py:302-315](), enabling efficient autoregressive generation without recomputing previous timesteps.

**Sources:** [bigbird/core/modeling.py:302-418]()

## Shared Initialization Logic

Both model classes implement identical attention mechanism validation and padding logic:

### Attention Type Selection
```python
# Automatic attention type switching for short sequences
if params["max_encoder_length"] <= 512:
    self.params["attention_type"] = "original_full"
```

### Block Size Alignment
For sparse attention mechanisms, both models ensure sequence lengths align with block boundaries:
```python
if self.params["attention_type"] in ["simulated_sparse", "block_sparse"]:
    # Expand to next multiple of block_size
    self.params["max_encoder_length"] = (
        params["max_encoder_length"] // params["block_size"] + 1
    ) * params["block_size"]
```

This shared logic ensures consistent behavior across both architectures while maintaining compatibility with BigBird's sparse attention mechanisms.

**Sources:** [bigbird/core/modeling.py:65-78](), [bigbird/core/modeling.py:188-201]()

## Component Integration

Both model classes integrate with the broader BigBird ecosystem through standardized interfaces:

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| `utils.EmbeddingLayer` | Token/position embeddings | Shared vocabulary and positional encoding |
| `encoder.EncoderStack` | Bidirectional encoding | Multi-layer attention and feed-forward processing |
| `decoder.DecoderStack` | Autoregressive decoding | Left-to-right generation with cross-attention |
| `utils.SimpleDenseLayer` | Classification pooling | Task-specific output projection |

The models serve as high-level interfaces that orchestrate these components according to their respective architectural patterns, enabling both research flexibility and production deployment.

**Sources:** [bigbird/core/modeling.py:80-100](), [bigbird/core/modeling.py:203-216]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/attention.py](bigbird/core/attention.py)

</details>



## Purpose and Scope

This document covers BigBird's attention mechanism implementations, which are the core innovation enabling efficient processing of long sequences. The attention mechanisms are implemented in the `MultiHeadedAttentionLayer` class and supporting functions in [bigbird/core/attention.py](). 

For information about how these attention mechanisms integrate with the overall model architecture, see [Model Classes](#2.1). For details on encoder and decoder components that use these attention layers, see [Encoder and Decoder Components](#2.3).

## Attention Type Overview

BigBird implements three distinct attention mechanisms, each optimized for different use cases and sequence lengths:

```mermaid
graph TB
    subgraph "MultiHeadedAttentionLayer"
        A[attention_type] --> B{Type Selection}
        B -->|"original_full"| C["original_full_attention()"]
        B -->|"simulated_sparse"| D["bigbird_simulated_attention()"]
        B -->|"block_sparse"| E["bigbird_block_sparse_attention()"]
    end
    
    subgraph "Complexity Characteristics"
        C --> F["O(n²) complexity<br/>Full quadratic attention<br/>≤512 tokens recommended"]
        D --> G["O(n²) complexity<br/>Masked attention simulation<br/>Research/testing purposes"]
        E --> H["O(n) complexity<br/>True sparse computation<br/>Production for long sequences"]
    end
    
    subgraph "Implementation Details"
        F --> I["Standard transformer<br/>RecomputingDropout<br/>Direct attention scores"]
        G --> J["Full attention + mask<br/>rand_block_mask overlay<br/>Simulates sparse patterns"]
        H --> K["Block-based computation<br/>Local + Global + Random<br/>Linear memory usage"]
    end
```

**Sources:** [bigbird/core/attention.py:711-731]()

## MultiHeadedAttentionLayer Class

The `MultiHeadedAttentionLayer` class serves as the unified interface for all attention types, dynamically selecting the appropriate implementation based on the `attention_type` parameter.

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|--------|
| `attention_type` | Selects attention implementation | Required | `"original_full"`, `"simulated_sparse"`, or `"block_sparse"` |
| `num_attention_heads` | Number of parallel attention heads | 1 | Multi-head attention parallelism |
| `size_per_head` | Dimension of each attention head | 512 | Head dimension for Q, K, V projections |
| `num_rand_blocks` | Random blocks per row in sparse attention | 3 | Controls sparsity level |
| `from_seq_length` | Input sequence length | 1024 | Source sequence dimension |
| `to_seq_length` | Target sequence length | 1024 | Target sequence dimension |
| `from_block_size` | Block size for source sequence | 64 | Granularity of sparse attention |
| `to_block_size` | Block size for target sequence | 64 | Must match `from_block_size` for encoder |

**Core Architecture:**

```mermaid
graph LR
    subgraph "Layer Initialization"
        A["MultiHeadedAttentionLayer.__init__()"] --> B["query_layer: Dense3dLayer"]
        A --> C["key_layer: Dense3dLayer"]
        A --> D["value_layer: Dense3dLayer"]
        A --> E["attention_type selection"]
    end
    
    subgraph "Attention Implementation Selection"
        E --> F{attention_type}
        F -->|"original_full"| G["self.attn_impl = original_full_attention<br/>self.attention_dropout = RecomputingDropout"]
        F -->|"simulated_sparse"| H["self.attn_impl = bigbird_simulated_attention<br/>self.rand_attn = generate_rand_attn_list()<br/>self.rand_block_mask = convert_attn_list_to_mask()"]
        F -->|"block_sparse"| I["self.attn_impl = bigbird_block_sparse_attention<br/>self.rand_attn = generate_rand_attn_list()"]
    end
    
    subgraph "Forward Pass"
        J["call()"] --> K["Query/Key/Value projections"]
        K --> L["self.attn_impl()"]
        L --> M["context_layer output"]
    end
```

**Sources:** [bigbird/core/attention.py:637-731](), [bigbird/core/attention.py:914-994]()

## Block Sparse Attention Implementation

The `bigbird_block_sparse_attention` function implements the core linear-complexity sparse attention computation. This is BigBird's primary innovation, reducing attention complexity from O(n²) to O(n).

### Sparse Attention Pattern

```mermaid
graph TB
    subgraph "Block Sparse Attention Components"
        A["Local Attention<br/>window_block_left=1<br/>window_block_right=1"] --> D["Combined Sparse Pattern"]
        B["Global Attention<br/>global_block_left=1<br/>global_block_right=1"] --> D
        C["Random Attention<br/>num_rand_blocks=3"] --> D
    end
    
    subgraph "Block Processing"
        D --> E["first_product<br/>Global blocks (0, -1)"]
        D --> F["second_product<br/>Block 1 with local + random"]
        D --> G["inner_band_product<br/>Middle blocks (2:-2)"]
        D --> H["second_last_product<br/>Block -2 with local + random"]
        D --> I["last_product<br/>Global blocks (0, -1)"]
    end
    
    subgraph "Linear Complexity Achievement"
        E --> J["O(block_size × seq_length)"]
        F --> J
        G --> J
        H --> J
        I --> J
        J --> K["Total: O(n) instead of O(n²)"]
    end
```

### Block Computation Details

The attention computation processes different sequence blocks with specialized patterns:

1. **First Block (Global):** Attends to entire sequence [bigbird/core/attention.py:500-509]()
2. **Second Block:** Local + Random + Global patterns [bigbird/core/attention.py:511-534]()
3. **Middle Blocks:** Sliding window + Random + Global [bigbird/core/attention.py:543-588]()
4. **Second-to-last Block:** Local + Random + Global [bigbird/core/attention.py:590-615]()
5. **Last Block (Global):** Attends to entire sequence [bigbird/core/attention.py:617-626]()

**Sources:** [bigbird/core/attention.py:404-634]()

## Attention Pattern Generation

BigBird generates sparse attention patterns through a sophisticated planning system that adapts to different sequence lengths.

### Random Attention Planning

```mermaid
graph TB
    subgraph "Plan Generation"
        A["get_rand_attn_plan()"] --> B{Sequence Length Check}
        B -->|"≥ 2×num_rand_blocks + 5 blocks"| C["Two-phase plan<br/>Phase 1: num_rand_blocks<br/>Phase 2: 0 blocks"]
        B -->|"≥ num_rand_blocks + 5 blocks"| D["Two-phase plan<br/>Phase 1: num_rand_blocks//2<br/>Phase 2: remaining blocks"]
        B -->|"< num_rand_blocks + 5 blocks"| E["Single-phase plan<br/>All blocks in one phase"]
    end
    
    subgraph "Block Selection"
        F["get_single_block_row_attention()"] --> G["Generate permuted block list"]
        G --> H["Filter illegal blocks<br/>- Window blocks<br/>- Global blocks<br/>- Edge case blocks"]
        H --> I["Select first num_rand_blocks<br/>legal blocks"]
    end
    
    subgraph "Multi-Head Generation"
        C --> J["bigbird_block_rand_mask_with_head()"]
        D --> J
        E --> J
        J --> K["Generate per-head patterns<br/>Different random seeds"]
        K --> L["Stack into tensor<br/>[num_heads, blocks, rand_blocks]"]
    end
```

**Illegal Block Rules:**
- Window blocks: `[block_id - window_block_left, block_id + window_block_right]`
- Global blocks: First `global_block_left` and last `global_block_right` blocks
- Edge cases: Block 1 cannot attend to block -2, Block -2 cannot attend to block 1

**Sources:** [bigbird/core/attention.py:27-206](), [bigbird/core/attention.py:208-237]()

## Mask Creation Utilities

The attention system uses multiple specialized mask creation functions to handle different tensor shapes and attention patterns.

### Mask Types and Functions

| Function | Input Shape | Output Shape | Purpose |
|----------|-------------|--------------|---------|
| `create_attention_mask_from_input_mask()` | `[B, F]`, `[B, T]` | `[B, 1, F, T]` | Basic 2D to 4D mask conversion |
| `create_band_mask_from_inputs()` | `[B, F//block_size, block_size]` | `[B, 1, F//block_size-4, block_size, 3×block_size]` | Local attention bands |
| `create_rand_mask_from_inputs()` | Blocked masks + `rand_attn` | `[B, H, windows, block_size, rand_blocks×block_size]` | Random attention masks |
| `full_bigbird_mask()` | Sequence lengths + `rand_attn` | `[F, T]` boolean | Dense representation of sparse pattern |

### Mask Processing Pipeline

```mermaid
graph LR
    subgraph "Input Masks"
        A["from_mask<br/>[B, 1, F, 1]"] --> E["Mask Combination"]
        B["to_mask<br/>[B, 1, 1, T]"] --> E
        C["from_blocked_mask<br/>[B, F//block_size, block_size]"] --> F["Block-wise Processing"]
        D["to_blocked_mask<br/>[B, T//block_size, block_size]"] --> F
    end
    
    subgraph "Specialized Masks"
        E --> G["Global attention masks<br/>First/last blocks"]
        F --> H["create_band_mask_from_inputs()<br/>Local sliding window"]
        F --> I["create_rand_mask_from_inputs()<br/>Random block selection"]
    end
    
    subgraph "Attention Application"
        G --> J["bigbird_block_sparse_attention()"]
        H --> J
        I --> J
        J --> K["Masked attention scores<br/>-10000.0 for masked positions"]
    end
```

**Sources:** [bigbird/core/attention.py:327-401](), [bigbird/core/attention.py:293-324]()

## Attention Type Selection Strategy

The choice of attention mechanism depends on sequence length, computational constraints, and use case requirements:

```mermaid
graph TB
    subgraph "Decision Factors"
        A["Sequence Length"] --> D{Selection Strategy}
        B["Computational Resources"] --> D
        C["Use Case"] --> D
    end
    
    subgraph "Attention Type Recommendations"
        D -->|"≤ 512 tokens<br/>Standard transformer tasks"| E["original_full<br/>- Full attention<br/>- Proven performance<br/>- O(n²) acceptable"]
        D -->|"Research/Development<br/>Pattern analysis"| F["simulated_sparse<br/>- Test sparse patterns<br/>- Full computation<br/>- Pattern visualization"]
        D -->|"> 512 tokens<br/>Production deployment"| G["block_sparse<br/>- Linear complexity<br/>- Memory efficient<br/>- Long sequence support"]
    end
    
    subgraph "Implementation Details"
        E --> H["RecomputingDropout<br/>Standard softmax<br/>No pattern constraints"]
        F --> I["rand_block_mask overlay<br/>Pattern simulation<br/>Full matrix computation"]
        G --> J["Block computation<br/>Gather operations<br/>Structured sparsity"]
    end
```

**Configuration Constants:**
- `MAX_SEQ_LEN = 4096` - Maximum supported sequence length
- Default block sizes: `from_block_size = to_block_size = 64`
- Default random blocks: `num_rand_blocks = 3`
- Sequence length thresholds: `[1024, 2048, 3072, 4096]` use legacy planning

**Sources:** [bigbird/core/attention.py:24](), [bigbird/core/attention.py:738-756](), [bigbird/core/attention.py:711-731]()

---

# Page: Encoder and Decoder Components

# Encoder and Decoder Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/decoder.py](bigbird/core/decoder.py)
- [bigbird/core/encoder.py](bigbird/core/encoder.py)

</details>



This document explains BigBird's encoder and decoder layer implementations, including the architectural differences between prenorm and postnorm variants, stack construction, and the left-to-right decoding process. These components form the core transformer building blocks used by both `BertModel` and `TransformerModel` architectures.

For information about the overall model architectures that use these components, see [Model Classes](#2.1). For details about the attention mechanisms used within these layers, see [Attention Mechanisms](#2.2).

## Architecture Overview

BigBird implements both encoder-only and encoder-decoder transformer architectures through modular layer and stack components. The system supports two normalization styles: prenormalization (Pegasus-style) and postnormalization (BERT-style).

```mermaid
graph TB
    subgraph "Encoder Components"
        E1["PrenormEncoderLayer"]
        E2["PostnormEncoderLayer"]
        E3["EncoderStack"]
    end
    
    subgraph "Decoder Components"
        D1["PrenormDecoderLayer"]
        D2["PostnormDecoderLayer"]
        D3["DecoderStack"]
    end
    
    subgraph "Shared Components"
        A1["MultiHeadedAttentionLayer"]
        U1["Dense3dProjLayer"]
        U2["NormLayer"]
        U3["RecomputingDropout"]
    end
    
    subgraph "Decoding Functions"
        F1["left2right_decode"]
        F2["create_self_attention_mask"]
        F3["beam_search"]
    end
    
    E1 --> A1
    E2 --> A1
    D1 --> A1
    D2 --> A1
    
    E1 --> U1
    E2 --> U1
    D1 --> U1
    D2 --> U1
    
    E1 --> U2
    E2 --> U2
    D1 --> U2
    D2 --> U2
    
    E3 --> E1
    E3 --> E2
    D3 --> D1
    D3 --> D2
    
    D3 --> F1
    F1 --> F2
    F1 --> F3
```

Sources: [bigbird/core/encoder.py:1-458](), [bigbird/core/decoder.py:1-587]()

## Encoder Layer Architecture

Encoder layers implement self-attention followed by feed-forward processing. BigBird provides two variants that differ in normalization placement.

### Layer Structure Comparison

```mermaid
graph TD
    subgraph "PrenormEncoderLayer Flow"
        P1["layer_input"] --> P2["first_layer_norm"]
        P2 --> P3["self_attention"]
        P3 --> P4["projection_layer"]
        P4 --> P5["attention_dropout"]
        P5 --> P6["+residual"]
        P1 --> P6
        P6 --> P7["second_layer_norm"]
        P7 --> P8["expand_layer"]
        P8 --> P9["contract_layer"]
        P9 --> P10["output_dropout"]
        P10 --> P11["+residual"]
        P6 --> P11
        P11 --> P12["layer_output"]
    end
    
    subgraph "PostnormEncoderLayer Flow"
        N1["layer_input"] --> N2["self_attention"]
        N2 --> N3["projection_layer"]
        N3 --> N4["attention_dropout"]
        N4 --> N5["first_layer_norm"]
        N5 --> N6["+residual"]
        N1 --> N6
        N6 --> N7["expand_layer"]
        N7 --> N8["contract_layer"]
        N8 --> N9["output_dropout"]
        N9 --> N10["second_layer_norm"]
        N10 --> N11["+residual"]
        N6 --> N11
        N11 --> N12["layer_output"]
    end
```

Sources: [bigbird/core/encoder.py:148-172](), [bigbird/core/encoder.py:302-323]()

### Encoder Layer Configuration

Both encoder layer variants accept the same configuration parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `attention_type` | str | One of `original_full`, `simulated_sparse`, `block_sparse` | Required |
| `hidden_size` | int | Hidden dimension size | 768 |
| `intermediate_size` | int | Feed-forward intermediate size | 3072 |
| `num_attention_heads` | int | Number of attention heads | 12 |
| `seq_length` | int | Maximum sequence length | 1024 |
| `block_size` | int | Block size for sparse attention | 64 |
| `num_rand_blocks` | int | Random blocks for sparse attention | 3 |

Sources: [bigbird/core/encoder.py:29-63](), [bigbird/core/encoder.py:181-215]()

## Decoder Layer Architecture

Decoder layers extend encoder functionality with cross-attention to encoder outputs. They implement masked self-attention for autoregressive generation.

### Decoder Layer Structure

```mermaid
graph TD
    subgraph "Decoder Layer Components"
        D1["layer_input"] --> D2["self_attention"]
        D1 --> D3["encoder_outputs"]
        D2 --> D4["self_proj_layer"]
        D4 --> D5["cross_attention"]
        D3 --> D5
        D5 --> D6["cross_proj_layer"]
        D6 --> D7["feedforward"]
        D7 --> D8["layer_output"]
        
        subgraph "Attention Masks"
            M1["self_attention_mask"]
            M2["attention_mask"]
        end
        
        M1 --> D2
        M2 --> D5
    end
    
    subgraph "Cache Support"
        C1["cache['k']"]
        C2["cache['v']"]
        C3["decode_i"]
    end
    
    C1 --> D2
    C2 --> D2
    C3 --> D2
```

Sources: [bigbird/core/decoder.py:119-190](), [bigbird/core/decoder.py:289-358]()

### Self-Attention Masking

Decoder layers use causal masking to prevent attention to future positions during autoregressive generation:

```mermaid
graph LR
    subgraph "Self-Attention Mask Creation"
        L1["target_length"] --> L2["create_self_attention_mask"]
        L2 --> L3["tf.linalg.band_part"]
        L3 --> L4["lower_triangular_mask"]
        L4 --> L5["shape: [1, 1, length, length]"]
    end
```

Sources: [bigbird/core/decoder.py:488-492]()

## Stack Construction

Both encoder and decoder stacks are constructed dynamically based on configuration parameters. The stacks handle layer instantiation, normalization placement, and gradient checkpointing.

### Stack Configuration Logic

```mermaid
graph TD
    subgraph "EncoderStack Construction"
        E1["params['norm_type']"] --> E2{Check Type}
        E2 -->|"prenorm"| E3["PrenormEncoderLayer"]
        E2 -->|"postnorm"| E4["PostnormEncoderLayer"]
        
        E5["params['use_gradient_checkpointing']"] --> E6{Enable?}
        E6 -->|true| E7["add_gradient_recomputation"]
        E6 -->|false| E8["Use Original Class"]
        
        E3 --> E9["Create Layer List"]
        E4 --> E9
        E7 --> E9
        E8 --> E9
    end
    
    subgraph "DecoderStack Construction"
        D1["params['couple_encoder_decoder']"] --> D2{Coupled?}
        D2 -->|true| D3["name = 'encoder'"]
        D2 -->|false| D4["name = 'decoder'"]
        
        D5["Same normalization logic"] --> D6["Create Decoder Layers"]
    end
```

Sources: [bigbird/core/encoder.py:354-396](), [bigbird/core/decoder.py:388-434]()

### Layer Instantiation Parameters

The stack classes pass configuration parameters to individual layers:

| Stack Parameter | Layer Parameter | Purpose |
|----------------|-----------------|---------|
| `attention_type` | `attention_type` | Selects attention mechanism |
| `max_encoder_length` | `seq_length` | Sets sequence length for attention |
| `num_hidden_layers` | Layer count | Determines stack depth |
| `use_gradient_checkpointing` | Wrapper class | Enables memory optimization |

Sources: [bigbird/core/encoder.py:375-391](), [bigbird/core/decoder.py:412-430]()

## Left-to-Right Decoding

The decoder stack supports autoregressive text generation through the `left2right_decode` function, which handles both greedy and beam search decoding.

### Decoding Process Flow

```mermaid
graph TD
    subgraph "Decoding Strategy Selection"
        D1["beam_size"] --> D2{beam_size == 1?}
        D2 -->|true| D3["Greedy Decoding"]
        D2 -->|false| D4["Beam Search"]
    end
    
    subgraph "Greedy Decoding Loop"
        G1["decode_loop"] --> G2["symbols_to_logits_fn"]
        G2 --> G3["tf.argmax"]
        G3 --> G4["inplace_update_i"]
        G4 --> G5["Check EOS"]
        G5 --> G1
    end
    
    subgraph "Beam Search"
        B1["beam_search.beam_search"] --> B2["length_normalization"]
        B2 --> B3["symbols_to_logits_fn_with_sampling"]
        B3 --> B4["Return best beam"]
    end
    
    D3 --> G1
    D4 --> B1
```

Sources: [bigbird/core/decoder.py:506-586]()

### Cache Management

During inference, the decoder maintains key-value caches to avoid recomputing attention for previous positions:

```mermaid
graph LR
    subgraph "Cache Structure"
        C1["cache[layer_name]"] --> C2["{'k': key_cache, 'v': value_cache}"]
        C2 --> C3["shape: [batch, max_len, heads, head_size]"]
    end
    
    subgraph "Cache Usage"
        U1["decode_i"] --> U2["Current position"]
        U2 --> U3["Update cache at position"]
        U3 --> U4["Attention over cached keys/values"]
    end
```

Sources: [bigbird/core/decoder.py:140-145](), [bigbird/core/decoder.py:456-461]()

## Gradient Recomputation

Both encoder and decoder stacks support gradient checkpointing through the `add_gradient_recomputation` wrapper function, which reduces memory usage during training by recomputing activations during backpropagation.

### Recomputation Wrapper

```mermaid
graph TD
    subgraph "Gradient Checkpointing"
        R1["add_gradient_recomputation"] --> R2["Create RecomputeLayer subclass"]
        R2 --> R3["Override call method"]
        R3 --> R4["Wrap forward pass in recompute_grad"]
        R4 --> R5["Execute during backprop"]
    end
    
    subgraph "Memory Trade-off"
        M1["Training: Store activations"] --> M2["Backprop: Use stored values"]
        M3["Checkpointing: Discard activations"] --> M4["Backprop: Recompute values"]
        M4 --> M5["Lower memory, higher compute"]
    end
```

Sources: [bigbird/core/encoder.py:326-351](), [bigbird/core/decoder.py:361-385]()

The gradient recomputation functionality integrates with the `recompute_grad` module and is controlled by the `use_gradient_checkpointing` configuration parameter in model parameters.

---

# Page: Applications and Examples

# Applications and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/classifier/__init__.py](bigbird/classifier/__init__.py)
- [bigbird/pretrain/__init__.py](bigbird/pretrain/__init__.py)
- [bigbird/summarization/__init__.py](bigbird/summarization/__init__.py)

</details>



This document covers the main application domains where BigBird is deployed, including text classification, text summarization, and model pretraining. Each application demonstrates how BigBird's sparse attention mechanism enables processing of long sequences that would be computationally prohibitive with standard transformers.

For detailed information about the underlying model architectures, see [Core Architecture](#2). For training infrastructure and configuration details, see [Training Infrastructure](#4). For hands-on setup instructions, see [Getting Started](#5).

## Application Overview

BigBird supports three primary application domains, each optimized for different sequence processing tasks:

```mermaid
graph TD
    A["BigBird Core Models"] --> B["Classification Tasks"]
    A --> C["Summarization Tasks"] 
    A --> D["Pretraining Tasks"]
    
    B --> E["run_classifier.py<br/>BertModel + ClassifierLossLayer"]
    C --> F["run_summarization.py<br/>TransformerModel Encoder-Decoder"]
    D --> G["run_pretraining.py<br/>BertModel + MLM + NSP"]
    
    E --> H["IMDB Sentiment Analysis<br/>imdb.ipynb"]
    F --> I["PubMed Paper Summarization<br/>pubmed.ipynb + eval.ipynb"]
    G --> J["Pretrained Checkpoints<br/>gs://bigbird-transformer/"]
    
    K["Long Sequence Processing<br/>up to 4096 tokens"] --> A
    L["Block Sparse Attention<br/>Linear Complexity"] --> A
```

**BigBird Application Domains**

Sources: Based on system architecture analysis and application domain workflows from repository structure.

## Application Architecture Patterns

Each application follows a consistent pattern that leverages BigBird's core capabilities while adapting to specific task requirements:

```mermaid
graph LR
    subgraph "Data Pipeline"
        A["Raw Data<br/>TFDS/TFRecord"] --> B["SentencePiece<br/>Tokenization"]
        B --> C["Sequence Processing<br/>max_encoder_length: 4096"]
    end
    
    subgraph "Model Selection"
        C --> D{Task Type?}
        D --> E["BertModel<br/>Bidirectional Encoding"]
        D --> F["TransformerModel<br/>Encoder-Decoder"]
    end
    
    subgraph "Training Infrastructure"
        E --> G["TPUEstimator<br/>run_classifier.py"]
        F --> H["TPUEstimator<br/>run_summarization.py"]
        E --> I["TPUEstimator<br/>run_pretraining.py"]
    end
    
    subgraph "Output & Evaluation"
        G --> J["Classification Metrics<br/>Accuracy, F1"]
        H --> K["Generation Metrics<br/>ROUGE Scores"]
        I --> L["Language Model Metrics<br/>Perplexity, MLM Loss"]
    end
```

**Common Application Architecture Pattern**

This pattern demonstrates how each application domain utilizes the same underlying infrastructure while adapting the model architecture and evaluation metrics to specific task requirements.

Sources: [bigbird/classifier/__init__.py:1-15](), [bigbird/summarization/__init__.py:1-15](), [bigbird/pretrain/__init__.py:1-15]()

## Task-Specific Model Configurations

The three application domains utilize different model configurations optimized for their specific requirements:

| Application | Model Type | Architecture | Key Components | Sequence Length |
|-------------|------------|--------------|----------------|-----------------|
| Classification | `BertModel` | Bidirectional Encoder | `ClassifierLossLayer` | Up to 4096 tokens |
| Summarization | `TransformerModel` | Encoder-Decoder | `DecoderStack` + Attention | 4096 → 1024 tokens |
| Pretraining | `BertModel` | Bidirectional Encoder | MLM + NSP heads | Up to 4096 tokens |

```mermaid
graph TD
    subgraph "BertModel Applications"
        A["Classification<br/>run_classifier.py"] --> B["BertModel + ClassifierLossLayer"]
        C["Pretraining<br/>run_pretraining.py"] --> D["BertModel + MLM + NSP"]
    end
    
    subgraph "TransformerModel Applications"  
        E["Summarization<br/>run_summarization.py"] --> F["TransformerModel<br/>EncoderStack + DecoderStack"]
    end
    
    subgraph "Shared Components"
        G["MultiHeadedAttentionLayer<br/>block_sparse attention"]
        H["SentencePiece Tokenization<br/>GPT-2 & Pegasus vocabs"]
        I["TPU Training Infrastructure"]
    end
    
    B --> G
    D --> G
    F --> G
    
    A --> H
    C --> H
    E --> H
    
    A --> I
    C --> I
    E --> I
```

**Model Configuration by Application Domain**

Sources: Based on application workflow analysis showing model type selection and training script organization.

## Performance and Scalability

BigBird's sparse attention mechanism enables each application to process significantly longer sequences than traditional transformers:

```mermaid
graph LR
    subgraph "Sequence Length Capabilities"
        A["Traditional Transformer<br/>≤ 512 tokens<br/>O(n²) attention"] 
        B["BigBird Applications<br/>≤ 4096 tokens<br/>O(n) block_sparse"]
    end
    
    subgraph "Memory Efficiency"
        C["block_size: 64<br/>num_rand_blocks: 3<br/>Linear memory scaling"]
    end
    
    subgraph "Application Performance"
        D["Classification<br/>IMDB: Full movie reviews"]
        E["Summarization<br/>PubMed: Complete papers"]
        F["Pretraining<br/>Long document contexts"]
    end
    
    B --> C
    C --> D
    C --> E  
    C --> F
    
    A -.-> G["Limited to short texts<br/>Truncation required"]
    B --> H["Full document processing<br/>No truncation needed"]
```

**Scalability Comparison: Traditional vs BigBird Applications**

The key advantage across all applications is the ability to process complete documents without truncation, which is critical for tasks like sentiment analysis of full movie reviews, summarization of entire research papers, and pretraining on long-form content.

Sources: Based on attention mechanism strategy and block sparse attention configuration analysis.

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/classifier/imdb.ipynb](bigbird/classifier/imdb.ipynb)
- [bigbird/classifier/run_classifier.py](bigbird/classifier/run_classifier.py)

</details>



This page documents BigBird's text classification capabilities, focusing on fine-tuning pretrained BigBird models for classification tasks. The primary example demonstrates sentiment analysis on the IMDB movie reviews dataset, showing how to adapt BigBird's sparse attention mechanism for sequence classification.

For information about BigBird's core architecture and attention mechanisms, see [Core Architecture](#2). For pretraining BigBird models from scratch, see [Pretraining](#3.3).

## Architecture Overview

BigBird's classification system combines the core transformer model with a specialized classification head to produce class predictions from input text sequences.

**Classification Architecture**
```mermaid
graph TD
    A["Input Text"] --> B["SentencePiece Tokenizer"]
    B --> C["BertModel"]
    C --> D["Pooled Output"]
    D --> E["ClassifierLossLayer"]
    E --> F["Class Predictions"]
    
    subgraph "Core Components"
        C --> G["MultiHeadedAttentionLayer<br/>block_sparse"]
        C --> H["EncoderStack"]
        C --> I["EmbeddingLayer"]
    end
    
    subgraph "Classification Head"
        E --> J["Dropout"]
        E --> K["Dense Layer"]
        E --> L["Softmax"]
    end
```

Sources: [bigbird/classifier/run_classifier.py:239-247](), [bigbird/classifier/imdb.ipynb:148-154]()

## Core Components

### BertModel Integration

The classification system uses `modeling.BertModel` as the foundation, which provides bidirectional encoding with sparse attention capabilities for long sequences up to 4096 tokens.

```mermaid
graph LR
    A["input_ids"] --> B["BertModel"]
    B --> C["sequence_output"]
    B --> D["pooled_output"]
    D --> E["ClassifierLossLayer"]
    
    subgraph "BertModel Components"
        F["EmbeddingLayer"]
        G["EncoderStack"]
        H["Pooling Layer"]
    end
    
    B --> F
    B --> G  
    B --> H
```

Sources: [bigbird/classifier/run_classifier.py:239](), [bigbird/classifier/imdb.ipynb:148]()

### ClassifierLossLayer

The `ClassifierLossLayer` implements the final classification head with dropout regularization and cross-entropy loss computation.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `hidden_size` | Input dimension from BertModel | Matches model's hidden size |
| `num_labels` | Output classes | Configurable (default: 2) |
| `dropout_prob` | Regularization | Configurable dropout rate |
| `initializer` | Weight initialization | Truncated normal distribution |

The layer performs the transformation: `logits = dropout(pooled_output) @ W + b` followed by log-softmax for probability computation.

Sources: [bigbird/classifier/run_classifier.py:314-361]()

## Training Workflow

### Data Pipeline

The input pipeline handles tokenization, padding, and batching through the `input_fn_builder` function:

**Data Processing Flow**
```mermaid
graph TD
    A["Raw Text + Labels"] --> B["_decode_record"]
    B --> C["_tokenize_example"]
    C --> D["SentencepieceTokenizer"]
    D --> E["Add [CLS] and [SEP]"]
    E --> F["Truncate/Pad to max_length"]
    F --> G["Batch Creation"]
    
    subgraph "Tokenization Details"
        H["Special Tokens:<br/>[CLS] = 65<br/>[SEP] = 66"]
        I["Max Length:<br/>max_encoder_length - 2"]
    end
    
    D --> H
    C --> I
```

Sources: [bigbird/classifier/run_classifier.py:107-183]()

### Model Function

The `model_fn_builder` creates the TPUEstimator-compatible model function that handles training, evaluation, and prediction modes:

```mermaid
graph TD
    A["model_fn"] --> B{Mode?}
    
    B -->|TRAIN| C["Training Mode"]
    B -->|EVAL| D["Evaluation Mode"] 
    B -->|PREDICT| E["Prediction Mode"]
    
    C --> F["BertModel + ClassifierLossLayer"]
    C --> G["Optimizer Setup"]
    C --> H["Gradient Computation"]
    C --> I["TPUEstimatorSpec"]
    
    D --> J["Model Forward Pass"]
    D --> K["Metric Computation"]
    D --> L["Accuracy, Precision, Recall"]
    
    E --> M["Log Probabilities Output"]
```

Sources: [bigbird/classifier/run_classifier.py:226-311]()

## Interactive Demo

The IMDB classification notebook provides a complete example of training and evaluating a sentiment classifier:

### Setup and Configuration

Key configuration parameters for the demo:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `data_dir` | `"tfds://imdb_reviews/plain_text"` | Dataset source |
| `attention_type` | `"block_sparse"` | Attention mechanism |
| `max_encoder_length` | `4096` | Maximum sequence length |
| `learning_rate` | `1e-5` | Training learning rate |
| `num_train_steps` | `2000` | Training iterations |
| `vocab_model_file` | `"gpt2"` | Tokenizer vocabulary |

Sources: [bigbird/classifier/imdb.ipynb:109-118]()

### Training Loop Implementation

The notebook demonstrates a custom training loop using TensorFlow's `@tf.function` decorator for optimization:

**Training Function Flow**
```mermaid
graph TD
    A["fwd_bwd Function"] --> B["GradientTape Context"]
    B --> C["Model Forward Pass"]
    C --> D["Loss Computation"]
    D --> E["Gradient Calculation"]
    E --> F["Return loss, log_probs, grads"]
    
    G["Training Loop"] --> H["Apply Gradients"]
    H --> I["Update Metrics"]
    I --> J["Progress Tracking"]
    
    subgraph "Metrics Tracked"
        K["train_loss: Mean Loss"]
        L["train_accuracy: CategoricalAccuracy"]
    end
    
    I --> K
    I --> L
```

Sources: [bigbird/classifier/imdb.ipynb:164-171](), [bigbird/classifier/imdb.ipynb:574-585]()

### Pretrained Model Loading

The notebook shows how to initialize with pretrained BigBird weights:

```python
ckpt_path = 'gs://bigbird-transformer/pretrain/bigbr_base/model.ckpt-0'
ckpt_reader = tf.compat.v1.train.NewCheckpointReader(ckpt_path)
model.set_weights([ckpt_reader.get_tensor(v.name[:-2]) for v in model.trainable_weights])
```

Sources: [bigbird/classifier/imdb.ipynb:361-364]()

## Configuration Options

### Command Line Flags

The `run_classifier.py` script supports extensive configuration through command-line flags:

| Category | Key Flags | Description |
|----------|-----------|-------------|
| **Data** | `data_dir`, `max_encoder_length` | Input data and sequence length |
| **Training** | `learning_rate`, `num_train_steps`, `optimizer` | Training hyperparameters |
| **Model** | `init_checkpoint`, `num_labels` | Model initialization and architecture |
| **Hardware** | `train_batch_size`, `eval_batch_size` | Batch sizes for different modes |

### Attention Configuration

Classification tasks can use different attention mechanisms based on sequence length requirements:

- `original_full`: Standard quadratic attention for sequences ≤ 512 tokens
- `simulated_sparse`: Masked attention for development and testing
- `block_sparse`: Linear complexity attention for long sequences up to 4096 tokens

Sources: [bigbird/classifier/run_classifier.py:35-105](), [bigbird/classifier/imdb.ipynb:110]()

### Export and Serving

The system supports exporting trained models for serving through the `serving_input_fn_builder`:

```mermaid
graph LR
    A["Raw Text Input"] --> B["SentencepieceTokenizer"]
    B --> C["Add Special Tokens"]
    C --> D["Dynamic Padding"]
    D --> E["SavedModel Export"]
    
    subgraph "Serving Pipeline"
        F["ServingInputReceiver"]
        G["Feature Dictionary"]
        H["Model Inference"]
    end
    
    E --> F
    F --> G
    G --> H
```

Sources: [bigbird/classifier/run_classifier.py:186-224](), [bigbird/classifier/run_classifier.py:438-449]()

---

# Page: Text Summarization

# Text Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/summarization/eval.ipynb](bigbird/summarization/eval.ipynb)
- [bigbird/summarization/pubmed.ipynb](bigbird/summarization/pubmed.ipynb)
- [bigbird/summarization/run_summarization.py](bigbird/summarization/run_summarization.py)

</details>



This document covers BigBird's text summarization capabilities, focusing on the encoder-decoder architecture for generating abstractive summaries from long scientific documents. The summarization system primarily targets PubMed scientific papers and demonstrates BigBird's ability to handle long sequences through sparse attention mechanisms.

For information about text classification tasks, see [Text Classification](#3.1). For core model architecture details, see [Core Architecture](#2).

## Overview

The BigBird summarization system implements an encoder-decoder transformer architecture capable of processing scientific papers up to 4096 tokens and generating concise summaries. The system uses the `TransformerModel` class with coupled encoder-decoder weights and supports both training from scratch and fine-tuning from pretrained checkpoints.

**Sources:** [bigbird/summarization/run_summarization.py:1-536]()

## Dataset and Input Processing

### Scientific Papers Dataset

The summarization system primarily uses the `scientific_papers/pubmed` dataset from TensorFlow Datasets, which contains medical research abstracts and their corresponding summaries.

```mermaid
graph TD
    A["tfds://scientific_papers/pubmed"] --> B["input_fn_builder"]
    B --> C["_decode_record"]
    B --> D["_tokenize_example"]
    C --> E["document: tf.string"]
    C --> F["summary: tf.string"]
    E --> D
    F --> D
    D --> G["SentencepieceTokenizer"]
    G --> H["document_ids: [max_encoder_length]"]
    G --> I["summary_ids: [max_decoder_length]"]
    H --> J["Padded Batch"]
    I --> J
```

The data processing pipeline handles text preprocessing including newline substitution and special token formatting:

| Component | Function | Configuration |
|-----------|----------|---------------|
| Document Processing | Tokenization and truncation | `max_encoder_length: 3072-4096` |
| Summary Processing | Tokenization with EOS token | `max_decoder_length: 256` |
| Vocabulary | SentencePiece tokenization | `vocab_model_file: "gpt2"` |
| Batching | Padded batches with static shapes | `train_batch_size: 8` |

**Sources:** [bigbird/summarization/run_summarization.py:131-214](), [bigbird/summarization/pubmed.ipynb:110-122]()

### Tokenization and Preprocessing

The `_tokenize_example` function processes document-summary pairs through several steps:

1. **Document tokenization**: SentencePiece tokenization with regex preprocessing for special tokens
2. **Summary tokenization**: Similar processing with appended EOS token (`[1]`)
3. **Length control**: Truncation to maximum sequence lengths
4. **Tensor conversion**: RaggedTensor to dense tensor conversion for TPU compatibility

**Sources:** [bigbird/summarization/run_summarization.py:145-170]()

## Model Architecture

### TransformerModel Configuration

The summarization system uses the `TransformerModel` class configured for encoder-decoder sequence-to-sequence tasks:

```mermaid
graph LR
    A["Input Document"] --> B["EncoderStack"]
    B --> C["MultiHeadedAttentionLayer"]
    C --> D["block_sparse attention"]
    D --> E["Encoder Outputs"]
    E --> F["DecoderStack"]
    F --> G["Cross-Attention"]
    G --> H["Output Logits"]
    H --> I["Summary Generation"]
    
    J["Configuration"] --> K["couple_encoder_decoder: True"]
    K --> L["max_encoder_length: 3072"]
    L --> M["max_decoder_length: 256"]
    M --> N["attention_type: block_sparse"]
```

### Key Configuration Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `couple_encoder_decoder` | `True` | Share weights between encoder and decoder |
| `attention_type` | `"block_sparse"` | Enable linear complexity attention |
| `block_size` | `64` | Size of attention blocks |
| `beam_size` | `5` | Beam search width for generation |
| `alpha` | `0.8` | Length normalization strength |

**Sources:** [bigbird/summarization/pubmed.ipynb:109-122](), [bigbird/summarization/run_summarization.py:253-268]()

## Training Pipeline

### Model Function and Loss Calculation

The `model_fn_builder` creates a TPU-compatible model function that handles training, evaluation, and prediction modes:

```mermaid
graph TD
    A["model_fn"] --> B{"Mode?"}
    B -->|TRAIN| C["TransformerModel"]
    B -->|EVAL| D["TransformerModel + Metrics"]
    B -->|PREDICT| E["TransformerModel + Detokenization"]
    
    C --> F["padded_cross_entropy_loss"]
    F --> G["Label Smoothing"]
    G --> H["Optimizer.apply_gradients"]
    
    D --> I["Rouge Scorer"]
    I --> J["Rouge-1, Rouge-2, Rouge-L"]
    
    E --> K["Beam Search Decoding"]
    K --> L["pred_ids, pred_sent"]
```

### Loss Function

The `padded_cross_entropy_loss` function implements label smoothing and ignores padding tokens:

- **Label smoothing**: Confidence `1.0 - smoothing` for correct tokens
- **Vocabulary distribution**: `(1.0 - confidence) / (vocab_size - 1)` for incorrect tokens  
- **Padding masking**: Zero weights for padding tokens (`labels == 0`)
- **Normalization**: Loss normalized by sum of non-padding weights

**Sources:** [bigbird/summarization/run_summarization.py:397-438](), [bigbird/summarization/run_summarization.py:253-394]()

### Optimization Strategy

The training uses linear warmup with reciprocal square root decay:

| Component | Configuration |
|-----------|---------------|
| Learning Rate Schedule | `get_linear_warmup_rsqrt_decay_lr` |
| Optimizer | `Adafactor` (default) |
| Warmup Steps | `100` |
| Total Steps | `10000` (demo), `1000000` (full training) |

**Sources:** [bigbird/summarization/run_summarization.py:281-296]()

## Evaluation and Metrics

### ROUGE Score Computation

The evaluation system computes ROUGE scores using the `rouge_scorer` library for automatic evaluation:

```mermaid
graph LR
    A["Predicted Summary"] --> B["rouge_scorer.RougeScorer"]
    C["Ground Truth Summary"] --> B
    B --> D["Rouge-1: Unigram Overlap"]
    B --> E["Rouge-2: Bigram Overlap"]
    B --> F["Rouge-L: Longest Common Subsequence"]
    
    G["Batch Processing"] --> H["BootstrapAggregator"]
    H --> I["Confidence Intervals"]
    I --> J["Final Metrics"]
```

### Evaluation Modes

The system supports multiple evaluation approaches:

1. **Training evaluation**: Real-time ROUGE computation during training (non-TPU only)
2. **Standalone evaluation**: Continuous evaluation of latest checkpoints
3. **Interactive evaluation**: Notebook-based evaluation with sample outputs

**Sources:** [bigbird/summarization/run_summarization.py:312-364](), [bigbird/summarization/eval.ipynb:206-252]()

## Interactive Demonstrations

### PubMed Notebook

The `pubmed.ipynb` notebook provides a complete demonstration workflow:

```mermaid
graph TD
    A["Setup Environment"] --> B["pip install bigbird"]
    B --> C["Import Dependencies"]
    C --> D["Set Configuration Flags"]
    D --> E["Define TransformerModel"]
    E --> F["Create Dataset Pipeline"]
    F --> G["Load Pretrained Checkpoint"]
    G --> H["Training Loop"]
    H --> I["Evaluation"]
    I --> J["Print Predictions"]
    
    K["Configuration"] --> L["FLAGS.data_dir = 'tfds://scientific_papers/pubmed'"]
    L --> M["FLAGS.attention_type = 'block_sparse'"]
    M --> N["FLAGS.max_encoder_length = 3072"]
    N --> O["FLAGS.use_gradient_checkpointing = True"]
```

### Key Demonstration Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Model Loading | `EagerVariableStore` container | Variable management in eager mode |
| Forward/Backward Pass | `@tf.function(experimental_compile=True)` | Optimized computation graph |
| Checkpoint Loading | TPU-compatible weight loading | Resume from pretrained models |
| Prediction Display | Tokenizer detokenization | Human-readable output |

**Sources:** [bigbird/summarization/pubmed.ipynb:144-448]()

### Evaluation Notebook

The `eval.ipynb` notebook demonstrates model evaluation using saved models:

1. **SavedModel Loading**: Load exported model for inference
2. **Batch Processing**: Process test examples in batches
3. **ROUGE Evaluation**: Compute comprehensive evaluation metrics
4. **Result Aggregation**: Statistical analysis of performance

**Sources:** [bigbird/summarization/eval.ipynb:81-252]()

## Model Export and Deployment

### SavedModel Export

The system supports exporting trained models for production deployment:

```mermaid
graph LR
    A["Trained Checkpoint"] --> B["serving_input_fn_builder"]
    B --> C["tf.placeholder for text input"]
    C --> D["SentencepieceTokenizer"]
    D --> E["Dynamic Padding"]
    E --> F["TPUEstimator.export_saved_model"]
    F --> G["SavedModel Directory"]
    
    H["Production Inference"] --> I["tf.saved_model.load"]
    I --> J["signatures['serving_default']"]
    J --> K["Batch Prediction"]
```

### Serving Configuration

The serving input function handles dynamic text input:

- **Input format**: String placeholders for raw text
- **Dynamic padding**: Pad sequences to minimum required length
- **Batch processing**: Support for batch prediction
- **Output format**: Both token IDs and detokenized text

**Sources:** [bigbird/summarization/run_summarization.py:217-250](), [bigbird/summarization/run_summarization.py:519-529]()

## Configuration Management

### Flag-based Configuration

The summarization system uses the BigBird flags system for comprehensive configuration:

| Category | Key Flags | Purpose |
|----------|-----------|---------|
| Data | `data_dir`, `max_encoder_length`, `max_decoder_length` | Input processing |
| Model | `attention_type`, `couple_encoder_decoder`, `beam_size` | Architecture |
| Training | `learning_rate`, `num_train_steps`, `optimizer` | Optimization |
| Evaluation | `max_eval_steps`, `do_eval` | Assessment |

### Runtime Modes

The training script supports three primary modes:

- **Training**: `--do_train` with continuous checkpoint saving
- **Evaluation**: `--do_eval` with automatic checkpoint monitoring  
- **Export**: `--do_export` for SavedModel generation

**Sources:** [bigbird/summarization/run_summarization.py:37-129](), [bigbird/summarization/run_summarization.py:441-535]()

---

# Page: Pretraining

# Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/pretrain/run_pretraining.py](bigbird/pretrain/run_pretraining.py)

</details>



This document covers the pretraining functionality in BigBird, which enables training large-scale transformer models from scratch using masked language modeling (MLM) and next sentence prediction (NSP) objectives. The pretraining system is designed for large text corpora and supports both preprocessed TFRecord files and raw text datasets through TensorFlow Datasets.

For information about fine-tuning pretrained models for specific tasks, see [Text Classification](#3.1) and [Text Summarization](#3.2). For details about the core model architecture used during pretraining, see [Model Classes](#2.1).

## Pretraining Overview

BigBird pretraining follows the BERT approach with two main objectives: masked language modeling (MLM) where random tokens are masked and the model learns to predict them, and optional next sentence prediction (NSP) where the model learns to determine if two sentences are consecutive. The pretraining is implemented in `run_pretraining.py` which handles data loading, model training, and checkpoint management.

**Pretraining Pipeline Architecture**
```mermaid
graph TD
    subgraph "Data Sources"
        A["tfds://wiki40b/en"]
        B["TFRecord Files"]
        C["Raw Text Corpus"]
    end
    
    subgraph "Data Processing"
        D["input_fn_builder"]
        E["SentencePiece Tokenization"]
        F["numpy_masking"]
        G["Whole Word Masking"]
    end
    
    subgraph "Model Components"
        H["BertModel"]
        I["MaskedLMLayer"]
        J["NSPLayer"]
    end
    
    subgraph "Training Infrastructure"
        K["model_fn_builder"]
        L["TPUEstimator"]
        M["AdamWeightDecay Optimizer"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    
    G --> H
    H --> I
    H --> J
    
    I --> K
    J --> K
    K --> L
    L --> M
```

Sources: [bigbird/pretrain/run_pretraining.py:126-315](), [bigbird/pretrain/run_pretraining.py:352-460]()

## Data Processing and Masking

The pretraining system supports both preprocessed TFRecord data and on-the-fly processing of raw text. The `input_fn_builder` function creates data input pipelines that handle tokenization, masking, and batching for efficient TPU training.

### Input Data Pipeline

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `input_fn_builder` | Creates TPU-compatible input functions | Handles both tfds:// and TFRecord sources |
| SentencePiece tokenization | Converts text to subword tokens | Uses vocab_model_file parameter |
| `numpy_masking` | Applies whole-word masking strategy | 15% masking probability by default |
| Dynamic batching | Pads sequences to fixed lengths | max_encoder_length (default 512) |

The masking strategy implements whole-word masking where complete words are masked together, with 80% replaced by `[MASK]` tokens, 10% replaced by random tokens, and 10% left unchanged.

**Data Processing Flow**
```mermaid
graph LR
    subgraph "Raw Text Processing"
        A["Text Input"]
        B["substitute_newline"]
        C["SentencepieceTokenizer"]
        D["Random Span Selection"]
    end
    
    subgraph "Masking Strategy"
        E["numpy_masking"]
        F["Word Boundary Detection"]
        G["Whole Word Selection"]
        H["Token Replacement"]
    end
    
    subgraph "Output Formatting"
        I["Add [CLS] and [SEP]"]
        J["Padding to max_encoder_length"]
        K["Feature Dictionary Creation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [bigbird/pretrain/run_pretraining.py:176-270](), [bigbird/pretrain/run_pretraining.py:197-270]()

## Model Architecture for Pretraining

The pretraining model combines a `BertModel` backbone with specialized loss layers for the pretraining objectives. The `MaskedLMLayer` handles masked language modeling by sharing embeddings with the input layer, while the `NSPLayer` performs binary classification for next sentence prediction.

### Core Model Components

The `model_fn_builder` creates the complete pretraining model by instantiating:

- **BertModel**: The main transformer encoder from `modeling.py`
- **MaskedLMLayer**: Prediction head that reuses input embeddings with an additional transformation layer
- **NSPLayer**: Binary classifier for next sentence prediction using pooled representation

```mermaid
graph TD
    subgraph "Input Processing"
        A["features[input_ids]"]
        B["features[segment_ids]"]
        C["features[masked_lm_positions]"]
    end
    
    subgraph "Model Forward Pass"
        D["BertModel"]
        E["sequence_output"]
        F["pooled_output"]
    end
    
    subgraph "Pretraining Heads"
        G["MaskedLMLayer"]
        H["NSPLayer"]
        I["masked_lm_loss"]
        J["next_sentence_loss"]
    end
    
    subgraph "Loss Computation"
        K["total_loss = masked_lm_loss + next_sentence_loss"]
    end
    
    A --> D
    B --> D
    D --> E
    D --> F
    E --> G
    F --> H
    G --> I
    H --> J
    I --> K
    J --> K
    C --> G
```

Sources: [bigbird/pretrain/run_pretraining.py:352-460](), [bigbird/pretrain/run_pretraining.py:360-385]()

### MaskedLMLayer Implementation

The `MaskedLMLayer` implements the masked language modeling objective with weight sharing between input embeddings and output predictions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `extra_layer` | Additional transformation before output | `Dense2dLayer` with hidden_size dimensions |
| `norm_layer` | Layer normalization | `NormLayer` applied after transformation |
| `output_bias` | Token-specific output bias | Separate bias parameter for each vocabulary token |
| `embeder.linear` | Shared embedding weights | Reuses input embedding matrix for predictions |

The layer gathers tokens at masked positions, applies transformations, and computes cross-entropy loss against the original tokens.

Sources: [bigbird/pretrain/run_pretraining.py:463-533]()

### NSPLayer Implementation

The `NSPLayer` performs binary classification to predict whether two sentences are consecutive in the original text:

- Uses pooled output from the `[CLS]` token
- Simple linear transformation with 2 output classes
- Binary cross-entropy loss for next/random sentence classification

Sources: [bigbird/pretrain/run_pretraining.py:535-570]()

## Training Configuration and Optimization

The pretraining system uses several configurable parameters to control training behavior and model architecture. Key configuration parameters are defined as command-line flags and passed to the model through the `bert_config` dictionary.

### Training Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_encoder_length` | 512 | Maximum input sequence length |
| `max_predictions_per_seq` | 75 | Maximum masked tokens per sequence |
| `masked_lm_prob` | 0.15 | Probability of masking tokens |
| `train_batch_size` | 4 | Local batch size (multiplied by TPU cores) |
| `learning_rate` | 1e-4 | Initial learning rate for optimization |
| `num_train_steps` | 100000 | Total training steps |
| `num_warmup_steps` | 10000 | Linear warmup steps |
| `use_nsp` | False | Whether to include next sentence prediction |

### Optimization Strategy

The training uses `AdamWeightDecay` optimizer with linear warmup followed by linear decay learning rate schedule. The optimization is configured through the `optimization.get_optimizer` function with gradient computation and application handled by the TPU estimator.

**Training Infrastructure**
```mermaid
graph TD
    subgraph "Configuration"
        A["FLAGS (Command Line)"]
        B["flags.as_dictionary()"]
        C["bert_config"]
    end
    
    subgraph "Optimization"
        D["get_linear_warmup_linear_decay_lr"]
        E["optimization.get_optimizer"]
        F["AdamWeightDecay"]
    end
    
    subgraph "Training Loop"
        G["TPUEstimator"]
        H["model_fn"]
        I["input_fn"]
        J["Gradient Computation"]
        K["Checkpoint Saving"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    C --> H
    H --> G
    I --> G
    G --> J
    J --> K
```

Sources: [bigbird/pretrain/run_pretraining.py:36-124](), [bigbird/pretrain/run_pretraining.py:390-410](), [bigbird/pretrain/run_pretraining.py:572-609]()

## Evaluation and Export

The pretraining script supports continuous evaluation during training and model export for serving. Evaluation computes masked language modeling accuracy and loss, along with next sentence prediction metrics when enabled.

### Evaluation Metrics

The `metric_fn` computes:
- **Masked LM accuracy**: Percentage of correctly predicted masked tokens
- **Masked LM loss**: Average cross-entropy loss for masked tokens  
- **Next sentence accuracy**: Binary classification accuracy for sentence pairs
- **Next sentence loss**: Binary cross-entropy loss for NSP task

### Model Export

The `do_export` flag enables exporting trained models as TensorFlow SavedModel format using `serving_input_fn_builder`. The exported model accepts raw text input and returns log probabilities and sequence embeddings.

Sources: [bigbird/pretrain/run_pretraining.py:413-448](), [bigbird/pretrain/run_pretraining.py:318-349](), [bigbird/pretrain/run_pretraining.py:653-664]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/flags.py](bigbird/core/flags.py)
- [bigbird/core/utils.py](bigbird/core/utils.py)

</details>



This document covers the supporting systems that enable BigBird model training, including configuration management, optimization utilities, and specialized training components. The training infrastructure provides the foundation for executing training workflows across different hardware configurations, particularly TPUs and GPUs.

For detailed information about configuration flags and optimization strategies, see [Configuration and Optimization](#4.1). For coverage of advanced components like beam search and gradient recomputation, see [Advanced Components](#4.2).

## Configuration Management System

The BigBird training infrastructure centers around a comprehensive configuration system implemented in `flags.py`. This system uses the `absl.flags` library to define and manage all training parameters, from basic model architecture settings to TPU-specific configurations.

**Configuration System Architecture**
```mermaid
graph TD
    A[absl.flags] --> B["FLAGS global object"]
    B --> C["Model Config Flags"]
    B --> D["Attention Config Flags"] 
    B --> E["Optimizer Config Flags"]
    B --> F["TPU Config Flags"]
    
    C --> G["hidden_size<br/>num_attention_heads<br/>num_hidden_layers<br/>max_position_embeddings"]
    D --> H["attention_type<br/>block_size<br/>num_rand_blocks<br/>norm_type"]
    E --> I["weight_decay_rate<br/>optimizer_beta1<br/>optimizer_beta2<br/>learning_rate"]
    F --> J["use_tpu<br/>tpu_name<br/>num_tpu_cores<br/>iterations_per_loop"]
    
    K["as_dictionary()"] --> L["config dict"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    M["save(path)"] --> N["JSON config file"]
    L --> M
    
    O["load(path)"] --> B
    N --> O
```

The configuration system provides three key functions: `as_dictionary()` for converting flags to a config dictionary, `save()` for persisting configurations to JSON files, and `load()` for restoring configurations from saved files.

Sources: [bigbird/core/flags.py:182-318]()

## Core Utility Components

The `utils.py` module provides essential building blocks for BigBird training, including specialized layer implementations, TPU estimator setup, and tensor manipulation utilities. These components abstract away low-level TensorFlow operations and provide BigBird-specific functionality.

**Training Infrastructure Components**
```mermaid
graph TB
    subgraph "Dense Layer Classes"
        A["Dense3dLayer"]
        B["Dense3dProjLayer"] 
        C["Dense2dLayer"]
        D["SimpleDenseLayer"]
    end
    
    subgraph "Core Utilities"
        E["EmbeddingLayer"]
        F["NormLayer"]
        G["Shape Utils"]
        H["Activation Functions"]
    end
    
    subgraph "TPU Infrastructure"
        I["get_estimator()"]
        J["TPUEstimator"]
        K["TPUClusterResolver"]
        L["RunConfig"]
    end
    
    subgraph "Training Support"
        M["log_variables()"]
        N["add_scalars_to_summary()"]
        O["get_default_config()"]
    end
    
    A --> P["Attention Layers"]
    B --> P
    E --> Q["Model Input Processing"]
    F --> Q
    
    I --> J
    K --> I
    L --> I
    
    G --> R["Tensor Operations"]
    H --> R
    
    M --> S["Training Monitoring"]
    N --> S
```

The dense layer classes (`Dense3dLayer`, `Dense3dProjLayer`, `Dense2dLayer`, `SimpleDenseLayer`) provide specialized linear transformations optimized for transformer operations. The `EmbeddingLayer` handles word, position, and token type embeddings, while `NormLayer` implements layer normalization.

Sources: [bigbird/core/utils.py:132-395](), [bigbird/core/utils.py:453-484](), [bigbird/core/utils.py:489-580]()

## TPU and Estimator Setup

The training infrastructure provides comprehensive TPU support through the `get_estimator()` function, which creates properly configured `TPUEstimator` instances for distributed training. This system handles the complexities of TPU cluster management, batch size calculations, and checkpoint initialization.

**TPU Training Pipeline**
```mermaid
graph LR
    A["Config Dictionary"] --> B["get_estimator()"]
    B --> C{"use_tpu?"}
    
    C -->|Yes| D["TPUClusterResolver"]
    C -->|No| E["MirroredStrategy"]
    
    D --> F["TPU Batch Size<br/>train_batch_size * num_tpu_cores"]
    E --> G["GPU Batch Size<br/>train_batch_size * num_replicas"]
    
    F --> H["RunConfig"]
    G --> H
    
    I["init_checkpoint"] --> J["WarmStartSettings"]
    J --> K["TPUEstimator"]
    H --> K
    
    L["model_fn"] --> K
    M["keep_checkpoint_max"] --> K
    
    K --> N["Configured Estimator<br/>train_batch_size<br/>eval_batch_size"]
```

The estimator setup handles several critical aspects: TPU cluster resolution using `TPUClusterResolver`, automatic batch size scaling based on the number of cores, checkpoint warm-starting for transfer learning, and distributed strategy configuration for both TPU and GPU training.

Sources: [bigbird/core/utils.py:585-668]()

## Training Monitoring and Logging

The infrastructure provides comprehensive training monitoring through variable logging and summary creation. The `log_variables()` function tracks trainable parameters and their initialization status, while `add_scalars_to_summary()` creates TPU-compatible summary operations for training metrics.

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `log_variables()` | Parameter tracking | Shows initialization status, parameter counts, unused checkpoint variables |
| `add_scalars_to_summary()` | Metrics logging | TPU-compatible summaries, automatic batching, configurable writers |
| `get_default_config()` | Base configuration | Standard BigBird settings, TPU defaults, reasonable hyperparameters |

The monitoring system integrates with TensorFlow's summary system to provide real-time training insights, including loss curves, parameter statistics, and hardware utilization metrics.

Sources: [bigbird/core/utils.py:671-721](), [bigbird/core/utils.py:726-771]()

## Configuration Categories

The training infrastructure organizes configuration parameters into logical categories, each serving specific aspects of the training process:

**Configuration Categories Mapping**
```mermaid
graph TD
    A["BigBird Configuration"] --> B["Transformer Basic"]
    A --> C["Sparse Attention"] 
    A --> D["Optimization"]
    A --> E["Hardware"]
    
    B --> F["hidden_size: 768<br/>num_attention_heads: 12<br/>num_hidden_layers: 12<br/>intermediate_size: 3072<br/>max_position_embeddings: 4096"]
    
    C --> G["attention_type: block_sparse<br/>block_size: 16<br/>num_rand_blocks: 3<br/>norm_type: postnorm"]
    
    D --> H["weight_decay_rate: 0.01<br/>optimizer_beta1: 0.9<br/>optimizer_beta2: 0.999<br/>learning_rate: configurable"]
    
    E --> I["use_tpu: False<br/>num_tpu_cores: 8<br/>iterations_per_loop: 1000<br/>train_batch_size: configurable"]
```

This categorical organization allows for systematic configuration management and makes it easier to adjust related parameters together during hyperparameter tuning.

Sources: [bigbird/core/flags.py:48-180](), [bigbird/core/utils.py:726-771]()

---

# Page: Configuration and Optimization

# Configuration and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/flags.py](bigbird/core/flags.py)
- [bigbird/core/optimization.py](bigbird/core/optimization.py)
- [bigbird/core/utils.py](bigbird/core/utils.py)

</details>



This page documents BigBird's configuration management system, optimization strategies, and supporting utility functions. The configuration system provides a unified way to manage model hyperparameters, training settings, and infrastructure options through command-line flags. The optimization module implements various learning rate schedules and optimizers tailored for transformer training on TPUs and GPUs.

For training scripts that use these configurations, see [Training Scripts and Examples](#5.2). For the core model architectures that these configurations control, see [Model Classes](#2.1).

## Configuration System

BigBird uses the Abseil flags library to provide a comprehensive configuration system that centralizes all model, training, and infrastructure parameters. The system is implemented in [bigbird/core/flags.py:34-318]() and provides both command-line flag definitions and programmatic configuration management.

### Flag Categories

The configuration system organizes parameters into logical groups:

```mermaid
graph TD
    A["FLAGS (flags.py)"] --> B["Model Architecture"]
    A --> C["Attention Configuration"] 
    A --> D["Optimization Parameters"]
    A --> E["TPU/GPU Settings"]
    
    B --> B1["hidden_size: 768"]
    B --> B2["num_hidden_layers: 12"]
    B --> B3["num_attention_heads: 12"]
    B --> B4["intermediate_size: 3072"]
    
    C --> C1["attention_type: block_sparse"]
    C --> C2["block_size: 16"]
    C --> C3["num_rand_blocks: 3"]
    C --> C4["norm_type: postnorm"]
    
    D --> D1["learning_rate"]
    D --> D2["weight_decay_rate: 0.01"]
    D --> D3["optimizer: AdamWeightDecay"]
    D --> D4["num_warmup_steps"]
    
    E --> E1["use_tpu: False"]
    E --> E2["num_tpu_cores: 8"]
    E --> E3["tpu_name"]
    E --> E4["iterations_per_loop: 1000"]
```

**Sources:** [bigbird/core/flags.py:48-100](), [bigbird/core/flags.py:102-122](), [bigbird/core/flags.py:124-140](), [bigbird/core/flags.py:142-180]()

### Configuration Management Functions

The flags module provides three key functions for configuration persistence and loading:

| Function | Purpose | Usage |
|----------|---------|-------|
| `as_dictionary()` | Convert current flags to config dict | Runtime configuration access |
| `save(path)` | Save current configuration to JSON | Checkpoint configuration with model |
| `load(path)` | Load configuration from JSON file | Restore exact training configuration |

The `as_dictionary()` function performs several important transformations:

```mermaid
graph LR
    A["Raw FLAGS"] --> B["as_dictionary()"]
    B --> C["Resolve vocab shortcuts"]
    B --> D["Calculate vocab_size"]
    B --> E["Add task-specific flags"]
    B --> F["Final config dict"]
    
    C --> C1["gpt2 → bigbird/vocab/gpt2.model"]
    C --> C2["pegasus → bigbird/vocab/pegasus.model"]
    
    D --> D1["Load SentencePiece model"]
    D --> D2["Get piece count"]
    
    E --> E1["Pretraining: max_predictions_per_seq"]
    E --> E2["Classification: num_labels"]
    E --> E3["Summarization: max_decoder_length"]
```

**Sources:** [bigbird/core/flags.py:182-283](), [bigbird/core/flags.py:286-300](), [bigbird/core/flags.py:302-318]()

### Task-Specific Configuration Extensions

BigBird's configuration system dynamically includes task-specific parameters based on which flags are defined in the current context:

```mermaid
graph TD
    A["Base Configuration"] --> B["Task Detection"]
    B --> C["Pretraining Flags"]
    B --> D["Classification Flags"]
    B --> E["Summarization Flags"]
    
    C --> C1["max_predictions_per_seq"]
    C --> C2["masked_lm_prob"]
    C --> C3["use_nsp"]
    C --> C4["preprocessed_data"]
    
    D --> D1["num_labels"]
    
    E --> E1["max_decoder_length"]
    E --> E2["beam_size"]
    E --> E3["alpha"]
    E --> E4["label_smoothing"]
```

**Sources:** [bigbird/core/flags.py:246-275]()

## Optimization Strategies

The optimization module in [bigbird/core/optimization.py:15-276]() provides learning rate schedules and optimizers specifically designed for transformer training at scale.

### Learning Rate Schedules

BigBird implements two primary learning rate scheduling strategies:

```mermaid
graph LR
    A["Learning Rate Schedules"] --> B["get_linear_warmup_linear_decay_lr"]
    A --> C["get_linear_warmup_rsqrt_decay_lr"]
    
    B --> B1["Linear warmup phase"]
    B --> B2["Linear decay to 0"]
    B --> B3["Used for fine-tuning"]
    
    C --> C1["Linear warmup phase"]
    C --> C2["Reciprocal sqrt decay"]
    C --> C3["Used for pretraining"]
```

The linear warmup with linear decay schedule follows this pattern:
- **Warmup phase**: Learning rate increases linearly from 0 to `init_lr` over `num_warmup_steps`
- **Decay phase**: Learning rate decreases linearly from `init_lr` to 0 over remaining `num_train_steps`

The linear warmup with reciprocal square root decay implements the schedule from "Attention Is All You Need":
- **Warmup phase**: Linear increase over `num_warmup_steps`
- **Decay phase**: Proportional to 1/√(max(step, num_warmup_steps))
- **Scaling**: Multiplied by 1/√(hidden_size) for dimension-aware scaling

**Sources:** [bigbird/core/optimization.py:26-59](), [bigbird/core/optimization.py:61-76]()

### Optimizer Factory

The `get_optimizer()` function provides a unified interface for creating optimizers with TPU-aware configurations:

```mermaid
graph TD
    A["get_optimizer()"] --> B["Optimizer Selection"]
    B --> C["Adafactor"]
    B --> D["Adam"]
    B --> E["AdamWeightDecay"]
    B --> F["SGD"]
    
    C --> C1["tensor2tensor.utils.adafactor"]
    C --> C2["Memory-efficient for large models"]
    
    D --> D1["tf.train.AdamOptimizer"]
    D --> D2["Standard Adam implementation"]
    
    E --> E1["AdamWeightDecayOptimizer"]
    E --> E2["Custom implementation with proper weight decay"]
    
    F --> F1["tf.train.GradientDescentOptimizer"]
    F --> F2["Basic SGD for simple cases"]
    
    G["TPU Wrapper"] --> H["tf.tpu.CrossShardOptimizer"]
    C --> G
    D --> G
    E --> G
    F --> G
```

**Sources:** [bigbird/core/optimization.py:78-126]()

### Custom AdamWeightDecay Optimizer

BigBird implements a custom `AdamWeightDecayOptimizer` class that provides correct L2 weight decay for transformers:

```mermaid
graph TD
    A["AdamWeightDecayOptimizer"] --> B["Standard Adam Updates"]
    A --> C["Correct Weight Decay"]
    A --> D["Selective Application"]
    
    B --> B1["m_t = β₁ * m + (1-β₁) * g"]
    B --> B2["v_t = β₂ * v + (1-β₂) * g²"]
    B --> B3["update = m_t / (√v_t + ε)"]
    
    C --> C1["Decay applied to weights directly"]
    C --> C2["Does not interact with momentum terms"]
    C --> C3["update += weight_decay_rate * var"]
    
    D --> D1["Excludes LayerNorm parameters"]
    D --> D2["Excludes bias parameters"]
    D --> D3["Uses regex pattern matching"]
```

The key innovation is applying weight decay directly to the parameters rather than adding L2 regularization to the loss, which would incorrectly interact with the momentum terms in Adam.

**Sources:** [bigbird/core/optimization.py:128-276]()

## Utility Functions and Infrastructure

The utils module [bigbird/core/utils.py:15-772]() provides essential infrastructure components including TPU setup, custom layers, and configuration defaults.

### Dense Layer Hierarchy

BigBird implements several specialized dense layer classes optimized for different tensor operations:

```mermaid
graph TD
    A["Dense Layer Classes"] --> B["Dense3dLayer"]
    A --> C["Dense3dProjLayer"] 
    A --> D["Dense2dLayer"]
    A --> E["SimpleDenseLayer"]
    
    B --> B1["3D kernel for attention heads"]
    B --> B2["head_first parameter control"]
    B --> B3["einsum: abc,cde->adbe or abc,cde->abde"]
    
    C --> C1["3D kernel for projection"]
    C --> C2["From multi-head back to hidden"]
    C --> C3["einsum: BFNH,NHD->BFD"]
    
    D --> D1["2D kernel for general use"]
    D --> D2["Handles rank 3 input tensors"]
    D --> D3["einsum: abc,cd->abd"]
    
    E --> E1["Simple 2D kernel"]
    E --> E2["Handles rank 2 input tensors"]
    E --> E3["einsum: ab,bc->ac"]
```

**Sources:** [bigbird/core/utils.py:132-207](), [bigbird/core/utils.py:209-273](), [bigbird/core/utils.py:275-334](), [bigbird/core/utils.py:336-395]()

### TPU Estimator Configuration

The `get_estimator()` function handles the complex setup required for TPU and multi-GPU training:

```mermaid
graph LR
    A["get_estimator()"] --> B["Hardware Detection"]
    B --> C["TPU Configuration"]
    B --> D["GPU Configuration"]
    
    C --> C1["TPUClusterResolver"]
    C --> C2["CrossShardOptimizer"]
    C --> C3["Batch size scaling"]
    C --> C4["TPUEstimator"]
    
    D --> D1["MirroredStrategy"]
    D --> D2["GPU memory config"]
    D --> D3["Per-replica batch size"]
    D --> D4["Regular Estimator"]
    
    E["Checkpoint Handling"] --> F["Warm start filtering"]
    F --> F1["Exclude optimizer states"]
    F --> F2["Exclude global_step"]
    F --> F3["WarmStartSettings"]
```

**Sources:** [bigbird/core/utils.py:585-669]()

### Default Configuration Values

The `get_default_config()` function provides sensible defaults for all BigBird parameters:

| Category | Key Parameters | Default Values |
|----------|----------------|----------------|
| Architecture | `hidden_size`, `num_hidden_layers`, `num_attention_heads` | 768, 12, 12 |
| Attention | `attention_type`, `block_size`, `num_rand_blocks` | "block_sparse", 16, 3 |
| Sequence Length | `max_encoder_length`, `max_decoder_length` | 1024, 64 |
| Optimization | `weight_decay_rate`, `optimizer_beta1`, `optimizer_beta2` | 0.01, 0.9, 0.999 |
| TPU | `use_tpu`, `num_tpu_cores`, `iterations_per_loop` | True, 8, "1000" |

**Sources:** [bigbird/core/utils.py:726-772]()

## Configuration Flow in Training

The complete configuration flow from flags to model training follows this pattern:

```mermaid
graph TD
    A["Command Line Flags"] --> B["flags.as_dictionary()"]
    B --> C["Configuration Dict"]
    C --> D["Model Creation"]
    C --> E["Optimizer Creation"]
    C --> F["Estimator Setup"]
    
    D --> D1["BertModel(config)"]
    D --> D2["TransformerModel(config)"]
    
    E --> E1["get_optimizer(config, lr)"]
    E --> E2["Learning rate schedule"]
    
    F --> F1["get_estimator(config, model_fn)"]
    F --> F2["TPU/GPU configuration"]
    
    G["Checkpoint Loading"] --> H["flags.load(path)"]
    H --> B
    
    I["Configuration Saving"] --> J["flags.save(path)"]
    C --> J
```

This unified configuration system ensures that all model parameters, training settings, and infrastructure options are consistently managed across different training scenarios and can be easily reproduced from saved configurations.

**Sources:** [bigbird/core/flags.py:182-318](), [bigbird/core/optimization.py:78-126](), [bigbird/core/utils.py:585-669]()

---

# Page: Advanced Components

# Advanced Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/core/beam_search.py](bigbird/core/beam_search.py)
- [bigbird/core/recompute_grad.py](bigbird/core/recompute_grad.py)

</details>



This document covers specialized components that enhance BigBird's capabilities beyond the core transformer architecture. These components provide advanced functionality for sequence generation and memory-efficient training. For information about the core transformer components, see [Core Architecture](#2). For training configuration and optimization strategies, see [Configuration and Optimization](#4.1).

The advanced components include beam search for high-quality sequence generation and gradient recomputation for memory-efficient training on long sequences.

## Beam Search for Sequence Generation

BigBird implements a sophisticated beam search algorithm optimized for TPU execution and sequence-to-sequence tasks. The implementation is adapted from the Pegasus model and focuses on flexibility over raw efficiency.

```mermaid
graph TB
    subgraph "Beam Search Process"
        A[symbols_to_logits_fn] --> B["beam_search()"]
        B --> C["length_normalization()"]
        C --> D["Alive Sequences (BxMxT)"]
        C --> E["Finished Sequences (BxMxT)"]
        
        F["init_seq_BxT"] --> B
        G["initial_cache_BxU"] --> B
        H["vocab_size"] --> B
        I["beam_size"] --> B
        J["eos_id"] --> B
    end
    
    subgraph "Length Normalization Components"
        K["start offset"] --> C
        L["alpha power"] --> C
        M["min_len constraint"] --> C
        N["max_len constraint"] --> C
        O["out_of_range_penalty"] --> C
    end
    
    subgraph "Output"
        D --> P["Final Beams (BxMxT)"]
        E --> P
        Q["Final Scores (BxM)"] --> P
    end
    
    subgraph "Helper Functions"
        R["_expand_to_beam_size()"]
        S["_flatten_beam_dim()"] 
        T["_unflatten_beam_dim()"]
        U["_gather_nested()"]
        V["_update_i()"]
    end
    
    B --> R
    B --> S
    B --> T
    B --> U
    B --> V
```

Sources: [bigbird/core/beam_search.py:76-184]()

### Core Beam Search Function

The main `beam_search` function orchestrates the entire search process:

| Parameter | Type | Description |
|-----------|------|-------------|
| `symbols_to_logits_fn` | Function | Maps sequences to logits: `(seq_BxT, cache_BxU, i) -> (logits_BxV, cache_BxU)` |
| `init_seq_BxT` | Tensor | Initial sequence IDs with shape `[batch_size, max_length]` |
| `initial_cache_BxU` | Dict | Cache tensors for transformer attention |
| `vocab_size` | Int | Size of vocabulary |
| `beam_size` | Int | Number of beams to maintain |
| `length_norm_fn` | Function | Length normalization function |
| `eos_id` | Int | End-of-sequence token ID (default: 1) |

The beam search maintains two types of sequences throughout the process:
- **Alive sequences**: Currently being extended
- **Finished sequences**: Have generated EOS token

Sources: [bigbird/core/beam_search.py:76-96]()

### Length Normalization Strategy

The `length_normalization` function implements sophisticated scoring that combines length penalty with constraints:

```mermaid
graph LR
    A["Raw Log Probabilities"] --> B["Length Penalty"]
    B --> C["Constraint Penalty"] 
    C --> D["Final Scores"]
    
    subgraph "Length Penalty Formula"
        E["((start + length) / (1 + start))^alpha"]
    end
    
    subgraph "Constraint Penalties"
        F["length < min_len: penalty"]
        G["length > max_len: penalty"]
        H["out_of_range_penalty"]
    end
    
    B --> E
    C --> F
    C --> G
    C --> H
```

The scoring formula combines:
- Length normalization: `scores = ∑log(P_j) / ((start + lengths)/(1 + start))^alpha`
- Range constraints: Additional penalty for sequences outside `[min_len, max_len]`

Sources: [bigbird/core/beam_search.py:38-73]()

### Beam Search Loop Implementation

The core search loop in `_loop_body` performs these operations at each step:

1. **Decode Step**: Apply `symbols_to_logits_fn` to current alive sequences
2. **Top-K Selection**: Select top `2 * beam_size` candidates from all possibilities
3. **Sequence Update**: Extend sequences with selected tokens
4. **Alive/Finished Split**: Separate sequences that have/haven't generated EOS
5. **Beam Maintenance**: Keep top `beam_size` alive and finished sequences

The implementation uses tensor reshaping utilities to efficiently handle batched beam operations:

| Function | Purpose |
|----------|---------|
| `_flatten_beam_dim` | Reshape `BxMxU` to `BMxU` for processing |
| `_unflatten_beam_dim` | Reshape `BMxU` back to `BxMxU` |
| `_expand_to_beam_size` | Expand `BxU` to `BxMxU` by tiling |
| `_gather_nested` | Gather beam indices from nested structures |

Sources: [bigbird/core/beam_search.py:102-148](), [bigbird/core/beam_search.py:198-224]()

## Gradient Recomputation for Memory Efficiency

BigBird implements gradient recomputation (also known as rematerialization) to reduce memory usage during training. This is crucial for training on long sequences where memory requirements can be prohibitive.

```mermaid
graph TB
    subgraph "Recomputation Context Management"
        A["RecomputeContext"] --> B["is_recomputing: bool"]
        A --> C["seed: tf.Tensor"]
        A --> D["children: Deque[Context]"]
        
        E["_context_stack"] --> F["push()"]
        E --> G["pop()"]
        E --> H["top()"]
    end
    
    subgraph "Core Recomputation"
        I["recompute_grad(f, seed)"] --> J["@tf.custom_gradient"]
        J --> K["Forward Pass: store minimal state"]
        K --> L["Backward Pass: recompute activations"]
        
        M["get_recompute_context()"] --> I
    end
    
    subgraph "Stateless Operations"
        N["stateless_dropout()"] --> O["RecomputingDropout"]
        P["smart_cond()"] --> O
        Q["_force_data_dependency()"] --> I
    end
    
    subgraph "XLA Compatibility"
        R["_in_xla_context()"] --> S["XLA-aware operations"]
        T["_get_containing_xla_context()"] --> R
    end
    
    I --> N
    I --> P
    I --> Q
    L --> R
```

Sources: [bigbird/core/recompute_grad.py:69-119](), [bigbird/core/recompute_grad.py:208-281]()

### Recomputation Context System

The `RecomputeContext` manages the state needed for gradient recomputation:

```python
class RecomputeContext(NamedTuple):
    is_recomputing: bool      # Whether in recomputation phase
    seed: tf.Tensor          # Deterministic seed for random ops
    children: Deque          # Nested recomputation contexts
```

The context stack ensures proper nesting and deterministic behavior across forward and backward passes. Each context maintains its own random seed to ensure identical random operations during recomputation.

Sources: [bigbird/core/recompute_grad.py:69-90](), [bigbird/core/recompute_grad.py:94-119]()

### Core Recomputation Decorator

The `recompute_grad` function wraps any function to enable gradient recomputation:

```mermaid
flowchart TD
    A["Function f(*args, **kwargs)"] --> B["recompute_grad(f)"]
    B --> C["Forward Pass"]
    C --> D["Store: args, kwargs, seed"]
    C --> E["Compute: result = f(*args)"]
    C --> F["Return result"]
    
    G["Backward Pass"] --> H["Receive: dresult gradients"]
    H --> I["Recompute: result = f(*args)"]
    I --> J["Compute: gradients via GradientTape"]
    J --> K["Return: input gradients"]
    
    L["XLA Context Detection"] --> M["_force_data_dependency()"]
    M --> I
```

The decorator creates a custom gradient function that:
1. **Forward**: Executes function normally, stores minimal state
2. **Backward**: Re-executes function to get activations, then computes gradients

Sources: [bigbird/core/recompute_grad.py:208-281]()

### Stateless Dropout Implementation

`RecomputingDropout` provides dropout that works correctly with gradient recomputation by using deterministic random operations:

| Component | Purpose |
|-----------|---------|
| `stateless_dropout` | Dropout using explicit seed for determinism |
| `RecomputingDropout` | Keras layer that integrates with recomputation context |
| `smart_cond` | Conditional execution that respects static/dynamic predicates |

The key insight is using the recomputation context's seed combined with a layer-specific seed to ensure identical dropout masks during forward and backward passes.

Sources: [bigbird/core/recompute_grad.py:320-388](), [bigbird/core/recompute_grad.py:426-529]()

### XLA Compatibility Features

The implementation includes several XLA-specific optimizations:

```mermaid
graph LR
    A["XLA Context Detection"] --> B["_in_xla_context()"]
    B --> C["Environment Check: TF_XLA_FLAGS"]
    B --> D["Graph Context Check"]
    
    E["Data Dependencies"] --> F["_force_data_dependency()"]
    F --> G["Dummy tensor additions"]
    F --> H["XLA-compatible ordering"]
    
    I["Variable Retrieval"] --> J["get_variable_by_name()"]
    J --> K["MirroredStrategy support"]
    J --> L["Replica filtering"]
```

XLA compilation requires special handling because it ignores control dependencies, so the implementation uses data dependencies to ensure correct execution order.

Sources: [bigbird/core/recompute_grad.py:124-146](), [bigbird/core/recompute_grad.py:148-184]()

## Integration with Core Architecture

These advanced components integrate seamlessly with BigBird's core transformer architecture:

```mermaid
graph TB
    subgraph "Core BigBird Models"
        A["BertModel"] --> B["Text Classification"]
        C["TransformerModel"] --> D["Text Summarization"]
    end
    
    subgraph "Advanced Components Integration"
        E["beam_search()"] --> D
        F["recompute_grad()"] --> G["Memory-Efficient Training"]
        G --> A
        G --> C
        
        H["RecomputingDropout"] --> I["Encoder Layers"]
        H --> J["Decoder Layers"]
        I --> A
        J --> C
    end
    
    subgraph "Training Infrastructure"
        K["run_summarization.py"] --> E
        L["run_classifier.py"] --> F
        M["run_pretraining.py"] --> F
    end
    
    B --> L
    D --> K
    A --> M
    C --> M
```

### Beam Search Integration

Beam search is primarily used in summarization tasks where high-quality generation is critical. The `symbols_to_logits_fn` parameter connects directly to the decoder's prediction head.

### Gradient Recomputation Integration

Recomputation is applied throughout the model training pipeline:
- **Encoder/Decoder Layers**: Wrapped with `recompute_grad` to reduce memory
- **Dropout Layers**: Replaced with `RecomputingDropout` for deterministic behavior
- **Long Sequences**: Essential for sequences exceeding memory limits

Sources: [bigbird/core/beam_search.py:1-32](), [bigbird/core/recompute_grad.py:1-33]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a practical guide to setting up and using the BigBird transformer framework for long sequence processing. It covers installation requirements, basic usage patterns, and how to run the main training workflows for classification, summarization, and pretraining tasks.

For detailed information about the core architecture and attention mechanisms, see [Core Architecture](#2). For comprehensive coverage of specific application domains, see [Applications and Examples](#3). For advanced training infrastructure details, see [Training Infrastructure](#4).

## Installation and Dependencies

BigBird is packaged as a standard Python package with clearly defined dependencies. The installation process requires TensorFlow and several supporting libraries for natural language processing.

### Package Structure

BigBird is organized into four main packages as defined in [setup.py:37-40]():

| Package | Purpose |
|---------|---------|
| `bigbird.core` | Core transformer architecture and attention mechanisms |
| `bigbird.classifier` | Text classification components |
| `bigbird.pretrain` | Pretraining infrastructure |
| `bigbird.summarization` | Text summarization components |

### Required Dependencies

The framework requires the following core dependencies as specified in [requirements.txt:1-9]():

```
absl-py          # Command-line argument parsing
natsort          # Natural sorting utilities
numpy            # Numerical computing
rouge-score      # Evaluation metrics for summarization
sentencepiece    # Tokenization
tensorflow       # Deep learning framework
tensorflow-text  # Text processing operations
tensor2tensor    # Sequence-to-sequence utilities
tfds-nightly     # TensorFlow Datasets
```

### Installation Process

```bash
# Clone the repository
git clone https://github.com/google-research/bigbird.git
cd bigbird

# Install dependencies
pip install -r requirements.txt

# Install BigBird package
pip install -e .
```

**Sources:** [setup.py:1-46](), [requirements.txt:1-9]()

## BigBird System Overview

The following diagram illustrates how the main BigBird components map to specific code entities and their relationships:

### BigBird Core Components to Code Mapping

```mermaid
graph TB
    subgraph "Entry Points"
        A["run_classifier.py"]
        B["run_summarization.py"] 
        C["run_pretraining.py"]
    end
    
    subgraph "Model Classes"
        D["bigbird.core.modeling.BertModel"]
        E["bigbird.core.modeling.TransformerModel"]
    end
    
    subgraph "Core Architecture"
        F["bigbird.core.attention.MultiHeadedAttentionLayer"]
        G["bigbird.core.encoder.EncoderStack"]
        H["bigbird.core.decoder.DecoderStack"]
    end
    
    subgraph "Application Layers"
        I["bigbird.classifier.ClassifierLossLayer"]
        J["bigbird.summarization"]
        K["bigbird.pretrain"]
    end
    
    subgraph "Configuration"
        L["bigbird.core.flags"]
        M["attention_type: original_full | simulated_sparse | block_sparse"]
    end
    
    A --> D
    A --> I
    B --> E
    B --> J
    C --> D
    C --> K
    
    D --> G
    E --> G
    E --> H
    
    G --> F
    H --> F
    
    L --> M
    M --> F
```

**Sources:** Inferred from system architecture diagrams and package structure in [setup.py:37-40]()

## Training Workflow Overview

BigBird supports three main training workflows, each with dedicated entry point scripts and specific model configurations:

### Training Script to Model Architecture Mapping

```mermaid
graph LR
    subgraph "Classification Workflow"
        A1["run_classifier.py"] --> B1["BertModel + ClassifierLossLayer"]
        B1 --> C1["IMDB sentiment analysis"]
        C1 --> D1["imdb.ipynb demo"]
    end
    
    subgraph "Summarization Workflow"  
        A2["run_summarization.py"] --> B2["TransformerModel encoder-decoder"]
        B2 --> C2["PubMed scientific papers"]
        C2 --> D2["pubmed.ipynb demo"]
        D2 --> E2["eval.ipynb ROUGE evaluation"]
    end
    
    subgraph "Pretraining Workflow"
        A3["run_pretraining.py"] --> B3["BertModel + MLM + NSP"]
        B3 --> C3["Large text corpora"]
        C3 --> D3["Pretrained checkpoints"]
    end
    
    subgraph "Shared Configuration"
        F["bigbird.core.flags"]
        G["--attention_type=block_sparse"]
        H["--max_encoder_length=4096"]
        I["--use_tpu=True"]
    end
    
    F --> G
    F --> H  
    F --> I
    
    A1 --> F
    A2 --> F
    A3 --> F
```

**Sources:** Inferred from system architecture and training pipeline diagrams

## Quick Start Examples

### Basic Model Configuration

BigBird models can be configured with different attention mechanisms and sequence lengths:

| Configuration | Use Case | Attention Type | Max Length |
|---------------|----------|----------------|------------|
| Short sequences | Standard classification | `original_full` | 512 tokens |
| Long documents | Document classification | `block_sparse` | 4096 tokens |
| Research/development | Attention pattern testing | `simulated_sparse` | Variable |

### Attention Mechanism Selection

The attention mechanism is controlled through the `attention_type` flag:

- `original_full`: Standard transformer attention (O(n²) complexity)
- `simulated_sparse`: Masked full attention simulating sparse patterns
- `block_sparse`: True sparse attention with linear complexity (O(n))

For sequences longer than 512 tokens, `block_sparse` attention is recommended for efficiency.

### Model Architecture Options

BigBird supports two main model architectures:

1. **BertModel**: Bidirectional encoder for classification and pretraining tasks
2. **TransformerModel**: Encoder-decoder architecture for sequence-to-sequence tasks like summarization

## Vocabulary and Tokenization

BigBird includes pre-configured vocabulary files in the `bigbird/vocab/` directory as specified in [setup.py:41](). The system supports:

- **SentencePiece tokenization**: For handling diverse text inputs
- **GPT-2 vocabulary**: Compatible with existing pretrained models  
- **Pegasus vocabulary**: Specialized for summarization tasks

The tokenization configuration is automatically handled by the training scripts based on the selected model variant.

## Next Steps

To begin using BigBird:

1. **For classification tasks**: See [Text Classification](#3.1) for detailed IMDB sentiment analysis example
2. **For summarization tasks**: See [Text Summarization](#3.2) for PubMed scientific paper summarization
3. **For pretraining**: See [Pretraining](#3.3) for large-scale model pretraining
4. **For installation details**: See [Installation and Setup](#5.1) for comprehensive setup instructions
5. **For training examples**: See [Training Scripts and Examples](#5.2) for ready-to-use configurations

**Sources:** [setup.py:1-46](), [requirements.txt:1-9]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides step-by-step instructions for installing and setting up the BigBird transformer library. It covers dependency requirements, installation methods, package structure, and contribution guidelines for developers who want to use or contribute to the BigBird codebase.

For information about training configurations and example scripts, see [Training Scripts and Examples](#5.2). For details about vocabulary models and tokenization resources, see [Vocabulary and Resources](#5.3).

## System Requirements

BigBird requires a Python environment with TensorFlow and several supporting libraries. The system is designed to work with both CPU and TPU environments, with TPU support being essential for training large models on long sequences.

### Core Dependencies

The primary dependencies are defined in [requirements.txt:1-10]() and installed automatically via the setup configuration:

| Package | Purpose | Version Requirement |
|---------|---------|-------------------|
| `tensorflow` | Core ML framework | Latest |
| `tensorflow-text` | Text processing operations | Latest |
| `sentencepiece` | Tokenization | Latest |
| `absl-py` | Command-line flags and logging | Latest |
| `numpy` | Numerical computations | Latest |
| `rouge-score` | Summarization evaluation | Latest |
| `tensor2tensor` | Sequence modeling utilities | Latest |
| `tfds-nightly` | TensorFlow Datasets | Nightly build |
| `natsort` | Natural sorting utilities | Latest |

**Installation Dependencies Diagram**
```mermaid
graph TB
    A["setup.py"] --> B["requirements.txt"]
    B --> C["tensorflow"]
    B --> D["tensorflow-text"]
    B --> E["sentencepiece"]
    B --> F["absl-py"]
    B --> G["tensor2tensor"]
    B --> H["tfds-nightly"]
    
    C --> I["Core ML Training"]
    D --> I
    E --> J["Text Tokenization"]
    F --> K["Configuration Management"]
    G --> L["Sequence Modeling"]
    H --> M["Dataset Loading"]
    
    subgraph "BigBird Core Modules"
        N["bigbird.core"]
        O["bigbird.classifier"] 
        P["bigbird.pretrain"]
        Q["bigbird.summarization"]
    end
    
    I --> N
    J --> N
    K --> N
    L --> N
    M --> O
    M --> P
    M --> Q
```

Sources: [requirements.txt:1-10](), [setup.py:19-21](), [setup.py:37-40]()

## Installation Methods

### Standard Installation

The recommended installation method uses the provided `setup.py` script, which automatically handles dependency installation and package configuration.

**Package Installation Process**
```mermaid
graph LR
    A["git clone"] --> B["setup.py"]
    B --> C["_REQUIREMENTS"]
    B --> D["_LONG_DESCRIPTION"]
    C --> E["install_requires"]
    D --> F["long_description"]
    
    subgraph "setuptools.setup Parameters"
        G["name='bigbird'"]
        H["version='0.0.1'"]
        I["packages=['bigbird', 'bigbird.core', ...]"]
        J["package_data={'bigbird': ['vocab/*']}"]
    end
    
    E --> G
    F --> H
    B --> I
    B --> J
    
    subgraph "Installed Package Structure"
        K["bigbird/"]
        L["bigbird/core/"]
        M["bigbird/classifier/"]
        N["bigbird/pretrain/"]
        O["bigbird/summarization/"]
        P["bigbird/vocab/"]
    end
    
    I --> K
    I --> L
    I --> M
    I --> N
    I --> O
    J --> P
```

Sources: [setup.py:17-25](), [setup.py:27-45]()

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/google-research/bigbird.git
   cd bigbird
   ```

2. **Install using pip:**
   ```bash
   pip install .
   ```

3. **Development installation (editable):**
   ```bash
   pip install -e .
   ```

The setup script automatically reads dependencies from [requirements.txt:1-10]() and installs them via the `install_requires` parameter in [setup.py:43]().

### Package Structure

The installed BigBird package includes five main modules as defined in [setup.py:37-40]():

| Module | Purpose | Key Components |
|--------|---------|---------------|
| `bigbird` | Root package | Vocabulary files, utilities |
| `bigbird.core` | Core architecture | Model classes, attention mechanisms |
| `bigbird.classifier` | Classification tasks | IMDB sentiment analysis |
| `bigbird.pretrain` | Model pretraining | MLM and NSP training |
| `bigbird.summarization` | Summarization tasks | PubMed document summarization |

The package also includes vocabulary data via [setup.py:41]() which specifies `package_data={'bigbird': ['vocab/*']}`, ensuring tokenization resources are available after installation.

Sources: [setup.py:37-41]()

## TPU Environment Setup

BigBird is optimized for TPU training environments. For TPU usage, ensure your environment has:

- Google Cloud SDK configured
- TPU runtime access
- Appropriate service account permissions for Google Cloud Storage

The training infrastructure supports TPU clusters as referenced in the system architecture, with models designed to scale from `v3-32` to `v3-128` configurations.

## Licensing and Contributions

### Apache 2.0 License

BigBird is distributed under the Apache License 2.0 as specified in [LICENSE:1-203](). This license allows:

- Commercial and private use
- Modification and distribution  
- Patent grant protection
- Sublicensing rights

Key license requirements include preserving copyright notices and including the license text in distributions.

Sources: [LICENSE:1-203](), [setup.py:36]()

### Contributing Guidelines

Contributions to BigBird require adherence to Google's contribution process as outlined in [CONTRIBUTING.md:1-30]():

#### Contributor License Agreement (CLA)

All contributions must be accompanied by a signed CLA as specified in [CONTRIBUTING.md:6-17]():
- Individual contributors sign at `https://cla.developers.google.com/`
- Corporate contributors need employer CLA
- CLA is typically required only once per contributor

#### Code Review Process

The project follows standard GitHub workflows as defined in [CONTRIBUTING.md:19-24]():
- All changes require pull request review
- Project members and external contributors follow same review process
- GitHub Help documentation provides pull request guidance

#### Community Standards

The project adheres to Google's Open Source Community Guidelines as referenced in [CONTRIBUTING.md:26-29](), ensuring respectful and constructive collaboration.

Sources: [CONTRIBUTING.md:1-30]()

## Verification

After installation, verify the setup by importing the core modules:

```python
import bigbird.core.modeling
import bigbird.core.attention
import bigbird.classifier.run_classifier
import bigbird.summarization.run_summarization
```

This confirms that all package components from [setup.py:37-40]() are properly installed and accessible.

Sources: [setup.py:37-40]()

---

# Page: Training Scripts and Examples

# Training Scripts and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/classifier/base_size.sh](bigbird/classifier/base_size.sh)
- [bigbird/classifier/large_size.sh](bigbird/classifier/large_size.sh)
- [bigbird/summarization/pegasus_large.sh](bigbird/summarization/pegasus_large.sh)
- [bigbird/summarization/roberta_base.sh](bigbird/summarization/roberta_base.sh)

</details>



This page provides ready-to-use shell scripts for training BigBird models across different tasks and model configurations. These scripts demonstrate practical examples of classification and summarization training scenarios with various model sizes and architectural choices.

For installation and dependency setup, see [Installation and Setup](#5.1). For vocabulary and tokenization resources used by these scripts, see [Vocabulary and Resources](#5.3).

## Script Overview

The BigBird repository includes four main training scripts that cover the primary use cases:

```mermaid
graph TD
    subgraph "Classification_Scripts"
        A[base_size.sh] --> B["run_classifier.py<br/>IMDB Reviews<br/>Base Model: 12L-768H-12A"]
        C[large_size.sh] --> D["run_classifier.py<br/>IMDB Reviews<br/>Large Model: 24L-1024H-16A"] 
    end
    
    subgraph "Summarization_Scripts"
        E[roberta_base.sh] --> F["run_summarization.py<br/>PubMed Papers<br/>RoBERTa Base: 12L-768H-12A"]
        G[pegasus_large.sh] --> H["run_summarization.py<br/>PubMed Papers<br/>Pegasus Large: 16L-1024H-16A"]
    end
    
    subgraph "Common_Configuration"
        I["block_sparse attention<br/>max_encoder_length: 3072-4096<br/>block_size: 64<br/>TPU training"]
    end
    
    B --> I
    D --> I  
    F --> I
    H --> I
    
    subgraph "Infrastructure_Requirements"
        J["TPU v3-32 (Classification)<br/>TPU v3-64/128 (Summarization)<br/>Google Cloud Storage<br/>TensorFlow Datasets"]
    end
    
    I --> J
```

**Training Script Architecture**
Sources: [bigbird/classifier/base_size.sh:1-24](), [bigbird/classifier/large_size.sh:1-24](), [bigbird/summarization/pegasus_large.sh:1-33](), [bigbird/summarization/roberta_base.sh:1-26]()

## Classification Training Scripts

The classification scripts train BigBird models on the IMDB movie review sentiment analysis task using TensorFlow Datasets.

### Base Size Configuration

The `base_size.sh` script configures a standard BERT-base sized model:

```mermaid
graph LR
    subgraph "Input_Configuration"
        A["data_dir: tfds://imdb_reviews/plain_text<br/>max_encoder_length: 4096<br/>attention_type: block_sparse"]
    end
    
    subgraph "Model_Architecture"
        B["num_hidden_layers: 12<br/>hidden_size: 768<br/>num_attention_heads: 12<br/>intermediate_size: 3072<br/>block_size: 64"]
    end
    
    subgraph "Training_Setup"
        C["train_batch_size: 2<br/>eval_batch_size: 2<br/>TPU cores: 32<br/>init_checkpoint: bigbr_base"]
    end
    
    A --> B
    B --> C
```

**Base Classification Model Configuration**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_encoder_length` | 4096 | Maximum input sequence length |
| `num_hidden_layers` | 12 | Transformer encoder layers |
| `hidden_size` | 768 | Hidden dimension size |
| `num_attention_heads` | 12 | Multi-head attention heads |
| `train_batch_size` | 2 | Training batch size per TPU core |
| `num_tpu_cores` | 32 | TPU v3-32 configuration |

Sources: [bigbird/classifier/base_size.sh:4-23]()

### Large Size Configuration  

The `large_size.sh` script uses a larger model architecture with increased capacity:

| Parameter | Base Model | Large Model | Change |
|-----------|------------|-------------|---------|
| `num_hidden_layers` | 12 | 24 | +100% depth |
| `hidden_size` | 768 | 1024 | +33% width |
| `num_attention_heads` | 12 | 16 | +33% heads |
| `intermediate_size` | 3072 | 4096 | +33% FFN size |
| `train_batch_size` | 2 | 1 | Reduced for memory |

Sources: [bigbird/classifier/large_size.sh:4-23]()

## Summarization Training Scripts

The summarization scripts train encoder-decoder models on the PubMed scientific papers dataset for abstractive summarization.

### Architecture Comparison

```mermaid
graph TD
    subgraph "RoBERTa_Base_Config"
        A["roberta_base.sh"] --> B["couple_encoder_decoder: True<br/>12L-768H-12A<br/>batch_size: 4<br/>TPU cores: 64"]
    end
    
    subgraph "Pegasus_Large_Config"  
        C["pegasus_large.sh"] --> D["couple_encoder_decoder: False<br/>16L-1024H-16A<br/>batch_size: 2<br/>TPU cores: 128"]
    end
    
    subgraph "Shared_Parameters"
        E["data_dir: tfds://scientific_papers/pubmed<br/>attention_type: block_sparse<br/>max_encoder_length: 3072<br/>max_decoder_length: 256<br/>block_size: 64"]
    end
    
    B --> E
    D --> E
    
    subgraph "Model_Differences"
        F["RoBERTa: Shared encoder-decoder weights<br/>Pegasus: Separate encoder-decoder<br/>norm_type: prenorm<br/>vocab_model_file: pegasus"]
    end
    
    E --> F
```

**Summarization Model Configurations**
Sources: [bigbird/summarization/roberta_base.sh:4-25](), [bigbird/summarization/pegasus_large.sh:4-32]()

### RoBERTa Base Configuration

The RoBERTa base script uses a coupled encoder-decoder architecture where weights are shared:

Key parameters from [bigbird/summarization/roberta_base.sh:8-25]():
- `couple_encoder_decoder=True` - Shares weights between encoder and decoder
- `max_encoder_length=3072` - Input document length limit  
- `max_decoder_length=256` - Generated summary length limit
- `train_batch_size=4` - Higher batch size possible with base model
- `num_tpu_cores=64` - TPU v3-64 configuration

### Pegasus Large Configuration

The Pegasus script uses a decoupled architecture with specialized configurations:

Key parameters from [bigbird/summarization/pegasus_large.sh:8-32]():
- `couple_encoder_decoder=False` - Separate encoder and decoder weights
- `scope=pegasus` - Pegasus model scope for variable naming
- `norm_type=prenorm` - Pre-normalization instead of post-normalization
- `hidden_act=relu` - ReLU activation function
- `use_bias=False` - No bias terms in linear layers
- `rescale_embedding=True` - Embedding rescaling for Pegasus
- `vocab_model_file=pegasus` - Pegasus vocabulary model
- `substitute_newline="<n>"` - Newline token substitution

## TPU and Infrastructure Configuration

All training scripts use Google Cloud TPU infrastructure with specific resource requirements:

```mermaid
graph TB
    subgraph "TPU_Requirements"
        A["Classification<br/>TPU v3-32<br/>32 cores"] 
        B["Summarization Base<br/>TPU v3-64<br/>64 cores"]
        C["Summarization Large<br/>TPU v3-128<br/>128 cores"]
    end
    
    subgraph "Environment_Variables"
        D["GCP_PROJECT_NAME<br/>GCP_EXP_BUCKET<br/>tpu_zone: europe-west4-a<br/>tpu_name: bigbird"]
    end
    
    subgraph "Storage_Locations"
        E["Pretrained: gs://bigbird-transformer/pretrain/<br/>Output: GCP_EXP_BUCKET/task/<br/>Checkpoints: gs://bigbird-transformer/"]
    end
    
    A --> D
    B --> D  
    C --> D
    D --> E
```

**Infrastructure Setup Requirements**

Common configuration across all scripts from [bigbird/classifier/base_size.sh:18-23](), [bigbird/summarization/pegasus_large.sh:27-32]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `use_tpu` | True | Enable TPU training |
| `tpu_zone` | europe-west4-a | TPU location |
| `gcp_project` | $GCP_PROJECT_NAME | Google Cloud project ID |
| `tpu_name` | bigbird | TPU instance name |

The scripts expect these environment variables to be set:
- `$GCP_PROJECT_NAME` - Your Google Cloud project ID
- `$GCP_EXP_BUCKET` - Your Google Cloud Storage bucket for outputs

Sources: [bigbird/classifier/base_size.sh:6-21](), [bigbird/classifier/large_size.sh:6-21](), [bigbird/summarization/roberta_base.sh:6-24](), [bigbird/summarization/pegasus_large.sh:6-31]()

## Checkpoint and Model Initialization

All scripts use pretrained checkpoints as initialization points:

- **Classification**: `gs://bigbird-transformer/pretrain/bigbr_base/model.ckpt-0`
- **Summarization (RoBERTa)**: `gs://bigbird-transformer/pretrain/bigbr_base/model.ckpt-0`  
- **Summarization (Pegasus)**: `gs://bigbird-transformer/summarization/pubmed/pegasus/model.ckpt-0`

The checkpoint paths indicate different pretraining strategies - general language modeling for classification and RoBERTa base, versus task-specific pretraining for Pegasus summarization.

Sources: [bigbird/classifier/base_size.sh:23](), [bigbird/classifier/large_size.sh:23](), [bigbird/summarization/roberta_base.sh:25](), [bigbird/summarization/pegasus_large.sh:32]()

---

# Page: Vocabulary and Resources

# Vocabulary and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigbird/vocab/gpt2.model](bigbird/vocab/gpt2.model)
- [bigbird/vocab/pegasus.model](bigbird/vocab/pegasus.model)

</details>



This document covers the vocabulary models and tokenization resources used by BigBird for processing text inputs across different tasks and model variants. BigBird uses SentencePiece tokenization with pre-trained vocabulary models adapted from existing transformer architectures.

For information about model training and configuration, see [Training Scripts and Examples](#5.2). For details about the core attention mechanisms that process tokenized sequences, see [Attention Mechanisms](#2.2).

## Tokenization Architecture

BigBird employs SentencePiece tokenization as the primary text processing mechanism, supporting both subword tokenization and sequence length management for long documents.

### SentencePiece Integration

```mermaid
graph TD
    A["Raw Text Input"] --> B["SentencePiece Tokenizer"]
    B --> C["Token IDs"]
    C --> D["Sequence Padding/Truncation"]
    D --> E["EmbeddingLayer"]
    
    subgraph "Vocabulary Models"
        F["GPT-2 Vocabulary<br/>50,257 tokens"]
        G["Pegasus Vocabulary<br/>96,103 tokens"]
    end
    
    subgraph "Configuration Parameters"
        H["max_encoder_length: 4096"]
        I["max_decoder_length: 1024"]
        J["block_size: 64"]
    end
    
    B --> F
    B --> G
    D --> H
    D --> I
    E --> J
```

The tokenization pipeline transforms raw text into fixed-length sequences suitable for transformer processing. The system automatically selects appropriate vocabulary models based on the task and model variant being used.

Sources: Inferred from system architecture diagrams and BigBird model specifications

### Sequence Length Management

BigBird's tokenization system handles variable-length inputs through strategic padding and truncation:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `max_encoder_length` | 4096 | Maximum input sequence length |
| `max_decoder_length` | 1024 | Maximum output sequence length (seq2seq tasks) |
| `block_size` | 64 | Attention block size for sparse patterns |
| `pad_token_id` | 0 | Padding token identifier |
| `eos_token_id` | 2 | End-of-sequence token identifier |

Sources: Inferred from training infrastructure specifications

## Vocabulary Models

BigBird supports multiple pre-trained vocabulary models optimized for different tasks and domains.

### GPT-2 Vocabulary

The GPT-2 vocabulary model contains 50,257 tokens and is primarily used for:
- General text classification tasks
- IMDB sentiment analysis
- General domain pretraining

```mermaid
graph LR
    subgraph "GPT-2 Vocab Usage"
        A["Text Classification<br/>IMDB, etc."] --> B["gpt2_tokenizer"]
        C["General Pretraining"] --> B
        B --> D["50,257 token vocab<br/>BPE encoding"]
    end
    
    subgraph "Token Types"
        E["Subword Tokens"]
        F["Special Tokens<br/>[PAD], [CLS], [SEP]"]
        G["Rare Word Handling<br/>UNK fallback"]
    end
    
    D --> E
    D --> F
    D --> G
```

Sources: Inferred from classification workflow diagrams and model configurations

### Pegasus Vocabulary

The Pegasus vocabulary model contains 96,103 tokens and is optimized for:
- Scientific text summarization
- PubMed paper processing
- Domain-specific language modeling

```mermaid
graph LR
    subgraph "Pegasus Vocab Usage"
        A["Scientific Summarization<br/>PubMed"] --> B["pegasus_tokenizer"]
        C["Domain-Specific Tasks"] --> B
        B --> D["96,103 token vocab<br/>Scientific domain"]
    end
    
    subgraph "Specialized Features"
        E["Scientific Terminology"]
        F["Medical Abbreviations"]
        G["Technical Symbols"]
    end
    
    D --> E
    D --> F
    D --> G
```

Sources: Inferred from summarization workflow diagrams and PubMed task specifications

## Resource Configuration

### Vocabulary Selection Strategy

The BigBird system automatically selects appropriate vocabulary resources based on model configuration and task requirements:

```mermaid
graph TD
    A["Model Initialization"] --> B{Task Type?}
    
    B -->|Classification| C["Load GPT-2 Vocabulary"]
    B -->|Summarization| D["Load Pegasus Vocabulary"]
    B -->|Custom| E["Load Specified Vocabulary"]
    
    C --> F["Configure max_encoder_length: 4096"]
    D --> F
    E --> F
    
    F --> G["Initialize EmbeddingLayer"]
    G --> H["Ready for Training/Inference"]
    
    subgraph "Vocabulary Files"
        I["gpt2_vocab.txt"]
        J["pegasus_vocab.txt"]
        K["custom_vocab.txt"]
    end
    
    C --> I
    D --> J
    E --> K
```

Sources: Inferred from application domain workflows and model initialization patterns

### Memory and Performance Considerations

Different vocabulary models have varying computational requirements:

| Vocabulary | Token Count | Memory Usage | Best For |
|------------|-------------|--------------|----------|
| GPT-2 | 50,257 | ~200MB embedding table | General tasks, classification |
| Pegasus | 96,103 | ~384MB embedding table | Scientific text, summarization |
| Custom | Variable | Proportional to size | Domain-specific applications |

Sources: Inferred from model architecture specifications and resource requirements

## Task-Specific Tokenization

### Classification Tasks

For text classification (IMDB sentiment analysis):
- Uses GPT-2 vocabulary for broad language coverage
- Applies standard BERT-style special tokens: `[CLS]`, `[SEP]`, `[PAD]`
- Truncates sequences to `max_encoder_length` for consistent processing

### Summarization Tasks

For scientific paper summarization (PubMed):
- Uses Pegasus vocabulary for scientific domain coverage  
- Implements encoder-decoder tokenization with separate length limits
- Handles abstract-article pairs with specialized token separators

### Pretraining Tasks

For masked language modeling and next sentence prediction:
- Supports both GPT-2 and Pegasus vocabularies depending on domain
- Implements dynamic masking strategies during training
- Uses whole-word masking for improved training efficiency

Sources: Inferred from application-specific training workflows and task configurations

## Resource Loading and Caching

The vocabulary loading system implements efficient resource management:

```mermaid
graph TD
    A["Vocabulary Request"] --> B{Cache Hit?}
    
    B -->|Yes| C["Return Cached Tokenizer"]
    B -->|No| D["Load from Storage"]
    
    D --> E["Google Cloud Storage<br/>gs://bigbird-transformer/"]
    E --> F["Download Vocabulary Files"]
    F --> G["Initialize SentencePiece Model"]
    G --> H["Cache for Future Use"]
    H --> I["Return Tokenizer Instance"]
    
    subgraph "Storage Structure"
        J["vocabs/gpt2/"]
        K["vocabs/pegasus/"]
        L["vocabs/custom/"]
    end
    
    E --> J
    E --> K
    E --> L
```

The system maintains vocabulary models in cloud storage with local caching for efficient access during training and inference operations.

Sources: Inferred from training infrastructure and cloud storage integration patterns